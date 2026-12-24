"""Lo que hace cada quien además de caminar, correr y pelear, según la guía: la horda que golpea la puerta, Fernanda encogida en la esquina, el Guardia subiendo escalones…

Momento hereda de Escena (contagio.py): mismas claves (segundo, lo que cambia) y mismos lugares para las manos.
    ciclo          se repite sin que se note la costura
    entra / sale   segundos que tarda en salir de su reposo y en volver a él
Se usan en `anims`:   "morir": (MO.MorirDeFrente(),)"""
import math
from mathutils import Matrix, Vector
import contagio as CT
from contagio import V3, suave

class Momento(CT.Escena):
    dura, ciclo, entra, sale = 4., True, 0., 0.
    base = {}                                                # cómo empieza (lo demás es de pie)
    BOCA_ABAJO = dict(x=0., y=-.16, h=.122, pel=88., pel_l=0., pel_g=0., tor=1., tor_l=0., tor_g=0., cab=-4., cab_l=0., cab_g=58., lx=.05, ly=1.02, lz=.095, lp=158., lg=-10., rx=.08, ry=.97, rz=.095, rp=156., rg=16., tiembla=0., resp=0., L=("tendida", .34, -1.02, .10, -1.), R=("tendida", .46, -.36, .45, .60))
    BOCA_ARRIBA = dict(x=0., y=.34, h=.125, pel=-85., pel_l=0., pel_g=0., tor=-2., tor_l=0., tor_g=0., cab=8., cab_l=10., cab_g=0., lx=.06, ly=-.50, lz=.145, lp=-62., lg=-22., rx=.10, ry=-.40, rz=.145, rp=-58., rg=30., tiembla=0., resp=0., L=("tendida", .66, .72, .80, .25, 1), R=("tendida", .58, .50, .75, -.45, 1))
    def claves(e, Es): return [(0., {}), (e.dura, {})]
    def __call__(e, Es, rig): return e.anima(Es, rig, e.claves(Es), e.dura, {**e.DE_PIE, "tor": 2. + Es.joroba, "cab_l": Es.ladeo, **e.base}, rompe=True, ciclo=e.ciclo)

# =========================================================================== los infectados: recibir un golpe y morir (cabeza o columna: su punto débil)
class Golpe(Momento):
    """el golpe le voltea la cabeza y lo hace dar un paso atrás; no le duele: se endereza y ya"""
    dura, entra, sale = .9, .06, .30
    def __init__(e, lado=1): e.b = lado
    def claves(e, Es):
        b, j = e.b, 2. + Es.joroba; k = "r" if b > 0 else "l"
        return [(0., {}), (.10, {"cab": -20., "cab_g": -44*b, "cab_l": 16*b, "tor": j - 14., "tor_g": -20*b, "x": -.03*b, "y": .06, "tiembla": .5, "L": ("busca", .42, -.50), "R": ("busca", .42, -.50)}), (.26, {"cab_g": -30*b, "tor_g": -26*b, "tor": j - 6., "y": .10, "h": .955, k + "y": .24, k + "z": .03, k + "p": 14.}), (.48, {"cab": 16., "cab_g": 10*b, "cab_l": 0., "tor": j + 14., "tor_g": 8*b, "y": .07, k + "y": .20, k + "z": 0., k + "p": 6., "tiembla": .2}), (e.dura, dict(e.DE_PIE, tor=j))]
class Morir(Momento):
    ciclo, entra, dura = False, .10, 2.6
    def __init__(e, lado=1): e.b = lado
class MorirDeFrente(Morir):
    """la cabeza se le va para atrás, se le doblan las rodillas y cae de cara, sin meter las manos"""
    def claves(e, Es):
        b, j = e.b, 2. + Es.joroba; f = dict(e.BOCA_ABAJO, cab_g=58.*b)
        if b < 0: f.update(L=("tendida", .46, -.36, .45, .60), R=("tendida", .34, -1.02, .10, -1.))
        return [(0., {}), (.10, dict(cab=-42., cab_l=9*b, tor=j - 14., tiembla=.7, L=("busca", .34, -.70), R=("busca", .34, -.70))), (.30, dict(cab=-30., tor=j - 8., y=.03, h=.955, tiembla=.4)), (.62, dict(cab=22., tor=j + 6., h=.72, y=-.08, pel=6., lp=36., rp=30., ly=.02, ry=.14, tiembla=0., L=("cuelga", .1), R=("cuelga", .1))),
                (.84, dict(h=.530, y=-.24, lp=68., rp=66., ly=.16, ry=.24, pel=20., tor=j + 12., cab=34., resp=0.)), (1.02, dict(h=.42, y=-.24, pel=48., tor=20., cab=16., ly=.44, ry=.46, lp=74., rp=74., L=("suelta", .34, -.74), R=("suelta", .36, -.60))), (1.20, dict(f)), (1.30, dict(h=.158, cab=-18.)), (1.42, dict(f)), (e.dura, dict(f))]
class MorirDeEspaldas(Morir):
    """trastabilla para atrás, se le va la cadera al piso y queda boca arriba"""
    def claves(e, Es):
        b, j = e.b, 2. + Es.joroba; f = dict(e.BOCA_ARRIBA, cab_l=12.*b); p, o = ("r", "l") if b > 0 else ("l", "r")
        if b < 0: f.update(L=("tendida", .58, .50, .75, -.45, 1), R=("tendida", .66, .72, .80, .25, 1))
        return [(0., {}), (.10, dict(cab=-44., tor=j - 18., tiembla=.7, L=("busca", .50, -.40), R=("busca", .50, -.40))), (.30, {"y": .10, "h": .945, "tor": j - 24., "cab": -30., p + "y": .30, p + "z": .05, p + "p": 14., "tiembla": .3}), (.50, {"y": .20, "h": .86, "tor": -20., "pel": -10., "cab": 6., p + "y": .40, p + "z": 0., p + "p": 0., "L": ("busca", .60, -.28), "R": ("busca", .60, -.28)}),
                (.76, {"y": .34, "h": .46, "pel": -34., "tor": -10., "cab": 24., "tiembla": 0., "resp": 0., o + "y": -.16, o + "z": .06, o + "p": -18.}), (.94, dict(f, h=.16, pel=-70., cab=26., ly=-.36, ry=-.20, L=("tendida", .60, .62, .8, 0., 1), R=("tendida", .56, .50, .8, 0., 1))), (1.06, dict(f, cab=-4.)), (1.16, dict(f, h=.142, cab=12.)), (1.30, dict(f)), (e.dura, dict(f))]
class MorirDeRodillas(Morir):
    """cae de rodillas, se queda un momento meciéndose y se dobla sobre sí mismo"""
    dura = 3.4
    def claves(e, Es):
        b, j = e.b, 2. + Es.joroba; f = dict(e.TIRADO, cab_g=38.*b, tor_l=5.*b)
        return [(0., {}), (.10, dict(cab=-40., tor=j - 12., tiembla=.6, L=("busca", .34, -.70), R=("busca", .34, -.70))), (.34, dict(cab=-14., tor=j, h=.93, tiembla=.3)), (.70, dict(h=.60, y=-.18, lp=52., rp=52., tor=j + 6., cab=26., tiembla=0., L=("cuelga", .1), R=("cuelga", .1))), (.86, dict(h=.525, y=-.26, lp=70., rp=70., ly=.18, ry=.24, pel=8., tor=j + 14., cab=36.)),
                (1.02, dict(h=.545, cab=26.)), (1.55, dict(h=.525, tor=j + 4., tor_l=7.*b, cab=30., cab_l=10.*b)), (2.02, dict(tor=j + 10., tor_l=-4.*b, cab_l=-6.*b, cab=38., pel=14.)), (2.32, dict(h=.50, pel=52., tor=30., cab=6., L=("suelta", .32, -.70), R=("suelta", .30, -.74))), (2.50, dict(f)), (2.60, dict(h=.485, cab=-26.)), (2.72, dict(f)), (e.dura, dict(f))]

# =========================================================================== el común, el Corredor y el Guardia
class GolpearPuerta(Momento):
    """con todo el cuerpo y sin ritmo: palmas, pecho, frente, puño. No siente dolor"""
    dura = 4.6; base = dict(h=.965, y=-.05, tor=10., cab=10., ly=-.12, ry=.26, rp=16., rx=.02, L=("puerta", .20, 1.28, .02), R=("puerta", .24, 1.36, .02))
    def claves(e, Es):
        l = Es.ladeo
        return [(0., {}), (.30, dict(y=.10, tor=-6., cab=-8., L=("puerta", .26, 1.40, .30), R=("puerta", .22, 1.30, .28))), (.44, dict(y=-.16, tor=17., cab=14., tor_g=10., tiembla=.8, L=("puerta", .28, 1.44), R=("puerta", .28, 1.24))), (.62, dict(y=-.10, tor=12., tor_g=4., tiembla=.1)), (1.02, dict(y=-.02, cab=-22., tor=4.)), (1.13, dict(y=-.13, cab=30., tor=18., cab_l=0., tiembla=.7)), (1.32, dict(cab=6., cab_l=l, tiembla=.1, y=-.08, tor=12.)),
                (1.86, dict(tor_g=-26., y=.03, tor=2., cab=2., R=("puerta", .16, 1.62, .40))), (2.00, dict(tor_g=16., y=-.14, tor=17., tiembla=.7, R=("puerta", .04, 1.24))), (2.20, dict(tor_g=6., tor=12., tiembla=.1, R=("puerta", .14, 1.12))), (2.70, dict(y=.12, pel_g=20., tor_g=22., tor=0., cab=-6., L=("puerta", .34, 1.20, .30), R=("busca", .34, -.70))), (2.86, dict(y=-.20, pel_g=26., tor_g=30., tor=15., cab=12., tiembla=.9, L=("puerta", .30, 1.16, .06), R=("puerta", .16, 1.30, .10))),
                (3.10, dict(y=-.14, pel_g=14., tor_g=14., tiembla=.15)), (3.50, dict(pel_g=0., tor_g=0., cab_l=l + 10., cab=2., cab_g=26., y=-.07, tor=10., tiembla=0., R=("puerta", .22, 1.42, .02))), (4.10, dict(cab_g=30., cab=0.)), (4.36, dict(cab_g=0., cab_l=l)), (e.dura, dict(e.base))]
class Agazapado(Momento):
    """quieto en cuclillas, como esperan en grupo: mastica aire y voltea todo de golpe cuando algo suena"""
    dura = 5.2; base = dict(h=.415, y=.06, pel=22., tor=40., cab=-26., lx=.06, rx=.07, ly=-.12, ry=.10, lp=20., rp=34., lg=-26., rg=30., L=("suelo", .15, -.42), R=("suelo", .13, -.36))
    def claves(e, Es):
        l = Es.ladeo; b = dict(e.base, cab_l=l)
        return [(0., {}), (1.10, dict(h=.425, tor=37., cab_l=l + 6., x=.012)), (1.90, dict(h=.415, tor=41., x=-.012)), (2.04, dict(cab=-40., cab_g=40., cab_l=l - 14., tor=30., h=.45, L=("suelo", .17, -.46))), (2.80, dict(cab_g=43., tor=31.)), (2.92, dict(cab_g=16., cab=-36.)), (3.30, dict(cab_g=20.)), (3.44, dict(cab_g=-14., tiembla=.6)), (3.60, dict(cab_g=-8., tiembla=0.)), (4.40, dict(b, cab_g=0.)), (e.dura, dict(b, x=0.))]
class CaerYLevantarse(Momento):
    """se va de boca, se queda un segundo tirado y se vuelve a parar como si nada"""
    dura, entra, sale = 6.4, .30, .55
    def claves(e, Es):
        j = 2. + Es.joroba
        return [(0., {}), (.22, dict(ry=-.16, rz=.05, rp=10., y=-.05)), (.42, dict(ry=-.10, rz=.03, rp=30., tor=j + 22., cab=-16., y=-.14, h=.93, L=("busca", .40, -.50), R=("busca", .40, -.50))), (.72, dict(h=.56, y=-.26, pel=34., tor=34., cab=-20., ly=.20, ry=.10, lp=60., rp=56., L=("piso", .30, -.84), R=("piso", .28, -.88))), (.98, dict(e.BOCA_ABAJO)), (1.08, dict(h=.165, cab=-20.)), (1.20, dict(e.BOCA_ABAJO)),
                (2.05, dict(e.BOCA_ABAJO)), (2.13, dict(cab_g=20., cab=-30., tiembla=.9)), (2.28, dict(cab_g=-34., tiembla=.2)), (2.70, dict(cab_g=-10., cab=-34., tor=-16., L=("piso", .28, -.78), R=("piso", .32, -.70))), (3.25, dict(h=.36, pel=76., tor=-4., cab=-26., y=-.10, ly=.54, ry=.42, lp=72., rp=64., tiembla=.4)), (3.90, dict(h=.66, pel=78., tor=32., cab=30., y=-.05, ly=.10, ry=.22, lp=30., rp=36.)),
                (4.55, dict(h=.88, pel=40., tor=56., cab=46., cab_g=0., y=0., ly=-.05, ry=.12, lp=0., rp=8., L=("busca", .36, -.66), R=("busca", .34, -.70))), (5.30, dict(h=.955, pel=12., tor=j + 24., cab=36., rp=0., ry=.07, L=("cuelga", .3), R=("cuelga", .3))), (5.70, dict(pel=0., tor=j + 4., cab=-8., cab_l=-16., h=.98, tiembla=.4)), (e.dura, dict(e.DE_PIE, tor=j))]
class TreparReja(Momento):
    """una mano, un pie, la otra mano: se jala hacia arriba a tirones y nunca voltea para abajo"""
    dura = 1.5; base = dict(h=1.22, y=.04, tor=6., cab=-34., lx=.03, rx=.03, ly=-.20, ry=-.20, lp=26., rp=26., tiembla=.25)
    ALTA, BAJA = 1.98, 1.58
    def claves(e, Es):
        A, B = e.ALTA, e.BAJA; P = lambda z, lejos=0.: ("puerta", .20, z, lejos, -.44)
        a = dict(x=.045, pel_l=-5., tor_l=6., tor_g=-8., cab_g=8., lz=.36, rz=.70, h=1.20, L=P(A), R=P(B)); m = dict(x=0., h=1.26, pel_l=0., tor_l=0., tor_g=0., cab_g=0.); b = dict(x=-.045, pel_l=5., tor_l=-6., tor_g=8., cab_g=-8., lz=.70, rz=.36, h=1.20, L=P(B), R=P(A))
        return [(0., dict(a)), (.36, dict(m, lz=.60, ly=-.10, rz=.56, ry=-.20, L=P((A + B)/2), R=P((A + B)/2, .16), tiembla=.6)), (.62, dict(b, ly=-.20)), (.75, dict(b)), (1.11, dict(m, rz=.60, ry=-.10, lz=.56, L=P((A + B)/2, .16), R=P((A + B)/2), tiembla=.6)), (1.37, dict(a, ry=-.20)), (e.dura, dict(a, tiembla=.25))]
class Desorientado(Momento):
    """sin el Alfa no sabe a dónde ir: cabecea, se tambalea y se pega en la cabeza"""
    dura = 4.4; base = dict(h=.955, tor=16., cab=8.)
    def claves(e, Es):
        return [(0., {}), (.16, dict(cab_g=46., cab_l=12., tor_g=10., x=.02)), (.42, dict(cab_g=40.)), (.54, dict(cab_g=-42., cab_l=-14., tor_g=-14., x=-.03, tiembla=.5)), (.86, dict(cab_g=-30., cab=20., tiembla=.1)), (1.20, dict(cab=-20., cab_g=8., cab_l=10., tor=4., x=.05, pel_l=4., rx=.04, L=("busca",), R=("busca",))), (1.46, dict(tor=24., cab=26., cab_g=0., x=.02, pel_l=0., L=("cabeza",), R=("cabeza",))), (1.70, dict(cab=6., tor=14., R=("empuja", .30, -.20, .30))), (1.80, dict(cab=28., tor=24., tiembla=.8, R=("cabeza",))),
                (2.02, dict(cab=4., tor=14., tiembla=.2, R=("empuja", .30, -.20, .30))), (2.12, dict(cab=30., tor=25., tiembla=.8, R=("cabeza",))), (2.60, dict(cab=16., cab_l=-12., tiembla=.2, x=-.05, pel_l=-4., rx=0.)), (3.00, dict(cab=-26., cab_l=8., tor=0., tiembla=1., x=0., pel_l=0., L=("abre", -.56), R=("abre", -.50))), (3.40, dict(cab=-30., cab_g=16., tiembla=.7)), (3.80, dict(cab=12., cab_g=-10., tor=20., tiembla=.2, L=("cuelga", .3), R=("cuelga", .3))), (e.dura, dict(e.base, cab_g=0., cab_l=0., tor_g=0., x=0., tiembla=0.))]
class SubirEscalones(Momento):
    """sube con la buena, arrastra la rota y descansa el hombro en el barandal. Ochenta y cuatro veces"""
    dura = 2.6; base = dict(h=.90, tor=26., cab=-16., y=-.04, ly=-.27, lz=.17, ry=.12, rz=0., rp=6., L=("mano", .44, -.34, .98, (-.1, -.9, -.2), (0., -.1, -1.), (.7, .6, -.3)))
    def claves(e, Es):
        return [(0., {}), (.55, dict(h=.945, tor=34., cab=-22., x=.045, y=-.10, tor_l=5., pel_l=-5., ly=-.13, lz=.085, ry=.22, rz=.0, rp=30.)), (.95, dict(h=.965, x=.055, tor=30., y=-.07, ly=-.02, lz=0., ry=.24, rz=.06, rp=36., tor_l=9., pel_l=-9., tiembla=.35)), (1.30, dict(ry=.08, rz=.05, rp=14., tor=24., cab=-12., tiembla=.1)), (1.50, dict(ry=.06, rz=0., rp=0., h=.95, x=.01, tor_l=0., pel_l=0.)), (1.85, dict(x=-.035, h=.93, ly=-.10, lz=.13, lp=-6., tor=22., tor_l=-5., pel_l=4., tiembla=.3)), (2.15, dict(ly=-.27, lz=.20, lp=-4., ry=.09, tiembla=.1)), (e.dura, dict(e.base, lp=0., tor_l=0., pel_l=0., x=0., tiembla=0.))]

# =========================================================================== los humanos
class AguantarPuerta(Momento):
    """Iván: el hombro contra la puerta y los pies clavados; del otro lado empujan y él no la suelta"""
    dura = 3.4; base = dict(h=.890, x=.03, y=-.02, pel_g=46., tor_g=22., pel_l=-13., tor_l=-6., tor=8., cab=12., cab_l=-4., ry=-.10, rg=52., ly=.34, lx=.06, lg=48., lp=20., tiembla=.30, resp=1.6, L=("puerta", .20, 1.16, .02, -.46), R=("puerta", .13, 1.06, .03, -.46))
    def claves(e, Es): return [(0., {}), (.48, dict(tiembla=.45)), (.58, dict(y=.055, tor_l=2., pel_l=-6., h=.905, cab_l=8., cab=0., tiembla=1.1)), (.78, dict(y=-.03, tor_l=-8., pel_l=-15., h=.875, cab=18., cab_l=-6., tiembla=.7)), (1.20, dict(tiembla=.35, h=.885)), (1.62, dict(y=-.02, cab_g=-34., cab=2.)), (1.92, dict(y=.03, tor_l=-1., pel_l=-9., tiembla=1.)), (2.04, dict(y=-.03, tor_l=-7., pel_l=-14., cab_g=-10.)), (2.16, dict(y=.05, tor_l=2., pel_l=-6., h=.905, cab_l=8., tiembla=1.1)), (2.40, dict(y=-.035, tor_l=-9., pel_l=-15., h=.872, cab=20., cab_g=0., cab_l=-6., tiembla=.7)), (e.dura, dict(e.base))]
class EnLaEsquina(Momento):
    """Fernanda: sentada, abrazada a sus piernas y con la cara entre las rodillas. Levanta la vista, y no"""
    dura = 6.; base = dict(h=.122, y=.10, pel=-4., tor=48., cab=40., lx=-.035, rx=-.035, ly=-.30, ry=-.30, lg=2., rg=-2., kx=.04, kz=1., tiembla=.10, L=("abraza",), R=("abraza",))
    def claves(e, Es): return [(0., {}), (.35, dict(tor=52., cab=43.)), (.62, dict(tor=46.)), (.86, dict(tor=51., tiembla=.35)), (1.20, dict(tor=46., tiembla=.10)), (2.30, dict(tor=49., cab=42.)), (2.95, dict(tor=33., cab=-22., cab_g=10., tiembla=.15)), (3.60, dict(cab=-25., cab_g=-14.)), (3.95, dict(cab_g=-20., tiembla=.3)), (4.40, dict(tor=50., cab=42., cab_g=0., tiembla=.45)), (5.10, dict(tor=47., tiembla=.2)), (e.dura, dict(e.base))]
class ConFiebre(Momento):
    """Iván: sentado contra la pared, con las muñecas amarradas sobre las rodillas; tirita y se le va la cabeza"""
    dura = 5.6; base = dict(h=.122, y=.14, pel=-12., tor=20., cab=14., lx=.01, rx=.02, ly=-.33, ry=-.25, lg=-8., rg=10., kx=.18, kz=1., tiembla=.35, resp=2.2, L=("amarradas",), R=("amarradas",))
    def claves(e, Es): return [(0., {}), (.80, dict(cab=22., cab_l=6., tiembla=.55)), (1.50, dict(cab=30., cab_l=10., tor=22., tiembla=.25)), (2.05, dict(cab=33., cab_l=12.)), (2.25, dict(cab=-6., cab_l=0., tor=12., tiembla=.7)), (2.90, dict(cab=-20., cab_g=10., tor=8., tiembla=.3)), (3.90, dict(cab=-22., cab_g=-8., tor=10., tiembla=.45)), (4.70, dict(cab=6., cab_g=0., tor=17., tiembla=.6)), (e.dura, dict(e.base))]
class Cansada(Momento):
    """Vale después de los cien metros: manos en las rodillas, los hombros por delante y el aire que no alcanza"""
    dura = 3.2; base = dict(h=.915, y=.07, pel=34., tor=26., cab=-4., lx=.05, rx=.05, ly=-.07, ry=.05, lg=-14., rg=16., L=("rodilla", .09), R=("rodilla", .09))
    def claves(e, Es): return [(0., {}), (.40, dict(tor=21., cab=-12., h=.922)), (.80, dict(tor=28., cab=2., h=.910)), (1.20, dict(tor=21., cab=-10., h=.922)), (1.60, dict(tor=28., cab=10., h=.910)), (2.00, dict(tor=22., cab=16., h=.920)), (2.40, dict(tor=28., cab=18., h=.910)), (2.80, dict(tor=21., cab=4., h=.920)), (e.dura, dict(e.base))]
class SaltarBanca(Momento):
    """parkour de explanada: dos pasos, la mano en la banca y las piernas pasan de lado"""
    dura, entra, sale = 1.7, .12, .35
    def claves(e, Es):
        return [(0., {}), (.18, dict(ry=-.24, rz=.10, rp=8., tor=16., y=-.05, L=("frente", -.30), R=("busca", .30, -.60))), (.34, dict(ry=-.16, rz=0., rp=0., h=.90, tor=22., ly=.16, lz=.05, lp=34., y=-.06)), (.50, dict(h=.80, tor=30., pel=10., cab=-24., ly=-.02, lz=.0, lp=10., ry=.02, rp=20., L=("busca", .30, -.62), R=("busca", .30, -.62))), (.66, dict(h=1.06, tor=26., pel=14., cab=-22., y=-.08, ly=.12, lz=.12, lp=54., ry=.16, rz=.16, rp=58., L=("mano", .30, -.42, .74, (.2, -.6, -.6), (0., -.1, -1.), (.9, .5, 0.)), R=("frente", .05))),
                (.84, dict(h=1.34, x=.05, tor=34., pel=20., pel_l=-24., tor_l=16., cab=-20., cab_l=6., ly=-.08, lz=.86, lx=-.10, lp=20., ry=.06, rz=.92, rx=.16, rp=24., L=("mano", .24, -.34, .76, (.2, -.6, -.6), (0., -.1, -1.), (.9, .5, 0.)), R=("abre", -.20))), (1.00, dict(h=1.22, x=.02, tor=20., pel=4., pel_l=-6., tor_l=4., ly=-.22, lz=.42, lx=0., lp=-6., ry=.06, rz=.50, rx=.02, rp=20., L=("abre", -.20), R=("abre", -.30))),
                (1.14, dict(h=.98, x=0., pel_l=0., tor_l=0., cab_l=0., ly=-.20, lz=0., lp=0., ry=.10, rz=.14, rp=26., tor=14.)), (1.26, dict(h=.76, tor=32., pel=14., cab=-26., ry=.14, rz=0., rp=22., L=("busca", .40, -.62), R=("busca", .40, -.62))), (1.46, dict(h=.92, tor=14., pel=4., cab=-8., rp=6.)), (e.dura, dict(e.DE_PIE))]
class Recargar(Momento):
    """la ballesta contra la panza, jala la cuerda hasta el seguro, saca un lápiz del estuche y lo acuesta en el riel"""
    dura, entra, sale = 3.4, .30, .35
    def claves(e, Es):
        P = Es.persona; A = P.puño("R", 1.); g = A.to_3x3(); en = lambda y, z: ("sobre", "RightHand", tuple(A @ Vector((0., y, z))), tuple(g @ Vector((-.70, -.42, .50))), tuple(g @ Vector((-.35, -.90, -.10))), (.9, .3, -.4)); arma = ("mano", .085, -.185, 1.06, (.26, -.90, .10), (-.94, -.24, -.12), (.70, 1., -.35)); est = ("cadera",)
        return [(0., dict(R=arma)), (.45, dict(R=arma, cab=26., cab_g=10., tor=12., tor_g=-20., L=en(.066, .30))), (.62, dict(L=en(.046, .29))), (1.00, dict(tor=2., tor_g=-6., cab=24., cab_g=0., tiembla=.35, L=en(.050, .13))), (1.12, dict(tiembla=0., tor=8.)), (1.55, dict(L=est, cab=20., cab_g=24., tor_g=2.)), (1.80, dict(L=est)), (2.25, dict(L=en(.085, .20), cab=26., cab_g=-6., tor_g=-10.)), (2.42, dict(L=en(.062, .20))), (2.62, dict(L=en(.062, .24))), (e.dura, dict(L=("cuelga",), cab=0., cab_g=0., tor_g=0., tor=2.))]
class DeRodillas(Momento):
    """Sofía atiende en el piso: el botiquín a un lado; con la otra mano revisa, aprieta la venda y cuenta el pulso mirando el reloj"""
    dura = 5.2
    def __call__(e, Es, rig):
        e.k = getattr(Es.persona, "lado_botiquin", "L"); e.m = "R" if e.k == "L" else "L"; q = e.toca(.02, -.52, .30)
        e.base = {**dict(h=.525, y=-.02, pel=6., tor=34., cab=26., lx=.06, ly=-.36, ry=.26, rp=70., rx=.03, rg=8.), e.k: ("mano", .40, -.16, .35, (0., -.08, -1.), (-1., 0., 0.), (.6, 1., .1)), **q}; return super().__call__(Es, rig)
    def toca(e, x, y, z): return {e.m: ("mano", x, y, z, (.15, -.70, -.60), (.2, -.2, -1.), (.7, .4, -.5))}
    def claves(e, Es):
        q = e.toca; return [(0., {}), (.55, dict(tor=38., **q(-.05, -.56, .26))), (.95, dict(tor_g=6., **q(.06, -.50, .27))), (1.35, dict(tor=39., tor_g=0., **q(-.04, -.57, .25))), (1.75, q(.05, -.50, .28)), (2.20, dict(tor=37., cab=28., **q(.0, -.55, .25))), (2.80, dict(tor=30., cab=4., cab_g=-10., **q(.0, -.54, .26))), (3.50, dict(cab=2., cab_g=-14.)), (4.00, dict(tor=36., cab=27., cab_g=0.)), (4.55, q(.03, -.53, .29)), (e.dura, dict(e.base))]
class RespirarContando(Momento):
    """Josh: adentro contando cuatro, afuera contando cuatro. mano = ¿trae la izquierda libre para llevársela al pecho?"""
    dura = 8.
    def __init__(e, mano=True): e.base = dict(tor=5., cab=16., resp=0., **(dict(L=("vientre", .13, .0)) if mano else {}))
    def claves(e, Es): return [(0., {}), (1.6, dict(tor=0., cab=8.)), (3.2, dict(tor=-6., cab=-4., h=.992)), (4.0, dict(tor=-7., cab=-6., h=.993)), (4.5, dict(tor=-5., cab=-4.)), (6.4, dict(tor=4., cab=12., h=.984)), (7.4, dict(tor=6., cab=17.)), (e.dura, dict(e.base))]
class Contar(Momento):
    """Josh cuenta con la mirada y se lleva la cuenta con golpecitos en la pierna"""
    dura = 4.2; base = dict(cab=4.)
    def claves(e, Es):
        c = [(0., {})]
        for i, (g, a) in enumerate(((-38., 8.), (-20., 5.), (-6., 9.), (14., 4.), (33., 7.))): t = .30 + i*.56; c += [(t, dict(cab_g=g, tor_g=g*.18, cab=a - 3.)), (t + .16, dict(cab=a + 6., L=("cuelga", .55))), (t + .30, dict(cab=a, L=("cuelga",)))]
        return c + [(3.70, dict(cab_g=0., tor_g=0., cab=14.)), (e.dura, dict(e.base))]
class Agitado(Momento):
    """Mateo después de pelear: el pecho sube y baja, los hombros caídos y los puños sin soltar"""
    dura = 2.6; base = dict(h=.965, tor=16., pel=4., cab=8., ry=.12, lx=.03, rx=.03, L=("cuelga", .35), R=("cuelga", .35))
    def claves(e, Es): return [(0., {}), (.42, dict(tor=8., cab=-4., h=.975)), (.86, dict(tor=17., cab=8., h=.962)), (1.28, dict(tor=8., cab=-6., cab_g=8., h=.975)), (1.74, dict(tor=18., cab=10., cab_g=4., h=.960)), (2.16, dict(tor=8., cab=-2., cab_g=-6., h=.975)), (e.dura, dict(e.base))]
class AcomodarseLentes(Momento):
    """Camila: se le empañan, se los sube con un dedo y mira de reojo la puerta"""
    dura, entra, sale = 2.8, .25, .35
    def claves(e, Es): return [(0., {}), (.50, dict(cab=14., R=("cara", .02))), (.72, dict(cab=5., R=("cara", -.012))), (1.10, dict(cab=6., R=("cara", -.012))), (1.55, dict(cab=2., cab_g=-34., tor_g=-8., R=("vientre", .10))), (2.20, dict(cab_g=-37.)), (e.dura, dict(e.DE_PIE))]
class Pizarron(Momento):
    """el profesor Ortega escribe una ecuación, da un paso atrás y voltea al grupo"""
    dura = 6.4; base = dict(tor=0., cab=-4., R=("escribe", -.10, .30))
    def claves(e, Es):
        c = [(0., {})]
        for i in range(9): c.append((.22 + i*.22, dict(R=("escribe", -.10 + .040*i, .30 + (.050 if i % 2 else -.035)), cab_g=-3. + 1.2*i, tor_g=-2. + i)))
        for i in range(6): c.append((2.42 + i*.20, dict(R=("escribe", -.02 + .045*i, .10 + (.040 if i % 2 else -.030)), cab=4., cab_g=1.2*i, tor_g=i - 1.)))
        return c + [(3.80, dict(tor_g=-34., pel_g=-16., cab=2., cab_g=-34., y=.05, R=("vientre", .08), L=("ofrece", .30, -.34))), (4.20, dict(cab=-3., L=("ofrece", .36, -.26))), (4.60, dict(cab=5., L=("ofrece", .28, -.36))), (5.00, dict(cab=-2., cab_g=-26., L=("ofrece", .36, -.26))), (5.50, dict(cab=3., L=("cuelga",))), (e.dura, dict(e.base, tor_g=0., pel_g=0., cab_g=0., y=0.))]
class TaparseElHombro(Momento):
    """Saúl: se tapa el arañazo, revisa que nadie haya visto y se acomoda la capucha"""
    dura, entra, sale = 4.2, .30, .40
    def claves(e, Es): return [(0., {}), (.55, dict(cab=14., cab_g=24., tor=12., R=("hombro", "L"))), (1.20, dict(cab=20., cab_g=34., tiembla=.3)), (1.60, dict(cab=2., cab_g=-36., tor=8., tiembla=.1)), (2.20, dict(cab_g=-40.)), (2.60, dict(cab_g=30., cab=6.)), (3.05, dict(cab_g=0., cab=16., R=("cabeza",), L=("cabeza",))), (3.40, dict(cab=20., R=("cabeza",), L=("cabeza",))), (e.dura, dict(e.DE_PIE, tor=2. + Es.joroba))]
class ProbarLlaves(Momento):
    """Elena: una llave, otra, otra. Le tiemblan las manos y ninguna entra"""
    dura = 5.4; base = dict(h=.945, y=-.03, tor=20., pel=4., cab=24., ly=-.12, ry=.16, tiembla=.10, resp=2., L=("mano", .10, -.44, 1.02, (-.20, -.90, .10), (-.80, -.10, -.50), (.8, .4, -.7)), R=("mano", .035, -.40, 1.00, (.10, -.95, -.10), (.95, -.05, -.20), (.8, .6, -.6)))
    def claves(e, Es):
        R_ = lambda y, z, x=.035: ("mano", x, y, z, (.10, -.95, -.10), (.95, -.05, -.20), (.8, .6, -.6))
        return [(0., {}), (.22, dict(R=R_(-.46, 1.0))), (.34, dict(R=R_(-.43, 1.01), tiembla=.30)), (.48, dict(R=R_(-.465, .99))), (.80, dict(R=R_(-.46, 1.), tiembla=.16)), (1.10, dict(R=R_(-.30, 1.04, .06), cab=30., tiembla=.10)), (1.55, dict(R=R_(-.29, 1.06, .05), cab=32., tiembla=.35)), (1.95, dict(R=R_(-.46, 1.0), cab=24., tiembla=.14)), (2.10, dict(R=R_(-.43, 1.01), tiembla=.32)), (2.26, dict(R=R_(-.465, .99))), (2.60, dict(R=R_(-.46, 1.), tiembla=.10)), (2.78, dict(cab=4., cab_g=-46., tor_g=-14., tor=14.)), (3.30, dict(cab_g=-50.)), (3.52, dict(cab=26., cab_g=0., tor_g=0., tor=21., R=R_(-.30, 1.05, .06), tiembla=.4)), (3.95, dict(cab=31.)), (4.35, dict(R=R_(-.46, 1.0), cab=24., tiembla=.2)), (4.50, dict(R=R_(-.435, 1.01), tiembla=.35)), (4.66, dict(R=R_(-.465, .99))), (5.0, dict(R=R_(-.46, 1.), tiembla=.12)), (e.dura, dict(e.base))]
    def __call__(e, Es, rig):
        fn, n = super().__call__(Es, rig); S = {"PropArma": 0., "PropBoquilla": 0., "PropValvula": 0., "PropManguera": 0., "PropPluma": 0., "PropLista": 0., "PropPiso": 1., "PropLlaves": 1., "PropCinto": 0.}
        def f(u): p = fn(u); p["escala"] = {**p.get("escala", {}), **S}; return p
        return f, n
class EstrujarGorra(Momento):
    """Mauricio espera: aprieta la gorra con las dos manos y voltea a la puerta cada vez que suena"""
    dura = 4.8; base = dict(tor=5., cab=18., ry=.09, L=("vientre", .055, .10), R=("vientre", .035, .085))
    def claves(e, Es):
        a, b = dict(L=("vientre", .070, .115), R=("vientre", .020, .080)), dict(L=("vientre", .045, .085), R=("vientre", .050, .105)); return [(0., {}), (.40, a), (.80, b), (1.20, dict(cab=21., **a)), (1.60, dict(b, tor=7.)), (1.85, dict(cab=0., cab_g=-34., tor_g=-6., tiembla=.10)), (2.60, dict(cab=-2., cab_g=-38.)), (2.95, dict(cab_g=-20., cab=8.)), (3.40, dict(cab=19., cab_g=0., tor_g=0., tiembla=0., **a)), (3.85, b), (4.30, a), (e.dura, dict(e.base))]
class HablarRapido(Momento):
    """Mauricio cuenta de su hermana sin que se lo pregunten: las manos no se le están quietas"""
    dura = 4.4; base = dict(tor=6., cab=2., L=("ofrece", .20, -.42), R=("vientre", .10, .06))
    def claves(e, Es): return [(0., {}), (.24, dict(cab=6., L=("ofrece", .30, -.32))), (.50, dict(cab=-1., tor=9., L=("ofrece", .16, -.44))), (.76, dict(cab=6., cab_g=10., L=("ofrece", .34, -.30))), (1.02, dict(cab=0., L=("ofrece", .20, -.42))), (1.34, dict(cab=5., cab_g=-8., tor=5., L=("empuja", .10, -.60, -.38))), (1.60, dict(cab=10., L=("empuja", .12, -.62, -.50))), (2.00, dict(cab=22., cab_g=0., tor=12., L=("vientre", .10, .05))), (2.60, dict(cab=26., tor=13., tiembla=.25)), (3.10, dict(cab=4., cab_g=-6., tor=6., tiembla=.05, L=("ofrece", .24, -.38))), (3.40, dict(cab=-2., L=("ofrece", .34, -.30))), (3.70, dict(cab=5., L=("ofrece", .18, -.44))), (4.0, dict(cab=-1., cab_g=4., L=("ofrece", .30, -.34))), (e.dura, dict(e.base, cab_g=0., tiembla=0.))]
