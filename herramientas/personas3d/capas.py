"""Capas: que la ropa de encima y la de abajo se muevan juntas.
   · lo que cuelga (bata, camisa larga, orilla de la sudadera) sigue a la pierna que tiene enfrente, para que no la atraviese al caminar
   · lo que va tapado (camiseta debajo de la bata, piel debajo de la manga) copia los pesos de la prenda que lo tapa, así no asoma al doblarse"""
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from scipy.spatial import cKDTree
import tela as T
from tela import s01
from maniqui import HUESOS15

I = {h: i for i, h in enumerate(HUESOS15)}
BRAZOS = [i for h, i in I.items() if "Arm" in h or "Hand" in h]
PIERNAS = [i for h, i in I.items() if "Leg" in h or "Foot" in h]
SUELTAS = ("agujeta", "cordon", "herrete", "boton", "vivo", "bolsa", "etiqueta")

def cuatro(W):
    k = np.argsort(-W, 1)[:, :4]; M = np.zeros_like(W); np.put_along_axis(M, k, np.take_along_axis(W, k, 1), 1); M[M < .015] = 0; return M/np.maximum(M.sum(1, keepdims=True), 1e-9)

def _w(p): return p.get("W") is not None and np.ndim(p["W"]) == 2 and p["W"].shape[1] == 15

def _de(a, V, k=6):
    """pesos de la prenda `a` en los puntos V"""
    d, i = cKDTree(a["V"]).query(V, k=k); w = 1/np.maximum(d, 1e-3)**2; w /= w.sum(1, keepdims=True); return (a["W"][i]*w[..., None]).sum(1), d[:, 0]

def axilas(x, L):
    """la tela que sobra debajo del brazo y ya cayó sobre el costado se mueve con el tronco, no con el brazo"""
    c = x.ctx
    for p in L:
        if p.get("prenda") is None or p["n"] in SUELTAS or not _w(p) or len(p["V"]) < 400: continue
        W = p["W"]; s = W[:, BRAZOS].sum(1)
        if s.max() < .3: continue
        d, i = c.arbol.query(p["V"], k=6); w = 1/np.maximum(d, 1e-4)**2; w /= w.sum(1, keepdims=True); Q = (np.asarray(c.BW)[i]*w[..., None]).sum(1); e = s01(s - Q[:, BRAZOS].sum(1), .04, .30)[:, None]
        if e.max() <= 0: continue
        W = W*(1 - e) + Q*e; S = T.vecinos(p["F"], len(W)); g = np.maximum(np.asarray(S.sum(1)).ravel(), 1)[:, None]; m = e.copy()
        for _ in range(4): m = np.maximum(m, S @ m/g)
        m = np.clip(m*2, 0, 1)
        for _ in range(12): W = W + (S @ W/g - W)*.5*m
        p["W"] = cuatro(W)

def cuelga(x, L):
    """la falda de cada prenda sigue a la pierna que tapa"""
    J = x.J; zr = J["rod_L"][2]; ab = [p for p in L if p.get("prenda") is not None and 3 in getattr(p["prenda"], "zonas", ()) and p["n"] not in SUELTAS + ("zapato", "suela") and len(p["V"]) > 400 and _w(p)]
    if not ab: return
    ab = dict(V=np.vstack([p["V"] for p in ab]), W=np.vstack([p["W"] for p in ab])); hechas = {}
    for p in L:
        q = p.get("prenda"); f = getattr(q, "faldon", None)
        if not isinstance(f, tuple) or not _w(p): continue
        z0, z1, _ = f; V = p["V"]; a = s01(z0 + .03 - V[:, 2], 0, .10)*(1 - s01(p["W"][:, BRAZOS].sum(1), .02, .30))
        if a.max() <= 0: continue
        if id(q) not in hechas and len(V) > 400:              # la tela principal de la prenda
            m = a > 0; X = V[m]; N = T.normales(V, p["F"])[m]; W, d = _de(ab, X, 10); at = s01(X[:, 1]*1. - np.interp(X[:, 2], [zr - .2, z0], [0, 0]), -.02, .06)
            for l in ("Left", "Right"):                       # la rodilla se dobla por debajo de la tela: lo de enfrente cuelga del muslo; lo de atrás acompaña un poco a la pantorrilla
                b = W[:, I[l + "LowerLeg"]] + W[:, I[l + "Foot"]]; c = b*(.50*at); W[:, I[l + "UpperLeg"]] += b - c; W[:, I[l + "LowerLeg"]] = c; W[:, I[l + "Foot"]] = 0
            Q = p["W"].copy(); Q[m] = W; Q = p["W"]*(1 - a[:, None]) + Q*a[:, None]; S = T.vecinos(p["F"], len(V)); g = np.maximum(np.asarray(S.sum(1)).ravel(), 1)[:, None]; e = np.clip(a*3, 0, 1)[:, None]
            for _ in range(10): Q = Q + (.5*(S @ Q/g) - .5*Q)*e
            p["W"] = cuatro(Q); hechas[id(q)] = p
        elif id(q) in hechas: W, d = _de(hechas[id(q)], V); p["W"] = cuatro(p["W"]*(1 - a[:, None]) + W*a[:, None])

def tapa(L, i):
    """lo que puede tapar a la capa i: (prenda, árbol de caras, orilla)"""
    p = L[i]; out = []
    for q in L[i + 1:]:
        if q["n"] in SUELTAS or q["n"] in ("zapato", "suela", "capucha", "cuello", "solapa") or q.get("prenda") is None or q.get("prenda") is p.get("prenda") or not _w(q) or len(q["V"]) < 400: continue
        if "arbol_" not in q:
            q["arbol_"] = BVHTree.FromPolygons([Vector(v) for v in q["V"]], q["F"].tolist()); e, c = np.unique(np.sort(np.vstack([q["F"][:, [0, 1]], q["F"][:, [1, 2]], q["F"][:, [2, 0]]]), 1), axis=0, return_counts=True); o = np.unique(e[c == 1]); o = np.nonzero(q["orilla"] == 1)[0] if "orilla" in q and (q["orilla"] == 1).any() else o; q["ob_"] = o; q["borde_"] = cKDTree(q["V"][o]) if len(o) else None
        out.append(q)
    return out

def tapado(V, q, lejos=.045):
    """para cada punto: (¿está debajo de q?, punto más cercano de q, cara, distancia a la orilla de q)"""
    lo, hi = q["V"].min(0) - .01, q["V"].max(0) + .01; m = np.nonzero(((V > lo) & (V < hi)).all(1))[0]; ok = np.zeros(len(V), bool); C = np.zeros((len(V), 3)); f = np.full(len(V), -1)
    for k in m:
        v = Vector(V[k]); c, n, i, d = q["arbol_"].find_nearest(v, lejos)
        if c is None: continue
        if (v - c).dot(n) < .003: ok[k] = True; C[k] = c; f[k] = i
    b = np.full(len(V), 9.)
    if ok.any() and q["borde_"] is not None: b[ok] = q["borde_"].query(C[ok])[0]
    return ok, C, f, b

def juntas(x, L):
    """de afuera hacia adentro: cada capa toma los pesos de la que la tapa (menos en las piernas, que se mueven solas)"""
    for i in range(len(L) - 1, -1, -1):
        p = L[i]
        if not _w(p) or p["n"] in ("cabeza",) or p["n"].startswith(("ojo", "pesta", "d_", "lengua")) or p.get("hueso"): continue
        V = p["V"]; W = p["W"].copy(); hecho = np.zeros(len(V))
        for q in tapa(L, i):
            ok, C, f, b = tapado(V, q)
            if not ok.any(): continue
            k = np.nonzero(ok)[0]; w, _ = _de(q, C[k], 4); e = s01(b[k], .004, .045)*(1 - s01(p["W"][k][:, PIERNAS].sum(1), .04, .30))*(1 - hecho[k]); W[k] = W[k]*(1 - e[:, None]) + w*e[:, None]; hecho[k] = np.maximum(hecho[k], e)
        if hecho.any(): p["W"] = cuatro(W)

def honda(L, i, margen=.075):
    """puntos de la capa i que están muy por debajo de otra prenda (lejos de sus orillas y rasgones): nadie los ve, y si se quedan solo sirven para asomar"""
    p = L[i]; m = np.zeros(len(p["V"]), bool)
    if not _w(p) or p.get("hueso") or p["n"] in SUELTAS + ("liga", "zapato", "suela") or p["n"].startswith(("ojo", "pesta", "d_", "lengua")): return m
    margen = .032 if p["n"] == "cabeza" else margen                  # el faldón del cuello que se mete debajo de la ropa
    for q in tapa(L, i): ok, C, f, b = tapado(p["V"], q, .070); m |= ok & (b > margen)
    return m if p["n"] in ("piel", "cabeza") else m & (p["W"][:, PIERNAS].sum(1) < .06)

def capucha_puesta(L):
    """de la barbilla para arriba la capucha gira igual que la cabeza: si se retrasa, el cabello la atraviesa al agacharse"""
    for p in L:
        if p["n"] != "capucha" or type(p.get("prenda")).__name__ != "CapuchaPuesta" or not _w(p): continue
        W = p["W"]; h = W[:, I["Head"]]; n = np.clip(h/.86, 0, 1); W = W*((1 - n)/np.maximum(1 - h, 1e-6))[:, None]; W[:, I["Head"]] = n; p["W"] = cuatro(W)

def mete_piel(L):
    """donde una correa aplastó la ropa, lo de más adentro también cede: nada de adentro queda por encima de lo que lo tapa"""
    for i, p in enumerate(L):
        if not _w(p) or p.get("hueso") or p["n"] in SUELTAS + ("liga", "zapato", "suela") or p["n"].startswith(("ojo", "pesta", "d_", "lengua")): continue
        for q in tapa(L, i):
            V = p["V"]; lo, hi = q["V"].min(0) - .01, q["V"].max(0) + .01; g = .0040 if p["n"] in ("piel", "cabeza") else .0022; bo = .022 if p["n"] == "cabeza" else .007
            for k in np.nonzero(((V > lo) & (V < hi)).all(1))[0]:
                for _ in range(4):                              # en una tela arrugada el punto más cercano cambia: se insiste
                    v = Vector(V[k]); c, n, _, d = q["arbol_"].find_nearest(v, .025)
                    if c is None: break
                    s = (v - c).dot(n)
                    if not (-g*.8 < s < .014 and abs(s) > .35*d and (q["borde_"] is None or q["borde_"].query(np.array(c))[0] > bo)): break
                    V[k] = np.array(c - n*g)

def acompasa(x, L):
    capucha_puesta(L); mete_piel(L); axilas(x, L); cuelga(x, L); juntas(x, L)
    for i, p in enumerate(L):
        h = honda(L, i)
        if h.any(): p["honda"] = h
    for p in L: [p.pop(a, None) for a in ("arbol_", "borde_", "ob_")]
    return L

# ---------------------------------------------------------------- comprobación
def posa(p, M):
    """la pieza en una pose (M = {hueso: matriz})"""
    H = np.stack([np.array(M[h]) for h in HUESOS15]); return np.einsum("ni,iab,nb->na", p["W"], H[:, :3, :], np.c_[p["V"], np.ones(len(p["V"]))])

def asoma(x, L, poses, tol=.002):
    """cuántos puntos de lo de adentro atraviesan a lo de afuera en cada pose: [(anim, t, adentro, afuera, puntos, milímetros)]"""
    out = []
    for i, p in enumerate(L):
        if not _w(p) or p.get("hueso") or p["n"] in SUELTAS or p["n"].startswith(("ojo", "pesta", "d_", "lengua")) or p["n"] in ("cabeza", "liga"): continue
        for q in tapa(L, i):
            ok, C, f, b = tapado(p["V"], q); k = np.nonzero(ok & (b > .012))[0]
            if len(k) < 5: continue
            gr = np.array([1 + ("Right" in h) if h in ("LeftUpperArm", "LeftLowerArm", "LeftHand", "RightUpperArm", "RightLowerArm", "RightHand") else 0 for h in HUESOS15]); gq = gr[q["W"].argmax(1)][q["F"][:, 0]]
            for a, t, M in poses:
                P = posa(p, M)[k]; Q = posa(q, M); A = BVHTree.FromPolygons([Vector(v) for v in Q], q["F"].tolist()); s = np.zeros(len(P)); B = cKDTree(Q[q["ob_"]]) if len(q["ob_"]) else None
                for j, v in enumerate(P):
                    c, n, i_, d = A.find_nearest(Vector(v), .08)
                    if c is not None and gq[i_] == gq[f[k[j]]] and (B is None or B.query(np.array(c))[0] > .014): s[j] = (Vector(v) - c).dot(n)
                m = s > tol
                if m.sum() > 2: out.append((a, t, p["n"], q["n"], int(m.sum()), round(float(s.max()*1000)), P[m].mean(0).round(2).tolist()))
    for p in L: [p.pop(a, None) for a in ("arbol_", "borde_", "ob_")]
    return out
