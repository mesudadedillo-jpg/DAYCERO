"""Efectos especiales de los ataques (polvo del extintor, lápices de la ballesta, estelas, impactos...).

Cada efecto es una malla rígida pesada a un hueso FX_* hijo de la raíz. La malla se modela con su
pivote en la cabeza del hueso (H) y ejes del mundo (adelante = -Y). En cada cuadro se le da una
posición P (mundo), una rotación Q (mundo) y una escala S: el vértice v termina en P + Q·S·(v - H).
Con escala casi cero el efecto queda oculto. Los efectos no van a Roblox (allá se usan ParticleEmitter)."""
import math, random
import numpy as np
from mathutils import Vector, Matrix, Quaternion
from props import Pieza, mat

OCULTO = 0.001
ADELANTE = Vector((0, -1, 0))

def mfx(nombre):
    T = {
        "fx_polvo": ((0.95, 0.96, 0.97), 0.9, 0.0, (0.95, 0.96, 1.0, 0.6), 0.55),
        "fx_estela": ((0.86, 0.93, 1.0), 0.3, 0.0, (0.8, 0.9, 1.0, 1.4), 0.26),   # tenue: que no parezca otra arma
        "fx_chispa": ((1.0, 0.86, 0.45), 0.3, 0.0, (1.0, 0.8, 0.35, 7.0), None),
        "fx_chispa_cian": ((0.5, 0.95, 1.0), 0.3, 0.0, (0.4, 0.95, 1.0, 7.0), None),
        "fx_garra": ((0.45, 0.01, 0.03), 0.4, 0.0, (0.9, 0.04, 0.04, 3.0), 0.85),
        "fx_cura": ((0.25, 1.0, 0.45), 0.4, 0.0, (0.2, 1.0, 0.4, 5.0), None),
        "fx_agua": ((0.55, 0.75, 0.95), 0.1, 0.0, (0.4, 0.6, 0.9, 0.4), 0.6),
        "fx_onda": ((0.85, 0.92, 1.0), 0.3, 0.0, (0.7, 0.85, 1.0, 1.5), 0.35),
        "fx_gas": ((0.97, 0.84, 0.12), 0.9, 0.0, (0.95, 0.78, 0.08, 1.2), 0.24),
        "fx_hueso": ((0.86, 0.8, 0.66), 0.45, 0.0, None, None),
        "fx_carne": ((0.33, 0.06, 0.08), 0.35, 0.0, (0.25, 0.02, 0.03, 0.3), None),
        "fx_carne_osc": ((0.12, 0.03, 0.04), 0.4, 0.0, None, None),
        "fx_rojo": ((0.75, 0.01, 0.02), 0.3, 0.0, (1.0, 0.02, 0.02, 9.0), 0.85),
        "fx_ojo": ((1.0, 0.1, 0.06), 0.3, 0.0, (1.0, 0.08, 0.04, 14.0), 0.5),
        "fx_onda_fuerte": ((0.9, 0.95, 1.0), 0.3, 0.0, (0.75, 0.9, 1.0, 3.0), 0.5),
        "fx_acido": ((0.6, 0.9, 0.1), 0.15, 0.0, (0.55, 0.9, 0.05, 3.0), 0.85),
        "fx_lapiz": ((0.95, 0.72, 0.1), 0.6, 0.0, None, None),
        "fx_madera": ((0.85, 0.65, 0.42), 0.8, 0.0, None, None),
        "fx_grafito": ((0.08, 0.08, 0.09), 0.4, 0.2, None, None),
        "fx_goma": ((0.95, 0.5, 0.55), 0.7, 0.0, None, None),
        "fx_lata": ((0.75, 0.76, 0.78), 0.3, 1.0, None, None),
        "fx_tierra": ((0.62, 0.58, 0.52), 0.95, 0.0, (0.3, 0.28, 0.25, 0.2), 0.55),
        "fx_blanco": ((0.93, 0.92, 0.88), 0.85, 0.0, None, None),
        "fx_rojo_mate": ((0.72, 0.06, 0.06), 0.75, 0.0, None, None),
    }
    c, r, me, em, al = T[nombre]
    return mat(nombre, c, r, me, emision=em, alfa=al)

def yaw_a(F):
    """Rotación (Matrix3) alrededor de Z que lleva -Y a la dirección horizontal F."""
    f = Vector((F.x, F.y, 0))
    if f.length < 1e-6: return Matrix.Identity(3)
    f.normalize()
    return Matrix.Rotation(math.atan2(f.x, -f.y), 3, "Z")   # lleva -Y a F

def apuntar(d, roll=0.0):
    """Rotación que lleva -Y a la dirección d (con giro alrededor de d)."""
    d = Vector(d).normalized()
    q = ADELANTE.rotation_difference(d)
    return (q.to_matrix() @ Matrix.Rotation(math.radians(roll), 3, ADELANTE))

def ventana(k, a, b, entrada=0.25, salida=0.35):
    """0..1 dentro de [a, b] con subida y bajada suaves; 0 fuera."""
    if k < a or k > b: return 0.0
    u = (k - a) / max(b - a, 1e-6)
    if u < entrada: return u / entrada
    if u > 1 - salida: return (1 - u) / salida
    return 1.0

class Efecto:
    n_huesos = 1
    def __init__(self, **kw):
        self.__dict__.update(kw)
        self.huesos = []
    def get(self, k, d): return getattr(self, k, d)
    def preparar(self, rig, fn, snaps, n): pass
    def cuadro(self, i, n, snaps):  # -> {hueso: (P, Q, S)}
        return {}
    def mallas(self, H):              # -> [(hueso, Pieza)]
        return []

# ---------------------------------------------------------------- utilidades de pose
def adelante(snap):
    pos, G, T = snap
    f = G["UpperTorso"] @ ADELANTE
    f.z = 0
    return f.normalized() if f.length > 1e-6 else ADELANTE.copy()

def punta(rig, snap, mano):
    """Punta del arma (o del puño) en el mundo."""
    pos, G, T = snap
    p = rig.puntas.get(mano, rig.cola[mano])
    return pos[mano] + G[mano] @ (p - rig.cab[mano])

def mano(rig, snap, h):
    pos, G, T = snap
    return pos[h] + G[h] @ (rig.cola[h] - rig.cab[h])

def pie(rig, snap, h):
    pos, G, T = snap
    return pos[h] + G[h] @ (rig.cola[h] - rig.cab[h])

def cabeza(rig, snap):
    pos, G, T = snap
    return pos["Head"] + G["Head"] @ ((rig.cola["Head"] - rig.cab["Head"]) * 0.45) + adelante(snap) * 0.1

def lugar(rig, snap, donde):
    if donde in ("RightHand", "LeftHand"): return punta(rig, snap, donde)
    if donde in ("RightFoot", "LeftFoot"): return pie(rig, snap, donde)
    if donde == "puno_R": return mano(rig, snap, "RightHand")
    if donde == "puno_L": return mano(rig, snap, "LeftHand")
    if donde == "manos": return (mano(rig, snap, "RightHand") + mano(rig, snap, "LeftHand")) / 2
    if donde == "cabeza": return cabeza(rig, snap)
    if donde == "hombro":
        pos, G, T = snap
        return (pos["LeftUpperArm"] + pos["RightUpperArm"]) / 2 + adelante(snap) * 0.2
    raise ValueError(donde)

# ---------------------------------------------------------------- impacto
class Impacto(Efecto):
    """Destello con astillas y un anillo en el punto del golpe."""
    def preparar(self, rig, fn, snaps, n):
        i = min(n, max(0, round(self.t*n)))
        s = snaps[i]
        self.P = lugar(rig, s, self.donde) + adelante(s) * self.get("avance", 0.04)
        self.Q = yaw_a(adelante(s))
    def get(self, k, d): return getattr(self, k, d)
    def cuadro(self, i, n, snaps):
        k = i / n; d = self.get("dur", 0.16)
        u = (k - self.t) / d
        if u < 0 or u > 1: return {self.huesos[0]: (self.P, self.Q, OCULTO)}
        S = (0.35 + 0.95*min(1, u/0.35)) * (1 if u < 0.55 else max(OCULTO, (1 - u)/0.45))
        Q = self.Q @ Matrix.Rotation(math.radians(40*u), 3, ADELANTE)
        return {self.huesos[0]: (self.P, Q, S*self.get("tam", 1.0))}
    def mallas(self, H):
        p = Pieza("fx_impacto", self.huesos[0]); H = Vector(H)
        mt = mfx(self.get("mat", "fx_chispa"))
        p.esfera(H, 0.045, mt, segs=10)
        rnd = random.Random(7)
        for j in range(9):
            a = 2*math.pi*j/9 + rnd.uniform(-0.2, 0.2)
            d = Vector((math.cos(a), -0.35*rnd.random(), math.sin(a))).normalized()
            L = rnd.uniform(0.14, 0.24)
            p.cil(H + d*0.04, H + d*L, 0.012, mt, segs=5, r2=0.001)
        me_r = self.get("anillo", True)
        if me_r:
            for j in range(24):   # anillo de cuentas (frente a quien golpea)
                a = 2*math.pi*j/24
                p.esfera(H + Vector((0.17*math.cos(a), 0.0, 0.17*math.sin(a))), 0.012, mfx("fx_estela"), segs=6)
        return [(self.huesos[0], p)]

# ---------------------------------------------------------------- estela del arma
class Estela(Efecto):
    """Cinta que sigue a la punta del arma durante el golpe; se arma de la trayectoria real."""
    n_huesos = 4
    def preparar(self, rig, fn, snaps, n):
        a, b = self.a, self.b
        pts = []
        pasos = 28
        for j in range(pasos + 1):
            t = a + (b - a)*j/pasos
            s = rig.muestra(fn, t)
            tip = lugar(rig, s, self.donde)
            hb = {"puno_R": "RightHand", "puno_L": "LeftHand"}.get(self.donde, self.donde)
            base = s[0][hb]                                  # muñeca o tobillo
            inner = tip + (base - tip) * self.get("ancho", 0.28)
            pts.append((t, tip, inner, adelante(s)))
        self.pts = pts
        # 4 tramos, cada uno con su centro
        self.tramos = []
        for q in range(4):
            seg = pts[q*7:(q + 1)*7 + 1]
            c = sum((p[1] + p[2] for p in seg), Vector()) / (2*len(seg))
            self.tramos.append((seg, c))
    def get(self, k, d): return getattr(self, k, d)
    def cuadro(self, i, n, snaps):
        k = i / n
        out = {}
        for q, (seg, c) in enumerate(self.tramos):
            t_on = seg[min(3, len(seg) - 1)][0]
            vida = self.get("vida", 0.09)
            u = (k - t_on) / vida
            if u < 0 or u > 1: S = OCULTO
            else: S = 1.0 if u < 0.4 else max(OCULTO, 1 - (u - 0.4)/0.6)
            out[self.huesos[q]] = (c, Matrix.Identity(3), S)
        return out
    def mallas(self, H):
        H = Vector(H); res = []
        for q, (seg, c) in enumerate(self.tramos):
            p = Pieza("fx_estela", self.huesos[q])
            mt = mfx(self.get("mat", "fx_estela"))
            for (t0, a0, b0, f0), (t1, a1, b1, f1) in zip(seg, seg[1:]):
                for off in self.get("offsets", [Vector()]):
                    quad = [a0 + off - c + H, a1 + off - c + H, b1 + off - c + H, b0 + off - c + H]
                    p.cara(quad, mt)
            res.append((self.huesos[q], p))
        return res

class Garras(Estela):
    """Tres zarpazos paralelos detrás de la mano."""
    def preparar(self, rig, fn, snaps, n):
        self.ancho = 0.4; self.mat = "fx_garra"
        s = rig.muestra(fn, (self.a + self.b)/2)
        pos, G, T = s
        lado = G[self.donde] @ Vector((1, 0, 0))
        self.offsets = [lado*0.045*j for j in (-1, 0, 1)]
        super().preparar(rig, fn, snaps, n)

# ---------------------------------------------------------------- polvo del extintor
class Chorro(Efecto):
    """Cono de polvo blanco que sale de la boquilla y dos bocanadas que se alejan."""
    n_huesos = 3
    def preparar(self, rig, fn, snaps, n):
        self.P, self.F = [], []
        for s in snaps:
            pos, G, T = s
            if "PropBoquilla" in pos:      # sale de la punta de la boquilla, hacia donde apunta
                b = "PropBoquilla"
                self.P.append(pos[b].copy()); self.F.append((G[b] @ (rig.cola[b] - rig.cab[b])).normalized())
                continue
            m = (mano(rig, s, "RightHand") + mano(rig, s, "LeftHand"))/2
            f = adelante(s)
            self.P.append(m + f*0.06 + Vector((0, 0, 0.02)))
            self.F.append((f + Vector((0, 0, -0.12))).normalized())
    def cuadro(self, i, n, snaps):
        k = i/n; out = {}
        w = ventana(k, self.a, self.b, 0.12, 0.18)
        jit = 1 + 0.06*math.sin(i*2.1) + 0.04*math.sin(i*5.3)
        out[self.huesos[0]] = (self.P[i], apuntar(self.F[i], roll=i*23), max(OCULTO, w*jit))
        for j in (1, 2):
            per = 0.22
            fase = ((k - self.a) / per + j*0.5) % 1.0
            vivo = self.a + 0.05 < k < self.b + 0.1
            d = 0.6 + 0.9*fase
            S = (0.5 + 0.9*fase) * (1 - fase**2) if vivo else OCULTO
            out[self.huesos[j]] = (self.P[i] + self.F[i]*d, apuntar(self.F[i], roll=j*70 + i*11), max(OCULTO, S))
        return out
    def mallas(self, H):
        H = Vector(H); mt = mfx("fx_polvo"); rnd = random.Random(3); res = []
        p = Pieza("fx_polvo", self.huesos[0])
        for j in range(26):                     # cono: crece hacia adelante (-Y)
            u = j / 25
            r = 0.04 + 0.22*u
            c = H + Vector((rnd.uniform(-1, 1)*r*0.5, -0.05 - 0.85*u, rnd.uniform(-1, 1)*r*0.5))
            p.esfera(c, r*rnd.uniform(0.7, 1.1), mt, segs=8)
        res.append((self.huesos[0], p))
        for j in (1, 2):
            q = Pieza("fx_polvo", self.huesos[j])
            for _ in range(7):
                q.esfera(H + Vector((rnd.uniform(-0.12, 0.12), rnd.uniform(-0.1, 0.1), rnd.uniform(-0.1, 0.1))), rnd.uniform(0.08, 0.15), mt, segs=8)
            res.append((self.huesos[j], q))
        return res

class Bocanada(Efecto):
    """Nube corta de polvo en un punto (golpe con el extintor)."""
    def preparar(self, rig, fn, snaps, n):
        s = snaps[min(n, round(self.t*n))]
        self.P = lugar(rig, s, self.donde); self.Q = yaw_a(adelante(s))
    def cuadro(self, i, n, snaps):
        u = (i/n - self.t) / 0.3
        S = OCULTO if (u < 0 or u > 1) else (0.4 + 1.0*u) * (1 - u**1.5)
        return {self.huesos[0]: (self.P + Vector((0, 0, 0.15*max(0, u))), self.Q, max(OCULTO, S))}
    def mallas(self, H):
        H = Vector(H); rnd = random.Random(11); p = Pieza("fx_polvo", self.huesos[0])
        for _ in range(10):
            p.esfera(H + Vector((rnd.uniform(-0.18, 0.18), rnd.uniform(-0.15, 0.1), rnd.uniform(-0.1, 0.15))), rnd.uniform(0.07, 0.14), mfx(getattr(self, "mat", "fx_polvo")), segs=8)
        return [(self.huesos[0], p)]

# ---------------------------------------------------------------- lápices de la ballesta
DIANA_D = 2.6     # distancia de la diana de práctica de Vale
DIANA_Z = 1.2     # altura del centro de la diana

class Lapices(Efecto):
    """Tres lápices que salen de la ballesta y se quedan clavados en la diana."""
    n_huesos = 3
    def preparar(self, rig, fn, snaps, n):
        s = snaps[min(n, round(self.t*n))]
        f = adelante(s)
        self.O = mano(rig, s, "RightHand") + f*0.45 + Vector((0, 0, 0.04))
        C = mano(rig, s, "RightHand") + f*(0.45 + DIANA_D); C.z = DIANA_Z      # centro de la diana
        lado = Vector((-f.y, f.x, 0)).normalized()
        blancos = [C + Vector((0, 0, 0.03)), C + lado*0.09 - Vector((0, 0, 0.05)), C - lado*0.08 + Vector((0, 0, 0.1))]
        self.dirs = [(b - self.O).normalized() for b in blancos]
        self.dist = [(b - self.O).length + 0.01 for b in blancos]   # la punta se entierra un poco
        self.dur_s = n / 30.0
    def cuadro(self, i, n, snaps):
        k = i/n; out = {}
        v = 9.0
        for j, d in enumerate(self.dirs):
            t0 = self.t + 0.06*j                  # uno tras otro
            dt = (k - t0) * self.dur_s
            if dt < 0 or k > 0.97:
                out[self.huesos[j]] = (self.O, apuntar(d), OCULTO); continue
            llega = self.dist[j]/v
            tt = min(dt, llega)                   # al llegar a la diana se queda clavado
            P = self.O + d*v*tt                   # la punta va a la cara de la diana (centro del lápiz 0.156 detrás)
            P = P - d*0.156*min(1.0, tt/llega)
            temblor = 0.0 if dt < llega else 4.0*math.exp(-(dt - llega)*18)*math.sin((dt - llega)*90)
            out[self.huesos[j]] = (P, apuntar(d) @ Matrix.Rotation(math.radians(temblor), 3, "X"), 1.8)
        return out
    def mallas(self, H):
        H = Vector(H); res = []
        for j in range(3):
            p = Pieza("fx_lapiz", self.huesos[j])
            a = H + Vector((0, 0.09, 0)); b = H + Vector((0, -0.07, 0))
            p.cil(a, b, 0.0042, mfx("fx_lapiz"), segs=6)                                   # cuerpo hexagonal
            p.cil(b, b + Vector((0, -0.022, 0)), 0.0042, mfx("fx_madera"), segs=6, r2=0.0012)  # punta de madera
            p.cil(b + Vector((0, -0.022, 0)), b + Vector((0, -0.028, 0)), 0.0012, mfx("fx_grafito"), segs=6, r2=0.0002)
            p.cil(a, a + Vector((0, 0.012, 0)), 0.0045, mfx("fx_lata"), segs=10)              # casquillo
            p.cil(a + Vector((0, 0.012, 0)), a + Vector((0, 0.024, 0)), 0.0042, mfx("fx_goma"), segs=10)
            res.append((self.huesos[j], p))
        return res

class Diana(Efecto):
    """Diana de práctica que aparece frente a Vale para el tiro."""
    n_huesos = 1
    def preparar(self, rig, fn, snaps, n):
        s = snaps[min(n, round(self.t*n))]
        f = adelante(s)
        P = mano(rig, s, "RightHand") + f*(0.45 + DIANA_D); P.z = DIANA_Z; self.P = P; self.f = f
    def cuadro(self, i, n, snaps):
        k = i/n
        S = ventana(k, 0.04, 0.99, entrada=0.12, salida=0.04)
        return {self.huesos[0]: (self.P, yaw_a(self.f), max(OCULTO, min(1.0, S*1.6)))}
    def mallas(self, H):
        H = Vector(H); p = Pieza("fx_diana", self.huesos[0])
        anillos = [(0.32, "fx_blanco"), (0.26, "fx_rojo_mate"), (0.2, "fx_blanco"), (0.14, "fx_rojo_mate"), (0.08, "fx_blanco"), (0.035, "fx_rojo_mate")]
        for q, (r, mt) in enumerate(anillos):    # la cara mira hacia Vale (+Y local)
            p.cil(H + Vector((0, 0.002*q, 0)), H + Vector((0, -0.04, 0)), r, mfx(mt), segs=40)
        p.cil(H + Vector((0, -0.04, 0)), H + Vector((0, -0.06, 0)), 0.33, mfx("fx_madera"), segs=40)   # respaldo de paja
        base = H + Vector((0, -0.05, -0.3))
        for a in (-35, 35, 180):                  # tripié
            pie = Vector((base.x + math.sin(math.radians(a))*0.35, base.y - math.cos(math.radians(a))*0.25 - 0.05, H.z - DIANA_Z))   # llega al piso
            p.cil(base, pie, 0.014, mfx("fx_madera"), segs=8)
        return [(self.huesos[0], p)]

# ---------------------------------------------------------------- polvo en el piso
class PolvoSuelo(Efecto):
    def preparar(self, rig, fn, snaps, n):
        s = snaps[min(n, round(self.t*n))]
        p = pie(rig, s, self.get("pie", "LeftFoot")) if self.donde == "pie" else lugar(rig, s, self.donde)
        self.P = Vector((p.x, p.y, 0.03))
    def get(self, k, d): return getattr(self, k, d)
    def cuadro(self, i, n, snaps):
        u = (i/n - self.t) / 0.3
        S = OCULTO if (u < 0 or u > 1) else (0.5 + 0.9*u) * (1 - u**2)
        return {self.huesos[0]: (self.P, Matrix.Identity(3), max(OCULTO, S))}
    def mallas(self, H):
        H = Vector(H); rnd = random.Random(5); p = Pieza("fx_polvo", self.huesos[0])
        for j in range(12):
            a = 2*math.pi*j/12
            p.esfera(H + Vector((0.28*math.cos(a), 0.28*math.sin(a), 0.02)), rnd.uniform(0.06, 0.1), mfx("fx_tierra"), esc=(1.3, 1.3, 0.6), segs=8)
        return [(self.huesos[0], p)]

# ---------------------------------------------------------------- curación (botiquín)
class Cruces(Efecto):
    def preparar(self, rig, fn, snaps, n):
        s = snaps[min(n, round(self.t*n))]
        self.P = lugar(rig, s, self.donde) + adelante(s)*0.1; self.Q = yaw_a(adelante(s))
    def cuadro(self, i, n, snaps):
        u = (i/n - self.t) / 0.4
        if u < 0 or u > 1: return {self.huesos[0]: (self.P, self.Q, OCULTO)}
        S = min(1, u/0.2) * (1 if u < 0.7 else (1 - u)/0.3)
        return {self.huesos[0]: (self.P + Vector((0, 0, 0.35*u)), self.Q, max(OCULTO, S))}
    def mallas(self, H):
        H = Vector(H); p = Pieza("fx_cura", self.huesos[0])
        for (x, z, t) in ((0, 0, 1.0), (-0.16, -0.08, 0.7), (0.15, 0.1, 0.6), (0.05, 0.22, 0.5)):
            c = H + Vector((x, 0, z))
            p.caja(c, (0.03*t, 0.012, 0.1*t), mfx("fx_cura")); p.caja(c, (0.1*t, 0.012, 0.03*t), mfx("fx_cura"))
        return [(self.huesos[0], p)]

# ---------------------------------------------------------------- gotas (trapeador)
class Gotas(Efecto):
    def preparar(self, rig, fn, snaps, n):
        s = snaps[min(n, round(self.t*n))]
        self.P = lugar(rig, s, self.donde); self.Q = yaw_a(adelante(s)); self.F = adelante(s)
    def cuadro(self, i, n, snaps):
        u = (i/n - self.t) / 0.3
        if u < 0 or u > 1: return {self.huesos[0]: (self.P, self.Q, OCULTO)}
        P = self.P + self.F*0.5*u + Vector((0, 0, 0.25*u - 0.6*u*u))
        return {self.huesos[0]: (P, self.Q, 0.6 + 0.8*u if u < 0.8 else max(OCULTO, (1 - u)*7))}
    def mallas(self, H):
        H = Vector(H); rnd = random.Random(9); p = Pieza("fx_agua", self.huesos[0])
        for _ in range(16):
            p.esfera(H + Vector((rnd.uniform(-0.25, 0.25), rnd.uniform(-0.2, 0.05), rnd.uniform(-0.1, 0.15))), rnd.uniform(0.012, 0.03), mfx("fx_agua"), esc=(1, 1, 1.4), segs=6)
        return [(self.huesos[0], p)]

# ---------------------------------------------------------------- especiales de infectados
class Nube(Efecto):
    def preparar(self, rig, fn, snaps, n):
        self.P = [Vector((s[0]["UpperTorso"].x, s[0]["UpperTorso"].y, 0.9)) for s in snaps]
    def cuadro(self, i, n, snaps):
        k = i/n
        if k < self.a or k > 0.97: S = OCULTO
        else:
            u = (k - self.a) / (0.97 - self.a)
            S = min(1, u/0.25) * (0.6 + 0.6*min(1, u*1.5)) * (1 if k < 0.9 else (0.97 - k)/0.07)
        P = self.P[min(i, len(self.P) - 1)] if k < 0.4 else self.P[round(0.4*n)]   # se queda donde la soltó
        P = P + Vector((0, 0, 0.12*max(0, k - 0.4)))
        return {self.huesos[0]: (P, Matrix.Rotation(math.radians(25*k), 3, "Z"), max(OCULTO, S))}
    def mallas(self, H):
        H = Vector(H); rnd = random.Random(13); p = Pieza("fx_gas", self.huesos[0])
        for _ in range(34):
            a = rnd.uniform(0, 2*math.pi); r = rnd.uniform(0.35, 0.9)
            p.esfera(H + Vector((r*math.cos(a), r*math.sin(a), rnd.uniform(-0.75, 0.3))), rnd.uniform(0.1, 0.2), mfx("fx_gas"), segs=8)
        return [(self.huesos[0], p)]

class Ondas(Efecto):
    """Anillos de sonido que salen de la boca (grito)."""
    n_huesos = 3
    def preparar(self, rig, fn, snaps, n):
        self.P = [cabeza(rig, s) for s in snaps]; self.F = [adelante(s) for s in snaps]
    def cuadro(self, i, n, snaps):
        k = i/n; out = {}
        for j in range(3):
            t0 = self.a + 0.12*j
            u = (k - t0) / 0.35
            if u < 0 or u > 1: out[self.huesos[j]] = (self.P[i], yaw_a(self.F[i]), OCULTO); continue
            out[self.huesos[j]] = (self.P[i] + self.F[i]*(0.1 + 0.9*u), yaw_a(self.F[i]), max(OCULTO, (0.3 + 1.3*u)*(1 - u**3)))
        return out
    def mallas(self, H):
        H = Vector(H); res = []
        for j in range(3):
            p = Pieza("fx_onda", self.huesos[j])
            for q in range(32):
                a = 2*math.pi*q/32
                p.esfera(H + Vector((0.25*math.cos(a), 0, 0.25*math.sin(a))), 0.018, mfx("fx_onda"), esc=(1.6, 0.6, 1.6), segs=6)
            res.append((self.huesos[j], p))
        return res

class Acido(Efecto):
    """Escupitajo de ácido: gota que vuela y charco al caer."""
    n_huesos = 2
    def preparar(self, rig, fn, snaps, n):
        s = snaps[min(n, round(self.t*n))]
        self.O = cabeza(rig, s); self.F = adelante(s); self.dur_s = n/30.0
        self.v = self.F*4.0 + Vector((0, 0, 0.8)); g = 9.8
        # tiempo hasta el piso
        z0 = self.O.z; vz = self.v.z
        self.tv = (vz + math.sqrt(vz*vz + 2*g*z0)) / g
        self.L = self.O + self.v*self.tv + Vector((0, 0, -0.5*g*self.tv**2)); self.L.z = 0.02
    def cuadro(self, i, n, snaps):
        dt = (i/n - self.t) * self.dur_s
        out = {}
        if 0 <= dt <= self.tv:
            P = self.O + self.v*dt + Vector((0, 0, -4.9*dt*dt))
            out[self.huesos[0]] = (P, apuntar(self.v + Vector((0, 0, -9.8*dt))), 1.0)
        else:
            out[self.huesos[0]] = (self.O, Matrix.Identity(3), OCULTO)
        u = (dt - self.tv) / 0.6
        S = OCULTO if (u < 0 or u > 1) else min(1, u*4) * (1 if u < 0.6 else (1 - u)/0.4)
        out[self.huesos[1]] = (self.L, Matrix.Identity(3), max(OCULTO, S))
        return out
    def mallas(self, H):
        H = Vector(H); rnd = random.Random(17)
        a = Pieza("fx_acido", self.huesos[0])
        a.esfera(H, 0.08, mfx("fx_acido"), esc=(0.8, 1.6, 0.8), segs=12)
        for _ in range(4):
            a.esfera(H + Vector((rnd.uniform(-0.03, 0.03), rnd.uniform(0.05, 0.15), rnd.uniform(-0.03, 0.03))), 0.018, mfx("fx_acido"), segs=6)
        b = Pieza("fx_acido", self.huesos[1])
        b.esfera(H, 0.3, mfx("fx_acido"), esc=(1, 1, 0.06), segs=14)
        for _ in range(8):
            ang = rnd.uniform(0, 2*math.pi); r = rnd.uniform(0.25, 0.42)
            b.esfera(H + Vector((r*math.cos(ang), r*math.sin(ang), 0)), rnd.uniform(0.03, 0.07), mfx("fx_acido"), esc=(1, 1, 0.3), segs=8)
        return [(self.huesos[0], a), (self.huesos[1], b)]

# ---------------------------------------------------------------- humo amarillo que se queda en el aire
class Humo(Efecto):
    n_huesos = 6
    def preparar(self, rig, fn, snaps, n):
        s = snaps[min(n, round(self.t*n))]
        self.O = cabeza(rig, s) + Vector((0, 0, -0.06)); F = adelante(s)
        rnd = random.Random(21)
        self.dest = []
        for j in range(6):
            d = (Matrix.Rotation(math.radians(rnd.uniform(-35, 35)), 3, "Z") @ F)
            dist = 0.7 + 0.35*j + rnd.uniform(-0.1, 0.1)
            self.dest.append(self.O + d*dist + Vector((0, 0, rnd.uniform(-0.35, 0.25))))
    def cuadro(self, i, n, snaps):
        k = i/n; out = {}
        for j in range(6):
            t0 = self.t + 0.025*j
            if k < t0 or k > 0.98:
                out[self.huesos[j]] = (self.O, Matrix.Identity(3), OCULTO); continue
            u = min(1, (k - t0)/0.22); e = 1 - (1 - u)**3
            P = self.O.lerp(self.dest[j], e) + Vector((0, 0, 0.18*max(0, k - t0 - 0.22)))
            S = (0.35 + 0.75*e + 0.25*max(0, k - t0 - 0.22)) * (1 if k < 0.9 else max(OCULTO, (0.98 - k)/0.08))
            out[self.huesos[j]] = (P, Matrix.Rotation(math.radians(40*k + 60*j), 3, "Z"), max(OCULTO, S))
        return out
    def mallas(self, H):
        H = Vector(H); rnd = random.Random(23); res = []
        for j in range(6):
            p = Pieza("fx_humo", self.huesos[j])
            for _ in range(7):
                p.esfera(H + Vector((rnd.uniform(-0.2, 0.2), rnd.uniform(-0.2, 0.2), rnd.uniform(-0.12, 0.12))), rnd.uniform(0.13, 0.24), mfx("fx_gas"), segs=8)
            res.append((self.huesos[j], p))
        return res

# ---------------------------------------------------------------- lengua del Cazador de Gancho
class LenguaLanzada(Efecto):
    """La lengua sale de la boca, vuela al frente con un latigazo, engancha y regresa."""
    N = 10; LMAX = 3.2
    n_huesos = 11
    def L(self, k):
        a, b, c, d = 0.26, 0.42, 0.56, 0.84
        if k < a or k > d: return 0.0
        if k < b: u = (k - a)/(b - a); return self.LMAX*(1 - (1 - u)**3)
        if k < c: return self.LMAX*(1 - 0.06*math.sin(math.pi*(k - b)/(c - b)))
        u = (k - c)/(d - c); return self.LMAX*(1 - u*u)
    def preparar(self, rig, fn, snaps, n):
        self.O = [cabeza(rig, s) + Vector((0, 0, -0.05)) for s in snaps]
        self.F = [(adelante(s) + Vector((0, 0, 0.04))).normalized() for s in snaps]
    def cuadro(self, i, n, snaps):
        k = i/n; L = self.L(k); out = {}
        O, F = self.O[i], self.F[i]
        lat = F.cross(Vector((0, 0, 1))).normalized(); up = lat.cross(F).normalized()
        amp = (0.12 + 0.3*max(0, 1 - L/self.LMAX))*(1 if k < 0.42 else 0.5)
        def onda(x):  # x en 0..1 a lo largo de la lengua
            return lat*amp*math.sin(math.pi*x)*math.sin(6*x + 18*k) + up*0.6*amp*math.sin(math.pi*x)*math.cos(5*x + 15*k) - up*0.08*x*x*L/self.LMAX
        if L < 0.06:
            for b in self.huesos: out[b] = (O, Matrix.Identity(3), OCULTO)
            return out
        for j in range(self.N):
            x0, x1 = j/self.N, (j + 1)/self.N
            p0 = O + F*L*x0 + onda(x0); p1 = O + F*L*x1 + onda(x1)
            out[self.huesos[j]] = ((p0 + p1)/2, apuntar(p1 - p0), 1.0)
        tip = O + F*L + onda(1.0)
        gancho = 0.0
        if 0.42 <= k <= 0.56: gancho = math.sin(math.pi*(k - 0.42)/0.14)
        Q = apuntar(F) @ Matrix.Rotation(math.radians(-55*gancho), 3, "X")
        out[self.huesos[self.N]] = (tip, Q, 1.0)
        return out
    def mallas(self, H):
        H = Vector(H); res = []; rnd = random.Random(31)
        seg = self.LMAX/self.N
        for j in range(self.N):
            p = Pieza("fx_lengua", self.huesos[j])
            r = 0.036 - 0.0013*j
            p.esfera(H, r, mfx("fx_carne"), esc=(1.0, seg*0.62/r, 1.0), segs=14)   # tramo carnoso, sin tapas
            for q in range(5):     # verrugas y venas
                a = rnd.uniform(0, 2*math.pi); y = rnd.uniform(-seg*0.45, seg*0.45)
                p.esfera(H + Vector((math.cos(a)*r*0.9, y, math.sin(a)*r*0.9)), r*0.28, mfx("fx_carne_osc"), segs=6)
            res.append((self.huesos[j], p))
        g = Pieza("fx_anzuelo", self.huesos[self.N]); mt = mfx("fx_hueso")
        pts = [Vector((0, 0.03, 0)), Vector((0, -0.08, 0)), Vector((0, -0.13, -0.035)), Vector((0, -0.12, -0.1)), Vector((0, -0.06, -0.13)), Vector((0, -0.02, -0.09))]
        rr = [0.03, 0.022, 0.02, 0.018, 0.015, 0.009]
        for a, b, r1, r2 in zip(pts, pts[1:], rr, rr[1:]):
            g.cil(H + a, H + b, r1, mt, segs=10, r2=r2); g.esfera(H + b, r2, mt, segs=8)
        g.cil(H + pts[-1], H + pts[-1] + Vector((0, 0.012, 0.045)), 0.009, mt, segs=8, r2=0.001)   # punta
        g.cil(H + pts[-2], H + pts[-2] + Vector((0, 0.04, -0.01)), 0.008, mt, segs=8, r2=0.001)    # lengüeta
        g.esfera(H + Vector((0, 0.03, 0)), 0.04, mfx("fx_carne"), segs=10)                        # donde se pega a la lengua
        res.append((self.huesos[self.N], g))
        return res

# ---------------------------------------------------------------- grito fuerte del Eco
class OndasFuertes(Efecto):
    n_huesos = 7
    def preparar(self, rig, fn, snaps, n):
        self.P = [cabeza(rig, s) for s in snaps]; self.F = [adelante(s) for s in snaps]
    def cuadro(self, i, n, snaps):
        k = i/n; out = {}
        for j in range(6):
            t0 = self.a + 0.075*j
            u = (k - t0)/0.3
            if u < 0 or u > 1 or k > self.b: out[self.huesos[j]] = (self.P[i], yaw_a(self.F[i]), OCULTO); continue
            out[self.huesos[j]] = (self.P[i] + self.F[i]*(0.1 + 1.9*u), yaw_a(self.F[i]), max(OCULTO, (0.4 + 2.8*u)*(1 - u**2)))
        w = ventana(k, self.a, self.b, 0.1, 0.2)
        jit = 1 + 0.15*math.sin(i*1.7)
        out[self.huesos[6]] = (self.P[i] + self.F[i]*0.1, yaw_a(self.F[i]) @ Matrix.Rotation(math.radians(i*17), 3, ADELANTE), max(OCULTO, w*jit))
        return out
    def mallas(self, H):
        H = Vector(H); res = []
        for j in range(6):
            p = Pieza("fx_onda", self.huesos[j])
            for q in range(40):
                a = 2*math.pi*q/40
                p.esfera(H + Vector((0.25*math.cos(a), 0, 0.25*math.sin(a))), 0.02, mfx("fx_onda_fuerte"), esc=(1.8, 0.5, 1.8), segs=6)
            res.append((self.huesos[j], p))
        p = Pieza("fx_onda", self.huesos[6]); rnd = random.Random(41)
        for q in range(14):          # rayas de sonido que salen de la boca
            a = 2*math.pi*q/14; r0 = 0.08; r1 = rnd.uniform(0.35, 0.6); L = rnd.uniform(0.6, 1.1)
            p.cil(H + Vector((r0*math.cos(a), -0.05, r0*math.sin(a))), H + Vector((r1*math.cos(a), -L, r1*math.sin(a))), 0.008, mfx("fx_onda_fuerte"), segs=5, r2=0.001)
        res.append((self.huesos[6], p))
        return res

# ---------------------------------------------------------------- mordida
class Mordida(Efecto):
    n_huesos = 2
    def preparar(self, rig, fn, snaps, n):
        s = snaps[min(n, round(self.t*n))]
        self.P = cabeza(rig, s) + adelante(s)*0.14 + Vector((0, 0, -0.04)); self.Q = yaw_a(adelante(s))
    def cuadro(self, i, n, snaps):
        u = (i/n - (self.t - 0.06))/0.2
        if u < 0 or u > 1: return {b: (self.P, self.Q, OCULTO) for b in self.huesos}
        cierre = min(1, u/0.35); S = 1.0 if u < 0.6 else max(OCULTO, (1 - u)/0.4)
        d = 0.09*(1 - cierre)
        return {self.huesos[0]: (self.P + Vector((0, 0, d)), self.Q, S), self.huesos[1]: (self.P - Vector((0, 0, d)), self.Q, S)}
    def mallas(self, H):
        H = Vector(H); res = []
        for j, sg in enumerate((1, -1)):
            p = Pieza("fx_mordida", self.huesos[j])
            for q in range(9):
                a = math.pi*(0.15 + 0.7*q/8)
                c = H + Vector((0.11*math.cos(a), -0.05*math.sin(a), sg*0.012))
                p.cil(c, c + Vector((0, 0, -sg*0.04)), 0.011, mfx("fx_chispa"), segs=5, r2=0.001)
            for q in range(16):
                a = math.pi*(0.1 + 0.8*q/15)
                p.esfera(H + Vector((0.12*math.cos(a), -0.055*math.sin(a), sg*0.016)), 0.008, mfx("fx_chispa"), segs=5)
            res.append((self.huesos[j], p))
        return res

# ---------------------------------------------------------------- el Alfa da órdenes
class Pulso(Efecto):
    """Onda roja por el piso: la orden que mueve a los demás."""
    def preparar(self, rig, fn, snaps, n):
        s = snaps[min(n, round(self.t*n))]
        pos = s[0]; self.P = Vector((pos["LowerTorso"].x, pos["LowerTorso"].y, 0.02))
    def cuadro(self, i, n, snaps):
        u = (i/n - self.t)/self.get("dur", 0.4)
        if u < 0 or u > 1: return {self.huesos[0]: (self.P, Matrix.Identity(3), OCULTO)}
        return {self.huesos[0]: (self.P, Matrix.Rotation(math.radians(30*u), 3, "Z"), max(OCULTO, self.get("tam", 6.0)*(0.08 + 0.92*u)))}
    def mallas(self, H):
        H = Vector(H); p = Pieza("fx_pulso", self.huesos[0])
        for q in range(48):
            a = 2*math.pi*q/48
            p.esfera(H + Vector((0.5*math.cos(a), 0.5*math.sin(a), 0)), 0.03, mfx("fx_rojo"), esc=(1.6, 1.6, 0.35), segs=6)
        for q in range(12):          # marcas como de reloj
            a = 2*math.pi*q/12
            p.caja(Vector((0.44, 0, 0)), (0.05, 0.016, 0.006), mfx("fx_rojo"),
                   M=Matrix.Translation(H) @ Matrix.Rotation(a, 4, "Z"))
        return [(self.huesos[0], p)]

class OjosEncendidos(Efecto):
    def preparar(self, rig, fn, snaps, n):
        self.P = []
        for s in snaps:
            pos, G, T = s
            self.P.append(pos["Head"] + G["Head"] @ ((rig.cola["Head"] - rig.cab["Head"])*0.38) + adelante(s)*0.075)
    def cuadro(self, i, n, snaps):
        k = i/n; w = ventana(k, self.a, self.b, 0.15, 0.35)
        pul = 1 + 0.2*math.sin(i*0.9)
        return {self.huesos[0]: (self.P[i], yaw_a(adelante(snaps[i])), max(OCULTO, w*pul))}
    def mallas(self, H):
        H = Vector(H); p = Pieza("fx_ojos", self.huesos[0])
        for sx in (1, -1):
            p.esfera(H + Vector((sx*0.03, 0, 0)), 0.035, mfx("fx_ojo"), esc=(1.3, 0.5, 0.8), segs=10)
            p.cil(H + Vector((sx*0.03, -0.01, 0)), H + Vector((sx*0.06, 0.04, 0.0)), 0.01, mfx("fx_ojo"), segs=6, r2=0.001)   # estela de luz
        return [(self.huesos[0], p)]

class Marca(Efecto):
    """El Alfa señala y aparece una marca roja en el piso, adonde manda a los suyos."""
    n_huesos = 2
    def preparar(self, rig, fn, snaps, n):
        s = snaps[min(n, round(self.t*n))]
        pos = s[0]; F = adelante(s)
        self.P = Vector((pos["LowerTorso"].x, pos["LowerTorso"].y, 0.02)) + F*2.6
    def cuadro(self, i, n, snaps):
        u = (i/n - self.t)/0.5
        if u < 0 or u > 1: return {b: (self.P, Matrix.Identity(3), OCULTO) for b in self.huesos}
        S = min(1, u/0.15) * (1 if u < 0.75 else (1 - u)/0.25)
        return {self.huesos[0]: (self.P, Matrix.Rotation(math.radians(60*u), 3, "Z"), max(OCULTO, S)),
                self.huesos[1]: (self.P, Matrix.Identity(3), max(OCULTO, S*(1 + 0.2*math.sin(i))))}
    def mallas(self, H):
        H = Vector(H); a = Pieza("fx_marca", self.huesos[0]); mt = mfx("fx_rojo")
        for q in range(36):
            t = 2*math.pi*q/36
            a.esfera(H + Vector((0.45*math.cos(t), 0.45*math.sin(t), 0)), 0.025, mt, esc=(1.6, 1.6, 0.35), segs=6)
            if q % 3 == 0: a.esfera(H + Vector((0.3*math.cos(t), 0.3*math.sin(t), 0)), 0.02, mt, esc=(1.3, 1.3, 0.3), segs=6)
        for t in (0, math.pi/2):
            a.caja(Vector((0, 0, 0)), (0.7, 0.025, 0.006), mt, M=Matrix.Translation(H) @ Matrix.Rotation(t, 4, "Z"))
        b = Pieza("fx_marca", self.huesos[1])
        b.cil(H, H + Vector((0, 0, 1.6)), 0.05, mt, segs=12, r2=0.005)                                # columna de luz
        return [(self.huesos[0], a), (self.huesos[1], b)]

# ---------------------------------------------------------------- qué efecto lleva cada ataque
def efectos_de(kind, rec):
    """Lista de efectos para un ataque/gesto. 'kind' es el nombre del ataque o del gesto."""
    arma_larga = getattr(rec, "_arma_larga", True)
    I, E, G = Impacto, Estela, Garras
    T = {
        "golpe_arriba": lambda: [E(donde="RightHand", a=0.3, b=0.47), I(donde="RightHand", t=0.46), PolvoSuelo(donde="RightHand", t=0.47)],
        "tajo_reves": lambda: [E(donde="RightHand", a=0.3, b=0.52), I(donde="RightHand", t=0.5)],
        "empujar_rematar": lambda: [I(donde="LeftHand", t=0.35, tam=0.7), E(donde="RightHand", a=0.55, b=0.73), I(donde="RightHand", t=0.72)],
        "punos": lambda: [I(donde="puno_L", t=0.15, tam=0.6, anillo=False), I(donde="puno_R", t=0.45, tam=0.85), I(donde="puno_L", t=0.75, tam=0.7, anillo=False)],
        "embestida_hombro": lambda: [I(donde="hombro", t=0.5, tam=1.2), PolvoSuelo(donde="pie", t=0.5)],
        "patada_frontal": lambda: [E(donde="RightFoot", a=0.25, b=0.44, ancho=0.3), I(donde="RightFoot", t=0.42)],
        "patada_lateral": lambda: [E(donde="RightFoot", a=0.25, b=0.47, ancho=0.3), I(donde="RightFoot", t=0.45)],
        "disparar": lambda: [Diana(t=0.53), Lapices(t=0.53), I(donde="manos", t=0.53, tam=0.45, anillo=False, avance=0.4)],
        "chorro": lambda: [Chorro(a=0.15, b=0.88)],
        "golpe_extintor": lambda: [E(donde="RightHand", a=0.3, b=0.5), I(donde="RightHand", t=0.5, tam=1.1), Bocanada(donde="RightHand", t=0.5)],
        "pinchar": lambda: [E(donde="RightHand", a=0.3, b=0.46, ancho=0.6, vida=0.1), I(donde="RightHand", t=0.45, tam=0.45, mat="fx_chispa_cian", anillo=False)],
        "empujon": lambda: [I(donde="manos", t=0.37, tam=0.9), PolvoSuelo(donde="pie", t=0.37)],
        "botiquin": lambda: [E(donde="RightHand", a=0.35, b=0.52), I(donde="RightHand", t=0.5, tam=0.8), Cruces(donde="RightHand", t=0.5)],
        "trapeador": lambda: [E(donde="RightHand", a=0.3, b=0.52), Gotas(donde="RightHand", t=0.5)],
        "zarpazo": lambda: [G(donde="RightHand", a=0.25, b=0.42), G(donde="LeftHand", a=0.55, b=0.72)],
        "embestida": lambda: [I(donde="hombro", t=0.5, tam=1.2), PolvoSuelo(donde="pie", t=0.5)],
        "desgarrar": lambda: [G(donde="RightHand", a=0.2, b=0.37), G(donde="LeftHand", a=0.5, b=0.68)],
        "mordida": lambda: [Mordida(t=0.45), I(donde="cabeza", t=0.47, tam=0.5, avance=0.2, anillo=False)],
        "g_nube": lambda: [Nube(a=0.08, b=0.95)],
        "g_gritar": lambda: [OndasFuertes(a=0.12, b=0.75), PolvoSuelo(donde="pie", t=0.15)],
        "g_escupir": lambda: [Acido(t=0.45)],
        "lanzar_lengua": lambda: [LenguaLanzada()],
        "soplo": lambda: [Humo(t=0.4)],
        "grito": lambda: [OndasFuertes(a=0.3, b=0.8), PolvoSuelo(donde="pie", t=0.3)],
        "escupir_acido": lambda: [Acido(t=0.42)],
        "g_ordenar": lambda: [OjosEncendidos(a=0.05, b=0.95), Pulso(t=0.3), Pulso(t=0.55)],
        "g_contar": lambda: [OjosEncendidos(a=0.02, b=0.98)] + [Pulso(t=tt, tam=3.0, dur=0.22) for tt in (0.17, 0.33, 0.5, 0.67, 0.83)],
        "g_senalar": lambda: [OjosEncendidos(a=0.1, b=0.95), Marca(t=0.35)],
    }
    return T[kind]() if kind in T else []

def plan(rec):
    """{clip: [efectos con huesos asignados]} y la lista de huesos extra."""
    out, huesos = {}, []
    for clip, spec in rec.anims.items():
        k = spec[0]
        if k == "gesto": k = getattr(spec[1], "__name__", "")
        elif k in ("reposo", "caminar", "correr"): continue
        efs = efectos_de(k, rec)
        for j, ef in enumerate(efs):
            for q in range(ef.n_huesos):
                nombre = f"FX_{clip}_{j}_{q}"
                ef.huesos.append(nombre)
                huesos.append((nombre, "HumanoidRootPart", "raiz", None))
        if efs: out[clip] = efs
    return out, huesos

def canales(rig, hueso, P, Q, S, T, Gr=None):
    """Convierte (P, Q, S) del mundo en loc/rot/escala locales del hueso FX (hijo directo de la raíz).
    Gr: rotación posada de la raíz (cuando el cuerpo entero gira), para no girar el efecto dos veces."""
    R0 = rig.rest[hueso]; H = rig.cab[hueso]
    if Gr is None: Gr = Matrix.Identity(3)
    C = rig.cab[rig.orden[0]]
    Gi = Gr.inverted()
    loc = R0.inverted() @ (Gi @ (Vector(P) - Vector(T) - C) - (H - C))
    rot = (R0.inverted() @ Gi @ Q @ R0).to_quaternion()
    return loc, rot, S
