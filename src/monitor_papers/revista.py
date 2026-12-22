"""Foto da revista: sexo do corpo e contrabando."""
import os
from PIL import Image, ImageChops, ImageOps
from .caminhos import RECURSOS
from .documentos import achar

M_REV = Image.open(os.path.join(RECURSOS, "marcas", "revista.png")).convert("RGB")
CORPOS = {}
for _f in sorted(os.listdir(os.path.join(RECURSOS, "marcas"))):
    if _f.startswith("corpo_"):
        CORPOS[_f[6:-4]] = Image.open(os.path.join(RECURSOS, "marcas", _f)).convert("RGB")


def achar_revista(im):
    """Canto de cima da foto da revista, achado por qualquer um dos quatro cantos (a gaveta e os papeis cobrem alguns)."""
    v = ImageOps.flip(M_REV)
    for m, dx, dy in ((M_REV, 0, 0), (ImageOps.mirror(M_REV), 128, 0), (v, 0, 180), (ImageOps.mirror(v), 128, 180)):
        p = achar(im, m)
        if p and p[0] - dx >= 178 and p[1] - dy >= 104:
            return p[0] - dx, p[1] - dy
    return None


CORPO = {(30, 26, 19), (160, 139, 97), (208, 198, 177), (80, 70, 49)}


def contrabando(im):
    """Pixels de preto puro na foto da revista, longe do branco do cursor. O corpo e o fundo nunca usam preto.
    None se nao da para ver a foto. Caso real: objeto preso na coxa, 65 pixels."""
    p = achar_revista(im)
    if not p:
        return None
    c = im.crop((p[0] + 4, p[1] + 20, min(p[0] + 134, im.width), min(p[1] + 186, im.height)))
    cores = c.getcolors(30000)
    if sum(n for n, k in cores if k in CORPO) < .85 * c.width * c.height:    # papel por cima
        return None
    q = c.load()
    pretos = [(x, y) for y in range(c.height) for x in range(c.width) if q[x, y] == (0, 0, 0)]
    brancos = [(x, y) for y in range(c.height) for x in range(c.width) if q[x, y] == (255, 255, 255)]
    if brancos:
        x0, x1 = min(x for x, _ in brancos) - 3, max(x for x, _ in brancos) + 3
        y0, y1 = min(y for _, y in brancos) - 3, max(y for _, y in brancos) + 3
        pretos = [(x, y) for x, y in pretos if not (x0 <= x <= x1 and y0 <= y <= y1)]
    return len(pretos)


def revista(im):
    """None se nao ha revista visivel; senao (sexo ou None, pixels diferentes da referencia limpa mais proxima)."""
    p = achar_revista(im)
    if not p or p[1] + 175 > im.height or p[0] + 108 > im.width:
        return None
    c = im.crop((p[0] + 30, p[1] + 42, p[0] + 108, p[1] + 175))
    if len(c.getcolors(20000)) > 4 + 4:       # algo por cima (cursor, papel)
        return None
    difs = []
    for nome, ref in CORPOS.items():
        d = ImageChops.difference(c, ref).convert("L").point(lambda v: 255 if v > 8 else 0)
        difs.append((d.histogram()[255], nome[0]))       # F, F2...: outro tipo fisico do mesmo sexo
    n, sexo = min(difs)
    return (sexo if n < 1500 else None), n
