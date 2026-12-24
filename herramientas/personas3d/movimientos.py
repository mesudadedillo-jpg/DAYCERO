"""Biblioteca de movimientos: caminar, correr, reposo, ataques y especiales."""
import math
import numpy as np
from mathutils import Vector, Matrix
from anim import R, interp_poses
import andares as AN

PI2 = 2*math.pi
def s(x): return math.sin(PI2*x)
def c(x): return math.cos(PI2*x)
def mezcla(a, b, u): return a + (b - a)*u

class Estilo:
    def __init__(self, **kw):
        self.joroba = 0.0        # grados hacia adelante
        self.brazos_zombi = 0.0  # 0..1 brazos estirados al frente
        self.cojera = None       # "R" | "L": esa pierna se arrastra
        self.ladeo = 0.0         # cabeza ladeada (grados)
        self.temblor = 0.0       # sacudidas (infectados)
        self.ancho = 0.0         # pies separados extra (m)
        self.paso = 1.0          # largo de paso relativo
        self.codo = 15.0         # flexión de codos al caminar
        self.braceo = 1.0
        self.agarre_R = False    # lleva algo en la derecha (menos braceo)
        self.agarre_L = False
        self.pesado = 0.0        # 0..1 más rebote y balanceo (gente grande)
        self.v_caminar = 1.3
        self.v_correr = 3.3
        self.rigido = 0.0        # 0..1 movimientos espasmódicos
        self.__dict__.update(kw)

def ruidito(t, f, fase): return 0.6*math.sin(PI2*(f*t + fase)) + 0.4*math.sin(PI2*(round(2.3*f)*t + 1.7*fase))      # para ciclos: termina donde empezó
def ruido(t, f, fase):
    return 0.6*math.sin(PI2*(f*t + fase)) + 0.4*math.sin(PI2*(2.3*f*t + 1.7*fase))

class Cuerpo:
    """Acumula rotaciones por hueso (en ejes del mundo) y objetivos de pies."""
    def __init__(self, rig, E):
        self.rig, self.E = rig, E
        self.rot = {}
        self.raiz = Vector((0, 0, 0))
        self.pies = {}
        self.rodilla = {}
        self.dedos = None
        self.lengua = 0.0
        self.escala = {}; self.manos = {}
        if getattr(E, "props_reposo", False):     # objetos que solo salen en reposo (la lista y la pluma de Elena)
            self.escala.update({"PropPluma": 0.0, "PropLista": 0.0, "PropPiso": 0.0, "PropLlaves": 0.0})
        if getattr(E, "extintor", False):         # la manguera va prendida al tanque; la de chorro solo sale al rociar
            self.escala.update({"PropValvula": 0.0, "PropBoquilla": 0.0, "PropManguera": 1.0})
        if getattr(E, "guardar", None):           # el arma guardada (en la funda) solo se ve mientras la guarda para un gesto
            self.escala[E.guardar[1]] = 0.0
        # brazos colgando (la pose de reposo es en A)
        self.gira("LeftUpperArm", ay=31); self.gira("RightUpperArm", ay=-31)
        self.brazo("L", codo=8); self.brazo("R", codo=8)
        for sd in "LR":
            self.pie(sd, Vector((0, 0, 0)), 0, 0)

    def rociar(self, si=True):
        """Extintor: la izquierda toma la boquilla (sale la manguera de chorro) o la deja prendida al tanque."""
        self.escala.update({"PropValvula": 1.0 if si else 0.0, "PropBoquilla": 1.0 if si else 0.0, "PropManguera": 0.0 if si else 1.0})

    def guardar_arma(self, si=True):
        """Para un gesto que usa la mano del arma: el arma pasa de la mano a la funda (y luego regresa)."""
        g = getattr(self.E, "guardar", None)
        if g: self.escala[g[0]] = 0.0 if si else 1.0; self.escala[g[1]] = 1.0 if si else 0.0

    def gira(self, hueso, ax=0, ay=0, az=0):
        self.rot[hueso] = R(ax, ay, az) @ self.rot.get(hueso, Matrix.Identity(3))
        return self

    def pie(self, lado, desp, pitch=0.0, yaw=0.0, alto=0.0):
        base = self.rig.tobillo[lado].copy()
        base.x += math.copysign(self.E.ancho, base.x)
        p = base + Vector(desp)
        p.z += alto
        self.pies[lado] = (p, R(pitch, 0, yaw))

    def pose(self):
        nombres = set(self.rig.orden)
        if self.dedos is not None and "RightDedo0" in nombres:
            for i in range(5):
                b = f"RightDedo{i}"
                cab, cola = self.rig.cab[b], self.rig.cola[b]
                d = (cola - cab).normalized()
                n = Vector((0.62, 0, -0.48)).normalized() if True else None
                ax = d.cross(Vector((0.788, 0, -0.616))).normalized()
                orden = [1, 2, 3, 0, 4][i] if False else i
                extendido = (i == 4 and self.dedos >= 5) or (i < 4 and self.dedos > i)
                self.rot[b] = Matrix.Rotation(math.radians(0 if extendido else 95), 3, ax) @ self.rot.get(b, Matrix.Identity(3))
        if self.lengua and "Lengua1" in nombres:
            # la punta de la bufanda se levanta y se mece (la vuelta al cuello no se mueve)
            self.rot["Lengua3"] = R(-70*self.lengua, 0, 0) @ self.rot.get("Lengua3", Matrix.Identity(3))
            self.rot["Lengua4"] = R(-35*self.lengua*math.sin(3*self.lengua), 0, 0) @ self.rot.get("Lengua4", Matrix.Identity(3))
        ro = getattr(self.E, "pierna_rota", None)
        if ro:      # pierna doblada hacia donde no se dobla: (lado, hacia dónde apunta la rodilla, cuánto se hunde la cadera, giro del pie)
            l, polo, hunde, yaw = ro; x = -1 if l == "R" else 1; self.rodilla[l] = polo; self.raiz.z -= hunde; self.raiz.x -= x*hunde*.5; p, M = self.pies[l]; self.pies[l] = (p, M @ R(0, 0, yaw)); self.gira("LowerTorso", ay=-x*7); self.gira("UpperTorso", ay=x*9)
        br = getattr(self.E, "brazo_roto", None)
        if br:      # brazo roto: cuelga inmóvil, sin bracear, la muñeca caída
            self.soltar(br)
            self.brazo(br, adelante=4, abrir=-5, codo=10, muneca=-30)
        return {"raiz": self.raiz, "D": dict(self.rot), "manos": dict(self.manos), "pies": dict(self.pies), "rodilla": dict(self.rodilla), "escala": dict(self.escala), "libre": dict(getattr(self, "libre", {}))}

    # --- atajos ---
    def columna(self, adelante=0, lado=0, giro=0, reparto=(0.4, 0.6)):
        a, b = reparto
        self.gira("LowerTorso", adelante*a, lado*a, giro*a)
        self.gira("UpperTorso", adelante*b, lado*b, giro*b)

    def brazo(self, lado, adelante=0, abrir=0, giro=0, codo=0, muneca=0, mano_giro=0, torcer=0):
        """adelante>0 sube el brazo al frente; abrir>0 lo separa del cuerpo; codo>0 dobla."""
        sg = 1 if lado == "L" else -1
        up, lo, ha = ("LeftUpperArm", "LeftLowerArm", "LeftHand") if lado == "L" else ("RightUpperArm", "RightLowerArm", "RightHand")
        du = (self.rig.cola[up] - self.rig.cab[up]).normalized()
        self.rot[up] = R(-adelante, -sg*abrir, sg*giro) @ self.rot.get(up, Matrix.Identity(3)) @ Matrix.Rotation(math.radians(sg*torcer), 3, du)
        F = Vector((0, -1, 0))
        d = (self.rig.cola[lo] - self.rig.cab[lo]).normalized()
        bis = d.cross(F).normalized()                 # bisagra del codo en la pose de reposo
        dh = (self.rig.cola[ha] - self.rig.cab[ha]).normalized()
        bis_h = dh.cross(F).normalized()
        self.rot[lo] = Matrix.Rotation(math.radians(codo), 3, bis) @ self.rot.get(lo, Matrix.Identity(3))
        self.rot[ha] = Matrix.Rotation(math.radians(muneca), 3, bis_h) @ Matrix.Rotation(math.radians(sg*mano_giro), 3, dh) @ self.rot.get(ha, Matrix.Identity(3))

    def soltar(self, lado):
        """Brazo de vuelta a colgar (para gestos que mandan sobre el braceo)."""
        up, lo, ha = ("LeftUpperArm", "LeftLowerArm", "LeftHand") if lado == "L" else ("RightUpperArm", "RightLowerArm", "RightHand")
        self.rot[up] = R(0, 31 if lado == "L" else -31, 0); self.rot[lo] = Matrix.Identity(3); self.rot[ha] = Matrix.Identity(3)
        self.brazo(lado, codo=8)

    def cabeza(self, adelante=0, lado=0, giro=0):
        self.gira("Head", adelante, lado, giro)

# ---------------------------------------------------------------- locomoción
def _mujer(E): p = getattr(E, "persona", None); return getattr(getattr(p, "Base", None), "sexo", None) == "mujer"

def _anda(E, rig, A, v, inclina, gesto, trote):
    """Un ciclo de persona de verdad (andares.py) con el estilo de cada quien encima. trote: 0 = camina, 1 = corre"""
    z = 0. if A.zombi else E.brazos_zombi; pierna = (rig.l1["L"] + rig.l2["L"] + rig.l1["R"] + rig.l2["R"])/2; largo, T = AN.compas(A, v, pierna, E.paso); T *= 1 + .06*E.pesado; n = max(8, round(T*30))
    J = E.joroba; inc = (inclina[0] + J*.15, inclina[1] + J*(.45 if A.zombi else .80), inclina[2] + J*.42)
    como = dict(inclina=inc, ancho=(1 + .30*E.pesado)*getattr(E, "junta", 1.), mece=(1 + .25*E.pesado)*getattr(E, "mece", 1.), braceo=1. if A.zombi else E.braceo, abre=2 + 5*E.pesado, libra=.012 if A.zombi else .026); como["baja"] = AN.estira(rig, A, largo, **como)
    def fn(t):
        C = Cuerpo(rig, E)
        AN.pisa(C, E, A, t, largo, **como)
        D = dict(C.rot)
        for l, lleva in (("L", E.agarre_L), ("R", E.agarre_R)):
            X = "Left" if l == "L" else "Right"; w = c(t + (.5 if l == "L" else 0.)); zl = E.al_frente["LR".index(l)] if A.zombi and getattr(E, "al_frente", None) else z
            if lleva or zl > 0:
                C.soltar(l)
                if zl > 0: C.brazo(l, adelante=mezcla(14*w, 75 + 6*s(t + (.5 if l == "L" else 0.)), zl) - J*.5, abrir=8*zl, codo=mezcla(E.codo + 10*w, 20, zl)); u = min(1., zl*1.5)
                else: C.brazo(l, adelante=(9 + 7*trote)*w*E.braceo + 3 + 5*trote, abrir=9 + 5*trote, codo=E.codo + 9 + 22*trote + (6 + 8*trote)*max(0, w), muneca=-3); u = 1.
                P = {h: C.rot[X + h] for h in ("UpperArm", "LowerArm", "Hand")}
                for h in P: C.rot[X + h] = AN.suma(D[X + h], P[h], u)
        if E.ladeo: C.cabeza(lado=E.ladeo)
        if E.cojera and not A.zombi: cojea(C, E, t)
        if E.temblor: C.cabeza(lado=E.temblor*4.5*ruidito(t, 3, 0.2), giro=E.temblor*6*ruidito(t, 2, 0.7)); C.gira("UpperTorso", az=E.temblor*3*ruidito(t, 2, 0.4))
        if getattr(E, "carga", None): cargar(C, E, t, 1 + .6*trote)
        if gesto: gesto(C, 0.5)
        return C.pose()
    return fn, n

def cojea(C, E, t):
    """cae sobre la pierna buena y arrastra la otra"""
    lado = 1 if E.cojera == "R" else -1; k = E.cojera; caida = max(0, s(t + (0.25 if k == "R" else 0.75))); C.raiz.z -= .05*caida; C.raiz.x += lado*.03; C.columna(lado=lado*9*s(t + 0.25), adelante=5*caida); C.cabeza(adelante=-5*caida)
    p = C.pies[k][0]; C.pies[k] = (Vector((p.x, p.y*.75, min(p.z, C.rig.tobillo[k].z + .012))), R(14, 0, 5 if k == "R" else -5)); C.rodilla[k] = (0, -0.3, -1)

def caminar(E, rig, gesto=None):
    A = AN.Andar(getattr(E, "camina", None) or ("camina_m" if _mujer(E) else "camina_h")); return _anda(E, rig, A, E.v_caminar, (5, 9, 9) if A.zombi else (3, 2, 1), gesto, 0.)
def v_trotar(E): return getattr(E, "v_trotar", None) or min(2.6, (E.v_caminar + E.v_correr)/2 + .3)
def trotar(E, rig, gesto=None):
    A = AN.Andar(getattr(E, "trota", None) or "trota"); return _anda(E, rig, A, v_trotar(E), (6, 7, 0), gesto, .6)
def correr(E, rig, gesto=None):
    A = AN.Andar(getattr(E, "corre", None) or "corre"); return _anda(E, rig, A, E.v_correr, (8, 11, 1), gesto, 1.)

CARGA_LADO = dict(adelante=3, abrir=13, codo=8, muneca=0)    # el extintor colgando de la manija (de ik.py)

def cargar(C, E, t, rebote=1.0):
    if E.carga == "dos_manos": return cargar_dos_manos(C, t, rebote)
    if E.carga == "lado":       # brazo derecho casi quieto con el peso; el tanque vertical, separado de la pierna
        C.soltar("R")
        C.brazo("R", **{**CARGA_LADO, "adelante": CARGA_LADO["adelante"] + 3*rebote*c(t), "abrir": CARGA_LADO["abrir"] + 1.5*rebote*s(2*t)})
        C.gira("UpperTorso", ay=-2.5*rebote)              # se ladea un poco hacia el lado contrario por el peso

def cargar_dos_manos(C, t, rebote=1.0):
    """Lleva el objeto pesado al frente con las dos manos (el extintor de Elena): no cuelga junto a la pierna
    y nada atraviesa el cuerpo."""
    C.soltar("L"); C.soltar("R")
    b = 3*s(2*t)*rebote
    C.brazo("R", adelante=22 + b, abrir=-2, codo=72 + b, torcer=0, muneca=10)     # la mano en la manija: el tanque apunta al frente
    C.brazo("L", adelante=36 + b, abrir=-16, codo=70 + b, torcer=20, muneca=-8)   # la otra mano lo sostiene por abajo

def reposo(E, rig, gesto=None, dur=4.0):
    def fn(t):
        C = Cuerpo(rig, E)
        resp = s(t*2)
        C.raiz = Vector((0.012*s(t), 0, -0.012 + 0.004*resp))
        C.pie("L", (0.01, -0.03, 0), yaw=-10); C.pie("R", (-0.01, 0.04, 0), yaw=12)
        C.gira("LowerTorso", ay=-2*s(t), az=3)
        C.columna(adelante=E.joroba + 1.5*resp, giro=-2)
        C.gira("UpperTorso", ax=-1.5*resp)
        C.brazo("L", adelante=4 + 2*resp, abrir=3, codo=12 + 3*resp)
        C.brazo("R", adelante=4 + 2*resp, abrir=3, codo=12 + 3*resp + (12 if E.agarre_R else 0))
        C.cabeza(adelante=2 + 2*s(t + 0.3), giro=8*s(t + 0.1), lado=E.ladeo)
        if E.brazos_zombi:
            C.brazo("L", adelante=30*E.brazos_zombi, codo=10); C.brazo("R", adelante=26*E.brazos_zombi, codo=12)
        if E.temblor:
            for h, a in (("Head", 12), ("UpperTorso", 5)):
                C.gira(h, ay=E.temblor*a*ruido(t, 4, 0.3), az=E.temblor*a*ruido(t, 3, 0.9))
        if gesto: gesto(C, t)
        return C.pose()
    return fn, round(dur*30)

def accion(E, rig, claves, dur, base=None):
    """claves: [(t, {param: valor})] con parámetros de pose; base(C, p) los aplica."""
    def fn(t):
        p = interp_poses(claves, t)
        C = Cuerpo(rig, E)
        C.pie("L", (0.0, p.get("pieL", -0.08), 0), yaw=-12, pitch=p.get("pitchL", 0), alto=p.get("altoL", 0))
        C.pie("R", (0.0, p.get("pieR", 0.12), 0), yaw=14, pitch=p.get("pitchR", 0), alto=p.get("altoR", 0))
        C.raiz = Vector((p.get("rx", 0), p.get("ry", 0), p.get("rz", -0.04)))
        C.gira("LowerTorso", ax=p.get("pel_ax", 0), az=p.get("pel_az", 0))
        C.columna(adelante=p.get("adelante", 0) + E.joroba, lado=p.get("lado", 0), giro=p.get("giro", 0))
        C.brazo("L", adelante=p.get("Ladel", 10), abrir=p.get("Labrir", 5), giro=p.get("Lgiro", 0), codo=p.get("Lcodo", 20), muneca=p.get("Lmun", 0),
                torcer=p.get("Ltor", 0), mano_giro=p.get("Lmg", 0))
        C.brazo("R", adelante=p.get("Radel", 10), abrir=p.get("Rabrir", 5), giro=p.get("Rgiro", 0), codo=p.get("Rcodo", 20), muneca=p.get("Rmun", 0),
                torcer=p.get("Rtor", 0), mano_giro=p.get("Rmg", 0))
        C.cabeza(adelante=p.get("cab", 0), giro=p.get("cab_giro", 0), lado=p.get("cab_lado", E.ladeo))
        if base: base(C, p, t)
        pose = C.pose()
        y = p.get("yaw", 0)
        if y:   # gira todo el cuerpo sobre su eje (raíz y pies juntos)
            Rz = Matrix.Rotation(math.radians(y), 3, "Z")
            pose["D"]["HumanoidRootPart"] = Rz @ pose["D"].get("HumanoidRootPart", Matrix.Identity(3))
            pose["pies"] = {s: (Rz @ Vector(a), Rz @ M) for s, (a, M) in pose["pies"].items()}
            pose["rodilla"] = {s: tuple(Rz @ Vector(v)) for s, v in pose["rodilla"].items()}
            pose["raiz"] = Rz @ Vector(pose["raiz"])
        return pose
    return fn, round(dur*30)

# ---------------------------------------------------------------- ataques (claves de pose)
N = {}   # pose neutral de combate
GUARDIA = dict(pieL=-0.12, pieR=0.14, rz=-0.06, adelante=6, Ladel=25, Lcodo=55, Labrir=8, Radel=30, Rcodo=60, Rabrir=10, pitchL=0, pitchR=0, altoL=0, altoR=0)

def _k(*pares):
    return [(t, {**GUARDIA, **d}) for t, d in pares]

# extintor de Elena (ángulos de ik.py): cargándolo y rociando
_EXT0 = dict(Radel=3, Rabrir=13, Rcodo=8, Rmun=0, Rtor=0, Rmg=0, Rgiro=0, Ladel=20, Labrir=8, Lgiro=0, Lcodo=45, Lmun=0, Ltor=0, Lmg=0, adelante=4, cab=0, cab_giro=0)
_EXT_CH = dict(Radel=1.8, Rabrir=1.5, Rgiro=2.9, Rcodo=55.1, Rmun=-22.3, Rmg=20.6, Rtor=2.3,
               Ladel=24.0, Labrir=-3.2, Lgiro=3.2, Lcodo=60.0, Lmun=-11.9, Lmg=4.0, Ltor=35.8, adelante=8, cab=12, pieL=-0.16, rz=-0.07)

ATAQUES = {
    # golpe de arriba abajo con la derecha (tubo, hacha, barreta, guillotina, machete)
    "golpe_arriba": (_k((0, {}), (0.3, dict(Radel=165, Rcodo=95, Rabrir=15, adelante=-8, giro=-18, rz=-0.03, cab=-6)),
                        (0.45, dict(Radel=40, Rcodo=8, adelante=26, giro=12, rz=-0.1, pieL=-0.25, cab=10, Ladel=10, Lcodo=30)),
                        (0.6, dict(Radel=15, Rcodo=15, adelante=22, giro=16, rz=-0.1, pieL=-0.25)), (1.0, {})), 1.1),
    # tajo diagonal con hoja (guillotina, machete): carga sobre el hombro derecho, corta en diagonal hacia la cadera izquierda
    "tajo_diagonal": (_k((0, dict(Rmun=-25)), (0.28, dict(Radel=150, Rabrir=45, Rcodo=115, Rmun=-55, giro=-30, adelante=-6, rz=-0.03, cab=-4, Ladel=35, Lcodo=60)),
                         (0.42, dict(Radel=70, Rabrir=-20, Rcodo=15, Rmun=25, giro=30, adelante=18, pieL=-0.28, rz=-0.1, Ladel=20, Lcodo=30)),
                         (0.58, dict(Radel=30, Rabrir=-35, Rcodo=25, Rmun=35, giro=38, adelante=22, pieL=-0.28, rz=-0.1)), (1.0, dict(Rmun=-25))), 1.0),
    # estocada: recoge el brazo y clava la hoja al frente (cuchillo, jeringa)
    "estocada": (_k((0, dict(Rmun=-25)), (0.3, dict(Radel=35, Rcodo=115, Rabrir=10, Rmun=-10, giro=-25, adelante=0)),
                    (0.44, dict(Radel=88, Rcodo=0, Rabrir=-6, Rmun=60, giro=22, adelante=16, pieL=-0.32, rz=-0.1)),
                    (0.6, dict(Radel=84, Rcodo=6, Rabrir=-6, Rmun=60, giro=20, adelante=16, pieL=-0.32, rz=-0.1)), (1.0, dict(Rmun=-25))), 0.9),
    # golpe a dos manos (barreta): las dos manos arriba y el golpe baja con todo el cuerpo
    "golpe_dos_manos": (_k((0, dict(Ladel=35, Lcodo=70, Labrir=-25, Radel=35, Rcodo=70, Rabrir=-10)),
                           (0.32, dict(Radel=170, Rcodo=70, Rabrir=-5, Ladel=165, Lcodo=80, Labrir=-30, adelante=-12, giro=-8, rz=-0.02, cab=-8)),
                           (0.47, dict(Radel=45, Rcodo=5, Rabrir=-15, Ladel=48, Lcodo=10, Labrir=-35, adelante=32, giro=6, rz=-0.13, pieL=-0.28, cab=12)),
                           (0.62, dict(Radel=25, Rcodo=12, Rabrir=-15, Ladel=28, Lcodo=15, Labrir=-35, adelante=30, rz=-0.13, pieL=-0.28)), (1.0, {})), 1.3),
    # tajo horizontal de revés
    "tajo_reves": (_k((0, {}), (0.3, dict(Radel=70, Rcodo=100, Rabrir=-35, Rgiro=40, giro=35, adelante=4)),
                      (0.48, dict(Radel=85, Rcodo=10, Rabrir=75, Rgiro=-20, giro=-35, adelante=10, pieL=-0.2, rz=-0.08)),
                      (0.65, dict(Radel=70, Rcodo=15, Rabrir=95, giro=-45, adelante=10, pieL=-0.2, rz=-0.08)), (1.0, {})), 1.0),
    # empujón con el tubo en la izquierda y remate con la derecha
    "empujar_rematar": (_k((0, {}), (0.18, dict(Ladel=55, Lcodo=115, Labrir=-10, giro=18, adelante=-6, rz=-0.05)),
                           (0.32, dict(Ladel=88, Lcodo=4, Labrir=-14, giro=-12, adelante=16, pieL=-0.3, rz=-0.1, ry=-0.05)),
                           (0.5, dict(Ladel=60, Lcodo=40, Radel=160, Rcodo=90, adelante=-4)), (0.66, dict(Radel=45, Rcodo=10, adelante=25, giro=14, rz=-0.1, pieL=-0.25)),
                           (1.0, {})), 1.3),
    # puñetazos: jab, recto, gancho
    "punos": (_k((0, dict(Ladel=55, Lcodo=120, Radel=50, Rcodo=125)), (0.15, dict(Ladel=88, Lcodo=5, Labrir=-8, giro=-15, Radel=50, Rcodo=125)),
                 (0.3, dict(Ladel=55, Lcodo=120, Radel=50, Rcodo=125)), (0.45, dict(Radel=88, Rcodo=5, Rabrir=-10, giro=28, adelante=10, pieL=-0.22, Ladel=55, Lcodo=120)),
                 (0.6, dict(Ladel=55, Lcodo=120, Radel=50, Rcodo=125)), (0.75, dict(Ladel=80, Lcodo=90, Labrir=40, Lgiro=-40, giro=-35, Radel=50, Rcodo=125)),
                 (1.0, dict(Ladel=55, Lcodo=120, Radel=50, Rcodo=125))), 1.4),
    "embestida_hombro": (_k((0, {}), (0.3, dict(adelante=20, giro=-35, rz=-0.12, Ladel=40, Lcodo=90, Labrir=-20, Radel=20, Rcodo=80)),
                            (0.5, dict(adelante=28, giro=-45, rz=-0.12, ry=-0.35, pieL=-0.45, pieR=-0.05, Ladel=45, Lcodo=95, Labrir=-25)),
                            (0.7, dict(adelante=15, giro=-25, ry=-0.2, pieL=-0.4, pieR=-0.05)), (1.0, {})), 1.1),
    # taekwondo: ap chagi (patada frontal) — guardia, rodilla arriba, latigazo con el empeine, recoge y baja
    "patada_frontal": (_k((0, dict(pieL=-0.1, pieR=0.16, Ladel=40, Lcodo=118, Labrir=12, Radel=38, Rcodo=118, Rabrir=12)),
                          (0.18, dict(pieL=-0.06, pieR=-0.14, altoR=0.48, pitchR=-15, adelante=-4, Ladel=40, Lcodo=118, Labrir=12, Radel=38, Rcodo=118, Rabrir=12)),
                          (0.3, dict(pieL=-0.04, pieR=-1.0, altoR=0.98, pitchR=-62, adelante=-20, ry=0.07, rz=-0.03, Ladel=45, Lcodo=110, Labrir=14, Radel=20, Rcodo=80, Rabrir=25)),
                          (0.36, dict(pieL=-0.04, pieR=-0.98, altoR=0.97, pitchR=-60, adelante=-19, ry=0.07, rz=-0.03, Ladel=45, Lcodo=110, Labrir=14, Radel=20, Rcodo=80, Rabrir=25)),
                          (0.46, dict(pieL=-0.06, pieR=-0.16, altoR=0.5, pitchR=-15, adelante=-6, Ladel=40, Lcodo=118, Labrir=12, Radel=38, Rcodo=118, Rabrir=12)),
                          (0.62, dict(pieL=-0.1, pieR=0.16, Ladel=40, Lcodo=118, Labrir=12, Radel=38, Rcodo=118, Rabrir=12)), (1.0, dict(pieL=-0.1, pieR=0.16, Ladel=40, Lcodo=118, Labrir=12, Radel=38, Rcodo=118, Rabrir=12))), 1.0),
    # taekwondo: dollyo chagi (patada circular) — gira la cadera, rodilla de lado y el empeine pega a la altura de la cabeza
    "patada_lateral": (_k((0, dict(pieL=-0.1, pieR=0.16, Ladel=40, Lcodo=118, Labrir=12, Radel=38, Rcodo=118, Rabrir=12)),
                          (0.2, dict(pieL=-0.06, pieR=-0.05, altoR=0.5, pitchR=-30, giro=35, lado=8, Ladel=40, Lcodo=118, Labrir=12, Radel=38, Rcodo=118, Rabrir=12)),
                          (0.36, dict(pieL=-0.04, pieR=-0.85, altoR=1.12, pitchR=-60, giro=85, lado=34, rx=0.12, rz=-0.08, Labrir=30, Ladel=45, Lcodo=105, Radel=15, Rcodo=40, Rabrir=55)),
                          (0.48, dict(pieL=-0.04, pieR=-0.05, altoR=0.55, giro=50, lado=15, rx=0.05, Ladel=40, Lcodo=118, Labrir=12, Radel=38, Rcodo=118, Rabrir=12)),
                          (0.66, dict(pieL=-0.1, pieR=0.16, Ladel=40, Lcodo=118, Labrir=12, Radel=38, Rcodo=118, Rabrir=12)), (1.0, dict(pieL=-0.1, pieR=0.16, Ladel=40, Lcodo=118, Labrir=12, Radel=38, Rcodo=118, Rabrir=12))), 1.1),
    "disparar": (_k((0, dict(yaw=0, Radel=55, Rcodo=40, Ladel=50, Lcodo=60, Labrir=-15)),
                    (0.16, dict(yaw=-150, Radel=70, Rcodo=30, Ladel=60, Lcodo=50, Labrir=-18, pieL=-0.06, pieR=0.06)),
                    (0.3, dict(yaw=-150, Radel=85, Rcodo=15, Rabrir=-6, Ladel=78, Lcodo=40, Labrir=-22, cab=8, adelante=4)),
                    (0.5, dict(yaw=-150, Radel=85, Rcodo=15, Rabrir=-6, Ladel=78, Lcodo=40, Labrir=-22, cab=8, adelante=4)),
                    (0.56, dict(yaw=-150, Radel=95, Rcodo=25, Rabrir=-6, Ladel=86, Lcodo=45, Labrir=-22, cab=4, adelante=-6, ry=0.03)),
                    (0.78, dict(yaw=-150, Radel=82, Rcodo=18, Ladel=76, Lcodo=40, Labrir=-20, adelante=2)),
                    (0.88, dict(yaw=-75, Radel=65, Rcodo=30, Ladel=58, Lcodo=50, Labrir=-17, pieL=-0.06, pieR=0.06)),
                    (1.0, dict(yaw=0, Radel=55, Rcodo=40, Ladel=50, Lcodo=60, Labrir=-15))), 1.9),
    # chorro: la derecha sostiene el tanque por la manija y aprieta; la izquierda toma la boquilla y barre el fuego
    "chorro": (_k((0, _EXT0), (0.14, _EXT_CH), (0.4, {**_EXT_CH, "giro": -14, "cab_giro": -6}), (0.64, {**_EXT_CH, "giro": 14, "cab_giro": 6}),
                  (0.86, _EXT_CH), (1.0, _EXT0)), 1.6),
    # golpe con el tanque: lo echa atrás colgando y lo avienta al frente y arriba; pega con la base
    "golpe_extintor": (_k((0, _EXT0), (0.3, {**_EXT0, "Radel": -38, "Rabrir": 16, "Rcodo": 25, "Rmun": -20, "giro": -18, "adelante": -4, "Ladel": 30, "Lcodo": 70}),
                          (0.5, {**_EXT0, "Radel": 95, "Rabrir": 6, "Rcodo": 15, "Rmun": 35, "giro": 16, "adelante": 16, "rz": -0.1, "pieL": -0.28, "Ladel": 20, "Lcodo": 50}),
                          (0.62, {**_EXT0, "Radel": 80, "Rabrir": 8, "Rcodo": 20, "Rmun": 30, "giro": 12, "adelante": 14, "rz": -0.1, "pieL": -0.28}), (1.0, _EXT0)), 1.2),
    "pinchar": (_k((0, {}), (0.3, dict(Radel=70, Rcodo=110, Rabrir=20, giro=20)), (0.45, dict(Radel=88, Rcodo=5, Rabrir=-5, giro=-15, adelante=14, pieL=-0.25, rz=-0.09)),
                   (0.6, dict(Radel=80, Rcodo=15)), (1.0, {})), 1.0),
    # empujón a dos manos (ángulos de ik.py): recoge las manos al pecho con las palmas al frente y los codos abajo,
    # da el paso y estira los brazos a la altura del pecho del otro, con las palmas por delante y los dedos arriba
    "empujon": (_k((0, {}),
                   (0.2, dict(Ladel=3, Labrir=3.5, Lgiro=13, Lcodo=130, Lmun=32, Lmg=63, Ltor=-3, Radel=3, Rabrir=3.5, Rgiro=13, Rcodo=130, Rmun=32, Rmg=63, Rtor=-3,
                              adelante=-6, rz=-0.06, pieL=-0.06, cab=4)),
                   (0.36, dict(Ladel=64, Labrir=4, Lgiro=-4, Lcodo=28, Lmun=60, Lmg=76, Ltor=7, Radel=64, Rabrir=4, Rgiro=-4, Rcodo=28, Rmun=60, Rmg=76, Rtor=7,
                               adelante=18, pieL=-0.34, rz=-0.1, ry=-0.06, cab=-6)),
                   (0.52, dict(Ladel=50, Labrir=3.5, Lgiro=-4, Lcodo=52, Lmun=58, Lmg=78, Ltor=6, Radel=50, Rabrir=3.5, Rgiro=-4, Rcodo=52, Rmun=58, Rmg=78, Rtor=6,
                               adelante=14, pieL=-0.34, rz=-0.1, ry=-0.06, cab=-4)),
                   (1.0, {})), 1.0),
    "botiquin": (_k((0, {}), (0.35, dict(Radel=40, Rcodo=30, Rabrir=60, giro=40)), (0.5, dict(Radel=70, Rcodo=5, Rabrir=-20, giro=-30, adelante=10, pieL=-0.2)), (1.0, {})), 1.0),
    "trapeador": (_k((0, dict(Ladel=45, Lcodo=50, Labrir=-20)), (0.3, dict(Radel=40, Rcodo=80, Ladel=70, Lcodo=60, Labrir=-25, giro=25)),
                     (0.5, dict(Radel=85, Rcodo=10, Ladel=60, Lcodo=40, Labrir=-25, giro=-15, adelante=12, pieL=-0.25)), (1.0, dict(Ladel=45, Lcodo=50, Labrir=-20))), 1.1),
    # infectados
    "zarpazo": (_k((0, dict(Ladel=50, Lcodo=30, Radel=50, Rcodo=30, adelante=12)), (0.25, dict(Radel=150, Rcodo=40, Rabrir=40, giro=-25, adelante=5, Ladel=60, Lcodo=30)),
                   (0.4, dict(Radel=60, Rcodo=10, Rabrir=-30, giro=25, adelante=25, pieL=-0.28, rz=-0.1)),
                   (0.55, dict(Ladel=150, Lcodo=40, Labrir=40, giro=25, Radel=40, Rcodo=20)),
                   (0.7, dict(Ladel=60, Lcodo=10, Labrir=-30, giro=-25, adelante=25, pieL=-0.28, rz=-0.1)), (1.0, dict(Ladel=50, Lcodo=30, Radel=50, Rcodo=30, adelante=12))), 1.2),
    "embestida": (_k((0, dict(adelante=12, Ladel=50, Radel=50)), (0.3, dict(adelante=30, rz=-0.14, ry=0.05, Ladel=30, Radel=30, Lcodo=60, Rcodo=60)),
                     (0.5, dict(adelante=35, ry=-0.45, rz=-0.12, pieL=-0.5, pieR=-0.05, Ladel=95, Radel=95, Lcodo=5, Rcodo=5, Labrir=10, Rabrir=10, cab=-15)),
                     (0.7, dict(adelante=28, ry=-0.3, pieL=-0.45, Ladel=70, Radel=70)), (1.0, dict(adelante=12, Ladel=50, Radel=50))), 1.2),
    "desgarrar": (_k((0, dict(adelante=12, Ladel=60, Radel=60)), (0.2, dict(Ladel=150, Radel=150, Lcodo=50, Rcodo=50, Labrir=30, Rabrir=30, adelante=-5)),
                     (0.35, dict(Ladel=50, Radel=50, Lcodo=10, Rcodo=10, Labrir=-25, Rabrir=-25, adelante=30, rz=-0.1, pieL=-0.25)),
                     (0.5, dict(Ladel=30, Radel=80, Lcodo=40, Rcodo=20, Labrir=60, Rabrir=-10, giro=20, adelante=28)),
                     (0.65, dict(Ladel=85, Radel=30, Lcodo=20, Rcodo=40, Labrir=-10, Rabrir=60, giro=-20, adelante=28)), (1.0, dict(adelante=12, Ladel=60, Radel=60))), 1.4),
    "mordida": (_k((0, dict(adelante=10, Ladel=60, Radel=60)), (0.3, dict(adelante=-8, cab=-25, Ladel=90, Radel=90, Lcodo=40, Rcodo=40, Labrir=25, Rabrir=25)),
                   (0.45, dict(adelante=35, cab=25, rz=-0.1, pieL=-0.3, Ladel=80, Radel=80, Lcodo=60, Rcodo=60, Labrir=-15, Rabrir=-15)), (1.0, dict(adelante=10, Ladel=60, Radel=60))), 1.1),
    # --- ataques especiales de infectados
    # el Cazador lanza la lengua: se echa atrás, la escupe al frente, engancha y la recoge de un tirón
    "lanzar_lengua": (_k((0, dict(adelante=14, Ladel=40, Radel=40)), (0.16, dict(adelante=-12, cab=-30, Ladel=20, Radel=20, Labrir=35, Rabrir=35, Lcodo=40, Rcodo=40, rz=-0.02)),
                         (0.28, dict(adelante=30, cab=22, rz=-0.1, pieL=-0.3, Ladel=-15, Radel=-15, Labrir=40, Rabrir=40, Lcodo=30, Rcodo=30)),
                         (0.5, dict(adelante=28, cab=18, rz=-0.1, pieL=-0.3, Ladel=-10, Radel=-10, Labrir=40, Rabrir=40)),
                         (0.58, dict(adelante=10, cab=-10, rz=-0.06, pieL=-0.2, ry=0.06, Ladel=30, Radel=30, Lcodo=70, Rcodo=70)),
                         (0.8, dict(adelante=4, cab=-6, ry=0.08, Ladel=45, Radel=45, Lcodo=60, Rcodo=60)), (1.0, dict(adelante=14, Ladel=40, Radel=40))), 2.0),
    # el Caminante se infla y suelta el humo amarillo
    "soplo": (_k((0, dict(adelante=20, Ladel=40, Radel=40)), (0.25, dict(adelante=-14, cab=-25, Ladel=25, Radel=25, Labrir=55, Rabrir=55, Lcodo=50, Rcodo=50)),
                 (0.4, dict(adelante=32, cab=15, rz=-0.08, Ladel=10, Radel=10, Labrir=70, Rabrir=70, Lcodo=20, Rcodo=20)),
                 (0.7, dict(adelante=28, cab=10, rz=-0.08, Ladel=15, Radel=15, Labrir=60, Rabrir=60)), (1.0, dict(adelante=20, Ladel=40, Radel=40))), 2.6),
    # el Eco grita con todo el cuerpo
    "grito": (_k((0, dict(adelante=18, Ladel=50, Radel=50)), (0.2, dict(adelante=28, cab=20, rz=-0.1, Ladel=10, Radel=10, Lcodo=60, Rcodo=60, Labrir=-10, Rabrir=-10)),
                 (0.3, dict(adelante=-20, cab=-40, rz=-0.02, Ladel=-30, Radel=-30, Labrir=50, Rabrir=50, Lcodo=25, Rcodo=25, pieL=-0.2)),
                 (0.75, dict(adelante=-16, cab=-36, rz=-0.03, Ladel=-25, Radel=-25, Labrir=55, Rabrir=55, Lcodo=30, Rcodo=30, pieL=-0.2)),
                 (1.0, dict(adelante=18, Ladel=50, Radel=50))), 2.0),
    # el Crisol escupe ácido
    "escupir_acido": (_k((0, dict(adelante=10, Ladel=40, Radel=40)), (0.25, dict(adelante=-22, cab=-28, Ladel=30, Radel=30, Labrir=30, Rabrir=30)),
                         (0.42, dict(adelante=30, cab=22, rz=-0.08, pieL=-0.25, Ladel=20, Radel=20, Labrir=25, Rabrir=25)),
                         (0.6, dict(adelante=22, cab=12, rz=-0.06, pieL=-0.25)), (1.0, dict(adelante=10, Ladel=40, Radel=40))), 1.8),
}

def base_lengua(C, p, t):
    """La lengua colgante se guarda mientras va la lanzada."""
    if 0.2 < t < 0.86:        # al lanzarla se desenrolla toda: se queda sin la bufanda mientras vuela
        C.escala["Lengua1"] = 0.02; C.escala["Lengua2"] = 0.02

def base_chorro(C, p, t):
    if 0.06 < t < 0.94: C.rociar(True)

def ataque(E, rig, nombre, extra=None):
    if nombre == "lanzar_lengua" and extra is None: extra = base_lengua
    if nombre == "chorro" and extra is None and getattr(E, "extintor", False): extra = base_chorro
    claves, dur = ATAQUES[nombre]
    if E.joroba:
        claves = [(t, {**d}) for t, d in claves]
    return accion(E, rig, claves, dur, base=extra)
