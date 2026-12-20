"""Prendas como objetos.

Cada prenda sabe ponerse sobre el cuerpo (poner) y se puede copiar con cambios (con). Un personaje lleva una
lista ordenada de prendas: la de abajo primero y la de encima al final. Para arreglar algo de una prenda (por
ejemplo la bata) se cambia solo su clase y se vuelven a construir únicamente los personajes que la usan.
"""
import copy
import ropa


class Prenda:
    def __init__(self, tag, **kw):
        self.tag, self.kw = tag, kw

    def poner(self, E, J, P):
        raise NotImplementedError

    def con(self, **cambios):
        """Copia de la prenda con algunos datos cambiados (para las versiones de un personaje)."""
        n = copy.copy(self); n.kw = {**self.kw, **cambios}; return n

    def __repr__(self):
        return f"{type(self).__name__}({self.tag!r}, {self.kw})"


class Torso(Prenda):            # camisa, suéter, uniforme, playera a la medida
    def poner(self, E, J, P): ropa.torso(E, J, self.tag, **self.kw)


class Mangas(Prenda):
    def __init__(self, tag, largo="larga", **kw):
        super().__init__(tag, largo=largo, **kw)

    def poner(self, E, J, P): ropa.mangas(E, J, self.tag, **self.kw)


class Camisa(Prenda):           # torso + mangas de la misma tela
    def __init__(self, tag, t=0.01, hasta="cadera", cuello="redondo", manga="larga", t_manga=None, holgura=0.0):
        super().__init__(tag, t=t, hasta=hasta, cuello=cuello, manga=manga, t_manga=t if t_manga is None else t_manga, holgura=holgura)

    def poner(self, E, J, P):
        k = self.kw
        ropa.torso(E, J, self.tag, t=k["t"], hasta=k["hasta"], cuello=k["cuello"], **({"holgura": k["holgura"]} if k["holgura"] else {}))
        ropa.mangas(E, J, self.tag, k["manga"], t=k["t_manga"])


class Playera(Prenda):
    def __init__(self, tag, manga="corta", t=0.008):
        super().__init__(tag, manga=manga, t=t)

    def poner(self, E, J, P):
        from elenco import playera
        playera(E, J, self.tag, **self.kw)


class Sudadera(Prenda):
    def poner(self, E, J, P):
        from elenco import sudadera
        sudadera(E, J, self.tag, **self.kw)


class Capucha(Prenda):          # capucha puesta (Saúl, Alfa)
    def poner(self, E, J, P): ropa.capucha_puesta(E, J, self.tag, **self.kw)


class Pantalon(Prenda):
    def poner(self, E, J, P): ropa.pantalon(E, J, self.tag, **self.kw)


class Bata(Prenda):
    """Bata de doctora: torso + mangas + la tela que cae suelta desde el pecho. Una sola clase para todas las batas
    (Sofía, sus versiones y la doctora infectada)."""
    def __init__(self, tag="bata", t=0.022, manga="larga", t_manga=0.021, largo=0.4, rota=0.0, arremangada_L=None, cuello="redondo", abierta=0.03):
        super().__init__(tag, t=t, manga=manga, t_manga=t_manga, largo=largo, rota=rota, arremangada_L=arremangada_L, cuello=cuello, abierta=abierta)

    def poner(self, E, J, P):
        k = self.kw
        ropa.torso(E, J, self.tag, t=k["t"], hasta="cintura", cuello=k.get("cuello", "redondo"))
        if getattr(E, "_armadura_sobre", None): ropa.sobre_armadura(E, J, self.tag, t=0.012, s=P.get("s", 1))   # armadura debajo
        if k["arremangada_L"] is None:
            ropa.mangas(E, J, self.tag, k["manga"], t=k["t_manga"])
        else:                                   # manga izquierda arremangada (se ve el antebrazo)
            ropa.mangas(E, J, self.tag, k["manga"], t=k["t_manga"], lados=("R",))
            ropa.mangas(E, J, self.tag, k["manga"], t=k["t_manga"], lados=("L",), fin=k["arremangada_L"])
        extra = {"rota": k["rota"]} if k["rota"] else {}
        if k.get("abierta", 0.03) != 0.03: extra["abierta"] = k["abierta"]
        ropa.bata_suelta(E, J, self.tag, s=P.get("s", 1), g=P.get("g", 1), largo=k["largo"], **extra)


class Chaleco(Prenda):          # chaleco de guardia
    def poner(self, E, J, P): ropa.chaleco(E, J, self.tag, **self.kw)


class Antibalas(Prenda):        # chaleco antibalas negro + protectores de codos y rodillas
    def __init__(self, s=None):
        super().__init__("antibalas", s=s)

    def poner(self, E, J, P):
        s = self.kw["s"]
        if s is None: ropa.antibalas(E, J); ropa.protectores(E, J)
        else: ropa.antibalas(E, J, s=s); ropa.protectores(E, J, s=s)


class Armadura(Prenda):         # placas negras en torso, hombros, brazos y antebrazos (los protas)
    def __init__(self, s=None, dano=0.0, falta=(), semilla=7, t=0.016):
        super().__init__("armadura", s=s, dano=dano, falta=tuple(falta), semilla=semilla, t=t)

    def poner(self, E, J, P):
        k = self.kw
        ropa.armadura(E, J, s=k["s"] or 1.0, dano=k["dano"], falta=k["falta"], semilla=k["semilla"], t=k.get("t", 0.016))


class Gorra(Prenda):
    def poner(self, E, J, P): ropa.gorra(E, J, self.tag)


class Vendas(Prenda):           # manos vendadas (y desde la 1.3 de Mateo, también las muñecas y medio antebrazo)
    def __init__(self, tag="vendas", antebrazo=0.0, herida=None):
        super().__init__(tag, antebrazo=antebrazo, herida=herida)

    def poner(self, E, J, P): ropa.vendas(E, J, s=P.get("s", 1), antebrazo=self.kw["antebrazo"], herida=self.kw["herida"])


class Pelo(Prenda):
    def __init__(self, estilo, escalar=False):
        super().__init__("pelo", estilo=estilo, escalar=escalar)

    def poner(self, E, J, P):
        if self.kw["escalar"]: ropa.pelo(E, J, self.kw["estilo"], s=P.get("s", 1))
        else: ropa.pelo(E, J, self.kw["estilo"])
