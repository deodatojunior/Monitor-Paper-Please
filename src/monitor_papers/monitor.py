"""Ciclo principal do monitor para Papers, Please. So le a tela do jogo."""
import ctypes, time
from . import advertencia
from .captura import MESA, capturar, dif, nativo
from .documentos import inspecao
from .gravacao import guardar_amostra, guardar_corpo, marcar_erro, registrar_erro
from .leitor import carregar
from .painel import CH_T, CH_V, L_T, L_V, Painel, caber, montar
from .pendencias import cobertos, faltando
from .regras import REVISTAR
from .sessao import Sessao
from .veredito import QUESTIONE, passos, veredito

ATENCAO = (REVISTAR, "CONFIRA")     # avisos que deixam a janela amarela


def main(segundos=None):
    s = Sessao(carregar())
    s.guardar = True
    est = {"ant": None, "f8": False, "f9": False, "adv": None, "erro": None}
    t = Painel(lambda: t.raiz.destroy())
    t.mostrar("Aguardando a mesa parar...")
    u = ctypes.windll.user32

    def tecla():
        ap = bool(u.GetAsyncKeyState(0x77) & 0x8000)
        if ap and not est["f8"]:
            t.alternar()
        est["f8"] = ap
        ap = bool(u.GetAsyncKeyState(0x78) & 0x8000)
        if ap and not est["f9"]:
            try:
                marcar_erro(nativo(capturar()), s, t.texto())
                t.recado("MARCADO", True)
            except Exception as e:
                registrar_erro(e)
                t.recado("NÃO\nGUARDEI", False)
        est["f9"] = ap
        t.raiz.after(50, tecla)

    def ciclo():
        try:
            t.posicionar()
            im = nativo(capturar())
            mesa = im.crop(MESA)
            s.ouvir(im)
            # so le com a mesa parada, para nao pegar documento em movimento
            saiu = not inspecao(im) and not s.quem(im)
            if not inspecao(im):
                motivo = s.papel.ver(im, s.fonte, s.anterior)
                if motivo:
                    est["adv"] = advertencia.guardar(im, motivo, s.anterior), time.time()
            if saiu or (est["ant"] is not None and dif(mesa, est["ant"]) < .002):
                r = s.atualizar(im)
                if r is None:
                    if est["adv"] and time.time() - est["adv"][1] < 60:
                        cab, *resto = est["adv"][0].split("\n")
                        t.mostrar(caber([cab], CH_V, L_V), caber(resto, CH_T, L_T), "", "RECUSAR")
                    else:
                        t.mostrar("Aguardando a próxima pessoa...")
                else:
                    falhas, avisos = r
                    guardar_corpo(im, s)
                    falta, urgente = faltando(s, time.time())
                    cob = cobertos(s.docs)
                    if not inspecao(im) or s.conferido or {"confirmado", "esclarecidos"} & s.docs.get("registro", {}).keys():
                        s.veredito = veredito(s, falhas, avisos, falta, urgente, cob)
                    atencao = any(x.startswith(ATENCAO) for x in avisos)
                    pergunte = s.detectada and s.veredito and s.veredito[0] == "CONFERIR"
                    textos = montar(s.veredito, QUESTIONE if pergunte else passos(s.veredito, falhas, avisos, s.pode_deter), falhas, avisos, falta, urgente,
                                    [n for n in s.docs if n != "registro"], cob)
                    t.mostrar(*textos, s.veredito[0] if s.veredito else None,
                              "#ff9988" if falhas or urgente else "#ffcc66" if atencao else "#eeeeee")
                    if not inspecao(im) and ("passaporte" not in s.docs or "pais" not in s.docs["passaporte"] or any("Letras" in a for a in avisos)):
                        guardar_amostra(im, est)
            est["ant"], est["erro"] = mesa, None
        except RuntimeError as e:
            t.mostrar(str(e))
        except Exception as e:                    # nunca deixar na tela a resposta de antes
            s.veredito = None
            t.mostrar("ERRO NO MONITOR: decida você mesmo", "Continuo tentando ler. Se não voltar, feche e abra o monitor.",
                      "Detalhes em dados/erros.txt", "CONFERIR")
            if repr(e) != est["erro"]:            # o mesmo erro repetido e anotado uma vez so
                est["erro"] = repr(e)
                registrar_erro(e)
        finally:
            t.raiz.after(600, ciclo)

    tecla()
    ciclo()
    if segundos:
        t.raiz.after(int(segundos * 1000), lambda: (print(t.texto()), t.raiz.destroy()))
    t.raiz.mainloop()
