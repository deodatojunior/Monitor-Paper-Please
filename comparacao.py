"""Acompanha o modo de inspecao: quando o jogo diz OS DADOS CONFEREM, descobre o que foi comparado.
Na inspecao tudo escurece, menos os dois itens escolhidos: quem mantem a cor original foi selecionado."""
import os
from PIL import Image
from documentos import AQUI, DOCS, achar
from leitor import TINTA, ler
from rostos import CABINE, FUNDO, bin_foto

LETRA = (224, 233, 199)
_m = Image.open(os.path.join(AQUI, "marcas", "conferem.png")).convert("L")
MODELO = [bytes(1 if v > 127 else 0 for v in _m.crop((0, y, _m.width, y + 1)).get_flattened_data()) for y in range(_m.height)]


def conferem(im):
    m = bytes(c == LETRA for c in im.get_flattened_data())
    i = m.find(MODELO[0])
    while i >= 0:
        if all(m[i + k * im.width:i + k * im.width + len(l)] == l for k, l in enumerate(MODELO)):
            return True
        i = m.find(MODELO[0], i + 1)
    return False


def cores_rosto(im):
    return {c for n, c in im.crop(CABINE).getcolors(20000) if n > 30 and c not in FUNDO}


def rosto_claro(im, cores):
    return bool(cores) and sum(n for n, c in im.crop(CABINE).getcolors(20000) if c in cores) > 1500


def campo_claro(im, tinta, tipo, fonte):
    """Texto do unico campo que ficou com a cor original; '' se nao ha ou se e um documento inteiro."""
    c = im.crop((178, 104, im.width, im.height))
    cx = Image.frombytes("L", c.size, bytes(255 if v == tinta else 0 for v in c.get_flattened_data())).getbbox()
    if not cx or cx[3] - cx[1] > 12:
        return ""
    return ler(im, (cx[0] + 178, cx[1] + 104, cx[2] + 178, cx[3] + 104), tinta, tipo, fonte)


def comparado(im, fonte, foto, cores, docs):
    """Conjunto do que o jogo confirmou nesta tela: foto, sexo, aparencia, altura, motivo, estadia."""
    if not conferem(im):
        return set()
    rosto, out = rosto_claro(im, cores), set()
    if rosto and foto and achar(im, foto.crop((8, 10, 32, 38))):
        out.add("foto")
    t = campo_claro(im, DOCS["licenca"]["tinta"], "caps", fonte)
    L = docs.get("licenca", {})
    for n in ("aparencia", "altura", "motivo", "estadia"):
        # altura e aparencia so se comparam com a pessoa; motivo e estadia, com o audio
        if t and L.get(n) == t:
            out.add(n)
    if rosto and campo_claro(im, TINTA, "misto", fonte) in ("M", "F"):
        out.add("sexo")
    return out


def resolvido(t, ok):
    """Este aviso ja foi respondido pelo jogo?"""
    return ("foto" in ok and any(x in t for x in ("ROSTO DIFERENTE", "FOTO DUVIDOSA", "Foto do passaporte ainda"))
            or "sexo" in ok and "passaporte diz SEXO" in t
            or "aparencia" in ok and "a licença diz" in t and ("rosto" in t)
            or "altura" in ok and t.removeprefix("CONFIRA: ").lower().startswith("altura")
            or "motivo" in ok and ("o motivo dito" in t or "a pessoa disse" in t and "estadia" not in t)
            or "estadia" in ok and ("a estadia dita" in t or "a pessoa disse" in t and "estadia" in t))
