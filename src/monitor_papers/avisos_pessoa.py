"""O que as medidas da pessoa dizem. Tudo aqui vira aviso, nunca falha. O p e a pessoa (pessoa.Rostos)."""
from .aparencia import legivel
from .nomes import sexo_do_nome
from .procurados import PROC_FOTO, PROC_ROSTO
from .rostos import FOTO_OK


def provado(p):
    """As digitais provam quem e. Caso real (Markus Soderman): descricao errada com digitais certas; recusar gerou advertencia."""
    return bool(p.dedos) and min(p.dedos) >= .9


def procurados(p):
    """Alguem do cartaz se parece com a pessoa ou com a foto do passaporte."""
    a = []
    for i, pag in enumerate(reversed(p.paginas)):
        for k, b in pag.items():
            pela_foto = max([v for (c, _), v in p.proc_foto.items() if c == b], default=-1) >= PROC_FOTO
            if pela_foto or p.proc.get(b, -1) >= PROC_ROSTO:
                onde = "" if i == 0 else " em outra página do cartaz"
                a.append(f"CONFIRA: PARECE O PROCURADO nº {k} (de cima para baixo){onde}, pela {'foto do passaporte' if pela_foto else 'aparência na cabine'}. Se for, detenha")
    return a


def foto(p, docs):
    """Rosto x foto do passaporte."""
    a = []
    # Medido em 21 pessoas e 420 trocas: mesma pessoa quase sempre >= .58; pessoa trocada chega a .57.
    # Caso real: "Foto Nao Corresponde" passou calado quando o limite era .45.
    if p.medidas >= 1 and p.nota_foto < (FOTO_OK if p.quadros >= 6 else .45) and not provado(p):
        a.append(("CONFIRA: ROSTO DIFERENTE da foto do passaporte" if p.nota_foto < .45 else
                  "CONFIRA: FOTO DUVIDOSA. Compare rosto e foto do passaporte (cabelo, queixo, nariz, olhos)")
                 + ". Na dúvida, aponte os dois e peça as digitais: se baterem, aprove; se não, recuse")
    elif not p.medidas and "passaporte" in docs and not provado(p):
        a.append("Foto do passaporte ainda não comparada: deixe a foto toda visível na mesa")
    return a


def alturas(p, docs):
    """Altura dos documentos x regua da cabine."""
    a = []
    if len(p.alturas) >= 3:
        # Medido em 21 pessoas: a regua da de 0 a 11 cm a mais que a licenca (cabelo, chapeu, coque).
        h = round(sorted(p.alturas)[len(p.alturas) // 2])
        for n, rot in (("licenca", "licença"), ("identidade", "identidade"), ("asilo", "garantia de asilo")):
            t = docs.get(n, {}).get("altura", "").lower().replace("cm", "")
            if t.isdigit():
                d = h - int(t)
                if provado(p):
                    if d <= -5 or d >= 9:     # caso real: 186 cm no papel, 179 na regua, digitais iguais, aprovado sem multa
                        a.append(f"A altura não bate ({t} cm na {rot}, régua uns {h} cm), mas as digitais provam que é a pessoa: não recuse por isso")
                elif d <= -5 or d >= 12:
                    a.append(f"CONFIRA: ALTURA {t} cm na {rot}, mas a régua dá uns {h} cm com o cabelo. Peça as digitais: se baterem, aprove; se não, recuse")
                elif d >= 9:
                    a.append(f"Altura: {t} cm na {rot}, régua uns {h} cm com o cabelo. Confira se é só cabelo ou chapéu")
    return a


def asilo(p, docs):
    """Foto e digitais da garantia de asilo."""
    a = []
    if "asilo" in docs:
        if p.foto_as and p.nota_asilo != -1 and p.nota_asilo < .45 and not (p.dedos_asilo and min(p.dedos_asilo) >= .9):
            a.append("CONFIRA: rosto pouco parecido com a foto da garantia de asilo")
        if p.dedos_asilo:
            ruins = [str(i + 1) for i, v in enumerate(p.dedos_asilo) if v < .9]
            a.append(f"CONFIRA: digitais, dedo {', '.join(ruins)} parece diferente da garantia de asilo. Compare a olho: se for, recuse" if ruins
                     else "Digitais: os 5 dedos parecem iguais aos da garantia de asilo")
        else:
            a.append("Asilo: peça as digitais e deixe a tirinha na mesa, sem cobrir as da garantia")
    return a


def digitais(p):
    """Tirinha colhida x registro."""
    a = []
    if p.dedos:
        ruins = [str(i + 1) for i, v in enumerate(p.dedos) if v < .9]
        if ruins and not p.outra_pessoa():
            a.append(f"CONFIRA: digitais, não li bem o dedo {', '.join(ruins)}; os outros batem. Deixe a tirinha e o registro na mesa, sem nada por cima")
        elif ruins:
            a.append(f"CONFIRA: digitais, dedo {', '.join(ruins)} parece diferente do registro. Se for, a pessoa não é quem diz: recuse")
        else:
            a.append("Digitais: os 5 dedos parecem iguais ao registro. Se o nome no registro também bater, foto e descrição diferentes NÃO são motivo para recusar")
    elif p.registro and not p.colhida:
        a.append("Digitais: arraste a tirinha do balcão para a mesa, sem cobrir o registro")
    return a


def sexo(p, docs):
    """Sexo no passaporte, enquanto nao ha revista."""
    a = []
    sp, pn = docs.get("passaporte", {}).get("sexo"), docs.get("passaporte", {}).get("nome", "")
    if sp in ("M", "F") and not p.sexo_rev:
        extenso = {"M": "HOMEM", "F": "MULHER"}
        sn = sexo_do_nome(pn)
        if sn and sn != sp:
            a.append(f"CONFIRA: passaporte diz SEXO {sp} ({extenso[sp]}), mas o nome {pn.split(',')[1]} costuma ser de {extenso[sn]}. "
                     "Se o rosto também não combina, aponte o sexo com a pessoa e faça a revista")
        else:
            a.append(f"Olhe o rosto: passaporte diz SEXO {sp} ({extenso[sp]})")
    return a


def aparencia(p, docs):
    """Descricao da licenca x cabelo na cabine."""
    a = []
    ap = docs.get("licenca", {}).get("aparencia", "")
    if ap:
        c, l = p.cabelo, p.lateral
        ruim = c is not None and (ap.startswith("CALVO") and c > .75 or ap.startswith("CABELO") and c < .1)
        if l and "COMPRIDO" in ap and max(l) <= 8:
            ruim = True                   # caso real: o jogo multou "Descricao invalida"
        # anelado e ondulado armam para os lados: a largura nao diz o comprimento (o jogo confirmou um caso)
        if l and "CURTO" in ap and "ANELADO" not in ap and "ONDULADO" not in ap and sum(v >= 10 for v in l) >= 3:
            ruim = True
        if provado(p):
            pass                          # digitais ja confirmaram a pessoa
        elif ruim:
            a.append(f"CONFIRA: a licença diz {legivel(ap)}, mas o rosto não parece. Peça as digitais: se baterem, aprove; se não, recuse")
        else:
            a.append(f"Olhe o rosto: a licença diz {legivel(ap)}. Se não bater, peça as digitais")
    return a


def revista(p, docs):
    """O que a foto da revista mostra."""
    a = []
    if p.rev:
        sexo, n = p.rev
        sp = docs.get("passaporte", {}).get("sexo")
        if p.contra >= 2:
            pass                             # ja aparece como falha
        elif sexo is None:
            a.append("Revista: ainda não conheço esse corpo. Procure objetos e confira o sexo você mesmo")
        elif n > 12:
            a.append("CONFIRA: há algo diferente na revista. Procure um objeto escondido")
        else:
            a.append("Revista: igual à referência limpa deste lado. Vire e confira o outro")
        if p.sexo_rev and not p.sexo_certo and sp in ("M", "F") and sp != p.sexo_rev:
            a.append(f"CONFIRA: sexo no passaporte é {sp}, mas a revista parece {p.sexo_rev}")
    return a


def avisos(p, docs):
    return (procurados(p) + foto(p, docs) + alturas(p, docs) + asilo(p, docs) + digitais(p) + sexo(p, docs)
            + aparencia(p, docs) + revista(p, docs))
