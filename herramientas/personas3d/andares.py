"""Cómo pisa la gente: ciclos de caminar, trotar y correr sacados de personas de verdad (capturas de movimiento de la Universidad Carnegie Mellon,
mocap.cs.cmu.edu, de uso libre), ya promediados y cerrados. Aquí se ponen sobre el esqueleto de cada quien; el estilo (encorvado, cojo, pesado…) va encima.

Un ciclo empieza cuando el pie izquierdo va más adelante. Las medidas vienen en largos de pierna, respecto a un punto que avanza parejo: por eso el pie
apoyado no resbala. Los giros son del cuerpo entero (en ejes del mundo) desde la persona de pie con los brazos en cruz."""
import math, os
import numpy as np
from mathutils import Matrix, Vector
from anim import R

_D = None
def _datos():
    global _D
    if _D is None: z = np.load(os.path.join(os.path.dirname(os.path.abspath(__file__)), "andares.npz")); _D = {k: z[k] for k in z.files}
    return _D
def _mat(q): x, y, z, w = q; return Matrix(((1 - 2*(y*y + z*z), 2*(x*y - z*w), 2*(x*z + y*w)), (2*(x*y + z*w), 1 - 2*(x*x + z*z), 2*(y*z - x*w)), (2*(x*z - y*w), 2*(y*z + x*w), 1 - 2*(x*x + y*y))))
def _angulos(M): return math.atan2(-M[0][1], M[1][1]), math.asin(max(-1, min(1, M[2][1]))), math.atan2(-M[2][0], M[2][2])      # giro (z), adelante (x), ladeo (y): M = Rz Rx Ry
def _de(z, x, y): return Matrix.Rotation(z, 3, "Z") @ Matrix.Rotation(x, 3, "X") @ Matrix.Rotation(y, 3, "Y")

class Andar:
    _hechos = {}
    def __new__(cls, n):
        if n not in cls._hechos: s = super().__new__(cls); s._arma(n); cls._hechos[n] = s
        return cls._hechos[n]
    def _arma(s, n):
        """n: el nombre del ciclo; con ~ al final, en espejo (la pierna mala pasa al otro lado)"""
        D = _datos(); s.nombre = n; q = n.rstrip("~"); s.A = {k.split("/")[1]: v.astype(float) for k, v in D.items() if k.startswith(q + "/")}; s.T, s.v = float(s.A.pop("T")), float(s.A.pop("v")); s.n = len(s.A["cadera_L"]); s.zombi = q.startswith(("zombi", "herida"))
        if q != n:
            o = {"L": "R", "R": "L"}; s.A = {(k[:-1] + o[k[-1]] if k[-2:] in ("_L", "_R") else k): a*(np.array([-1, 1, 1.]) if a.shape[1] == 3 else np.array([1, -1, -1, 1.])) for k, a in s.A.items()}; i = int(np.argmin(s.A["tobillo_L"][:, 1] - s.A["cadera_L"][:, 1])); s.A = {k: np.roll(a, -i, 0) for k, a in s.A.items()}
        y = s.A["cadera_L"][:, 1].mean()
        for k, a in s.A.items():
            if a.shape[1] == 3: a[:, 1] -= y      # la cadera, en promedio, sobre su lugar
        for k, a in s.A.items():
            if a.shape[1] == 4:
                for i in range(1, len(a)):
                    if a[i] @ a[i - 1] < 0: a[i] *= -1
        # el pie plano (tobillo y pie a media pisada) y cuándo va en el aire, de cada lado
        s.piso, s.pie0, s.aire = {}, {}, {}
        for l in "LR":
            T = s.A["tobillo_" + l]; M = [np.array(_mat(q)) for q in s.A["pie_" + l]]; dv = lambda X: (lambda y: np.gradient(np.r_[y[-2:], y, y[:2]])[2:-2])(X)*s.n/s.T
            z = T[:, 2]; ap = (np.abs(dv(T[:, 1]) - s.v) < .35*s.v) & (z < np.percentile(z, 60)); y = T[:, 1]; lo, hi = np.percentile(y[ap], (25, 60)); m = np.where(ap & (y >= lo) & (y <= hi))[0]; m = m if len(m) > 3 else np.where(ap)[0]
            s.piso[l] = float(np.median(z[m])); P = [_angulos(_mat(s.A["pie_" + l][k])) for k in m]; s.pie0[l] = (float(np.median([p[1] for p in P])), float(np.median([p[2] for p in P])))
            c0, s0 = math.cos(-s.pie0[l][0]), math.sin(-s.pie0[l][0]); R0 = np.array([[1, 0, 0], [0, c0, -s0], [0, s0, c0]]); punta, talon = (np.array([T[i] + M[i] @ R0 @ np.array(o) for i in range(s.n)]) for o in ((0, -.19, -.09), (0, .06, -.09)))
            quieto = (np.abs(dv(punta[:, 1]) - s.v) < .40*s.v) | (np.abs(dv(talon[:, 1]) - s.v) < .40*s.v); mejor = (0, 0)
            for i in range(s.n):
                if quieto[i - 1] and not quieto[i]:
                    k = 0
                    while k < s.n and not quieto[(i + k) % s.n]: k += 1
                    if k > mejor[1]: mejor = (i, k)
            s.aire[l] = (mejor[0]/s.n, mejor[1]/s.n)
        s.media = {k: float(np.mean([_angulos(_mat(q))[1] for q in s.A[k]])) for k in ("pelvis", "pecho", "cabeza")}; s.medio = {k: a.mean(0) for k, a in s.A.items()}
    def _i(s, t): x = (t % 1.0)*s.n; i = int(x) % s.n; return i, (i + 1) % s.n, x - int(x)
    def p(s, k, t): i, j, u = s._i(t); a = s.A[k]; return a[i]*(1 - u) + a[j]*u
    def g(s, k, t):
        i, j, u = s._i(t); a, b = s.A[k][i], s.A[k][j]; b = -b if a @ b < 0 else b; q = a*(1 - u) + b*u; return _mat(q/np.linalg.norm(q))

def vuela(A, l, t):
    """0..1: qué tan a medio vuelo va ese pie (0 = pisando)"""
    a, d = A.aire[l]; u = ((t - a) % 1.)/max(d, 1e-3); return math.sin(math.pi*u)**1.5 if 0 < u < 1 else 0.

def suma(a, b, u): return a.to_quaternion().slerp(b.to_quaternion(), u).to_matrix()

def pisa(C, E, A, t, largo=1., inclina=(3., 2., 0.), ancho=1., alza=1., mece=1., braceo=1., abre=0., baja=0., libra=.026):
    """Pone en C la pose del ciclo A en el momento t. inclina: cuánto van echados hacia adelante la cadera, el pecho y la cabeza (grados). libra: lo que
    levanta del piso el pie que va en el aire, por lo menos (metros)."""
    rig = C.rig; q = rig.cab; cad = (q["LeftUpperLeg"] + q["RightUpperLeg"])/2; pierna = (rig.l1["L"] + rig.l2["L"] + rig.l1["R"] + rig.l2["R"])/2; tz = (rig.tobillo["L"].z + rig.tobillo["R"].z)/2
    h = A.p("cadera_L", t); C.raiz = Vector((h[0]*pierna*mece, h[1]*pierna*largo, tz + (h[2] - (A.piso["L"] + A.piso["R"])/2)*pierna - cad.z - baja)); libre = C.libre = {}
    for l in "LR":
        a = A.p("tobillo_" + l, t); C.pies[l] = (Vector((a[0]*pierna*ancho, cad.y + a[1]*pierna*largo, tz + (a[2] - A.piso[l])*pierna*alza)), None); z, x, y = _angulos(A.g("pie_" + l, t)); C.pies[l] = (C.pies[l][0], _de(z, x - A.pie0[l][0], (y - A.pie0[l][1])*.6)); libre[l] = libra*vuela(A, l, t); C.rodilla[l] = tuple(A.g("muslo_" + l, t) @ Vector((0, -1, 0)))
    G = {k: Matrix.Rotation(math.radians(g) - A.media[k], 3, "X") @ A.g(k, t) for k, g in zip(("pelvis", "pecho", "cabeza"), inclina)}
    z, x, y = _angulos(G["cabeza"]); G["cabeza"] = _de(z*.35, x, y*.30)      # la vista se queda al frente
    if mece != 1.:
        for k in ("pelvis", "pecho"): z, x, y = _angulos(G[k]); G[k] = _de(z, x, y*mece)
    C.rot["LowerTorso"] = G["pelvis"]; C.rot["UpperTorso"] = G["pelvis"].inverted() @ G["pecho"]; C.rot["Head"] = G["pecho"].inverted() @ G["cabeza"]
    for l, X, sx in (("L", "Left", 1), ("R", "Right", -1)):
        d = (rig.cola[X + "UpperArm"] - q[X + "UpperArm"]).normalized(); cruz = Vector((sx, 0, 0)).rotation_difference(d).to_matrix().inverted(); M = {}
        for k in ("brazo", "antebrazo", "mano"):
            g = A.g(f"{k}_{l}", t)
            if braceo != 1.: m = A.medio[f"{k}_{l}"]; m = _mat(m/np.linalg.norm(m)); g = m @ suma(Matrix.Identity(3), m.inverted() @ g, braceo) if braceo <= 1. else m @ (lambda e: Matrix.Rotation(e.angle*braceo, 3, e.axis) if e.angle > 1e-5 else Matrix.Identity(3))((m.inverted() @ g).to_quaternion())
            M[k] = Matrix.Rotation(math.radians(-sx*abre), 3, "Y") @ g @ cruz
        C.rot[X + "UpperArm"] = G["pecho"].inverted() @ M["brazo"]; C.rot[X + "LowerArm"] = M["brazo"].inverted() @ M["antebrazo"]; C.rot[X + "Hand"] = M["antebrazo"].inverted() @ M["mano"]
    return pierna

def estira(rig, A, largo, **kw):
    """cuánto hay que bajar la cadera para que la pierna nunca quede más larga de lo que es (metros)"""
    class Q: pass
    m = 0.
    for i in range(32):
        C = Q(); C.rig = rig; C.rot, C.pies, C.rodilla = {}, {}, {}; pisa(C, None, A, i/32, largo, **kw)
        for l, X in (("L", "Left"), ("R", "Right")):
            r = rig.cab["LowerTorso"]; H = r + C.raiz + C.rot["LowerTorso"] @ (rig.cab[X + "UpperLeg"] - r); d = C.pies[l][0] - H; L = (rig.l1[l] + rig.l2[l])*.992; h = math.hypot(d.x, d.y)
            if d.length > L and h < L: m = max(m, -d.z - math.sqrt(L*L - h*h))
    return m

def compas(A, v, pierna, paso=1.):
    """a esa velocidad (m/s): cuánto se alarga el paso y cuántos segundos dura el ciclo"""
    r = v/(A.v*pierna); largo = r**.55*paso; return largo, A.T*largo/r
