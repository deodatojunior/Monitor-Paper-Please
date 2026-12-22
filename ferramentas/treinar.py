"""Ensina letras a partir de capturas com texto conhecido."""
import json
from PIL import Image
from pastas import CAPTURAS
from monitor_papers.leitor import *

A = []  # (captura, caixa, tinta, tipo, texto)
A += [("doc_01", (341,208,461,219), TINTA, "misto", "Romanoff,Irina"),
      ("doc_01", (400,218,461,226), TINTA, "misto", "03.01.1958"),
      ("doc_01", (400,226,461,234), TINTA, "misto", "F"),
      ("doc_01", (400,234,461,242), TINTA, "misto", "GrestinLeste"),
      ("doc_01", (400,242,461,250), TINTA, "misto", "19.08.1983"),
      ("doc_01", (341,268,402,278), TINTA, "caps", "7GNPR-N0SU9"),
      ("doc_01", (225,189,315,199), TINTA_VAC, "caps", "IRINAROMANOFF"),
      ("doc_01", (243,202,315,212), TINTA_VAC, "caps", "7GNPR-N0SU9"),
      ("doc_01", (219,234,256,243), TINTA_VAC, "caps", "22.03.76"),
      ("doc_01", (219,246,256,255), TINTA_VAC, "caps", "23.03.76"),
      ("doc_01", (262,230,318,243), TINTA_VAC, "caps", "TÉTANO"),
      ("doc_01", (262,244,318,255), TINTA_VAC, "caps", "PÓLIO"),
      ("doc_01", (4,312,31,318), TINTA_DATA, "data", "04.01.83")]
TINTA_ID = (61, 57, 77)
A += [("doc_13", (345,256,437,265), TINTA, "misto", "terVistodeTrabalho"),
      ("doc_10", (480,192,553,199), TINTA_ID, "ident", "ROMANOFF,"),
      ("doc_10", (480,200,500,207), TINTA_ID, "ident", "IRINA"),
      ("doc_10", (504,212,553,219), TINTA_ID, "ident", "03.01.1958"),
      ("doc_10", (504,222,553,229), TINTA_ID, "ident", "177cm"),
      ("doc_10", (504,232,553,240), TINTA_ID, "ident", "63kg"),
      ("doc_10", (150,298,165,303), TINTA_DATA, "data", "63")]
E_, D_ = (335, 430), (456, 549)
for (x0, x1), y, t in [
    (E_,133,"Aplicantedeveterum"), (E_,142,"passaporte"), (E_,157,"Todosos"),
    (E_,166,"documentosdevem"), (E_,190,"armassãoproibidos"),
    (E_,205,"Cidadãodeveapre-"), (E_,214,"sentarIdentidade"), (E_,229,"Trabalhadordeve"),
    (D_,133,"Diplomatadeveter"), (D_,142,"autorização"), (D_,157,"Requerentedeasilo"),
    (D_,166,"deveteragarantia"), (D_,181,"Aplicantedeveestar"),
    (D_,190,"vacinadocontraPólio"), (D_,205,"Estrangeirodeveter"), (D_,214,"LicençadeAcesso")]:
    A.append(("doc_07", (x0,y,x1,y+9), TINTA, "misto", t))

V = (101, 88, 114); L = (105, 103, 137)
A += [("rep_01", b, t, k, x) for b, t, k, x in [
    ((294,216,412,226), TINTA, "misto", "Samborski,Josef"), ((313,228,371,236), TINTA, "misto", "05.07.1944"),
    ((313,236,371,244), TINTA, "misto", "M"), ((313,244,371,253), TINTA, "misto", "Bostan"),
    ((313,253,371,260), TINTA, "misto", "27.10.1984"), ((340,278,414,286), TINTA, "caps", "UR3V4-84CW3"),
    ((209,180,288,190), V, "caps", "JOSEFSAMBORSKI"), ((227,193,288,203), V, "caps", "UR3V4-84CW3"),
    ((203,225,241,234), V, "caps", "24.08.82"), ((203,237,241,246), V, "caps", "26.08.82"),
    ((203,249,241,258), V, "caps", "28.08.82"), ((246,234,286,246), V, "caps", "VARÍOLA"),
    ((438,164,553,173), L, "caps", "LOSEFSAMBORSKI"), ((437,187,492,195), L, "caps", "REPUBLIA"),
    ((437,208,492,217), L, "caps", "VISITA"), ((500,209,554,217), L, "caps", "14DIAS"),
    ((437,231,492,240), L, "caps", "174cm"), ((500,231,554,240), L, "caps", "70kg"),
    ((437,253,554,261), L, "caps", "CALVO"), ((500,275,554,283), L, "caps", "18.01.1983"),
    ((150,298,165,303), TINTA_DATA, "data", "70")]]

A += [("rep_02", (237, 196, 309, 206), V, "caps", "G1H7P-CCWSX"),
      ("rep_02", (445, 246, 562, 254), L, "caps", "CABELOCOMCOQUE"),
      ("rep_02", (150,298,165,303), TINTA_DATA, "data", "45")]

from monitor_papers.documentos import DOCS, MARCAS, P_ID, PAISES, achar


def campo(cap, doc, nome, texto, pais=None):
    """Amostra de treino a partir de um campo ja mapeado."""
    im, d = Image.open(CAPTURAS / f"{cap}.png").convert("RGB"), DOCS[doc]
    p = achar(im, MARCAS[doc])
    dx, dy = p[0] - d["ref"][0], p[1] - d["ref"][1]
    x0, y0, x1, y1, *t = (PAISES[pais] if pais else d)["campos"][nome]
    tipo = t[0] if t else d["tipo"]
    A.append((cap, (x0+dx, y0+dy, x1+dx, y1+dy), P_ID if tipo == "faixa" else d["tinta"], tipo, texto))


campo("doc_10", "identidade", "distrito", "DISTRITOGENNISTORA")
campo("uf_01", "passaporte", "nome", "Novoska,Lisa", "FED.UNIDA")
campo("uf_01", "passaporte", "nascimento", "29.11.1923")
campo("uf_01", "passaporte", "cidade", "Shingleton")
campo("uf_01", "passaporte", "validade", "09.10.1984")
campo("uf_01", "passaporte", "numero", "VFW3B-SJ88H", "FED.UNIDA")
campo("uf_02", "licenca", "nacionalidade", "FED.UNIDA")
campo("uf_02", "licenca", "motivo", "TRÁFEGO")
campo("uf_02", "licenca", "altura", "169cm")
campo("uf_02", "licenca", "peso", "51kg")
campo("uf_02", "licenca", "aparencia", "CABELOCHANEL")

campo("visto_01", "visto", "nome", "ALEXANDERKNAPIK")
campo("visto_01", "visto", "ramo", "OPERARIADO")
campo("visto_01", "visto", "validade", "01.08.1983")
campo("sint_visto_cedilha", "visto", "ramo", "ÇPERARIADO")      # a ponta do Ç cai na linha do formulario
A.append(("visto_02", (150,298,165,303), TINTA_DATA, "data", "82"))
A.append(("peso_98", (150,298,165,303), TINTA_DATA, "data", "98"))
campo("visto_04", "passaporte", "nome", "Knapik,Alexander", "REPUBLIA")
campo("kol_01", "passaporte", "nome", "Staszewski,Rafal", "KOLECHIA")
campo("kol_01", "passaporte", "nascimento", "09.02.1950")
campo("kol_01", "passaporte", "numero", "44LLE-AG2Q5", "KOLECHIA")
campo("kol_02", "vacina", "nome", "RAFALSTASZEWSKI")
campo("kol_03", "licenca", "estadia", "1MÊS")
for c, t in dict(sobrenome="JOHANNESSON,", prenome="CARTER", nascimento="23.10.1946", altura="173cm",
                 peso="82kg", distrito="DISTRITOLENDIFORMA").items():
    campo("ident_02", "identidade", c, t)
for c, t in dict(sobrenome="ALIYEV,", prenome="GREGOR", distrito="DISTRITOVESCILLO").items():
    campo("ident_03", "identidade", c, t)
campo("digitais_01", "licenca", "nacionalidade", "OBRISTÃO")
for c, t in dict(sobrenome="POIRIER,", prenome="FREDERIC", distrito="DISTRITOALTAN").items():
    campo("ident_04", "identidade", c, t)
for c, t in dict(sobrenome="OBETKOFF,", prenome="TINA", distrito="DISTRITOBURNTON").items():
    campo("identidade_bku", "identidade", c, t)
A.append(("insp_foto", (224, 265, 301, 276), (56, 45, 45), "misto", "Kotulak,Benjamen"))   # tela escurecida da inspecao
for cap, y, t in (("demerito_sexo", 290, "Passaporte:Sexoinválido(a)"), ("demerito_descricao", 250, "Lic.deAcesso:Descriçãoinválido(a)")):
    A.append((cap, (290, y, 462, y + 10), (90, 85, 89), "misto", t))
campo("ident_novas", "identidade", "sobrenome", "ZWEGAT,")       # Z e W, caso real (Petre Zwegat)
campo("ident_novas", "identidade", "prenome", "PETRE")
campo("licenca_cedilha", "licenca", "aparencia", "CABEÇAPEQUENA")
campo("apostrofo_vacina", "vacina", "nome", "ARBO'JAOLIVEIRA'VA")
A.append(("apostrofo_passaporte", (256, 227, 376, 236), TINTA, "misto", "Oliveira'Va,Arbo'Ja"))
# paginas de paises do livro de regras
for cap, x0, x1, y, nomes in [
    ("livro_antegria", 326, 420, 202, ["SãoMarmero", "Glorian", "Perdiz"]),
    ("livro_kolechia", 326, 420, 202, ["Yurkópolis", "Vedor", "GrestinOeste"]),
    ("livro_obristao", 326, 420, 202, ["Skal", "Lorndaz", "Mergerous"]),
    ("livro_fedunida", 326, 420, 202, ["GrãoRapid", "Shingleton", "Koristópolis"]),
    ("livro_impor", 326, 420, 202, ["Enkyo", "Haihan", "Tsunkeido"]),
    ("livro_arstotzka", 326, 420, 202, ["OrvechVonor", "GrestinLeste", "Paradizna"]),
    ("livro_arstotzka", 214, 290, 158, ["Altan", "Vescillo", "Burnton", "Octovalis", "Gennistora",
                                        "Lendiforma", "Wozenfield", "Fardesto"])]:
    for i, t in enumerate(nomes):
        A.append((cap, (x0, y + 9*i, x1, y + 9*i + 9), TINTA, "misto", t))

# baloes de fala
TINTA_FALA = (52, 53, 63)
for cap, cx, t in [
    ('fala_180236_002', (85, 141, 177, 157), 'TráfegoporArstotzka.'),
    ('fala_180236_003', (89, 120, 177, 136), 'Ficareisódoisdias.'),
    ('fala_180646_009', (105, 143, 177, 159), 'Planejotrabalhar.'),
    ('fala_180646_027', (111, 123, 177, 139), 'Venhotrabalhar.'),
    ('fala_180646_028', (84, 104, 177, 119), 'Vouficartrintadias.'),
    ('fala_180646_071', (80, 104, 177, 119), 'Vouficarduassemanas.'),
    ('fala_180646_079', (81, 131, 177, 147), 'Vouficaroitosemanas.'),
    ('fala_182836_004', (141, 143, 177, 159), 'Imigrar.'),
    ('fala_182836_015', (89, 123, 177, 139), 'Vouficartrêsmeses.'),
    ('fala_182836_029', (64, 104, 177, 119), 'Aquiestãominhasdigitais.'),
    ('fala_182836_050', (71, 123, 177, 139), 'Issoénovidadeparamim.'),
    ('fala_182836_065', (89, 111, 177, 127), 'Vouficartrêsmeses.'),
    ('fala_182836_069', (108, 104, 177, 119), 'Memudoparacá.'),
    ('fala_182836_080', (141, 123, 177, 139), 'Tráfego.'),
    ('fala_182836_085', (23, 123, 177, 139), 'Oquê?Issoéerro.Acabeiderenovar.'),
    ('fala_182836_095', (100, 104, 177, 118), 'Estoudepassagem.'),
    ('fala_182836_095', (101, 142, 177, 158), 'Ficoduassemanas.'),
    ('fala_180236_002', (0, 104, 93, 117), 'Documentos,porfavor.'),
    ('fala_180236_002', (0, 121, 113, 137), 'Qualopropósitodaviagem?'),
    ('fala_180646_066', (0, 104, 106, 119), 'Essavacinaestávencida.'),
    ('fala_180646_076', (0, 104, 156, 119), 'Seupassaporteteminformaçõesfalsas.'),
    ('fala_182836_002', (0, 104, 94, 119), 'Estasdatasnãobatem.'),
    ('fala_182836_011', (0, 104, 98, 119), 'Vocêéhomemoumulher?'),
    ('fala_182836_027', (0, 104, 86, 119), 'Suaaparênciamudou.'),
    ('fala_182836_050', (0, 104, 168, 119), 'Estecartãodevacinaçãoestáincompleto.'),
    ('fala_182836_085', (0, 104, 118, 119), 'Estedocumentoestávencido.'),
    ('fala_182836_094', (0, 104, 162, 119), 'Achoquevocênãodeviatervindoaqui.'),
]:
    A.append((cap, cx, TINTA_FALA, "fala", t))

# audio transcrito
PAPEL_TR = (210, 237, 236)
A += [
    ('trans_1', (211, 142, 340, 151), TINTA, "trans", 'Planejotrabalhar.'),
    ('trans_1', (211, 131, 326, 140), PAPEL_TR, "trans", 'Qualopropósitodaviagem?'),
    ('trans_1', (211, 164, 340, 173), TINTA, "trans", 'Ficomeioano.'),
    ('trans_1', (211, 153, 288, 162), PAPEL_TR, "trans", 'Tempodeestadia?'),
    ('trans_2', (259, 119, 388, 128), TINTA, "trans", 'Cruzaropaís.'),
    ('trans_2', (259, 141, 388, 150), TINTA, "trans", 'Ficosódoisdias.'),
    ('trans_3', (235, 162, 364, 171), TINTA, "trans", 'Planejotrabalhar.'),
    ('trans_3', (235, 184, 364, 193), TINTA, "trans", 'Ficoummês.'),
    ('trans_3', (235, 206, 364, 215), TINTA, "trans", 'Éumafotoantiga.'),
    ('trans_3', (235, 217, 364, 226), TINTA, "trans", 'Aquiestãominhasdigitais.'),
    ('trans_4', (300, 144, 429, 153), TINTA, "trans", 'Estoudepassagem.'),
    ('trans_4', (300, 166, 429, 175), TINTA, "trans", 'Vouficaratéamanhã.'),
    ('novo_05', (181, 137, 310, 146), TINTA, "trans", 'Visitarparentes.'),
    ('novo_05', (181, 159, 310, 168), TINTA, "trans", 'Ficoduassemanas.'),
]

if __name__ == "__main__":
    fonte, ims = {}, {}
    for f, cx, tinta, tipo, t in A:
        im = ims.setdefault(f, Image.open(CAPTURAS / f"{f}.png").convert("RGB"))
        s = segmentos(im, cx, tinta)
        if len(s) != len(t):
            print(f"PULADO {t!r}: {len(s)} blocos x {len(t)} letras", [b-a for a,b,_ in s])
            continue
        for (_, _, k), ch in zip(s, t):
            v = fonte.setdefault(tipo, {}).setdefault(k, ch)
            if v != ch:
                print(f"CONFLITO em {t!r}: {v!r} x {ch!r}")
    # nome da identidade e faixa do distrito usam a mesma fonte: o que se aprende em um vale para o outro
    junto = {**fonte["faixa"], **fonte["ident"]}
    assert all(fonte[t][k] == junto[k] for t in ("ident", "faixa") for k in fonte[t])
    fonte["ident"], fonte["faixa"] = dict(junto), dict(junto)
    json.dump(fonte, open(ARQ, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    for tipo, d in fonte.items():
        print(tipo, len(d), "".join(sorted(set(d.values()))))
