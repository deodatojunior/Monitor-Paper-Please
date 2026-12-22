"""O que se sabe da pessoa que esta na cabine."""
import difflib
from . import advertencia
from .comparacao import comparado, cores_rosto, detectada, nome_registro, nomes_esclarecidos, resolvido
from .digitais import ler_registro
from .documentos import M_DETER, M_TEMPORARIO, achar, balanca, inspecao, ler_tela, relogio
from .entrevista import Entrevista
from .gravacao import guardar_ultima
from .pessoa import Rostos
from .regras import REVISTAR, nomes_docs, verificar
from .rostos import foto_passaporte, rosto_cabine


class Sessao:
    """Acumula o que foi lido da pessoa atual, mesmo que os papeis se cubram."""

    def __init__(self, fonte):
        self.fonte, self.docs, self.pessoa, self.res = fonte, {}, None, None
        self.rostos, self.entrevista, self.desde = Rostos(), Entrevista(), None
        self.tela = self.tela_foto = self.anterior = None
        self.vazia, self.ult = 0, None           # quadros seguidos sem ninguem; ultimo quadro visto
        self.papel, self.veredito = advertencia.Papel(), None
        self.temporario = self.pode_deter = False
        self.detectada = False                   # o jogo mostra DISCREPANCIA DETECTADA agora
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
        self.detectada = inspecao(im) and detectada(im)
        if inspecao(im):
            self.conferido |= comparado(im, self.fonte, self.rostos.foto, self.cores, self.docs)
            n = nome_registro(im, self.fonte)
            if n:                                 # a perna do y some no balao: vale o nome conhecido mais parecido
                r = self.docs.get("registro", {})
                conhecidos = [x.lower() for x in [r.get("nome"), r.get("alt"), *nomes_docs(self.docs).values()] if x]
                n = (difflib.get_close_matches(n, conhecidos, 1, .9) or [n])[0]
            if n and self.res:                    # o jogo confirmou o nome: vale mais que a minha leitura
                self.docs.setdefault("registro", {})["confirmado"] = n
                self.res = [x for x in self.res[0] if not (x.startswith("Nome fora do registro") and n.upper() in x)], self.res[1]
            E = nomes_esclarecidos(im, self.fonte, nomes_docs(self.docs))
            if E and self.res:
                self.docs.setdefault("registro", {})["esclarecidos"] = sorted(E)
                self.res = self.sem_nomes(self.res)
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
            self.docs["registro"]["digitais"] = "iguais" if min(self.rostos.dedos) >= .9 else "diferentes" if self.rostos.outra_pessoa() else "duvidosas"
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

    def sem_nomes(self, res):
        """Refaz so a parte dos nomes: na inspecao a data e o peso nao aparecem para conferir o resto."""
        so_nomes = lambda x: x.startswith(("Nome ", "CONFIRA: a diferença de nome", "CONFIRA: nome no registro", "CONFIRA: não consegui ler os nomes"))
        falhas, avisos = verificar(self.docs, None, "")
        return ([x for x in res[0] if not so_nomes(x)] + [x for x in falhas if so_nomes(x)],
                [x for x in res[1] if not so_nomes(x)] + [x for x in avisos if so_nomes(x)])

    def filtrar(self, res):
        """Tira os avisos que o proprio jogo ja respondeu com OS DADOS CONFEREM."""
        if not res or not self.conferido:
            return res
        avisos = [x for x in res[1] if not resolvido(x, self.conferido) and not x.startswith("O jogo confirmou")]
        nomes = dict(foto="foto", sexo="sexo", aparencia="aparência", altura="altura", motivo="motivo", estadia="estadia")
        return res[0], avisos + ["O jogo confirmou que confere: " + ", ".join(nomes[n] for n in nomes if n in self.conferido)]
