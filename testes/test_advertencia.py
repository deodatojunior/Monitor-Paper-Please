"""Papel rosa: le o motivo e liga a quem saiu."""
import shutil, tempfile
from apoio import *
from monitor_papers import advertencia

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
