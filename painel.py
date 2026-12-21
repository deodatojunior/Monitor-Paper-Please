"""Painel largo sobre o mapa do jogo, a direita da cabine. Nao cobre o megafone, o relogio nem a mesa."""
import ctypes, textwrap
from ctypes import wintypes
from captura import janela
from veredito import CORES, curto, ordenar

X, Y, LARG, ALTO = 720, 104, 1094, 262           # sobre o mapa, a direita da cabine: livra megafone, relogio e pontuacao
BOTAO = 130                                       # largura dos botoes
CH_V, CH_T, CH_B = 61, 96, 120                    # letras por linha: veredito, passos, detalhes
L_V, L_T, L_B = 2, 4, 4                           # linhas de cada parte
FUNDO = "#120c0c"
SEP = "  •  "


def caber(partes, letras, linhas):
    """Junta as partes sem cortar em silencio: se nao couber, termina com '+N'."""
    partes = [" ".join(p.split()) for p in partes if p and p.strip()]
    for n in range(len(partes), 0, -1):
        resto = len(partes) - n
        t = textwrap.wrap(SEP.join(partes[:n]) + (f"{SEP}+{resto} aviso(s)" if resto else ""), letras)
        if len(t) <= linhas:
            return "\n".join(t)
    t = textwrap.wrap(partes[0], letras - 4) if partes else []
    return "\n".join(t[:linhas]) + ("..." if len(t) > linhas else "")


def montar(veredito, passos, falhas, avisos, falta, urgente, lidos, cobertos):
    """(veredito, passos, detalhes)."""
    nivel, frase = veredito or ("FALTA LER", "abra os documentos na mesa")
    linhas = list(passos)
    if urgente and not linhas:
        cab, *linhas = falta.split("\n")
        linhas = [x.strip() for x in linhas]
        frase = cab.removeprefix("FALHA: ").rstrip(".").split(" (")[0].lower()
    cima = [y for x in linhas for y in textwrap.wrap(x, CH_T, subsequent_indent="   ")]
    if len(cima) > L_T:                           # raro: encurta cada passo para nenhum sumir
        cima = [textwrap.shorten(x, CH_T, placeholder="...") for x in linhas]
    cima = "\n".join(cima[:L_T])
    fortes = ["FALHA: " + curto(x) for x in ordenar(falhas)] + [x for x in avisos if x.startswith(("CONFIRA", "REVISTE"))]
    leves = [x for x in avisos if x not in fortes]
    if not cima:                                  # sem passos: aproveita a barra de cima para o que falta
        cima = caber([falta or ""] + (["Descubra: " + ", ".join(cobertos)] if cobertos else []) + leves[:2], CH_T, L_T)
        leves = leves[2:]
        cobertos, falta = [], None
    baixo = fortes + leves + ([falta] if falta and not urgente else []) + (["Descubra: " + ", ".join(cobertos)] if cobertos else [])
    return caber([f"{nivel}: {frase}"], CH_V, L_V), cima, caber(baixo + ["Lidos: " + (", ".join(lidos) or "nenhum")], CH_B, L_B)


class Painel:
    def __init__(self, ao_fechar):
        import tkinter as tk
        j = self.raiz = tk.Tk()
        j.title("Monitor")
        j.overrideredirect(True)
        j.attributes("-topmost", True)
        j.configure(bg=FUNDO)
        op = dict(bg=FUNDO, fg="#eeeeee", justify="left", anchor="w", padx=10)      # fonte negativa = pixels
        self.v = tk.Label(j, font=("Consolas", -28, "bold"), **{**op, "fg": "white"})
        self.v.place(x=0, y=0, width=LARG - BOTAO, height=74)
        self.c = tk.Label(j, font=("Consolas", -20), **{**op, "anchor": "nw"})
        self.c.place(x=0, y=80, width=LARG, height=98)
        self.b = tk.Label(j, font=("Consolas", -16), **{**op, "anchor": "nw"})
        self.b.place(x=0, y=180, width=LARG, height=ALTO - 180)
        self.f = tk.Label(j, fg="#ccbbbb", font=("Consolas", -14), justify="left")
        self.f.place(x=LARG - BOTAO, y=0, width=BOTAO - 36, height=74)
        x = tk.Label(j, text="X", bg="#882222", fg="white", font=("Consolas", -20, "bold"))
        x.place(x=LARG - 36, y=0, width=36, height=74)
        x.bind("<Button-1>", lambda e: ao_fechar())
        self.visivel, self.pos = True, None
        self.normal()
        self.posicionar()
        j.update()
        u = ctypes.windll.user32
        u.GetParent.restype = ctypes.c_void_p
        h = ctypes.c_void_p(u.GetParent(ctypes.c_void_p(j.winfo_id())) or j.winfo_id())
        u.SetWindowLongW(h, -20, u.GetWindowLongW(h, -20) | 0x08000000)             # nao rouba o foco do jogo

    def posicionar(self):
        """Acompanha a janela do jogo."""
        p, h, u = wintypes.POINT(0, 0), janela(), ctypes.windll.user32
        if h and not u.IsIconic(ctypes.c_void_p(h)):
            u.ClientToScreen(ctypes.c_void_p(h), ctypes.byref(p))
        elif self.pos:
            return
        if (p.x, p.y) != self.pos:
            self.pos = p.x, p.y
            self.raiz.geometry(f"{LARG}x{ALTO}+{p.x + X}+{p.y + Y}")

    def normal(self):
        self.f.config(text="F8 oculta\nF9 marca\n   erro", bg="#2a1e1e")

    def recado(self, t, ok):
        self.f.config(text=t, bg="#227744" if ok else "#882222")
        self.raiz.after(2500, self.normal)

    def alternar(self):
        self.visivel = not self.visivel
        self.raiz.deiconify() if self.visivel else self.raiz.withdraw()

    def mostrar(self, v, cima="", baixo="", nivel=None, cor="#eeeeee"):
        self.v.config(text=v, bg=CORES.get(nivel, "#2a2222"))
        self.c.config(text=cima, fg=cor)
        self.b.config(text=baixo, fg=cor)

    def texto(self):
        return "\n".join(x.cget("text") for x in (self.v, self.c, self.b) if x.cget("text"))
