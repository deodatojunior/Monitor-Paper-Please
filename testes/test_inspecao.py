"""Modo de inspecao: OS DADOS CONFEREM."""
from apoio import *
from monitor_papers.comparacao import comparado, conferem, cores_rosto, nome_registro, resolvido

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

co = cores_rosto(im)
assert comparado(abrir("insp_anelado"), F, None, co, dict(licenca=LG)) == {"aparencia"}
assert comparado(abrir("insp_altura_anelado"), F, None, co, dict(licenca=LG)) == {"altura"}

im = abrir("insp_registro")
assert nome_registro(im, F) == "magnuchvendinski" and nome_registro(abrir("insp_foto"), F) == ""
s = Sessao(F)                                     # se a leitura falhar, o OS DADOS CONFEREM do jogo derruba a falha
s.docs = dict(vacina=dict(nome="MAGNUCHVENDINSKI"), registro=dict(nome="outrapessoa", alt=""))
s.res = verificar(s.docs, None, "")
assert len(s.res[0]) == 1
assert s.atualizar(im)[0] == [] and verificar(s.docs, None, "")[0] == []
