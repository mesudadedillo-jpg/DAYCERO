"""Lee capturas .bvh de la CMU y saca de ellas un ciclo de caminar o correr, en los ejes del generador (X a su izquierda, Y hacia atrás, Z arriba)."""
import re, sys, glob, os
import numpy as np
from scipy.ndimage import gaussian_filter1d as gs
RAIZ = os.environ.get("CMU", os.path.join(os.path.dirname(os.path.abspath(__file__)), "cmu-mocap")) + "/"      # carpeta con data/NNN/NNN_MM.bvh
def archivo(n): return glob.glob(f"{RAIZ}data/*/{n}.bvh")[0]
def leer(f):
    T = open(f).read(); a, b = T.split("MOTION"); J, pila = [], []
    for l in a.splitlines():
        w = l.split()
        if not w: continue
        if w[0] in ("ROOT", "JOINT"): J.append(dict(n=w[1], p=pila[-1] if pila else -1, o=None, c=[])); act = len(J) - 1
        elif w[0] == "End": J.append(dict(n=J[pila[-1]]["n"] + "_fin", p=pila[-1], o=None, c=[])); act = len(J) - 1
        elif w[0] == "{": pila.append(act)
        elif w[0] == "}": pila.pop()
        elif w[0] == "OFFSET": J[act]["o"] = np.array([float(x) for x in w[1:4]])
        elif w[0] == "CHANNELS": J[act]["c"] = w[2:]
    L = b.strip().splitlines(); dt = float(L[1].split()[-1]); M = np.array([[float(x) for x in l.split()] for l in L[2:] if l.strip()]); return J, M, dt
def rot(e, g):
    g = np.radians(g); c, s = np.cos(g), np.sin(g); o, z = np.ones_like(g), np.zeros_like(g)
    m = dict(X=[o, z, z, z, c, -s, z, s, c], Y=[c, z, s, z, o, z, -s, z, c], Z=[c, -s, z, s, c, z, z, z, o])[e]; return np.stack(m, -1).reshape(-1, 3, 3)
def cinematica(J, M):
    k = 0; P, R = {}, {}; Pi, Ri = [], []
    for j in J:
        l = np.repeat(np.eye(3)[None], len(M), 0); t = np.repeat(j["o"][None], len(M), 0)
        for c in j["c"]:
            if c.endswith("position"): t[:, "XYZ".index(c[0])] = M[:, k]
            else: l = l @ rot(c[0], M[:, k])
            k += 1
        if j["p"] < 0: p, r = t, l
        else: q = j["p"]; p = Pi[q] + (Ri[q] @ t[..., None])[..., 0]; r = Ri[q] @ l
        Pi.append(p); Ri.append(r); P[j["n"]] = p; R[j["n"]] = r
    return P, R
A_BL = np.array([[1, 0, 0], [0, 0, -1], [0, 1, 0.]])          # (izquierda, arriba, frente) de la captura -> ejes del generador
class Toma:
    def __init__(s, nombre):
        s.nombre = nombre; J, M, s.dt = leer(archivo(nombre)); M = M[1:]; s.P, s.R = cinematica(J, M); s.fps = 1/s.dt
        P = s.P; s.pierna = np.mean([np.linalg.norm(P[a + "UpLeg"] - P[a + "Leg"], axis=1).mean() + np.linalg.norm(P[a + "Leg"] - P[a + "Foot"], axis=1).mean() for a in ("Left", "Right")])
        s.cad = (P["LeftUpLeg"] + P["RightUpLeg"])/2; v = gs(np.gradient(s.cad, s.dt, axis=0), .35*s.fps, axis=0); s.v = np.hypot(v[:, 0], v[:, 2]); s.rumbo = np.unwrap(np.arctan2(v[:, 0], v[:, 2]))
    def local(s, X):
        """puntos respecto a la cadera, girados hacia donde camina, en ejes del generador y en largos de pierna"""
        d = X - s.cad; c, z = np.cos(s.rumbo), np.sin(s.rumbo); return np.stack([d[:, 0]*c - d[:, 2]*z, -(d[:, 0]*z + d[:, 2]*c), d[:, 1]], -1)/s.pierna
    def giro(s, R):
        c, z = np.cos(s.rumbo), np.sin(s.rumbo); o, n = np.ones_like(c), np.zeros_like(c); H = np.stack([c, n, -z, n, o, n, z, n, c], -1).reshape(-1, 3, 3); return A_BL @ (H @ R) @ A_BL.T
    def zancadas(s):
        """pares de cuadros entre dos pisadas del pie izquierdo, solo donde va derecho y parejo"""
        L = s.local(s.P["LeftFoot"])[:, 1]; L = gs(L, .02*s.fps); m = [i for i in range(2, len(L) - 2) if L[i] < L[i - 1] and L[i] <= L[i + 1] and L[i] < L.mean() - .5*L.std()]; Z = []
        # una sola por paso
        q = []
        for i in m:
            if q and i - q[-1] < .3*s.fps:
                if L[i] < L[q[-1]]: q[-1] = i
            else: q.append(i)
        for a, b in zip(q, q[1:]):
            g = np.degrees(np.ptp(s.rumbo[a:b])); r = np.ptp(s.v[a:b])/max(s.v[a:b].mean(), 1e-6)
            if .35 < (b - a)*s.dt < 2.6 and g < 12 and s.v[a:b].mean() > .25*s.pierna: Z.append((a, b, g, r))
        return Z
def cuatro(M): from scipy.spatial.transform import Rotation as Q; return Q.from_matrix(M)
if __name__ == "__main__":
    for n in sys.argv[1:]:
        t = Toma(n); Z = t.zancadas(); 
        if not Z: print(n, "sin zancadas"); continue
        F, G = t.local(t.P["LeftFoot"]), t.local(t.P["RightFoot"]); a = np.array([z[:2] for z in Z]); T = (a[:, 1] - a[:, 0]).mean()*t.dt; idx = np.concatenate([np.arange(x, y) for x, y in a]); v = t.v[idx].mean()/t.pierna
        ancho = (F[idx, 0] - G[idx, 0]); pel = t.giro(t.R["Hips"])[idx]; pe = np.degrees(cuatro(pel).as_euler("ZXY")); tor = np.degrees(cuatro(t.giro(t.R["Spine1"])[idx]).as_euler("ZXY")); hz = -G[idx, 2]
        print(f"{n:7s} {len(Z):2d} zancadas T {T:.2f} s  {v*.9:.2f} m/s (pierna .9)  largo {v*T:.2f} piernas  pies separados {np.median(ancho):.3f}  cadera giro±{np.ptp(pe[:,0])/2:.0f} ladeo±{np.ptp(pe[:,2])/2:.0f} adelante {pe[:,1].mean():.0f}  pecho giro±{np.ptp(tor[:,0])/2:.0f} ladeo {tor[:,2].mean():.0f}±{np.ptp(tor[:,2])/2:.0f} adelante {tor[:,1].mean():.0f}  rumbo {np.mean([z[2] for z in Z]):.0f}")
