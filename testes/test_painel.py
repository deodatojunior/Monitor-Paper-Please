"""Tudo cabe no painel e nada some calado."""
from apoio import *
from monitor_papers.painel import CH_B, CH_T, CH_V, L_B, L_T, L_V, X, Y, LARG, ALTO, caber, montar
from monitor_papers.veredito import passos

assert X > 711 and Y > 99 and X + LARG <= 1815 and Y + ALTO <= 369        # livra megafone, relogio e mesa
def cabe(t, letras, linhas):
    return len(t.split("\n")) <= linhas and all(len(x) <= letras for x in t.split("\n"))
f, a = ["Nome fora do registro de digitais: vacina GARINABOENDER. O registro diz que não há nome alternativo: aponte e recuse ou detenha"], [
    "CONFIRA: FOTO DUVIDOSA. Compare rosto e foto do passaporte (cabelo, queixo, nariz, olhos). Na dúvida, aponte os dois e peça as digitais",
    "Olhe o rosto: passaporte diz SEXO F (MULHER)", "Olhe o rosto: a licença diz CABELO CURTO. Se não bater, peça as digitais"]
for v, fs, av in ((("RECUSAR", f[0].split(". ")[0]), f, a), (("CONFERIR", "FOTO DUVIDOSA"), [], a), (("APROVAR", "tudo confere"), [], a[1:]), (None, [], []),
                  (("RECUSAR", "x"), f * 8, a * 5)):
    x = montar(v, passos(v, fs, av), fs, av, None, False, ["vacina", "passaporte"], [])
    assert cabe(x[0], CH_V, L_V) and cabe(x[1], CH_T, L_T) and cabe(x[2], CH_B, L_B), x
assert "aviso(s)" in x[2]
falta = "FALHA: FALTA LICENÇA DE ENTRADA (diplomata usa autorização; asilo usa garantia).\n  1) Está no balcão? Abra na mesa.\n  2) Aponte a regra: X.\n  3) Só recuse se a pessoa não entregar"
x = montar(("CONFERIR", "falta documento"), [], [], [], falta, True, ["vacina"], [])
assert x[0] == "CONFERIR: falta licença de entrada" and x[1].count("\n") == 2 and "Só recuse" in x[1], x
assert caber(["a" * 40 + " b"] * 30, 60, 3).endswith("aviso(s)") and caber([], 60, 3) == ""
from monitor_papers.veredito import QUESTIONE
x = montar(("CONFERIR", "ALTURA 154 cm na licença, mas a régua dá uns 170 cm com o cabelo"), QUESTIONE, [], a, None, False, ["licenca"], [])
assert cabe(x[1], CH_T, L_T) and x[1].count(")") >= 3 and "QUESTIONAR" in x[1] and "RECUSADO" in x[1], x
