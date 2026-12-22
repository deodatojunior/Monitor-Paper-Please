"""Foto da revista: sexo e contrabando."""
import shutil, tempfile
from apoio import *
from monitor_papers.gravacao import guardar_corpo
from monitor_papers.pessoa import Rostos
from monitor_papers.revista import achar_revista, contrabando, revista
from monitor_papers.veredito import passos, veredito

assert revista(abrir("revista_m_frente")) == ("M", 0) == revista(abrir("revista_m_costas"))
im = abrir("revista_f_frente")
assert revista(im) == ("F", 0) and revista(abrir("revista_f_costas")) == ("F", 0)
im.paste((80, 70, 49), (370, 200, 380, 206))      # objeto simulado
assert revista(im)[0] == "F" and revista(im)[1] > 12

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

tmp = tempfile.mkdtemp()
s = Sessao(F)
for _ in range(3):
    s.atualizar(abrir("contrabando_01"))
    guardar_corpo(abrir("contrabando_01"), s, tmp)
assert s.rostos.sexo_certo is None and len(os.listdir(tmp)) == 1, os.listdir(tmp)
shutil.rmtree(tmp)

R = Rostos()                                      # revista limpa so depois de ver os dois lados
for n, k in (("revista_f_costas", 0), ("revista_f_costas", 1), ("revista_f_frente", 1), ("revista_f_frente", 2)):
    R.atualizar(abrir(n))
    assert len(R.lados) == k, (n, len(R.lados))
assert R.revista_limpa()
