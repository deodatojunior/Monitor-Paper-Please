"""Leitura de cada documento e regras do livro."""
import glob
from datetime import date
from apoio import *
from monitor_papers.pendencias import cobertos
from monitor_papers.regras import CIDADES, exigidos

for f in sorted(glob.glob(os.path.join(CAPTURAS, "doc_*.png"))):
    im = Image.open(f).convert("RGB")
    print(f[-6:-4], "INSPECAO" if inspecao(im) else (str(relogio(im, F)), balanca(im, F)[1], ler_tela(im, F), rodar(im)))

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

assert "identidade" in exigidos(ler_tela(abrir("doc_10"), F)) and "licenca" in exigidos(ler_tela(abrir("uf_01"), F))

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

assert rodar(abrir("ident_03")) == (["Nascimento diferente: passaporte 04.01.1934 x identidade 16.02.1930"], [])
assert rodar(abrir("uf_03"))[0] == ["Cidade Tsunkeido não pertence a FED.UNIDA"]

assert ler_tela(abrir("kol_8"), F)["passaporte"]["numero"] == "89WW1-W1RFR"

d = ler_tela(abrir("ident_04"), F)["identidade"]   # F9: faltavam o D e o P da identidade
assert (d["sobrenome"], d["prenome"]) == ("POIRIER,", "FREDERIC"), d

def cidade(c):                                    # caso real: Alexander Reed, "Haihon" no lugar de "Haihan"
    return verificar(dict(passaporte=dict(pais="IMPOR", cidade=c)), date(1983, 1, 4), "")[0]
assert cidade("Haihan") == [] and "no livro é HAIHAN" in cidade("Haihon")[0] and "parecido" not in cidade("Vedor")[0]
i = ler_tela(abrir("identidade_bku"), F)["identidade"]   # B, K e U na identidade
assert i == dict(sobrenome="OBETKOFF,", prenome="TINA", nascimento="04.01.1931", altura="176cm", peso="55kg", distrito="DISTRITOBURNTON"), i
assert all(set("BKUHJPY") <= set(F[t].values()) for t in ("ident", "faixa"))

assert ler_tela(abrir("revista_sexo_errado"), F)["passaporte"]["nome"].lower() == "surridge,ashley"      # perna do g e do y
assert ler_tela(abrir("fala_182836_011"), F)["passaporte"]["nome"].lower() == "repkin,yuriy"
t = ler_tela(abrir("ident_novas"), F)
assert t["identidade"]["sobrenome"] == "ZWEGAT," and t["vacina"]["nome"] == "PETREZWEGAT", t
assert not any("Letras" in x for x in verificar(t, None, "")[1])

im = abrir("rep_02")
assert rodar(im) == (["Cartão sem vacina contra pólio"], []), rodar(im)
assert "licenca/nome" in cobertos(ler_tela(im, F))

im = abrir("perna_y_data")                        # caso real: Natanya Winchova, a perna do y entrava na data e o M do numero era cortado
p = ler_tela(im, F)["passaporte"]
assert (p["nascimento"], p["numero"]) == ("23.10.1933", "MC6M2-TUNPW") and rodar(im) == ([], []), (p, rodar(im))
assert ler_tela(abrir("sint_visto_cedilha"), F)["visto"]["ramo"] == "ÇPERARIADO"      # caso real: visto de ADMINISTRAÇÃO

s = Sessao(F)                                     # caso real: apostrofo em Arbo'Ja Oliveira'Va; licenca diz 154 cm e a regua uns 171
for n in ("apostrofo_vacina", "apostrofo_passaporte", "apostrofo_licenca"):
    r = s.atualizar(abrir(n))
assert s.docs["passaporte"]["nome"] == "Oliveira'Va,Arbo'Ja" and s.docs["vacina"]["nome"] == s.docs["licenca"]["nome"] == "ARBO'JAOLIVEIRA'VA", s.docs
assert r[0] == [] and not any("Letras" in x for x in r[1]) and any(x.startswith("CONFIRA: ALTURA 154 cm") for x in r[1]), r
