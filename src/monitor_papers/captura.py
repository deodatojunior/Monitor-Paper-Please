"""Captura somente a janela do Papers, Please (leitura; nao interage com o jogo)."""
import ctypes
from ctypes import wintypes
from PIL import Image, ImageChops

try:
    ctypes.windll.shcore.SetProcessDpiAwareness(2)
except OSError:
    pass
u = ctypes.WinDLL("user32")
g = ctypes.WinDLL("gdi32")
H = ctypes.c_void_p
u.FindWindowW.restype = H
u.FindWindowW.argtypes = [wintypes.LPCWSTR, wintypes.LPCWSTR]
u.GetDC.restype = H
u.GetDC.argtypes = [H]
u.ReleaseDC.argtypes = [H, H]
u.IsIconic.argtypes = [H]
u.GetClientRect.argtypes = [H, ctypes.POINTER(wintypes.RECT)]
u.PrintWindow.argtypes = [H, H, wintypes.UINT]
g.CreateCompatibleDC.restype = H
g.CreateCompatibleDC.argtypes = [H]
g.CreateCompatibleBitmap.restype = H
g.CreateCompatibleBitmap.argtypes = [H, ctypes.c_int, ctypes.c_int]
g.SelectObject.restype = H
g.SelectObject.argtypes = [H, H]
g.DeleteObject.argtypes = [H]
g.DeleteDC.argtypes = [H]
g.GetDIBits.argtypes = [H, H, wintypes.UINT, wintypes.UINT, H, H, wintypes.UINT]


def janela():
    return u.FindWindowW(None, "PapersPlease")


def capturar():
    h = janela()
    if not h:
        raise RuntimeError("Jogo não encontrado. Abra o Papers, Please.")
    if u.IsIconic(h):
        raise RuntimeError("O jogo está minimizado.")
    r = wintypes.RECT()
    u.GetClientRect(h, ctypes.byref(r))
    w, a = r.right, r.bottom
    dc = u.GetDC(h)
    mem = g.CreateCompatibleDC(dc)
    bmp = g.CreateCompatibleBitmap(dc, w, a)
    ant = g.SelectObject(mem, bmp)
    try:
        # 1 = area cliente, 2 = conteudo renderizado por GPU
        if not u.PrintWindow(h, mem, 3):
            raise RuntimeError("Não consegui capturar a janela do jogo.")
        g.SelectObject(mem, ant)
        cab = (ctypes.c_uint32 * 10)(40, w, (-a) & 0xFFFFFFFF, 1 | (32 << 16))
        buf = ctypes.create_string_buffer(w * a * 4)
        g.GetDIBits(mem, bmp, 0, a, buf, cab, 0)
    finally:
        g.DeleteObject(bmp)
        g.DeleteDC(mem)
        u.ReleaseDC(h, dc)
    return Image.frombuffer("RGB", (w, a), buf, "raw", "BGRX", 0, 1).copy()


ESCALA, OX, OY = 3, 105, 60          # calibrado para 1920x1080
MESA = (180, 105, 558, 296)          # area da mesa em pixels nativos (570x320)


def nativo(im):
    if im.size != (1920, 1080):
        raise RuntimeError(f"Resolução {im.size} ainda não calibrada")
    return im.crop((OX, OY, OX + 1710, OY + 960)).resize((570, 320), Image.NEAREST)


def dif(a, b):
    d = ImageChops.difference(a, b).convert("L").point(lambda v: 255 if v > 24 else 0)
    return d.histogram()[255] / (d.width * d.height)


if __name__ == "__main__":
    import sys
    im = capturar()
    im.save(sys.argv[1])
    print(im.size, im.getextrema())
