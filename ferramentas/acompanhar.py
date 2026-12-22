"""Acompanha a partida: guarda telas novas e o que o monitor concluiu em cada uma."""
import json, os, sys, time
from monitor_papers.captura import capturar
from pastas import PARTIDAS
from monitor_papers.captura import MESA, dif, nativo
from monitor_papers.documentos import inspecao
from monitor_papers.leitor import carregar
from monitor_papers.monitor import Sessao


def main(maximo, minutos):
    pasta = os.path.join(PARTIDAS, time.strftime("%Y%m%d_%H%M%S"))
    os.makedirs(pasta)
    s, ant, salvos, erro = Sessao(carregar()), None, [], None
    n, fim = 0, time.time() + minutos * 60
    while n < maximo and time.time() < fim:
        try:
            im = nativo(capturar())
            mesa = im.crop(MESA)
            if ant and dif(mesa, ant) < .002 and not inspecao(im):
                res = s.atualizar(im)
                # compara com as ultimas telas para nao repetir a mesma cena
                if all(dif(mesa, x) > .006 for x in salvos[-10:]):
                    n += 1
                    im.save(os.path.join(pasta, f"{n:03}.png"))
                    salvos.append(mesa)
                    with open(os.path.join(pasta, "leituras.jsonl"), "a", encoding="utf-8") as f:
                        f.write(json.dumps(dict(tela=n, docs=s.docs, resultado=res), ensure_ascii=False) + "\n")
            ant, erro = mesa, None
        except RuntimeError as e:
            if str(e) != erro:
                erro = str(e)
                print(erro, flush=True)
        time.sleep(.5)
    print(pasta, n, "telas", flush=True)


if __name__ == "__main__":
    main(int(sys.argv[1]), float(sys.argv[2]))
