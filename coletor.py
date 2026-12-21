"""Salva capturas do jogo quando ha documentos parados na mesa. Para sozinho."""
import sys, time
from PIL import Image, ImageChops
from captura import capturar

ESCALA, OX, OY = 3, 105, 60          # calibrado para 1920x1080
MESA = (180, 105, 558, 296)          # area da mesa em pixels nativos (570x320)


def nativo(im):
    if im.size != (1920, 1080):
        raise RuntimeError(f"Resolução {im.size} ainda não calibrada")
    return im.crop((OX, OY, OX + 1710, OY + 960)).resize((570, 320), Image.NEAREST)


def dif(a, b):
    d = ImageChops.difference(a, b).convert("L").point(lambda v: 255 if v > 24 else 0)
    return d.histogram()[255] / (d.width * d.height)


def main(maximo, minutos):
    vazia = nativo(Image.open("capturas/01.png").convert("RGB")).crop(MESA)
    ant = salvo = None
    n, fim, erro = 0, time.time() + minutos * 60, None
    while n < maximo and time.time() < fim:
        try:
            tela = nativo(capturar())
            mesa = tela.crop(MESA)
            if (ant and dif(mesa, ant) < .002 and dif(mesa, vazia) > .10
                    and (salvo is None or dif(mesa, salvo) > .01)):
                n += 1
                tela.save(f"capturas/doc_{n:02}.png")
                salvo = mesa
                print("salvo", n, flush=True)
            ant = mesa
        except RuntimeError as e:
            if str(e) != erro:
                erro = str(e)
                print(erro, flush=True)
        time.sleep(.6)
    print("fim:", n, "capturas", flush=True)


if __name__ == "__main__":
    main(int(sys.argv[1]), float(sys.argv[2]))
