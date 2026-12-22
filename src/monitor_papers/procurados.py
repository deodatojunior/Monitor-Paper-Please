"""Cartaz de procurados x rosto na cabine e foto do passaporte."""
import os
from PIL import Image
from .caminhos import RECURSOS
from .documentos import achar
from .rostos import bin_foto, zncc

M_PROC = Image.open(os.path.join(RECURSOS, "marcas", "procurados.png")).convert("RGB")
TONS_PROC = {(163, 163, 163), (86, 86, 86)}


def cartaz(im):
    """{numero: foto} dos procurados totalmente visiveis."""
    p = achar(im, M_PROC)
    out = {}
    if p:
        x, y = p[0] - 19, p[1] + 24
        for k in range(3):
            if y + 39 + 49 * k <= im.height:
                f = im.crop((x, y + 49 * k, x + 32, y + 39 + 49 * k))
                if {c for _, c in f.getcolors(2000)} <= TONS_PROC:
                    out[k + 1] = f
    return out


def parece_procurado(foto, inteira):
    """Cartaz x cabine. A foto do cartaz e menor que a do passaporte: cerca de 0,41 do tamanho da cabine."""
    f = bin_foto(foto).crop((6, 7, 26, 31))
    m = -1
    for e in (.40, .42):
        c = inteira.resize((round(inteira.width * e), round(inteira.height * e)), Image.BOX)
        def nota(x, y):
            return zncc(f, c.crop((x, y, x + 20, y + 24)))
        x0, x1, y0, y1 = c.width // 2 - 15, c.width // 2 - 5, 4, c.height - 24
        # procura de 2 em 2 e refina em volta dos quatro melhores
        g = sorted(((nota(x, y), x, y) for x in range(x0, x1 + 1, 2) for y in range(y0, y1 + 1, 2)), reverse=True)[:4]
        viz = {(x + i, y + j) for _, x, y in g for i in (-1, 0, 1) for j in (-1, 0, 1)}
        m = max([m, g[0][0]] + [nota(x, y) for x, y in viz if x0 <= x <= x1 and y0 <= y <= y1])
    return m


def foto_no_cartaz(foto, procurado):
    """Foto do passaporte x cartaz: e o mesmo desenho, reduzido a 80%."""
    b = bin_foto(foto).resize((32, 38), Image.BOX).crop((4, 4, 28, 34))
    g = bin_foto(procurado)
    return max(zncc(b, g.crop((4 + dx, 4 + dy, 28 + dx, 34 + dy))) for dy in range(-3, 5) for dx in range(-3, 4))


PROC_ROSTO, PROC_FOTO = .60, .70       # caso real 0,63 e 0,82; maximo de inocentes 0,56 e 0,59
