"""Digitais colhidas x registro de identidades. Compara o desenho interno das linhas, nao o contorno da mancha."""
import os
from PIL import Image
from documentos import AQUI, achar
from leitor import ler

M_COLHIDA = Image.open(os.path.join(AQUI, "marcas", "digitais_colhida.png")).convert("RGB")
M_REGISTRO = Image.open(os.path.join(AQUI, "marcas", "digitais_registro.png")).convert("RGB")
# tinta, tons de papel, deslocamento do primeiro dedo em relacao a marca
M_ASILO = Image.open(os.path.join(AQUI, "marcas", "asilo.png")).convert("RGB")
COLHIDA = (32, 32, 32), {(223, 216, 234), (224, 217, 235), (97, 83, 82)}, (-30, 9)
REGISTRO = (90, 85, 89), {(210, 228, 244), (210, 229, 245)}, (1, 34)
ASILO = (125, 109, 121), {(253, 222, 223)}, (-61, 38), 28, 27     # passo entre dedos e largura util
L, A = 30, 32


def dedos(im, marca, regra):
    """Os cinco dedos como matrizes de tinta, ou None se algo cobre o papel."""
    p = achar(im, marca)
    if not p:
        return None
    tinta, papel, (dx, dy), passo, larg = (*regra, 32, L)[:5]
    x, y = p[0] + dx, p[1] + dy
    if x < 178 or y + A > im.height or x + 4 * passo + larg > im.width:
        return None
    out = []
    for k in range(5):
        c = im.crop((x + passo * k, y, x + passo * k + larg, y + A))
        if not {v for _, v in c.getcolors(2000)} <= papel | {tinta}:
            return None
        px = c.load()
        out.append([[i < larg and px[i, j] == tinta for i in range(L)] for j in range(A)])
    return out


def _miolo(m):
    """Por linha, o intervalo dentro da mancha, sem as bordas."""
    r = []
    for linha in m:
        t = [i for i, v in enumerate(linha) if v]
        r.append((t[0] + 3, t[-1] - 3) if t else (1, 0))
    return r


def iguais(a, b):
    """Fracao de pontos iguais no miolo dos dedos, no melhor alinhamento."""
    ma, mb, melhor = _miolo(a), _miolo(b), 0

    def centro(m):
        t = [i for linha in m for i, v in enumerate(linha) if v]
        return sum(t) / max(1, len(t))
    cx = round(centro(b) - centro(a))
    for dy in range(-3, 4):
        for dx in range(cx - 3, cx + 4):
            ok = n = 0
            for y in range(5, 27):
                v = y + dy
                if not 0 <= v < A:
                    continue
                for x in range(max(ma[y][0], mb[v][0] - dx), min(ma[y][1], mb[v][1] - dx) + 1):
                    n += 1
                    ok += a[y][x] == b[v][x + dx]
            if n >= 80:
                melhor = max(melhor, ok / n)
    return melhor


def comparar(colhida, registro):
    """Lista com a semelhanca de cada dedo."""
    return [iguais(a, b) for a, b in zip(colhida, registro)]


# ---- nomes do registro ----
NENHUM = "nenhumnomealternativo"


def _bate(cols, nome, fonte, k):
    """As colunas de uma linha com a fileira k apagada podem ser este nome?"""
    letras = {}
    for t in ("misto", "caps"):
        for chave, ch in fonte.get(t, {}).items():
            letras.setdefault(ch.lower(), set()).add(chave)
    mask, n = ~(1 << k), len(nome)
    formas = [{tuple(c for c in ((int(h, 16) << d) & mask for h in ch.split("-")) if c)
               for ch in letras.get(l, ()) for d in range(5)} for l in nome]
    pos = {0}
    for f in formas:
        pos = {j + len(g) for j in pos for g in f if g and tuple(cols[j:j + len(g)]) == g}
    return n > 0 and len(cols) in pos


def ler_registro(im, fonte, candidatos=()):
    """{'nome', 'alt'} em minusculas e sem espacos; alt = '' se nao ha nome alternativo. None se coberto.
    O papel as vezes vem com uma fileira de pontos apagada (o rotulo NOME mostra qual). Ai o resto da linha e comparado
    com os candidatos (nomes dos documentos); se nenhum servir, ou mais de um, {'ilegivel'}."""
    p = achar(im, M_REGISTRO)
    if not p or p[0] + 165 > im.width or p[1] + 32 > im.height:
        return None
    tinta, papel, _ = REGISTRO
    if not {c for _, c in im.crop((p[0], p[1] + 10, p[0] + 160, p[1] + 31)).getcolors(2000)} <= papel | {tinta}:
        return None
    q, out = im.load(), []
    for y, topo, extra in ((9, 12, ()), (20, 22, (NENHUM,))):     # 11 fileiras: cabe a perna do g, j, p, q, y
        apagadas = [k for k in range(6) if not any(q[p[0] + x, p[1] + topo + k] == tinta for x in range(24))]
        t = ler(im, (p[0] + 48, p[1] + y, p[0] + 160, p[1] + y + 11), tinta, "misto", fonte).lower()
        if not apagadas and t and "?" not in t:
            out.append(t)
            continue
        cols = [sum(1 << k for k in range(9) if q[p[0] + x, p[1] + topo + k] == tinta) for x in range(48, 160)]
        cols = [c for c in cols if c]
        serve = {c for c in {*(x.lower() for x in candidatos), *extra}
                 if len(apagadas) <= 1 and any(_bate(cols, c, fonte, k) for k in apagadas or (6, 7, 8))}
        if len(serve) != 1:
            return dict(ilegivel="sim")
        out.append(serve.pop())
    return dict(nome=out[0], alt="" if out[1].startswith("nenhum") else out[1])
