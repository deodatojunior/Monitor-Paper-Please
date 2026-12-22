"""Digitais, registro e nomes alternativos."""
from apoio import *
from monitor_papers.digitais import *
from monitor_papers.digitais import ler_registro
from monitor_papers.veredito import veredito

im = abrir("digitais_02")
dc, dr = dedos(im, M_COLHIDA, COLHIDA), dedos(im, M_REGISTRO, REGISTRO)
assert min(comparar(dc, dr)) >= .9
for i in range(5):                                # dedo trocado (simulado) tem de ser apontado
    for j in range(5):
        assert i == j or iguais(dc[i], dr[j]) < .9, (i, j)

assert any("5 dedos parecem iguais" in x for x in Sessao(F).atualizar(im)[1])
assert any("arraste a tirinha" in x for x in Sessao(F).atualizar(abrir("digitais_01"))[1])
assert ler_tela(abrir("digitais_01"), F)["licenca"]["nacionalidade"] == "OBRISTÃO"

s = Sessao(F)                                     # caso real: recusar aqui gerou "Aplicante cumpria requisitos"
r = s.atualizar(abrir("digitais_descricao_1"))
assert any(x.startswith("Olhe o rosto") and "digitais" in x for x in r[1]), r
r = s.atualizar(abrir("digitais_descricao_2"))
assert r[0] == [] and any("NÃO são motivo" in x for x in r[1]) and not any(x.startswith(("CONFIRA", "Olhe o rosto")) for x in r[1]), r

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

s = Sessao(F)                                     # caso real: Arun Bradlen, digitais de outra pessoa
r = s.atualizar(abrir("digitais_falsas"))
assert s.docs["registro"]["digitais"] == "diferentes" and any("dedo 1, 2, 3, 4, 5" in x for x in r[1]), r

r = ler_registro(abrir("registro_g"), F)          # caso real: a perna do g era cortada e virava "maanuch"
assert r == dict(nome="magnuchvendinski", alt=""), r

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

D0 = dict(passaporte=dict(nome="Vendinski,Magnuch"), vacina=dict(nome="MAGNUCHVENDINSKI"))
fa, av = verificar(dict(D0, registro=dict(nome="maanuchvendinski", alt="", digitais="iguais")), None, "")
assert fa == [] and any(x.startswith("CONFIRA: nome no registro") for x in av), (fa, av)
fa, av = verificar(dict(D0, registro=dict(nome="outrapessoa", alt="", digitais="iguais")), None, "")
assert len(fa) == 1 and "passaporte, vacina MAGNUCHVENDINSKI" in fa[0], fa

s = Sessao(F)                                     # caso real: Zefran, so o dedo 5 "diferente" era erro de leitura
s.docs = dict(passaporte=dict(nome="Niakolya,Zefran"), licenca=dict(nome="ZEFRANNIAKOLYI"))
s.rostos.dedos, s.rostos.nota_foto, s.rostos.medidas, s.rostos.paginas = [1, 1, 1, 1, .8], .8, 1, [{}]
av = s.rostos.avisos(s.docs)
assert not s.rostos.outra_pessoa() and any("não li bem o dedo 5" in x for x in av) and not any("recuse" in x and "dedo" in x for x in av), av
s.docs["registro"] = dict(nome="zefranniakolya", alt="zefranniakolyi", digitais="duvidosas")
fa, a2 = verificar(s.docs, None, "")
assert veredito(s, fa, a2 + av, None, False, [])[0] == "CONFERIR"
from monitor_papers.pessoa import Rostos
im = abrir("digitais_02")
R = Rostos()
R.atualizar(im)
certo, bom = R.colhida, R.dedos
R.dedos, R.colhida = [1, 1, 1, 1, .8], None       # um quadro ruim seguido de um bom: fica o bom
R.atualizar(im)
assert min(R.dedos) >= .9
R = Rostos()
for _ in range(3):
    R.atualizar(abrir("digitais_falsas"))
assert R.outra_pessoa(), R.dedos
