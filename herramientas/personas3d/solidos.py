"""Piezas duras para armas y accesorios: cajas con canto, tornos, tubos y perfiles. Cada pieza es un dict listo para pintar (mat y color dicen de qué es)."""
import math
import numpy as np, bpy, bmesh
from mathutils import Matrix, Vector
from prendas import tubo, tapete
import tela as T

def pz(n, V, F, mat, hueso=None, **k): V = np.asarray(V, float); return dict(dict(n=n, V=V, F=np.asarray(F, int), P0=V.copy(), mat=mat, hueso=hueso, orilla=np.zeros(len(V)), estorba=False, esc=1.), **k)
def _de_bm(b):
    bmesh.ops.triangulate(b, faces=b.faces); b.verts.ensure_lookup_table(); V = np.array([v.co[:] for v in b.verts]); F = np.array([[v.index for v in f.verts] for f in b.faces]); b.free(); return V, F
def M4(x=0, y=0, z=0, ax=0, ay=0, az=0): return Matrix.Translation((x, y, z)) @ Matrix.Rotation(math.radians(az), 4, "Z") @ Matrix.Rotation(math.radians(ay), 4, "Y") @ Matrix.Rotation(math.radians(ax), 4, "X")
def mueve(p, M):
    """la misma pieza (o lista) en otro lugar; P0 se queda como estaba, para que la textura no cambie"""
    if isinstance(p, list): return [mueve(q, M) for q in p]
    A = np.array(M); q = dict(p); q["V"] = p["V"] @ A[:3, :3].T + A[:3, 3]
    if np.linalg.det(A[:3, :3]) < 0: q["F"] = p["F"][:, ::-1]
    return q

def caja(d, bisel=.002, seg=2, c=(0, 0, 0)):
    b = bmesh.new(); bmesh.ops.create_cube(b, size=1.); bmesh.ops.scale(b, vec=Vector(d), verts=b.verts)
    if bisel: bmesh.ops.bevel(b, geom=list(b.edges), offset=min(bisel, min(d)*.45), segments=seg, affect="EDGES", profile=.5)
    V, F = _de_bm(b); return V + np.array(c), F
def torno(perfil, n=24, cierra=True):
    """perfil = [(r, z)…] de abajo a arriba, alrededor de Z. Un radio repetido en la misma z deja canto vivo"""
    P = np.array(perfil, float); a = np.arange(n)*2*np.pi/n; V = np.stack([P[:, None, 0]*np.cos(a), P[:, None, 0]*np.sin(a), np.broadcast_to(P[:, None, 1], (len(P), n))], -1).reshape(-1, 3); F = []
    for i in range(len(P) - 1):
        for j in range(n): k = (j + 1) % n; A, B = i*n, (i + 1)*n; F += [(A + j, A + k, B + k), (A + j, B + k, B + j)]
    if cierra:
        for i, s in ((0, -1), (len(P) - 1, 1)):
            if P[i, 0] > 1e-6: c = len(V); V = np.vstack([V, [[0, 0, P[i, 1]]]]); F += [((c, i*n + (j + 1) % n, i*n + j) if s < 0 else (c, i*n + j, i*n + (j + 1) % n)) for j in range(n)]
    return V, np.array(F)
def cil(a, b, r, r2=None, n=16, bisel=.0008):
    """cilindro de a a b con el canto apenas matado"""
    a, b = np.asarray(a, float), np.asarray(b, float); r2 = r if r2 is None else r2; L = np.linalg.norm(b - a); e = min(bisel, L*.3, r*.5); V, F = torno([(r - e, 0), (r, e), (r2, L - e), (r2 - e, L)], n); R = np.array(Vector((0, 0, 1)).rotation_difference(Vector((b - a)/L)).to_matrix()); return V @ R.T + a, F
def perfil(P, z0, z1, bisel=.0015):
    """contorno 2D (x, y) con grueso de z0 a z1 y canto matado"""
    b = bmesh.new(); vs = [b.verts.new((x, y, z0)) for x, y in P]; f = b.faces.new(vs); r = bmesh.ops.extrude_face_region(b, geom=[f]); bmesh.ops.translate(b, vec=(0, 0, z1 - z0), verts=[v for v in r["geom"] if isinstance(v, bmesh.types.BMVert)]); bmesh.ops.recalc_face_normals(b, faces=b.faces)
    if bisel: E = [e for e in b.edges if len(e.link_faces) == 2 and e.calc_face_angle(0) > .6]; bmesh.ops.bevel(b, geom=E, offset=bisel, segments=1, affect="EDGES", profile=.5)
    return _de_bm(b)
def esfera(c, r, esc=(1, 1, 1), n=16): b = bmesh.new(); bmesh.ops.create_uvsphere(b, u_segments=n, v_segments=max(6, n//2), radius=r); V, F = _de_bm(b); return V*np.array(esc) + np.array(c), F
def aro(R, r, n=28, m=8, eje="z", arco=(0, 2*math.pi), esc=(1, 1)):
    """argolla (o un pedazo de ella)"""
    ce = abs(arco[1] - arco[0] - 2*math.pi) < 1e-6; a = np.linspace(arco[0], arco[1], n, endpoint=not ce); P = np.stack([R*np.cos(a)*esc[0], R*np.sin(a)*esc[1], a*0], 1); P = P if eje == "z" else P[:, [2, 0, 1]] if eje == "x" else P[:, [1, 2, 0]]
    if ce:
        t = np.roll(P, -1, 0) - np.roll(P, 1, 0); t /= np.linalg.norm(t, axis=1, keepdims=True); k = np.array([0, 0, 1.] if eje == "z" else [1., 0, 0] if eje == "x" else [0, 1., 0]); u = np.cross(t, k); b = np.arange(m)*2*np.pi/m; V = (P[:, None] + r*(np.cos(b)[None, :, None]*u[:, None] + np.sin(b)[None, :, None]*k)).reshape(-1, 3); F = [q for i in range(n) for j in range(m) for A, B, C, D in [(i*m + j, i*m + (j + 1) % m, ((i + 1) % n)*m + (j + 1) % m, ((i + 1) % n)*m + j)] for q in ((A, B, C), (A, C, D))]; F = np.array(F); V_, n_ = V, T.normales(V, F); F = F if ((V - np.repeat(P, m, 0))*n_).sum() > 0 else F[:, ::-1]; return V, F
    V, F, _ = tubo(P, r, m); return V, F
def une(*L):
    V, F, k = [], [], 0
    for v, f in L: V.append(v); F.append(np.asarray(f) + k); k += len(v)
    return np.vstack(V), np.vstack(F)
def vivo(V, F, ang=35):
    """separa los vértices en los cantos vivos, para que se vean filosos y no redondeados"""
    n = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]]); n /= np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-12); de = [[] for _ in V]
    for i, f in enumerate(F.tolist()):
        for k in range(3): de[f[k]].append((i, k))
    V2, F2 = [], F.copy(); co = math.cos(math.radians(ang))
    for v, L in enumerate(de):
        g = []
        for i, k in L:
            for q in g:
                if n[i] @ q[0] > co*np.linalg.norm(q[0]): q[0] = q[0] + n[i]; q[1].append((i, k)); break
            else: g.append([n[i].copy(), [(i, k)]])
        for _, L2 in g:
            V2.append(V[v]); 
            for i, k in L2: F2[i, k] = len(V2) - 1
    return np.array(V2), F2
