"""Rosto na cabine x foto do passaporte e da garantia de asilo."""
from PIL import Image, ImageChops, ImageOps, ImageStat
from .documentos import MARCAS, MARCAS_PAIS, PAISES, achar, achar_canto

BALAO = (237, 224, 216)
CABINE = (30, 108, 150, 207)
# canto superior esquerdo da foto (40x48), relativo a marca NASC ou ao canto do documento
FOTO_MARCA = {"ARSTOTZKA": (-41, 0), "REPUBLIA": (77, -2), "FED.UNIDA": (-42, 0), "KOLECHIA": (-42, 0)}
FOTO_CANTO = {"impor": (9, 96), "antegria": (83, 88), "obristao": (84, 107)}
TONS = {(162, 148, 144), (87, 72, 72)}


def foto_passaporte(im):
    """Recorte da foto se estiver toda visivel."""
    p = achar(im, MARCAS["passaporte"])
    pos = None
    if p:
        for pais, v in PAISES.items():
            m = MARCAS_PAIS[pais]
            x, y = v["marca"][0] + p[0] - 384, v["marca"][1] + p[1] - 220
            if im.crop((x, y, x + m.width, y + m.height)).tobytes() == m.tobytes():
                pos = p[0] + FOTO_MARCA[pais][0], p[1] + FOTO_MARCA[pais][1]
    if not pos:
        for n, (dx, dy) in FOTO_CANTO.items():
            c = achar_canto(im, n)
            if c:
                pos = c[0] + dx, c[1] + dy
    if not pos or pos[0] < 178 or pos[1] < 104:
        return None
    f = im.crop((*pos, pos[0] + 40, pos[1] + 48))
    fora = sum(n for n, c in f.getcolors(2000) if c not in TONS)
    return f if fora <= 3 else None


def foto_asilo(im):
    """Foto da garantia de asilo (60x72) em preto e branco, se estiver toda visivel."""
    p = achar(im, MARCAS["asilo"])
    if not p or p[0] - 62 < 178 or p[1] - 37 < 104 or p[1] + 35 > im.height:
        return None
    f = im.crop((p[0] - 62, p[1] - 37, p[0] - 2, p[1] + 35))
    if sum(n for n, c in f.getcolors(5000) if c not in {(180, 157, 175), (125, 109, 121)}) > 6:
        return None
    return f.convert("L").point(lambda v: 255 if v > 140 else 0)


def parece_asilo(foto, inteira):
    """Garantia x cabine, a 0,75 do tamanho. No caso real a foto veio espelhada, entao vale o melhor dos dois lados."""
    c = inteira.resize((round(inteira.width * .75), round(inteira.height * .75)), Image.BOX)
    m, x0 = -1, c.width // 2 - 16
    for f in (foto, ImageOps.mirror(foto)):
        t = f.crop((14, 20, 46, 60))
        m = max([m] + [zncc(t, c.crop((x, y, x + 32, y + 40))) for x in range(x0 - 5, x0 + 6) for y in range(16, c.height - 39)])
    return m


def rosto_cabine(im):
    c = im.crop(CABINE)
    if any(k == BALAO and n > 40 for n, k in c.getcolors(20000)):
        return None                       # balao de fala na frente
    return c


FUNDO = {(25, 18, 18), (37, 27, 27), (50, 37, 37)}


def binario(cena):
    """Fundo e pele claros, cabelo e tracos escuros, como nas fotos do jogo."""
    px = list(cena.get_flattened_data())
    lum = list(cena.convert("L").get_flattened_data())
    pessoa = sorted(l for l, c in zip(lum, px) if c not in FUNDO)
    if len(pessoa) < 500:
        return None
    corte = (pessoa[0] + pessoa[int(len(pessoa) * .97)]) / 2
    out = Image.new("L", cena.size)
    out.putdata([255 if c in FUNDO or l > corte else 0 for l, c in zip(lum, px)])
    return out


def bin_foto(foto):
    return foto.convert("L").point(lambda v: 255 if v > 110 else 0)


def zncc(a, b):
    sa, sb = ImageStat.Stat(a), ImageStat.Stat(b)
    va, vb = sa.stddev[0], sb.stddev[0]
    if va < 25 or vb < 25:
        return -1
    ab = ImageStat.Stat(ImageChops.multiply(a, b)).mean[0] * 255
    return (ab - sa.mean[0] * sb.mean[0]) / (va * vb)


def meia_cena(im):
    r = rosto_cabine(im)
    b = r and binario(r)
    return b and b.resize((60, 50), Image.BOX)


FOTO_OK = .60


def parece_foto(foto, cena):
    """Foto do passaporte x cabine: alinhamento quase fixo, entao procura so perto dele."""
    f = bin_foto(foto).crop((8, 14, 32, 40))
    return max(zncc(f, cena.crop((x, y, x + 24, y + 26))) for x in range(16, 21) for y in range(12, 25))
