"""Salva telas do jogo quando ha documentos parados na mesa. Para sozinho."""
import sys, time
from PIL import Image
from monitor_papers.captura import MESA, capturar, dif, nativo
from pastas import CAPTURAS


def main(maximo, minutos):
    vazia = nativo(Image.open(CAPTURAS / "01.png").convert("RGB")).crop(MESA)
    ant = salvo = None
    n, fim, erro = 0, time.time() + minutos * 60, None
    while n < maximo and time.time() < fim:
        try:
            tela = nativo(capturar())
            mesa = tela.crop(MESA)
            if (ant and dif(mesa, ant) < .002 and dif(mesa, vazia) > .10
                    and (salvo is None or dif(mesa, salvo) > .01)):
                n += 1
                tela.save(CAPTURAS / f"doc_{n:02}.png")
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
