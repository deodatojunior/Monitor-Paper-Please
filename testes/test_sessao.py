"""Troca de pessoa, documentos que faltam e o que fica gravado."""
import json, shutil, tempfile
from apoio import *
from monitor_papers.gravacao import guardar_ultima, marcar_erro
from monitor_papers.pendencias import faltando
from monitor_papers.veredito import passos, veredito

s = Sessao(F)                                     # licenca nao apresentada
assert faltando(s, 0) == (None, False)
s.atualizar(abrir("uf_01"))
assert not faltando(s, 100)[1] and "LICENÇA" in faltando(s, 105)[0]
assert faltando(s, 111)[1] and faltando(s, 111)[0].startswith("FALHA: FALTA") and "LICENÇA DE ENTRADA" in faltando(s, 111)[0]
assert "Estrangeiro deve ter Licença de Acesso" in faltando(s, 111)[0] and "Só recuse" in faltando(s, 111)[0]
s.docs.update({n: {} for n in ("vacina", "licenca")})
assert faltando(s, 200) == (None, False)          # some quando a licenca e aberta

s, tmp = Sessao(F), tempfile.mkdtemp()            # F9 depois que a pessoa saiu
s.atualizar(abrir("procurado_01"))
vaga = abrir("demerito_01")
s.atualizar(vaga)
s.atualizar(vaga.copy())                         # vazio so vale com dois quadros
n = marcar_erro(vaga, s, "x", tmp)
assert "Sochorovski" in json.load(open(n + ".json", encoding="utf-8"))["anterior"]["docs"]["passaporte"]["nome"]
assert Image.open(n + "_anterior.png").tobytes() == abrir("procurado_01").tobytes()
shutil.rmtree(tmp)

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

s = Sessao(F)                                     # digito pela metade na transicao nao pode apagar o que foi lido
s.atualizar(abrir("procurado_01"))
meio = abrir("procurado_01")
for x in range(150, 165):
    if (66, 42, 28) == meio.getpixel((x, 300)):
        meio.putpixel((x, 300), (0, 0, 0))

assert "?" in balanca(meio, F)[1], balanca(meio, F)
for _ in range(3):
    s.atualizar(meio.copy())
assert s.docs and s.anterior is None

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

s = Sessao(F)                                     # documentos vistos em momentos diferentes se somam
s.atualizar(abrir("doc_09"))
s.atualizar(abrir("doc_11"))
r = s.atualizar(abrir("doc_10"))
assert set(s.docs) == {"passaporte", "vacina", "identidade"} and "nome" in s.docs["passaporte"] and r[0] == [POLIO], r
s.atualizar(vazia)
assert s.docs                                      # um quadro vazio pode ser transicao
s.atualizar(vazia.copy())
assert s.docs == {}                               # pessoa saiu: limpa tudo
