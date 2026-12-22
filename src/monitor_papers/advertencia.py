"""Le o papel rosa (DEMERITO) e guarda o caso junto com a pessoa que acabou de sair."""
import json, os, time
from PIL import Image
from .caminhos import RECURSOS, SAIDA
from .documentos import achar
from .gravacao import sem_travar
from .leitor import carregar, segmentos

MARCA = Image.open(os.path.join(RECURSOS, "marcas", "demerito.png")).convert("RGB")
ROSA, TINTA_ROSA = (243, 215, 230), (90, 85, 89)
MESA_VAZIA = {(25, 18, 18), (37, 27, 27), (50, 37, 37)}
PASTA = os.path.join(SAIDA, "advertencias")


def linha(im, caixa, fonte):
    """Texto com espacos ('?' = letra desconhecida ou coberta)."""
    m = {**fonte.get("caps", {}), **fonte.get("misto", {})}
    out, fim = "", None
    for a, b, k in segmentos(im, caixa, TINTA_ROSA):
        out += (" " if fim is not None and a - fim >= 3 else "") + m.get(k, "?")
        fim = b
    return out


def ler_papel(im, fonte):
    """(posicao, motivo) ou None se nao ha papel legivel na mesa."""
    p = achar(im, MARCA)
    if not p or p[1] + 37 > im.height:
        return None
    t = linha(im, (p[0] - 2, p[1] + 27, min(p[0] + 170, im.width), p[1] + 37), fonte)
    if sum(c.isalpha() for c in t) < 6 or t.count("?") * 3 > len(t):
        return None
    if p[1] + 46 <= im.height:                    # motivo comprido continua na segunda linha
        t2 = linha(im, (p[0] - 2, p[1] + 36, min(p[0] + 170, im.width), p[1] + 46), fonte)
        if sum(c.isalpha() for c in t2) >= 3 and t2.count("?") * 3 <= len(t2):
            t += " " + t2
    return p, (t[0].upper() + t[1:]).rstrip(". ")


class Papel:
    """Avisa uma vez por papel novo. Papel velho esquecido na mesa nao conta para a proxima pessoa."""

    def __init__(self):
        self.atual, self.quase, self.feito, self.vezes = None, None, None, 0

    def ver(self, im, fonte, anterior):
        """Motivo se um papel novo apareceu; senao None."""
        r = ler_papel(im, fonte)
        if not r:
            self.quase = None
            if self.atual:                        # sumiu mesmo ou so esta coberto?
                (x, y), _ = self.atual
                if {c for _, c in im.crop((x, y, x + MARCA.width, y + MARCA.height)).getcolors(2000)} <= MESA_VAZIA:
                    self.atual = None
            return None
        if r != self.quase:                       # precisa de duas leituras iguais: o papel entra deslizando
            self.quase, self.vezes = r, 1
            return None
        self.vezes += 1
        if "?" in r[1] and self.vezes < 6:        # cursor em cima do texto: espera sair
            return None
        velho, self.atual = self.atual, r
        if velho and (velho[1] == r[1] or velho[0] == r[0] and "?" in velho[1] + r[1]):            # o mesmo papel, parado ou arrastado
            return None
        chave = id(anterior), r[1]
        if chave == self.feito:
            return None
        self.feito = chave
        return r[1]


def nome_de(resumo):
    n = resumo.get("docs", {}).get("passaporte", {}).get("nome", "")
    return " ".join(reversed(n.split(","))) if "," in n else "pessoa sem passaporte lido"


@sem_travar
def gravar(im, motivo, anterior, pasta):
    os.makedirs(pasta, exist_ok=True)
    nome = os.path.join(pasta, time.strftime("%Y%m%d_%H%M%S"))
    im.save(nome + "_papel.png")
    if anterior:
        anterior[0].save(nome + ".png")
        if anterior[2]:
            anterior[2].save(nome + "_foto.png")
    with open(nome + ".json", "w", encoding="utf-8") as f:
        json.dump(dict(motivo=motivo, **(anterior[1] if anterior else {})), f, ensure_ascii=False, indent=1)
    return True


def guardar(im, motivo, anterior, pasta=PASTA):
    """Guarda papel, ultima tela, tela da foto e tudo o que foi lido. Devolve o texto para mostrar."""
    resumo = anterior[1] if anterior else {}
    fim = "Caso guardado em advertencias" if gravar(im, motivo, anterior, pasta) else "NÃO consegui guardar o caso"
    v = resumo.get("veredito")
    return (f"ADVERTÊNCIA: {motivo}\nPessoa: {nome_de(resumo)}\n"
            f"O monitor tinha dito: {': '.join(v) if v else 'nada (não li os documentos)'}\n{fim}")
