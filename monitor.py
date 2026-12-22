"""Monitor de documentos para Papers, Please. So le a tela do jogo."""
import ctypes, json, os, sys, time
from captura import capturar
from coletor import nativo, dif, MESA
from documentos import AQUI, M_DETER, M_TEMPORARIO, achar, balanca, inspecao, ler_tela, relogio
from leitor import carregar
import advertencia
from comparacao import comparado, cores_rosto, nome_registro, resolvido, rosto_claro
from painel import CH_T, CH_V, L_T, L_V, Painel, caber, montar
from veredito import passos, veredito
from digitais import ler_registro
from entrevista import Entrevista
from rostos import Rostos, foto_passaporte, rosto_cabine
from regras import REVISTAR, exigidos, nomes_docs, verificar

ATENCAO = (REVISTAR, "CONFIRA")     # avisos que deixam a janela amarela


class Sessao:
    """Acumula o que foi lido da pessoa atual, mesmo que os papeis se cubram."""

    def __init__(self, fonte):
        self.fonte, self.docs, self.pessoa, self.res = fonte, {}, None, None
        self.rostos, self.entrevista, self.desde = Rostos(), Entrevista(), None
        self.tela = self.tela_foto = self.anterior = None
        self.vazia, self.ult = 0, None           # quadros seguidos sem ninguem; ultimo quadro visto
        self.papel, self.veredito = advertencia.Papel(), None
        self.temporario = self.pode_deter = False
        self.corpos = []                         # corpos desconhecidos ja guardados
        self.conferido, self.cores = set(), set()      # o que o jogo confirmou; cores do rosto na luz normal
        self.guardar = False                     # o monitor liga; os testes nao gravam

    def resumo(self):
        """O que se sabe da pessoa atual, para guardar junto com um erro marcado."""
        return dict(veredito=self.veredito, resultado=self.res, docs=self.docs, entrevista=[self.entrevista.motivo, self.entrevista.estadia],
                    foto=round(self.rostos.nota_foto, 2), revista=self.rostos.rev,
                    alturas=[round(h) for h in self.rostos.alturas],
                    procurados=dict(rosto=[round(v, 2) for v in self.rostos.proc.values()],
                                    foto=[round(v, 2) for v in self.rostos.proc_foto.values()]))

    def quem(self, im):
        """Quem esta na cabine. Digito pela metade (transicao de tela) nao troca a pessoa; vazio precisa de dois quadros."""
        if im is not self.ult:
            self.ult = im
            sinal, texto = balanca(im, self.fonte)
            self.vazia = 0 if sinal else self.vazia + 1
            self.meio = not sinal or "?" in texto   # saindo, ou no meio de uma transicao: nao le a mesa
            self.novo = sinal if sinal and "?" not in texto else None if self.vazia >= 2 else self.pessoa
        return self.novo

    def ouvir(self, im):
        """Le os baloes; pode ser chamado com a mesa em movimento."""
        if inspecao(im):
            return
        self.trocar(self.quem(im))
        if self.pessoa:
            self.entrevista.ouvir(im, self.fonte)

    def trocar(self, quem):
        if quem != self.pessoa:
            if self.docs and self.tela:
                self.anterior = self.tela, self.resumo(), self.tela_foto
                if self.guardar:
                    guardar_ultima(self.anterior)
            elif self.pessoa:
                self.anterior = None             # saiu sem nenhum documento lido
            self.tela = self.tela_foto = self.veredito = None
            self.docs, self.pessoa, self.res = {}, quem, None
            self.conferido, self.cores, self.corpos = set(), set(), []
            self.rostos.nova_pessoa()
            self.entrevista = Entrevista()
            self.pode_deter = False       # o botao DETER esta na mesa
            self.temporario = False       # o jogo deu o visto temporario: a pessoa nao tem passaporte
            self.desde = None             # quando o primeiro documento foi visto

    def atualizar(self, im):
        """(falhas, avisos), ou None se nao ha ninguem na cabine."""
        if inspecao(im):
            self.conferido |= comparado(im, self.fonte, self.rostos.foto, self.cores, self.docs)
            n = nome_registro(im, self.fonte)
            if n and self.res:                    # o jogo confirmou o nome: vale mais que a minha leitura
                self.docs.setdefault("registro", {})["confirmado"] = n
                self.res = [x for x in self.res[0] if not (x.startswith("Nome fora do registro") and n.upper() in x)], self.res[1]
            self.rostos.confere = "foto" in self.conferido
            self.res = self.filtrar(self.res)
            return self.res
        quem, peso = self.quem(im), balanca(im, self.fonte)[1]
        self.trocar(quem)
        if not quem:
            return None
        if self.meio:
            return self.res or ([], [])
        for n, campos in ler_tela(im, self.fonte).items():
            self.docs.setdefault(n, {}).update(campos)
        self.tela = im
        if rosto_cabine(im):
            self.cores = cores_rosto(im)
        if foto_passaporte(im) and rosto_cabine(im):
            self.tela_foto = im
        self.rostos.atualizar(im)
        reg = ler_registro(im, self.fonte, nomes_docs(self.docs).values())
        if reg:
            r = self.docs.setdefault("registro", {})
            if "nome" in reg:
                r.pop("ilegivel", None)
            if "nome" in reg or "nome" not in r:
                r.update(reg)
        if "registro" in self.docs and self.rostos.dedos:
            self.docs["registro"]["digitais"] = "iguais" if min(self.rostos.dedos) >= .9 else "diferentes"
        self.entrevista.ouvir(im, self.fonte)
        falhas, avisos = verificar(self.docs, relogio(im, self.fonte), peso)
        if self.rostos.revista_limpa() and any(x.startswith(REVISTAR) for x in avisos):
            avisos = [x for x in avisos if not x.startswith(REVISTAR)] + ["Revista limpa dos dois lados, pelo que vejo: o peso diferente não impede a entrada"]
        sp, sr = self.docs.get("passaporte", {}).get("sexo"), self.rostos.sexo_certo
        if sr and sp in ("M", "F") and sp != sr:
            nome = {"M": "HOMEM", "F": "MULHER"}
            falhas.insert(0, f"Sexo errado: passaporte diz {nome[sp]}, a revista mostra {nome[sr]}")
        self.pode_deter = bool(achar(im, M_DETER))
        self.temporario = self.temporario or bool(achar(im, M_TEMPORARIO))
        if self.temporario and "passaporte" not in self.docs:
            falhas.insert(0, "Sem passaporte: recuse no visto temporário")
        if self.rostos.contra >= 2:
            falhas.insert(0, "CONTRABANDO na revista: há um objeto preso ao corpo. Recuse (ou detenha, se o botão aparecer)")
            avisos = [x for x in avisos if not x.startswith("REVISTE")]
        self.res = self.filtrar((falhas, avisos + self.rostos.avisos(self.docs) + self.entrevista.avisos(self.docs)))
        return self.res

    def filtrar(self, res):
        """Tira os avisos que o proprio jogo ja respondeu com OS DADOS CONFEREM."""
        if not res or not self.conferido:
            return res
        avisos = [x for x in res[1] if not resolvido(x, self.conferido) and not x.startswith("O jogo confirmou")]
        nomes = dict(foto="foto", sexo="sexo", aparencia="aparência", altura="altura", motivo="motivo", estadia="estadia")
        return res[0], avisos + ["O jogo confirmou que confere: " + ", ".join(nomes[n] for n in nomes if n in self.conferido)]


NOMES = {"passaporte": "PASSAPORTE", "vacina": "CARTÃO DE VACINAÇÃO", "identidade": "IDENTIDADE", "visto": "VISTO DE TRABALHO",
         "licenca": "LICENÇA DE ENTRADA", "diplomatica": "AUTORIZAÇÃO DIPLOMÁTICA", "asilo": "GARANTIA DE ASILO"}
# regra do livro para apontar na inspecao (visto no jogo: a pessoa entregou a licenca depois disso)
REGRA = {"passaporte": "Aplicante deve ter um passaporte", "vacina": "Aplicante deve estar vacinado contra Pólio",
         "identidade": "Cidadão deve apresentar Identidade", "visto": "Trabalhador deve ter Visto de Trabalho",
         "licenca": "Estrangeiro deve ter Licença de Acesso", "diplomatica": "Diplomata deve ter autorização",
         "asilo": "Requerente de asilo deve ter a garantia"}
ESPERA = 10     # segundos com o primeiro documento aberto antes de tratar a falta como falha


def faltando(s, agora):
    """(linha ou None, urgente). O monitor so enxerga o que ja foi aberto na mesa."""
    if not s.docs:
        return None, False
    if s.desde is None:
        s.desde = agora
    ids = [n for n in exigidos(s.docs) if n not in s.docs]
    f = [NOMES[n] for n in ids]
    if not f:
        return None, False
    if agora - s.desde < ESPERA:
        return "Ainda falta abrir: " + ", ".join(f), False
    extra = " (diplomata usa autorização; asilo usa garantia)" if "LICENÇA DE ENTRADA" in f else ""
    return f"FALHA: FALTA {', '.join(f)}{extra}.\n  1) Está no balcão? Abra na mesa.\n  2) Não está? Inspecione e aponte a regra: {'; '.join(REGRA[n] for n in ids)}.\n  3) Só recuse se a pessoa não entregar" + (
        ". Sem passaporte, carimbe no VISTO TEMPORÁRIO" if "passaporte" in ids else ""), True


def cobertos(docs):
    """Campos importantes de documentos ja vistos que ainda nao foram lidos."""
    chave = {"passaporte": ("nome", "numero", "nascimento", "cidade", "validade"),
             "vacina": ("nome", "numero", "vacina1", "data1", "vacina2", "data2", "vacina3", "data3"),
             "identidade": ("sobrenome", "prenome", "nascimento", "peso"),
             "diplomatica": ("nome", "numero", "pais", "acesso1", "acesso2", "acesso3"),
             "visto": ("nome", "validade", "selo"),
             "asilo": ("prenome", "sobrenome", "numero", "pais", "nascimento", "peso", "validade", "selo"),
             "licenca": ("nome", "numero", "nacionalidade", "peso", "validade", "selo")}
    return [f"{n}/{c}" for n, d in docs.items() for c in chave.get(n, ()) if c not in d]


def guardar_amostra(im, estado):
    """Guarda telas com algo que o leitor ainda nao conhece (maximo 60)."""
    pasta = os.path.join(AQUI, "amostras")
    os.makedirs(pasta, exist_ok=True)
    mesa = im.crop(MESA)
    if len(os.listdir(pasta)) < 60 and (estado.get("m") is None or dif(mesa, estado["m"]) > .02):
        im.save(os.path.join(pasta, time.strftime("%Y%m%d_%H%M%S.png")))
        estado["m"] = mesa


def guardar_corpo(im, s, pasta=os.path.join(AQUI, "revistas"), maximo=30):
    """Guarda uma vez cada lado de um corpo que ainda nao tem referencia, para ensinar depois."""
    r = s.rostos.rev
    if not r or r[0] or r in s.corpos or inspecao(im):
        return
    s.corpos.append(r)
    os.makedirs(pasta, exist_ok=True)
    if len(os.listdir(pasta)) < maximo:
        im.save(os.path.join(pasta, time.strftime("%Y%m%d_%H%M%S_") + s.docs.get("passaporte", {}).get("sexo", "x") + ".png"))


def guardar_ultima(anterior, pasta=os.path.join(AQUI, "ultimas"), maximo=12):
    """Guarda sozinho a ultima tela de cada pessoa (e a que mostra a foto), para investigar uma advertencia depois."""
    os.makedirs(pasta, exist_ok=True)
    nome = os.path.join(pasta, time.strftime("%Y%m%d_%H%M%S"))
    tela, resumo, foto = anterior
    tela.save(nome + ".png")
    if foto and foto is not tela:
        foto.save(nome + "_foto.png")
    with open(nome + ".json", "w", encoding="utf-8") as f:
        json.dump(resumo, f, ensure_ascii=False, indent=1)
    for velho in sorted(x for x in os.listdir(pasta) if x.endswith(".json"))[:-maximo]:
        for fim in (".json", ".png", "_foto.png"):
            alvo = os.path.join(pasta, velho[:-5] + fim)
            if os.path.exists(alvo):
                os.remove(alvo)


def marcar_erro(im, s, texto, pasta=os.path.join(AQUI, "correcoes")):
    """F9: guarda a tela, o que foi lido e o que o monitor dizia, para corrigir depois."""
    os.makedirs(pasta, exist_ok=True)
    nome = os.path.join(pasta, time.strftime("%Y%m%d_%H%M%S"))
    im.save(nome + ".png")
    d = dict(monitor=texto.split("\n"), **s.resumo())
    if not s.docs and s.anterior:                 # a pessoa ja saiu: guarda a ultima tela dela
        s.anterior[0].save(nome + "_anterior.png")
        if s.anterior[2]:
            s.anterior[2].save(nome + "_foto.png")
        d["anterior"] = s.anterior[1]
    with open(nome + ".json", "w", encoding="utf-8") as f:
        json.dump(d, f, ensure_ascii=False, indent=1)
    return nome


def main(segundos=None):
    s = Sessao(carregar())
    s.guardar = True
    est = {"ant": None, "f8": False, "f9": False, "adv": None}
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
            except (RuntimeError, OSError):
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
                    if not inspecao(im) or s.conferido or s.docs.get("registro", {}).get("confirmado"):
                        s.veredito = veredito(s, falhas, avisos, falta, urgente, cob)
                    atencao = any(x.startswith(ATENCAO) for x in avisos)
                    textos = montar(s.veredito, passos(s.veredito, falhas, avisos, s.pode_deter), falhas, avisos, falta, urgente,
                                    [n for n in s.docs if n != "registro"], cob)
                    t.mostrar(*textos, s.veredito[0] if s.veredito else None,
                              "#ff9988" if falhas or urgente else "#ffcc66" if atencao else "#eeeeee")
                    if not inspecao(im) and ("passaporte" not in s.docs or "pais" not in s.docs["passaporte"] or any("Letras" in a for a in avisos)):
                        guardar_amostra(im, est)
            est["ant"] = mesa
        except RuntimeError as e:
            t.mostrar(str(e))
        t.raiz.after(600, ciclo)

    tecla()
    ciclo()
    if segundos:
        t.raiz.after(int(segundos * 1000), lambda: (print(t.texto()), t.raiz.destroy()))
    t.raiz.mainloop()


if __name__ == "__main__":
    main(float(sys.argv[1]) if len(sys.argv) > 1 else None)
