"""Cabelo e altura medidos na cabine, para comparar com a licenca."""
import re
from .rostos import BALAO, FUNDO

CABELOS = {(61, 80, 67), (58, 50, 80), (66, 82, 98), (87, 43, 19), (91, 41, 24), (67, 36, 36)}


def calvicie(cena):
    """Fracao escura no alto da cabeca (cabelo)."""
    c = cena.crop((24, 0, 36, 50))
    p = c.load()
    topo = next((y for y in range(50) if sum(p[x, y] < 128 for x in range(12)) >= 4), None)
    if topo is None or topo > 25:
        return None
    return sum(p[x, y] < 128 for y in range(topo + 2, topo + 8) for x in range(12)) / 72


def cabelo_lateral(cena):
    """Maior faixa de cabelo do lado de fora do rosto em quatro alturas perto do queixo; None se nao da para medir."""
    n = {c: k for k, c in cena.getcolors(20000) if c in CABELOS}
    if not n:
        return None
    cor, p = max(n, key=n.get), cena.load()
    topo = next((y for y in range(cena.height) if sum(p[x, y] == cor for x in range(cena.width)) >= 6), 99)
    if topo + 54 >= cena.height:
        return None
    out = []
    for y in range(topo + 45, topo + 55, 3):
        m = 0
        for lado in (range(cena.width), range(cena.width - 1, -1, -1)):
            k = 0
            for x in lado:
                if p[x, y] in FUNDO:
                    if k:
                        break
                    continue
                if p[x, y] != cor:
                    break
                k += 1
            m = max(m, k)
        out.append(m)
    return out


def legivel(ap):
    """'CABELOCOMPRIDO' -> 'CABELO COMPRIDO'."""
    return re.sub(r"^CABELO(COM(?!PRIDO)|CURTO)?(?=.)", lambda m: "CABELO " + (m[1] + " " if m[1] else ""), ap).replace("TESTAA", "TESTA A").replace("CHANELA", "CHANEL A").replace("CABEÇA", "CABEÇA ").replace("DOPESO", " DO PESO").strip()


def altura_regua(im):
    """Altura em cm do alto da cabeca (com cabelo ou chapeu) na regua da cabine; None se nao da para medir."""
    if any(im.getpixel((x, y)) != (25, 18, 18) for x in (16, 20, 24) for y in (112, 123, 134)):
        return None                       # regua fora do lugar conhecido ou coberta
    c = im.crop((50, 104, 130, 200))
    if any(k == BALAO and n > 10 for n, k in c.getcolors(20000)):
        return None
    p = c.load()
    t = next((y for y in range(2, 96) if sum(p[x, y] not in FUNDO for x in range(80)) >= 6), None)
    return None if t is None else 190 - (t + 104 - 112) * 10 / 11
