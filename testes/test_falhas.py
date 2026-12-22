"""O monitor nao pode travar calado, nem ler a janela de outro programa."""
import shutil, sys, tempfile, tkinter, types
from apoio import *
from monitor_papers import advertencia, captura, gravacao, monitor

tmp = tempfile.mkdtemp()
gravacao.SAIDA = tmp
ruim = os.path.join(tmp, "arquivo")               # um arquivo no lugar da pasta: toda gravacao falha
open(ruim, "w").close()
log = lambda: open(os.path.join(tmp, "erros.txt"), encoding="utf-8").read()

s = types.SimpleNamespace(rostos=types.SimpleNamespace(rev=(None, 2000)), corpos=[], docs=dict(passaporte=dict(sexo="?")))
gravacao.guardar_corpo(vazia, s, os.path.join(tmp, "corpos"))     # sexo ilegivel virava nome de arquivo invalido
assert [x[-6:] for x in os.listdir(os.path.join(tmp, "corpos"))] == ["_x.png"]
cheia = os.path.join(tmp, "amostras")            # pasta cheia: entra a nova e sai a mais velha
os.makedirs(cheia)
for i in range(3):
    vazia.save(os.path.join(cheia, f"20260101_00000{i}.png"))
gravacao.guardar_amostra(vazia, {}, cheia, 3)
assert len(os.listdir(cheia)) == 3 and "20260101_000000.png" not in os.listdir(cheia), os.listdir(cheia)
s.corpos = []
gravacao.guardar_corpo(vazia, s, ruim)
gravacao.guardar_ultima((vazia, {}, None), ruim)
assert log().count("Traceback") == 2
assert "NÃO consegui guardar" in advertencia.guardar(vazia, "x", None, ruim)
assert "Caso guardado" in advertencia.guardar(vazia, "x", None, os.path.join(tmp, "adv"))


class Falso:                                      # painel de mentira: guarda o que seria mostrado e agendado
    def __init__(self, _):
        self.raiz, self.fila, self.tela = self, [], ()
    def after(self, ms, f):
        self.fila.append(f)
    def mostrar(self, *a):
        self.tela = a
    def posicionar(self): pass
    def mainloop(self): pass
    def texto(self):
        return str(self.tela)


paineis = []
monitor.Painel = lambda f: paineis.append(Falso(f)) or paineis[0]
tela = Image.open(os.path.join(CAPTURAS, "01.png")).convert("RGB")
def quebrar():
    raise ValueError("quebrou de proposito")
monitor.capturar = lambda: tela
monitor.main()
t = paineis[0]
def ciclo():
    f = next(x for x in t.fila if x.__name__ == "ciclo")
    t.fila.remove(f)
    f()
    assert sum(x.__name__ == "ciclo" for x in t.fila) == 1, "o ciclo parou"
ciclo()
assert "Aguardando a próxima pessoa" in t.texto()
monitor.capturar = quebrar
for _ in range(3):
    ciclo()
    assert "ERRO NO MONITOR" in t.texto() and "APROVAR" not in t.texto(), t.texto()
assert log().count("ValueError: quebrou de proposito") == 1
monitor.capturar = lambda: tela                   # voltou: segue lendo
ciclo()
assert "Aguardando a próxima pessoa" in t.texto(), t.texto()
shutil.rmtree(tmp)

r = tkinter.Tk()                                  # janela com o titulo do jogo, mas de outro programa
r.title(captura.TITULO)
r.update()
h = captura.u.FindWindowExW(None, None, None, captura.TITULO)
assert h and captura.programa(h) != captura.PROGRAMA or captura.janela()
real, captura.PROGRAMA = captura.PROGRAMA, os.path.basename(sys.executable).lower()
minha = captura.janela()
assert minha and captura.programa(minha) == captura.PROGRAMA, "o nome do programa precisa ser lido de verdade"
captura.PROGRAMA = real
assert captura.janela() != minha
r.destroy()
