"""Rosto, foto, procurados, cabelo, altura e sexo pelo nome."""
from itertools import permutations
from apoio import *
from monitor_papers.aparencia import cabelo_lateral, legivel
from monitor_papers.nomes import sexo_do_nome
from monitor_papers.pessoa import Rostos
from monitor_papers.procurados import cartaz, foto_no_cartaz, parece_procurado
from monitor_papers.rostos import CABINE, FOTO_OK, binario, foto_passaporte, meia_cena, parece_foto, rosto_cabine

pessoas = [(foto_passaporte(abrir(a)), meia_cena(abrir(b))) for a, b in
           (("doc_01", "doc_01"), ("rep_01", "novo_01"), ("kol_01", "kol_01"), ("uf_01", "uf_02"))]
for i, (ft, cena) in enumerate(pessoas):
    assert parece_foto(ft, cena) >= .55, i
    for j, (_, outra) in enumerate(pessoas):
        assert i == j or parece_foto(ft, outra) < .45, (i, j)

im = abrir("peso_98")                             # erro marcado com F9: lia ?8
assert balanca(im, F)[1] == "98" and not any("peso" in x for x in rodar(im)[1])
r = Sessao(F).atualizar(abrir("peso_98"))   # caso real: multa por "Descricao invalida"
assert any(x.startswith("CONFIRA: a licença diz CABELO COMPRIDO") for x in r[1]), r

assert max(cabelo_lateral(abrir("doc_01").crop(CABINE))) >= 10      # cabelo comprido de verdade
assert [legivel(x) for x in ("CABELOCOMCOQUE", "CABELOCURTOLISO", "CABELOPRETO", "CALVO")] == ["CABELO COM COQUE", "CABELO CURTO LISO", "CABELO PRETO", "CALVO"]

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

for nome, sx in {"Todorov,petko": "M", "Romanoff,Irina": "F", "Repkin,YuriY": "M", "Watovna,Sara": "F", "Solvich,Janel": "F",
                 "Haiken,Tenchi": None, "pestrova,Megan": "F", "poirier,Frederic": "M", "BoYdicus,Markovski": None}.items():
    assert sexo_do_nome(nome) == sx, nome
def sexo(nome, sp):
    return [x for x in Rostos().avisos(dict(passaporte=dict(nome=nome, sexo=sp))) if "SEXO" in x]
assert sexo("Repkin,YuriY", "F")[0].startswith("CONFIRA") and sexo("Watovna,Sara", "F")[0].startswith("Olhe o rosto")   # caso real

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

assert legivel("CABELOCHANELANELADO") == "CABELO CHANEL ANELADO" and legivel("CABELOCHANEL") == "CABELO CHANEL"

t = ler_tela(abrir("licenca_cedilha"), F)["licenca"]["aparencia"]
assert t == "CABEÇAPEQUENA" and legivel(t) == "CABEÇA PEQUENA", t
assert legivel("ACIMADOPESO") == "ACIMA DO PESO"
assert sexo("Livinusk,Kristopher", "F")[0].startswith("CONFIRA") and sexo("Livinusk,Kristopher", "M")[0].startswith("Olhe o rosto")
