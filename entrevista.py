"""Le as respostas da entrevista (baloes de fala e audio transcrito) e compara com a licenca."""
import os, re
from PIL import Image
from documentos import AQUI, achar
from leitor import TINTA, ler

BALAO = (237, 224, 216)
PAPEL = (210, 237, 236)
TINTA_FALA = (52, 53, 63)
PERGUNTAS = {n: Image.open(os.path.join(AQUI, "marcas", f"pergunta_{n}.png")).convert("RGB") for n in ("motivo", "estadia")}

MOTIVOS = [("TRÁFEGO", ("tráfego", "passagem", "passando", "cruzar", "atravess", "trânsito", "transito")),
           ("TRABALHO", ("trabalh", "emprego")),
           ("VISITA", ("visit", "parente", "amigo", "família", "turis")),
           ("IMIGRAR", ("imigr", "memud", "mudar", "morar", "viveraqui", "vivercom")),
           ("ASILO", ("asilo",)), ("DIPLOMACIA", ("diplom", "embaixad"))]
NUM = dict(um=1, uma=1, dois=2, duas=2, três=3, tres=3, quatro=4, cinco=5, seis=6, sete=7, oito=8, nove=9, dez=10,
           onze=11, doze=12, treze=13, quatorze=14, catorze=14, quinze=15, vinte=20, trinta=30, quarenta=40,
           quarentaeoito=48, sessenta=60, noventa=90)
UNI = dict(dia=1, semana=7, mês=30, mes=30, ano=360)
RE_T = re.compile("(" + "|".join(sorted(NUM, key=len, reverse=True)) + r"|\d+)(dia|semana|mês|mes|ano)")
SEMPRE = ("sempre", "vitalíci", "permanent", "restodavida", "definitiv")


def contem(t, p):
    """p aparece em t; '?' (letra nao aprendida) casa com qualquer uma, ate um terco da palavra."""
    for i in range(len(t) - len(p) + 1):
        j = t[i:i + len(p)]
        if j == p or j.count("?") * 3 <= len(p) and all(a in (b, "?") for a, b in zip(j, p)):
            return True
    return False


def motivo(t):
    t = t.lower()
    return next((m for m, ps in MOTIVOS if any(contem(t, p) for p in ps)), None)


# respostas sem numero. "Algumas semanas" x 1 MES: o jogo respondeu "os dados conferem" (Herny Bahus). As outras sao suposicao.
VAGO = {"algumassemanas": (21, 31), "poucassemanas": (21, 31), "algunsdias": (2, 14), "poucosdias": (2, 14),
        "algunsmeses": (60, 180), "poucosmeses": (60, 180)}


def vago(t):
    return any(contem(t.lower(), s) for s in VAGO)


def dias(t):
    """(minimo, maximo) de dias, ou None. Vitalicia vale 99999."""
    t = t.lower().rstrip(".")
    if any(contem(t, s) for s in SEMPRE):
        return 99999, 99999
    if contem(t, "amanhã"):
        return 1, 2
    if contem(t, "meioano"):
        return 180, 180
    for s, faixa in VAGO.items():
        if contem(t, s):
            return faixa
    m = RE_T.search(t)
    if not m:
        c = {NUM[n] * v for n in NUM for u, v in UNI.items() if "?" in t and contem(t, n + u)}
        return (min(c), max(c)) if len(c) == 1 else None
    n = (int(m[1]) if m[1].isdigit() else NUM[m[1]]) * UNI[m[2]]
    return n, n


def combina(a, b):
    """8 semanas = 2 meses, 12 semanas = 3 meses: folga de 10%."""
    f = max(a[1], b[1]) * .1
    return a[0] <= b[1] + f and b[0] <= a[1] + f


def baloes(im, lado="direita"):
    """Caixas dos baloes: os da pessoa encostam na direita da cabine, os do inspetor na esquerda."""
    out, y, p = [], 104, im.load()
    bx, passo = (174, -1) if lado == "direita" else (3, 1)
    while y < 204:
        y1 = y
        while y1 < 206 and p[bx, y1] == BALAO:
            y1 += 1
        if y1 - y >= 9:
            x = bx
            while 0 <= x < 178 and p[x, y + 1] == BALAO:
                x += passo
            out.append((x + 1, y, 177, y1) if passo < 0 else (0, y, x, y1))
        y = y1 + 1
    return out


def respostas(im, fonte):
    """[(pergunta ou None, texto)] do que esta na tela."""
    out = []
    for cx in baloes(im):
        t = ler(im, cx, TINTA_FALA, "fala", fonte)
        # balao ainda aparecendo comeca cortado: so vale com maiuscula no inicio e ponto no fim
        if len(t) > 3 and (t[0].isupper() or t[0] == "p") and t[-1] in ".!":
            out.append((None, t))
    for n, m in PERGUNTAS.items():
        p = achar(im, m)
        if p:
            cx = (p[0], p[1] + 11, min(p[0] + 129, im.width), p[1] + 20)
            if cx[3] <= im.height and {c for _, c in im.crop(cx).getcolors(2000)} <= {PAPEL, TINTA}:
                t = ler(im, cx, TINTA, "trans", fonte)
                if t:
                    out.append((n, t))
    return out


class Entrevista:
    def __init__(self):
        self.motivo = self.estadia = None         # texto da resposta

    def ouvir(self, im, fonte):
        for perg, t in respostas(im, fonte):
            if perg == "motivo" or perg is None and motivo(t) and not dias(t):
                self.motivo = t
            elif perg == "estadia" or perg is None and dias(t):
                self.estadia = t

    def avisos(self, docs):
        a, L = [], docs.get("licenca", {})
        if self.motivo and L.get("motivo"):
            d, l = motivo(self.motivo), motivo(L["motivo"]) or L["motivo"]
            if d and d != l:
                a.append(f"CONFIRA: a pessoa disse {d}, mas a licença diz {L['motivo']}")
            elif not d:
                a.append(f"Não entendi o motivo dito ({self.motivo}). A licença diz {L['motivo']}")
        if self.estadia and L.get("estadia"):
            d, l = dias(self.estadia), dias(L["estadia"])
            if d and l and not combina(d, l):
                a.append(f"CONFIRA: a pessoa disse '{self.estadia}', mas a licença diz estadia {L['estadia']}"
                         + (". Resposta vaga: aponte as duas, o jogo diz se conferem" if vago(self.estadia) else ""))
            elif not d or not l:
                a.append(f"Não entendi a estadia dita ({self.estadia}). A licença diz {L['estadia']}")
        falta = [n for n, v in (("motivo", self.motivo), ("estadia", self.estadia)) if not v]
        if motivo(L.get("motivo", "")) == "IMIGRAR" and "estadia" in falta:
            falta.remove("estadia")            # imigrante: estadia e vitalicia, nem sempre ha essa resposta
        if L and falta:
            a.append(f"Entrevista ainda não lida ({', '.join(falta)}): abra o áudio transcrito")
        return a
