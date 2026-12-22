"""Respostas da pessoa x licenca."""
from apoio import *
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
