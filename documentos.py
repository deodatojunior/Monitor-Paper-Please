"""Localiza os documentos na mesa e le seus campos."""
import os
from datetime import date
from PIL import Image
from leitor import *
import selos

AQUI = os.path.dirname(os.path.abspath(__file__))
TINTA_ID = (61, 57, 77)
P_PASS, P_VAC, P_ID = (237, 224, 216), (234, 223, 128), (217, 189, 247)
# marca: posicao de referencia. campo: caixa na captura de referencia
DOCS = {
    "passaporte": dict(ref=(384, 220), tinta=TINTA, tipo="misto", papel={P_PASS}, campos={
        "nascimento": (401, 219, 459, 227),
        "sexo": (401, 227, 459, 235), "cidade": (401, 235, 460, 244),
        "validade": (401, 244, 459, 251)}),
    "visto": dict(ref=(388, 203), tinta=(137, 106, 103), tipo="caps", papel={(233, 199, 211)}, campos={
        "nome": (412, 200, 516, 209), "ramo": (412, 215, 516, 224), "validade": (412, 230, 516, 239)}),
    "licenca": dict(ref=(438, 198), tinta=(105, 103, 137), tipo="caps", papel={(215, 233, 210)}, campos={
        "nome": (438, 164, 553, 173), "nacionalidade": (437, 187, 492, 195), "numero": (500, 187, 558, 195),
        "motivo": (437, 208, 492, 217), "estadia": (500, 209, 554, 217), "altura": (437, 231, 492, 240),
        "peso": (500, 231, 554, 240), "aparencia": (437, 253, 554, 261), "validade": (500, 275, 554, 283)}),
    "vacina": dict(ref=(217, 205), tinta=TINTA_VAC, tipo="caps", papel={P_VAC, (120, 80, 66)}, campos={
        "nome": (210, 189, 324, 199), "numero": (243, 202, 315, 212),
        "data1": (219, 234, 257, 243), "vacina1": (262, 230, 318, 243),
        "data2": (219, 246, 257, 255), "vacina2": (262, 244, 318, 255),
        "data3": (219, 258, 257, 267), "vacina3": (262, 256, 318, 267)}),
    "identidade": dict(ref=(479, 213), tinta=TINTA_ID, tipo="ident", papel={P_ID, (178, 156, 204)}, campos={
        "sobrenome": (480, 192, 553, 199), "prenome": (480, 200, 553, 207),
        "nascimento": (504, 212, 553, 219), "altura": (504, 222, 553, 229),
        "peso": (504, 232, 553, 240),
        "distrito": (437, 184, 553, 189, "faixa")}),      # texto claro em faixa escura
    "asilo": dict(ref=(279, 199), tinta=(125, 109, 121), tipo="caps", papel={(253, 222, 223)}, campos={
        "prenome": (279, 164, 355, 173), "sobrenome": (279, 174, 355, 181), "pais": (296, 188, 354, 197),
        "numero": (296, 198, 355, 205), "nascimento": (296, 207, 354, 214), "altura": (296, 216, 354, 223),
        "peso": (296, 225, 354, 234), "validade": (278, 274, 332, 282)}),
}
# nome e numero mudam de lugar conforme o pais; posicoes relativas ao passaporte de referencia
PAISES = {
    "ARSTOTZKA": dict(marca=(409, 254), campos={
        "nome": (341, 208, 459, 219), "numero": (341, 268, 402, 277, "caps")}),
    "REPUBLIA": dict(marca=(384, 258), campos={
        "nome": (382, 207, 500, 217), "numero": (428, 269, 502, 277, "caps")}),
    "KOLECHIA": dict(marca=(393, 199), campos={
        "nome": (339, 210, 459, 220), "numero": (395, 260, 459, 268, "caps")}),
    "FED.UNIDA": dict(marca=(363, 201), campos={
        "nome": (339, 212, 459, 220), "numero": (400, 261, 459, 269, "caps")}),
}
CINZA = (162, 148, 144)
T_DIP = (122, 128, 141)
# Documentos achados pelos cantos/desenhos (sem depender do idioma). Coordenadas a partir do canto do documento.
CANTOS = {
    "impor": dict(doc="passaporte", pais="IMPOR", tam=(130, 162), tinta=TINTA, papel={P_PASS, CINZA}, tipo="misto", campos={
        "nome": (6, 84, 120, 94), "nascimento": (68, 96, 118, 103), "sexo": (68, 105, 118, 111),
        "cidade": (68, 112, 118, 121), "validade": (68, 121, 118, 127), "numero": (60, 145, 121, 152, "caps")}),
    "obristao": dict(doc="passaporte", pais="OBRISTÃO", tam=(130, 162), tinta=P_PASS, papel={CINZA}, tipo="misto", campos={
        "nome": (6, 97, 126, 106, "misto", TINTA, {P_PASS}), "nascimento": (26, 110, 80, 117), "sexo": (26, 119, 80, 125),
        "cidade": (26, 126, 80, 135), "validade": (26, 135, 80, 142), "numero": (8, 147, 70, 154, "caps")}),
    "antegria": dict(doc="passaporte", pais="ANTEGRIA", tam=(130, 162), tinta=TINTA, papel={P_PASS, CINZA}, tipo="misto", campos={
        "nascimento": (25, 99, 80, 107), "sexo": (25, 109, 80, 116), "cidade": (25, 117, 80, 126),
        "validade": (25, 127, 80, 135), "nome": (6, 137, 126, 147), "numero": (58, 148, 127, 156, "caps")}),
    "diplomatica": dict(doc="diplomatica", tam=(150, 200), tinta=T_DIP, papel={(238, 238, 251), (154, 179, 168)}, tipo="caps", campos={
        "pais": (32, 2, 104, 12), "nome": (40, 97, 145, 107), "numero": (45, 109, 145, 119),
        "acesso1": (19, 150, 142, 159), "acesso2": (19, 159, 142, 168), "acesso3": (19, 168, 142, 177)}),
}
POS_CANTO = {"a": lambda w, h: (0, h - 8), "b": lambda w, h: (0, 0), "c": lambda w, h: (w - 8, h - 8)}
MARCAS_CANTO = {}
for _n, _d in CANTOS.items():
    for _k in ("a", "b") if _n == "diplomatica" else ("a", "b", "c"):
        _p = {"a": (105, 0), "b": (10, 0)}[_k] if _n == "diplomatica" else POS_CANTO[_k](*_d["tam"])
        MARCAS_CANTO[_n, _k] = (Image.open(os.path.join(AQUI, "marcas", f"canto_{_n}_{_k}.png")).convert("RGB"), _p)


def achar_canto(im, nome):
    for (n, _), (marca, (mx, my)) in MARCAS_CANTO.items():
        p = achar(im, marca) if n == nome else None
        if p:
            return p[0] - mx, p[1] - my
    return None


def ler_cantos(im, fonte, out):
    for nome, d in CANTOS.items():
        p = achar_canto(im, nome)
        if not p:
            continue
        lido = out[d["doc"]] = {"pais": d["pais"]} if "pais" in d else {}
        for campo, (x0, y0, x1, y1, *e) in d["campos"].items():
            tipo, tinta, papel = (e + [d["tipo"], d["tinta"], d["papel"]][len(e):])
            # o texto pode estar 1 pixel fora do previsto (muda com o idioma): fica a leitura sem '?'
            for dy in (0, 1, -1):
                cx = (x0 + p[0], y0 + p[1] + dy, x1 + p[0], y1 + p[1] + dy)
                if cx[0] < 178 or cx[1] < 104 or cx[2] > im.width or cx[3] > im.height:
                    continue
                if {c for _, c in im.crop(cx).getcolors(10000)} <= papel | {tinta}:
                    t = ler(im, cx, tinta, tipo, fonte)
                    if campo not in lido or ("?" in lido[campo] and "?" not in t):
                        lido[campo] = t
        if nome == "diplomatica" and lido.get("pais"):
            v = selos.conferir_diplomatico(im, p, lido["pais"])
            if v:
                lido["selo"] = v


MARCAS_PAIS = {n: Image.open(os.path.join(AQUI, "marcas", f"pais_{n}.png")).convert("RGB") for n in PAISES}
MARCAS = {n: Image.open(os.path.join(AQUI, "marcas", n + ".png")).convert("RGB") for n in DOCS}


M_TEMPORARIO = Image.open(os.path.join(AQUI, "marcas", "temporario.png")).convert("RGB")      # papel para recusar quem nao tem passaporte

M_DETER = Image.open(os.path.join(AQUI, "marcas", "botao_deter.png")).convert("RGB")      # so aparece quando o jogo confirma a discrepancia


def achar(im, marca):
    """Posicao exata da marca na mesa, ou None."""
    w = im.width * 3
    dados, m = im.tobytes(), marca.tobytes()
    mw = marca.width * 3
    linhas = [m[i * mw:(i + 1) * mw] for i in range(marca.height)]
    pos = dados.find(linhas[0])
    while pos >= 0:
        x = pos % w
        if x % 3 == 0 and x // 3 >= 178 and x + mw <= w:
            if all(dados[pos + i * w:pos + i * w + mw] == l for i, l in enumerate(linhas)):
                return x // 3, pos // w
        pos = dados.find(linhas[0], pos + 1)
    return None


def ler_tela(im, fonte):
    """{documento: {campo: texto}}; campo coberto fica de fora."""
    out = {}
    for nome, d in DOCS.items():
        p = achar(im, MARCAS[nome])
        if not p:
            continue
        dx, dy = p[0] - d["ref"][0], p[1] - d["ref"][1]
        out[nome] = {}
        campos = dict(d["campos"])
        if nome in selos.ONDE:
            v = selos.conferir(im, nome, p)
            if v:
                out[nome]["selo"] = v
        if nome == "passaporte":
            for pais, v in PAISES.items():
                mx, my, m = v["marca"][0] + dx, v["marca"][1] + dy, MARCAS_PAIS[pais]
                if im.crop((mx, my, mx + m.width, my + m.height)).tobytes() == m.tobytes():
                    out[nome]["pais"] = pais
                    campos.update(v["campos"])
        for campo, (x0, y0, x1, y1, *t) in campos.items():
            cx = (x0 + dx, y0 + dy, x1 + dx, y1 + dy)
            if cx[2] > im.width or cx[3] > im.height:
                continue
            cores = {c for _, c in im.crop(cx).getcolors(10000)}
            tipo = t[0] if t else d["tipo"]
            tinta, papel = (P_ID, {TINTA_ID}) if tipo == "faixa" else (d["tinta"], d["papel"])
            if cores <= papel | {tinta}:
                out[nome][campo] = ler(im, cx, tinta, tipo, fonte)
    ler_cantos(im, fonte, out)
    return out


def inspecao(im):
    """No modo de discrepancias o jogo escurece a tela e as cores mudam."""
    return (66, 42, 28) not in {c for _, c in im.crop((2, 309, 34, 320)).getcolors(10000)}


def relogio(im, fonte):
    return data(ler(im, (4, 312, 31, 318), TINTA_DATA, "data", fonte))


def balanca(im, fonte):
    """(assinatura, texto); assinatura vazia = ninguem na cabine."""
    cx = (150, 298, 165, 303)
    return (tuple(k for *_, k in segmentos(im, cx, TINTA_DATA)), ler(im, cx, TINTA_DATA, "data", fonte))


def data(t):
    try:
        d, m, a = (int(v) for v in t.split("."))
        return date(a + 1900 if a < 100 else a, m, d)
    except (ValueError, AttributeError):
        return None
