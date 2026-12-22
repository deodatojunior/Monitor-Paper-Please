"""Testes com capturas reais e com falhas montadas a partir delas."""
import glob
import os
import sys
from PIL import Image

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(AQUI, "..", "src"))       # roda mesmo sem instalar o pacote
CAPTURAS = os.path.join(AQUI, "telas", "capturas")

from monitor_papers.documentos import *
from monitor_papers.regras import igual, verificar
from monitor_papers.captura import nativo
from monitor_papers.monitor import Sessao, cobertos

F = carregar()
P_VISTO = (233, 199, 211)
abrir = lambda n: Image.open(os.path.join(CAPTURAS, n + ".png")).convert("RGB")


def rodar(im):
    return verificar(ler_tela(im, F), relogio(im, F), balanca(im, F)[1])


for f in sorted(glob.glob(os.path.join(CAPTURAS, "doc_*.png"))):
    im = Image.open(f).convert("RGB")
    print(f[-6:-4], "INSPECAO" if inspecao(im) else (str(relogio(im, F)), balanca(im, F)[1], ler_tela(im, F), rodar(im)))

POLIO = "Vacina de pólio vencida: 23.03.76 (vale 3 anos)"
vazia = nativo(abrir("01"))
assert not inspecao(vazia) and balanca(vazia, F)[0] == ()
assert inspecao(abrir("doc_11")) and inspecao(abrir("doc_03"))
assert rodar(abrir("doc_01"))[0] == [POLIO]
assert rodar(abrir("doc_10"))[0] == [POLIO]

im = abrir("doc_01")                              # validade recebe o ano de nascimento
im.paste(im.crop((401, 219, 459, 227)), (401, 243))
assert "Passaporte vencido em 03.01.1958" in rodar(im)[0], rodar(im)
im = abrir("doc_01")                              # troca um caractere do numero (7 -> 9)
s = segmentos(im, (341, 268, 402, 277), TINTA)
a, b = s[0], s[-1]
im.paste(im.crop((341 + b[0], 268, 341 + b[1], 277)), (341 + a[0], 268))
assert any("Número diferente" in x for x in rodar(im)[0]), rodar(im)
im = abrir("doc_01")                              # polio trocada por tetano
im.paste(im.crop((262, 232, 318, 243)), (262, 244))
assert "Cartão sem vacina contra pólio" in rodar(im)[0], rodar(im)
d = ler_tela(abrir("doc_10"), F)
d["identidade"].update(peso="70kg", nascimento="04.01.1958", prenome="MARINA")
d["passaporte"] = ler_tela(abrir("doc_01"), F)["passaporte"]
r = verificar(d, relogio(abrir("doc_10"), F), "63")[0]
assert sum(x.startswith(("Nascimento", "Nome")) for x in r) == 3, r
im = abrir("rep_01")
d = ler_tela(im, F)
assert d["passaporte"] == dict(pais="REPUBLIA", nome="Samborski,Josef", nascimento="05.07.1944", sexo="M",
                               cidade="Bostan", validade="27.10.1984", numero="UR3V4-84CW3"), d
f, a = rodar(im)
print("rep_01", f, a, d["licenca"])
assert f and all("Nome diferente" in x and "LOSEFSAMBORSKI" in x for x in f), f
assert "peso" not in d["licenca"]                 # cursor em cima do campo: nao le
assert ler_tela(abrir("novo_01"), F)["licenca"]["peso"] == "70kg"
assert all("LOSEFSAMBORSKI" in x for x in rodar(abrir("novo_01"))[0]) and rodar(abrir("novo_01"))[0]
d["licenca"].update(peso="70kg", nome="JOSEFSAMBORSKI", nacionalidade="OBRISTAN", validade="03.01.1983", numero="UR3V4-84CW8")
d["passaporte"]["cidade"] = "GrestinLeste"
f, a = verificar(d, relogio(im, F), "85")
assert len(f) == 4 and any("REVISTE" in x for x in a) and any("Cidade" in x for x in f) and any("Licença vencida" in x for x in f), f
im = abrir("uf_01")
p = ler_tela(im, F)["passaporte"]
assert (p["pais"], p["nome"], p["numero"], p["cidade"]) == ("FED.UNIDA", "Novoska,Lisa", "VFW3B-SJ88H", "Shingleton"), p
assert rodar(im)[0] == [] and rodar(abrir("uf_02"))[0] == [], (rodar(im), rodar(abrir("uf_02")))
d = ler_tela(abrir("doc_10"), F)
assert d["identidade"]["distrito"] == "DISTRITOGENNISTORA"
d["identidade"]["distrito"] = "DISTRITOGENNISTARA"
assert any("Distrito inexistente" in x for x in verificar(d, None, "")[0])
from monitor_papers.regras import exigidos
assert "identidade" in exigidos(ler_tela(abrir("doc_10"), F)) and "licenca" in exigidos(ler_tela(abrir("uf_01"), F))
from monitor_papers.regras import CIDADES                         # o leitor le todas as cidades nas paginas do livro
for cap, pais in (("antegria","ANTEGRIA"), ("impor","IMPOR"), ("kolechia","KOLECHIA"), ("obristao","OBRISTÃO"),
                  ("fedunida","FED.UNIDA"), ("arstotzka","ARSTOTZKA")):
    lidas = {ler(abrir("livro_" + cap), (326, 202+9*i, 420, 211+9*i), TINTA, "misto", F).upper() for i in range(3)}
    assert lidas == CIDADES[pais], (pais, lidas)
im = abrir("visto_01")
d = ler_tela(im, F)
assert d["visto"].pop("selo") == "valido"
assert d["visto"] == dict(nome="ALEXANDERKNAPIK", ramo="OPERARIADO", validade="01.08.1983"), d
assert rodar(im) == ([], []), rodar(im)
d["visto"]["validade"] = "03.01.1983"
d["licenca"] = dict(nome="ALEXANDERKNAPIC", motivo="TRABALHO")
f = verificar(d, relogio(im, F), "")[0]
assert len(f) == 2 and "Visto de trabalho vencido em 03.01.1983" in f and "visto" in exigidos(d), f
s = Sessao(F)                                     # trabalhador com todos os documentos
for n in ("visto_01", "visto_03", "visto_04"):
    s.atualizar(abrir(n))
r = s.atualizar(abrir("visto_02"))
assert set(exigidos(s.docs)) == set(s.docs) == {"passaporte", "vacina", "licenca", "visto"} and r[0] == [] and not any(x.startswith("CONFIRA") for x in r[1]), (r, s.docs)
s = Sessao(F)
for n in ("kol_02", "kol_01", "kol_03"):
    r = s.atualizar(abrir(n))
p = s.docs["passaporte"]
assert (p["pais"], p["nome"], p["numero"], p["cidade"]) == ("KOLECHIA", "Staszewski,Rafal", "44LLE-AG2Q5", "Yurkópolis"), p
assert r[0] == [] and not any(x.startswith("CONFIRA") for x in r[1]) and balanca(abrir("kol_01"), F)[1] == "100" and cobertos(s.docs) == [], (r, balanca(abrir("kol_01"), F), cobertos(s.docs))
s = Sessao(F)                                     # Impor, pessoa real com peso divergente
for n in ("impor_01", "impor_02"):
    r = s.atualizar(abrir(n))
assert s.docs["passaporte"] == dict(pais="IMPOR", nome="Watovna,Sara", nascimento="05.07.1959", sexo="F",
                                    cidade="Haihan", validade="20.08.1983", numero="VBJ9C-5XAER"), s.docs
v = dict(s.docs, licenca=dict(peso="57kg"))        # peso pede revista, mas nao e motivo de recusa
f, a = verificar(v, relogio(abrir("impor_01"), F), "60")
assert f == [] and len(a) == 1 and a[0].startswith("REVISTE"), (f, a)
# telas montadas com imagens de referencia da internet (nao vistas ainda no jogo)
p = ler_tela(abrir("sint_obristao"), F)["passaporte"]
assert p == dict(pais="OBRISTÃO", nome="Giglielo,Tekla", nascimento="31.12.1940", sexo="M", cidade="Mergerous",
                 validade="09.04.1984", numero="5MXPF-RKBLM"), p
assert ler_tela(abrir("sint_antegria"), F)["passaporte"]["pais"] == "ANTEGRIA"
d = ler_tela(abrir("diplomata_impor"), F)         # caso real: Aaron Luing
assert d["diplomatica"] == dict(pais="IMPOR", nome="AARONLUING", numero="66U01-F1XMJ", acesso1="ARSTOTZKA,ANTEGRIA", acesso2="",
                                acesso3="", selo="valido"), d
d["passaporte"] = dict(pais="IMPOR", numero="66U01-F1XMJ", nome="Luing,Aaron")
assert verificar(d, None, "")[0] == [], verificar(d, None, "")
ileg = dict(d, diplomatica=dict(d["diplomatica"], numero="????????????"))   # ilegivel avisa, mas nunca acusa
assert verificar(ileg, None, "")[0] == [] and any("não aprendidas" in x for x in verificar(ileg, None, "")[1])
d["passaporte"].update(numero="66U01-F1XMA", nome="Luing,Adam")
d["diplomatica"].update(acesso1="IMPOR,KOLECHIA,")
f = verificar(d, None, "")[0]
assert len(f) == 3 and "diplomatica" in exigidos(d) and "licenca" not in exigidos(d), f
im = abrir("vac_longa")                           # nome comprido nao pode ser cortado
assert ler_tela(im, F)["vacina"]["nome"] == "CARTERJOHANNESSON"
assert rodar(im) == (["Vacina de pólio vencida: 24.05.73 (vale 3 anos)"], []), rodar(im)
s = Sessao(F)
for n in ("vac_longa", "ident_02"):
    r = s.atualizar(abrir(n))
assert r == (["Vacina de pólio vencida: 24.05.73 (vale 3 anos)"], []) and s.docs["identidade"]["peso"] == "82kg", (r, s.docs)
im = abrir("visto_01")                            # selo adulterado e selo apagado
SV = selos.ONDE["visto"]["selo"]
pts = [(x, y) for y in range(140, 200) for x in range(380, 520) if im.getpixel((x, y)) in SV]
x, y = pts[len(pts) // 2]
for dx in range(3):
    im.putpixel((x + dx, y), P_VISTO)
assert ler_tela(im, F)["visto"]["selo"] == "falso" and "Selo falso" in rodar(im)[0][0]
for q in pts:
    im.putpixel(q, P_VISTO)
assert ler_tela(im, F)["visto"]["selo"] == "ausente"
from monitor_papers.rostos import foto_passaporte, meia_cena, parece_foto, parece_procurado, revista
pessoas = [(foto_passaporte(abrir(a)), meia_cena(abrir(b))) for a, b in
           (("doc_01", "doc_01"), ("rep_01", "novo_01"), ("kol_01", "kol_01"), ("uf_01", "uf_02"))]
for i, (ft, cena) in enumerate(pessoas):
    assert parece_foto(ft, cena) >= .55, i
    for j, (_, outra) in enumerate(pessoas):
        assert i == j or parece_foto(ft, outra) < .45, (i, j)
assert revista(abrir("revista_m_frente")) == ("M", 0) == revista(abrir("revista_m_costas"))
im = abrir("revista_f_frente")
assert revista(im) == ("F", 0) and revista(abrir("revista_f_costas")) == ("F", 0)
im.paste((80, 70, 49), (370, 200, 380, 206))      # objeto simulado
assert revista(im)[0] == "F" and revista(im)[1] > 12
assert rodar(abrir("ident_03")) == (["Nascimento diferente: passaporte 04.01.1934 x identidade 16.02.1930"], [])
assert rodar(abrir("uf_03"))[0] == ["Cidade Tsunkeido não pertence a FED.UNIDA"]
from monitor_papers.digitais import *
im = abrir("digitais_02")
dc, dr = dedos(im, M_COLHIDA, COLHIDA), dedos(im, M_REGISTRO, REGISTRO)
assert min(comparar(dc, dr)) >= .9
for i in range(5):                                # dedo trocado (simulado) tem de ser apontado
    for j in range(5):
        assert i == j or iguais(dc[i], dr[j]) < .9, (i, j)
from monitor_papers.monitor import Sessao
assert any("5 dedos parecem iguais" in x for x in Sessao(F).atualizar(im)[1])
assert any("arraste a tirinha" in x for x in Sessao(F).atualizar(abrir("digitais_01"))[1])
assert ler_tela(abrir("digitais_01"), F)["licenca"]["nacionalidade"] == "OBRISTÃO"
im = abrir("licenca_sem_selo")                    # caso real: o jogo deu "Licenca de Acesso Falsa"
assert ler_tela(im, F)["licenca"]["selo"] == "ausente" and "Falta o selo: licença" in rodar(im)[0]
from monitor_papers.documentos import MARCAS, achar
n = 0
for f in sorted(glob.glob(os.path.join(CAPTURAS, "*.png"))):     # licencas reais com o selo adulterado
    im = Image.open(f).convert("RGB")
    p = im.size == (570, 320) and achar(im, MARCAS["licenca"])
    if not p or selos.conferir(im, "licenca", p) != "valido":
        continue
    a, S = selos.ONDE["licenca"]["area"], selos.ONDE["licenca"]["selo"]
    cx = (max(a[0] + p[0], 0), max(a[1] + p[1], 0), a[2] + p[0], a[3] + p[1])
    pts = [(x, y) for y in range(cx[1], cx[3]) for x in range(cx[0], cx[2]) if im.getpixel((x, y)) in S]
    x, y = pts[len(pts) // 2]
    for d in range(3):
        im.putpixel((x + d, y), (215, 233, 210))
    v = selos.conferir(im, "licenca", p)
    assert v in ("falso", None), f
    n += v == "falso"
print("selos de licenca adulterados e acusados:", n)
assert n
im = abrir("peso_98")                             # erro marcado com F9: lia ?8
assert balanca(im, F)[1] == "98" and not any("peso" in x for x in rodar(im)[1])
r = Sessao(F).atualizar(abrir("peso_98"))   # caso real: multa por "Descricao invalida"
assert any(x.startswith("CONFIRA: a licença diz CABELO COMPRIDO") for x in r[1]), r
from monitor_papers.rostos import CABINE, cabelo_lateral, legivel
assert max(cabelo_lateral(abrir("doc_01").crop(CABINE))) >= 10      # cabelo comprido de verdade
assert [legivel(x) for x in ("CABELOCOMCOQUE", "CABELOCURTOLISO", "CABELOPRETO", "CALVO")] == ["CABELO COM COQUE", "CABELO CURTO LISO", "CABELO PRETO", "CALVO"]
assert ler_tela(abrir("kol_8"), F)["passaporte"]["numero"] == "89WW1-W1RFR"
from monitor_papers.rostos import Rostos, cartaz
R = Rostos()                                      # cartaz com duas paginas
pg1, pg2 = cartaz(abrir("licenca_sem_selo")), cartaz(abrir("procurado_01"))
assert len(pg1) == len(pg2) == 3
for pg in (pg1, pg2, pg1, {2: pg2[2]}):
    R.ver_cartaz(pg)
assert len(R.paginas) == 2 and len(R.paginas[1]) == 3
cena = meia_cena(abrir("doc_01"))                 # procurado simulado na pagina que nao esta a vista
R.ver_cartaz({1: foto_passaporte(abrir("doc_01")).resize((32, 39), Image.BOX)})
R.ver_cartaz(pg2)
R.atualizar(abrir("doc_01"))
assert any("PROCURADO nº 1" in x and "outra página" in x for x in R.avisos({})), R.avisos({})
from monitor_papers.rostos import binario, foto_no_cartaz, rosto_cabine
im = abrir("procurado_01")                        # caso real: Jakub Sochorovski e o 1o da pagina
notas = [(foto_no_cartaz(foto_passaporte(im), w), parece_procurado(w, binario(rosto_cabine(im)))) for _, w in sorted(cartaz(im).items())]
assert notas[0][0] >= .7 and notas[0][1] >= .6 and all(a < .6 and b < .6 for a, b in notas[1:]), notas
r = Sessao(F).atualizar(im)[1]
assert sum("PROCURADO" in x for x in r) == 1 and any("PROCURADO nº 1" in x for x in r), r
def altura(*nomes):                               # tres leituras, como no monitor
    s = Sessao(F)
    for n in nomes * 3:
        r = s.atualizar(abrir(n))
    return [x for x in r[1] if "ltura" in x or "ALTURA" in x]
assert "192 cm na licença" in altura("altura_errada")[0] and altura("altura_errada")[0].startswith("CONFIRA")   # caso real
assert altura("altura_194") == altura("peso_98") == altura("procurado_01") == altura("rep_01", "novo_01") == []
from monitor_papers.entrevista import Entrevista, combina, dias, motivo, respostas
assert respostas(abrir("trans_1"), F) == [("motivo", "planejotrabalhar."), ("estadia", "Ficomeioano.")] or \
    [t.lower() for _, t in respostas(abrir("trans_1"), F)] == ["planejotrabalhar.", "ficomeioano."]
assert [t for _, t in respostas(abrir("fala_182836_095"), F)] == ["Estoudepassagem.", "Ficoduassemanas."]
assert all(combina(dias(a), dias(b)) for a, b in (("Vouficaroitosemanas.", "2MESES"), ("Ficomeioano.", "6MESES"),
           ("Vouficaratéamanhã.", "2DIAS"), ("Vouficartrintadias.", "1MÊS"), ("Ficoduassemanas.", "14DIAS"), ("Ficoduassem?nas.", "14DIAS")))
assert not any(combina(dias(a), dias(b)) for a, b in (("Ficoduassemanas.", "2DIAS"), ("Vouficartrêsmeses.", "2MESES"),
               ("Ficoummês.", "VITALÍCIA"), ("Ficareisódoisdias.", "14DIAS"), ("Vouficartrêsmeses.", "6MESES")))
assert [motivo(x) for x in ("Memudoparacá.", "Visitarparentes.", "Cruzaropaís.", "VISITA", "TRÁFEGO", "Issoénovidadeparamim.")] == \
    ["IMIGRAR", "VISITA", "TRÁFEGO", "VISITA", "TRÁFEGO", None]
e = Entrevista()                                  # caso real: o jogo respondeu "os dados conferem"
e.motivo, e.estadia = "Visitareiamigos.", "Ficoalgumassemanas."
assert e.avisos(dict(licenca=dict(motivo="VISITA", estadia="1MÊS"))) == []
for x in ("2DIAS", "6MESES", "VITALÍCIA"):
    r = e.avisos(dict(licenca=dict(motivo="VISITA", estadia=x)))
    assert len(r) == 1 and r[0].startswith("CONFIRA") and "vaga" in r[0], r
e = Entrevista()
e.ouvir(abrir("fala_182836_095"), F)
ok, ruim = dict(licenca=dict(motivo="TRÁFEGO", estadia="14DIAS")), dict(licenca=dict(motivo="TRABALHO", estadia="3MESES"))
assert e.avisos(ok) == [] and [x[:7] for x in e.avisos(ruim)] == ["CONFIRA"] * 2, e.avisos(ruim)
s = Sessao(F)                                     # a resposta de uma pessoa nao passa para a proxima
s.ouvir(abrir("fala_182836_095"))
assert s.entrevista.motivo
s.ouvir(abrir("peso_98"))
assert s.entrevista.motivo is None
d = ler_tela(abrir("ident_04"), F)["identidade"]   # F9: faltavam o D e o P da identidade
assert (d["sobrenome"], d["prenome"]) == ("POIRIER,", "FREDERIC"), d
s = Sessao(F)                                     # caso real: recusar aqui gerou "Aplicante cumpria requisitos"
r = s.atualizar(abrir("digitais_descricao_1"))
assert any(x.startswith("Olhe o rosto") and "digitais" in x for x in r[1]), r
r = s.atualizar(abrir("digitais_descricao_2"))
assert r[0] == [] and any("NÃO são motivo" in x for x in r[1]) and not any(x.startswith(("CONFIRA", "Olhe o rosto")) for x in r[1]), r
from monitor_papers.digitais import ler_registro
assert ler_registro(abrir("nome_alternativo"), F) == dict(nome="atticussudenka", alt="itticussudenka")
assert ler_registro(abrir("digitais_descricao_2"), F) == dict(nome="markussoderman", alt="")
assert ler_registro(abrir("digitais_02"), F) == dict(ilegivel="sim")   # linha de pontos apagada: nao adivinha
assert ler_registro(abrir("digitais_02"), F, ["PETKOTODOROV"]) == dict(nome="petkotodorov", alt="")    # so compara com os documentos
assert ler_registro(abrir("digitais_02"), F, ["PETRATODOROV", "PETKOTODOROVA"]) == dict(ilegivel="sim")
for n in ("registro_sem_alt", "registro_sem_alt_2"):                   # caso real: Natalia Dombrowska, vacina com outro nome
    assert ler_registro(abrir(n), F, ["GARINABOENDER"]) == dict(ilegivel="sim"), n
    s = Sessao(F)
    s.docs = dict(passaporte=dict(pais="FED.UNIDA", nome="Dombrowska,Natalia"), vacina=dict(nome="GARINABOENDER"))
    s.pessoa = balanca(abrir(n), F)[0]
    for _ in range(3):
        r = s.atualizar(abrir(n))
    assert s.docs["registro"]["nome"] == "nataliadombrowska" and s.docs["registro"]["alt"] == "", s.docs
    assert [x for x in r[0] if "Nome" in x] == ["Nome fora do registro de digitais: vacina GARINABOENDER. "
                                                "O registro diz que não há nome alternativo: aponte e recuse ou detenha"], r
def nomes(passaporte, vacina, **r):
    f, a = verificar(dict(passaporte=dict(nome=passaporte), vacina=dict(nome=vacina), **(dict(registro=r) if r else {})), None, "")
    return [x for x in f if x.startswith("Nome")], [x for x in a if "ome" in x]
AS = ("Sudenka,Atticus", "ITTICUSSUDENKA")
f, a = nomes(*AS, nome="atticussudenka", alt="itticussudenka", digitais="iguais")
assert f == [] and "NÃO é motivo" in a[0]
assert nomes(*AS, nome="atticussudenka", alt="itticussudenka", digitais="diferentes")[0]
assert nomes(*AS, nome="atticussudenka", alt="itticussudenka")[1][0].startswith("CONFIRA")
assert "fora do registro" in nomes(*AS, nome="atticussudenka", alt="", digitais="iguais")[0][0]
assert nomes(*AS)[0] and "peça as digitais" in nomes(*AS)[1][0]
s = Sessao(F)
r = s.atualizar(abrir("nome_alternativo"))
assert s.docs["registro"]["alt"] == "itticussudenka" and s.docs["registro"]["digitais"] == "iguais", s.docs
assert not any(x.startswith("Nome") for x in r[0]), r
from monitor_papers.monitor import faltando
s = Sessao(F)                                     # licenca nao apresentada
assert faltando(s, 0) == (None, False)
s.atualizar(abrir("uf_01"))
assert not faltando(s, 100)[1] and "LICENÇA" in faltando(s, 105)[0]
assert faltando(s, 111)[1] and faltando(s, 111)[0].startswith("FALHA: FALTA") and "LICENÇA DE ENTRADA" in faltando(s, 111)[0]
assert "Estrangeiro deve ter Licença de Acesso" in faltando(s, 111)[0] and "Só recuse" in faltando(s, 111)[0]
s.docs.update({n: {} for n in ("vacina", "licenca")})
assert faltando(s, 200) == (None, False)          # some quando a licenca e aberta
s = Sessao(F)                                     # caso real: Arun Bradlen, digitais de outra pessoa
r = s.atualizar(abrir("digitais_falsas"))
assert s.docs["registro"]["digitais"] == "diferentes" and any("dedo 1, 2, 3, 4, 5" in x for x in r[1]), r
from monitor_papers.nomes import sexo_do_nome                    # sexo antes da revista
for nome, sx in {"Todorov,petko": "M", "Romanoff,Irina": "F", "Repkin,YuriY": "M", "Watovna,Sara": "F", "Solvich,Janel": "F",
                 "Haiken,Tenchi": None, "pestrova,Megan": "F", "poirier,Frederic": "M", "BoYdicus,Markovski": None}.items():
    assert sexo_do_nome(nome) == sx, nome
def sexo(nome, sp):
    return [x for x in Rostos().avisos(dict(passaporte=dict(nome=nome, sexo=sp))) if "SEXO" in x]
assert sexo("Repkin,YuriY", "F")[0].startswith("CONFIRA") and sexo("Watovna,Sara", "F")[0].startswith("Olhe o rosto")   # caso real
import json, shutil, tempfile
from monitor_papers.monitor import marcar_erro
s, tmp = Sessao(F), tempfile.mkdtemp()            # F9 depois que a pessoa saiu
s.atualizar(abrir("procurado_01"))
vaga = abrir("demerito_01")
s.atualizar(vaga)
s.atualizar(vaga.copy())                         # vazio so vale com dois quadros
n = marcar_erro(vaga, s, "x", tmp)
assert "Sochorovski" in json.load(open(n + ".json", encoding="utf-8"))["anterior"]["docs"]["passaporte"]["nome"]
assert Image.open(n + "_anterior.png").tobytes() == abrir("procurado_01").tobytes()
shutil.rmtree(tmp)
from monitor_papers.rostos import foto_asilo, parece_asilo       # garantia de asilo: caso real, Olga Struzan
im = abrir("asilo_01")
S0 = ler_tela(im, F)["asilo"]
assert S0 == dict(selo="valido", prenome="OLGA", sobrenome="STRUZAN", pais="ANTEGRIA", numero="VX9SX-41KMJ", nascimento="05.07.1940",
                  altura="173cm", peso="49kg", validade="11.01.1983"), S0
fa = foto_asilo(im)
assert parece_asilo(fa, binario(rosto_cabine(im))) > .6
for n in ("impor_01", "doc_01", "peso_98", "altura_errada", "altura_194"):
    assert parece_asilo(fa, binario(rosto_cabine(abrir(n)))) < .4, n
from datetime import date
P0 = dict(pais="ANTEGRIA", nome="Struzan,Olga", numero="VX9SX-41KMJ", nascimento="05.07.1940", validade="01.01.1984")
def asilo(hoje=date(1983, 1, 4), **k):
    return verificar(dict(passaporte=P0, asilo={**S0, **k}), hoje, "49")[0]
assert asilo() == [], asilo()
for k in (dict(prenome="ANNA"), dict(numero="VX9SX-41KMA"), dict(pais="IMPOR"), dict(nascimento="05.07.1941"),
          dict(validade="03.01.1983"), dict(selo="falso"), dict(selo="ausente")):
    assert len(asilo(**k)) == 1, (k, asilo(**k))
assert "asilo" in exigidos(dict(passaporte=P0, asilo=S0)) and "licenca" not in exigidos(dict(passaporte=P0, asilo=S0))
s = Sessao(F)
for _ in range(3):
    r = s.atualizar(im)
assert not any("rosto" in x for x in r[1]), r
from monitor_papers.rostos import achar_revista, contrabando     # caso real de contrabando: Olga Struzan
im = abrir("contrabando_01")
assert achar_revista(im) == (305, 123) and contrabando(im) >= 50, contrabando(im)
s = Sessao(F)
assert not any("CONTRABANDO" in x for x in s.atualizar(im)[0])
for _ in range(2):
    r = s.atualizar(im)
    assert "CONTRABANDO" in r[0][0] and not any(x.startswith("REVISTE") or "Revista:" in x for x in r[1]), r
assert "CONTRABANDO" in s.atualizar(abrir("asilo_01"))[0][0]                 # continua depois de fechar a foto
s.trocar(None)
assert s.rostos.contra == 0
obj = im.crop((355, 245, 372, 267))
for n in ("revista_f_costas", "revista_f_frente", "revista_m_costas", "revista_m_frente"):
    limpa = abrir(n)
    assert contrabando(limpa) == 0, (n, contrabando(limpa))
    for x, y in ((330, 180), (370, 160), (365, 240)):
        t = limpa.copy(); t.paste(obj, (x, y))
        assert contrabando(t) >= 12, (n, x, y, contrabando(t))
assert contrabando(abrir("doc_01")) is None
def cidade(c):                                    # caso real: Alexander Reed, "Haihon" no lugar de "Haihan"
    return verificar(dict(passaporte=dict(pais="IMPOR", cidade=c)), date(1983, 1, 4), "")[0]
assert cidade("Haihan") == [] and "no livro é HAIHAN" in cidade("Haihon")[0] and "parecido" not in cidade("Vedor")[0]
i = ler_tela(abrir("identidade_bku"), F)["identidade"]   # B, K e U na identidade
assert i == dict(sobrenome="OBETKOFF,", prenome="TINA", nascimento="04.01.1931", altura="176cm", peso="55kg", distrito="DISTRITOBURNTON"), i
assert all(set("BKUHJPY") <= set(F[t].values()) for t in ("ident", "faixa"))
from monitor_papers.rostos import FOTO_OK                         # "Foto Nao Corresponde": nenhuma troca de rosto pode passar calada
from itertools import permutations
gente = [(foto_passaporte(abrir(n)), meia_cena(abrir(n))) for n in ("doc_01", "impor_01", "novo_01", "procurado_01", "kol_01")]
gente = [(f, c) for f, c in gente if f and c]
assert len(gente) >= 4
for f, c in gente:
    assert parece_foto(f, c) >= FOTO_OK, parece_foto(f, c)
for (f, _), (_, c) in permutations(gente, 2):
    assert parece_foto(f, c) < FOTO_OK
R = Rostos()
def foto(nota, dedos=None, quadros=6):
    R.nota_foto, R.medidas, R.dedos, R.quadros = nota, 1, dedos, quadros
    return [x for x in R.avisos(dict(passaporte={})) if "FOTO" in x or "ROSTO" in x]
assert "ROSTO DIFERENTE" in foto(.3)[0] and "DUVIDOSA" in foto(.55)[0] and foto(.7) == [] and foto(.3, [1] * 5) == []
assert foto(.55, quadros=2) == [] and foto(.3, quadros=1)
from monitor_papers.monitor import guardar_ultima
tmp = tempfile.mkdtemp()
s = Sessao(F)
s.atualizar(abrir("procurado_01"))
s.trocar(None)
assert s.anterior[2] is not None
for i in range(4):                                # guarda so as mais novas
    for x in os.listdir(tmp):
        os.rename(os.path.join(tmp, x), os.path.join(tmp, "0" + x))
    guardar_ultima(s.anterior, tmp, 2)
assert len([x for x in os.listdir(tmp) if x.endswith(".json")]) == 2, os.listdir(tmp)
shutil.rmtree(tmp)
from monitor_papers import advertencia                                # papel rosa: le o motivo e liga a quem saiu
for n, t in dict(demerito_01="Licença de Acesso Falsa", demerito_altura="Lic. de Acesso: Altura inválido(a)",
                 demerito_descricao="Lic. de Acesso: Descrição inválido(a)", demerito_sexo="Passaporte: Sexo inválido(a)",
                 demerito_visita="Aplicante cumpria requisitos", demerito_foto="Fo?? Não Corresponde").items():
    assert advertencia.ler_papel(abrir(n), F)[1] == t, (n, advertencia.ler_papel(abrir(n), F))
assert advertencia.ler_papel(abrir("doc_01"), F) is None
P, ana, bia, papel, sem = advertencia.Papel(), ("ana",), ("bia",), abrir("demerito_visita"), abrir("procurado_01")
limpa = papel.copy(); limpa.paste((25, 18, 18), (282, 220, 465, 300))
assert [P.ver(papel, F, ana) for _ in range(4)] == [None, "Aplicante cumpria requisitos", None, None]
assert [P.ver(x, F, bia) for x in (papel, papel, papel)] == [None] * 3          # papel velho na mesa nao e da proxima pessoa
P.ver(limpa, F, bia)
assert [P.ver(papel, F, bia) for _ in range(3)] == [None, "Aplicante cumpria requisitos", None]      # tirou da mesa e veio outro
P = advertencia.Papel()
assert [P.ver(abrir("demerito_foto"), F, ana) for _ in range(8)].count("Fo?? Não Corresponde") == 1
s = Sessao(F)
s.atualizar(abrir("procurado_01"))
s.veredito = ("APROVAR", "tudo confere")
for _ in range(2):
    s.atualizar(papel.copy())
tmp = tempfile.mkdtemp()
t = advertencia.guardar(papel, "Aplicante cumpria requisitos", s.anterior, tmp)
assert "Jakub Sochorovski" in t and "APROVAR: tudo confere" in t and len(os.listdir(tmp)) >= 3, t
assert "não li" in advertencia.guardar(papel, "x", None, tmp)
shutil.rmtree(tmp)

s = Sessao(F)                                     # digito pela metade na transicao nao pode apagar o que foi lido
s.atualizar(abrir("procurado_01"))
meio = abrir("procurado_01")
for x in range(150, 165):
    if (66, 42, 28) == meio.getpixel((x, 300)):
        meio.putpixel((x, 300), (0, 0, 0))
from monitor_papers.documentos import balanca
assert "?" in balanca(meio, F)[1], balanca(meio, F)
for _ in range(3):
    s.atualizar(meio.copy())
assert s.docs and s.anterior is None

from monitor_papers.veredito import veredito                     # uma linha: o que fazer
def ver(falhas=(), avisos=(), docs=None, dedos=None, foto=.8, falta=None, urgente=False, cob=()):
    s = Sessao(F)
    s.docs = dict(passaporte=dict(sexo="M")) if docs is None else docs
    s.rostos.dedos, s.rostos.nota_foto, s.rostos.medidas, s.rostos.paginas = dedos, foto, 1, [{}]
    return veredito(s, list(falhas), list(avisos), falta, urgente, list(cob))
rosto = "Olhe o rosto: passaporte diz SEXO M (HOMEM)"
assert ver(avisos=[rosto]) == ("APROVAR", "tudo confere, se o rosto combinar com SEXO M")
assert ver(docs={})[0] == ver(cob=["passaporte/nome"])[0] == ver(foto=-1)[0] == ver(falta="Ainda falta abrir: X")[0] == "FALTA LER"
assert ver(avisos=["Entrevista ainda não lida (motivo): abra"])[0] == ver(docs=dict(licenca={}))[0] == "FALTA LER"
assert ver(falhas=["Passaporte vencido em 1.1.82"]) == ("RECUSAR", "Passaporte vencido em 1.1.82")
nd = "Nome diferente: passaporte A x vacina B"
assert ver(falhas=[nd])[0] == "CONFERIR" and ver(falhas=[nd], docs=dict(registro=dict(digitais="diferentes")))[0] == "RECUSAR"
assert ver(falhas=["CONTRABANDO na revista", "x"])[0] == "DETER" and ver(urgente=True, falta="F")[0] == "CONFERIR"
assert "DETER" in ver(falhas=["x"], avisos=["CONFIRA: PARECE O PROCURADO nº 1 (de cima para baixo), pela foto"])[1]
assert ver(dedos=[.8] * 5)[0] == "RECUSAR" and ver(dedos=[1] * 5, foto=.2)[0] == "APROVAR"
from monitor_papers.veredito import apontar, passos              # recusar exige achar o motivo, carimbar a razao e so entao recusar
for t, p in {"Nome diferente: passaporte ANA x garantia de asilo BIA": "nome em passaporte + nome em garantia de asilo",
             "Número diferente: passaporte A1 x licença B2": "número em passaporte + número em licença",
             "Nacionalidade diferente: passaporte FED.UNIDA x licença IMPOR": "nacionalidade em passaporte + nacionalidade em licença",
             "Nome fora do registro de digitais: vacina BIA. O registro diz": "nome em vacina + nome no registro de digitais",
             "Falta o selo: visto de trabalho": "selo em visto de trabalho + selos válidos no livro"}.items():
    assert apontar(t) == p, (t, apontar(t))
import re as _re
fonte_regras = open(os.path.join(AQUI, "..", "src", "monitor_papers", "regras.py"), encoding="utf-8").read()
for t in _re.findall(r'falhas\.append\(f?"([^{"]{6,})', fonte_regras):    # toda falha precisa dizer o que apontar
    exemplo = t + ("passaporte X x licença Y" if "diferente" in t else "licença X. Y")
    assert apontar(exemplo), t
f1 = ["Passaporte vencido em 28.12.1982"]
assert [x[:2] for x in passos(("RECUSAR", ""), f1, [])] == ["1)", "2)", "3)"] and "RAZÃO" in passos(("RECUSAR", ""), f1, [])[1]
assert passos(("APROVAR", ""), [], []) == [] and "DETER" in passos(("CONFERIR", "PARECE O PROCURADO nº 1"), f1, ["CONFIRA: PARECE O PROCURADO nº 1"])[1]
from monitor_papers.comparacao import comparado, conferem, resolvido    # inspecao: OS DADOS CONFEREM tira o aviso (casos reais)
assert "J" in "".join(F["misto"].values()).upper()
im, hb = abrir("insp_foto"), abrir("insp_conferem")
assert conferem(im) and conferem(hb) and not any(conferem(abrir(n)) for n in ("doc_14", "doc_15", "doc_03", "doc_01"))
def preparar(foto=True):
    s = Sessao(F)
    s.atualizar(abrir("procurado_01"))
    s.docs = dict(passaporte=dict(nome="Kotulak,Benjamen", sexo="M"), licenca=dict(aparencia="CABELOCURTO", estadia="1MÊS"))
    s.rostos.foto = im.crop((301, 216, 341, 264)) if foto else abrir("doc_01").crop((301, 216, 341, 264))
    s.cores = {c for n, c in im.crop((60, 130, 140, 205)).getcolors(20000) if n > 30} - {(25, 18, 18), (37, 27, 27), (50, 37, 37)}
    s.rostos.nota_foto, s.rostos.medidas, s.rostos.quadros = .55, 3, 9
    s.res = [], s.rostos.avisos(s.docs)
    return s
s = preparar()
assert any("DUVIDOSA" in x for x in s.res[1]) and not s.rostos.foto_ok()
r = s.atualizar(im)
assert s.conferido == {"foto"} and s.rostos.foto_ok() and not any("DUVIDOSA" in x for x in r[1]) and any("O jogo confirmou" in x for x in r[1]), r
assert any("SEXO" in x for x in r[1])                                           # so tira o que foi comparado
assert sum("O jogo confirmou" in x for x in s.atualizar(im)[1]) == 1
s.trocar(None)
assert s.conferido == set() and not s.rostos.confere                          # nao passa para a proxima pessoa
s = preparar(foto=False)
s.atualizar(im)
assert s.conferido == set()                                                   # outra foto: nao vale
s = preparar()
s.atualizar(hb)
assert s.conferido == {"estadia"} and any("DUVIDOSA" in x for x in s.res[1]), s.conferido
s = preparar()
s.atualizar(abrir("doc_14"))
assert s.conferido == set()
assert resolvido("CONFIRA: a pessoa disse 'x', mas a licença diz estadia 1MÊS", {"estadia"}) and not resolvido("CONFIRA: a pessoa disse VISITA, mas a licença diz TRABALHO", {"estadia"})
from monitor_papers.painel import CH_B, CH_T, CH_V, L_B, L_T, L_V, X, Y, LARG, ALTO, caber, montar   # tudo cabe e nada some calado
assert X > 711 and Y > 99 and X + LARG <= 1815 and Y + ALTO <= 369        # livra megafone, relogio e mesa
def cabe(t, letras, linhas):
    return len(t.split("\n")) <= linhas and all(len(x) <= letras for x in t.split("\n"))
f, a = ["Nome fora do registro de digitais: vacina GARINABOENDER. O registro diz que não há nome alternativo: aponte e recuse ou detenha"], [
    "CONFIRA: FOTO DUVIDOSA. Compare rosto e foto do passaporte (cabelo, queixo, nariz, olhos). Na dúvida, aponte os dois e peça as digitais",
    "Olhe o rosto: passaporte diz SEXO F (MULHER)", "Olhe o rosto: a licença diz CABELO CURTO. Se não bater, peça as digitais"]
for v, fs, av in ((("RECUSAR", f[0].split(". ")[0]), f, a), (("CONFERIR", "FOTO DUVIDOSA"), [], a), (("APROVAR", "tudo confere"), [], a[1:]), (None, [], []),
                  (("RECUSAR", "x"), f * 8, a * 5)):
    x = montar(v, passos(v, fs, av), fs, av, None, False, ["vacina", "passaporte"], [])
    assert cabe(x[0], CH_V, L_V) and cabe(x[1], CH_T, L_T) and cabe(x[2], CH_B, L_B), x
assert "aviso(s)" in x[2]
falta = "FALHA: FALTA LICENÇA DE ENTRADA (diplomata usa autorização; asilo usa garantia).\n  1) Está no balcão? Abra na mesa.\n  2) Aponte a regra: X.\n  3) Só recuse se a pessoa não entregar"
x = montar(("CONFERIR", "falta documento"), [], [], [], falta, True, ["vacina"], [])
assert x[0] == "CONFERIR: falta licença de entrada" and x[1].count("\n") == 2 and "Só recuse" in x[1], x
assert caber(["a" * 40 + " b"] * 30, 60, 3).endswith("aviso(s)") and caber([], 60, 3) == ""
im = abrir("revista_sexo_errado")                 # caso real: Ashley Surridge, passaporte M, corpo de mulher
assert revista(im) == ("F", 0) and contrabando(im) == 0
s = Sessao(F)
r = s.atualizar(im)
assert r[0][0] == "Sexo errado: passaporte diz HOMEM, a revista mostra MULHER", r
v = veredito(s, *r, None, False, [])
assert v[0] == "RECUSAR" and "sexo no passaporte + foto da revista" in passos(v, *r)[0]
for n, sx in (("revista_f_costas", "F"), ("revista_f_frente", "F"), ("revista_m_costas", "M"), ("revista_m_frente", "M")):
    for sp in "MF":
        s = Sessao(F)
        s.atualizar(abrir(n))
        s.docs["passaporte"] = dict(s.docs.get("passaporte", {}), sexo=sp)
        s.rostos.ultima = None
        fora = [x for x in s.atualizar(abrir(n))[0] if "Sexo errado" in x]
        assert bool(fora) == (sp != sx) or s.docs["passaporte"]["sexo"] != sp, (n, sp, fora)
from monitor_papers.monitor import guardar_corpo                 # corpo sem referencia (costas da Olga) fica guardado uma vez so
tmp = tempfile.mkdtemp()
s = Sessao(F)
for _ in range(3):
    s.atualizar(abrir("contrabando_01"))
    guardar_corpo(abrir("contrabando_01"), s, tmp)
assert s.rostos.sexo_certo is None and len(os.listdir(tmp)) == 1, os.listdir(tmp)
shutil.rmtree(tmp)
r = ler_registro(abrir("registro_g"), F)          # caso real: a perna do g era cortada e virava "maanuch"
assert r == dict(nome="magnuchvendinski", alt=""), r
assert ler_tela(abrir("revista_sexo_errado"), F)["passaporte"]["nome"].lower() == "surridge,ashley"      # perna do g e do y
assert ler_tela(abrir("fala_182836_011"), F)["passaporte"]["nome"].lower() == "repkin,yuriy"
t = ler_tela(abrir("ident_novas"), F)
assert t["identidade"]["sobrenome"] == "ZWEGAT," and t["vacina"]["nome"] == "PETREZWEGAT", t
assert not any("Letras" in x for x in verificar(t, None, "")[1])
from datetime import date                         # caso inteiro do Magnuch: o vencimento e o motivo principal
DM = dict(passaporte=dict(nome="Vendinski,Magnuch"), vacina=dict(nome="MAGNUCHVENDINSKI"), registro=dict(nome="outrapessoa", alt="", digitais="iguais"),
          asilo=dict(prenome="MAGNUCH", sobrenome="VENDINSKI", validade="14.12.1982"))
fa, av = verificar(DM, date(1983, 1, 4), "")
s = Sessao(F)
s.docs = DM
assert veredito(s, fa, av, None, False, [])[1].startswith("Garantia de asilo vencida em 14.12.1982"), fa
im = abrir("cabelo_anelado")                      # caso real: Geraldine Franchevska
assert ler_tela(im, F)["vacina"]["nome"] == "GERALDINEFRANCHEVSKA"      # nome comprido comeca antes da caixa antiga
LG = dict(aparencia="CABELOCURTOANELADO", altura="172cm")
s = Sessao(F)
s.atualizar(im)
s.docs["licenca"] = dict(LG)
s.rostos.ultima = None
r = s.atualizar(abrir("cabelo_anelado"))
assert s.docs["licenca"]["aparencia"] == LG["aparencia"] and s.rostos.lateral, "a regra do cabelo precisa ter rodado"
assert not any("não parece" in x for x in r[1]) and any("CABELO CURTO ANELADO. Se não bater" in x for x in r[1]), r
from monitor_papers.comparacao import comparado, cores_rosto
co = cores_rosto(im)
assert comparado(abrir("insp_anelado"), F, None, co, dict(licenca=LG)) == {"aparencia"}
assert comparado(abrir("insp_altura_anelado"), F, None, co, dict(licenca=LG)) == {"altura"}
im = abrir("altura_digitais_ok")                  # caso real: Vedran Markulj, altura errada e digitais iguais, aprovado sem multa
s = Sessao(F)
s.atualizar(im)
for dedos in ([.99] * 5, [.99, .99, .5, .5, .5], []):
    s.rostos.alturas, s.rostos.dedos, s.rostos.ultima = [179] * 5, dedos, None
    av = s.rostos.avisos(s.docs)
    assert any(x.startswith("CONFIRA: ALTURA 186 cm") for x in av) == (dedos != [.99] * 5), (dedos, av)
    assert any(x.startswith("A altura não bate (186") for x in av) == (dedos == [.99] * 5), (dedos, av)
    s.rostos.paginas = s.rostos.paginas or [{}]
    esperado = "CONFERIR" if not dedos else "APROVAR" if min(dedos) > .9 else "RECUSAR"
    assert veredito(s, [], av, None, False, [])[0] == esperado, (dedos, veredito(s, [], av, None, False, []))
from monitor_papers.rostos import legivel
assert legivel("CABELOCHANELANELADO") == "CABELO CHANEL ANELADO" and legivel("CABELOCHANEL") == "CABELO CHANEL"
assert "Bostan" in str(ler_tela(abrir("cidade_errada"), F)["passaporte"])      # caso real: Ilkka Savovski, Fed. Unida
s = Sessao(F)
r = s.atualizar(abrir("cidade_errada"))
v = veredito(s, *r, None, False, [])
assert v == ("DETER", "Cidade Bostan não pertence a FED.UNIDA"), v
p4 = passos(v, *r)
assert "cidades do país no livro" in p4[0] and "DETER" in p4[1] and "RECUSADO" in p4[2], p4
f4 = ["Passaporte vencido em 02.01.1983", "Cidade Bostan não pertence a FED.UNIDA"]
v = ver(falhas=f4)
assert v[0] == "DETER" and "(e mais 1)" in v[1] and "Passaporte vencido" in passos(v, f4, [])[3], v
assert ver(falhas=f4[:1])[0] == "RECUSAR"
s = Sessao(F)                                     # caso real: Nikola Gill nao tem passaporte e o jogo da um papel so para recusar
r = s.atualizar(abrir("visto_temporario"))
assert s.temporario and r[0][0].startswith("Sem passaporte"), r
v = veredito(s, *r, *faltando(s, 0), [])
assert v[0] == "RECUSAR" and "RAZÃO no visto temporário" in passos(v, *r)[0], v
s.docs["passaporte"] = {}                         # se o passaporte aparecer depois, a falha some
s.rostos.ultima = None
assert not any("Sem passaporte" in x for x in s.atualizar(abrir("visto_temporario"))[0])
s = Sessao(F)
s.atualizar(abrir("doc_01"))
assert not s.temporario
s.docs = dict(licenca=dict(nacionalidade="KOLECHIA"))
s.desde = 0
assert "VISTO TEMPORÁRIO" in faltando(s, 111)[0]
s = Sessao(F)                                     # caso real: Armenansky Abbot, distrito LENDIFORME (o certo e Lendiforma)
r = s.atualizar(abrir("distrito_errado"))
v = veredito(s, *r, None, False, [])
assert s.pode_deter and v[0] == "DETER" and "LENDIFORME" in v[1], v
assert "aperte DETER" in passos(v, *r, s.pode_deter)[0]
s.pode_deter = False                              # antes de apontar: diz o que apontar
v = veredito(s, *r, None, False, [])
assert v[0] == "DETER" and "distritos no livro" in passos(v, *r)[0], passos(v, *r)
s.docs, s.pode_deter = dict(passaporte={}), True
assert veredito(s, [], [], None, False, [])[0] == "DETER"
assert veredito(s, ["Passaporte vencido em 02.01.1983"], [], None, False, [])[0] == "DETER"
s = Sessao(F)
s.atualizar(abrir("registro_sem_alt_2"))
assert s.pode_deter
s.atualizar(abrir("cidade_errada"))
assert not s.pode_deter
s = Sessao(F)                                     # caso real: Stefani Ivers, numero do passaporte x vacina
r = s.atualizar(abrir("numero_errado"))
v = veredito(s, *r, None, False, [])
assert s.pode_deter and v[0] == "DETER" and "FJSVW-7S559" in v[1] and "aperte DETER" in passos(v, *r, True)[0], v
s.pode_deter = False
v = veredito(s, *r, None, False, [])
assert v[0] == "DETER" and "número em passaporte" in passos(v, *r)[0], v
s = Sessao(F)                                     # primeiro selo falso real: Nita Parmar, quadrado com M.D.A
r = s.atualizar(abrir("selo_falso"))
assert s.pode_deter and len(r[0]) == 1 and r[0][0].startswith("Selo falso: licença"), r
s.pode_deter = False
v = veredito(s, *r, None, False, [])
assert v == ("DETER", "Selo falso: licença") and "selos válidos no livro" in passos(v, *r)[0], v
t = ler_tela(abrir("licenca_cedilha"), F)["licenca"]["aparencia"]
assert t == "CABEÇAPEQUENA" and legivel(t) == "CABEÇA PEQUENA", t
im = abrir("asilo_vencido")                       # caso real: o vencimento ficou escondido atras de tres falhas de nome
assert advertencia.ler_papel(abrir("demerito_vencimento"), F)[1] == "Garantia de Asilo: Vencimento inválido(a)"
f3 = ["Nome fora do registro de digitais: passaporte, vacina ANA. O registro", "Garantia de asilo vencida em 14.12.1982"]
v = ver(falhas=f3)
assert v == ("RECUSAR", "Garantia de asilo vencida em 14.12.1982 (e mais 1)"), v
p3 = passos(v, f3, [])
assert "validade da garantia" in p3[0] and "Nome fora do registro" in p3[3], p3
x = montar(v, p3, f3, [], None, False, ["vacina"], [])
assert "vencida em 14.12.1982" in x[0] and "Nome fora" in x[1] and x[2].index("vencida") < x[2].index("Nome fora"), x
D0 = dict(passaporte=dict(nome="Vendinski,Magnuch"), vacina=dict(nome="MAGNUCHVENDINSKI"))
fa, av = verificar(dict(D0, registro=dict(nome="maanuchvendinski", alt="", digitais="iguais")), None, "")
assert fa == [] and any(x.startswith("CONFIRA: nome no registro") for x in av), (fa, av)
fa, av = verificar(dict(D0, registro=dict(nome="outrapessoa", alt="", digitais="iguais")), None, "")
assert len(fa) == 1 and "passaporte, vacina MAGNUCHVENDINSKI" in fa[0], fa
from monitor_papers.comparacao import nome_registro
im = abrir("insp_registro")
assert nome_registro(im, F) == "magnuchvendinski" and nome_registro(abrir("insp_foto"), F) == ""
s = Sessao(F)                                     # se a leitura falhar, o OS DADOS CONFEREM do jogo derruba a falha
s.docs = dict(vacina=dict(nome="MAGNUCHVENDINSKI"), registro=dict(nome="outrapessoa", alt=""))
s.res = verificar(s.docs, None, "")
assert len(s.res[0]) == 1
assert s.atualizar(im)[0] == [] and verificar(s.docs, None, "")[0] == []
R = Rostos()                                      # revista limpa so depois de ver os dois lados
for n, k in (("revista_f_costas", 0), ("revista_f_costas", 1), ("revista_f_frente", 1), ("revista_f_frente", 2)):
    R.atualizar(abrir(n))
    assert len(R.lados) == k, (n, len(R.lados))
assert R.revista_limpa()
im = abrir("rep_02")
assert rodar(im) == (["Cartão sem vacina contra pólio"], []), rodar(im)
assert "licenca/nome" in cobertos(ler_tela(im, F))
s = Sessao(F)                                     # documentos vistos em momentos diferentes se somam
s.atualizar(abrir("doc_09"))
s.atualizar(abrir("doc_11"))
r = s.atualizar(abrir("doc_10"))
assert set(s.docs) == {"passaporte", "vacina", "identidade"} and "nome" in s.docs["passaporte"] and r[0] == [POLIO], r
s.atualizar(vazia)
assert s.docs                                      # um quadro vazio pode ser transicao
s.atualizar(vazia.copy())
assert s.docs == {}                               # pessoa saiu: limpa tudo
print("TODOS OS TESTES PASSARAM")
