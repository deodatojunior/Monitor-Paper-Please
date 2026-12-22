"""Tudo o que o monitor grava na pasta dados."""
import functools, json, os, time, traceback
from .caminhos import SAIDA
from .captura import MESA, dif
from .documentos import inspecao


def registrar_erro(e):
    """Anota o erro em dados/erros.txt (fora do Git: tem caminhos do computador)."""
    try:
        os.makedirs(SAIDA, exist_ok=True)
        arq = os.path.join(SAIDA, "erros.txt")
        novo = not os.path.exists(arq) or os.path.getsize(arq) > 200_000
        with open(arq, "w" if novo else "a", encoding="utf-8") as f:
            f.write(time.strftime("%d.%m.%Y %H:%M:%S\n") + "".join(traceback.format_exception(e)) + "\n")
    except OSError:
        pass


def sem_travar(f):
    """Gravacao automatica: se o disco falhar, anota e o monitor continua lendo."""
    @functools.wraps(f)
    def g(*a, **k):
        try:
            return f(*a, **k)
        except OSError as e:
            registrar_erro(e)
    return g


@sem_travar
def guardar_amostra(im, estado, pasta=os.path.join(SAIDA, "amostras"), maximo=60):
    """Guarda telas com algo que o leitor ainda nao conhece (as 60 mais novas)."""
    os.makedirs(pasta, exist_ok=True)
    mesa = im.crop(MESA)
    if estado.get("m") is None or dif(mesa, estado["m"]) > .02:
        im.save(os.path.join(pasta, time.strftime("%Y%m%d_%H%M%S.png")))
        estado["m"] = mesa
        for velha in sorted(x for x in os.listdir(pasta) if x.endswith(".png"))[:-maximo]:
            os.remove(os.path.join(pasta, velha))


@sem_travar
def guardar_corpo(im, s, pasta=os.path.join(SAIDA, "revistas"), maximo=30):
    """Guarda uma vez cada lado de um corpo que ainda nao tem referencia, para ensinar depois."""
    r = s.rostos.rev
    if not r or r[0] or r in s.corpos or inspecao(im):
        return
    s.corpos.append(r)
    os.makedirs(pasta, exist_ok=True)
    if len(os.listdir(pasta)) < maximo:
        sexo = s.docs.get("passaporte", {}).get("sexo")
        im.save(os.path.join(pasta, time.strftime("%Y%m%d_%H%M%S_") + (sexo if sexo in ("M", "F") else "x") + ".png"))


@sem_travar
def guardar_ultima(anterior, pasta=os.path.join(SAIDA, "ultimas"), maximo=12):
    """Guarda sozinho a ultima tela de cada pessoa (e a que mostra a foto), para investigar uma advertencia depois."""
    os.makedirs(pasta, exist_ok=True)
    nome = os.path.join(pasta, time.strftime("%Y%m%d_%H%M%S"))
    tela, resumo, foto = anterior
    tela.save(nome + ".png")
    if foto and foto is not tela:
        foto.save(nome + "_foto.png")
    with open(nome + ".json", "w", encoding="utf-8") as f:
        json.dump(resumo, f, ensure_ascii=False, indent=1)
    for velho in sorted(x for x in os.listdir(pasta) if x.endswith(".json"))[:-maximo]:
        for fim in (".json", ".png", "_foto.png"):
            alvo = os.path.join(pasta, velho[:-5] + fim)
            if os.path.exists(alvo):
                os.remove(alvo)


def marcar_erro(im, s, texto, pasta=os.path.join(SAIDA, "correcoes")):
    """F9: guarda a tela, o que foi lido e o que o monitor dizia, para corrigir depois."""
    os.makedirs(pasta, exist_ok=True)
    nome = os.path.join(pasta, time.strftime("%Y%m%d_%H%M%S"))
    im.save(nome + ".png")
    d = dict(monitor=texto.split("\n"), **s.resumo())
    if not s.docs and s.anterior:                 # a pessoa ja saiu: guarda a ultima tela dela
        s.anterior[0].save(nome + "_anterior.png")
        if s.anterior[2]:
            s.anterior[2].save(nome + "_foto.png")
        d["anterior"] = s.anterior[1]
    with open(nome + ".json", "w", encoding="utf-8") as f:
        json.dump(d, f, ensure_ascii=False, indent=1)
    return nome
