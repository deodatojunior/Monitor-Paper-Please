"""Leitor exato da fonte bitmap do jogo: recorta letras por coluna e compara com modelos."""
import json, os
from PIL import Image

ARQ = os.path.join(os.path.dirname(os.path.abspath(__file__)), "fonte.json")
TINTA = (87, 72, 72)            # passaporte e livro de regras
TINTA_VAC = (101, 88, 114)      # cartao de vacinacao
TINTA_DATA = (66, 42, 28)       # relogio da cabine


def segmentos(im, caixa, tinta):
    """Lista de (x inicial, x final, chave) das letras da caixa."""
    c = im.crop(caixa)
    p = c.load()
    cols = [sum(1 << y for y in range(c.height) if p[x, y] == tinta) for x in range(c.width)]
    out, ini = [], None
    for x, v in enumerate(cols + [0]):
        if v and ini is None:
            ini = x
        elif not v and ini is not None:
            bloco = cols[ini:x]
            while not any(b & 1 for b in bloco):
                bloco = [b >> 1 for b in bloco]
            out.append((ini, x, "-".join(f"{b:x}" for b in bloco)))
            ini = None
    return out


def carregar():
    if os.path.exists(ARQ):
        with open(ARQ, encoding="utf-8") as f:
            return json.load(f)
    return {}


def ler(im, caixa, tinta, tipo, fonte):
    """Texto sem espacos; '?' para letra desconhecida."""
    m = dict(fonte.get(tipo, {}))
    if tipo in ("misto", "caps"):   # mesma altura de letra: um completa o outro
        m = {**fonte.get("caps" if tipo == "misto" else "misto", {}), **m}
    return "".join(m.get(k, "?") for _, _, k in segmentos(im, caixa, tinta))
