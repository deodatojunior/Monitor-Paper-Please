"""Resume tudo em uma linha: APROVAR, FALTA LER, CONFERIR, RECUSAR ou DETER. Quem decide e o jogador."""
from .regras import exigidos

CORES = {"DETER": "#aa2222", "RECUSAR": "#aa2222", "CONFERIR": "#9a6a00", "FALTA LER": "#3a4a66", "APROVAR": "#227744"}
OLHAR = ("Olhe o rosto", "Altura:")               # so o jogador pode responder
NEUTRO = ("A altura não bate", "O jogo confirmou", "Digitais: os 5", "Nome alternativo confirmado", "Revista: igual", "Revista limpa")
LICENCA = ("aparencia", "motivo", "estadia", "altura")


FALSO = ("Cidade", "Distrito inexistente", "Número diferente", "Selo falso")               # apontar libera o botao DETER (confirmado no jogo)
BOTAO = "o jogo confirmou a discrepância e liberou o botão"


def curto(t):
    for ini in ("CONFIRA: ", "FALHA: "):
        t = t.removeprefix(ini)
    for sep in (". ", " (de cima"):
        t = t.split(sep)[0]
    return t


def ordenar(falhas):
    """Primeiro o que e certo (data, selo, cidade, numero); por ultimo o nome, que depende de digitais e da minha leitura."""
    return sorted(falhas, key=lambda x: (not x.startswith("CONTRABANDO"), not x.startswith(FALSO), not x.startswith("Sexo errado"), x.startswith("Nome")))


def veredito(s, falhas, avisos, falta, urgente, cobertos):
    """(nivel, frase)."""
    if not s.docs:
        return "FALTA LER", "abra os documentos na mesa"
    atencao = [x for x in avisos if x.startswith(("CONFIRA", "REVISTE"))]
    R = s.docs.get("registro", {})
    if any(x.startswith("CONTRABANDO") for x in falhas):
        return "DETER", "contrabando na revista (ou recuse, se não houver o botão)"
    proc = [x for x in atencao if "PROCURADO" in x]
    if proc:
        return "CONFERIR", curto(proc[0]) + ". Se for, DETER"
    # nome diferente sozinho pode ser nome alternativo: so o registro de digitais decide
    certas = [x for x in ordenar(falhas) if not x.startswith("Nome diferente:") or R.get("digitais") == "diferentes"]
    if certas:
        # cidade, distrito ou numero errado e documento falso: apontar libera o DETER (caso real: Ilkka Savovski, detido sem multa)
        return "DETER" if certas[0].startswith(FALSO) or s.pode_deter else "RECUSAR", \
            curto(certas[0]) + (f" (e mais {len(certas) - 1})" if len(certas) > 1 else "")
    if s.pode_deter:
        return "DETER", BOTAO
    if s.rostos.outra_pessoa():
        return "RECUSAR", "as digitais não batem com o registro"
    if falhas:
        return "CONFERIR", "nome diferente. Peça as digitais: pode ser nome alternativo"
    if atencao:
        return "CONFERIR", curto(atencao[0]) + (f" (e mais {len(atencao) - 1})" if len(atencao) > 1 else "")
    if urgente:
        return "CONFERIR", "falta documento. Aponte a regra do livro e veja se a pessoa entrega"
    pend = [falta[0].lower() + falta[1:]] if falta else []
    if cobertos:
        pend.append("descubra " + ", ".join(cobertos[:3]) + ("..." if len(cobertos) > 3 else ""))
    L = s.docs.get("licenca")
    if L is not None and any(c not in L for c in LICENCA):
        pend.append("licença: " + ", ".join(c for c in LICENCA if c not in L))
    if L is not None and len(s.rostos.alturas) < 3:
        pend.append("medir a altura")
    if not s.rostos.paginas:
        pend.append("abra o cartaz de procurados")
    provado = bool(s.rostos.dedos) and min(s.rostos.dedos) >= .9
    if not s.rostos.foto_ok() and not provado:
        pend.append("comparar a foto (deixe o passaporte visível)")
    pend += [curto(x) for x in avisos if not x.startswith(OLHAR + NEUTRO) and "foto do passaporte" not in x.lower()]
    if pend:
        return "FALTA LER", "; ".join(pend[:3])
    ver = [x for x in avisos if x.startswith(OLHAR)]
    P = [f"SEXO {s.docs['passaporte']['sexo']}"] if s.docs.get("passaporte", {}).get("sexo") and any("SEXO" in x for x in ver) else []
    P += [x.split("a licença diz ")[1].split(".")[0] for x in ver if "a licença diz " in x]
    P += ["altura" for x in ver if x.startswith("Altura:")]
    return "APROVAR", "tudo confere" + (f", se o rosto combinar com {', '.join(P)}" if P else "")


HOJE = "data de hoje (canto de baixo, à esquerda)"
# (comeco da mensagem, os dois itens para apontar na inspecao)
PARES = [
    ("Cidade", "cidade no passaporte + cidades do país no livro"),
    ("Distrito", "distrito na identidade + distritos no livro"),
    ("Cartão sem vacina", "cartão de vacinação + regra da vacina de pólio no livro"),
    ("Vacina de pólio vencida", "data da pólio no cartão + " + HOJE),
    ("Passaporte vencido", "validade do passaporte + " + HOJE),
    ("Licença vencida", "validade da licença + " + HOJE),
    ("Visto de trabalho vencido", "validade do visto de trabalho + " + HOJE),
    ("Garantia de asilo vencida", "validade da garantia + " + HOJE),
    ("Autorização diplomática não dá", "países da autorização + regra dos diplomatas no livro"),
    ("Sexo errado", "sexo no passaporte + foto da revista"),
    ("CONTRABANDO", "o objeto na foto da revista + a regra 'Contrabandos e armas são proibidos'"),
    ("ROSTO DIFERENTE", "rosto da pessoa + foto do passaporte"), ("FOTO DUVIDOSA", "rosto da pessoa + foto do passaporte"),
    ("rosto pouco parecido", "rosto da pessoa + foto da garantia de asilo"),
    ("nome no registro", "nome no documento + nome no registro de digitais"),
    ("REVISTE", "peso no documento + balança"), ("digitais", "digitais colhidas + digitais do registro"),
    ("a pessoa disse", "resposta no áudio transcrito + campo da licença"),
    ("a licença diz", "aparência na licença + rosto da pessoa"),
    ("sexo no passaporte", "sexo no passaporte + foto da revista"), ("passaporte diz SEXO", "sexo no passaporte + rosto da pessoa"),
]


def apontar(t):
    """Os dois itens que nao batem, ou None."""
    t = t.removeprefix("CONFIRA: ")
    ini, _, resto = t.partition(": ")
    if ini in ("Nome diferente", "Número diferente", "Nascimento diferente", "Nacionalidade diferente", "País diferente"):
        a, b = resto.split(" x ")
        doc = lambda x: x.rsplit(" ", 1)[0] if " " in x else x
        campo = ini.split()[0].lower()
        return f"{campo} em {doc(a)} + {campo} em {doc(b)}"
    if ini == "Nome fora do registro de digitais":
        return f"nome em {resto.split('. ')[0].rsplit(' ', 1)[0]} + nome no registro de digitais"
    if ini in ("Selo falso", "Falta o selo"):
        return f"selo em {resto.split('.')[0]} + selos válidos no livro"
    if t.startswith("ALTURA"):
        return "altura no documento + a pessoa na régua"
    if "PROCURADO" in t:
        return "rosto da pessoa + a foto no cartaz de procurados"
    return next((p for c, p in PARES if t.startswith(c)), None)


# depois de DISCREPANCIA DETECTADA, quando o caso ainda pode ter explicacao
QUESTIONE = ["1) O jogo confirmou a discrepância: clique em QUESTIONAR, no interfone",
             "2) Ouça a resposta. Se aparecer a opção de digitais ou de revista, use",
             "3) Digitais iguais ou revista limpa: não recuse por isso. Sem explicação: RAZÃO e depois RECUSADO"]


def passos(v, falhas, avisos, botao=False):
    """Linhas com a ordem certa. O jogo so aceita bem a recusa depois de achar o motivo e carimbar a razao."""
    if not v or v[0] not in ("RECUSAR", "CONFERIR", "DETER"):
        return []
    if v[0] == "DETER" and botao:
        return ["1) Discrepância confirmada pelo jogo: aperte DETER", "   Se preferir só recusar: carimbe a RAZÃO e depois RECUSADO"]
    falhas = ordenar(falhas)
    graves = [x for x in falhas if v[0] != "RECUSAR" or not x.startswith("Nome diferente:")] or list(falhas)
    if v[0] == "RECUSAR" and graves and graves[0].startswith("Sem passaporte"):
        return ["1) Carimbe a RAZÃO no visto temporário", "2) Carimbe RECUSADO no mesmo papel", "3) Devolva junto com os outros documentos"]
    fila = graves + [x for x in avisos if x.startswith(("CONFIRA", "REVISTE"))]
    if "PROCURADO" in v[1]:
        fila = [x for x in fila if "PROCURADO" in x]
    par = next((p for p in map(apontar, fila) if p), None)
    if not par:
        return []
    l1 = f"1) Inspecione e aponte: {par}"
    outras = "; ".join(curto(x) for x in graves[1:])
    outras = [f"Falhas também: {outras}"] if outras else []
    if v[0] == "DETER" and graves and graves[0].startswith(FALSO):
        return [l1, "2) Aperte DETER (o botão aparece depois de apontar)", "   Sem o botão: carimbe a RAZÃO e depois RECUSADO"] + outras
    if v[0] == "DETER" or "PROCURADO" in v[1]:
        return [l1, "2) Se for mesmo, use DETER", "   Sem o botão: carimbe a RAZÃO e depois RECUSADO"]
    if v[0] == "CONFERIR":
        if "FOTO" in par.upper():
            return [l1, "2) Se der OS DADOS CONFEREM, este aviso some sozinho", "3) Se der discrepância, peça as digitais. Sem explicação: RAZÃO e depois RECUSADO"]
        return [l1, "2) Ouça a resposta (digitais, revista ou documento podem explicar)", "3) Sem explicação: carimbe a RAZÃO e depois RECUSADO"]
    return [l1, "2) Carimbe a RAZÃO", "3) Carimbe RECUSADO"] + outras
