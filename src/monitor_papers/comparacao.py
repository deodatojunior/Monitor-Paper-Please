"""Acompanha o modo de inspecao: quando o jogo diz OS DADOS CONFEREM, descobre o que foi comparado.
Na inspecao tudo escurece, menos os dois itens escolhidos: quem mantem a cor original foi selecionado."""
import os
from PIL import Image
from .caminhos import RECURSOS
from .documentos import DOCS, P_PASS, achar
from .digitais import REGISTRO
from .leitor import TINTA, ler
from .rostos import CABINE, FUNDO, bin_foto

LETRA = (224, 233, 199)


def _modelo(nome):
    m = Image.open(os.path.join(RECURSOS, "marcas", nome + ".png")).convert("L")
    return [bytes(1 if v > 127 else 0 for v in m.crop((0, y, m.width, y + 1)).get_flattened_data()) for y in range(m.height)]


CONFEREM, ESCLARECIDA, DETECTADA = _modelo("conferem"), _modelo("esclarecida"), _modelo("detectada")


def _diz(im, modelo):
    m = bytes(c == LETRA for c in im.get_flattened_data())
    i = m.find(modelo[0])
    while i >= 0:
        if all(m[i + k * im.width:i + k * im.width + len(l)] == l for k, l in enumerate(modelo)):
            return True
        i = m.find(modelo[0], i + 1)
    return False


def conferem(im):
    """OS DADOS CONFEREM."""
    return _diz(im, CONFEREM)


def esclarecida(im):
    """DISCREPANCIA ESCLARECIDA: os dois itens sao diferentes, mas o jogo aceitou a explicacao."""
    return _diz(im, ESCLARECIDA)


def detectada(im):
    """DISCREPANCIA DETECTADA: o jogo concorda que ha algo errado e libera o botao QUESTIONAR."""
    return _diz(im, DETECTADA)


def cores_rosto(im):
    return {c for n, c in im.crop(CABINE).getcolors(20000) if n > 30 and c not in FUNDO}


def rosto_claro(im, cores):
    return bool(cores) and sum(n for n, c in im.crop(CABINE).getcolors(20000) if c in cores) > 1500


def campo_claro(im, tinta, tipo, fonte):
    """Texto do unico campo que ficou com a cor original; '' se nao ha ou se e um documento inteiro."""
    c = im.crop((178, 104, im.width, im.height))
    m = Image.frombytes("L", c.size, bytes(255 if v == tinta else 0 for v in c.get_flattened_data()))
    # o balao da selecao pega uma lasca da linha de baixo: fica so a faixa de fileiras com altura de letra
    faixas, ini = [], None
    for y in range(c.height + 1):
        tem = y < c.height and m.crop((0, y, c.width, y + 1)).getbbox()
        if tem and ini is None:
            ini = y
        elif not tem and ini is not None:
            faixas.append((ini, y))
            ini = None
    faixas = [f for f in faixas if f[1] - f[0] >= 5]
    if len(faixas) != 1 or faixas[0][1] - faixas[0][0] > 12:
        return ""
    y0, y1 = faixas[0]
    x = m.crop((0, y0, c.width, y1)).getbbox()
    cx = x[0], y0, x[2], y1
    return ler(im, (cx[0] + 178, cx[1] + 104, cx[2] + 178, cx[3] + 104), tinta, tipo, fonte)


def comparado(im, fonte, foto, cores, docs):
    """Conjunto do que o jogo confirmou nesta tela: foto, sexo, aparencia, altura, motivo, estadia."""
    if not conferem(im) and not esclarecida(im):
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
    # em Obristao a letra e clara, da cor do papel dos outros passaportes
    if rosto and any(campo_claro(im, t, "misto", fonte) in ("M", "F") for t in (TINTA, P_PASS)):
        out.add("sexo")
    return out


def nome_registro(im, fonte):
    """Nome do registro de digitais que o jogo acabou de dizer que confere com um documento, ou ''."""
    return campo_claro(im, REGISTRO[0], "misto", fonte).lower() if conferem(im) else ""


def nomes_esclarecidos(im, fonte, nomes):
    """Nomes que o jogo aceitou como sendo da mesma pessoa. nomes: {documento: nome}, como em regras.nomes_docs."""
    if not esclarecida(im):
        return set()
    lidos = {campo_claro(im, d["tinta"], d["tipo"], fonte).upper() for d in DOCS.values()}
    lidos |= {n + s for x in lidos if x.count(",") == 1 for s, n in [x.split(",")]}
    achados = {n.upper() for n in nomes.values()} & lidos
    return achados if len(achados) == 2 else set()


def resolvido(t, ok):
    """Este aviso ja foi respondido pelo jogo?"""
    return ("foto" in ok and any(x in t for x in ("ROSTO DIFERENTE", "FOTO DUVIDOSA", "Foto do passaporte ainda"))
            or "sexo" in ok and "passaporte diz SEXO" in t
            or "aparencia" in ok and "a licença diz" in t and ("rosto" in t)
            or "altura" in ok and t.removeprefix("CONFIRA: ").lower().startswith("altura")
            or "motivo" in ok and ("o motivo dito" in t or "a pessoa disse" in t and "estadia" not in t)
            or "estadia" in ok and ("a estadia dita" in t or "a pessoa disse" in t and "estadia" in t))
