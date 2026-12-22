"""Junta as medidas de varios quadros da pessoa que esta na cabine."""
from PIL import Image, ImageChops
from .aparencia import altura_regua, cabelo_lateral, calvicie
from .avisos_pessoa import avisos
from .digitais import ASILO, COLHIDA, M_ASILO, M_COLHIDA, M_REGISTRO, REGISTRO, comparar, dedos
from .procurados import cartaz, foto_no_cartaz, parece_procurado
from .revista import achar_revista, contrabando, revista
from .rostos import CABINE, FOTO_OK, binario, foto_asilo, foto_passaporte, meia_cena, parece_asilo, parece_foto, rosto_cabine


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
                n = comparar(self.colhida, self.registro)       # fica a melhor leitura de cada dedo: um papel por cima estraga um ou outro
                self.dedos = [max(a, b) for a, b in zip(n, self.dedos or n)]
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

    def outra_pessoa(self):
        """Medido em 12 telas: a mesma pessoa da 1,0 nos cinco dedos; outra pessoa, uns 0,8 nos cinco. Um dedo so e erro de leitura."""
        return bool(self.dedos) and sum(v < .9 for v in self.dedos) >= 3

    def foto_ok(self):
        return self.confere or self.medidas >= 1 and self.nota_foto >= FOTO_OK

    def revista_limpa(self):
        """Viu os dois lados do corpo sem objeto."""
        return self.contra == 0 and len(self.lados) >= 2

    def avisos(self, docs):
        return avisos(self, docs)
