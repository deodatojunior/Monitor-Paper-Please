"""Selos verdadeiros, adulterados e ausentes."""
import glob
from apoio import *
from monitor_papers.veredito import passos, veredito

im = abrir("visto_01")                            # selo adulterado e selo apagado
SV = selos.ONDE["visto"]["selo"]
pts = [(x, y) for y in range(140, 200) for x in range(380, 520) if im.getpixel((x, y)) in SV]
x, y = pts[len(pts) // 2]
for dx in range(3):
    im.putpixel((x + dx, y), P_VISTO)
assert ler_tela(im, F)["visto"]["selo"] == "falso" and "Selo falso" in rodar(im)[0][0]
for q in pts:
    im.putpixel(q, P_VISTO)
assert ler_tela(im, F)["visto"]["selo"] == "ausente"

im = abrir("licenca_sem_selo")                    # caso real: o jogo deu "Licenca de Acesso Falsa"
assert ler_tela(im, F)["licenca"]["selo"] == "ausente" and "Falta o selo: licença" in rodar(im)[0]

n = 0
for f in sorted(glob.glob(os.path.join(CAPTURAS, "*.png"))):     # licencas reais com o selo adulterado
    im = Image.open(f).convert("RGB")
    p = im.size == (570, 320) and achar(im, MARCAS["licenca"])
    if not p or selos.conferir(im, "licenca", p) != "valido":
        continue
    a, S = selos.ONDE["licenca"]["area"], selos.ONDE["licenca"]["selo"]
    cx = (max(a[0] + p[0], 0), max(a[1] + p[1], 0), a[2] + p[0], a[3] + p[1])
    pts = [(x, y) for y in range(cx[1], cx[3]) for x in range(cx[0], cx[2]) if im.getpixel((x, y)) in S]
    x, y = pts[len(pts) // 2]
    for d in range(3):
        im.putpixel((x + d, y), (215, 233, 210))
    v = selos.conferir(im, "licenca", p)
    assert v in ("falso", None), f
    n += v == "falso"
print("selos de licenca adulterados e acusados:", n)
assert n

s = Sessao(F)                                     # primeiro selo falso real: Nita Parmar, quadrado com M.D.A
r = s.atualizar(abrir("selo_falso"))
assert s.pode_deter and len(r[0]) == 1 and r[0][0].startswith("Selo falso: licença"), r
s.pode_deter = False
v = veredito(s, *r, None, False, [])
assert v == ("DETER", "Selo falso: licença") and "selos válidos no livro" in passos(v, *r)[0], v
