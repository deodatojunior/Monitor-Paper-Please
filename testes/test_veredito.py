"""O que fazer com a pessoa e os passos para recusar ou deter."""
import re as _re
from apoio import *
from monitor_papers import regras
from monitor_papers.veredito import apontar, passos, veredito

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

for t, p in {"Nome diferente: passaporte ANA x garantia de asilo BIA": "nome em passaporte + nome em garantia de asilo",
             "Número diferente: passaporte A1 x licença B2": "número em passaporte + número em licença",
             "Nacionalidade diferente: passaporte FED.UNIDA x licença IMPOR": "nacionalidade em passaporte + nacionalidade em licença",
             "Nome fora do registro de digitais: vacina BIA. O registro diz": "nome em vacina + nome no registro de digitais",
             "Falta o selo: visto de trabalho": "selo em visto de trabalho + selos válidos no livro"}.items():
    assert apontar(t) == p, (t, apontar(t))

fonte_regras = open(regras.__file__, encoding="utf-8").read()
for t in _re.findall(r'falhas\.append\(f?"([^{"]{6,})', fonte_regras):    # toda falha precisa dizer o que apontar
    exemplo = t + ("passaporte X x licença Y" if "diferente" in t else "licença X. Y")
    assert apontar(exemplo), t
f1 = ["Passaporte vencido em 28.12.1982"]
assert [x[:2] for x in passos(("RECUSAR", ""), f1, [])] == ["1)", "2)", "3)"] and "RAZÃO" in passos(("RECUSAR", ""), f1, [])[1]
assert passos(("APROVAR", ""), [], []) == [] and "DETER" in passos(("CONFERIR", "PARECE O PROCURADO nº 1"), f1, ["CONFIRA: PARECE O PROCURADO nº 1"])[1]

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
