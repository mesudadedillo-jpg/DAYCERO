"""De varias tomas de la misma persona saca un solo paso limpio: promedia todos los medios pasos (los del pie derecho, en espejo) y lo cierra en ciclo.
Todo queda en ejes del generador (X a su izquierda, Y hacia atrás, Z arriba) y medido en largos de pierna, respecto a un punto que avanza parejo: así el pie apoyado no resbala."""
import sys, numpy as np
from bvh import Toma, A_BL
from scipy.ndimage import gaussian_filter1d as gs
from scipy.spatial.transform import Rotation as Q
MITAD = 48; ESPEJO = np.array([-1., 1, 1]); Mx = np.diag(ESPEJO)
PUNTOS = dict(cadera=None, tobillo="Foot", punta="ToeBase", rodilla="Leg", hombro="Arm", codo="ForeArm", muneca="Hand", ing="UpLeg")
GIROS = dict(pelvis="Hips", pecho="Spine1", cabeza="Head"); GIROS_L = dict(brazo="Arm", antebrazo="ForeArm", mano="Hand", pie="Foot", muslo="UpLeg")
def mira(t):
    """recta por la que camina y el tramo donde va parejo"""
    c = t.cad; v = np.gradient(gs(c, .12*t.fps, axis=0), t.dt, axis=0); s = np.hypot(v[:, 0], v[:, 2]); s = gs(s, .2*t.fps); return s
def medios(n, fps=None):
    t = Toma(n)
    if fps: t.dt = 1/fps; t.fps = fps
    s = mira(t); ok = s > .82*np.percentile(s, 85); i = np.where(ok)[0]
    if len(i) < 20: return [], t
    # el tramo parejo más largo
    c = np.split(i, np.where(np.diff(i) > 1)[0] + 1); c = max(c, key=len); a, b = c[0], c[-1]; d = t.cad[b] - t.cad[a]; ang = np.arctan2(d[0], d[2]); H = np.array([[np.cos(ang), 0, -np.sin(ang)], [0, 1, 0], [np.sin(ang), 0, np.cos(ang)]])
    B = A_BL @ H; X = {}
    for k, j in PUNTOS.items():
        for l, L in (("L", "Left"), ("R", "Right")):
            X[k, l] = (t.cad if j is None else t.P[L + j]) @ B.T/t.pierna
    x = X["cadera", "L"]; u = np.arange(len(x)); m = np.polyfit(u[a:b], x[a:b, 0], 1); lat = np.polyval(m, u); 
    for k in X: X[k] = X[k] - np.c_[lat, 0*lat, 0*lat]
    G = {k: B @ t.R[j] @ A_BL.T for k, j in GIROS.items()}
    for k, j in GIROS_L.items():
        for l, L in (("L", "Left"), ("R", "Right")): G[k, l] = B @ t.R[L + j] @ A_BL.T
    # pisadas: el tobillo más adelante respecto a la cadera
    ev = []
    for l in "LR":
        y = gs(X["tobillo", l][:, 1] - X["cadera", "L"][:, 1], .02*t.fps); mm = [q for q in range(max(a, 1), min(b, len(y) - 1)) if y[q] < y[q - 1] and y[q] <= y[q + 1] and y[q] < y[a:b].mean() - .6*y[a:b].std()]; w = []
        for q in mm:
            if w and q - w[-1] < .25*t.fps: w[-1] = q if y[q] < y[w[-1]] else w[-1]
            else: w.append(q)
        ev += [(q, l) for q in w]
    ev.sort(); S = []
    for (p, l), (q, r) in zip(ev, ev[1:]):
        if l == r or not .15 < (q - p)*t.dt < 1.2: continue
        w = np.linspace(p, q, MITAD + 1)[:-1]; en = lambda A: np.stack([np.interp(w, u, A[:, k]) for k in range(3)], -1); o = {}
        y0, y1 = np.interp([p, q], u, X["cadera", "L"][:, 1]); av = np.linspace(y0, y1, MITAD + 1)[:-1]
        for (k, z), A in X.items(): o[k, z] = en(A) - np.c_[0*av, av, 0*av]
        for k, A in G.items(): iw = w.astype(int); f = w - iw; A0, A1 = Q.from_matrix(A[iw]), Q.from_matrix(A[np.minimum(iw + 1, len(A) - 1)]); o[k] = (A0*Q.from_rotvec((A0.inv()*A1).as_rotvec()*f[:, None])).as_matrix()
        if l == "R":       # en espejo, como si empezara con el izquierdo
            e = {}
            for k, A in o.items():
                k2 = (k[0], "LR"[k[1] == "L"]) if isinstance(k, tuple) else k; e[k2] = A*ESPEJO if A.ndim == 2 else Mx @ A @ Mx
            o = e
        S.append((o, (q - p)*t.dt*2, (y0 - y1)/((q - p)*t.dt)))
    return S, t
def enteros(n, fps=None, K=9, gmax=16):
    """pasos disparejos (cojos, zombis): promedia ciclos enteros de izquierda a izquierda, sin espejo"""
    t = Toma(n)
    if fps: t.dt = 1/fps; t.fps = fps
    y = gs(t.local(t.P["LeftFoot"])[:, 1], .05*t.fps); m = [q for q in range(1, len(y) - 1) if y[q] < y[q - 1] and y[q] <= y[q + 1]]; h = np.percentile(y, 30); ev = []
    for q in m:
        if y[q] > h: continue
        if ev and q - ev[-1] < .55*t.fps: ev[-1] = q if y[q] < y[ev[-1]] else ev[-1]
        else: ev.append(q)
    S = []
    for p, q in zip(ev, ev[1:]):
        d = t.cad[q] - t.cad[p]; l = np.hypot(d[0], d[2])/t.pierna
        if l < .35 or (q - p)*t.dt > 3: continue
        ang = np.arctan2(d[0], d[2]); H = np.array([[np.cos(ang), 0, -np.sin(ang)], [0, 1, 0], [np.sin(ang), 0, np.cos(ang)]]); B = A_BL @ H; N = 2*MITAD; w = np.linspace(p, q, N + 1)[:-1]; u = np.arange(len(t.v)); o = {}
        if np.degrees(np.ptp(t.rumbo[p:q])) > gmax: continue
        def punto(A): A = A @ B.T/t.pierna; return np.stack([np.interp(w, u, A[:, k]) for k in range(3)], -1)
        c = punto(t.cad); f = np.linspace(0, 1, N + 1)[:-1, None]; c0, c1 = (t.cad[p] @ B.T/t.pierna), (t.cad[q] @ B.T/t.pierna); ori = c0*(1 - f) + c1*f; ori[:, 2] = 0
        for k, j in PUNTOS.items():
            for z, L in (("L", "Left"), ("R", "Right")): o[k, z] = (c if j is None else punto(t.P[L + j])) - ori
        def giro(R): R = B @ R @ A_BL.T; iw = w.astype(int); g = w - iw; A0, A1 = Q.from_matrix(R[iw]), Q.from_matrix(R[np.minimum(iw + 1, len(R) - 1)]); return (A0*Q.from_rotvec((A0.inv()*A1).as_rotvec()*g[:, None])).as_matrix()
        for k, j in GIROS.items(): o[k] = giro(t.R[j])
        for k, j in GIROS_L.items():
            for z, L in (("L", "Left"), ("R", "Right")): o[k, z] = giro(t.R[L + j])
        S.append((o, (q - p)*t.dt, l/((q - p)*t.dt)))
    if not S: raise ValueError("sin ciclos")
    T = np.median([x[1] for x in S]); v = np.median([x[2] for x in S]); V = [x for x in S if abs(x[1]/T - 1) < .22 and abs(x[2]/v - 1) < .3] or S; C = {}
    for k in V[0][0]: A = np.mean([x[0][k] for x in V], 0); C[k] = cierra(A, K) if A.ndim == 2 else orto(cierra(orto(A).reshape(-1, 9), K).reshape(-1, 3, 3))
    return C, np.mean([x[1] for x in V]), np.mean([x[2] for x in V]), len(V)
def orto(M): U, _, V = np.linalg.svd(M); D = np.linalg.det(U @ V); U[..., -1] *= D[..., None]; return U @ V
def cierra(A, K):
    """un ciclo entero (n, k) sin brinco: se queda con las primeras K ondas"""
    f = np.fft.rfft(A, axis=0); f[K + 1:] = 0; return np.fft.irfft(f, len(A), axis=0)
def ciclo(tomas, K=9, fps=None):
    S = []; pi = []
    for n in tomas:
        s, t = medios(n, fps); S += s; pi.append(t.pierna)
    T = np.median([x[1] for x in S]); v = np.median([x[2] for x in S]); S = [x for x in S if abs(x[1]/T - 1) < .10 and abs(x[2]/v - 1) < .12]; T, v = np.mean([x[1] for x in S]), np.mean([x[2] for x in S]); o = {}
    for k in S[0][0]:
        A = np.mean([x[0][k] for x in S], 0); o[k] = A if A.ndim == 2 else orto(A)
    C = {}
    for k, A in o.items():
        k2 = (k[0], "LR"[k[1] == "L"]) if isinstance(k, tuple) else k; B = o[k2]; B = B*ESPEJO if B.ndim == 2 else Mx @ B @ Mx; Z = np.concatenate([A, B]); C[k] = cierra(Z, K) if Z.ndim == 2 else orto(cierra(Z.reshape(-1, 9), K).reshape(-1, 3, 3))
    return C, T, v, len(S)
def resumen(n, C, T, v, m):
    f, g = C["tobillo", "L"], C["tobillo", "R"]; e = lambda k: np.degrees(Q.from_matrix(C[k]).as_euler("ZXY")); p, t = e("pelvis"), e("pecho"); y = f[:, 1]; dy = np.gradient(y)*len(y)/T; ap = np.abs(dy - v) < .22*v
    print(f"{n:22s} {m:3d} medios pasos  T {T:.2f} s  {v*.9:.2f} m/s  pies {np.mean(f[:,0]-g[:,0]):.3f}  apoyo {ap.mean():.2f}  cadera sube/baja {np.ptp(C['cadera','L'][:,2]):.3f} lado ±{np.ptp(C['cadera','L'][:,0])/2:.3f}  pelvis giro ±{np.ptp(p[:,0])/2:.0f} ladeo ±{np.ptp(p[:,2])/2:.0f} adel {p[:,1].mean():.0f}  pecho giro ±{np.ptp(t[:,0])/2:.0f} ladeo ±{np.ptp(t[:,2])/2:.0f} adel {t[:,1].mean():.0f}")
if __name__ == "__main__":
    for g in sys.argv[1:]:
        n, _, f = g.partition("@")
        try: resumen(n, *ciclo(n.split(","), fps=float(f) if f else None))
        except Exception as e: print(n[:30], "no:", repr(e)[:80])
