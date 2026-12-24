"""Las prendas como clases. Cada una dice qué cubre, qué tan holgada es y dónde se corta; el resto (nacer, caer, orillas, pesos) se hereda."""
import math
import numpy as np, bpy
from scipy.spatial import cKDTree
from mathutils import Vector
from mathutils.bvhtree import BVHTree
import tela as T
from tela import s01
from maniqui import HUESOS15

ZONA = {"LowerTorso": 0, "UpperTorso": 0, "Head": 5, "LeftUpperArm": 1, "LeftLowerArm": 1, "LeftHand": 6, "RightUpperArm": 2, "RightLowerArm": 2, "RightHand": 6, "LeftUpperLeg": 3, "LeftLowerLeg": 3, "LeftFoot": 7, "RightUpperLeg": 4, "RightLowerLeg": 4, "RightFoot": 7}

def subdivide(V, F, W=None, n=1):
    """Catmull-Clark; reparte también los pesos"""
    me = bpy.data.meshes.new("s"); me.from_pydata(np.asarray(V).tolist(), [], [list(map(int, f)) for f in F]); o = bpy.data.objects.new("s", me); bpy.context.scene.collection.objects.link(o)
    if W is not None:
        for k in range(W.shape[1]): a = me.attributes.new(f"w{k}", "FLOAT", "POINT"); a.data.foreach_set("value", W[:, k].astype(np.float32))
    m = o.modifiers.new("s", "SUBSURF"); m.levels = n; d = o.evaluated_get(bpy.context.evaluated_depsgraph_get()).data; P = np.empty(len(d.vertices)*3); d.vertices.foreach_get("co", P); Q = [list(p.vertices) for p in d.polygons]; X = None
    if W is not None:
        X = np.zeros((len(d.vertices), W.shape[1]))
        for k in range(W.shape[1]): a = np.empty(len(d.vertices), np.float32); d.attributes[f"w{k}"].data.foreach_get("value", a); X[:, k] = a
        X = np.clip(X, 0, 1); X /= np.maximum(X.sum(1, keepdims=True), 1e-9)
    P = P.reshape(-1, 3); bpy.data.objects.remove(o); bpy.data.meshes.remove(me); return (P, Q) if W is None else (P, Q, X)


def densa(P, paso=.002):
    """una orilla cerrada con puntos cada 2 mm"""
    Q = np.vstack([P, P[:1]]); s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(Q, axis=0), axis=1))]; t = np.arange(0, s[-1], paso); return np.stack([np.interp(t, s, Q[:, k]) for k in range(3)], 1)

def raya(d, ancho): return 1 - s01(np.abs(d), ancho*.45, ancho*1.05)
def pespunte(d, X, s, dist, ancho=.0011, paso=.0042): return raya(dist, ancho)*(np.abs((s/paso) % 1 - .5) < .33)


class Contexto:
    """el cuerpo de una persona, listo para vestirlo: campo de distancia, zonas, ejes de brazos y piernas y lo que ya trae puesto"""
    def __init__(self, V, F, J, W, nombres, h=.006):
        self.V, self.F, self.J, self.W, self.n = V, [list(map(int, f)) for f in F], {k: np.array(v, float) for k, v in J.items()}, W, {k: i for i, k in enumerate(nombres)}
        self.B, self.BF, self.BW = subdivide(V, self.F, W, 1); self.h = h; self._c = None; self.capas = []; self.arbol = cKDTree(self.B); self.z = np.array([ZONA[HUESOS15[i]] for i in self.BW.argmax(1)]); self.alto = V[:, 2].max(); self.e = self.alto/1.75
        an = np.array([V[self.n[k]] for k in ("N10", "N11", "N12", "N13", "N14", "N15", "N14'", "N13'", "N12'", "N11'")]); self.cuello = an; self.cc = an.mean(0); ej = np.array([0, an[5, 2] - an[0, 2], an[5, 1] - an[0, 1]]); self.eje_c = np.array([0, -ej[1], ej[2]])/np.linalg.norm(ej)       # eje del cuello, perpendicular al anillo
    @property
    def C(self):
        if self._c is None: self._c = T.Campo(self.B, self.BF, self.h)
        return self._c
    def zona(self, P): return self.z[self.arbol.query(P)[1]]
    def encima(self, P):
        """cuánto ocupa ya lo que trae puesto en cada lugar (para que la prenda de afuera nazca por fuera de la de adentro)"""
        e = np.zeros(len(P))
        for p in self.capas:
            if not p.get("estorba", True): continue
            if "d" not in p: p["d"] = np.clip(self.C.en(p["V"]), 0, .08) + .002; p["t"] = cKDTree(p["V"])
            q, i = p["t"].query(P, k=4, distance_upper_bound=.07); d = np.r_[p["d"], 0][i]; w = np.where(np.isfinite(q), 1/np.maximum(q, 1e-3)**2, 0); w /= np.maximum(w.sum(1, keepdims=True), 1e-9); e = np.maximum(e, (d*w).sum(1)*(1 - s01(q[:, 0], .03, .07)))
        return e
    def lado(self, P): return np.where(P[..., 0] >= 0, 0, 1)
    def _t(self, P, a, b, c):
        """0 en a, 1 en b, 2 en c, a lo largo del hueso doblado (con el lado que toque)"""
        Q = np.array(P, float); Q[..., 0] = np.abs(Q[..., 0]); A, B, C = (self.J[k + "_L"] for k in (a, b, c)); u, v = B - A, C - B; t1 = (Q - A) @ u/(u @ u); t2 = (Q - B) @ v/(v @ v); return np.where(t1 < 1 - 1e-9, np.where((t2 > 0) & (t1 > .9), 1 + t2, t1), 1 + np.maximum(t2, 0))
    def tb(self, P): return self._t(P, "hombro", "codo", "muneca")
    def tp(self, P): return self._t(P, "cad", "rod", "tob")
    def punto_b(self, t): A, B, C = (self.J[k + "_L"] for k in ("hombro", "codo", "muneca")); return A + (B - A)*t if t < 1 else B + (C - B)*(t - 1)
    def punto_p(self, t): A, B, C = (self.J[k + "_L"] for k in ("cad", "rod", "tob")); return A + (B - A)*t if t < 1 else B + (C - B)*(t - 1)


class Prenda:
    zonas = (0, 1, 2)                  # 0 tronco, 1 y 2 brazos, 3 y 4 piernas
    lado, cierre = .0125, .035
    tela, encoge, cuadros, gravedad = "algodon", -.03, 45, 1.
    faldon = None                      # (z donde empieza a caer recto, z de la bastilla, cuánto abre por metro)
    orilla = .0028                     # grueso de la tela en las orillas
    mat = "tela"
    interior = False                   # True: va pegada al cuerpo debajo de otra prenda (no estorba ni se simula)
    def __init__(self, **kw):
        for k, v in kw.items(): setattr(self, k, v)
        if self.interior: self.cuadros, self.suelta, self.abre = kw.get("cuadros", 0), kw.get("suelta", .0042), 0.
    def con(self, **kw): import copy; n = copy.copy(self); n.__dict__.update(kw); return n

    def holgura(self, c, P, z): return np.full(len(P), .015)
    def cortes(self, c): return []
    def fijos(self, c, V, F): return np.zeros(len(V))
    def antes(self, c, V, F): return V          # retoque antes de dejarla caer

    # ------------------------------------------------------------------ nacer
    agujeros = ()                      # rotos: (función del contexto -> centro, radio, semilla)
    def rotos(self, c):
        L = []
        for cen, r, se in self.agujeros:
            p0 = np.asarray(cen(c) if callable(cen) else cen, float); rg = np.random.default_rng(se); fa = rg.uniform(0, 6.28, 4)
            def d(P, p0=p0, r=r, fa=fa): q = P - p0; a = np.arctan2(q[:, 2], q[:, 0] + q[:, 1]*.7); return r*(1 + .22*np.sin(3*a + fa[0]) + .16*np.sin(5*a + fa[1]) + .10*np.sin(9*a + fa[2])) - np.linalg.norm(q, axis=1)
            L.append(d)
        return L
    def base(self, c):
        C = c.C; h = C.h; zz = self.zonas; margen = self.cierre + .045; banda = (np.abs(C.S) < margen + .02); idx = np.nonzero(banda); P = np.stack([C.o[k] + h*idx[k] for k in range(3)], 1); z = c.zona(P); usa = np.zeros(banda.shape, bool); usa[idx] = np.isin(z, zz + ((5,) if 0 in zz else ()) + ((6,) if 1 in zz else ()) + ((7,) if 3 in zz else ()))
        hondo = C.dentro & ~banda
        if hondo.any(): q = np.nonzero(hondo); PP = np.stack([C.o[k] + h*q[k] for k in range(3)], 1); usa[q] = np.isin(c.zona(PP), zz + ((5,) if 0 in zz else ()) + ((6,) if 1 in zz else ()) + ((7,) if 3 in zz else ()))
        A = C.dentro & usa
        if self.faldon:
            z0, z1, ab = self.faldon; X, Y, Z = C.ejes(); k0 = int(round((z0 - C.o[2])/h)); s = A[:, :, k0]; from scipy import ndimage as ndi; d2 = (ndi.distance_transform_edt(~s) - ndi.distance_transform_edt(s))*h; k1 = max(0, int((z1 - .06 - C.o[2])/h))
            for k in range(k1, k0): A[:, :, k] |= d2 < ab*(k0 - k)*h - .002
        if 3 in zz:                                            # la pierna del pantalón baja derecho: no se mete en el pie
            k0 = int(round((c.J["tob_L"][2] + .045 - C.o[2])/h)); A[:, :, :k0] = A[:, :, k0:k0 + 1]
        S = C.dist(A, 0); S = C.dist(S < self.cierre, 0) + self.cierre if self.cierre else S; from scipy import ndimage as ndi; S = ndi.gaussian_filter(S, 1.2)
        b = np.nonzero(np.abs(S) < .075); PB = np.stack([C.o[k] + h*b[k] for k in range(3)], 1); E = np.full(S.shape, .0, np.float32); E[b] = self.holgura(c, PB, c.zona(PB)) + c.encima(PB); E = np.where(np.abs(S) < .075, E, 0); D = S - E; D[S > .07] = .05; v, f, _, _ = T.marching_cubes(D.astype(np.float32), 0., spacing=(h,)*3); v += C.o
        if ((v[f[:, 0]]*np.cross(v[f[:, 1]], v[f[:, 2]])).sum(1)).sum() < 0: f = f[:, ::-1]
        v, f = T.mayor(v, f); v, f = T.pareja(v, f, self.lado)
        if ((v[f[:, 0]]*np.cross(v[f[:, 1]], v[f[:, 2]])).sum(1)).sum() < 0: f = f[:, ::-1]
        v, f = T.recorta(v, f, self.cortes(c) + self.rotos(c), self.lado); v, f = T.mayor(v, f); return v, f

    # ------------------------------------------------------------------ caer
    def construir(self, c):
        V0, F = self.base(c); V1 = self.antes(c, V0, F); est = [(c.B, c.BF)] + [(p["V"], p["F"][(p["orilla"][p["F"]] == 0).all(1)]) for p in c.capas if p.get("estorba", True)]; V = T.cae(V1, F, est, self.tela, self.fijos(c, V1, F), self.encoge, self.cuadros, gravedad=self.gravedad) if self.cuadros else V1
        V = T.alisa(V, F, 2, .35); est = est if self.cuadros else est[:1] if self.interior else []
        for k in range(3 if self.cuadros else 1):           # sale de lo que tiene debajo y se empareja, para que no queden hoyitos
            for v, f in est[::-1]: V = T.despega(V, (v, f), .0030 if self.interior else .0050)
            V = T.alisa(V, F, 2 if k < 2 else 1, .40 if k < 2 else .25)
        for v, f in est[::-1]: V = T.despega(V, (v, f), .0018)
        return self.termina(c, V0, V, F)

    def termina(self, c, V0, V, F):
        """grueso en las orillas, pesos y datos para pintar"""
        n0 = len(V); L = T.orillas(F); N = T.normales(V, F); VV, FF, PP, ori = [V], [F], [V0], [np.zeros(n0)]; k = n0
        A = T.vecinos(F, n0)
        for l in L:
            if len(l) < 6: continue
            p = V[l]; t = np.roll(p, -1, 0) - np.roll(p, 1, 0); t /= np.maximum(np.linalg.norm(t, axis=1, keepdims=True), 1e-9); d = np.cross(t, N[l]); m = np.asarray(A[l] @ V/np.maximum(np.asarray(A[l].sum(1)), 1)) - p; d *= np.sign((d*m).sum(1, keepdims=True) + 1e-12); g = self.orilla; a = p - N[l]*g - d*.0008; b = p - N[l]*(g + .0012) + d*.005; m_ = len(l)
            VV += [a, b]; PP += [V0[l] - N[l]*g, V0[l] - N[l]*g + d*.005]; ori += [np.ones(m_), np.full(m_, 2.)]; i = np.arange(m_); j = (i + 1) % m_; r0, r1, r2 = l, k + i, k + m_ + i; e = {(int(x), int(y)) for x, y in np.concatenate([F[:, [0, 1]], F[:, [1, 2]], F[:, [2, 0]]]).tolist()}; dere = (int(l[0]), int(l[1])) in e
            for u, w in ((r0, r1), (r1, r2)):
                q = np.stack([u[i], w[i], w[j], u[j]], 1) if dere else np.stack([u[i], u[j], w[j], w[i]], 1); FF += [q[:, [0, 1, 2]], q[:, [0, 2, 3]]]
            k += 2*m_
        V, F, V0 = np.vstack(VV), np.vstack(FF), np.vstack(PP); W = self.pesos(c, V0, V, F); self.bordes = [densa(PP[0][l]) for l in L if len(l) >= 6]; return dict(n=type(self).__name__, V=V, F=F, P0=V0, W=W, orilla=np.concatenate(ori), mat=self.mat, prenda=self, zona=c.zona(V0), ctx=c, estorba=not self.interior)

    # ------------------------------------------------------------------ pintar
    def orilla_cerca(self, X):
        """distancia a la orilla más cercana, cuál es y a qué altura está"""
        P = np.vstack(self.bordes); k = np.concatenate([np.full(len(b), i) for i, b in enumerate(self.bordes)]); d, i = cKDTree(P).query(X, workers=2); return d, k[i], i*.002
    def tubo_de(self, c, X, a, b):
        """ángulo y radio alrededor del hueso a-b (con el lado que toque)"""
        Q = X.copy(); Q[:, 0] = np.abs(Q[:, 0]); A, B = c.J[a + "_L"], c.J[b + "_L"]; u = (B - A)/np.linalg.norm(B - A); f = np.array([0, -1., 0]); f = f - u*(f @ u); f /= np.linalg.norm(f); l = np.cross(f, u); l = l if l[0] > 0 else -l; q = Q - A; return np.arctan2(q @ l, q @ f), np.hypot(q @ l, q @ f)      # 0 = enfrente, 90° = afuera
    def marca(self, d, p, L, X, V, N, g): self.dobladillo(d, X)
    def dobladillo(self, d, X, a=.018, b=.0215):
        q, _, s = self.orilla_cerca(X); r = np.clip(pespunte(d, X, s, q - a) + pespunte(d, X, s, q - b), 0, 1); d["c"] = d["c"]*(1 - .35*r[:, None]); d["h"] = d["h"] - .18*r - .35*raya(q - b - .002, .0012); return q
    def surco(self, d, dist, f=1., ancho=.0016):
        r = raya(dist, ancho)*f; d["c"] = d["c"]*(1 - .45*r[:, None]); d["h"] = d["h"] - .45*r

    def pesos(self, c, V0, V, F, vueltas=14):
        d, i = c.arbol.query(V0, k=6); w = 1/np.maximum(d, 1e-4)**2; w /= w.sum(1, keepdims=True); W = (c.BW[i]*w[..., None]).sum(1); quita = [HUESOS15.index(h) for h in ("LeftHand", "RightHand", "LeftFoot", "RightFoot", "Head")]
        for q, r in zip(quita, ("LeftLowerArm", "RightLowerArm", "LeftLowerLeg", "RightLowerLeg", "UpperTorso")): W[:, HUESOS15.index(r)] += .75*W[:, q]; W[:, q] *= .25
        if self.faldon:                                       # lo que cae suelto sigue a la cadera y un poco a cada pierna
            z0 = self.faldon[0]; a = s01(z0 + .03 - V0[:, 2], 0, .10); x = c.J["cad_L"][0]; l = np.clip(.5 + .5*V0[:, 0]/max(x, .05), 0, 1); p = .25 + .45*s01(z0 - V0[:, 2], 0, .45); Q = np.zeros_like(W); Q[:, 0] = 1 - p; Q[:, HUESOS15.index("LeftUpperLeg")] = p*l; Q[:, HUESOS15.index("RightUpperLeg")] = p*(1 - l); W = W*(1 - a[:, None]) + Q*a[:, None]
        A = T.vecinos(F, len(V)); g = np.maximum(np.asarray(A.sum(1)).ravel(), 1)[:, None]
        for _ in range(vueltas): W = .5*W + .5*(A @ W/g)
        k = np.argsort(-W, 1)[:, :4]; M = np.zeros_like(W); np.put_along_axis(M, k, np.take_along_axis(W, k, 1), 1); M[M < .015] = 0; return M/M.sum(1, keepdims=True)


# =========================================================================== arriba
def corte_cuello(c, radio=.018, baja=.02, v=0., ancho=0.):
    """hoyo del cuello: sigue el anillo del cuello del maniquí; baja = cuánto más abajo va enfrente; v = escote en pico"""
    an, o, e = c.cuello, c.cc, c.eje_c; ex = np.array([1., 0, 0]); ey = np.cross(e, ex); q = an - o; th = np.arctan2(q @ ey, q @ ex); r = np.hypot(q @ ex, q @ ey); k = np.argsort(th); tt = np.r_[th[k] - 2*np.pi, th[k], th[k] + 2*np.pi]; rr = np.tile(r[k], 3); frente = np.sign((an[0] - o) @ ey)
    def d(P):
        Q = P - o; x, y, z = Q @ ex, Q @ ey, Q @ e; a = np.arctan2(y, x); f = np.clip(np.sin(a)*frente, 0, 1); at = s01(-np.sin(a)*frente, .10, .75); lim = np.interp(a, tt, rr) + radio + baja*f**1.5 + ancho*np.abs(np.cos(a)) + v*np.clip(1 - np.abs(x)/(.045 + .35*v), 0, 1)*(f > .5) + .045*at*s01(z, -.006, .004); s = lim - np.hypot(x, y); hondo = z + .016 - .012*at + .9*baja*f**1.5 + 1.1*v*np.clip(1 - np.abs(x)/(.045 + .35*v), 0, 1)*(f > .5); s = np.minimum(s, hondo); return np.where(np.abs(P[:, 0]) > .17, -1., np.where(z > .030, 1., s))
    return d

def corte_manga(c, t):
    p = c.punto_b(t); a = c.punto_b(min(t + .05, 2)) - c.punto_b(t - .05) if t < 1.95 else c.punto_b(2) - c.punto_b(1.9); n = a/np.linalg.norm(a)
    def d(P): Q = P.copy(); Q[:, 0] = np.abs(Q[:, 0]); z = c.zona(P); return np.where(np.isin(z, (1, 2, 6)), (Q - p) @ n, -1.)
    return d


class Playera(Prenda):
    """playera: se abre en el cuello, manga hasta `manga` (0 hombro, 1 codo, 2 muñeca) y cae recta desde la cadera"""
    escote = 2                         # versión del corte del cuello (si cambia, la ropa se vuelve a tender)
    manga, largo, suelta, tela, encoge = .62, .06, .014, "algodon", -.016     # largo = cuánto baja de la entrepierna hacia arriba (+) o abajo (-), en metros
    cuello = dict(radio=.014, baja=.012)
    faldon = True; abre = .10
    def __init__(self, **kw): super().__init__(**kw)
    def _z(self, c): z0 = c.J["cad_L"][2] + .035; return z0, c.J["cad_L"][2] - .06*c.e + self.largo
    def base(self, c): z0, z1 = self._z(c); self.faldon = (z0, z1, self.abre); return super().base(c)
    def holgura(self, c, P, z):
        s = self.suelta; t = c.tb(P); b = np.interp(t, [0, .25, self.manga, 2.2], [s*.75, s*1.0, s*1.45, s*1.5]); y = P[:, 2]; ci, pe = c.J["cintura"][2], c.J["pecho"][2]; tr = np.interp(y, [ci - .2, ci, pe - .05, pe + .1, c.J["hombro_L"][2]], [s*1.2, s*1.7, s*1.1, s*.8, s*.55]); return np.where(np.isin(z, (1, 2, 6)), b, tr)
    def cortes(self, c): z1 = self._z(c)[1]; return [lambda P: z1 - P[:, 2], corte_manga(c, self.manga), corte_cuello(c, **self.cuello)]
    def fijos(self, c, V, F):
        w = np.zeros(len(V))
        for l in T.orillas(F):
            if np.abs(V[l][:, 0].mean()) < .05 and V[l][:, 2].mean() > c.J["pecho"][2] + .08: d, _ = cKDTree(V[l]).query(V); w = np.maximum(w, 1 - s01(d, .004, .03))
        return w


    tirilla = .0042                    # grueso del cuello redondo (0 = sin él)
    def construir(self, c):
        d = super().construir(c); return [d, self.vivo_cuello(c, d, self.tirilla, 1.9)] if self.tirilla and type(self).__name__ == "Playera" else d
    def lazo_cuello(self, c, d):
        L = [l for l in T.orillas(d["F"][(d["orilla"][d["F"]] == 0).all(1)]) if abs(d["V"][l][:, 0].mean()) < .05 and d["V"][l][:, 2].mean() > c.J["pecho"][2] + .04]; return max(L, key=len)
    def vivo_cuello(self, c, d, r=.0050, alto=1.):
        """costura o tirilla alrededor del cuello (en la sudadera ahí se junta la capucha con el cuerpo)"""
        L = self.lazo_cuello(c, d); Q, W = d["V"][L], d["W"][L]
        for _ in range(5): Q = .5*Q + .25*(np.roll(Q, 1, 0) + np.roll(Q, -1, 0)); W = .5*W + .25*(np.roll(W, 1, 0) + np.roll(W, -1, 0))
        m = len(Q); Q = np.vstack([Q, Q[:2]]) + (0, 0, .0010); V, F, X = tubo(Q, r, 8, np.vstack([W, W[:2]]), False)
        if alto != 1: ce = np.repeat(Q, 8, 0); n = ce - (c.cc + np.outer((ce - c.cc) @ c.eje_c, c.eje_c)); n /= np.linalg.norm(n, axis=1, keepdims=True); q = V - ce; V = ce + n*(q*n).sum(1, keepdims=True)*.8 + (q - n*(q*n).sum(1, keepdims=True))*alto + n*.0012 - c.eje_c*r*.35
        return pieza("vivo", V, F, X, self.mat, P0=V, prenda=self, estorba=False)
    def marca(self, d, p, L, X, V, N, g):
        if p["n"] == "vivo": return
        c = p["ctx"]; q, k, s = self.orilla_cerca(X); cu = np.array([np.abs(b[:, 0].mean()) < .05 and b[:, 2].mean() > c.J["pecho"][2] for b in self.bordes])[k]; e = cu*(1 - s01(q, .0150, .0168)); a = np.arctan2(X[:, 0], -(X[:, 1] - c.cc[1])); d["h"] = d["h"] + e*(.22*np.cos(a*150)) - .5*raya(q - .0165, .0014)*cu; d["c"] = d["c"]*(1 - .22*raya(q - .0165, .0014)*cu)[:, None]; r = np.clip(pespunte(d, X, s, q - .018) + pespunte(d, X, s, q - .0215), 0, 1)*~cu; d["c"] = d["c"]*(1 - .35*r[:, None]); d["h"] = d["h"] - .16*r
        z = c.zona(X); m = np.isin(z, (1, 2)); t = c.tb(X); self.surco(d, (t - .03)*np.linalg.norm(c.J["codo_L"] - c.J["hombro_L"]), (np.abs(X[:, 0]) > .1)*1.); an, _ = self.tubo_de(c, X, "hombro", "codo"); self.surco(d, X[:, 1] - c.J["pecho"][1] - .012, (~m)*(X[:, 2] < c.J["hombro_L"][2] - .10)*(np.abs(N[:, 0]) > .5), .0013); self.estampa(d, p, X, N)
    estampado = None                   # (imagen RGBA, centro z desde el pecho en m, ancho en m, cara)
    def estampa(self, d, p, X, N):
        for im, dz, an, cara in (self.estampado or ()):
            from pintores import calca
            c = p["ctx"]; al = an*im.shape[0]/im.shape[1]; s = 1 if cara == "frente" else -1; uv = np.stack([s*X[:, 0]/an + .5, (X[:, 2] - c.J["pecho"][2] - dz)/al + .5], 1); m = (N[:, 1]*s < -.05) & np.isin(c.zona(X), (0, 5)); uv[~m] = -1; d["c"] = calca(d["c"], uv, im)


class Sudadera(Playera):
    """sudadera con puños y resorte abajo: la tela sobra y se amontona encima de ellos"""
    manga, largo, suelta, tela, encoge, cuadros = 1.93, .065, .024, "felpa", -.055, 50
    cuello = dict(radio=.019, baja=.026); puno, resorte, abre, cierre, orilla, lado = .062, .062, .0, .045, .0045, .0135
    borde_cuello = .0078
    def construir(self, c):
        d = super().construir(c); return [d, self.vivo_cuello(c, d, self.borde_cuello, 1.9)] if type(self).__name__ == "Sudadera" else d
    def holgura(self, c, P, z):
        s = self.suelta; t = c.tb(P); L = np.linalg.norm(c.J["muneca_L"] - c.J["codo_L"]); tp = self.manga - self.puno/L; b = np.interp(t, [0, .3, 1, 1.5, tp - .06, tp + .015, 2.4], [s*.75, s*.95, s*.9, s*1.0, s*1.0, .0075, .0065]); y = P[:, 2]; z0, z1 = self._z(c); ci, pe = c.J["cintura"][2], c.J["pecho"][2]
        tr = np.interp(y, [z1, z1 + self.resorte - .008, z1 + self.resorte + .03, ci, pe - .05, pe + .1, c.J["hombro_L"][2] + .02], [.007, .007, s*.95, s*1.35, s*1.05, s*.85, s*.6]); return np.where(np.isin(z, (1, 2, 6)), b, tr)
    def fijos(self, c, V, F):
        w = super().fijos(c, V, F); L = np.linalg.norm(c.J["muneca_L"] - c.J["codo_L"]); t = c.tb(V); z = c.zona(V); m = np.isin(z, (1, 2, 6)); tp = self.manga - self.puno/L; w = np.where(m, np.maximum(w, s01(t, tp - .01, tp + .05)), w); z1 = self._z(c)[1]; return np.where(~m, np.maximum(w, 1 - s01(V[:, 2] - z1, self.resorte*.75, self.resorte*1.05)), w)


    def marca(self, d, p, L, X, V, N, g):
        c = p["ctx"]; LL = np.linalg.norm(c.J["muneca_L"] - c.J["codo_L"]); z = c.zona(X); m = np.isin(z, (1, 2, 6)); t = c.tb(X); tp = self.manga - self.puno/LL; z1 = self._z(c)[1] + self.resorte; an, _ = self.tubo_de(c, X, "codo", "muneca"); a = np.arctan2(X[:, 0], -(X[:, 1] - c.J["cintura"][1])); pu = m*s01(t, tp - .004, tp + .004); re = (~m)*s01(z1 - X[:, 2], -.001, .001); rib = pu*np.cos(an*44) + re*np.cos(a*200); d["h"] = d["h"]*(1 - .6*np.clip(pu + re, 0, 1)) + .34*rib; d["c"] = d["c"]*(1 + .13*rib)[:, None]; self.surco(d, (t - tp)*LL, m*1., .0018); self.surco(d, X[:, 2] - z1, (~m)*1., .0018)
        l1 = np.linalg.norm(c.J["codo_L"] - c.J["hombro_L"]); si = (np.abs(X[:, 0]) > .1)*1.; self.surco(d, (t - .04)*l1, si); r = pespunte(d, X, X[:, 2] + X[:, 1], (t - .04)*l1 + .0045)*si + pespunte(d, X, X[:, 0] + X[:, 1], (t - tp)*LL + .0045)*m + pespunte(d, X, X[:, 0] + X[:, 1], X[:, 2] - z1 - .0045)*(~m); d["c"] = d["c"]*(1 - .30*np.clip(r, 0, 1))[:, None]; d["h"] = d["h"] - .15*np.clip(r, 0, 1); self.estampa(d, p, X, N)


class Chaleco(Prenda):
    """chaleco táctico o antibalas: cascarón de lona gruesa sobre lo que ya trae puesto; con cintas cosidas (molle)"""
    zonas, cuadros, cierre, lado, orilla, mat, color = (0,), 0, .05, .013, .009, "lona", (.105, .107, .115)
    grueso, largo, cuello, sisa, cintas, paso_cinta = .011, -.015, dict(radio=.034, baja=.052), .088, True, .038       # largo: respecto a la cintura (- = más abajo)
    def holgura(self, c, P, z): ci, pe = c.J["cintura"][2], c.J["pecho"][2]; return np.interp(P[:, 2], [ci - .05, ci + .03, pe, pe + .16], [self.grueso, self.grueso*1.15, self.grueso*1.1, self.grueso*.8])
    def cortes(self, c):
        h, e = c.J["hombro_L"], c.e; z1 = c.J["cintura"][2] + self.largo
        def sisa(P): r = np.hypot(P[:, 1] - h[1], (P[:, 2] - h[2] + .022*e)*.92); return np.minimum(np.abs(P[:, 0]) - (h[0] - .050*e), self.sisa*e - r)
        return [lambda P: z1 - P[:, 2], sisa, corte_cuello(c, **self.cuello)]
    def antes(self, c, V, F): return T.alisa(V, F, 6, .5)
    def marca(self, d, p, L, X, V, N, g):
        c = p["ctx"]; q, k, s = self.orilla_cerca(X); ri = raya(q - .0055, .006); d["c"] = d["c"]*(1 + .25*ri[:, None]); d["h"] = d["h"] + .7*ri - .6*raya(q - .0115, .002); r = pespunte(d, X, s, q - .0085); d["c"] = d["c"]*(1 - .3*r[:, None])
        if self.cintas:
            z = (X[:, 2] - c.J["cintura"][2])/self.paso_cinta; u = z % 1; en = (u > .16)*(u < .80)*(q > .014)*(X[:, 2] < c.J["hombro_L"][2] - .055); bo = raya(u - .16, .06) + raya(u - .80, .06); d["h"] = d["h"] + .8*en; d["c"] = d["c"]*(1 + .28*en - .40*np.clip(bo, 0, 1)*(q > .014)*(X[:, 2] < c.J["hombro_L"][2] - .05))[:, None]; a = np.arctan2(X[:, 0], -(X[:, 1] - c.J["pecho"][1])); w = raya(((a*.145/.0375) % 1 - .5)*.0375, .0022)*en; d["c"] = d["c"]*(1 - .35*w)[:, None]; d["h"] = d["h"] - .5*w


# =========================================================================== abajo
class Pantalon(Prenda):
    """pantalón: cintura fija, pierna hasta `pierna` (1 rodilla, 2 tobillo) con tela de más para que quiebre sobre el zapato"""
    zonas, tela, encoge, cuadros, cierre, lado = (0, 3, 4), "mezclilla", -.04, 45, .012, .0125
    pierna, suelta, tiro, ajuste = 2.02, .012, .055, ((0, 1.), (.5, 1.), (1, 1.15), (1.6, 1.7), (2.1, 2.1)); orilla, mat = .003, "mezclilla"
    def _zc(self, c): return c.J["cad_L"][2] + self.tiro*c.e + .045
    def holgura(self, c, P, z):
        s = self.suelta; t = c.tp(P); x, y = zip(*self.ajuste); p = s*np.interp(t, x, y); zc = self._zc(c); tr = np.interp(P[:, 2], [zc - .16, zc - .05, zc], [s*.9, s*.7, .005]); return np.where(np.isin(z, (3, 4, 7)), p, tr)
    def cortes(self, c):
        zc = self._zc(c); p = c.punto_p(min(self.pierna, 2)); p = p if self.pierna <= 2 else p + (c.punto_p(2) - c.punto_p(1.9))/.1*(self.pierna - 2)
        n = np.array([0, 0, -1.]) if self.pierna > 1.5 else (c.punto_p(min(self.pierna + .05, 2)) - c.punto_p(self.pierna - .05)); n = n/np.linalg.norm(n)
        def bajo(P): Q = P.copy(); Q[:, 0] = np.abs(Q[:, 0]); return np.where(np.isin(c.zona(P), (3, 4, 7)), (Q - p) @ n, -1.)
        return [lambda P: P[:, 2] - zc - .012*np.clip((P[:, 1] - c.J["cintura"][1])/.1, -1, 1), bajo]
    def fijos(self, c, V, F):
        zc = self._zc(c); w = s01(V[:, 2] - (zc - .045), -.012, .012)
        for l in T.orillas(F):                                # la bastilla se queda en su lugar y la tela que sobra hace los quiebres
            if V[l][:, 2].mean() < zc - .2: d, _ = cKDTree(V[l]).query(V); w = np.maximum(w, 1 - s01(d, .004, .02))
        return w


    vaquero, franja, resorte = True, None, 0.
    def marca(self, d, p, L, X, V, N, g):
        c = p["ctx"]; z = c.zona(X); pier = np.isin(z, (3, 4, 7)); t = c.tp(X); a1, r1 = self.tubo_de(c, X, "cad", "rod"); a2, r2 = self.tubo_de(c, X, "rod", "tob"); an = np.where(t < 1, a1, a2); ra = np.where(t < 1, r1, r2); fuera = ra*np.abs(np.arctan2(np.sin(an - np.pi/2), np.cos(an - np.pi/2))); dentro = ra*np.abs(np.arctan2(np.sin(an + np.pi/2), np.cos(an + np.pi/2))); zc = self._zc(c); q, k, s = self.orilla_cerca(X); ab = X[:, 2] < zc - .12; hil = np.array(getattr(self, "hilo", (.40, .20, .055) if self.vaquero else (0, 0, 0))); f = -N[:, 1]
        self.surco(d, fuera, (X[:, 2] > 0)*1., .0018); self.surco(d, dentro, pier*1., .0018)
        if self.vaquero:
            ga = np.clip(.62*np.exp(-((t - .52)/.30)**2)*s01(f, .15, .9) + .75*np.exp(-((t - 1.02)/.13)**2)*s01(f, .1, .8) + .30*np.exp(-((t - 1.5)/.3)**2)*s01(f, .2, .9) + .35*np.exp(-((t - .12)/.18)**2)*s01(-f, .2, .9), 0, 1)*(.6 + .8*(self_ruido(X, .05) - .5))*pier*getattr(self, "gastado", .8); d["c"] = d["c"] + (np.minimum(d["c"]*2.6 + .05, .6) - d["c"])*ga[:, None]
            r = pespunte(d, X, X[:, 2], dentro - .0045) + pespunte(d, X, X[:, 2], dentro - .0095) + pespunte(d, X, s, q - .017)*ab + pespunte(d, X, s, q - .038)*(q > .03)*(~ab)
            h = X[:, 2] - zc; ax = np.abs(X[:, 0]); bo = .115 - .075*np.sqrt(np.clip(1 - ((ax - .045)/.085), 0, 1)); r += pespunte(d, X, ax, h + bo + .0)*(f > .1)*(ax > .06)*(ax < .15) + pespunte(d, X, ax, h + bo + .006)*(f > .1)*(ax > .06)*(ax < .15); bx, bz = np.abs(ax - .078), h + .135; bol = np.maximum(bx - .058, np.abs(bz) - .062 - .012*(1 - bx/.058)*(bz < 0)); r += (pespunte(d, X, X[:, 2] + X[:, 0], bol) + pespunte(d, X, X[:, 2] + X[:, 0], bol + .005))*(f < -.2); d["h"] = d["h"] + .9*(1 - s01(bol, -.001, .001))*(f < -.2); d["c"] = d["c"]*(1 - .28*raya(bol - .0015, .002)*(f < -.2))[:, None]; r += pespunte(d, X, X[:, 2], X[:, 0] - .022)*(f > .2)*(h < -.035)*(h > -.17); r = np.clip(r, 0, 1); d["c"] = d["c"]*(1 - .75*r[:, None]) + hil*.75*r[:, None]; d["h"] = d["h"] + .10*r
        else: r = np.clip(pespunte(d, X, s, q - .020)*ab, 0, 1); d["c"] = d["c"]*(1 - .3*r[:, None]); re = s01(X[:, 2], zc - .042, zc - .040); d["h"] = d["h"] + .3*re*np.cos(np.arctan2(X[:, 0], -(X[:, 1] - c.J["cintura"][1]))*170)
        if self.franja: from pintura import lin; fr = (1 - s01(fuera, .017, .0185)); d["c"] = d["c"]*(1 - fr[:, None]) + lin(self.franja)*fr[:, None]


def self_ruido(X, t):
    from pintura import fbm; return fbm(X, t, 3, 61)


# =========================================================================== lo que va cosido encima
class Superficie:
    """pasa puntos (x, z) del patrón a la tela ya caída, por el frente o por la espalda: sirve para bolsas, cordones y costuras"""
    def __init__(self, d, cara="frente", zonas=(0, 3, 4)):
        from matplotlib.tri import Triangulation
        P, F, V = d["P0"], d["F"], d["V"]; N = T.normales(P, F); n = N[F].mean(1); ok = (d["orilla"][F].max(1) == 0) & (n[:, 1]*(1 if cara == "frente" else -1) < -.12) & np.isin(d["zona"][F], zonas).all(1); self.F = F[ok]; self.P, self.V, self.N = P, V, T.normales(V, F); self.W = d["W"]
        a = P[self.F][:, :, [0, 2]]; ar = (a[:, 1, 0] - a[:, 0, 0])*(a[:, 2, 1] - a[:, 0, 1]) - (a[:, 1, 1] - a[:, 0, 1])*(a[:, 2, 0] - a[:, 0, 0]); self.F = self.F[np.abs(ar) > 1e-8]; self.cen = P[self.F].mean(1)[:, [0, 2]]; self.t = cKDTree(self.cen)
    def __call__(self, Q, alto=0.):
        """Q = (n, 2) puntos (x, z) -> posición, normal y pesos sobre la tela"""
        Q = np.atleast_2d(Q); _, I = self.t.query(Q, k=24); out, nor, pes = np.zeros((len(Q), 3)), np.zeros((len(Q), 3)), np.zeros((len(Q), self.W.shape[1]))
        for i, q in enumerate(Q):
            mejor = None
            for f in I[i]:
                a, b, c = self.P[self.F[f]][:, [0, 2]]; den = (b[0] - a[0])*(c[1] - a[1]) - (b[1] - a[1])*(c[0] - a[0]); u = ((q[0] - a[0])*(c[1] - a[1]) - (q[1] - a[1])*(c[0] - a[0]))/den; v = ((b[0] - a[0])*(q[1] - a[1]) - (b[1] - a[1])*(q[0] - a[0]))/den; m = min(u, v, 1 - u - v)
                if mejor is None or m > mejor[0]: mejor = (m, f, u, v)
                if m >= -1e-6: break
            _, f, u, v = mejor; w = np.clip([1 - u - v, u, v], -.2, 1.2); w /= w.sum(); k = self.F[f]; out[i] = w @ self.V[k]; n = w @ self.N[k]; nor[i] = n/np.linalg.norm(n); pes[i] = np.clip(w, 0, 1) @ self.W[k]
        return out + nor*alto, nor, pes/pes.sum(1, keepdims=True)


def tapete(G, N, alto, orilla=True, borde=.0045, W=None):
    """rejilla (nu, nv, 3) pegada a la tela -> parche con canto. Regresa V, F, W, uv (0..1)"""
    nu, nv = G.shape[:2]; i = lambda a, b: a*nv + b; F = []; u, v = np.meshgrid(np.linspace(0, 1, nu), np.linspace(0, 1, nv), indexing="ij"); e = np.minimum(np.minimum(u, 1 - u)*nu, np.minimum(v, 1 - v)*nv); V = [(G + N*alto).reshape(-1, 3)]; UV = [np.stack([u, v], -1).reshape(-1, 2)]
    for a in range(nu - 1):
        for b in range(nv - 1): F += [(i(a, b), i(a + 1, b), i(a + 1, b + 1)), (i(a, b), i(a + 1, b + 1), i(a, b + 1))]
    l = [i(a, 0) for a in range(nu)] + [i(nu - 1, b) for b in range(1, nv)] + [i(a, nv - 1) for a in range(nu - 2, -1, -1)] + [i(0, b) for b in range(nv - 2, 0, -1)]; Vb = (G - N*.002).reshape(-1, 3)[l]; k = nu*nv; m = len(l); V.append(Vb); UV.append(UV[0][l])
    for a in range(m): b = (a + 1) % m; F += [(l[a], k + a, k + b), (l[a], k + b, l[b])]
    V, F, UV = np.vstack(V), np.array(F), np.vstack(UV); n = T.normales(V, F); c = (n[:nu*nv]*N.reshape(-1, 3)).sum()
    if c < 0: F = F[:, ::-1]
    return V, F, (None if W is None else np.vstack([W.reshape(nu*nv, -1), W.reshape(nu*nv, -1)[l]])), UV


def pareja(P, vueltas=5):
    """empareja una orilla con dientes sin redondear las esquinas de verdad"""
    a, b = P - np.roll(P, 2, 0), np.roll(P, -2, 0) - P; g = np.degrees(np.arccos(np.clip((a*b).sum(1)/np.maximum(np.linalg.norm(a, axis=1)*np.linalg.norm(b, axis=1), 1e-9), -1, 1))); w = (1 - s01(g, 42, 75))[:, None]
    for _ in range(vueltas): P = P*(1 - .5*w) + .25*w*(np.roll(P, 1, 0) + np.roll(P, -1, 0))
    return P
def gemela(V, F, W, uv, g=.0032, vivo=None, P0=None):
    """tela de dos caras con dobladillo: por dentro lleva su propia sombra (capuchas y cuellos); vivo = radio del dobladillo"""
    V = V.copy(); L = T.orillas(F); P0 = V if P0 is None else P0
    for l in L:
        if len(l) > 11: V[l] = pareja(V[l])
    n = T.normales(V, F); m = len(V); FF = [F, F[:, ::-1] + m]
    for l in L: i, j = l, np.roll(l, -1); FF += [np.stack([j, i, i + m], 1), np.stack([j, i + m, j + m], 1)]
    VV, WW, UU, PP, HH = [V + n*g*.5, V - n*g*.5], [W, W], [uv, uv], [P0, P0], [np.zeros(2*m)]; k = 2*m
    for l in L:
        if len(l) < 12: continue
        Q = np.vstack([V[l], V[l][:1]]); A, B, X = tubo(Q, vivo or g*.62, 6, np.vstack([W[l], W[l][:1]]), False); VV.append(A); FF.append(B + k); WW.append(X); UU.append(np.repeat(np.vstack([uv[l], uv[l][:1]]), 6, 0)); PP.append(A); HH.append(np.ones(len(A))); k += len(A)
    return np.vstack(VV), np.vstack(FF), np.vstack(WW), np.vstack(UU), np.vstack(PP), np.concatenate(HH)


def tubo(P, r, n=8, W=None, tapas=True):
    """manguera a lo largo de puntos; r = radio o lista"""
    P = np.asarray(P, float); m = len(P); r = np.broadcast_to(r, m); t = np.gradient(P, axis=0); t /= np.linalg.norm(t, axis=1, keepdims=True); u = np.cross(t[0], [0, 0, 1.] if abs(t[0][2]) < .9 else [0, 1., 0]); u /= np.linalg.norm(u); V, F = [], []
    for i in range(m):
        u = u - t[i]*(u @ t[i]); u /= np.linalg.norm(u); w = np.cross(t[i], u); a = np.arange(n)*2*np.pi/n; V.append(P[i] + r[i]*(np.cos(a)[:, None]*u + np.sin(a)[:, None]*w))
    for i in range(m - 1):
        for j in range(n): a, b = i*n + j, i*n + (j + 1) % n; F += [(a, b, b + n), (a, b + n, a + n)]
    V = np.vstack(V)
    if tapas: k = len(V); V = np.vstack([V, P[:1], P[-1:]]); F += [(k, (j + 1) % n, j) for j in range(n)] + [(k + 1, (m - 1)*n + j, (m - 1)*n + (j + 1) % n) for j in range(n)]
    X = None if W is None else np.vstack([np.repeat(W, n, 0), W[:1], W[-1:]] if tapas else [np.repeat(W, n, 0)]); return V, np.array(F), X


def pieza(n, V, F, W, mat, P0=None, **k): return dict(dict(n=n, V=V, F=F, P0=V if P0 is None else P0, W=W, orilla=np.zeros(len(V)), mat=mat, estorba=False), **k)


class ConCapucha(Sudadera):
    """sudadera con capucha caída en la espalda, cordones y bolsa de canguro"""
    dobladillo_ = 4
    bolsa, cordones, mat, rayas_hombro = True, True, "felpa", None
    def marca(self, d, p, L, X, V, N, g):
        super().marca(d, p, L, X, V, N, g)
        if self.rayas_hombro and p["n"] == type(self).__name__:       # tres líneas en el hombro izquierdo
            from pintura import lin
            c = p["ctx"]; q = X - c.J["hombro_L"]; u = q[:, 0]*.62 - q[:, 2]*.78; m = np.zeros(len(X))
            for k in range(3): m = np.maximum(m, raya(u - .010 - .024*k, .0115)*(q[:, 0] > -.02)*(np.abs(q[:, 1]) < .055)*(N[:, 2] > -.3))
            d["c"] = d["c"]*(1 - m[:, None]) + lin(self.rayas_hombro)*m[:, None]
    def construir(self, c):
        d = super().construir(c); out = [d]; c.capas.append(d); out += [self.capucha(c, d), self.vivo_cuello(c, d)]; s = Superficie(d)
        if self.bolsa: out.append(self.canguro(c, d, s))
        if self.cordones: out += self.cuelgan(c, d, s)
        return out

    def capucha(self, c, d, nu=72, nv=30):
        an, o, e = c.cuello, c.cc, c.eje_c; ex = np.array([1., 0, 0]); ey = -np.cross(e, ex); ey = ey if ey[1] < 0 else -ey; L = [l for l in T.orillas(d["F"][(d["orilla"][d["F"]] == 0).all(1)]) if abs(d["V"][l][:, 0].mean()) < .05 and d["V"][l][:, 2].mean() > c.J["pecho"][2] + .05][0]; Q = d["V"][L] - o; th = np.arctan2(Q @ ex, Q @ ey); k = np.argsort(th); tt = np.r_[th[k] - 2*np.pi, th[k], th[k] + 2*np.pi]; f = lambda a, x: np.interp(a, tt, np.tile(x[k], 3)); R0, H0 = np.hypot(Q @ ex, Q @ ey), Q @ e      # orilla del cuello en polares: 0 = frente
        # corte (hacia afuera, hacia arriba) en el frente, sobre el hombro y en la espalda, en metros
        fr = np.array([(-.004, -.010), (-.006, .012), (-.004, .030), (.004, .040), (.013, .036), (.018, .022), (.019, .006), (.016, -.010), (.010, -.020), (.004, -.018)]); ho = np.array([(-.004, -.012), (-.010, .018), (-.008, .044), (.006, .058), (.026, .054), (.046, .036), (.056, .014), (.052, -.002), (.034, -.006), (.012, -.012)]); es = np.array([(-.004, -.014), (-.014, .022), (-.012, .052), (.012, .070), (.044, .062), (.076, .026), (.092, -.040), (.086, -.112), (.056, -.150), (.012, -.060)])
        from scipy.interpolate import CubicSpline
        u = np.linspace(0, 1, nu); a = np.radians(5 + 350*u); G = np.zeros((nu, nv, 3)); rg = np.random.default_rng(4); fase = rg.uniform(0, 6.28, 5)
        for i, x in enumerate(a):
            b = abs(x - np.pi)/np.pi; w = s01(1 - b, .30, .86); v = s01(1 - b, .02, .40); q = (fr*(1 - v) + ho*v)*(1 - w) + es*w; s = np.linspace(0, 1, len(q)); q = CubicSpline(s, q)(np.linspace(0, 1, nv)); q = q[:1] + (q - q[:1])*(.03 + .97*s01(1 - b, .0, .20)); p = np.linspace(0, 1, nv); am = .62*np.sin(np.pi*p)*(.2 + .8*w); q[:, 0] += am*(.0075*np.sin(5*x + fase[0] + 3*p) + .006*np.sin(9*x + fase[1] - 4*p) + .004*np.sin(15*x + fase[2])); q[:, 1] += am*(.007*np.sin(6*x + fase[3] + 5*p) + .004*np.sin(12*x + fase[4])); r = f(x, R0) + q[:, 0]; h = f(x, H0) + q[:, 1]; G[i] = o + np.sin(x)*r[:, None]*ex + np.cos(x)*r[:, None]*ey + h[:, None]*e
        V = G.reshape(-1, 3); F = np.array([t for i in range(nu - 1) for j in range(nv - 1) for t in ((i*nv + j, (i + 1)*nv + j, (i + 1)*nv + j + 1), (i*nv + j, (i + 1)*nv + j + 1, i*nv + j + 1))]); V = T.despega(V, (d["V"], d["F"]), .004); n = T.normales(V, F); m = V.reshape(nu, nv, 3)[nu//2]; F = F if (n.reshape(nu, nv, 3)[nu//2, nv*2//3] @ -ey) > 0 else F[:, ::-1]
        fi = np.zeros((nu, nv)); fi[:, 0] = 1; fi[:, 1] = .6; fi[0] = fi[-1] = .8; P = T.cae(V, F, [(d["V"], d["F"]), (c.B, c.BF)], "gruesa", fi.ravel(), -.02, 22); P = T.alisa(P, F, 5, .45)
        d_, i = c.arbol.query(P, k=8); W = np.zeros((len(P), 15)); W[:, 1] = .82; W[:, 2] = .18*s01((P - o) @ e, -.02, .05); W[:, 1] = 1 - W[:, 2]; W = W/W.sum(1, keepdims=True); uv = np.stack(np.meshgrid(np.linspace(0, 1, nu), np.linspace(0, 1, nv), indexing="ij"), -1).reshape(-1, 2); P, F, W, uv, Q0, hem = gemela(P, F, W, uv, P0=V, vivo=.0031); return pieza("capucha", P, F, W, self.mat, P0=Q0, uv=uv, hem=hem, prenda=self)

    def canguro(self, c, d, s, nu=32, nv=16):
        """bolsa: se tiende sobre lo más salido de la tela ya caída (no sigue los dobleces) y se cose por los lados"""
        zb = self._z(c)[1] + self.resorte + .004; e = c.e; z1 = s(np.array([[x, zb] for x in np.linspace(-.10, .10, 7)]))[0][:, 2].mean() + .004; al, an, ar = .200*e, .160*e, .098*e; ok = (d["orilla"][d["F"]] == 0).all(1) & np.isin(d["zona"][d["F"]], (0, 3, 4)).all(1); A = BVHTree.FromPolygons([Vector(v) for v in d["V"]], d["F"][ok].tolist()); G = np.zeros((nu, nv, 3))
        for i, u in enumerate(np.linspace(-1, 1, nu)):
            for j, v in enumerate(np.linspace(0, 1, nv)):
                w = an if v < .30 else an + (ar - an)*((v - .30)/.70)**.85; x, z = u*w, z1 + v*al; y = min([r[0].y for dx in (-.009, 0, .009) for dz in (-.009, 0, .009) for r in [A.ray_cast(Vector((x + dx, -.6, z + dz)), Vector((0, 1, 0)))] if r[0] is not None] or [0.]); G[i, j] = (x, y, z)
        fijo = np.zeros((nu, nv, 1)); fijo[[0, -1]] = 1; fijo[:, [0, -1]] = 1
        for k in range(12): H = np.pad(G, ((1, 1), (1, 1), (0, 0)), mode="edge"); H = (H[2:, 1:-1] + H[:-2, 1:-1] + H[1:-1, 2:] + H[1:-1, :-2])/4; G = G + (H - G)*(.6 - .3*fijo)
        n = np.cross(np.gradient(G, axis=0), np.gradient(G, axis=1)); n /= np.linalg.norm(n, axis=-1, keepdims=True); n = n*np.sign(-n[..., 1].sum()); t = cKDTree(d["V"]); q, i = t.query(G.reshape(-1, 3), k=6); w = 1/np.maximum(q, 1e-3)**2; w /= w.sum(1, keepdims=True); W = (d["W"][i]*w[..., None]).sum(1); V, F, W, uv = tapete(G + n*.0015, n, .0048, W=W); return pieza("bolsa", V, F, W, self.mat, P0=V, uv=uv, prenda=self)

    def cuelgan(self, c, d, s):
        out = []; o = c.cuello[0]; r = np.random.default_rng(2)
        for sx in (1, -1):
            l = .19*c.e + r.uniform(-.015, .015); z = np.linspace(o[2] - .030, o[2] - .030 - l, 16); x = sx*(.026 + .010*np.sin(np.linspace(0, 2.2, 16))); P, N, W = s(np.stack([x, z], 1), .0065); P[0] += N[0]*.010 + (0, 0, .012); P[1] += N[1]*.008; V, F, X = tubo(P, .0027, 7, W); out.append(pieza("cordon", V, F, X, "cordon")); q = P[-1] + (P[-1] - P[-2])/np.linalg.norm(P[-1] - P[-2])*np.linspace(-.002, .016, 4)[:, None]; V, F, X = tubo(q, .0031, 7, np.repeat(W[-1:], 4, 0)); out.append(pieza("herrete", V, F, X, "metal"))
        return out


# =========================================================================== camisas, chamarras, batas
class ConCuello:
    """cuello de camisa: pie parado y hoja doblada con picos al frente"""
    dobladillo_ = 4
    pie, hoja, pico, abre_cuello = .026, .036, .060, 14.      # medidas en metros; abre_cuello = grados que quedan abiertos enfrente
    def cuello_camisa(self, c, d, nu=64, nv=12):
        o, e = c.cc, c.eje_c; ex = np.array([1., 0, 0]); ey = -np.cross(e, ex); ey = ey if ey[1] < 0 else -ey; L = self.lazo_cuello(c, d); Q = d["V"][L] - o; th = np.arctan2(Q @ ex, Q @ ey); k = np.argsort(th); tt = np.r_[th[k] - 2*np.pi, th[k], th[k] + 2*np.pi]; f = lambda a, x: np.interp(a, tt, np.tile(x[k], 3)); R0, H0 = np.hypot(Q @ ex, Q @ ey), Q @ e; u = np.linspace(0, 1, nu); a = np.radians(self.abre_cuello + (360 - 2*self.abre_cuello)*u); G = np.zeros((nu, nv, 3)); from scipy.interpolate import CubicSpline
        for i, x in enumerate(a):
            b = min(x, 2*np.pi - x); pun = np.exp(-(b/.55)**2); h = self.hoja + (self.pico - self.hoja)*pun; q = np.array([(-.0015, -.006), (-.0035, self.pie*.5), (-.0030, self.pie*.92), (.0010, self.pie*1.08), (.0060, self.pie*.95), (.0085 + .004*pun, self.pie - h*.45), (.0110 + .012*pun, self.pie - h)]); q = CubicSpline(np.linspace(0, 1, 7), q)(np.linspace(0, 1, nv)); x2 = x + np.sign(np.pi - x)*0; r = f(x2, R0) + q[:, 0]; z = f(x2, H0) + q[:, 1]; G[i] = o + np.sin(x2)*r[:, None]*ex + np.cos(x2)*r[:, None]*ey + z[:, None]*e
        V = G.reshape(-1, 3); F = np.array([t for i in range(nu - 1) for j in range(nv - 1) for t in ((i*nv + j, (i + 1)*nv + j, (i + 1)*nv + j + 1), (i*nv + j, (i + 1)*nv + j + 1, i*nv + j + 1))]); n = T.normales(V, F).reshape(nu, nv, 3)[nu//2, nv - 3]; F = F if n @ -ey > 0 else F[:, ::-1]; D = (T.despega(V, (d["V"], d["F"]), .0045) - V).reshape(nu, nv, 3); m0 = np.linalg.norm(D, axis=-1).max(1); D *= np.minimum(1, .016/np.maximum(m0, 1e-6))[:, None, None]
        for _ in range(5): H = np.pad(D, ((2, 2), (1, 1), (0, 0)), mode="edge"); D = np.where(np.linalg.norm(D, axis=-1, keepdims=True) > 1e-9, .5, .35)*D + .125*(H[1:-3, 1:-1] + H[3:-1, 1:-1] + H[2:-2, :-2] + H[2:-2, 2:])*np.where(np.linalg.norm(D, axis=-1, keepdims=True) > 1e-9, 1., 1.3)
        V = T.alisa(V + D.reshape(-1, 3), F, 1, .25); W = np.zeros((len(V), 15)); W[:, 1] = 1; uv = np.stack(np.meshgrid(np.linspace(0, 1, nu), np.linspace(0, 1, nv), indexing="ij"), -1).reshape(-1, 2); V, F, W, uv, Q0, hem = gemela(V, F, W, uv, .0026); return pieza("cuello", V, F, W, self.mat, P0=Q0, uv=uv, hem=hem, prenda=self, cuello=True)
    def botones(self, c, d, xs, z0, z1, n, r=.0058, color=(.86, .85, .80), cara="frente"):
        s = Superficie(d, cara); out = []
        for z in np.linspace(z0, z1, n):
            P, N, W = s(np.array([[xs, z]]), .0012); m = P[0]; k = N[0]; a = np.cross(k, [0, 0, 1.]); a /= np.linalg.norm(a); b = np.cross(a, k); t = np.arange(12)*2*np.pi/12; V = np.vstack([m + k*.0018 + 0*a] + [m + k*h + (np.cos(t)[:, None]*a + np.sin(t)[:, None]*b)*q for q, h in ((r*.8, .0021), (r, .0014), (r, -.001))]); F = [(0, 1 + i, 1 + (i + 1) % 12) for i in range(12)]
            for j in range(2): A, B = 1 + j*12, 13 + j*12; F += [t_ for i in range(12) for t_ in ((A + i, B + i, B + (i + 1) % 12), (A + i, B + (i + 1) % 12, A + (i + 1) % 12))]
            F = np.array(F); F = F if T.normales(V, F)[0] @ k > 0 else F[:, ::-1]; out.append(pieza("boton", V, F, np.repeat(W, len(V), 0), "plastico", color=color, r=.35, prenda=self))
        return out

class Camisa(ConCuello, Playera):
    """camisa de botones, manga corta o larga, por fuera o fajada"""
    manga, largo, suelta, tela, encoge, cuadros, mat, tirilla, abre = 1.94, .02, .017, "algodon", -.03, 45, "lisa", 0, .06
    cuello = dict(radio=.010, baja=.008); puno, bolsa_pecho, color_boton, corbata = .06, True, (.86, .85, .80), None
    def holgura(self, c, P, z):
        h = super().holgura(c, P, z)
        if self.manga > 1.5: t = c.tb(P); LL = np.linalg.norm(c.J["muneca_L"] - c.J["codo_L"]); tp = self.manga - self.puno/LL; h = np.where(np.isin(z, (1, 2, 6)), np.interp(t, [0, .3, 1, tp - .08, tp + .01, 2.4], [self.suelta*.7, self.suelta, self.suelta*1.05, self.suelta*1.25, .0075, .0075]), h)
        return h
    def fijos(self, c, V, F):
        w = super().fijos(c, V, F)
        if self.manga > 1.5: LL = np.linalg.norm(c.J["muneca_L"] - c.J["codo_L"]); t = c.tb(V); m = np.isin(c.zona(V), (1, 2, 6)); tp = self.manga - self.puno/LL; w = np.where(m, np.maximum(w, s01(t, tp - .01, tp + .05)), w)
        return w
    def construir(self, c):
        d = Prenda.construir(self, c); L = self.lazo_cuello(c, d); fr = d["P0"][L]; zt = fr[fr[:, 1].argmin(), 2]; z1 = self._z(c)[1]; out = [d, self.cuello_camisa(c, d)] + self.botones(c, d, 0., zt - .055, z1 + .06, 6, color=self.color_boton)
        if self.manga > 1.5: pass
        return out
    def marca(self, d, p, L, X, V, N, g):
        if p["n"] == "cuello": q = np.minimum(np.minimum(g(p["uv"])[:, 0], 1 - g(p["uv"])[:, 0])*.40, (1 - g(p["uv"])[:, 1])*.10); r = pespunte(d, X, X[:, 0] + X[:, 1], q - .006); d["c"] = d["c"]*(1 - .3*r[:, None]); return
        c = p["ctx"]; z = c.zona(X); m = np.isin(z, (1, 2, 6)); f = (N[:, 1] < -.15)*(~m); q, k, s = self.orilla_cerca(X); r = pespunte(d, X, s, q - .016)*(1 if self.manga < 1.5 else ~m) + pespunte(d, X, X[:, 2], np.abs(X[:, 0]) - .016)*f; self.surco(d, X[:, 0] - .017, f*1., .0016); l1 = np.linalg.norm(c.J["codo_L"] - c.J["hombro_L"]); self.surco(d, (c.tb(X) - .03)*l1, (np.abs(X[:, 0]) > .1)*1., .0014)
        if self.manga > 1.5: LL = np.linalg.norm(c.J["muneca_L"] - c.J["codo_L"]); tp = self.manga - self.puno/LL; self.surco(d, (c.tb(X) - tp)*LL, m*1., .0018); r = r + pespunte(d, X, X[:, 0] + X[:, 1], (c.tb(X) - tp)*LL - .006)*m
        if self.bolsa_pecho: bx, bz = np.abs(X[:, 0] - .072*c.e) - .046*c.e, np.abs(X[:, 2] - c.J["pecho"][2] + .015*c.e) - .054*c.e; b = np.maximum(bx, bz); d["h"] = d["h"] + .6*(1 - s01(b, -.001, .001))*f; d["c"] = d["c"]*(1 - .30*raya(b - .001, .002)*f)[:, None]; r = r + pespunte(d, X, X[:, 2] + X[:, 0], b + .004)*f
        r = np.clip(r, 0, 1); d["c"] = d["c"]*(1 - .28*r[:, None]); d["h"] = d["h"] - .14*r; self.estampa(d, p, X, N)

class Abierta:
    """prenda abierta al frente: ancho de la abertura arriba y abajo, y dónde empieza a cerrarse"""
    abierta = (.020, .060)
    def cortes(self, c):
        L = super().cortes(c); zt, zb = c.cuello[0][2] - .02, self._z(c)[1]; a0, a1 = self.abierta; return L + [lambda P: np.where((P[:, 1] < c.J["pecho"][1] - .01) & ~np.isin(c.zona(P), (1, 2, 6)) if not self.faldon else (P[:, 1] < c.J["pecho"][1] - .01) & (np.abs(P[:, 0]) < .16), np.interp(P[:, 2], [zb, zt], [a1, a0]) - np.abs(P[:, 0]), -1.)]
    def lazo_cuello(self, c, d):
        """la orilla que pasa por la nuca"""
        L = T.orillas(d["F"][(d["orilla"][d["F"]] == 0).all(1)]); L = [l for l in L if d["V"][l][:, 2].max() > c.J["pecho"][2] + .08 and abs(d["V"][l][:, 0].mean()) < .06]; l = max(L, key=len); V = d["P0"][l]; o, e = c.cc, c.eje_c; return l[np.abs((V - o) @ e) < .075]

class Chamarra(Abierta, ConCuello, Sudadera):
    """chamarra de mezclilla: abierta, con cuello, puños, pretina, bolsas con tapa y botones de metal"""
    mat, suelta, encoge, tela, cierre, cuadros = "mezclilla", .020, -.030, "mezclilla", .035, 45; manga, largo, puno, resorte = 1.95, .055, .045, .040; cuello = dict(radio=.018, baja=.018); hoja, pico, pie, abre_cuello, tirilla = .050, .072, .020, 22., 0; hilo = (.62, .42, .18)
    def construir(self, c): d = Prenda.construir(self, c); d["doble"] = False; z1 = self._z(c)[1]; return [d, self.cuello_camisa(c, d)] + self.botones(c, d, self.abierta[1] + .014, c.J["pecho"][2] + .05, z1 + .02, 5, .0075, (.62, .50, .34))
    def marca(self, d, p, L, X, V, N, g):
        from pintura import lin
        hil = lin(self.hilo)
        if p["n"] == "cuello": q = np.minimum(np.minimum(g(p["uv"])[:, 0], 1 - g(p["uv"])[:, 0])*.45, (1 - g(p["uv"])[:, 1])*.12); r = np.clip(pespunte(d, X, X[:, 0] + X[:, 1], q - .006) + pespunte(d, X, X[:, 0] + X[:, 1], q - .011), 0, 1); d["c"] = d["c"]*(1 - .7*r[:, None]) + hil*.7*r[:, None]; return
        c = p["ctx"]; z = c.zona(X); m = np.isin(z, (1, 2, 6)); f = N[:, 1] < -.1; LL = np.linalg.norm(c.J["muneca_L"] - c.J["codo_L"]); l1 = np.linalg.norm(c.J["codo_L"] - c.J["hombro_L"]); t = c.tb(X); tp = self.manga - self.puno/LL; z1 = self._z(c)[1] + self.resorte; ax = np.abs(X[:, 0]); e = c.e; pe = c.J["pecho"][2]; T_ = X[:, 2]; r = 0
        for D, w in (((t - .04)*l1, (ax > .1)*1.), ((t - tp)*LL, m*1.), (T_ - z1, (~m)*1.), (T_ - pe - .055*e, (~m)*1.), (ax - .105*e + .10*(pe + .05 - T_)*.35, (~m)*f*(T_ < pe + .055*e)*(T_ > z1)), (ax - .055*e - .10*(T_ - z1)*.15, (~m)*f*(T_ < pe + .055*e)*(T_ > z1))): self.surco(d, D, w, .0018); r = r + (pespunte(d, X, X[:, 0] + X[:, 1] + X[:, 2], D + .0045) + pespunte(d, X, X[:, 0] + X[:, 1] + X[:, 2], D + .009))*w
        bx, bz = np.abs(ax - .088*e) - .048*e, np.abs(T_ - pe - .030*e) - .024*e - .014*e*(1 - np.abs(ax - .088*e)/(.048*e))*(T_ < pe + .03*e); b = np.maximum(bx, bz); d["h"] = d["h"] + 1.1*(1 - s01(b, -.001, .001))*f*(~m); d["c"] = d["c"]*(1 - .45*raya(b - .002, .003)*f*(~m))[:, None]; r = r + pespunte(d, X, X[:, 0] + X[:, 2], b + .004)*f*(~m); q, k, s = self.orilla_cerca(X); r = r + pespunte(d, X, s, q - .007) + pespunte(d, X, s, q - .030)*f*(~m)*(ax < .1); r = np.clip(r, 0, 1); d["c"] = d["c"]*(1 - .70*r[:, None]) + hil*.70*r[:, None]; d["h"] = d["h"] + .08*r; ga = .30*np.exp(-((t - 1.)/.12)**2)*m*self_ruido(X, .04) + .22*raya(q, .010); d["c"] = d["c"] + (np.minimum(d["c"]*2.2 + .05, .6) - d["c"])*np.clip(ga, 0, 1)[:, None]

class Bata(Abierta, ConCuello, Playera):
    """bata de laboratorio, abierta, con solapas, bolsas y botones; `rota` la deja en tiras"""
    mat, manga, suelta, tela, encoge, cuadros, cierre, tirilla = "lisa", 1.82, .026, "algodon", -.02, 50, .05, 0; largo, abre, abierta, cuello = -.36, .16, (.030, .085), dict(radio=.016, baja=.030); hoja, pico, pie, abre_cuello = .048, .062, .018, 30.; color, sangre = (.90, .90, .89), (); rota, arremangada, tajos = 0., None, ()
    def cortes(self, c):
        L = super().cortes(c)
        if self.rota:                                         # tiras: cortes verticales de largo distinto desde la bastilla
            rg = np.random.default_rng(7); z1 = self._z(c)[1]; K = [(a, rg.uniform(.12, .40)*self.rota, rg.uniform(.010, .028)) for a in np.linspace(-2.7, 2.7, 15) + rg.uniform(-.10, .10, 15)]; ce = c.J["cadera"]
            def tiras(P):
                a = np.arctan2(P[:, 0], -(P[:, 1] - ce[1])); r = np.hypot(P[:, 0], P[:, 1] - ce[1]); q = np.full(len(P), -1.)
                for x, al, w in K: t = (P[:, 2] - z1)/al; q = np.maximum(q, np.where(t < 1, w*(1 - np.clip(t, 0, 1))**.7 - np.abs(np.arctan2(np.sin(a - x), np.cos(a - x)))*r, -1.))
                return np.where(np.isin(c.zona(P), (1, 2, 6)), -1., q)
            L.append(tiras)
        if self.tajos:                                        # rasgones de garra: (ángulo desde el frente, cuánto se ladea, z de arriba, z de abajo, ancho)
            ce = c.J["pecho"]
            def tajos(P):
                a = np.arctan2(P[:, 0], -(P[:, 1] - ce[1])); r = np.hypot(P[:, 0], P[:, 1] - ce[1]); q = np.full(len(P), -1.)
                for i, (a0, da, z0, z1, w) in enumerate(self.tajos):
                    t = (z0 - P[:, 2])/(z0 - z1); m = (t > 0) & (t < 1); u = np.clip(t, 0, 1); x = np.radians(a0 + da*u); an = w*np.sin(np.pi*u**.8)**.7*(1 + .25*np.sin(u*23 + i*2.1) + .18*np.sin(u*41 + i)); q = np.maximum(q, np.where(m, an - np.abs(np.arctan2(np.sin(a - x), np.cos(a - x)))*r, -1.))
                return np.where(np.isin(c.zona(P), (1, 2, 6)), -1., q)
            L.append(tajos)
        return L
    def construir(self, c):
        d = Prenda.construir(self, c); out = [d, self.cuello_camisa(c, d)] + self.solapas(c, d); s = Superficie(d); z1 = self._z(c)[1]; zc = c.J["cad_L"][2]
        for sx in (1, -1):                                  # bolsas de parche
            u, v = np.meshgrid(np.linspace(-.068, .068, 9), np.linspace(-.085, .080, 9), indexing="ij"); Q = np.stack([sx*(.150*c.e + u), zc - .045 + v], -1).reshape(-1, 2)
            if self.rota < .5: P, N, W = s(Q); V, F, W, uv = tapete(P.reshape(9, 9, 3), N.reshape(9, 9, 3), .0028, W=W); out.append(pieza("bolsa", V, F, W, self.mat, P0=V, uv=uv, prenda=self))
        return out + (self.botones(c, d, self.abierta[1] - .0, c.J["pecho"][2] - .10, zc - .02, 3, .0070) if not self.rota else [])
    def solapas(self, c, d, nu=16, nv=6):
        s = Superficie(d); out = []; zt, zb = c.cuello[0][2] - .035, c.J["pecho"][2] - .09; a0, a1 = self.abierta; z1 = self._z(c)[1]
        for sx in (1, -1):
            Q = np.zeros((nu, nv, 2))
            for i, t in enumerate(np.linspace(0, 1, nu)): z = zt + (zb - zt)*t; x0 = np.interp(z, [z1, zt], [a1, a0]) + .003; w = .062*c.e*(1 - t)**.75*(.55 + .45*s01(t, 0, .18)) + .002; Q[i, :, 0] = sx*(x0 + w*np.linspace(0, 1, nv)); Q[i, :, 1] = z + .010*np.linspace(0, 1, nv)*(1 - t)
            P, N, W = s(Q.reshape(-1, 2)); V, F, W, uv = tapete(P.reshape(nu, nv, 3), N.reshape(nu, nv, 3), .0042, W=W); out.append(pieza("solapa", V, F, W, self.mat, P0=V, uv=uv, prenda=self))
        return out
    def marca(self, d, p, L, X, V, N, g):
        if "uv" in p: u = g(p["uv"]); q = np.minimum(u, 1 - u).min(1)*.10; r = pespunte(d, X, X.sum(1), q - .005); d["c"] = d["c"]*(1 - .22*r[:, None]); return
        q, k, s = self.orilla_cerca(X); r = np.clip(pespunte(d, X, s, q - .018) + pespunte(d, X, s, q - .0215), 0, 1); d["c"] = d["c"]*(1 - .22*r[:, None]); d["h"] = d["h"] - .14*r; c = p["ctx"]; self.surco(d, (c.tb(X) - .03)*np.linalg.norm(c.J["codo_L"] - c.J["hombro_L"]), (np.abs(X[:, 0]) > .1)*.7, .0014); self.surco(d, X[:, 1] - c.J["pecho"][1] - .015, (np.abs(N[:, 0]) > .5)*(~np.isin(c.zona(X), (1, 2, 6)))*.7, .0014); self.estampa(d, p, X, N)

class CapuchaPuesta(ConCapucha):
    """la capucha arriba de la cabeza, con la cara a la sombra"""
    dobladillo_ = 4
    cordones = True
    def capucha(self, c, d, nu=56, nv=26):
        """de la costura del cuello sube por atrás, cubre la cabeza y se abre enfrente en óvalo"""
        L = self.lazo_cuello(c, d); Q = d["V"][L]; o, e = c.cc, c.eje_c; ex = np.array([1., 0, 0]); ey = np.array([0, -1., 0]); al = c.alto; cab = np.array([0, c.cc[1] - .012, al - .105*c.e]); th = np.arctan2(Q[:, 0] - o[0], -(Q[:, 1] - o[1])); k = np.argsort(th); tt = np.r_[th[k] - 2*np.pi, th[k], th[k] + 2*np.pi]; f = lambda a: np.stack([np.interp(a, tt, np.tile(Q[k][:, j], 3)) for j in range(3)], -1); u = np.linspace(0, 1, nu); G = np.zeros((nu, nv, 3)); rx, ry, rz = .108*c.e**.5, .150*c.e**.5, .142*c.e**.5; rg = np.random.default_rng(2)
        for i, t in enumerate(u):                             # i recorre el cuello de un lado al otro pasando por la nuca; j va de la costura a la orilla de la cara
            a = np.radians(8 + 344*t); p0 = f(np.array([a]))[0]; s_ = np.sin(a); lado = np.sign(np.pi - a) if abs(a - np.pi) > 1e-6 else 0; w = 1 - abs(a - np.pi)/np.pi   # w = 1 en la nuca
            fi = (1 - w)*np.pi*.5*lado                       # meridiano: 0 = por el centro de atrás hacia arriba, ±90° = por los lados
            pe = []
            for v in np.linspace(0, 1, nv):
                el = np.interp(v, [0, .30, .62, 1], [-62, -5, 48, 118 - 34*(1 - w)**1.2]); r = np.radians(el); y = np.cos(r)*ry; z = np.sin(r)*rz; q = cab + np.array([0, y, z])                     # arco por atrás y por arriba
                lat = np.array([rx*np.sin(fi)*np.cos(max(r, 0)*.55), 0, 0]); q = np.array([lat[0], cab[1] + y*(np.cos(fi)*.92 + .08) - (.052 if v > .2 else 0)*abs(np.sin(fi))*s01(v, .1, 1.), cab[2] + z*(1 - .55*abs(np.sin(fi))**2*(el > 0))]); m = s01(v, 0, .34); pe.append(p0*(1 - m) + q*m)
            G[i] = pe
        V = G.reshape(-1, 3); F = np.array([t for i in range(nu - 1) for j in range(nv - 1) for t in ((i*nv + j, (i + 1)*nv + j, (i + 1)*nv + j + 1), (i*nv + j, (i + 1)*nv + j + 1, i*nv + j + 1))]); n = T.normales(V, F).reshape(nu, nv, 3)[nu//2, nv//2]; F = F if n[1] > 0 else F[:, ::-1]; V = T.alisa(V, F, 6, .5); h = c.V[:, 2] > c.cc[2] + .01; V = T.despega(V, (c.B, c.BF), .020); fi = np.zeros((nu, nv)); fi[:, 0] = 1; fi[:, 1] = .7; fi[0] = fi[-1] = .8; fi[:, -1] = .55; P = T.cae(V, F, [(c.B, c.BF), (d["V"], d["F"])], "gruesa", fi.ravel(), -.015, 18); P = T.alisa(P, F, 3, .4); W = np.zeros((len(P), 15)); b = s01(P[:, 2], c.cc[2] - .01, c.cc[2] + .09); W[:, 2] = b*.9; W[:, 1] = 1 - W[:, 2]; uv = np.stack(np.meshgrid(np.linspace(0, 1, nu), np.linspace(0, 1, nv), indexing="ij"), -1).reshape(-1, 2); P, F, W, uv, Q0, hem = gemela(P, F, W, uv, P0=V, vivo=.0031); return pieza("capucha", P, F, W, self.mat, P0=Q0, uv=uv, hem=hem, prenda=self)


class Cascaron:
    """envoltura pegada a la piel (vendas, guantes, calcetas): toma un pedazo del cuerpo y lo engrosa"""
    zonas, mat, color, grueso, vueltas, grupo = (1,), "venda", (.90, .87, .79), .0028, 9, "ropa"; cond = None; n = "venda"
    def __init__(self, **kw):
        for k, v in kw.items(): setattr(self, k, v)
    def construir(self, c):
        F = T.tris(c.BF); m = self.cond(c, c.B); f = F[m[F].all(1)]; V, f, W = T.compacta(c.B, f, c.BW); N = T.normales(V, f); V = T.alisa(V + N*self.grueso, f, 2, .4); L = T.orillas(f); n = len(V); VV, FF, WW = [V], [f], [W]
        for l in L: b = V[l] - N[l]*(self.grueso + .0015); i = np.arange(len(l)); j = (i + 1) % len(l); e = {(int(x), int(y)) for x, y in np.concatenate([f[:, [0, 1]], f[:, [1, 2]], f[:, [2, 0]]]).tolist()}; dr = (int(l[0]), int(l[1])) in e; q = np.stack([l[i], n + i, n + j, l[j]], 1) if dr else np.stack([l[i], l[j], n + j, n + i], 1); FF += [q[:, [0, 1, 2]], q[:, [0, 2, 3]]]; VV.append(b); WW.append(W[l]); n += len(l)
        V, F, W = np.vstack(VV), np.vstack(FF), np.vstack(WW); t = c.tb(V) if self.zonas[0] in (1, 2) else c.tp(V); an = np.arctan2(V[:, 1], V[:, 0]*0 + V[:, 2]); u = t*self.vueltas; return pieza(self.n, V, F, W, self.mat, P0=V, loc=np.stack([u + .12*np.sin(an*2), an], 1), color=self.color, prenda=self)
def tramo_brazo(l, t0, t1):
    """parte de un brazo o mano: 1 = codo, 2 = muñeca, 2.5 ≈ nudillos"""
    s = 1 if l == "L" else -1; return lambda c, P: (P[:, 0]*s > .05) & np.isin(c.zona(P), (1, 2, 6)) & (c.tb(P) > t0) & (c.tb(P) < t1)
def tramo_pierna(l, t0, t1): s = 1 if l == "L" else -1; return lambda c, P: (P[:, 0]*s > 0) & np.isin(c.zona(P), (3, 4, 7)) & (c.tp(P) > t0) & (c.tp(P) < t1)
