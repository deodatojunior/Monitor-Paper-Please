"""Comparacao de rostos: cabine x foto do passaporte x procurados. So gera avisos."""
import os, re
from PIL import Image, ImageChops, ImageOps, ImageStat
from nomes import sexo_do_nome
from digitais import ASILO, M_ASILO, COLHIDA, M_COLHIDA, M_REGISTRO, REGISTRO, comparar, dedos
from documentos import AQUI, MARCAS, PAISES, achar, achar_canto, MARCAS_PAIS

BALAO = (237, 224, 216)
CABINE = (30, 108, 150, 207)
# canto superior esquerdo da foto (40x48), relativo a marca NASC ou ao canto do documento
FOTO_MARCA = {"ARSTOTZKA": (-41, 0), "REPUBLIA": (77, -2), "FED.UNIDA": (-42, 0), "KOLECHIA": (-42, 0)}
FOTO_CANTO = {"impor": (9, 96), "antegria": (83, 88), "obristao": (84, 107)}
TONS = {(162, 148, 144), (87, 72, 72)}


def foto_passaporte(im):
    """Recorte da foto se estiver toda visivel."""
    p = achar(im, MARCAS["passaporte"])
    pos = None
    if p:
        for pais, v in PAISES.items():
            m = MARCAS_PAIS[pais]
            x, y = v["marca"][0] + p[0] - 384, v["marca"][1] + p[1] - 220
            if im.crop((x, y, x + m.width, y + m.height)).tobytes() == m.tobytes():
                pos = p[0] + FOTO_MARCA[pais][0], p[1] + FOTO_MARCA[pais][1]
    if not pos:
        for n, (dx, dy) in FOTO_CANTO.items():
            c = achar_canto(im, n)
            if c:
                pos = c[0] + dx, c[1] + dy
    if not pos or pos[0] < 178 or pos[1] < 104:
        return None
    f = im.crop((*pos, pos[0] + 40, pos[1] + 48))
    fora = sum(n for n, c in f.getcolors(2000) if c not in TONS)
    return f if fora <= 3 else None


def foto_asilo(im):
    """Foto da garantia de asilo (60x72) em preto e branco, se estiver toda visivel."""
    p = achar(im, MARCAS["asilo"])
    if not p or p[0] - 62 < 178 or p[1] - 37 < 104 or p[1] + 35 > im.height:
        return None
    f = im.crop((p[0] - 62, p[1] - 37, p[0] - 2, p[1] + 35))
    if sum(n for n, c in f.getcolors(5000) if c not in {(180, 157, 175), (125, 109, 121)}) > 6:
        return None
    return f.convert("L").point(lambda v: 255 if v > 140 else 0)


def parece_asilo(foto, inteira):
    """Garantia x cabine, a 0,75 do tamanho. No caso real a foto veio espelhada, entao vale o melhor dos dois lados."""
    c = inteira.resize((round(inteira.width * .75), round(inteira.height * .75)), Image.BOX)
    m, x0 = -1, c.width // 2 - 16
    for f in (foto, ImageOps.mirror(foto)):
        t = f.crop((14, 20, 46, 60))
        m = max([m] + [zncc(t, c.crop((x, y, x + 32, y + 40))) for x in range(x0 - 5, x0 + 6) for y in range(16, c.height - 39)])
    return m


def rosto_cabine(im):
    c = im.crop(CABINE)
    if any(k == BALAO and n > 40 for n, k in c.getcolors(20000)):
        return None                       # balao de fala na frente
    return c


FUNDO = {(25, 18, 18), (37, 27, 27), (50, 37, 37)}


def binario(cena):
    """Fundo e pele claros, cabelo e tracos escuros, como nas fotos do jogo."""
    px = list(cena.get_flattened_data())
    lum = list(cena.convert("L").get_flattened_data())
    pessoa = sorted(l for l, c in zip(lum, px) if c not in FUNDO)
    if len(pessoa) < 500:
        return None
    corte = (pessoa[0] + pessoa[int(len(pessoa) * .97)]) / 2
    out = Image.new("L", cena.size)
    out.putdata([255 if c in FUNDO or l > corte else 0 for l, c in zip(lum, px)])
    return out


def bin_foto(foto):
    return foto.convert("L").point(lambda v: 255 if v > 110 else 0)


def zncc(a, b):
    sa, sb = ImageStat.Stat(a), ImageStat.Stat(b)
    va, vb = sa.stddev[0], sb.stddev[0]
    if va < 25 or vb < 25:
        return -1
    ab = ImageStat.Stat(ImageChops.multiply(a, b)).mean[0] * 255
    return (ab - sa.mean[0] * sb.mean[0]) / (va * vb)


def semelhanca(foto, cena, escalas, passo=2, miolo=(8, 14, 32, 40)):
    """Correlacao do miolo do rosto (olhos, nariz, boca) variando tamanho e posicao na cena."""
    f = foto.crop(miolo)
    m = (-1, None)
    for e in escalas:
        c = cena.resize((round(cena.width * e), round(cena.height * e)), Image.BOX)
        for y in range(0, c.height - f.height + 1, passo):
            for x in range(0, c.width - f.width + 1, passo):
                v = zncc(f, c.crop((x, y, x + f.width, y + f.height)))
                if v > m[0]:
                    m = (v, (e, x, y))
    return m


# ---- procurados ----
M_PROC = Image.open(os.path.join(AQUI, "marcas", "procurados.png")).convert("RGB")
TONS_PROC = {(163, 163, 163), (86, 86, 86)}


def cartaz(im):
    """{numero: foto} dos procurados totalmente visiveis."""
    p = achar(im, M_PROC)
    out = {}
    if p:
        x, y = p[0] - 19, p[1] + 24
        for k in range(3):
            if y + 39 + 49 * k <= im.height:
                f = im.crop((x, y + 49 * k, x + 32, y + 39 + 49 * k))
                if {c for _, c in f.getcolors(2000)} <= TONS_PROC:
                    out[k + 1] = f
    return out


def meia_cena(im):
    r = rosto_cabine(im)
    b = r and binario(r)
    return b and b.resize((60, 50), Image.BOX)


FOTO_OK = .60


def parece_foto(foto, cena):
    """Foto do passaporte x cabine: alinhamento quase fixo, entao procura so perto dele."""
    f = bin_foto(foto).crop((8, 14, 32, 40))
    return max(zncc(f, cena.crop((x, y, x + 24, y + 26))) for x in range(16, 21) for y in range(12, 25))


def parece_procurado(foto, inteira):
    """Cartaz x cabine. A foto do cartaz e menor que a do passaporte: cerca de 0,41 do tamanho da cabine."""
    f = bin_foto(foto).crop((6, 7, 26, 31))
    m = -1
    for e in (.40, .42):
        c = inteira.resize((round(inteira.width * e), round(inteira.height * e)), Image.BOX)
        def nota(x, y):
            return zncc(f, c.crop((x, y, x + 20, y + 24)))
        x0, x1, y0, y1 = c.width // 2 - 15, c.width // 2 - 5, 4, c.height - 24
        # procura de 2 em 2 e refina em volta dos quatro melhores
        g = sorted(((nota(x, y), x, y) for x in range(x0, x1 + 1, 2) for y in range(y0, y1 + 1, 2)), reverse=True)[:4]
        viz = {(x + i, y + j) for _, x, y in g for i in (-1, 0, 1) for j in (-1, 0, 1)}
        m = max([m, g[0][0]] + [nota(x, y) for x, y in viz if x0 <= x <= x1 and y0 <= y <= y1])
    return m


def foto_no_cartaz(foto, procurado):
    """Foto do passaporte x cartaz: e o mesmo desenho, reduzido a 80%."""
    b = bin_foto(foto).resize((32, 38), Image.BOX).crop((4, 4, 28, 34))
    g = bin_foto(procurado)
    return max(zncc(b, g.crop((4 + dx, 4 + dy, 28 + dx, 34 + dy))) for dy in range(-3, 5) for dx in range(-3, 4))


PROC_ROSTO, PROC_FOTO = .60, .70       # caso real 0,63 e 0,82; maximo de inocentes 0,56 e 0,59


def calvicie(cena):
    """Fracao escura no alto da cabeca (cabelo)."""
    c = cena.crop((24, 0, 36, 50))
    p = c.load()
    topo = next((y for y in range(50) if sum(p[x, y] < 128 for x in range(12)) >= 4), None)
    if topo is None or topo > 25:
        return None
    return sum(p[x, y] < 128 for y in range(topo + 2, topo + 8) for x in range(12)) / 72


# ---- revista ----
M_REV = Image.open(os.path.join(AQUI, "marcas", "revista.png")).convert("RGB")
CORPOS = {}
for _f in sorted(os.listdir(os.path.join(AQUI, "marcas"))):
    if _f.startswith("corpo_"):
        CORPOS[_f[6:-4]] = Image.open(os.path.join(AQUI, "marcas", _f)).convert("RGB")


def achar_revista(im):
    """Canto de cima da foto da revista, achado por qualquer um dos quatro cantos (a gaveta e os papeis cobrem alguns)."""
    v = ImageOps.flip(M_REV)
    for m, dx, dy in ((M_REV, 0, 0), (ImageOps.mirror(M_REV), 128, 0), (v, 0, 180), (ImageOps.mirror(v), 128, 180)):
        p = achar(im, m)
        if p and p[0] - dx >= 178 and p[1] - dy >= 104:
            return p[0] - dx, p[1] - dy
    return None


CORPO = {(30, 26, 19), (160, 139, 97), (208, 198, 177), (80, 70, 49)}


def contrabando(im):
    """Pixels de preto puro na foto da revista, longe do branco do cursor. O corpo e o fundo nunca usam preto.
    None se nao da para ver a foto. Caso real: objeto preso na coxa, 65 pixels."""
    p = achar_revista(im)
    if not p:
        return None
    c = im.crop((p[0] + 4, p[1] + 20, min(p[0] + 134, im.width), min(p[1] + 186, im.height)))
    cores = c.getcolors(30000)
    if sum(n for n, k in cores if k in CORPO) < .85 * c.width * c.height:    # papel por cima
        return None
    q = c.load()
    pretos = [(x, y) for y in range(c.height) for x in range(c.width) if q[x, y] == (0, 0, 0)]
    brancos = [(x, y) for y in range(c.height) for x in range(c.width) if q[x, y] == (255, 255, 255)]
    if brancos:
        x0, x1 = min(x for x, _ in brancos) - 3, max(x for x, _ in brancos) + 3
        y0, y1 = min(y for _, y in brancos) - 3, max(y for _, y in brancos) + 3
        pretos = [(x, y) for x, y in pretos if not (x0 <= x <= x1 and y0 <= y <= y1)]
    return len(pretos)


def revista(im):
    """None se nao ha revista visivel; senao (sexo ou None, pixels diferentes da referencia limpa mais proxima)."""
    p = achar_revista(im)
    if not p or p[1] + 175 > im.height or p[0] + 108 > im.width:
        return None
    c = im.crop((p[0] + 30, p[1] + 42, p[0] + 108, p[1] + 175))
    if len(c.getcolors(20000)) > 4 + 4:       # algo por cima (cursor, papel)
        return None
    difs = []
    for nome, ref in CORPOS.items():
        d = ImageChops.difference(c, ref).convert("L").point(lambda v: 255 if v > 8 else 0)
        difs.append((d.histogram()[255], nome[0]))       # F, F2...: outro tipo fisico do mesmo sexo
    n, sexo = min(difs)
    return (sexo if n < 1500 else None), n


CABELOS = {(61, 80, 67), (58, 50, 80), (66, 82, 98), (87, 43, 19), (91, 41, 24), (67, 36, 36)}


def cabelo_lateral(cena):
    """Maior faixa de cabelo do lado de fora do rosto em quatro alturas perto do queixo; None se nao da para medir."""
    n = {c: k for k, c in cena.getcolors(20000) if c in CABELOS}
    if not n:
        return None
    cor, p = max(n, key=n.get), cena.load()
    topo = next((y for y in range(cena.height) if sum(p[x, y] == cor for x in range(cena.width)) >= 6), 99)
    if topo + 54 >= cena.height:
        return None
    out = []
    for y in range(topo + 45, topo + 55, 3):
        m = 0
        for lado in (range(cena.width), range(cena.width - 1, -1, -1)):
            k = 0
            for x in lado:
                if p[x, y] in FUNDO:
                    if k:
                        break
                    continue
                if p[x, y] != cor:
                    break
                k += 1
            m = max(m, k)
        out.append(m)
    return out


def legivel(ap):
    """'CABELOCOMPRIDO' -> 'CABELO COMPRIDO'."""
    return re.sub(r"^CABELO(COM(?!PRIDO)|CURTO)?(?=.)", lambda m: "CABELO " + (m[1] + " " if m[1] else ""), ap).replace("TESTAA", "TESTA A").replace("CHANELA", "CHANEL A").replace("CABEÇA", "CABEÇA ").strip()


def altura_regua(im):
    """Altura em cm do alto da cabeca (com cabelo ou chapeu) na regua da cabine; None se nao da para medir."""
    if any(im.getpixel((x, y)) != (25, 18, 18) for x in (16, 20, 24) for y in (112, 123, 134)):
        return None                       # regua fora do lugar conhecido ou coberta
    c = im.crop((50, 104, 130, 200))
    if any(k == BALAO and n > 10 for n, k in c.getcolors(20000)):
        return None
    p = c.load()
    t = next((y for y in range(2, 96) if sum(p[x, y] not in FUNDO for x in range(80)) >= 6), None)
    return None if t is None else 190 - (t + 104 - 112) * 10 / 11


class Rostos:
    """Junta as medidas de varios quadros da mesma pessoa. Tudo aqui vira aviso, nunca falha."""

    def __init__(self):
        self.paginas = []                 # paginas do cartaz, a vista por ultimo no fim
        self.nova_pessoa()

    def nova_pessoa(self):
        self.foto = self.ultima = None
        self.nota_foto, self.medidas, self.proc, self.cabelo, self.rev = -1, 0, {}, None, None
        self.sexo_rev = self.lateral = self.sexo_certo = None
        self.confere = False                     # o jogo disse que rosto e foto conferem
        self.lados, self.lado_ant = [], None     # lados do corpo vistos sem objeto
        self.quadros = 0                         # leituras com foto e rosto (a cabeca balanca: a nota varia por quadro)
        self.contra = 0                          # leituras seguidas com objeto na revista
        self.proc_foto, self.feitos = {}, set()
        self.alturas = []
        self.colhida = self.registro = self.dedos = None
        self.asilo = self.dedos_asilo = self.foto_as = None
        self.nota_asilo = -1

    def ver_cartaz(self, fotos):
        """Junta as fotos a pagina que ja tem alguma delas; senao e uma pagina nova. Guarda as 4 mais recentes."""
        if not fotos:
            return
        fotos = {k: f.tobytes() for k, f in fotos.items()}
        pag = next((p for p in self.paginas if any(p.get(k) == b for k, b in fotos.items())), {})
        pag.update(fotos)
        self.paginas = [p for p in self.paginas if p is not pag][-3:] + [pag]

    def atualizar(self, im):
        self.ver_cartaz(cartaz(im))
        h = altura_regua(im)
        if h:
            self.alturas = self.alturas[-20:] + [h]
        self.foto = foto_passaporte(im) or self.foto
        c, g = dedos(im, M_COLHIDA, COLHIDA), dedos(im, M_REGISTRO, REGISTRO)
        if c and c != self.colhida or g and g != self.registro:
            self.colhida, self.registro = c or self.colhida, g or self.registro
            if self.colhida and self.registro:
                self.dedos = comparar(self.colhida, self.registro)
        self.foto_as = foto_asilo(im) or self.foto_as
        g = dedos(im, M_ASILO, ASILO)
        if self.colhida and (g and g != self.asilo or c or g and not self.dedos_asilo):
            self.dedos_asilo = comparar(self.colhida, g or self.asilo) if g or self.asilo else None
        self.asilo = g or self.asilo
        k = contrabando(im)
        if self.contra < 2 and k is not None:    # duas leituras seguidas confirmam e ficam ate a pessoa sair
            self.contra = self.contra + 1 if k >= 12 else 0
        if k == 0:
            q = achar_revista(im)
            c = im.crop((q[0] + 30, q[1] + 42, q[0] + 108, q[1] + 175))
            novo = lambda a, b: ImageChops.difference(a, b).convert("L").point(lambda v: 255 if v > 8 else 0).histogram()[255] > 1000
            if self.lado_ant and not novo(c, self.lado_ant) and all(novo(c, x) for x in self.lados):
                self.lados.append(c)             # foto parada (ja revelada) e diferente das outras
            self.lado_ant = c
        r = revista(im)
        if r:
            self.rev = r
            self.sexo_rev = r[0] or self.sexo_rev
            if r[0] and r[1] <= 400:             # quase igual a uma referencia (sobra folga para um objeto): certeza
                self.sexo_certo = r[0]
        if self.foto:
            for b in {b for p in self.paginas for b in p.values()}:
                k = b, self.foto.tobytes()
                if k not in self.proc_foto:
                    self.proc_foto[k] = foto_no_cartaz(self.foto, Image.frombytes("RGB", (32, 39), b))
        cena = meia_cena(im)
        if not cena:
            return
        self.cabelo = calvicie(cena)
        self.lateral = cabelo_lateral(im.crop(CABINE)) or self.lateral
        self.quadros += bool(self.foto)
        chave = cena.tobytes(), self.foto and self.foto.tobytes(), self.foto_as and self.foto_as.tobytes(), tuple(b for p in self.paginas for b in p.values())
        if chave == self.ultima:
            return
        self.ultima = chave
        inteira = binario(rosto_cabine(im))
        cara = inteira.tobytes()
        for b in {b for p in self.paginas for b in p.values()}:
            if (b, cara) in self.feitos:
                continue
            self.feitos.add((b, cara))
            self.proc[b] = max(self.proc.get(b, -1), parece_procurado(Image.frombytes("RGB", (32, 39), b), inteira))
        if self.foto_as:
            self.nota_asilo = max(self.nota_asilo, parece_asilo(self.foto_as, binario(rosto_cabine(im))))
        if self.foto:
            self.medidas += 1
            self.nota_foto = max(self.nota_foto, parece_foto(self.foto, cena))

    def foto_ok(self):
        return self.confere or self.medidas >= 1 and self.nota_foto >= FOTO_OK

    def revista_limpa(self):
        """Viu os dois lados do corpo sem objeto."""
        return self.contra == 0 and len(self.lados) >= 2

    def avisos(self, docs):
        a = []
        for i, p in enumerate(reversed(self.paginas)):
            for k, b in p.items():
                pela_foto = max([v for (c, _), v in self.proc_foto.items() if c == b], default=-1) >= PROC_FOTO
                if pela_foto or self.proc.get(b, -1) >= PROC_ROSTO:
                    onde = "" if i == 0 else " em outra página do cartaz"
                    a.append(f"CONFIRA: PARECE O PROCURADO nº {k} (de cima para baixo){onde}, pela {'foto do passaporte' if pela_foto else 'aparência na cabine'}. Se for, detenha")
        # caso real (Markus Soderman): descricao errada com digitais certas; recusar gerou advertencia
        provado = bool(self.dedos) and min(self.dedos) >= .9
        # Medido em 21 pessoas e 420 trocas: mesma pessoa quase sempre >= .58; pessoa trocada chega a .57.
        # Caso real: "Foto Nao Corresponde" passou calado quando o limite era .45.
        if self.medidas >= 1 and self.nota_foto < (FOTO_OK if self.quadros >= 6 else .45) and not provado:
            a.append(("CONFIRA: ROSTO DIFERENTE da foto do passaporte" if self.nota_foto < .45 else
                      "CONFIRA: FOTO DUVIDOSA. Compare rosto e foto do passaporte (cabelo, queixo, nariz, olhos)")
                     + ". Na dúvida, aponte os dois e peça as digitais: se baterem, aprove; se não, recuse")
        elif not self.medidas and "passaporte" in docs and not provado:
            a.append("Foto do passaporte ainda não comparada: deixe a foto toda visível na mesa")
        if len(self.alturas) >= 3:
            # Medido em 21 pessoas: a regua da de 0 a 11 cm a mais que a licenca (cabelo, chapeu, coque).
            h = round(sorted(self.alturas)[len(self.alturas) // 2])
            for n, rot in (("licenca", "licença"), ("identidade", "identidade"), ("asilo", "garantia de asilo")):
                t = docs.get(n, {}).get("altura", "").lower().replace("cm", "")
                if t.isdigit():
                    d = h - int(t)
                    if provado:
                        if d <= -5 or d >= 9:     # caso real: 186 cm no papel, 179 na regua, digitais iguais, aprovado sem multa
                            a.append(f"A altura não bate ({t} cm na {rot}, régua uns {h} cm), mas as digitais provam que é a pessoa: não recuse por isso")
                    elif d <= -5 or d >= 12:
                        a.append(f"CONFIRA: ALTURA {t} cm na {rot}, mas a régua dá uns {h} cm com o cabelo. Peça as digitais: se baterem, aprove; se não, recuse")
                    elif d >= 9:
                        a.append(f"Altura: {t} cm na {rot}, régua uns {h} cm com o cabelo. Confira se é só cabelo ou chapéu")
        if "asilo" in docs:
            if self.foto_as and self.nota_asilo != -1 and self.nota_asilo < .45 and not (self.dedos_asilo and min(self.dedos_asilo) >= .9):
                a.append("CONFIRA: rosto pouco parecido com a foto da garantia de asilo")
            if self.dedos_asilo:
                ruins = [str(i + 1) for i, v in enumerate(self.dedos_asilo) if v < .9]
                a.append(f"CONFIRA: digitais, dedo {', '.join(ruins)} parece diferente da garantia de asilo. Compare a olho: se for, recuse" if ruins
                         else "Digitais: os 5 dedos parecem iguais aos da garantia de asilo")
            else:
                a.append("Asilo: peça as digitais e deixe a tirinha na mesa, sem cobrir as da garantia")
        if self.dedos:
            ruins = [str(i + 1) for i, v in enumerate(self.dedos) if v < .9]
            if ruins:
                a.append(f"CONFIRA: digitais, dedo {', '.join(ruins)} parece diferente do registro. Se for, a pessoa não é quem diz: recuse")
            else:
                a.append("Digitais: os 5 dedos parecem iguais ao registro. Se o nome no registro também bater, foto e descrição diferentes NÃO são motivo para recusar")
        elif self.registro and not self.colhida:
            a.append("Digitais: arraste a tirinha do balcão para a mesa, sem cobrir o registro")
        sp, pn = docs.get("passaporte", {}).get("sexo"), docs.get("passaporte", {}).get("nome", "")
        if sp in ("M", "F") and not self.sexo_rev:
            extenso = {"M": "HOMEM", "F": "MULHER"}
            sn = sexo_do_nome(pn)
            if sn and sn != sp:
                a.append(f"CONFIRA: passaporte diz SEXO {sp} ({extenso[sp]}), mas o nome {pn.split(',')[1]} costuma ser de {extenso[sn]}. "
                         "Se o rosto também não combina, aponte o sexo com a pessoa e faça a revista")
            else:
                a.append(f"Olhe o rosto: passaporte diz SEXO {sp} ({extenso[sp]})")
        ap = docs.get("licenca", {}).get("aparencia", "")
        if ap:
            c, l = self.cabelo, self.lateral
            ruim = c is not None and (ap.startswith("CALVO") and c > .75 or ap.startswith("CABELO") and c < .1)
            if l and "COMPRIDO" in ap and max(l) <= 8:
                ruim = True                   # caso real: o jogo multou "Descricao invalida"
            # anelado e ondulado armam para os lados: a largura nao diz o comprimento (o jogo confirmou um caso)
            if l and "CURTO" in ap and "ANELADO" not in ap and "ONDULADO" not in ap and sum(v >= 10 for v in l) >= 3:
                ruim = True
            if provado:
                pass                          # digitais ja confirmaram a pessoa
            elif ruim:
                a.append(f"CONFIRA: a licença diz {legivel(ap)}, mas o rosto não parece. Peça as digitais: se baterem, aprove; se não, recuse")
            else:
                a.append(f"Olhe o rosto: a licença diz {legivel(ap)}. Se não bater, peça as digitais")
        if self.rev:
            sexo, n = self.rev
            sp = docs.get("passaporte", {}).get("sexo")
            if self.contra >= 2:
                pass                             # ja aparece como falha
            elif sexo is None:
                a.append("Revista: ainda não conheço esse corpo. Procure objetos e confira o sexo você mesmo")
            elif n > 12:
                a.append("CONFIRA: há algo diferente na revista. Procure um objeto escondido")
            else:
                a.append("Revista: igual à referência limpa deste lado. Vire e confira o outro")
            if self.sexo_rev and not self.sexo_certo and sp in ("M", "F") and sp != self.sexo_rev:
                a.append(f"CONFIRA: sexo no passaporte é {sp}, mas a revista parece {self.sexo_rev}")
        return a
