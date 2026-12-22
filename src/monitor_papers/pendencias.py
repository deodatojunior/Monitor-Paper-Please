"""Documentos e campos que ainda faltam ler."""
from .regras import exigidos

NOMES = {"passaporte": "PASSAPORTE", "vacina": "CARTÃO DE VACINAÇÃO", "identidade": "IDENTIDADE", "visto": "VISTO DE TRABALHO",
         "licenca": "LICENÇA DE ENTRADA", "diplomatica": "AUTORIZAÇÃO DIPLOMÁTICA", "asilo": "GARANTIA DE ASILO"}
# regra do livro para apontar na inspecao (visto no jogo: a pessoa entregou a licenca depois disso)
REGRA = {"passaporte": "Aplicante deve ter um passaporte", "vacina": "Aplicante deve estar vacinado contra Pólio",
         "identidade": "Cidadão deve apresentar Identidade", "visto": "Trabalhador deve ter Visto de Trabalho",
         "licenca": "Estrangeiro deve ter Licença de Acesso", "diplomatica": "Diplomata deve ter autorização",
         "asilo": "Requerente de asilo deve ter a garantia"}
ESPERA = 10     # segundos com o primeiro documento aberto antes de tratar a falta como falha


def faltando(s, agora):
    """(linha ou None, urgente). O monitor so enxerga o que ja foi aberto na mesa."""
    if not s.docs:
        return None, False
    if s.desde is None:
        s.desde = agora
    ids = [n for n in exigidos(s.docs) if n not in s.docs]
    f = [NOMES[n] for n in ids]
    if not f:
        return None, False
    if agora - s.desde < ESPERA:
        return "Ainda falta abrir: " + ", ".join(f), False
    extra = " (diplomata usa autorização; asilo usa garantia)" if "LICENÇA DE ENTRADA" in f else ""
    return f"FALHA: FALTA {', '.join(f)}{extra}.\n  1) Está no balcão? Abra na mesa.\n  2) Não está? Inspecione e aponte a regra: {'; '.join(REGRA[n] for n in ids)}.\n  3) Só recuse se a pessoa não entregar" + (
        ". Sem passaporte, carimbe no VISTO TEMPORÁRIO" if "passaporte" in ids else ""), True


def cobertos(docs):
    """Campos importantes de documentos ja vistos que ainda nao foram lidos."""
    chave = {"passaporte": ("nome", "numero", "nascimento", "cidade", "validade"),
             "vacina": ("nome", "numero", "vacina1", "data1", "vacina2", "data2", "vacina3", "data3"),
             "identidade": ("sobrenome", "prenome", "nascimento", "peso"),
             "diplomatica": ("nome", "numero", "pais", "acesso1", "acesso2", "acesso3"),
             "visto": ("nome", "validade", "selo"),
             "asilo": ("prenome", "sobrenome", "numero", "pais", "nascimento", "peso", "validade", "selo"),
             "licenca": ("nome", "numero", "nacionalidade", "peso", "validade", "selo")}
    return [f"{n}/{c}" for n, d in docs.items() for c in chave.get(n, ()) if c not in d]
