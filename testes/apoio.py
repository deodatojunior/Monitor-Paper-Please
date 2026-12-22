"""O que todos os testes usam: telas reais, leitura e um veredito montado a mao."""
import os
import sys
from PIL import Image

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(AQUI, "..", "src"))       # roda mesmo sem instalar o pacote
CAPTURAS = os.path.join(AQUI, "telas", "capturas")

from monitor_papers.captura import nativo
from monitor_papers.documentos import *
from monitor_papers.regras import igual, verificar
from monitor_papers.sessao import Sessao
from monitor_papers.veredito import veredito

F = carregar()
P_VISTO = (233, 199, 211)
abrir = lambda n: Image.open(os.path.join(CAPTURAS, n + ".png")).convert("RGB")


def rodar(im):
    return verificar(ler_tela(im, F), relogio(im, F), balanca(im, F)[1])


def ver(falhas=(), avisos=(), docs=None, dedos=None, foto=.8, falta=None, urgente=False, cob=()):
    s = Sessao(F)
    s.docs = dict(passaporte=dict(sexo="M")) if docs is None else docs
    s.rostos.dedos, s.rostos.nota_foto, s.rostos.medidas, s.rostos.paginas = dedos, foto, 1, [{}]
    return veredito(s, list(falhas), list(avisos), falta, urgente, list(cob))


POLIO = "Vacina de pólio vencida: 23.03.76 (vale 3 anos)"
vazia = nativo(abrir("01"))
