"""Cruza os campos lidos. Devolve (falhas, avisos)."""
import difflib
from .documentos import data

# Nomes conferidos no livro de regras do proprio jogo em portugues
CIDADES = {"ARSTOTZKA": {"GRESTINLESTE", "ORVECHVONOR", "PARADIZNA"},
           "REPUBLIA": {"GLORIANREAL", "LESRENADI", "BOSTAN"},
           "FED.UNIDA": {"GRÃORAPID", "SHINGLETON", "KORISTÓPOLIS"},
           "ANTEGRIA": {"SÃOMARMERO", "GLORIAN", "PERDIZ"},
           "IMPOR": {"ENKYO", "HAIHAN", "TSUNKEIDO"},
           "KOLECHIA": {"YURKÓPOLIS", "VEDOR", "GRESTINOESTE"},
           "OBRISTÃO": {"SKAL", "LORNDAZ", "MERGEROUS"}}
REVISTAR = "REVISTE"
DISTRITOS = {"ALTAN", "VESCILLO", "BURNTON", "OCTOVALIS", "GENNISTORA", "LENDIFORMA", "WOZENFIELD", "FARDESTO"}


def exigidos(docs):
    """Documentos que as regras do livro exigem desta pessoa (excecoes: diplomata e asilo)."""
    pais = docs.get("passaporte", {}).get("pais")
    base = ["passaporte", "vacina"]
    if pais:
        base.append("identidade" if pais == "ARSTOTZKA" else "diplomatica" if "diplomatica" in docs else "asilo" if "asilo" in docs else "licenca")
    if "TRABALH" in docs.get("licenca", {}).get("motivo", ""):
        base.append("visto")
    return base


def igual(a, b):
    """Compara textos; '?' (letra nao aprendida) casa com qualquer letra."""
    a, b = a.upper(), b.upper()
    return len(a) == len(b) and all(x == y or "?" in (x, y) for x, y in zip(a, b))


def difere(a, b):
    """Diferenca certa entre dois documentos. Texto quase todo ilegivel nao prova nada: o aviso de letras ja aparece."""
    return not igual(a, b) and all(t and t.count("?") * 3 <= len(t) for t in (a, b))


def nomes_docs(docs):
    """{documento: nome completo, 'prenome+sobrenome' sem espacos}."""
    P, V, I, L, T, D, S = (docs.get(n, {}) for n in ("passaporte", "vacina", "identidade", "licenca", "visto", "diplomatica", "asilo"))
    nomes = {}
    if "," in P.get("nome", ""):
        s, n = P["nome"].split(",", 1)
        nomes["passaporte"] = n + s
    if V.get("nome"):
        nomes["vacina"] = V["nome"]
    if I.get("sobrenome") and I.get("prenome"):
        nomes["identidade"] = I["prenome"] + I["sobrenome"].rstrip(",")
    if L.get("nome"):
        nomes["licença"] = L["nome"]
    if T.get("nome"):
        nomes["visto"] = T["nome"]
    if D.get("nome"):
        nomes["autorização"] = D["nome"]
    if S.get("prenome") and S.get("sobrenome"):
        nomes["garantia de asilo"] = S["prenome"] + S["sobrenome"]
    return nomes


def verificar(docs, hoje, peso):
    falhas, avisos = [], []
    P, V, I, L, T, D, S = (docs.get(n, {}) for n in ("passaporte", "vacina", "identidade", "licenca", "visto", "diplomatica", "asilo"))

    def lida(doc, campo, rotulo):
        if not doc.get(campo):
            return None
        d = data(doc[campo])
        if d is None and "?" not in doc[campo]:
            avisos.append(f"Não consegui ler: {rotulo} ({doc[campo]})")
        return d

    nomes = nomes_docs(docs)
    docs_n = list(nomes)
    R = docs.get("registro", {})
    E = R.get("esclarecidos", ())                 # o jogo disse DISCREPANCIA ESCLARECIDA para estes nomes
    aceitos = [x for x in (R.get("nome"), R.get("alt"), R.get("confirmado")) if x]
    fora = [a for a in docs_n if aceitos and nomes[a].upper() not in E and not any(igual(nomes[a], x) for x in aceitos)]
    pares = [(a, b) for i, a in enumerate(docs_n) for b in docs_n[i + 1:]
             if difere(nomes[a], nomes[b]) and not (nomes[a].upper() in E and nomes[b].upper() in E)]
    dif = bool(pares)
    if E:
        avisos.append(f"Nome alternativo confirmado pelo jogo ({' / '.join(E)}): a diferença de nome NÃO é motivo para recusar")
    # todos os documentos dizem o mesmo e o registro quase o mesmo: mais facil eu ter lido errado do que ser falsificacao
    perto = fora and len(fora) == len(docs_n) and len({nomes[a].upper() for a in fora}) == 1 and \
        difflib.get_close_matches(nomes[fora[0]].upper(), [x.upper() for x in aceitos], 1, .85)
    if perto:
        avisos.append(f"CONFIRA: nome no registro. Li {perto[0]}, mas os documentos dizem {nomes[fora[0]].upper()}. Compare os dois")
    elif fora:
        falhas.append(f"Nome fora do registro de digitais: {', '.join(fora)} {' / '.join(dict.fromkeys(nomes[a].upper() for a in fora))}. " +
                      (f"O registro só aceita {' ou '.join(x.upper() for x in aceitos)}" if R.get("alt") else "O registro diz que não há nome alternativo")
                      + ": aponte e recuse ou detenha")
    # nome alternativo no registro + digitais certas: a diferenca de nome esta explicada
    explicado = aceitos and not fora and R.get("digitais") == "iguais"
    if dif and explicado:
        avisos.append(f"Nome alternativo confirmado no registro ({R['alt'].upper()}) e digitais iguais: a diferença de nome NÃO é motivo para recusar")
    elif dif and aceitos and not fora and R.get("digitais") != "diferentes":
        avisos.append("CONFIRA: a diferença de nome está no registro como nome alternativo. Falta conferir as digitais")
    elif dif and R.get("ilegivel"):
        avisos.append("CONFIRA: não consegui ler os nomes no registro. Veja se a diferença de nome está lá como nome alternativo")
    elif dif and not aceitos:
        avisos.append("Nome diferente: antes de recusar, peça as digitais. Pode ser nome alternativo")
    for a, b in pares:
        if not explicado and a not in fora and b not in fora:
            falhas.append(f"Nome diferente: {a} {nomes[a].upper()} x {b} {nomes[b].upper()}")

    for rot, X in (("vacina", V), ("licença", L), ("autorização", D), ("garantia de asilo", S)):
        if P.get("numero") and X.get("numero") and difere(P["numero"], X["numero"]):
            falhas.append(f"Número diferente: passaporte {P['numero']} x {rot} {X['numero']}")
    if P.get("pais") and L.get("nacionalidade") and difere(P["pais"], L["nacionalidade"]):
        falhas.append(f"Nacionalidade diferente: passaporte {P['pais']} x licença {L['nacionalidade']}")
    if P.get("pais") and D.get("pais") and difere(P["pais"], D["pais"]):
        falhas.append(f"País diferente: passaporte {P['pais']} x autorização {D['pais']}")
    if P.get("pais") and S.get("pais") and difere(P["pais"], S["pais"]):
        falhas.append(f"Nacionalidade diferente: passaporte {P['pais']} x garantia de asilo {S['pais']}")
    acesso = [D.get(f"acesso{i}") for i in (1, 2, 3)]
    if D and None not in acesso:
        # '?' so impede a conclusao se puder esconder ARSTOTZKA
        paises = "".join(acesso).split(",")
        if not any(igual(x, "ARSTOTZKA") for x in paises):
            falhas.append("Autorização diplomática não dá acesso a Arstotzka")
    if P and not P.get("pais"):
        avisos.append("País do passaporte não reconhecido (coberto ou ainda não calibrado)")

    np, ni = lida(P, "nascimento", "nascimento no passaporte"), lida(I, "nascimento", "nascimento na identidade")
    if np and ni and np != ni:
        falhas.append(f"Nascimento diferente: passaporte {P['nascimento']} x identidade {I['nascimento']}")

    ns = lida(S, "nascimento", "nascimento na garantia de asilo")
    if np and ns and np != ns:
        falhas.append(f"Nascimento diferente: passaporte {P['nascimento']} x garantia de asilo {S['nascimento']}")
    vs = lida(S, "validade", "validade da garantia de asilo")
    if vs and hoje and vs < hoje:
        falhas.append(f"Garantia de asilo vencida em {S['validade']}")

    val = lida(P, "validade", "validade do passaporte")
    if hoje is None:
        avisos.append("Não consegui ler a data de hoje; validades não conferidas")
    elif val and val < hoje:
        falhas.append(f"Passaporte vencido em {P['validade']}")

    vl = lida(L, "validade", "validade da licença")
    if vl and hoje and vl < hoje:
        falhas.append(f"Licença vencida em {L['validade']}")

    vt = lida(T, "validade", "validade do visto de trabalho")
    if vt and hoje and vt < hoje:
        falhas.append(f"Visto de trabalho vencido em {T['validade']}")

    pais, cid = P.get("pais"), P.get("cidade")
    if pais and cid and not any(igual(cid, c) for c in CIDADES[pais]):
        perto = difflib.get_close_matches(cid.upper(), CIDADES[pais], 1, .7)
        falhas.append(f"Cidade {cid} não pertence a {pais}" + (f". Nome parecido, mas errado: no livro é {perto[0]}" if perto else ""))

    dis = I.get("distrito", "")[len("DISTRITO"):]
    if dis and not any(igual(dis, x) for x in DISTRITOS):
        falhas.append(f"Distrito inexistente na identidade: {dis}")

    linhas = [(V.get(f"vacina{i}"), i) for i in (1, 2, 3)]
    polio = [i for t, i in linhas if t and igual(t, "PÓLIO")]
    if V and not polio and all(t is not None for t, _ in linhas):
        falhas.append("Cartão sem vacina contra pólio")
    for i in polio:
        d = lida(V, f"data{i}", "data da pólio")
        # so o ano muda; comparar tuplas evita o problema de 29/02
        if d and hoje and (d.year + 3, d.month, d.day) < (hoje.year, hoje.month, hoje.day):
            falhas.append(f"Vacina de pólio vencida: {V[f'data{i}']} (vale 3 anos)")

    for rot, X in (("identidade", I), ("licença", L), ("garantia de asilo", S)):
        p = X.get("peso", "").upper().replace("KG", "")
        if p.isdigit() and peso.isdigit() and p != peso:
            # Visto no jogo: recusar por peso apos revista limpa gera advertencia. Entao nao e falha por si so.
            avisos.append(f"{REVISTAR}: peso {p} kg na {rot} x {peso} kg na balança. Revista limpa: isso não impede a entrada")
        elif "?" in p + peso and p and peso:
            avisos.append(f"Confira o peso: {rot} {p}, balança {peso}")
    for rot, X in (("licença", L), ("visto de trabalho", T), ("garantia de asilo", S)):
        if X.get("selo") == "falso":
            falhas.append(f"Selo falso: {rot}. Compare com o livro")
        elif X.get("selo") == "ausente":
            falhas.append(f"Falta o selo: {rot}")
    if D and not D.get("selo"):
        avisos.append("Compare o selo da autorização com a página do país no livro")
    novas = [f"{n}/{c} ({t})" for n, doc in docs.items() for c, t in doc.items() if "?" in t]
    if novas:
        avisos.append("Letras ainda não aprendidas: " + ", ".join(novas))
    return falhas, avisos
