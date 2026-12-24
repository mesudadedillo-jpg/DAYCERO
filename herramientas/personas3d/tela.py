"""Ropa de tela: la prenda nace alrededor del cuerpo como un campo de distancia, se recorta (cuello, mangas, bastilla) y se deja caer
con la simulación de tela de Blender, así las arrugas salen donde de verdad salen. Unidades: metros; Blender: Z arriba, mira a -Y."""
import math
import numpy as np, bpy
from scipy import ndimage as ndi
from skimage.measure import marching_cubes
from mathutils import Vector
from mathutils.bvhtree import BVHTree

def s01(x, a=0., b=1.): t = np.clip((x - a)/(b - a), 0, 1); return t*t*(3 - 2*t)

def tris(F): return np.array([t for f in F for t in ([(f[0], f[1], f[2])] + ([(f[0], f[2], f[3])] if len(f) == 4 else []))], int)


class Campo:
    """distancia con signo a un cuerpo cerrado, en una rejilla pareja (negativo = adentro)"""
    def __init__(self, V, F, h=.006, margen=.09, caja=None):
        T = tris(F); lo, hi = (V.min(0) - margen, V.max(0) + margen) if caja is None else map(np.asarray, caja); self.h = h; self.o = lo; self.n = np.ceil((hi - lo)/h).astype(int) + 1; oc = np.zeros(self.n, bool); G = (V - self.o)/h + (1e-4, 1.7e-4, 0); cr = {}
        for t in G[T]:
            x0, y0 = np.maximum(np.ceil(t[:, :2].min(0)).astype(int), 0); x1, y1 = np.minimum(np.floor(t[:, :2].max(0)).astype(int), self.n[:2] - 1)
            if x1 < x0 or y1 < y0: continue
            X, Y = np.meshgrid(np.arange(x0, x1 + 1), np.arange(y0, y1 + 1), indexing="ij"); a, b, c = t; den = (b[0] - a[0])*(c[1] - a[1]) - (b[1] - a[1])*(c[0] - a[0])
            if abs(den) < 1e-9: continue
            u = ((X - a[0])*(c[1] - a[1]) - (Y - a[1])*(c[0] - a[0]))/den; v = ((b[0] - a[0])*(Y - a[1]) - (b[1] - a[1])*(X - a[0]))/den; q = (u >= 0) & (v >= 0) & (u + v <= 1); z = np.ceil(a[2] + u*(b[2] - a[2]) + v*(c[2] - a[2])).astype(int)
            m = z[q] < self.n[2]; np.logical_xor.at(oc, (X[q][m], Y[q][m], np.maximum(z[q][m], 0)), True)
        self.dentro = np.logical_xor.accumulate(oc, axis=2); self.S = self.dist(self.dentro)

    def dist(self, A, suave=.8): d = (ndi.distance_transform_edt(~A) - ndi.distance_transform_edt(A))*self.h; return ndi.gaussian_filter(d, suave) if suave else d
    def ejes(self): return [self.o[k] + self.h*np.arange(self.n[k]) for k in range(3)]
    def puntos(self): return np.stack(np.meshgrid(*self.ejes(), indexing="ij"), -1)
    def en(self, P, S=None): return ndi.map_coordinates(self.S if S is None else S, ((P - self.o)/self.h).T, order=1, mode="nearest")


def pareja(V, F, lado):
    """malla de triángulos parejos con aristas de más o menos `lado` metros"""
    import pyacvd, pyvista as pv
    A = np.linalg.norm(np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]]), axis=1).sum()/2; m = pv.PolyData(V, np.column_stack([np.full(len(F), 3), F])); c = pyacvd.Clustering(m); n = int(A/(lado*lado*.866)); c.cluster(n); r = c.create_mesh(); return np.array(r.points, float), np.array(r.faces).reshape(-1, 4)[:, 1:]


def recorta(V, F, cortes, lado):
    """quita lo que queda del otro lado de cada corte: d(V) > 0 se va. Los vértices cercanos se pegan al corte para que la orilla quede limpia"""
    V = V.copy(); viva = np.ones(len(V), bool)
    for d in cortes:
        x = d(V); g = np.stack([(d(V + e) - d(V - e))/2e-3 for e in np.eye(3)*1e-3], 1); g2 = np.maximum((g*g).sum(1), 1e-9); c = np.abs(x) < .55*lado*np.sqrt(g2); V[c] -= (g*(x/g2)[:, None])[c]; x[c] = 0; viva &= x <= 1e-9
    V, F = compacta(V, F[viva[F].all(1)]); V, F = mayor(V, F)
    # la orilla que quedó como sierra se lleva al corte y se empareja
    L = [l for l in orillas(F) if len(l) > 5]; prop = []
    for l in L: X = np.stack([np.abs(d(V[l])) for d in cortes]); prop.append(cortes[int(np.median(X, 1).argmin())])
    for v in range(4):
        for l, d in zip(L, prop):
            P = V[l]; P = .5*P + .25*(np.roll(P, 1, 0) + np.roll(P, -1, 0)) if v else P
            for _ in range(3): x = d(P); g = np.stack([(d(P + e) - d(P - e))/2e-3 for e in np.eye(3)*1e-3], 1); g2 = np.maximum((g*g).sum(1), 1e-9); m = (np.abs(x) < 2.2*lado*np.sqrt(g2))[:, None]; P = P - np.where(m, g*(x/g2)[:, None], 0)
            V[l] = P
    ori = np.zeros(len(V), bool); ori[np.concatenate(L)] = True; return alisa(V, F, 3, .5, ori), F

def compacta(V, F, *A):
    us = np.unique(F); inv = np.full(len(V), -1); inv[us] = np.arange(len(us)); return (V[us], inv[F]) + tuple(a[us] for a in A)

def mayor(V, F):
    """se queda con la pieza suelta más grande"""
    from scipy.sparse import coo_matrix
    from scipy.sparse.csgraph import connected_components
    e = np.concatenate([F[:, [0, 1]], F[:, [1, 2]]]); _, l = connected_components(coo_matrix((np.ones(len(e)), (e[:, 0], e[:, 1])), shape=(len(V),)*2), directed=False); k = np.bincount(l[F[:, 0]]).argmax(); return compacta(V, F[l[F[:, 0]] == k])

def orillas(F):
    """lazos de la orilla: lista de arreglos de vértices en orden"""
    e = np.concatenate([F[:, [0, 1]], F[:, [1, 2]], F[:, [2, 0]]]); s = {(a, b) for a, b in e.tolist()}; sig = {a: b for a, b in s if (b, a) not in s}; out = []
    while sig:
        a, b = next(iter(sig.items())); L = [a]; del sig[a]
        while b != L[0] and b in sig: L.append(b); b, x = sig.pop(b), b
        out.append(np.array(L))
    return sorted(out, key=lambda l: -len(l))

def vecinos(F, n):
    from scipy.sparse import coo_matrix
    e = np.concatenate([F[:, [0, 1]], F[:, [1, 2]], F[:, [2, 0]]]); A = coo_matrix((np.ones(len(e)), (e[:, 0], e[:, 1])), shape=(n, n)).tocsr(); A = ((A + A.T) > 0).astype(float); return A

def alisa(V, F, vueltas=5, lam=.5, fijo=None, mu=None):
    A = vecinos(F, len(V)); g = np.maximum(np.asarray(A.sum(1)).ravel(), 1)[:, None]; V = V.copy(); w = 1. if fijo is None else (~fijo)[:, None].astype(float)
    for _ in range(vueltas):
        for k in ((lam,) if mu is None else (lam, mu)): V += w*k*(A @ V/g - V)
    return V

def normales(V, F):
    n = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]]); N = np.zeros_like(V)
    for k in range(3): np.add.at(N, F[:, k], n)
    return N/np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-12)


# --------------------------------------------------------------------------- simulación
TELAS = dict(algodon=dict(mass=.12, tension_stiffness=12, compression_stiffness=12, shear_stiffness=6, bending_stiffness=.08), felpa=dict(mass=.30, tension_stiffness=18, compression_stiffness=18, shear_stiffness=8, bending_stiffness=.9),
             mezclilla=dict(mass=.40, tension_stiffness=35, compression_stiffness=35, shear_stiffness=20, bending_stiffness=2.2), deportiva=dict(mass=.16, tension_stiffness=14, compression_stiffness=14, shear_stiffness=6, bending_stiffness=.15),
             bata=dict(mass=.18, tension_stiffness=20, compression_stiffness=20, shear_stiffness=12, bending_stiffness=.35), gruesa=dict(mass=.45, tension_stiffness=30, compression_stiffness=30, shear_stiffness=15, bending_stiffness=4.))

def cae(V, F, estorbos, tela="algodon", fijos=None, encoge=0., cuadros=45, friccion=12., gravedad=1., propia=True, calidad=6, grosor=.004, empuja=None):
    """deja caer la tela sobre los estorbos [(V, F)]. fijos = peso 0..1 de cada vértice que se queda en su lugar; encoge < 0 = tela de más (más arrugas)"""
    sc = bpy.context.scene; obs = []
    def malla(n, V, F): me = bpy.data.meshes.new(n); me.from_pydata(np.asarray(V).tolist(), [], [list(map(int, f)) for f in F]); o = bpy.data.objects.new(n, me); sc.collection.objects.link(o); obs.append(o); return o
    for v, f in estorbos: o = malla("estorbo", v, f); o.modifiers.new("c", "COLLISION"); c = o.collision; c.thickness_outer = grosor; c.thickness_inner = .02; c.cloth_friction = friccion; c.damping = .6
    o = malla("tela", V, F); m = o.modifiers.new("t", "CLOTH"); s = m.settings; s.quality = calidad; s.time_scale = 1.; s.air_damping = 2.
    for k, x in TELAS[tela].items(): setattr(s, k, x)
    s.tension_damping = s.compression_damping = 8; s.shear_damping = 6; s.bending_damping = .8; s.effector_weights.gravity = gravedad; s.shrink_min = encoge
    if fijos is not None:
        g = o.vertex_groups.new(name="f")
        for i in np.nonzero(fijos > .01)[0]: g.add([int(i)], float(fijos[i]), "REPLACE")
        s.vertex_group_mass = "f"; s.pin_stiffness = 1.
    c = m.collision_settings; c.use_collision = True; c.distance_min = grosor; c.collision_quality = 3; c.friction = friccion; c.use_self_collision = propia; c.self_distance_min = .003; c.self_friction = 5.; m.point_cache.frame_start = 1; m.point_cache.frame_end = cuadros
    for i in range(1, cuadros + 1): sc.frame_set(i)
    d = o.evaluated_get(bpy.context.evaluated_depsgraph_get()); P = np.empty(len(V)*3); d.data.vertices.foreach_get("co", P); P = P.reshape(-1, 3); sc.frame_set(1)
    for x in obs: me = x.data; bpy.data.objects.remove(x); bpy.data.meshes.remove(me)
    return desengancha(np.asarray(V, float), P, np.asarray(F, int))

def estirones(V0, V, F):
    """cuánto se estiró cada arista (1 = nada)"""
    e = np.unique(np.sort(np.concatenate([F[:, [0, 1]], F[:, [1, 2]], F[:, [2, 0]]]), 1), axis=0); l0 = np.linalg.norm(V0[e[:, 0]] - V0[e[:, 1]], axis=1); return e, np.linalg.norm(V[e[:, 0]] - V[e[:, 1]], axis=1)/np.maximum(l0, .0015)

def desengancha(V0, V, F, tope=2.1, anillos=3):
    """a veces un punto de la tela se atora y jala todo a su alrededor (un pellizco): ese pedazo se vuelve a tender, llevado por la tela sana que lo rodea"""
    from scipy.sparse import diags
    from scipy.sparse.linalg import spsolve
    V = V.copy(); A = vecinos(F, len(V))
    for vuelta in range(3):
        e, r = estirones(V0, V, F); m = np.zeros(len(V)); m[e[r > tope].ravel()] = 1
        if not m.any(): break
        for _ in range(anillos + vuelta*2): m = np.maximum(m, (np.asarray(A @ m).ravel() > 0)*1.)
        b = np.nonzero(m > 0)[0]; s = np.nonzero(m == 0)[0]
        if len(s) < len(V)*.3: break                         # no es un pellizco: la prenda entera se estiró
        L = diags(np.asarray(A.sum(1)).ravel() + 1e-6) - A; D = V - V0; L = L.tocsr(); X = spsolve(L[b][:, b].tocsc(), -(L[b][:, s] @ D[s])); V[b] = V0[b] + (X if X.ndim == 2 else X[:, None])
    return V

def despega(V, estorbo, d):
    """empuja hacia afuera los vértices que quedaron a menos de d del estorbo"""
    A = BVHTree.FromPolygons([Vector(v) for v in estorbo[0]], [list(map(int, f)) for f in estorbo[1]]); V = V.copy()
    for i, v in enumerate(V):
        c, n, _, q = A.find_nearest(Vector(v), .06)
        if c is None: continue
        x = (Vector(v) - c).dot(n)
        if x < d and q > 1e-5 and abs(x) < .6*q and x < 0: continue      # ya pasó de la orilla del estorbo (la pretina, por ejemplo): si se jalara hacia ella quedaría un pellizco
        if x < d: V[i] = np.array(c + n*d) if x < 0 or q > 1e-6 and abs(x) >= .5*q else V[i] + np.array(n)*(d - x)
    return V
