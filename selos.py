"""Compara os selos dos documentos com os desenhos validos do livro de regras."""
import glob, os
from PIL import Image

AQUI = os.path.dirname(os.path.abspath(__file__))
# area: relativa a marca do documento (ver DOCS). papel: cores do documento sem selo. selo: cores do carimbo.
ONDE = {
    "licenca": dict(area=(-6, -84, 122, -34), borda=4,   # borda: linhas de cima com o recorte do papel
                    selo={(227, 117, 105), (188, 51, 69)},
                    papel={(215, 233, 210), (137, 103, 137), (105, 103, 137)}),
    "visto": dict(area=(-4, -64, 132, -4), selo={(161, 100, 225), (103, 51, 188), (146, 87, 216)},
                  papel={(233, 199, 211), (119, 103, 137), (204, 175, 192)}),
    "asilo": dict(area=(-67, -84, 83, -37), selo={(247, 111, 112), (202, 71, 80)},
                  papel={(253, 222, 223), (180, 157, 175), (164, 142, 160)}),
}


def modelos():
    out = {}
    for f in glob.glob(os.path.join(AQUI, "marcas", "selo_*.png")):
        im = Image.open(f).convert("L")
        nome = os.path.basename(f)[5:-4].rsplit("_", 1)[0]
        out.setdefault(nome, []).append((im.size, [v > 0 for v in im.get_flattened_data()]))
    return out


MODELOS = modelos()


def conferir_diplomatico(im, canto, pais):
    """'valido' ou None. As cores mudam por pais, entao aqui nunca se afirma que e falso."""
    x0, y0 = canto[0] + 92, canto[1] + 14
    if x0 < 178 or x0 + 57 > im.width or y0 < 104:
        return None
    c = im.crop((x0, y0, x0 + 57, y0 + 52))
    fundo = {(238, 238, 251), (154, 179, 168)}
    m = [v not in fundo for v in c.get_flattened_data()]
    for (w, h), mod in MODELOS.get("dip-" + pais, []):
        for oy in range(c.height - h + 1):
            for ox in range(c.width - w + 1):
                if sum(m[(oy + y) * c.width + ox + x] != mod[y * w + x] for y in range(h) for x in range(w)) <= 25:
                    return "valido"
    return None


def conferir(im, doc, pos):
    """'valido', 'falso', 'ausente' ou None (coberto: nao da para concluir)."""
    d = ONDE[doc]
    x0, y0, x1, y1 = (d["area"][0] + pos[0], d["area"][1] + pos[1], d["area"][2] + pos[0], d["area"][3] + pos[1])
    if x0 < 178 or y0 < 104 or x1 > im.width or y1 > im.height:
        return None
    c = im.crop((x0, y0, x1, y1))
    p = c.load()
    pts = [(x, y) for y in range(c.height) for x in range(c.width) if p[x, y] in d["selo"]]
    limpo = {k for _, k in c.crop((0, d.get("borda", 0), c.width, c.height)).getcolors(10000)} <= d["papel"] | d["selo"]
    if not pts:
        return "ausente" if limpo else None
    bx, by = min(x for x, _ in pts), min(y for _, y in pts)
    bw, bh = max(x for x, _ in pts) + 1 - bx, max(y for _, y in pts) + 1 - by
    if bx == 0 or by == 0 or bx + bw == c.width or by + bh == c.height:
        limpo = False                     # selo passa da area de busca: nao afirma nada
    mask = [p[bx + x, by + y] in d["selo"] for y in range(bh) for x in range(bw)]
    if any((bw, bh) == t and mask == m for t, m in MODELOS.get(doc, [])):
        return "valido"
    return "falso" if limpo else None
