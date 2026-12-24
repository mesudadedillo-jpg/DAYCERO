"""Cómo se infecta cada quien, en dos partes que se tocan seguidas:

- contagio  (la persona, *_antes): lo que lo infecta, el mareo, la fiebre, la caída, las convulsiones y el silencio.
- despertar (ya infectada): empieza en la misma postura, algo se mueve, se levanta y se queda en su reposo.

Escena es la historia base. Cada infectado hereda de ella y solo reescribe lo que a él le pasa distinto (qué se agarra, cómo cae, cómo se para).
Los números están en metros y grados; las manos se piden por lugar («cuello», «vientre», «piso»…) y se calculan solas en cada cuadro."""
import math
import numpy as np
from mathutils import Matrix, Vector
from scipy.interpolate import PchipInterpolator
from anim import R
import movimientos as mv

PI2 = 2*math.pi
def V3(*a): return Vector(a)
def uni(v): return v.normalized() if v.length > 1e-9 else Vector((0, -1, 0))
def suave(u): return u*u*(3 - 2*u)
def temblor(t, k): return .55*math.sin(PI2*(5.3*t + .37*k)) + .30*math.sin(PI2*(9.1*t + 1.9*k)) + .15*math.sin(PI2*(14.7*t + .8*k))

# ------------------------------------------------------------------------------------------------ dónde van las manos
class Manos:
    """cada lugar regresa: muñeca, hacia dónde van los dedos, hacia dónde mira la palma y hacia dónde apunta el codo. s = +1 izquierda, −1 derecha"""
    def __init__(m, rig, pos, G):
        m.rig, m.pos, m.G = rig, pos, G; m.T, m.C, m.P = G["UpperTorso"], G["Head"], G["LowerTorso"]; m.a = (rig.cab["LeftLowerArm"] - rig.cab["LeftUpperArm"]).length + (rig.cab["LeftHand"] - rig.cab["LeftLowerArm"]).length; m.e = m.a/.53
    def hueso(m, h, d): return m.pos[h] + m.G[h] @ (d*m.e)
    def en(m, l, que):
        s = 1 if l == "L" else -1; H = m.pos[("Left" if s > 0 else "Right") + "UpperArm"]; return getattr(m, que[0])(s, H, *que[1:])
    def cuelga(m, s, H, frente=0.): return H + V3(s*.075, -.05 - .25*frente, -.93 + .04*frente)*m.a, V3(-s*.05, -.16, -1.), V3(-s, .10, 0), V3(s*.45, 1., 0)
    def cuello(m, s, H, b=1):                               # b = de qué lado está la mordida
        q = m.hueso("UpperTorso", m.rig.real["Head"] - m.rig.real["UpperTorso"] + V3(b*.066, -.020, .020))
        if s == b: return q + m.T @ V3(s*.030, -.062, -.052)*m.e, m.T @ V3(-s*.10, .55, .80), m.T @ V3(-s*.92, .32, 0), m.T @ V3(s*.55, -.25, -1.)
        return q + m.T @ V3(-b*.062, -.072, -.028)*m.e, m.T @ V3(b*.78, .52, .30), m.T @ V3(-b*.42, .85, .05), m.T @ V3(s*.35, -.45, -1.)
    def garganta(m, s, H): q = m.hueso("UpperTorso", m.rig.real["Head"] - m.rig.real["UpperTorso"] + V3(0, -.070, -.004)); return q + m.T @ V3(s*.058, -.028, -.070)*m.e, m.T @ V3(-s*.42, .20, .86), m.T @ V3(-s*.50, .86, 0), m.T @ V3(s*.80, -.10, -.9)
    def vientre(m, s, H, alto=0., fuera=0.): q = m.pos["UpperTorso"] + m.T @ V3(s*.115, -.165 - fuera, -.020 + alto)*m.e; return q, m.T @ V3(-s*.93, -.18, -.14), m.T @ V3(-s*.05, 1., 0), m.T @ V3(s*1., .45, -.25)
    def cabeza(m, s, H): q = m.pos["Head"] + m.C @ V3(s*.108, -.030, .040)*m.e; return q, m.C @ V3(-s*.18, .22, .95), m.C @ V3(-s, .05, .05), m.C @ V3(s*1., -.55, -.10)
    def cara(m, s, H, baja=0.): q = m.pos["Head"] + m.C @ V3(s*.052, -.165, .010 - baja)*m.e; return q, m.C @ V3(-s*.06, .26, .95), m.C @ V3(-s*.05, 1., -.10), m.C @ V3(s*.75, -.20, -.9)
    def mira(m, s, H): q = m.pos["Head"] + m.C @ V3(s*.055, -.285, -.085)*m.e; return q, m.C @ V3(-s*.16, -.06, 1.), m.C @ V3(s*.05, 1., .05), m.C @ V3(s*.6, .1, -1.)
    def empuja(m, s, H, x=.55, y=-.55, z=-.05): return H + m.T @ V3(s*x, y, z)*m.a, m.T @ V3(s*.25, -.55, .65), m.T @ V3(s*.45, -.90, 0), m.T @ V3(s*.7, .5, -.6)
    def busca(m, s, H, x=.42, z=-.62): return H + m.T @ V3(s*x, -.22, z)*m.a, m.T @ V3(s*.35, -.55, -.60), m.T @ V3(0, -.25, -1.), m.T @ V3(s*.8, .7, .1)     # manotea para no caerse
    def piso(m, s, H, x=.24, y=-.80): return V3(s*x, y, .105), V3(s*.12, -.95, -.30), V3(0, -.18, -1.), V3(s*.80, .60, .30)
    def codo(m, s, H, x=.20, y=-.80): return V3(s*x, y, .060), V3(-s*.18, -.97, -.02), V3(0, 0, -1.), V3(s*.45, .55, -.75)
    def suelta(m, s, H, x=.26, y=-1.02): return V3(s*x, y, .050), V3(-s*.30, -.95, -.06), V3(0, -.05, -1.), V3(s*1., .25, .02)
    def frente(m, s, H, z=-.10): return H + V3(s*.03, -.90, z)*m.a, V3(0, -.72, -.62), V3(0, -.55, -.80), V3(s*.45, .15, -1.)
    def abre(m, s, H, z=-.42): return H + m.T @ V3(s*.66, .02, z)*m.a, m.T @ V3(s*.42, -.62, -.45), m.T @ V3(-s*.15, -.90, .30), m.T @ V3(s*.35, 1., -.25)
    def cadera(m, s, H): return H + V3(s*.20, -.16, -.80)*m.a, V3(-s*.10, -.62, -.72), V3(-s*.75, .35, -.4), V3(s*.70, 1., .10)
    def hombro(m, s, H, l="L"): k = 1 if l == "L" else -1; q = m.pos[("Left" if k > 0 else "Right") + "UpperArm"] + m.T @ V3(-k*.012, -.092, .030)*m.e; return q + m.T @ V3(-k*.062, -.018, -.034)*m.e, m.T @ V3(k*.66, .56, .42), m.T @ V3(-k*.10, .86, -.42), m.T @ V3(s*.45, -.45, -1.)
    def ofrece(m, s, H, x=.12, z=-.36): return H + m.T @ V3(s*x, -.72, z)*m.a, m.T @ V3(-s*.05, -.95, .05), m.T @ V3(0, -.05, 1.), m.T @ V3(s*.35, .55, -.9)     # el brazo estirado, con la palma arriba
    def celular(m, s, H): return m.pos["UpperTorso"] + m.T @ V3(s*.075, -.330, .165)*m.e, m.T @ V3(-s*.30, -.38, .85), m.T @ V3(-s*.25, .95, .30), m.T @ V3(s*.70, .25, -1.)
    def oido(m, s, H): q = m.pos["Head"] + m.C @ V3(s*.118, -.045, -.060)*m.e; return q, m.C @ V3(-s*.10, .28, .95), m.C @ V3(-s, .10, .05), m.C @ V3(s*.75, -.65, -.6)
    def escribe(m, s, H, x=0., z=.20): return H + m.T @ V3(-s*.10 + x, -.84, z)*m.a, m.T @ V3(-s*.10, -.62, .70), m.T @ V3(-s*.55, -.70, -.25), m.T @ V3(s*.75, .15, -.9)
    def puerta(m, s, H, x=.22, z=1.32, lejos=0., y=-.62): return V3(s*x, y + .05 + lejos, z)*m.e, V3(s*.12, -.12, 1.), V3(0, -1., -.05), V3(s*.85, .35, -.8)          # la palma contra una puerta o una reja que está enfrente
    def tendida(m, s, H, x=.42, y=-.40, fx=.45, fy=-.85, palma=-1): return V3(s*x, y, .042), V3(s*fx, fy, -.03), V3(0, 0, palma), V3(s*1., .25, .18)      # el brazo tirado en el piso
    def suelo(m, s, H, x=.14, y=-.40, z=.11): return V3(s*x, y, z)*m.e, V3(s*.10, -.42, -.90), V3(-s*.35, .55, -.45), V3(s*.85, .60, .10)                  # la mano que cuelga hasta casi tocar el piso
    def rodilla(m, s, H, sube=.075): q = m.pos[("Left" if s > 0 else "Right") + "LowerLeg"] + V3(s*.012, .020, sube)*m.e; return q, V3(-s*.10, -.80, -.45), V3(0, .15, -1.), V3(s*.90, .55, .10)
    def amarradas(m, s, H): q = (m.pos["LeftLowerLeg"] + m.pos["RightLowerLeg"])*.5; return q + V3(s*.044, .045, .080)*m.e, V3(-s*.12, -.80, -.55), V3(-s*.72, .10, -.68), V3(s*.90, .55, -.15)      # muñecas juntas, descansando en las rodillas
    def abraza(m, s, H):                                    # las dos manos juntas alrededor de las espinillas
        a, b = [(m.pos[k + "LowerLeg"]*.62 + m.pos[k + "Foot"]*.38) for k in ("Left", "Right")]; q = (a + b)*.5; return q + V3(s*.052, -.098 - .022*(s < 0), .012*s)*m.e, V3(-s*.97, .10, -.12), V3(0, 1., .05), V3(s*1., .15, -.30)
    def mano(m, s, H, x=0., y=-.50, z=1., d=(0, -.8, -.5), n=(0, -.2, -1.), polo=(.8, .4, -.6)): return V3(s*x, y, z)*m.e, V3(s*d[0], d[1], d[2]), V3(s*n[0], n[1], n[2]), V3(s*polo[0], polo[1], polo[2])      # donde se diga
    def sobre(m, s, H, hueso, p, d=(0, -.8, -.5), n=(0, -.2, -1.), polo=(.8, .4, -.6)):      # pegada a algo que lleva otro hueso (p, d y n en la pose de reposo)
        G = m.G[hueso]; return m.pos[hueso] + G @ (Vector(p) - m.rig.real[hueso]), G @ Vector(d), G @ Vector(n), V3(s*polo[0], polo[1], polo[2])
    def pierna(m, s, H, l="R"): k = 1 if l == "L" else -1; q = m.pos[("Left" if k > 0 else "Right") + "UpperLeg"] + V3(k*.02 + s*.055, -.20, -.12)*m.e; return q, V3(-s*.25, -.55, -.75), V3(-s*.75, .55, -.2), V3(s*.9, .5, 0)

# ------------------------------------------------------------------------------------------------ la escena
class Escena:
    lado = 1                                                # de qué lado está la mordida (+1 = su izquierda)
    dura, dura2 = 7.0, 5.0
    DE_PIE = dict(x=0., y=0., h=.985, pel=0., pel_l=0., pel_g=0., tor=2., tor_l=0., tor_g=0., cab=0., cab_l=0., cab_g=0., lx=0., ly=-.05, lz=0., lp=0., lg=-9., rx=0., ry=.07, rz=0., rp=0., rg=11., tiembla=0., resp=1., L=("cuelga",), R=("cuelga",))
    TIRADO = dict(x=0., y=-.30, h=.465, pel=84., pel_l=0., pel_g=0., tor=43., tor_l=0., tor_g=0., cab=-34., cab_l=0., cab_g=38., lx=0., ly=.24, lz=0., lp=70., rx=0., ry=.30, rz=0., rp=70., tiembla=0., resp=0., L=("suelta", .30, -.92), R=("suelta", .27, -1.02))

    donde = "cuello"                                        # cuello | brazo | pierna
    def dedos(e, cual, t): return None                      # cuánto cierra la mano derecha (solo quien trae los dedos con hueso)
    # ---- lo que le pasa a la persona: (segundo, lo que cambia)
    def ataque(e): return getattr(e, "en_" + e.donde)()
    def en_brazo(e):
        """mete el antebrazo y ahí se lo agarran; se zafa de un tirón y se lo aprieta con la otra mano"""
        b = e.lado; o, w = ("L", "R") if b > 0 else ("R", "L")
        return [(.42, dict(cab_g=22*b)), (.80, {"cab_g": 30*b, "tor_g": 8*b, "tor": -4., "cab": -4., o: ("empuja", .15, -.62, .10)}), (.98, {"tor": 10., "tor_g": 20*b, "h": .95, "y": -.05, "cab": 10., "tiembla": .7, o: ("empuja", .28, -.74, -.05), w: ("busca",)}), (1.26, {"tor": -4., "tor_g": 12*b, "cab": -12., "tiembla": 1., o: ("empuja", .20, -.60, .08), w: ("empuja", .05, -.62, .05)}), (1.52, {"tor": 16., "tor_g": 24*b, "cab": 14., o: ("empuja", .34, -.74, -.10)}),
                (1.74, {"tor": -8., "tor_g": -10*b, "y": .12, "ry": .24, "rz": .05, "rp": 14., "cab": -8., "tiembla": .3, o: ("vientre", .10, .10), w: ("empuja", .30, -.40, .05)}), (1.96, {"ry": .34, "rz": 0., "rp": 0., "y": .19, "tor_g": 0., "tor": 8., w: ("vientre", .09, .15)}), (2.20, dict(ly=.14, cab=24., cab_g=6*b, tor=12.)), (2.66, dict(cab=26., tiembla=.25))]
    def en_pierna(e):
        """la muerden abajo, por atrás: se va de boca, patea para zafarse y se queda cojeando"""
        b = e.lado; k = "l" if b > 0 else "r"
        return [(.40, dict(cab_g=16*b, cab=10.)), (.80, {k + "y": .20, k + "z": .05, k + "p": 26., "tor": 26., "cab": -18., "h": .955, "y": -.05, "L": ("busca", .50, -.45), "R": ("busca", .50, -.45), "tiembla": .5}), (1.05, {k + "y": .34, k + "z": .12, k + "p": 48., "tor": 34., "tor_g": 26*b, "cab": 16., "cab_g": 44*b, "tiembla": .9}), (1.28, {k + "y": .22, k + "z": .22, k + "p": 30., "tor": 22., "cab": 20.}), (1.44, {k + "y": .42, k + "z": .10, k + "p": 50., "tor": 30.}),
                (1.72, {k + "y": .10, k + "z": .06, k + "p": 14., "tor": 14., "tor_g": 6*b, "cab_g": 10*b, "tiembla": .3, "L": ("busca",), "R": ("busca",)}), (1.92, {k + "y": .02, k + "z": 0., k + "p": 20., "h": .93, "pel_l": -6*b, "tor_l": 5*b}), (2.24, {"tor": 34., "cab": 26., "h": .90, "L": ("pierna", "L" if b > 0 else "R"), "R": ("pierna", "L" if b > 0 else "R")}), (2.70, dict(cab=30., tiembla=.3))]
    def en_cuello(e):
        """la mordida que no vio venir"""
        b = e.lado; o, w = ("L", "R") if b > 0 else ("R", "L")
        return [(.45, dict(cab_g=34*b)), (.82, dict(cab_g=52*b, tor_g=10*b, cab_l=0.)), (.96, {"cab_g": 10*b, "cab_l": -30*b, "tor_l": -15*b, "pel_l": -4*b, "tor": 6., "h": .955, o: ("empuja",), w: ("empuja", .10, -.62, .10), "tiembla": .35}),
                (1.28, {"tor_l": -19*b, "cab": -14., "tor": 9., "h": .945, w: ("cuello", b), "tiembla": .8}), (1.55, {"tor_l": 5*b, "tor_g": -16*b, "cab_l": -12*b, "cab": 8., "y": .10, "ry": .24, "rz": .05, "rp": 14., "tiembla": .3}), (1.76, dict(ry=.34, rz=0., rp=0., y=.17)), (2.00, {"ly": .08, "lz": .05, "lp": 14., "y": .22, "tor_g": -6*b, w: ("mira",), o: ("cuello", b)}), (2.16, dict(ly=.20, lz=0., lp=0., cab=20., cab_g=-8*b)), (2.62, dict(cab=23., cab_l=-4*b, tiembla=.25))]
    def mareo(e):
        b = e.lado; o, w = ("L", "R") if b > 0 else ("R", "L")
        return [(3.02, {"pel_l": 5*b, "tor_l": 8*b, "cab_l": 15*b, "cab": 6., "tor_g": 0., "h": .955, "x": .05*b, w: ("busca",)}), (3.42, dict(pel_l=-6*b, tor_l=-10*b, cab_l=-14*b, cab=14., x=-.05*b, tor=12., h=.945))]
    def fiebre(e): return [(3.84, dict(pel_l=0., tor_l=0., cab_l=0., pel=17., tor=36., cab=20., h=.90, x=0., tiembla=.4, L=("vientre",), R=("vientre", .07))), (4.06, dict(tor=52., cab=36., h=.865)), (4.26, dict(tor=39., cab=12.)), (4.48, dict(tor=57., cab=38., h=.82, tiembla=.6))]
    def caida(e): return [(4.86, dict(h=.60, y=-.18, pel=16., tor=34., cab=14., lp=52., rp=52., L=("busca",), R=("busca",))), (5.00, dict(h=.525, y=-.32, lp=70., rp=70., pel=30., tor=40.)), (5.20, dict(pel=54., tor=30., cab=8., L=("piso",), R=("piso", .25, -.84)))]
    def convulsiones(e): return [(5.44, dict(tor=4., cab=-36., tiembla=1.)), (5.62, dict(tor=46., cab=36., tor_l=8., pel=60.)), (5.80, dict(tor=0., cab=-42., tor_l=-10., pel=50.)), (5.98, dict(tor=44., cab=30., tor_g=12., pel=62., R=("codo", .20, -.92))), (6.16, dict(tor=10., cab=-26., tor_g=-8.))]
    def muerte(e): return [(6.46, {**e.TIRADO, "cab_g": 12., "h": .47}), (e.dura, dict(e.TIRADO))]
    def claves_contagio(e): return [(0., {}), *e.ataque(), *e.mareo(), *e.fiebre(), *e.caida(), *e.convulsiones(), *e.muerte()]

    # ---- ya infectado
    def tirones(e): return [(.60, {}), (.70, dict(cab_g=8., tor_l=6., cab=-44.)), (.82, dict(cab_g=34., tor_l=0., cab=-34.)), (1.14, {}), (1.24, dict(tor_g=-14., cab_l=16., cab=-46., tor=34.)), (1.36, dict(tor_g=0., cab_l=0., cab=-30., cab_g=20., tor=42.))]
    def alzarse(e): return [(1.75, dict(pel=62., tor=14., cab=34., cab_g=0., h=.52, tiembla=.5, L=("piso", .25, -.86), R=("piso", .26, -.90))), (2.20, dict(pel=84., tor=34., cab=40., h=.68, y=-.20, ly=.10, lz=.06, lp=36.)), (2.46, dict(ly=-.10, lz=0., lp=0., h=.74, y=-.10)), (2.72, dict(ry=.10, rz=.06, rp=26., h=.80, y=-.03, L=("cuelga", .4), R=("cuelga", .4))), (2.92, dict(ry=.07, rz=0., rp=0., y=0., h=.88, pel=58., tor=54., cab=46.))]
    def desdobla(e, j): return [(3.24, dict(pel=30., tor=50., cab=48., h=.93, tiembla=.3)), (3.44, dict(pel=12., tor=30., cab=52., cab_l=12., h=.95)), (3.64, dict(pel=4., tor=j + 8., cab=44., cab_l=20.))]
    def ruge(e, j): return [(3.80, dict(cab=-24., cab_l=0., tor=j - 6.)), (4.02, dict(tor=-10., cab=-36., h=.955, tiembla=1., L=("abre",), R=("abre", -.38))), (4.48, dict(tor=-8., cab=-32., tiembla=1.))]
    def acaba(e, j): return [(e.dura2, dict(tor=j, cab=0., h=.97, pel=0., tiembla=.2, resp=1., L=("cuelga", .35), R=("cuelga", .30)))]
    def claves_despertar(e, j): return [(0., dict(e.TIRADO)), *e.tirones(), *e.alzarse(), *e.desdobla(j), *e.ruge(j), *e.acaba(j)]

    # ---- de claves a movimiento
    @staticmethod
    def curvas(claves, base, vuelta=0.):
        """vuelta = segundos que dura si se repite: la curva sigue derecho al volver a empezar"""
        T, K, a = [], [], dict(base)
        for t, d in claves: a = {**a, **d}; T.append(t); K.append(dict(a))
        n = [k for k in base if k not in ("L", "R")]; T = np.array(T); Y = np.array([[k[x] for x in n] for k in K]); f = PchipInterpolator(np.r_[T[-2] - vuelta, T, T[1] + vuelta], np.vstack([Y[-2], Y, Y[1]])) if vuelta else PchipInterpolator(T, Y); return T, K, n, f
    def movimiento(e, Es, rig, cual):
        return e.anima(Es, rig, e.claves_contagio() if cual == "contagio" else e.claves_despertar(Es.joroba), e.dura if cual == "contagio" else e.dura2, e.DE_PIE, rompe=cual == "despertar", dedos=lambda t: e.dedos(cual, t))
    def anima(e, Es, rig, claves, dur, base, rompe=False, dedos=None, ciclo=False):
        T, K, n, f = e.curvas(claves, base, dur if ciclo else 0.); h0 = rig.cab["LeftUpperLeg"].z; esc = h0/.90
        def fn(u):
            t = u*dur; p = dict(zip(n, f(min(t, T[-1])))); q = p["tiembla"]; C = mv.Cuerpo(rig, Es); C.raiz = Vector((p["x"]*esc + .006*q*temblor(t, 1), p["y"]*esc, p["h"]*h0 - h0)); re = p["resp"]*math.sin(PI2*t*.42)
            C.gira("LowerTorso", ax=p["pel"] + 2.*q*temblor(t, 2), ay=p["pel_l"], az=p["pel_g"]); C.gira("UpperTorso", ax=p["tor"] + 1.2*re + 5.*q*temblor(t, 3), ay=p["tor_l"] + 3.*q*temblor(t, 4), az=p["tor_g"] + 3.*q*temblor(t, 5)); C.cabeza(p["cab"] - .8*re + 7.*q*temblor(t, 6), p["cab_l"] + 5.*q*temblor(t, 7), p["cab_g"] + 4.*q*temblor(t, 8))
            for l in "LR":
                k = l.lower(); a = math.radians(p[k + "p"]); B = rig.tobillo[l]; z0, y0 = B.z, .135*esc; C.pies[l] = (Vector((B.x + (1 if l == "L" else -1)*p[k + "x"]*esc, B.y + p[k + "y"]*esc + (y0*math.cos(a) - z0*math.sin(a)) - y0, p[k + "z"]*esc + z0*math.cos(a) + y0*math.sin(a))), R(p[k + "p"], 0, p[k + "g"]))
                if "kz" in p: C.rodilla[l] = ((1 if l == "L" else -1)*p["kx"], -.30, p["kz"])      # sentado: hacia dónde quedan las rodillas
            ro = getattr(Es, "pierna_rota", None); Es.pierna_rota = None; po = C.pose(); Es.pierna_rota = ro
            if ro:                                          # la pierna que no se dobla hacia ahí: truena y se va de lado conforme carga el peso
                w_ = suave(min(1., max(0., (p["h"] - .66)/.22))) if rompe else 0.; l, polo, hunde, yaw = ro
                if w_: F, M_ = po["pies"][l]; d0 = M_ @ Vector((0, -1, 0)); po["rodilla"] = {**po["rodilla"], l: tuple(d0*(1 - w_) + Vector(polo)*w_)}; po["pies"][l] = (F, M_ @ R(0, 0, yaw*w_)); po["raiz"] = Vector(po["raiz"]) + Vector((0, 0, -hunde*w_))
            q_ = dedos(t) if dedos else None
            if q_ is not None and "RightDedo0" in rig.orden:
                for i in range(5): d_ = (rig.cola[f"RightDedo{i}"] - rig.cab[f"RightDedo{i}"]).normalized(); po["D"][f"RightDedo{i}"] = Matrix.Rotation(math.radians((78 if i < 4 else 45)*q_), 3, d_.cross(Vector((.788, 0, -.616))).normalized())
            rig.resolver({**po, "manos": None}); M = Manos(rig, rig.ult[0], rig.ult[1]); i = max(0, min(len(T) - 2, int(np.searchsorted(T, t, "right")) - 1)); w = suave(min(1., max(0., (t - T[i])/(T[i + 1] - T[i])))); po["manos"] = {}
            for l in sorted("LR", key=lambda l: "sobre" in (K[i][l][0], K[i + 1][l][0])):      # la que se apoya en lo que trae la otra mano va después
                if "sobre" in (K[i][l][0], K[i + 1][l][0]) and po["manos"]: rig.resolver({**po, "manos": dict(po["manos"])}); M = Manos(rig, rig.ult[0], rig.ult[1])
                A, B_ = M.en(l, K[i][l]), M.en(l, K[i + 1][l]); m = [a*(1 - w) + b*w for a, b in zip(A, B_)]; ru = Vector((temblor(t, 9 + (l == "L")), temblor(t, 12 + (l == "L")), .5*temblor(t, 15)))*(.018*q*(0 if K[i][l][0] in ("piso", "codo", "suelta", "tendida", "suelo", "puerta") else 1)); po["manos"][l] = dict(p=m[0] + ru, d=uni(m[1]), n=uni(m[2]), polo=uni(m[3]))
            return po
        return fn, round(dur*30)

def mezcla_poses(rig, a, b, w):
    """pose intermedia entre dos: el tronco y los brazos por giros, los pies por su lugar en el piso"""
    if w <= 0: return a
    if w >= 1: return b
    a, b = rig.sin_manos(a), rig.sin_manos(b); q = lambda A, B: A.to_quaternion().slerp(B.to_quaternion(), w).to_matrix(); I = Matrix.Identity(3); D = {k: q(a["D"].get(k, I), b["D"].get(k, I)) for k in set(a["D"]) | set(b["D"])}; P = {l: (Vector(a["pies"][l][0]).lerp(Vector(b["pies"][l][0]), w), q(a["pies"][l][1], b["pies"][l][1])) for l in "LR"}
    ro = {}
    for l in "LR": x, y = (Vector(z.get("rodilla", {}).get(l) or z["pies"][l][1] @ Vector((0, -1, 0))) for z in (a, b)); ro[l] = tuple(x*(1 - w) + y*w)
    ea, eb = a.get("escala", {}), b.get("escala", {}); return dict(raiz=Vector(a["raiz"]).lerp(Vector(b["raiz"]), w), D=D, manos=None, pies=P, rodilla=ro, escala={k: ea.get(k, 1.)*(1 - w) + eb.get(k, 1.)*w for k in set(ea) | set(eb)})
def entre(rig, fn, quieto, dur, dur_q, entra=0., sale=0.):
    """empieza y/o acaba en su reposo: así no brinca al cambiar de animación"""
    def f(u):
        t = u*dur; w = 1.
        if entra: w = min(w, suave(min(1., t/entra)))
        if sale: w = min(w, suave(min(1., max(0., dur - t)/sale)))
        return fn(u) if w >= 1 else mezcla_poses(rig, quieto(((t if t < dur/2 or not sale else t - dur)/dur_q) % 1.), fn(u), w)
    return f
def hacia(rig, fn, meta, desde=.86):
    """el final de fn se va acomodando hasta quedar en el primer cuadro de otra animación"""
    def f(u): w = suave(min(1., max(0., (u - desde)/(1 - desde)))); return mezcla_poses(rig, fn(u), meta(0.), w) if w else fn(u)
    return f

# ------------------------------------------------------------------------------------------------ cada quien
class DeCorredor(Escena):
    """Daniela: la agarran de la pantorrilla a media carrera; al despertar brinca de golpe y queda lista para salir disparada"""
    donde, dura2 = "pierna", 4.0
    def mareo(e): return [(3.05, dict(tor=16., cab=-6., pel_l=3., tor_l=0., h=.94, L=("busca",), R=("cadera",), ly=-.02, lp=0.)), (3.40, dict(tor=24., cab=20., cab_l=10., tor_l=-6., h=.93, pel_l=0.))]
    def convulsiones(e): return [(5.36, dict(tor=2., cab=-40., tiembla=1.4)), (5.48, dict(tor=48., cab=38., tor_l=10.)), (5.60, dict(tor=0., cab=-44., tor_l=-12.)), (5.72, dict(tor=46., cab=36., tor_g=14.)), (5.84, dict(tor=2., cab=-40., tor_g=-12.)), (5.98, dict(tor=44., cab=30., R=("codo", .20, -.92))), (6.16, dict(tor=8., cab=-20., tor_g=0.))]
    def alzarse(e): return [(1.62, dict(pel=78., tor=6., cab=-20., cab_g=0., h=.56, tiembla=1., L=("piso", .22, -.80), R=("piso", .24, -.84))), (1.90, dict(h=.74, pel=66., tor=8., cab=-34., ly=-.20, lp=10., y=-.16)), (2.12, dict(h=.90, pel=20., tor=22., cab=-10., ry=.26, rp=20., y=-.06, L=("cadera",), R=("busca",)))]
    def desdobla(e, j): return [(2.32, dict(tor=30., cab=26., cab_g=30.)), (2.44, dict(cab_g=-34., cab_l=10.)), (2.58, dict(cab_g=16., cab_l=0.))]
    def ruge(e, j): return [(2.80, dict(tor=6., cab=-30., cab_g=0., h=.94, tiembla=1.2, L=("abre", -.55), R=("abre", -.55))), (3.30, dict(tor=10., cab=-34.))]
    def acaba(e, j): return [(e.dura2, dict(tor=j + 4., pel=4., cab=0., h=.95, ly=-.10, ry=.12, rp=0., tiembla=.3, resp=1., L=("cadera",), R=("cadera",)))]
class DeBata(Escena):
    """la doctora Paredes: se rasguña la cara con los guantes puestos hasta que las uñas los rompen; despierta mirándose las garras"""
    lado = -1; dura2 = 5.4
    def fiebre(e): return [(3.84, dict(pel_l=0., tor_l=0., cab_l=0., pel=8., tor=22., cab=24., h=.93, x=0., tiembla=.5, L=("cabeza",), R=("cabeza",))), (4.08, dict(tor=14., cab=-22., L=("cara",), R=("cara",), tiembla=.9)), (4.34, dict(tor=36., cab=30., h=.90, L=("cara", .05), R=("cara", .06))), (4.52, dict(tor=44., cab=34., h=.84, L=("cara", .02), R=("cara", .02)))]
    def ruge(e, j): return [(3.86, dict(cab=14., cab_l=8., tor=j, L=("mira",), R=("mira",))), (4.42, dict(cab=17., cab_l=-10., tiembla=.3)), (4.62, dict(cab=-22., cab_l=0., tor=-4., L=("abre", -.30), R=("abre", -.26), tiembla=1.))]
class DeGuardia(Escena):
    """Don Ramiro: detiene la mordida con el antebrazo, la pierna derecha le truena y cae de lado; se para sobre la pierna rota"""
    def ataque(e): return [(.40, dict(cab_g=20.)), (.70, dict(cab_g=8., tor_g=-6., L=("empuja", .12, -.70, .12), R=("empuja", .20, -.45, -.20))), (.92, dict(tor=-8., y=.08, h=.95, tiembla=.6, cab=6.)), (1.20, dict(tor=8., cab=16., tiembla=1., L=("empuja", .02, -.52, .02), R=("empuja", .05, -.58, .00))), (1.50, dict(tor=-10., tor_g=16., cab=-8., y=.16, L=("empuja", .50, -.40, .05), R=("empuja", .15, -.80, .05), tiembla=.4)), (1.78, dict(tor=6., tor_g=0., cab=18., R=("vientre", .10), L=("vientre", .16, .06), tiembla=.3)), (2.30, dict(cab=22.))]
    def mareo(e): return [(2.62, dict(ry=.24, rz=.05, rp=10.)), (2.80, dict(ry=.32, rx=.07, rz=0., rp=0., rg=55., h=.93, tor_l=-12., pel_l=-8., cab=-16., x=-.04, R=("pierna", "R"), L=("busca",), tiembla=.9)), (3.20, dict(tor=26., tor_l=-16., cab=24., h=.88, L=("pierna", "R")))]
    def fiebre(e): return [(3.70, dict(tor=38., cab=30., h=.83, tor_l=-14.)), (4.00, dict(tor=24., cab=-18., tiembla=.9)), (4.40, dict(tor=46., cab=32., h=.78, tor_l=-8., pel_l=-4.))]
    def muerte(e): return [(6.50, {**e.TIRADO, "cab_g": 0., "pel_l": 0., "tor_l": 0., "rg": 11., "rx": 0., "x": 0.}), (e.dura, {**e.TIRADO, "rg": 11., "rx": 0.})]
class DeEco(Escena):
    """se le cierra la garganta: se la aprieta con las dos manos hasta el final; despierta ladeando la cabeza, como quien oye"""
    donde = "brazo"
    def mareo(e): return [(3.10, dict(pel_l=4., tor_l=6., cab_l=10., cab=-10., h=.955, L=("garganta",), R=("garganta",), tor_g=0., tiembla=.4)), (3.46, dict(pel_l=-4., tor_l=-6., cab_l=-10., cab=-24.))]
    def fiebre(e): return [(3.80, dict(pel_l=0., tor_l=0., cab_l=0., tor=8., cab=-34., h=.93, tiembla=.8)), (4.10, dict(tor=34., cab=28., h=.88)), (4.32, dict(tor=16., cab=-20.)), (4.52, dict(tor=42., cab=30., h=.82))]
    def caida(e): return [(4.88, dict(h=.60, y=-.18, pel=8., tor=20., cab=-10., lp=52., rp=52.)), (5.02, dict(h=.525, y=-.32, lp=70., rp=70., pel=14., tor=14., cab=-26.))]
    def convulsiones(e): return [(5.30, dict(pel=26., tor=36., cab=30., tiembla=1.2)), (5.52, dict(pel=10., tor=-6., cab=-40.)), (5.72, dict(pel=30., tor=38., cab=34., tor_l=8.)), (5.92, dict(pel=16., tor=0., cab=-36., tor_l=-8.)), (6.14, dict(pel=48., tor=34., cab=20., tor_l=0., L=("garganta",), R=("piso", .22, -.80)))]
    def ruge(e, j): return [(3.86, dict(cab=6., cab_l=28., tor=j)), (4.20, dict(cab_l=30., cab_g=14., tiembla=.1)), (4.40, dict(cab_l=-26., cab_g=-12.)), (4.70, dict(cab_l=-24.))]
class DeVientre(Escena):
    """lo que crece por dentro: las manos no sueltan la panza; cae sentado sobre los talones y se arquea hacia atrás (Caminante y Crisol)"""
    donde, lado, dura2 = "brazo", -1, 5.6
    def mareo(e): b = e.lado; return [(3.02, dict(pel_l=5*b, tor_l=7*b, cab_l=10*b, cab=14., tor_g=0., h=.955, L=("vientre", -.02, .02), R=("vientre", .06, .02))), (3.42, dict(pel_l=-5*b, tor_l=-8*b, cab_l=-8*b, cab=26., tor=14., h=.94))]
    def fiebre(e): return [(3.84, dict(pel_l=0., tor_l=0., cab_l=0., pel=-6., tor=-10., cab=-14., h=.93, x=0., tiembla=.5, L=("vientre", 0., .03), R=("vientre", .07, .03))), (4.14, dict(pel=12., tor=34., cab=30., h=.88)), (4.44, dict(pel=-4., tor=-8., cab=-24., h=.86, tiembla=.9))]
    def caida(e): return [(4.86, dict(h=.60, y=-.18, pel=6., tor=16., cab=10., lp=52., rp=52., L=("busca",), R=("busca",))), (5.02, dict(h=.525, y=-.32, lp=70., rp=70., pel=4., tor=20., L=("vientre", -.02, .05), R=("vientre", .05, .05)))]
    def convulsiones(e): return [(5.30, dict(h=.46, y=-.24, pel=-8., tor=-22., cab=-34., tiembla=1.1)), (5.54, dict(tor=16., cab=26.)), (5.78, dict(tor=-28., cab=-40., tor_l=6.)), (6.00, dict(tor=20., cab=28., tor_l=-6., pel=10.)), (6.18, dict(pel=46., tor=30., cab=16., tor_l=0., h=.47, y=-.30, R=("piso", .24, -.80), L=("piso", .24, -.78)))]
    def alzarse(e): return [(1.75, dict(pel=60., tor=10., cab=24., cab_g=0., h=.52, tiembla=.5, L=("piso", .28, -.80), R=("piso", .28, -.84))), (2.30, dict(pel=40., tor=22., cab=26., h=.60, y=-.16, ly=-.14, lz=.05, lp=20., L=("pierna", "L"))), (2.70, dict(lz=0., lp=0., ly=-.20, h=.66)), (3.20, dict(h=.84, y=-.04, pel=26., tor=30., cab=30., rp=30., ry=.12, R=("vientre", 0., .05))), (3.50, dict(rp=0., ry=.08, y=0., h=.92, ly=-.08))]
    def desdobla(e, j): return [(3.80, dict(pel=6., tor=j + 10., cab=34., cab_l=10., h=.95, L=("cadera",)))]
    def ruge(e, j): return [(4.10, dict(tor=j - 14., cab=-26., cab_l=0., tiembla=.8, L=("abre", -.60), R=("vientre", 0., .06))), (4.70, dict(tor=j - 10., cab=-30., tiembla=1.))]
class DeGancho(Escena):
    """los brazos se le estiran: los avienta al frente una y otra vez; ya no se vuelve a parar en dos pies (despierta en cuadrupedo.py)"""
    def fiebre(e): return [(3.84, dict(pel_l=0., tor_l=0., cab_l=0., pel=14., tor=30., cab=6., h=.90, x=0., tiembla=.5, L=("cabeza",), R=("cabeza",))), (4.14, dict(tor=48., cab=30., h=.86, L=("empuja", .20, -.80, -.30), R=("empuja", .20, -.80, -.30))), (4.40, dict(tor=36., cab=-10., tiembla=1.))]
    def convulsiones(e): return [(5.44, dict(tor=4., cab=-36., tiembla=1., L=("piso", .40, -1.02))), (5.62, dict(tor=44., cab=30., pel=60., R=("piso", .40, -1.02))), (5.80, dict(tor=-4., cab=-42., pel=50., L=("piso", .30, -1.12))), (5.98, dict(tor=40., cab=26., pel=60., R=("piso", .32, -1.12))), (6.16, dict(tor=10., cab=-26.))]
class DeAlfa(Escena):
    """el que contaba: no pelea ni grita. Se sienta en los talones, deja de respirar y abre los ojos; se para derecho y empieza a contar"""
    dura2 = 5.6
    donde = "brazo"
    SENTADO = dict(x=0., y=-.20, h=.40, pel=6., pel_l=0., pel_g=0., tor=20., tor_l=0., tor_g=0., cab=48., cab_l=0., cab_g=0., lx=0., ly=.24, lz=0., lp=74., rx=0., ry=.30, rz=0., rp=74., tiembla=0., resp=0., L=("pierna", "L"), R=("pierna", "R")); TIRADO = SENTADO
    def fiebre(e): return [(3.84, dict(pel_l=0., tor_l=0., cab_l=0., pel=6., tor=16., cab=26., h=.93, x=0., tiembla=.35, L=("cabeza",), R=("cabeza",))), (4.40, dict(tor=22., cab=34., h=.88))]
    def caida(e): return [(4.90, dict(h=.60, y=-.18, pel=8., tor=20., cab=30., lp=52., rp=52., L=("busca",), R=("busca",))), (5.08, dict(h=.525, y=-.32, lp=70., rp=70.))]
    def convulsiones(e): return [(5.40, dict(h=.42, y=-.21, pel=4., tor=12., cab=20., L=("pierna", "L"), R=("pierna", "R"), tiembla=.8)), (5.80, dict(cab=-16., tor=2., tiembla=.6)), (6.10, dict(cab=14., tiembla=.2))]
    def tirones(e): return [(1.00, {}), (1.10, dict(cab=40., cab_l=8.)), (1.24, dict(cab=48., cab_l=0.))]
    def alzarse(e): return [(1.90, dict(cab=-6., tor=6., h=.41)), (2.30, dict(cab=-4., h=.42)), (2.70, dict(h=.54, y=-.16, ly=-.16, lz=.05, lp=16., pel=10., tor=16.)), (3.00, dict(ly=-.22, lz=0., lp=0., h=.60, L=("pierna", "L"))), (3.50, dict(h=.88, y=-.05, pel=12., tor=16., cab=0., rp=26., ry=.12, L=("cuelga",), R=("cuelga",))), (3.80, dict(h=.985, y=0., rp=0., ry=.07, ly=-.05, pel=0., tor=2.))]
    def desdobla(e, j): return []
    def ruge(e, j): return [(4.20, dict(cab_g=22., cab_l=0.)), (4.70, dict(cab_g=-18.)), (5.10, dict(cab_g=0., R=("busca", .16, -.42)))]
    def acaba(e, j): return [(e.dura2, dict(tor=2., cab=0., h=.985, resp=1., R=("cuelga",)))]

class DeSaul(Escena):
    """Saúl: no lo mordieron, lo arañaron en el hombro. Pide la dosis, le toca la «1»: respira mejor un minuto… y luego se le arquea la espalda"""
    def ataque(e): return [(.30, dict(cab=18., tor=10., tiembla=.35, R=("hombro", "L"))), (.62, dict(cab=6.)), (.95, dict(cab=4., cab_g=30., tor=4., tiembla=.15, R=("ofrece",))), (1.20, dict(cab=-6., cab_g=36., tor=-2., tiembla=.45)), (1.42, dict(cab=8., cab_g=18., tiembla=.1, R=("vientre", -.02))),
                           (1.85, dict(cab=-14., cab_g=0., tor=-3., tiembla=0., resp=2.4, L=("cuelga",), R=("cuelga",))), (2.45, dict(cab=-6., tor=1.)), (2.80, dict(cab=3., tor=3., resp=1.))]
    def mareo(e): return [(2.98, dict(tiembla=.5, cab_l=8.)), (3.12, dict(cab_l=-6., tor=8., tiembla=.7)), (3.40, dict(tor=-20., cab=-36., cab_l=0., h=.955, tiembla=1.2, L=("abre", -.62), R=("abre", -.60)))]
    def fiebre(e): return [(3.70, dict(tor=-24., cab=-40., pel=-4.)), (3.92, dict(tor=36., cab=32., pel=14., h=.90, L=("vientre",), R=("vientre", .07))), (4.16, dict(tor=-14., cab=-38., pel=0., h=.90, L=("abre", -.55), R=("abre", -.58))), (4.46, dict(tor=52., cab=36., pel=14., h=.82, L=("vientre",), R=("vientre", .07), tiembla=.8))]
class DeCamila(Escena):
    """Camila: la última en salir del salón. Oye caer una silla, voltea y ya la tiene detrás; no suelta el celular. Al despertar se lleva la mano al oído, como si le estuvieran llamando"""
    lado = -1; dura2 = 5.6
    DE_PIE = {**Escena.DE_PIE, "cab": 14., "L": ("celular",), "R": ("empuja", .42, -.52, -.10)}
    def ataque(e): return [(.34, dict(cab=20.)), (.52, dict(cab=-2., cab_g=-58., tor_g=-20.)), (.74, dict(cab_g=-64., tor_g=-26., tiembla=.2)), (.90, dict(cab=-14., cab_g=-10., cab_l=30., tor=-13., tor_g=0., tor_l=8., h=.955, y=.05, tiembla=.9, R=("empuja", .50, -.25, .28), L=("empuja", .20, -.62, .08))), (1.24, dict(tor=10., tor_g=18., cab_l=24., cab=8., R=("cuello", -1), tiembla=1.)), (1.46, dict(tor=-10., tor_g=8., cab=-16.)),
                           (1.72, dict(tor=26., tor_g=-6., cab_l=6., cab=6., y=-.12, ly=-.26, lz=.05, lp=-8., tiembla=.4, L=("busca", .40, -.50))), (1.96, dict(ly=-.34, lz=0., lp=0., y=-.18, tor=20.)), (2.20, dict(ry=-.10, tor=10., tor_g=0., cab=22., cab_l=0., L=("celular",))), (2.66, dict(cab=26., tiembla=.25))]
    def mareo(e): return [(3.02, dict(pel_l=-5., tor_l=-8., cab_l=-15., cab=10., h=.955, x=-.04, L=("celular",))), (3.42, dict(pel_l=6., tor_l=10., cab_l=14., cab=20., x=.04, tor=14., h=.94))]
    def fiebre(e): return [(3.84, dict(pel_l=0., tor_l=0., cab_l=0., pel=12., tor=30., cab=26., h=.91, x=0., tiembla=.4, R=("vientre",))), (4.10, dict(tor=46., cab=34., h=.875)), (4.30, dict(tor=34., cab=10.)), (4.48, dict(tor=52., cab=36., h=.82, tiembla=.6))]
    def caida(e): return [(4.86, dict(h=.60, y=-.24, pel=16., tor=34., cab=14., ly=.0, ry=.16, lp=52., rp=52., L=("busca",), R=("busca",))), (5.02, dict(h=.525, y=-.32, ly=.24, ry=.30, lp=70., rp=70., pel=30., tor=40.)), (5.20, dict(pel=54., tor=30., cab=8., L=("piso",), R=("piso", .25, -.84)))]
    def ruge(e, j): return [(3.90, dict(cab=6., cab_l=14., tor=j, L=("oido",))), (4.45, dict(cab=4., cab_l=17., tiembla=.1)), (4.66, dict(cab_l=0., cab=-28., tor=-8., tiembla=1., L=("abre",), R=("abre", -.36))), (5.00, dict(tor=-8., cab=-30.))]
class DeOrtega(Escena):
    """el profesor Ortega: le abre la puerta a su alumno, dice su nombre y se le va encima. Lo primero que se mueve después son los dedos de su mano derecha, abriéndose y cerrándose"""
    dura2 = 5.8
    DE_PIE = {**Escena.DE_PIE, "R": ("empuja", .16, -.74, -.12)}
    def ataque(e): return [(.36, dict(tor=-2., R=("empuja", .22, -.50, -.30))), (.62, dict(cab=-3., tor=-3., R=("ofrece", .16, -.40))), (.86, dict(tor=-14., cab=-6., y=.10, ry=.26, rz=.05, rp=14., tiembla=.6, L=("empuja", .04, -.56, .10), R=("empuja", .06, -.58, .06))), (1.04, dict(ry=.36, rz=0., rp=0., y=.18, cab_l=-28., tor_l=-13., tor=-8., h=.955)), (1.30, dict(tor=4., cab=-12., tiembla=1.)), (1.52, dict(tor=-12., cab_l=-20., ly=.16, lz=.05, lp=14., y=.26)), (1.72, dict(ly=.30, lz=0., lp=0., y=.32, tor=2., tor_l=0., cab_l=-8., tiembla=.4, L=("cuello", 1), R=("busca", .60, -.48))),
                           (2.10, dict(tor=8., cab=14., cab_l=-6.)), (2.62, dict(cab=22., tiembla=.25))]
    def mareo(e): return [(3.02, dict(pel_l=5., tor_l=8., cab_l=13., cab=8., h=.955, x=.04, y=.30)), (3.42, dict(pel_l=-6., tor_l=-9., cab_l=-12., cab=16., x=-.04, tor=14., h=.94, R=("busca", .70, -.44)))]
    def fiebre(e): return [(3.84, dict(pel_l=0., tor_l=0., cab_l=0., pel=16., tor=32., cab=20., h=.90, x=0., y=.24, tiembla=.4, R=("vientre", .07))), (4.10, dict(tor=48., cab=34., h=.865)), (4.30, dict(tor=36., cab=12.)), (4.48, dict(tor=54., cab=36., h=.82, tiembla=.6))]
    def caida(e): return [(4.86, dict(h=.60, y=0., ly=.28, ry=.33, pel=16., tor=34., cab=14., lp=52., rp=52., L=("busca",), R=("busca",))), (5.02, dict(h=.525, y=-.20, lp=70., rp=70., pel=30., tor=40.)), (5.20, dict(y=-.32, ly=.24, ry=.30, pel=54., tor=30., cab=8., L=("piso",), R=("piso", .25, -.84)))]
    def tirones(e): return [(1.50, {}), (1.60, dict(cab_g=8., tor_l=6., cab=-44.)), (1.72, dict(cab_g=34., tor_l=0., cab=-34.))]
    def alzarse(e): return [(t + .35, d) for t, d in super().alzarse()]
    def desdobla(e, j): return [(t + .35, d) for t, d in super().desdobla(j)]
    def ruge(e, j): return [(4.24, dict(cab=-6., cab_l=6., tor=j - 4., R=("escribe", .16, .16))), (4.56, dict(cab_g=10., R=("escribe", -.10, .22))), (4.78, dict(cab=-26., cab_l=0., cab_g=0., tor=-10., tiembla=1., L=("abre",), R=("abre", -.38))), (5.20, dict(tor=-8., cab=-30.))]
    def dedos(e, cual, t):
        """0 = abiertos, 1 = cerrados"""
        if cual != "despertar": return 0.
        return max(0., math.sin(math.pi*(t - .15)/.56))**.8*(.15 < t < 1.62) if t < 1.7 else .25

ESCENAS = dict(saul_1=DeSaul, saul_2=DeSaul, camila_1=DeCamila, camila_2=DeCamila, ortega_1=DeOrtega, ortega_2=DeOrtega, corredor=DeCorredor, bata=DeBata, guardia=DeGuardia, eco=DeEco, caminante=DeVientre, crisol=DeVientre, gancho=DeGancho, alfa=DeAlfa)
def despierta_gancho(Es, rig):
    """las primeras sacudidas son las de todos, tirado en el piso; luego los brazos lo levantan y ya no hay quien lo pare en dos patas"""
    import cuadrupedo as CU
    e = DeGancho(); fa, n = e.movimiento(Es, rig, "despertar"); fb, _ = CU.despierta(Es, rig)
    def f(u): t = u*e.dura2; w = suave(min(1., max(0., (t - 1.35)/.75))); return mezcla_poses(rig, fa(u), fb(min(1., max(0., .16 + .84*(t - 1.35)/(e.dura2 - 1.35)))), w)
    return f, n
def escena(cid): return ESCENAS.get(cid.replace("_antes", ""), Escena)()
