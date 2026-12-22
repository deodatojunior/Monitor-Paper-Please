"""Garantia de asilo."""
from datetime import date
from apoio import *
from monitor_papers import advertencia
from monitor_papers.painel import montar
from monitor_papers.regras import exigidos
from monitor_papers.rostos import binario, foto_asilo, parece_asilo, rosto_cabine
from monitor_papers.veredito import passos, veredito

im = abrir("asilo_01")
S0 = ler_tela(im, F)["asilo"]
assert S0 == dict(selo="valido", prenome="OLGA", sobrenome="STRUZAN", pais="ANTEGRIA", numero="VX9SX-41KMJ", nascimento="05.07.1940",
                  altura="173cm", peso="49kg", validade="11.01.1983"), S0
fa = foto_asilo(im)
assert parece_asilo(fa, binario(rosto_cabine(im))) > .6
for n in ("impor_01", "doc_01", "peso_98", "altura_errada", "altura_194"):
    assert parece_asilo(fa, binario(rosto_cabine(abrir(n)))) < .4, n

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

DM = dict(passaporte=dict(nome="Vendinski,Magnuch"), vacina=dict(nome="MAGNUCHVENDINSKI"), registro=dict(nome="outrapessoa", alt="", digitais="iguais"),
          asilo=dict(prenome="MAGNUCH", sobrenome="VENDINSKI", validade="14.12.1982"))
fa, av = verificar(DM, date(1983, 1, 4), "")
s = Sessao(F)
s.docs = DM
assert veredito(s, fa, av, None, False, [])[1].startswith("Garantia de asilo vencida em 14.12.1982"), fa

im = abrir("asilo_vencido")                       # caso real: o vencimento ficou escondido atras de tres falhas de nome
assert advertencia.ler_papel(abrir("demerito_vencimento"), F)[1] == "Garantia de Asilo: Vencimento inválido(a)"
f3 = ["Nome fora do registro de digitais: passaporte, vacina ANA. O registro", "Garantia de asilo vencida em 14.12.1982"]
v = ver(falhas=f3)
assert v == ("RECUSAR", "Garantia de asilo vencida em 14.12.1982 (e mais 1)"), v
p3 = passos(v, f3, [])
assert "validade da garantia" in p3[0] and "Nome fora do registro" in p3[3], p3
x = montar(v, p3, f3, [], None, False, ["vacina"], [])
assert "vencida em 14.12.1982" in x[0] and "Nome fora" in x[1] and x[2].index("vencida") < x[2].index("Nome fora"), x
