"""Converte as imagens de referencia para pixels e cores do jogo e gera telas sinteticas."""
from PIL import Image
from pastas import CAPTURAS, MARCAS, REFERENCIAS

# (cor na imagem -> cor no jogo). Molduras conferidas nas capas do livro de regras.
COR = {(236, 224, 216): (237, 224, 216), (161, 148, 144): (162, 148, 144), (86, 72, 72): (87, 72, 72),
       (172, 152, 9): (177, 150, 0), (133, 8, 20): (138, 12, 12), (50, 78, 33): (49, 77, 33), (0, 0, 0): (237, 224, 216)}

if __name__ == "__main__":
    fundo = Image.open(CAPTURAS / "kol_01.png").convert("RGB")
    fundo.paste((25, 18, 18), (178, 104, 570, 320))
    for n in ("impor", "obristao", "antegria", "diplomatica"):
        im = Image.open(REFERENCIAS / f"{n}.png").convert("RGB")
        if n != "antegria":
            im = im.resize((im.width // 2, im.height // 2), Image.NEAREST)
        im.putdata([COR.get(c, c) for c in im.get_flattened_data()])
        im.save(REFERENCIAS / f"{n}_nat.png")
        w, h = im.size
        marcas = {"a": (0, h - 8, 8, h), "b": (0, 0, 8, 8), "c": (w - 8, h - 8, w, h)}
        if n == "diplomatica":      # codigo de barras e emblema do cabecalho
            marcas = {"a": (105, 0, 149, 13), "b": (10, 0, 30, 13)}
        for k, cx in marcas.items():
            im.crop(cx).save(MARCAS / f"canto_{n}_{k}.png")
        tela = fundo.copy()
        tela.paste(im, (200, 108))
        tela.save(CAPTURAS / f"sint_{n}.png")
