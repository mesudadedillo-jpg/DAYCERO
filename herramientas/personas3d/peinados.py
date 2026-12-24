"""Biblioteca de peinados. Cada uno hereda de Peinado y solo dice en qué se distingue; el color, el largo y el volumen se cambian al crearlo:

    TaperOndas(color=(.20, .13, .09), volumen=1.1)
    LargoOndulado(color=CASTAÑO, punta=(.80, .62, .40))      # dos tonos

Todos son mechones grandes y macizos (mechones.py): la forma sale de medir las fotos, no de pintar pelo por pelo.
En los cortes de hombre, `frente`, `lado`, `der` y `atras` son el grueso del cabello (mm) a cada altura sobre los ojos (mm), medido en la silueta de la foto.

Peinado
 ├─ Corto        TaperOndas (LadoMechon), HighFade, LowTaper, SkinFadeRaya, QuiffTexturizado, FlecoLadeado, Mullet, Militar…
 ├─ Suelto       LargoOndulado, LargoLacio, BobOndulado, MelenaOndulada, MelenaLacia (BobFleco, BobLado), BobCortina, Cortinas, TapaCara, Rizado
 ├─ Recogido     Semirrecogido, ColaLacia, ColaChina
 └─ Facial       Bigote, Barba"""
import numpy as np
from scipy.ndimage import gaussian_filter1d
from scipy.spatial import cKDTree
from cabello import Peinado, Capa, uni, s01, mezcla, remolino, rumbo, ondita

NEGRO, NEGRO_AZUL, CASTAÑO_OSCURO, CASTAÑO, COBRIZO, ROJO, CANAS = (.128, .121, .122), (.115, .118, .138), (.225, .160, .128), (.36, .235, .160), (.52, .30, .145), (.36, .115, .080), (.62, .61, .60)
G = np.degrees
def mezcla1(a, b, t): return a + (b - a)*t
def banda(x, a, b, s=.010): return s01(x, a - s, a + s)*(1 - s01(x, b - s, b + s))
def V3(q, x, y, z): return np.stack([np.zeros(len(q)) + x, np.zeros(len(q)) + y, np.zeros(len(q)) + z], 1)

# =========================================================================== hombre
class Corto(Peinado):
    """base de los cortes de hombre: arriba mechones encimados, a los lados el cabello se adelgaza hasta volverse degradado pintado"""
    color, linea = NEGRO, "cuadrada"
    corona = (.008, .060, .080)
    frente = ([60, 66, 74, 84, 108], [9, 18, 26, 29, 30])
    lado, der = ([16, 28, 40, 50, 60, 70, 80, 108], [.8, 5, 11, 15, 21, 26, 28, 30]), None       # lado = su izquierda; der = su derecha si es distinta
    atras = ([-28, -12, 4, 20, 40, 60, 80, 108], [.6, 1.5, 4, 9, 16, 21, 24, 30])
    cero = ([0, 45, 68, 82, 98, 112, 130, 150, 180], [-60, -60, -8, 4, 10, 2, -14, -28, -36])      # de ahí para abajo ya es piel (grados, mm)
    wm, wM, kL, L0 = .0085, .0200, 2.7, .019                               # ancho mínimo y máximo del mechón; largo = L0 + kL·grueso
    casco_por, vuela = .82, .004                                           # vuela = cuánto puede pasar el cabello de la línea de la frente
    K = dict(arranca=.55, nace=.7, sale=.50, tramos=8, forma=(.45, .85, 1., .96, .74, 0.), grueso=.25)
    def _t(s, tab, al): return np.interp(al*1000, *tab)
    def grosor(s, q, az, al):
        a = np.abs(az); wf, wb = 1 - s01(a, .55, 1.12), s01(a, 1.80, 2.75); D = s.der or s.lado; L = np.where(az > 0, s._t(s.lado, al), s._t(D, al)); m = s01(q[:, 0], -.03, .03); arr = s01(al, .085, .106); L = L*(1 - arr) + arr*(s._t(s.lado, al)*m + s._t(D, al)*(1 - m)); return (wf*s._t(s.frente, al) + wb*s._t(s.atras, al) + (1 - wf - wb)*L)*.001*s01(al - s.borde(az), -.003, .001)
    def borde(s, az):
        g = G(np.abs(az)); b = np.where(az > 0, s.lado[0][0], (s.der or s.lado)[0][0])*.001; t = s01(g, 108, 165); b = b*(1 - t) + s.atras[0][0]*.001*t; return np.where(g < 60, s.nace(az), np.maximum(s.nace(az), b))
    @property
    def tope(s): return lambda az: s.borde(az) - np.where(np.abs(az) > .95, .0015, s.vuela)
    def cuero(s, az, al, ruido=0., q=None):
        a = s01(al - s.nace(az) + ruido*.0018, -.0012, .0022); g = G(np.abs(az)); c = np.interp(g, *s.cero)*.001; l = s.borde(az) + .006; l = np.where(g < 60, c + .002, np.maximum(l, c + .004)); return a*np.clip((al - c)/np.maximum(l - c, .002), 0, 1)**1.1
    def an(s, por=1.): return lambda q, az, al: np.clip(s.grosor(q, az, al)*.80 + .0050, s.wm, s.wM)*por
    def la(s, por=1., fr=.0): return lambda q, az, al: (s.L0 + s.kL*np.minimum(s.grosor(q, az, al), .026))*por + fr*s01(-q[:, 1], .02, .08)
    def g(s, por=1., mas=0.): return lambda q, az, al, f: s.grosor(q, az, al)*por + mas
    def z(s, mas=0., tmin=.0018): return lambda az, al, q: (al > s.borde(az) + mas)*(s.grosor(q, az, al) > tmin)*1.
    def tejas(s, pe, largo=1., fr=0., onda=(.0044, .070, .06), sw=.58, sl=.32, **kw): return Capa(**{**s.K, **dict(n=420, teja=(sw, sl), zona=s.z(), peina=pe, ancho=s.an(), largo=s.la(largo, fr), alto=s.g(.94), parejo=.10, onda=onda, despeina=.008), **kw})
    def sueltos(s, pe, n=50, largo=1.1, fr=0., onda=(.0050, .064, .12), **kw): return Capa(**{**s.K, **dict(n=n, teja=(2.2, .9), zona=s.z(0, .008), peina=pe, ancho=s.an(.66), largo=s.la(largo, fr), alto=s.g(1., .002), parejo=.16, onda=onda, despeina=.015, punta=.003, tuerce=2, grueso=.32), **kw})
    def centro(s, n=10, largo=.046, ancho=.0165, giro=1.5):
        """remolino: mechones anchos que arrancan casi del mismo punto y se enciman en espiral"""
        c = np.array(s.corona); return Capa(**{**s.K, **dict(n=n, zona=lambda az, al, q: (np.linalg.norm(q - c, axis=1) < .0105)*1., largo=largo, ancho=ancho, peina=remolino(s.corona, giro), alto=s.g(1., .001), parejo=.10, arranca=.95, forma=(.85, 1., 1., .92, .62, 0.))})
    def no_baja(s, v, q, az, al):
        """junto a la línea de la frente el cabello se levanta en vez de caerse sobre la piel"""
        t = 1 - s01(al - s.nace(az), .002, .016); return mezcla(v, uni(v*np.array([1., .15, .15]) + np.array([0, .25, .85])), t*(np.abs(az) < 1.25))
class TaperOndas(Corto):
    """degradado medio; arriba todo peinado hacia su izquierda en ondas y un mechoncito suelto en la frente"""
    nombre = "Taper con ondas"; lado = ([16, 28, 40, 50, 60, 70, 80, 108], [.8, 5, 11, 15, 21, 26, 28, 30]); der = ([14, 25, 32, 40, 50, 60, 70, 80, 108], [.8, 4, 8, 13, 20, 26, 30, 31, 30])
    def peina(s):
        c = remolino(s.corona, .9)
        def f(q, n, az, al): fr = s01(-q[:, 1], -.055, .020); de = s01(q[:, 0], .030, .072); return s.no_baja(mezcla(c(q, n, az, al), uni(V3(q, 1. - .75*de, -.50 + .55*s01(q[:, 0], -.03, .05), .45*s01(-q[:, 0], -.02, .05) - 1.3*de)), fr*.95), q, az, al)
        return f
    def mechon(s): return Capa(**{**s.K, **dict(n=1, hijos=2, libre=True, zona=lambda az, al, q: banda(q[:, 0], -.030, -.016, .003)*(al < .068)*(np.abs(az) < 1), largo=.066, parejo=.05, ancho=.0056, grueso=.42, peina=rumbo(.12, -.5, -1), alto=.012, arranca=.2, nace=1., gravedad=.4, onda=(.005, .07, .1), radio=.0052, cierra=.45, forma=(.6, 1., .9, .7, .4, 0))})
    def capas(s): pe = s.peina(); return [s.tejas(pe, 1., .018, (.0058, .090, .05)), s.centro(), s.sueltos(pe, 46, 1.05, .018, (.0060, .080, .10)), s.mechon()]
class LadoMechon(TaperOndas):
    """más volumen y varios mechones gruesos que caen sobre la frente del lado derecho"""
    nombre = "De lado con mechón"; frente = ([60, 66, 74, 84, 108], [10, 21, 29, 32, 32]); lado = ([12, 20, 30, 40, 50, 60, 72, 90, 108], [.8, 5, 9, 13, 17, 23, 26, 29, 32]); der = ([12, 20, 30, 40, 50, 60, 72, 108], [.8, 5, 10, 16, 24, 29, 32, 32])
    def mechon(s): return Capa(**{**s.K, **dict(n=5, hijos=1, libre=True, zona=lambda az, al, q: banda(q[:, 0], -.046, -.012, .002)*(al < .076)*(al > .061)*(np.abs(az) < 1), largo=.080, parejo=.24, ancho=.0088, grueso=.36, peina=lambda q, n, az, al: V3(q, -.38 + 1.25*s01(-q[:, 1], .094, .116), -.8, .10 - 1.1*s01(-q[:, 1], .092, .112)), alto=.017, arranca=.7, nace=1., sale=.25, gravedad=.5, onda=(.0065, .085, .12), despeina=.02, tuerce=4, tramos=10, forma=(.35, .9, 1., .8, .5, 0))})
class HighFade(Corto):
    """degradado alto; todo lo de arriba cepillado hacia arriba y un poco hacia su izquierda"""
    nombre = "High fade"; frente = ([60, 66, 74, 84, 108], [6, 12, 17, 19, 18]); lado = ([44, 54, 60, 66, 72, 90, 108], [.8, 2, 4, 7, 11, 14, 17]); atras = ([18, 28, 40, 52, 66, 80, 108], [.8, 2, 5, 9, 13, 15, 17])
    cero = ([0, 45, 68, 82, 98, 112, 130, 150, 180], [-60, -60, 6, 16, 22, 18, 6, -6, -12]); kL = 3.1
    def capas(s):
        def pe(q, n, az, al): at = s01(q[:, 1], -.02, .05); return mezcla(V3(q, .50 + q[:, 0]*5, .42, .95), V3(q, .25 + q[:, 0]*8, .85, .20 - .9*s01(q[:, 1], .05, .09)), at)
        return [s.tejas(pe, onda=(.0042, .062, .07)), s.sueltos(pe, 60, 1.1, 0., (.0045, .056, .15), punta=.004, tuerce=4)]
class LowTaper(Corto):
    """solo se degrada junto a la oreja y en la nuca; textura despeinada con puntas"""
    nombre, linea = "Low taper", "natural_h"; frente = ([60, 66, 74, 84, 108], [7, 13, 18, 19, 18]); lado = ([20, 30, 42, 55, 65, 80, 95, 108], [.8, 3, 5, 7, 10, 12, 14, 18]); atras = ([-30, -18, 0, 20, 40, 60, 80, 108], [.8, 3, 6, 9, 12, 15, 17, 18])
    cero = ([0, 45, 68, 82, 98, 112, 130, 150, 180], [-60, -60, -10, 4, 10, -6, -26, -40, -46]); kL, vuela = 3.0, .006
    def capas(s):
        c = remolino(s.corona, .8)
        def pe(q, n, az, al): la = s01(np.abs(q[:, 0]), .045, .075); v = mezcla(V3(q, .75, -.62, .55 - .4*s01(q[:, 0], 0, .05)), V3(q, q[:, 0]*3, -.30, -1.), la); return s.no_baja(mezcla(c(q, n, az, al), uni(v), s01(-q[:, 1], -.02, .05)), q, az, al)
        return [s.tejas(pe, onda=(.0040, .058, .16), tuerce=3), s.centro(8, .038, .014), s.sueltos(pe, 90, 1.05, 0., (.0042, .050, .3), punta=.005, tuerce=8, teja=(1.7, .8))]
class SkinFadeRaya(Corto):
    """arriba corto con textura, degradado a piel y línea rasurada del lado izquierdo"""
    nombre, corona = "Skin fade con línea", (-.006, .055, .084); frente = ([60, 66, 74, 84, 108], [6, 10, 13, 15, 16]); lado = ([28, 40, 50, 60, 70, 90, 108], [.7, 2.4, 4, 7, 10, 11, 15]); atras = ([-4, 8, 24, 40, 56, 72, 108], [.7, 2, 4, 6, 9, 12, 15])
    cero = ([0, 45, 68, 82, 98, 112, 130, 150, 180], [-60, -60, 0, 10, 16, 8, -8, -20, -28]); wm, wM, kL, L0 = .0100, .0158, 2.2, .018
    raya = dict(x=.050, y=(-.115, .020), ancho=.0017)                      # en su lado izquierdo, de la frente hacia atrás
    def en_raya(s, q): return s.raya["x"] + .30*np.minimum(q[:, 1] + .030, .02)
    def rasura(s, q, az, al): r = s.raya; return (np.abs(q[:, 0] - s.en_raya(q)) < r["ancho"]*1.7)*(q[:, 1] > r["y"][0])*(q[:, 1] < r["y"][1])*(q[:, 2] > .02)
    def grosor(s, q, az, al): T = super().grosor(q, az, al); x = np.abs(q[:, 0] - s.en_raya(q)); return np.where((q[:, 1] < s.raya["y"][1] + .02) & (q[:, 2] > .02), T*s01(x, .0024, .0080), T)
    def capas(s):
        c = remolino(s.corona, 1.1); lib = lambda az, al, q: s.z()(az, al, q)*((np.abs(q[:, 0] - s.en_raya(q)) > .0095) | (q[:, 1] > s.raya["y"][1] + .02))
        def pe(q, n, az, al): x = q[:, 0] - s.en_raya(q); cerca = (1 - s01(np.abs(x), .008, .020))*(q[:, 1] < s.raya["y"][1] + .02)*(q[:, 2] > .02); v = mezcla(c(q, n, az, al), uni(V3(q, -.40 + .9*s01(q[:, 0], .052, .07), -1., .20 - 1.*s01(q[:, 0], .055, .075))), s01(-q[:, 1], -.02, .05)); return mezcla(v, uni(V3(q, np.sign(x)*.45, -1., .1)), cerca)
        return [s.tejas(pe, onda=(.0024, .040, .2), tuerce=4, zona=lib, sl=.36), s.centro(8, .026, .0125), s.sueltos(pe, 60, 1.0, 0., (.0024, .036, .3), zona=lambda az, al, q: lib(az, al, q)*s.z(0, .007)(az, al, q), punta=.003, tuerce=8, teja=(1.8, .9))]
class QuiffTexturizado(Corto):
    """degradado alto a piel; arriba largo, en capas hacia adelante y arriba, con puntas sobre las sienes"""
    nombre = "Quiff texturizado"; frente = ([60, 66, 74, 84, 108], [10, 20, 29, 33, 34]); lado = ([26, 34, 42, 50, 60, 70, 80, 90, 108], [.8, 4, 8, 12, 17, 22, 25, 28, 34]); atras = ([-4, 10, 26, 42, 58, 74, 108], [.8, 3, 8, 14, 20, 25, 32])
    cero = ([0, 45, 68, 82, 98, 112, 130, 150, 180], [-60, -60, 2, 12, 18, 12, -2, -14, -20]); vuela = .010
    def capas(s):
        c = remolino(s.corona, 1.2); sien = lambda az, al, q: banda(np.abs(az), .42, .80, .05)*(al < s.nace(az) + .014)
        def pe(q, n, az, al): return mezcla(c(q, n, az, al), uni(V3(q, .42, -1., .42 - .9*s01(-q[:, 1], .060, .100))), s01(-q[:, 1], -.045, .03))
        return [s.tejas(pe, 1.12, .014, (.0050, .072, .10), sw=.62, sl=.335, ancho=s.an(.80)), s.centro(), s.sueltos(pe, 70, 1.05, .014, (.0052, .060, .2), punta=.006, tuerce=5, teja=(1.8, .85)),
                Capa(**{**s.K, **dict(n=8, libre=True, zona=sien, largo=.044, parejo=.2, ancho=.0066, grueso=.36, peina=lambda q, n, az, al: V3(q, q[:, 0]*3, -.55, -.8), alto=.012, arranca=.3, nace=1.4, gravedad=.35, tuerce=6, onda=(.003, .06, .4), forma=(.5, 1., .95, .7, .4, 0))})]
class FlecoLadeado(Corto):
    """todo peinado desde la coronilla hacia el frente y su derecha, con el fleco en diagonal"""
    nombre, vuela = "Fleco ladeado", .2; frente = ([60, 66, 74, 84, 108], [8, 13, 17, 19, 20]); lado = ([16, 28, 40, 50, 60, 72, 90, 108], [.8, 3, 7, 11, 14, 17, 19, 20]); atras = ([-6, 8, 24, 40, 60, 80, 108], [.8, 3, 8, 13, 17, 19, 20])
    def peina(s):
        c = remolino(s.corona, .5)
        def pe(q, n, az, al): iz = s01(q[:, 0], .045, .07); return mezcla(c(q, n, az, al), uni(V3(q, -.62 + .7*iz, -1. + .5*iz, -.10 - .55*s01(-q[:, 1], .070, .100) - .9*s01(-q[:, 0], .04, .075) - 1.*iz)), s01(-q[:, 1], -.06, .02))
        return pe
    def capas(s):
        pe = s.peina(); de = lambda q: s01(-q[:, 0], -.045, .045); fle = lambda az, al, q: (al < .073)*(np.abs(az) < 1.0)*(q[:, 0] < .045)*1.
        return [s.tejas(pe, 1.1, 0., (.0022, .085, .08), sl=.30), s.centro(), s.sueltos(pe, 46, 1.2, 0., (.0024, .08, .15)), Capa(**{**s.K, **dict(n=60, teja=(.62, .5), zona=fle, largo=lambda q, az, al: .034 + .018*de(q), ancho=.0125, alto=.010, arranca=.3, nace=1.1, peina=pe, gravedad=.30, tuerce=2, parejo=.14)})]
class LacioCorto(FlecoLadeado):
    """lacio, corto y despeinado: baja a los lados para que se vea la oreja; el fleco cae en picos hacia su derecha hasta las cejas (Josh)"""
    nombre = "Lacio corto"; frente = ([60, 66, 74, 84, 108], [10, 18, 24, 27, 27]); lado = ([13, 22, 32, 44, 56, 70, 90, 108], [1., 5, 10, 16, 21, 24, 26, 27]); atras = ([-24, -10, 6, 22, 40, 58, 78, 108], [1., 4, 8, 14, 20, 24, 26, 27])
    cero = ([0, 45, 68, 82, 98, 112, 130, 150, 180], [-60, -60, -14, -8, -2, -10, -28, -44, -50]); wm, wM = .0070, .0150
    def capas(s):
        pe = s.peina(); de = lambda q: s01(-q[:, 0], -.045, .045); fle = lambda az, al, q: (al < .076)*(np.abs(az) < 1.02)*(q[:, 0] < .050)*1.; sie = lambda az, al, q: banda(np.abs(az), .92, 1.38, .05)*(al < .050)*(al > .018)*1.
        return [s.tejas(pe, 1.12, .002, (.0034, .080, .12), sl=.29, despeina=.016, abre=.12), s.centro(10, .050, .0150), s.sueltos(pe, 84, 1.15, .004, (.0036, .070, .22), punta=.005, tuerce=5, teja=(1.7, .8)),
                Capa(**{**s.K, **dict(n=64, libre=True, teja=(.58, .5), zona=fle, largo=lambda q, az, al: .042 + .013*de(q), ancho=.0108, alto=.011, arranca=.3, nace=1.1, peina=pe, gravedad=.34, tuerce=5, despeina=.02, onda=(.0024, .07, .25), parejo=.20, forma=(.5, .95, 1., .82, .5, 0))}),
                Capa(**{**s.K, **dict(n=22, libre=True, teja=(.7, .6), zona=sie, largo=.034, ancho=.0092, alto=.008, arranca=.35, nace=1., peina=lambda q, n, az, al: V3(q, 0, -.25, -1.), gravedad=.3, tuerce=4, parejo=.22, forma=(.5, .95, 1., .8, .5, 0))})]
class Mullet(Corto):
    """desgreñado: fleco en picos hasta las cejas, orejas a medio tapar y largo en la nuca"""
    nombre, color, linea, vuela, largo_nuca = "Mullet desgreñado", (.215, .160, .135), "natural_h", .2, True; frente = ([60, 68, 78, 108], [9, 16, 19, 19]); lado = ([6, 16, 30, 45, 60, 75, 90, 108], [6, 16, 22, 25, 24, 22, 20, 19]); atras = ([-34, -20, -4, 14, 34, 54, 74, 108], [1.5, 4, 8, 15, 21, 23, 22, 19])
    cero = ([0, 45, 68, 82, 98, 112, 130, 150, 180], [-60, -60, -10, -2, 2, -10, -30, -44, -50]); kL = 2.6; wm, wM = .0068, .0138; K = dict(Corto.K, tramos=7)
    @property
    def tope(s): return None
    def borde(s, az): g = G(np.abs(az)); b = np.interp(g, [60, 78, 92, 112, 140, 180], [30, 10, 14, 6, -20, -36])*.001; return np.where(g < 60, s.nace(az), np.maximum(s.nace(az), b))
    def capas(s):
        c = remolino(s.corona, .55); fle = lambda az, al, q: (al < s.nace(az) + .014)*(np.abs(az) < 1.20)*1.; nu = lambda az, al, q: (np.abs(az) > 1.80)*(al < .020)*(al > -.034)*1.
        def pe(q, n, az, al): return mezcla(c(q, n, az, al), uni(V3(q, q[:, 0]*5 + .15, -1. + .9*s01(np.abs(q[:, 0]), .045, .075), -.15 - .9*s01(np.abs(q[:, 0]), .035, .070))), s01(-q[:, 1], -.02, .05))
        L = [s.tejas(pe, 1., .004, (.0036, .075, .10), voltea=.5, cae=.012, abre=.25), s.centro(9, .050), s.sueltos(pe, 80, 1., .004, (.0040, .066, .2), punta=.005, tuerce=5, teja=(1.7, .85)), Capa(**{**s.K, **dict(n=46, libre=True, teja=(.60, .6), zona=fle, largo=.050, ancho=.0145, peina=pe, alto=.012, arranca=.3, nace=1.1, gravedad=.25, tuerce=4, onda=(.0025, .07, .3), parejo=.18, forma=(.5, .95, 1., .85, .55, 0))})]
        if s.largo_nuca: pn = lambda q, n, az, al: V3(q, q[:, 0]*3, .3, -1.); L += [Capa(**{**s.K, **dict(n=40, teja=(.62, .32), zona=nu, largo=.074, ancho=.0180, peina=pn, alto=.011, arranca=.4, nace=.8, voltea=1.0, cae=-.02, abre=.20, tuerce=3, onda=(.003, .07, .2), parejo=.16)})]
        return L
class Desgreñado(Mullet):
    """el de arriba del mullet, pero con la nuca corta (Josh)"""
    nombre, color, largo_nuca = "Desgreñado", NEGRO, False; atras = ([-26, -12, 4, 20, 38, 56, 76, 108], [1.5, 4, 8, 14, 19, 21, 21, 19])
class Militar(Corto):
    """al ras, con degradado alto (Mateo)"""
    nombre = "Militar"; frente = ([60, 66, 74, 108], [3.5, 6, 7, 7]); lado = ([46, 56, 66, 80, 108], [.7, 2, 4, 6, 7]); atras = ([20, 34, 50, 70, 108], [.7, 2, 4, 6, 7]); casco_por, casco_tono, tapa, hebra, pasto, detalle_casco, brillo = 1., 1., 0., .60, True, 1., .5
    cero = HighFade.cero
    def peine_casco(s, q, n, az, al): return mezcla(remolino(s.corona, 1.)(q, n, az, al), uni(V3(q, q[:, 0]*2, -1., .30)), s01(-q[:, 1], -.02, .05))
    def capas(s): return []
class BajoCapucha(FlecoLadeado):
    """lo que se asoma con la capucha puesta: el fleco y las patillas (Saúl)"""
    nombre, con_ropa = "Bajo la capucha", False; frente = ([60, 66, 74, 84, 108], [6, 9, 10, 9, 6]); lado = ([16, 28, 40, 55, 70, 108], [.8, 3, 6, 8, 8, 6])
    def grosor(s, q, az, al): return super().grosor(q, az, al)*(1 - s01(q[:, 1], -.050, -.030))
    def capas(s):
        L = super().capas(); L.pop(1); vis = lambda f: (lambda az, al, q: f(az, al, q)*(q[:, 1] < -.040))
        for c in L: c.zona = vis(c.zona)
        return L
class BajoGorra(Corto):
    """solo lo que asoma debajo de una gorra (Zet): dos hileras de mechones cortos peinados hacia atrás"""
    nombre, color, linea, brillo, gorra = "Bajo la gorra", CANAS, "natural_h", .6, .046; lado = ([4, 12, 24, 46, 108], [1.5, 4, 5, 5, 5]); atras = ([-34, -20, 0, 30, 108], [1.5, 3, 5, 5, 5]); tapa, casco_por, casco_tono, hebra, esp, contraste = 0., .55, .86, .55, .0058, .32
    cero = ([0, 45, 68, 82, 98, 112, 130, 150, 180], [-60, -60, -12, -6, 2, -8, -28, -42, -48]); desde_az, peina_atras, despega, voltea, onda = 58., 1.5, 1.2, 1., (1., .8, 60, .8, 200)
    def arriba(s, az): return s.gorra + .016*(1 - s01(np.abs(np.asarray(az, float)), 1.7, 2.5))
    def filo_(s, az, q): return s.arriba(az)
    def grosor(s, q, az, al): t = s.filo_(az, q); return super().grosor(q, az, al)*(1 - s01(al, t - .010, t - .001))*s01(np.abs(az), .95, 1.12)
    def cuero(s, az, al, ruido=0., q=None): t = s.filo_(az, q); return super().cuero(az, al, ruido, q)*(1 - s01(al + ruido*.004, t - .022, t + .004))*s01(np.abs(az), .95, 1.12)
    def capas(s): import manto as M; return [M.Manto(superficies=lambda cr, pe: [(M.Franja(cr, pe), {})])]
class Herradura(BajoGorra):
    """calvo de arriba, con cabello corto a los lados y atrás (Ortega)"""
    nombre, gorra = "Calvo de coronilla", .056
    def arriba(s, az): a = np.asarray(az, float); return s.gorra - .012*s01(np.abs(a), 1.9, 2.9) + .0022*np.sin(a*9.) + .0014*np.sin(a*23.)

# =========================================================================== mujer
class Suelto(Peinado):
    """base del cabello suelto: raya, caída hacia los dos lados y mechones anchos en capas"""
    linea, x_raya, orejas, casco_por, tapa = "natural_m", .012, False, .86, .0055
    cuerpo = (2.5, 16, 21, 17)                                             # espesor (mm): junto a la raya, arriba, costados, atrás
    mas = 0.                                                               # volumen extra del lado izquierdo de la raya
    def grosor(s, q, az, al):
        r, a, l, d = np.array(s.cuerpo)*.001; T = mezcla1(a, l, s01(np.abs(q[:, 0]), .03, .07)); T = mezcla1(T, d, s01(q[:, 1], .05, .09)); T = T*(1 + s.mas*s01(q[:, 0] - (s.x_raya or 0), 0, .04)*s01(-q[:, 1], .0, .06))
        if s.x_raya is not None: T = np.where(q[:, 1] < .065, r + (T - r)*s01(np.abs(q[:, 0] - s.x_raya), .0, .034), T)
        return .0025 + (T - .0025)*s01(al - s.nace(az), .0, .022)
    def borde(s, az): return np.maximum(s.nace(az) + .0015, -.030)
    def g(s, por=1., mas=0.): return lambda q, az, al, f: s.grosor(q, az, al)*por + mas
    def peina(s, cara=.10):
        """se abre desde la raya hacia atrás; ya pasando la sien, lo de enfrente baja pegado a la cara y lo de atrás cae recto"""
        x0 = s.x_raya or 0.
        def f(q, n, az, al):
            l = np.tanh((q[:, 0] - x0)/.004); d = l*q[:, 0]; fr = s01(-q[:, 1], .030, .080)*s01(d, .034, .062); v = V3(q, l*(1. - .30*fr), .34 - (.34 + cara)*fr, .10 - 1.5*s01(d, .030, .072)); return mezcla(uni(v), uni(V3(q, q[:, 0]*3.5, .5, -1.)), s01(q[:, 1], .02, .07))
        return f
    def filas(s, sep=None, atras=15, desde=0.):
        """raíces de la capa de encima: una hilera a cada lado de la raya y un abanico en la coronilla"""
        def f(cr):
            H = cr.p[:cr.n0]; Nh = cr.n[:cr.n0]; q = cr.loc(H); al = cr.al(H); az = cr.az(q); ok = al > np.maximum(s.nace(az) + .002, .050); H, Nh, q = H[ok], Nh[ok], q[ok]; e = sep or s.w*.46; P = []; x0 = s.x_raya or 0.; fr = q[np.abs(q[:, 0] - x0) < .006][:, 1].min()
            for l in (-1, 1):
                for i, y in enumerate(np.arange(fr + .002 + desde*e, .046, e)): P.append((x0 + l*.0030, y + (.25*e if l > 0 else 0)))
            for a in np.linspace(-1.45, 1.45, atras): P.append((x0*.5 + .011*np.sin(a), .046 + .011*np.cos(a)))
            P = np.array(P); d, i = cKDTree(q[:, :2]*[1, 1]).query(P); return H[i], Nh[i]
        return f
    def cuelga(s, abre=.10, frente=.14, parte=True):
        """lo de adelante cae por delante del hombro; lo demás, por la espalda (nada se queda sobre el brazo). Si no llega al hombro, cae parejo"""
        if not parte: return lambda q, az, al: V3(q, np.sin(az)*abre, -np.cos(az)*abre*.6 - frente*s01(np.cos(az), .2, .7), -1.)
        x0 = s.x_raya or 0.
        def f(q, az, al): a = np.abs(az); d = 1 - s01(a, 1.38, 1.46); la = np.sign(q[:, 0] - x0*(q[:, 1] < .05)); lado = np.exp(-((a - 1.42)/.45)**2); return V3(q, la*abre*(1 - .75*lado), d*(-frente - .30*lado) + (1 - d)*(.10 + .34*lado), -1.)
        return f
    def fr(s, m=.002, al0=.030): return lambda az, al, q: (al > np.maximum(al0, s.nace(az) + .003))*((np.abs(q[:, 0] - s.x_raya) > np.where(q[:, 1] < .055, m, 0.)) if s.x_raya is not None else 1.)
    abajo = staticmethod(lambda az, al, q: (np.abs(az) > .9)*(al < .040)*1.)
    # medidas de cada peinado: largo, onda (tamaño, distancia), qué tanto abre, voltea la punta y si llega al hombro
    L, on, ab, vo, hombro, cara, frente = .41, (.017, .155), .14, .0, True, .10, .14
    w, gru, tr, final, picos = .046, .20, 18, (.40, .82, 1., 1., .94, .72, 0.), 12      # ancho del mechón, grueso, tramos, silueta de la raíz a la punta y mechoncitos sueltos
    def capas(s):
        L, (A, la), cu = s.L, s.on, lambda a: s.cuelga(a, s.frente, s.hombro); on = lambda a, b=.05: (A*a, la, b, 1.2, .55); k = dict(peina=s.peina(s.cara), pasos=40, sigue=.40, pega=.009, tramos=s.tr, forma=s.final, grueso=s.gru, arranca=.85, nace=.35, sale=.16, despeina=.005, panza=(.7, 1., 1., 1., .9, .6))
        return [Capa(n=60, teja=(.52, .24), zona=s.fr(.004, .004), largo=L*.90, parejo=.05, ancho=s.w, alto=s.g(.62), cae=.004, onda=on(.8), cuelga=cu(s.ab*.5), voltea=s.vo*.6, claro=.84, **k),
                Capa(fijas=s.filas(), largo=L, parejo=.05, ancho=s.w, alto=s.g(.98), cae=.018, onda=on(1.), cuelga=cu(s.ab), voltea=s.vo, **k)] + (
               [Capa(n=s.picos, teja=(1.6, .3), zona=s.fr(.004, .045), largo=L*1.0, parejo=.10, ancho=s.w*.45, alto=s.g(1., .004), cae=.020, onda=on(1.1, .12), cuelga=cu(s.ab*1.15), voltea=s.vo*1.4, **dict(k, grueso=s.gru*1.4))] if s.picos else [])
class Melena(Suelto):
    """base del cabello largo: un manto calcado de la silueta de la foto (manto.py) y cortado en mechones grandes. Medidas en mm; pares = (su derecha, su izquierda)"""
    casco_por, tapa, casco_tono, cuerpo = 1., 0., .60, 3.4
    junta, coronilla, sube, redondo, adelante, despega = 20, (36, 2), (10, 30, 22, 16), (.55, .55), .26, 5.5      # dónde el arco de arriba se une a la caída, la coronilla (atrás, lado), cuánto se levanta de la raya a la nuca, qué tan redondo cae
    hombro, pecho, espalda = 0., 100, 108                                  # 1 = pasa del hombro: se reparte al pecho y a la espalda, y hasta dónde llega cada parte
    alturas, fuera, cara, frente, atras, puntas = (20, -150), ((110, 100),)*2, ((55, 45),)*2, (-88, -58), (105, 92), (-140, -150, -150)
    onda, voltea = (8, 6, 120, .4, 20), 0.                                 # (de lado, hacia afuera, largo de la onda, desorden, desde qué altura) y cuánto se voltean las puntas
    cuantos, sueltos, tramos, final, panza, disparejo, recto = (10, 17, 18, 4), (.06, 1.94, .55, 1.45), 18, (.80, .95, 1., 1., .92, .66, 0.), 5., .05, False      # mechones: (fondo, grandes, de encima, sueltos)
    def grosor(s, q, az, al): return (.0008 + (s.cuerpo*.001 - .0008)*s01(al - s.nace(az), .0, .012))*(1. if s.x_raya is None else 1 - .7*np.exp(-((q[:, 0] - s.x_raya)/.004)**2)*(q[:, 1] < .04))
    def peine_casco(s, q, n, az, al): return s.peina()(q, n, az, al)
    def capas(s): import manto; return [manto.Manto()]
class LargoOndulado(Melena):
    """largo, con mucho cuerpo y ondas grandes de la mitad para abajo"""
    nombre = "Largo ondulado"; color, punta, x_raya, hombro = CASTAÑO, (.46, .30, .20), .006, 1.
    alturas = (20, -15, -60, -110, -160, -220, -300, -380, -420); fuera = ((112, 122, 128, 132, 130, 125, 115, 100, 92),)*2; cara = ((60, 66, 62, 56, 50, 50, 52, 55, 58),)*2; frente = (-90, -80, -72, -62, -62, -100, -150, -155, -155); atras = (106, 110, 106, 98, 92, 92, 90, 88, 88); puntas = (-320, -360, -395)
    sube, onda, tramos = (12, 36, 26, 20), (13, 9, 150, .35, 5), 26
class LargoLacio(Melena):
    """lacio hasta el pecho, raya de lado y un lado que cae sobre el ojo"""
    nombre = "Largo lacio"; color, brillo, x_raya, hombro = NEGRO, 1.3, .024, 1.
    alturas = (20, -23, -99, -175, -251, -327, -370); fuera = ((112, 116, 114, 118, 108, 92, 80), (110, 113, 118, 116, 98, 75, 65)); cara = ((-2, 14, 19, 32, 36, 40, 42), (52, 55, 55, 58, 58, 55, 52)); frente = ((-113, -114, -100, -80, -120, -140, -140), (-88, -80, -64, -72, -115, -140, -140)); atras = (102, 105, 98, 90, 88, 86, 86); puntas = (-335, -345, -365)
    onda, cuantos, tramos, panza, sube = (2.5, 1.5, 260, .6, 0), (10, 21, 14, 4), 22, 3.6, (12, 26, 20, 15)
class BobOndulado(Melena):
    """a la mandíbula, raya de lado con volumen y rizos abiertos en las puntas"""
    nombre = "Bob ondulado"; color, punta, x_raya = (.33, .235, .155), (.56, .42, .28), -.030
    alturas = (20, 0, -27, -53, -80, -107, -120); fuera = ((104, 120, 124, 129, 126, 102, 94), (118, 121, 128, 128, 131, 112, 100)); cara = ((62, 68, 66, 62, 54, 50, 48), (56, 64, 64, 58, 50, 45, 45)); frente = (-86, -80, -76, -70, -62, -56, -54); atras = (106, 110, 112, 110, 104, 96, 94); puntas = (-106, -116, -114)
    onda, voltea, sube = (9, 8, 96, .5, 28), 6., (18, 38, 26, 20)
class MelenaOndulada(Melena):
    """al hombro, despeinada, con ondas sueltas; admite dos tonos"""
    nombre = "Media melena ondulada"; color, punta, x_raya = ROJO, (.43, .165, .105), .014
    alturas = (20, 7, -37, -81, -125, -155, -165); fuera = ((114, 120, 129, 125, 121, 104, 98), (117, 123, 124, 135, 130, 112, 104)); cara = ((57, 60, 62, 58, 45, 44, 44), (54, 60, 60, 53, 48, 48, 48)); frente = (-90, -84, -76, -68, -60, -58, -58); atras = (106, 109, 108, 102, 98, 94, 94); puntas = (-148, -156, -156)
    onda, voltea, sube, disparejo = (9, 7, 125, .5, 22), 5., (16, 38, 27, 20), .07
class MelenaLacia(Melena):
    """arriba del hombro, raya al centro, lacia con las puntas apenas quebradas"""
    nombre = "Media melena lacia"; color, punta, x_raya = CASTAÑO_OSCURO, (.33, .235, .185), 0.
    alturas = (20, -15, -50, -85, -120, -150); fuera = ((104, 116, 118, 118, 109, 95), (116, 126, 132, 124, 112, 95)); cara = ((54, 60, 60, 52, 42, 36), (56, 63, 64, 58, 48, 40)); frente = (-88, -78, -72, -64, -58, -56); atras = (104, 108, 105, 99, 94, 90); puntas = (-136, -148, -150)
    onda, voltea, panza = (4.5, 4, 130, .5, 5), 9., 4.2
class _Recto(MelenaLacia):
    """melena cortada recta: las puntas no se afilan"""
    recto, voltea, onda, panza, cuantos, sueltos = True, -4., (1., .8, 170, .5, 10), 3.4, (8, 19, 0, 0), ()
class BobFleco(_Recto):
    """melena recta a la barbilla con fleco parejo"""
    nombre = "Bob con fleco"; color, punta, brillo, raya_desde = NEGRO, None, 1.3, -.035; seccion = 40
    alturas = (20, -15, -50, -98); fuera = ((98, 105, 107, 103),)*2; cara = ((62, 64, 62, 58),)*2; frente = (-78, -72, -68, -62); atras = (100, 104, 102, 94); puntas = (-98, -98, -98); sube = (10, 20, 18, 14)
    def capas(s):
        import manto as MT
        return [MT.Manto(superficies=lambda cr, pe: MT.melena(cr, pe) + [(MT.Fleco(cr, pe), dict(cuantos=(0, 12, 7, 0), traslape=1.45))])]
class BobLado(_Recto):
    """corto a la barbilla, lacio, raya de lado"""
    nombre = "Bob de lado"; color, punta, brillo, x_raya = NEGRO, None, 1.2, -.022
    alturas = (20, -15, -50, -88); fuera = ((98, 104, 105, 100), (102, 108, 108, 102)); cara = ((60, 64, 62, 56), (52, 60, 60, 54)); frente = (-84, -76, -70, -64); atras = (100, 104, 101, 92); puntas = (-94, -86, -82); sube = (12, 26, 20, 14)
class BobCortina(Melena):
    """corto, entre la barbilla y el cuello: en capas, con fleco de cortina que se abre hacia las sienes y puntas quebradas (Fernanda)"""
    nombre = "Bob con fleco de cortina"; color, punta, brillo, x_raya = NEGRO, None, 1.2, .004
    alturas = (20, -10, -40, -75, -104, -118); fuera = ((99, 107, 110, 107, 96, 84), (101, 109, 113, 109, 98, 86)); cara = ((68, 73, 71, 63, 51, 44), (68, 74, 73, 64, 52, 45)); frente = (-84, -78, -72, -66, -60, -58); atras = (103, 108, 107, 101, 92, 87); puntas = (-108, -120, -118)
    onda, voltea, sube, disparejo, cuantos, final, sueltos, panza = (8, 6, 104, .18, 4), -6., (15, 32, 23, 17), .05, (13, 24, 16, 0), (.80, .95, 1., 1., 1., .80, 0.), (), 4.6
    fleco = (((8, -58, 91), (15, -80, 77), (25, -95, 58), (41, -101, 36), (57, -97, 17), (68, -90, 2)), ((14, -52, 94), (27, -75, 80), (42, -91, 60), (58, -95, 36), (71, -88, 8), (77, -80, -24), (77, -75, -50)))      # de cada lado: el corto y el largo (x, y, altura) en mm
    def capas(s):
        import manto as MT
        def f(cr, pe):
            L = MT.melena(cr, pe)
            for l in (-1, 1):
                for i, e in enumerate(s.fleco): L.append((MT.Banda(cr, pe, eje=[(l*x + (s.x_raya*1000)*(1 - min(j/5, 1)), y, z) for j, (x, y, z) in enumerate(e)], ancho=(30, 36)[i], mira=(l*.45, -.89, 0), despega=4.), dict(cuantos=(1, 2, 1, 0), traslape=1.45, claro=1.05)))
            return L
        return [MT.Manto(superficies=f)]
class Cortinas(Melena):
    """raya al centro, dos cortinas en ese que enmarcan la cara y nuca larga con las puntas hacia afuera"""
    nombre, color, linea, x_raya = "Cortinas", NEGRO, "natural_h", 0.
    alturas = (50, 20, 0, -20, -45, -77, -109, -125); fuera = ((100, 103, 104, 104, 96, 86, 80, 78),)*2; cara = ((42, 40, 41, 56, 56, 50, 50, 50),)*2; frente = (-100, -96, -92, -84, -40, -20, 0, 10); atras = (108, 114, 114, 112, 102, 92, 86, 86); puntas = (-26, -38, -108, -124); junta = 50
    sube, onda, voltea, cuantos, tramos, disparejo, sueltos = (30, 40, 28, 20), (6, 7, 84, .4, 48), 15., (10, 19, 28, 0), 18, .12, ()
class TapaCara(Melena):
    """lacio, sin peinar, con mechones largos que tapan los ojos (Iván)"""
    nombre, color, linea, x_raya = "Tapado", NEGRO, "natural_h", None; coronilla, junta, sube, redondo = (44, 5), 40, (14, 13, 12, 10), (.52, .47)
    grueso_az = ([0, 45, 90, 135, 180], [15, 19, 24, 22, 20]); punta_az = ([0, 20, 42, 66, 90, 115, 145, 180], [-14, -26, -44, -58, -44, -58, -88, -98]); mete_az = ([0, 60, 90, 130, 180], [.02, .02, .06, .20, .27])
    onda, voltea, cuantos, sueltos, tramos, disparejo, panza = (4.5, 4, 105, .8, 40), 5., (12, 25, 26, 5), (.12, 1.80, .35), 16, .13, 4.6
    def capas(s): import manto as M; return [M.Manto(superficies=lambda cr, pe: [(M.Hongo(cr, pe), {})])]
def s_centro(s, n=9, largo=.060, ancho=.0180, giro=1.2): c = np.array(s.corona); return Capa(n=n, zona=lambda az, al, q: (np.linalg.norm(q - c, axis=1) < .0105)*1., largo=largo, ancho=ancho, peina=remolino(s.corona, giro), alto=s.g(1., .001), parejo=.10, arranca=.95, nace=.5, sale=.3, tramos=9, grueso=.24, forma=(.85, 1., 1., .92, .62, 0.))
class Rizado(TapaCara):
    """rizos por toda la cabeza; las puntas del frente (`punta_az`) dicen cuánto tapan la cara (Eco, Caminante)"""
    nombre = "Rizado"; color, punta = (.185, .140, .118), (.24, .175, .140); chino, rizo = True, (16.5, 9., 54); coronilla, junta, sube = (30, 2), 36, (22, 20, 20, 22)
    grueso_az = ([0, 45, 90, 135, 180], [19, 25, 30, 28, 26]); punta_az = ([0, 20, 45, 70, 90, 120, 180], [-40, -48, -88, -112, -116, -120, -122]); mete_az = ([0, 60, 90, 130, 180], [.0, -.06, -.08, .02, .10])
    onda, cuantos, tramos, disparejo = (0, 0, 60, 0., 0), (12, 30, 20, 0), 34, .14

class Recogido(Peinado):
    """base de todo lo que se estira hacia un nudo: el casco va liso, con surcos hacia el nudo; lo que cuelga son superficies de manto.py"""
    linea, suave, raiz, tapa, casco_por, casco_tono, hebra = "recogida_m", True, .90, 0., 1., 1., .50; nudo = (0, .080, .054); sale = (0, .80, .42); liga = None; esp = .0070; detalle_casco, periodo_casco = .80, 2*np.pi*.095
    onda, voltea, cuantos, sueltos, tramos, final, panza, disparejo, recto, despega = (5, 4, 200, .5, 0), 0., (7, 12, 12, 3), (), 24, (.85, 1., 1., 1., .92, .66, 0.), 4.6, .05, False, 3.
    def borde(s, az): return s.nace(az) + .0030
    def grosor(s, q, az, al): return .0008 + (s.esp - .0008)*s01(al - s.borde(az), .0, .024)
    def jala(s): nu = np.array(s.nudo); return lambda q, n, az, al: uni(nu - q)
    def peine_casco(s, q, n, az, al): return s.jala()(q, n, az, al)
    def ejes(s): a = np.array(s.nudo, float); a = a/np.linalg.norm(a); u = np.cross(a, [1., 0, 0]); u /= np.linalg.norm(u); return a, u, np.cross(a, u)
    def fase_casco(s, q): a, u, w = s.ejes(); return np.arctan2(q @ w, q @ u)*95.
    def mapa_casco(s, q): a, u, w = s.ejes(); return np.stack([np.arctan2(-(q @ w), -(q @ u)), np.arccos(np.clip(q @ a/np.maximum(np.linalg.norm(q, axis=1), 1e-6), -1, 1))], 1)*.095      # ángulo alrededor del nudo × distancia al nudo: los surcos quedan derechos en la imagen
    def punto_nudo(s, cr):
        """el nudo va pegado a la cabeza, sea del tamaño que sea"""
        a = s.ejes()[0]; P = cr.p[:cr.n0]; q = cr.loc(P); d = q/np.linalg.norm(q, axis=1, keepdims=True); i = np.argsort(-(d @ a))[:40]; return cr.c + cr.k*a*(np.linalg.norm(q[i], axis=1).mean() + s.esp*.8)
    def cuelgan(s, cr, pe): return []
    def capas(s): import manto; return [manto.Manto(superficies=s.cuelgan)]
class Semirrecogido(Recogido):
    """raya al centro, lo de arriba recogido atrás, dos mechones ondulados junto a la cara y lo demás suelto por la espalda"""
    nombre = "Semirrecogido"; color, punta, x_raya = COBRIZO, (.64, .41, .22), 0.; nudo = (0, .088, .040); esp = .0085
    onda, tramos, panza, voltea = (12, 9, 112, .35, 30), 28, 5., 0.
    caida = ((45, 10, -30, -80, -130, -180, -240, -320, -420), (60, 74, 80, 84, 92, 98, 98, 94, 84), (104, 104, 104, 100, 94, 90, 92, 90, 88)); nace_atras, punta_atras = (-6, 36), (-360, -415)
    banda = ((43, -84, 58), (60, -88, 40), (75, -80, 8), (80, -74, -40), (76, -72, -95), (72, -84, -150), (70, -106, -205), (68, -128, -250))
    def jala(s):
        nu = np.array(s.nudo); return lambda q, n, az, al: mezcla(uni(V3(q, np.sign(q[:, 0])*.42, 1., .1)), uni(nu - q), s01(q[:, 1], -.07, .03))
    def cuelgan(s, cr, pe):
        import manto as M; L = [(M.Espalda(cr, pe), dict(cuantos=(8, 14, 14, 3), claro=.96))]
        for l in (-1, 1): L.append((M.Banda(cr, pe, eje=[(l*x, y, z) for x, y, z in s.banda], ancho=36, mira=(l*.62, -.78, 0), despega=3.), dict(cuantos=(1, 2, 2, 1), traslape=1.15, sueltos=(.4,)))); L.append((M.Sueltas(M.torcido(cr, [l*52, l*78, l*112, l*146, l*176], [60, 44, 36, 34, 34])), {}))
        return L
class ColaLacia(Recogido):
    """coleta alta, lacia y frondosa"""
    nombre = "Coleta lacia"; color, punta = CASTAÑO, (.46, .31, .205); largo_cola, cuelga_atras = .42, .03
    gordo = ((0, 10, 10), (.035, 11, 11), (.12, 24, 19), (.30, 35, 24), (.55, 39, 25), (.80, 36, 22), (1., 26, 16)); onda, tramos = (6, 4, 230, .4, 0), 24
    def cuelgan(s, cr, pe): import manto as M; d = np.array(s.sale, float); d = d/np.linalg.norm(d); return [(M.Cola(cr, pe), {}), (M.Sueltas(M.vuelta(s.punto_nudo(cr) + d*.007*cr.k, s.sale, .0125, .0125, cr.k)), {})]
class ColaChina(ColaLacia):
    """coleta alta de rizos"""
    nombre = "Coleta china"; color, punta = NEGRO, (.19, .155, .140); largo_cola, cuelga_atras = .235, .10; chino = True
    gordo = ((0, 10, 10), (.05, 12, 12), (.20, 34, 28), (.45, 50, 38), (.75, 52, 38), (1., 40, 30)); onda, tramos, cuantos, disparejo, rizo = (0, 0, 50, 0., 0), 34, (6, 20, 18, 0), .16, (17, 10, 56)

class ColaConMechones(ColaLacia):
    """la coleta lacia con dos mechones delgados sueltos que enmarcan la cara (Vale)"""
    nombre = "Coleta con mechones"; esp, casco_tono, claro = .0085, .84, 1.16      # el casco pescaba toda la luz y se veía de otro color que la coleta
    mechon = ((25, -66, 84), (33, -82, 70), (47, -95, 52), (61, -95, 24), (68, -88, -12), (66, -82, -50), (60, -81, -84), (56, -84, -106)); ancho_mechon = 13
    def cuelgan(s, cr, pe):
        import manto as M; L = [(a, dict(b, claro=s.claro)) for a, b in super().cuelgan(cr, pe)]
        for l in (-1, 1): L.append((M.Banda(cr, pe, eje=[(l*x*(1 if l > 0 else .985), y, z*(1 if z > -40 or l > 0 else .93)) for x, y, z in s.mechon], ancho=s.ancho_mechon, mira=(l*.55, -.83, 0), despega=3.5), dict(cuantos=(1, 2, 2, 1), traslape=1.15, sueltos=(.4,), claro=s.claro)))
        return L
class ColaChinaConRizos(ColaChina):
    """la coleta china con rizos sueltos en las sienes (Elena)"""
    nombre = "Coleta china con rizos"; esp = .0085
    mechones = (((25, -66, 84), (34, -83, 69), (48, -95, 50), (62, -94, 22), (68, -87, -12), (67, -81, -48), (63, -80, -74)), ((48, -48, 70), (60, -64, 50), (72, -70, 28), (78, -62, 0), (78, -56, -34), (75, -55, -56)))
    def cuelgan(s, cr, pe):
        import manto as M; L = super().cuelgan(cr, pe); rg = np.random.default_rng(4)
        for l in (-1, 1):
            for i, e in enumerate(s.mechones): b = M.Banda(cr, pe, eje=[(l*x, y, z*(1 if z > 0 else (1. if l > 0 else .90))) for x, y, z in e], ancho=12, mira=(l*.6, -.8, 0), despega=5.); L.append((M.Sueltas([b.rizo(g, 0., t, rg, .0105, .0058, .036, 26) for g, t in (((.55, 1.), (1.45, .88)) if i == 0 else ((1., 1.),))]), {}))
        return L

# =========================================================================== cara
class Facial(Peinado):
    """bigote y barba: mismas herramientas, pero nacen en la cara. zb = altura de la boca (desde los ojos)"""
    color, brillo, casco, piso, con_ropa, tapa, contraste, hebra = CANAS, .5, 0, .150, False, 0., .40, .50
    def __init__(self, zb, **kw): self.zb = zb; super().__init__(**kw)
    def dentro(s, az, al): return np.ones(np.shape(az))
    def borde(s, az): return np.full(np.shape(az), -1.)
    def cuero(s, az, al, ruido=0., q=None): return np.zeros(np.shape(az))
class Bigote(Facial):
    """dos alas de mechones que salen del centro y bajan hacia la comisura, apoyadas en la cara (se miden con rayos de frente)"""
    nombre = "Bigote"; caida, largo_ala, hileras_ala = 15.2, 17.5, ((0., 9, 0.), (.5, 8, .0013))                    # altura sobre la boca, largo del mechón (mm), hileras (corrimiento, cuántos, qué tan arriba)
    def alas(s, cr, pe=None):
        import manto as M
        from mathutils import Vector
        from mathutils.bvhtree import BVHTree
        A = BVHTree.FromPolygons([Vector(v) for v in cr.V], np.asarray(cr.F).tolist()); k = cr.k; P = []; t = np.linspace(0, 1, 14)
        for co, n, alza in s.hileras_ala:
            for l in (-1, 1):
                for i in range(n):
                    e = i + co; fi = np.radians(24 + 6.2*e); L = (s.largo_ala - .75*e)*.001; x = l*(.0010 + .0026*e + L*np.sin(fi)*t + .0016*t**2); z = s.zb + (s.caida - .55*e)*.001 - L*np.cos(fi)*t*.78; X, O = np.zeros((14, 3)), np.zeros((14, 3))
                    for a in range(14):
                        h = A.ray_cast(Vector((x[a]*k, -1., cr.ez + z[a]*k)), Vector((0, 1, 0))); q, m = np.array(h[0]), np.array(h[1]); X[a], O[a] = q, m
                    O = uni(gaussian_filter1d(uni(O + [0, -.5, 0]), 2.5, axis=0, mode="nearest")); X = gaussian_filter1d(X, 1.2, axis=0, mode="nearest") + O*((.0012 + alza + .0022*np.sin(np.pi*np.minimum(t*1.15, 1)))*k)[:, None]; P.append(M.pieza(X, O, .0052*k, (.55, 1., 1., .95, .62, 0.), .50, 9, 5))
        return [(M.Sueltas(P), {})]
    def capas(s): import manto; return [manto.Manto(superficies=s.alas)]
class Barba(Facial):
    """barba corta cerrada, de patilla a patilla: un solo volumen esculpido en mechones verticales con puntas abajo; ya trae el bigote"""
    nombre, casco, espesor, casco_por, casco_tono, tapa, detalle_casco, recorte_casco = "Barba", .006, .0098, 1., 1., 0., .85, False
    def arriba(s, az): a = G(np.abs(np.asarray(az, float))); return s.zb + np.interp(a, [0, 7, 13, 19, 30, 44, 56, 67, 76, 84, 90], [-12.5, -13.5, -11, 0, 8, 17, 30, 48, 68, 74, 74])*.001
    def abajo(s, az): a = G(np.abs(np.asarray(az, float))); return s.zb + np.interp(a, [0, 14, 30, 48, 62, 74, 84, 90], [-45, -45, -42, -34, -25, -12, 2, 6])*.001
    def lomo(s, az, al): f = np.degrees(az)/8.2 + .30*np.sin(al*95) + .18*np.sin(np.degrees(az)*.9); return 1 - np.abs(2*(f % 1) - 1)**1.7
    def region(s, q, az, al): return np.where(q[:, 1] < .03, np.minimum(np.minimum(al - s.abajo(az) + .002 + .0085*s.lomo(az, al), s.arriba(az) + .0005 + .0016*s.lomo(az + .07, al) - al), (np.radians(85) - np.abs(az))*.09), -.01)
    def grosor(s, q, az, al): return s.espesor*(.56 + .44*s.lomo(az, al))*s01(s.region(q, az, al), -.0005, .0080)*(.55 + .45*s01((s.arriba(az) - al)/.020, 0, 1.))
    def peine_casco(s, q, n, az, al): return V3(q, q[:, 0]*2, -.35, -1.)
    def fase_casco(s, q): return np.arctan2(q[:, 0], -q[:, 1])*88. + q[:, 2]*8
    def mapa_casco(s, q): return np.stack([np.arctan2(q[:, 0], -q[:, 1])*.088, q[:, 2]], 1)
    def capas(s): return Bigote(s.zb).capas()

TODOS = {c.__name__: c for c in list(globals().values()) if isinstance(c, type) and issubclass(c, Peinado) and c not in (Peinado, Corto, Suelto, Melena, Recogido, Facial, _Recto)}
