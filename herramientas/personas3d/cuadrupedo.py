"""Movimientos en cuatro patas del Cazador de Gancho: el vientre casi roza el piso, los codos y las rodillas quedan arriba del lomo
y avanza a saltos en vez de correr. Mismo trato que movimientos.py: cada función regresa (pose en t, cuántos cuadros)."""
import math
from mathutils import Matrix, Vector
from anim import R, interp_poses
import movimientos as mv

PI2 = 2*math.pi
def s(x): return math.sin(PI2*x)
def c(x): return math.cos(PI2*x)
def suave(x, a=0., b=1.): t = min(1., max(0., (x - a)/(b - a))); return t*t*(3 - 2*t)
def pulso(t, m, a): return math.exp(-((t - m)/a)**2)

# postura agazapada. z = altura de la cadera; pel y tor = inclinación de cadera y pecho; manos y pies en metros (x hacia afuera, y hacia atrás)
BASE = dict(x=0., y=0., z=.33, pel=68., tor=10., giro=0., lado=0., rueda=0., cab=-62., cab_g=0., cab_l=0.,
            Lx=.54, Ly=-.70, Lz=0., Lc=0., Rx=.54, Ry=-.62, Rz=0., Rc=0.,             # manos: Lc = 0 apoyada en el piso, 1 = garra levantada
            lx=.45, ly=.14, lz=0., lp=34., rx=.45, ry=.23, rz=0., rp=34., len=0., inv=0., yace=0.)     # pies (l, r): lp = cuánto levanta el talón; len = lengua que se alza; inv = cuelga de cabeza; yace = la lengua tirada en el piso

def posa(E, rig, p, t=0., cuelga=1.):
    """parámetros -> pose del esqueleto"""
    C = mv.Cuerpo(rig, E); h0 = rig.cab["LeftUpperLeg"].z; C.raiz = Vector((p["x"], p["y"], p["z"] - h0))
    C.gira("LowerTorso", ax=p["pel"]); C.gira("LowerTorso", az=-p["giro"]*.45, ay=p["rueda"]); C.gira("UpperTorso", ax=p["tor"], ay=p["lado"]); C.gira("UpperTorso", ay=p["giro"]*.8); C.gira("Head", ax=p["cab"], ay=p["cab_g"]); C.gira("Head", az=p["cab_l"])
    for l, sx in (("L", 1), ("R", -1)):
        g = max(0., min(1., p[l + "c"])); m = Vector((sx*p[l + "x"] + p["x"]*.3, p[l + "y"] + p["y"]*.3, .125 + p[l + "z"])); d = Vector((sx*.16, -.93, -.34)).lerp(Vector((-sx*.12, -.72, -.10)), g).normalized(); n = Vector((0, .10, -1.)).lerp(Vector((-sx*.25, -.55, -.75)), g).normalized(); C.manos[l] = dict(p=m, polo=(sx*.80, .30, .75 - .5*g), d=d, n=n)
        q = l.lower(); a = math.radians(p[q + "p"]); y0, z0 = .135, .082; an = Vector((sx*p[q + "x"], p[q + "y"] + (y0*math.cos(a) - z0*math.sin(a)), p[q + "z"] + (z0*math.cos(a) + y0*math.sin(a)))); C.pies[l] = (an, R(p[q + "p"], 0, sx*-26)); C.rodilla[l] = (sx*.95, -.55, .55)
    inv, ya = p.get("inv", 0.), p.get("yace", 0.); inc = p["pel"] + p["tor"] + p["cab"]; u = p["len"]                         # la lengua cuelga a plomo y se mece; len la levanta
    for i, (a, b) in enumerate(((-inc*cuelga, 6), (-7, 9), (-9, 12), (-8, 16))): C.gira(f"Lengua{i + 1}", ax=a + (2 + 3*i)*s(t*2 - .12*i)*(1 - ya) - u*(26 - 4*i) + inv*(-88, -52, -14, -2)[i] + ya*(-80, 6, 9, 8)[i], ay=b*.55*s(t - .10*i + .2)*(1 - ya) + u*10*s(t*3 + .2*i) + ya*(10, 16, -14, -22)[i])
    return C.pose()

def quieto(E, rig, gesto=None, dur=4.0):
    """acecha: respira hondo, voltea la cabeza a tirones y tamborilea las garras"""
    def fn(t):
        r = s(t*2); mira = 26*suave(t, .10, .18) - 52*suave(t, .42, .50) + 26*suave(t, .80, .90); tic = 9*pulso(t, .30, .012) - 11*pulso(t, .335, .012) + 8*pulso(t, .66, .012); ta = max(0, s(t*8))*pulso(t, .56, .10)
        p = dict(BASE, z=BASE["z"] + .012*r + .02*pulso(t, .62, .08), x=.030*s(t), tor=BASE["tor"] + 3*r, giro=5*s(t), rueda=2*s(t), cab=BASE["cab"] + 3*r - 6*pulso(t, .62, .1), cab_g=mira*.8, cab_l=16*s(t + .1) + tic, Lz=.045*ta, Rz=.030*max(0, s(t*8 + .5))*pulso(t, .56, .10)); return posa(E, rig, p, t)
    return fn, round(dur*30)

def gatea(E, rig, gesto=None):
    """camina a cuatro patas: mano y pie contrarios van juntos; el lomo se menea como lagartija"""
    v = E.v_caminar; T = 1.05; be = .62; S = v*T*be
    def ciclo(f, y0, alza):
        f = f % 1.
        if f < be: return y0 - S/2 + S*f/be, 0., 0.
        u = (f - be)/(1 - be); return y0 + S/2 - S*suave(u), alza*math.sin(math.pi*u), math.sin(math.pi*u)
    def fn(t):
        p = dict(BASE); (p["Ly"], p["Lz"], a), (p["Ry"], p["Rz"], b) = ciclo(t, -.66, .13), ciclo(t + .5, -.66, .13); (p["ry"], p["rz"], d), (p["ly"], p["lz"], e) = ciclo(t + .06, .20, .10), ciclo(t + .56, .20, .10); p.update(Lc=.35*a, Rc=.35*b, rp=34 + 22*d, lp=34 + 22*e, Lx=.53 - .06*a, Rx=.53 - .06*b, z=BASE["z"] - .015 + .016*c(2*t), x=.035*s(t + .1), giro=15*c(t), lado=0, rueda=7*s(t), tor=BASE["tor"] + 3*c(2*t), cab=BASE["cab"] + 4*c(2*t + .2), cab_g=-11*c(t), cab_l=9*s(t)); return posa(E, rig, p, t)
    return fn, round(T*30)

def salta(E, rig, gesto=None):
    """no corre: se encoge, se lanza estirado y cae primero con las garras"""
    v = E.v_correr; T = 1.0
    K = [(0.00, dict(z=.33, pel=58, tor=20, cab=-60, Ly=-.62, Ry=-.62, ly=.04, ry=.04, lp=44, rp=44, y=.02)),
         (0.16, dict(z=.29, pel=50, tor=24, cab=-58, Ly=-.52, Ry=-.52, ly=.10, ry=.10, lp=30, rp=30, y=.10)),
         (0.30, dict(z=.72, pel=54, tor=2, cab=-52, Ly=-1.02, Ry=-1.02, Lz=.66, Rz=.66, Lc=.9, Rc=.9, Lx=.30, Rx=.30, ly=.52, ry=.52, lp=66, rp=66, y=-.06, len=.5)),
         (0.46, dict(z=.98, pel=74, tor=-4, cab=-60, Ly=-1.20, Ry=-1.20, Lz=.78, Rz=.78, Lc=1., Rc=1., Lx=.28, Rx=.28, ly=.80, ry=.80, lz=.62, rz=.62, lp=78, rp=78, y=-.10, len=1.)),
         (0.62, dict(z=.84, pel=88, tor=2, cab=-72, Ly=-1.12, Ry=-1.12, Lz=.30, Rz=.30, Lc=.6, Rc=.6, Lx=.34, Rx=.34, ly=.56, ry=.56, lz=.58, rz=.58, lp=72, rp=72, y=-.08, len=.7)),
         (0.74, dict(z=.58, pel=92, tor=8, cab=-78, Ly=-.92, Ry=-.92, Lz=0, Rz=0, Lc=0, Rc=0, Lx=.42, Rx=.42, ly=.24, ry=.24, lz=.30, rz=.30, lp=56, rp=56, y=-.04, len=.3)),
         (0.88, dict(z=.38, pel=68, tor=16, cab=-66, Ly=-.72, Ry=-.72, ly=.04, ry=.04, lz=0, rz=0, lp=46, rp=46, y=0)),
         (1.00, dict(z=.33, pel=58, tor=20, cab=-60, Ly=-.62, Ry=-.62, ly=.04, ry=.04, lp=44, rp=44, y=.02))]
    K = [(t, {**BASE, "lz": 0., "rz": 0., "len": 0., **d}) for t, d in K]
    def fn(t): p = interp_poses(K, t); k = .5 + .5*c(t); p["Ry"] += .05*k; p["ry"] -= .05*k; p["cab_l"] = 6*s(t); return posa(E, rig, p, t)
    return fn, round(T*30)

def _claves(*pares):
    out, a = [], dict(BASE)
    for t, d in pares: a = {**a, **d}; out.append((t, dict(a)))
    return out

LENGUA = _claves((0, {}), (.10, dict(z=.36, tor=20, cab=-50, y=.05)), (.20, dict(z=.60, pel=34, tor=2, cab=-44, y=.10, Lz=.0, Ly=-.62, Ry=-.62, len=.6)), (.27, dict(z=.52, pel=50, tor=16, cab=-72, y=-.06, Ly=-.80, Ry=-.78, len=0.)), (.52, dict(z=.50, pel=52, tor=18, cab=-74, y=-.05)),
                 (.60, dict(z=.56, pel=38, tor=0, cab=-44, y=.10, cab_l=10)), (.72, dict(z=.50, pel=46, tor=6, cab=-52, y=.08, cab_l=-8)), (.86, dict(z=.42, pel=58, tor=12, cab=-58, y=.02, cab_l=0)), (1., dict(BASE)))
def lengua(E, rig, dur=2.0):
    """se alza, lanza la lengua con todo el cuello, engancha y jala de un tirón"""
    def fn(t):
        q = posa(E, rig, interp_poses(LENGUA, t), t)
        if .24 < t < .85: q["escala"].update({f"Lengua{i}": .02 for i in (1, 2, 3, 4)})           # la que cuelga se vuelve la que vuela
        return q
    return fn, round(dur*30)

ZARPA = _claves((0, {}), (.20, dict(z=.70, pel=26, tor=-6, cab=-30, giro=-24, y=.06, Rx=.46, Ry=-.30, Rz=1.18, Rc=1., Lx=.42, Ly=-.62, lx=.34, rx=.34, ly=.06, ry=.16)), (.36, dict(z=.46, pel=62, tor=20, cab=-66, giro=28, y=-.14, Rx=-.10, Ry=-1.06, Rz=.16, Rc=.9)), (.50, dict(z=.66, pel=30, tor=-4, cab=-34, giro=26, y=-.04, Rx=.42, Ry=-.70, Rz=0, Rc=0, Lx=.46, Ly=-.34, Lz=1.12, Lc=1.)),
                (.66, dict(z=.45, pel=62, tor=20, cab=-66, giro=-26, y=-.16, Lx=-.08, Ly=-1.06, Lz=.16, Lc=.9)), (.82, dict(z=.42, pel=60, tor=14, cab=-58, giro=-4, y=-.04, Lx=.44, Ly=-.84, Lz=.02, Lc=.2)), (1., dict(BASE)))
def zarpazo(E, rig, dur=1.4):
    """se para en las patas de atrás y suelta dos zarpazos cruzados"""
    def fn(t): return posa(E, rig, interp_poses(ZARPA, t), t)
    return fn, round(dur*30)

SACA = _claves((0, {}), (.18, dict(z=.50, pel=46, tor=6, cab=-46, len=.5)), (.38, dict(z=.54, pel=42, tor=4, cab=-40, cab_g=14, cab_l=12, len=1.5)), (.60, dict(cab_g=-14, cab_l=-12, len=1.3)), (.80, dict(z=.46, pel=54, tor=10, cab=-52, cab_g=0, cab_l=0, len=.5)), (1., dict(BASE)))
def saca(E, rig, dur=2.4):
    """prueba el aire con la lengua, como víbora"""
    def fn(t): return posa(E, rig, interp_poses(SACA, t), t)
    return fn, round(dur*30)

def despierta(E, rig, dur=3.4):
    """empieza hecho bola donde lo dejó el contagio; los brazos le truenan, cae en cuatro patas y chilla"""
    K = _claves((0, dict(z=.46, pel=26, tor=46, cab=30, Lx=.26, Ly=-.42, Rx=.26, Ry=-.42, lx=.22, ly=-.04, rx=.22, ry=.10, lp=20, rp=20)), (.10, dict(cab=-10, tor=36)), (.18, dict(cab=34, tor=50)), (.28, dict(Rx=.52, Ry=-.70, Rz=.05, giro=14, cab=10, cab_l=20)), (.36, dict(Rz=0, z=.44)), (.46, dict(Lx=.52, Ly=-.78, Lz=.05, giro=-14, cab=-14, cab_l=-22)), (.54, dict(Lz=0, pel=52, tor=24, cab=-40, giro=0, cab_l=0, lx=.38, rx=.38, lp=34, rp=34)),
                (.68, dict(z=.56, pel=40, tor=0, cab=-30, len=.8)), (.82, dict(z=.58, pel=38, tor=-2, cab=-28, cab_l=8, len=1.2)), (1., dict(BASE)))
    def fn(t): p = interp_poses(K, t); tr = pulso(t, .15, .08) + pulso(t, .40, .10); p["cab_l"] += 9*tr*math.sin(t*160); p["lado"] += 5*tr*math.sin(t*130 + 1); return posa(E, rig, p, t)
    return fn, round(dur*30)

TECHO = 1.80                                                # a qué altura queda el techo del que cuelga (m)
def de_cabeza(po, rig, alto):
    """la misma pose, pegada al techo"""
    M = Matrix.Rotation(math.pi, 3, "Y"); O = Vector((0, 0, alto)); r = rig.orden[0]; c0 = rig.cab[r]; po = dict(po); po["raiz"] = M @ (c0 + Vector(po["raiz"])) + O - c0; po["D"] = {**po["D"], r: M @ po["D"].get(r, Matrix.Identity(3))}
    po["pies"] = {l: (M @ Vector(a) + O, M @ F) for l, (a, F) in po["pies"].items()}; po["rodilla"] = {l: tuple(M @ Vector(v)) for l, v in po["rodilla"].items()}; po["manos"] = {l: dict(p=M @ Vector(m["p"]) + O, d=M @ Vector(m["d"]), n=M @ Vector(m["n"]), polo=tuple(M @ Vector(m["polo"]))) for l, m in po["manos"].items()}; return po
def colgado(E, rig, dur=6.0):
    """pegado al techo de cabeza, casi sin moverse: la lengua cuelga hasta donde pasa la gente"""
    def fn(t):
        r = s(t*2); mira = 34*suave(t, .12, .20) - 60*suave(t, .46, .54) + 26*suave(t, .82, .92); tic = 9*pulso(t, .34, .010) - 11*pulso(t, .365, .010); cam = pulso(t, .62, .05)
        p = dict(BASE, z=.335 + .010*r, x=.020*s(t), tor=6 + 3*r, cab=-80 + 4*r, giro=4*s(t), cab_g=mira*.8, cab_l=12*s(t + .1) + tic, Rz=.10*cam, Rc=.7*cam, Ry=-.62 - .06*suave(t, .62, .66) + .06*suave(t, .9, 1.), inv=1.); return de_cabeza(posa(E, rig, p, t), rig, TECHO)
    return fn, round(dur*30)
RECIBE = _claves((0, {}), (.14, dict(z=.30, x=-.05, tor=-4, cab=-30, giro=-30, cab_l=-34, cab_g=20, Lz=.12, Lc=.6, Ly=-.56)), (.32, dict(z=.27, x=-.07, giro=-22, cab=-44, Lz=0, Lc=0)), (.55, dict(z=.36, tor=14, cab=-64, giro=8, cab_l=14, cab_g=0, x=.02, len=.5)), (1., dict(BASE)))
def recibe(E, rig, dur=.9):
    """el golpe lo ladea; contesta alzando la lengua"""
    def fn(t): return posa(E, rig, interp_poses(RECIBE, t), t)
    return fn, round(dur*30)
MUERE = _claves((0, {}), (.05, dict(z=.56, pel=40, tor=-6, cab=-26, cab_l=22, len=1.)), (.13, dict(z=.52, pel=44, cab_l=-24, giro=14, len=.6)), (.22, dict(z=.40, pel=60, tor=14, cab=-50, giro=0, cab_l=0, len=0., Lx=.62, Ly=-.66, Rx=.60)), (.32, dict(z=.17, pel=84, tor=4, cab=-10, cab_g=38, yace=1., Lx=.70, Ly=-.62, Rx=.62, Ry=-.90, lx=.52, ly=.44, rx=.48, ry=.52, lp=52, rp=56)), (.37, dict(z=.20, cab=-16)), (.42, dict(z=.165, cab=-8)), (.62, dict(cab_g=38, giro=0)), (.65, dict(giro=8, cab_g=26)), (.69, dict(giro=0, cab_g=40)), (1., dict()))
def muere(E, rig, dur=2.8):
    """chilla, se le abren los brazos y queda pegado al piso"""
    def fn(t): return posa(E, rig, interp_poses(MUERE, t), t)
    fn.ciclo = False; return fn, round(dur*30)

MOVIMIENTOS = dict(reposo=quieto, caminar=gatea, correr=salta, lanzar_lengua=lengua, zarpazo=zarpazo, saca_lengua=saca, despertar=despierta, colgado=colgado, golpe=recibe, morir=muere)
