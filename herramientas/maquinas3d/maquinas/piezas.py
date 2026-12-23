"""Piezas mecánicas paramétricas (milímetros).
Cada función regresa una Malla cerrada; las clases Aranoide y CamionBlindado solo las acomodan."""
import bpy  # primero bpy: trae mathutils
import numpy as np
from mathutils import Vector
from mathutils.geometry import delaunay_2d_cdt


class Calidad:
    """Un solo lugar para bajar o subir el detalle."""
    lados = 48        # lados de un círculo grande
    codo = 6          # tramos de cada curva de tubo
    esquina = 1.      # tramos de las esquinas redondeadas (1 = todos)
    onda = 4          # tramos de cada onda de hule
    perno = 12        # lados de un tornillo
    menudo = True     # tornillos, ranuras y muescas
    fino = True       # escalones de uno o dos milímetros
    bisel = True

    NIVELES = dict(alta=dict(lados=48, codo=6, esquina=1., onda=4, perno=12, menudo=True, bisel=True, fino=True), web=dict(lados=24, codo=3, esquina=.5, onda=2, perno=6, menudo=True, bisel=True, fino=False), roblox=dict(lados=14, codo=2, esquina=.25, onda=2, perno=5, menudo=False, bisel=False, fino=False))

    @classmethod
    def usa(cls, nivel):
        """Calidad.usa('alta' | 'web' | 'roblox')"""
        for k, v in cls.NIVELES[nivel].items(): setattr(cls, k, v)

    @classmethod
    def circulo(cls, r):
        """lados según el radio, para que todas las curvas se vean igual de lisas"""
        n = cls.lados * (np.clip(r / 100., .06, 1.4)) ** .5
        return max(8 if cls.menudo else 6, int(round(n / 2)) * 2)


# ------------------------------------------------------------------ matrices
def T(x=0, y=0, z=0):
    M = np.eye(4); M[:3, 3] = x, y, z; return M

def Rot(eje, grados):
    a = np.radians(grados); c, s = np.cos(a), np.sin(a); M = np.eye(4); i, j = {'x': (1, 2), 'y': (2, 0), 'z': (0, 1)}[eje]
    M[i, i] = c; M[j, j] = c; M[i, j] = -s; M[j, i] = s; return M

def marco(o, ex, ey, ez=None):
    ex, ey = np.array(ex, float), np.array(ey, float); ez = np.cross(ex, ey) if ez is None else np.array(ez, float)
    M = np.eye(4); M[:3, 0], M[:3, 1], M[:3, 2], M[:3, 3] = ex, ey, ez, o; return M

def hacia(a, b, arriba=(0, 0, 1)):
    """marco con origen en a y eje Z apuntando a b"""
    a, b = np.array(a, float), np.array(b, float); z = b - a; z /= np.linalg.norm(z); u = np.array(arriba, float)
    if abs(z @ u) > .98: u = np.array([1., 0, 0])
    x = np.cross(u, z); x /= np.linalg.norm(x); return marco(a, x, np.cross(z, x), z)

ZX = marco((0, 0, 0), (0, 1, 0), (0, 0, 1))      # lleva el eje Z del torno al eje X
ZY = marco((0, 0, 0), (0, 0, 1), (1, 0, 0))      # lleva el eje Z del torno al eje Y


# ------------------------------------------------------------------ malla
class Malla:
    """Junta de piezas: vértices, caras, material por cara."""
    def __init__(self):
        self.V, self.F, self.mat, self.n = [], [], [], 0

    def mete(self, V, F, mat='acero', suelda=False):
        V = np.asarray(V, float).reshape(-1, 3); k = self.n; mat = list(mat) if isinstance(mat, (list, tuple)) else [mat] * len(F)
        if suelda:                                      # junta puntos encimados y tira las caras que se quedan sin área
            _, uno, inv = np.unique(np.round(V, 4), axis=0, return_index=True, return_inverse=True); V = V[uno]; inv = inv.ravel(); F2, m2 = [], []
            for f, m in zip(F, mat):
                g = [int(inv[i]) for i in f]; g = [a for i, a in enumerate(g) if a != g[i - 1]]
                if len(set(g)) > 2: F2.append(tuple(g)); m2.append(m)
            F, mat = F2, m2
        self.V.append(V); self.F += [tuple(int(i) + k for i in f) for f in F]; self.mat += mat; self.n += len(V); return self

    def pon(self, otra, *Ms):
        """agrega otra malla movida por las matrices dadas (de izquierda a derecha); si alguna refleja, voltea las caras"""
        M = np.eye(4)
        for m in Ms: M = M @ m
        V = otra.verts() @ M[:3, :3].T + M[:3, 3]; F = otra.F if np.linalg.det(M[:3, :3]) > 0 else [f[::-1] for f in otra.F]
        return self.mete(V, F, otra.mat)

    def verts(self): return np.vstack(self.V) if self.V else np.zeros((0, 3))
    def movida(self, *Ms): return Malla().pon(self, *Ms)
    def espejo(self, eje=1): M = np.eye(4); M[eje, eje] = -1; return self.movida(M)
    def con_espejo(self, eje=1): return Malla().pon(self).pon(self.espejo(eje))
    def pinta(self, mat): self.mat = [mat] * len(self.F); return self
    def etiqueta(self, capa):
        """apunta en cada cara a qué capa de la pintura pertenece: material@capa"""
        self.mat = [m if '@' in m else f'vidrio@vidrio_{capa}' if m == 'vidrio' else f'{m}@{capa}' for m in self.mat]; return self
    def triangulos(self): return sum(len(f) - 2 for f in self.F)

    def sueltas(self):
        """número de pieza suelta de cada cara, y el centro de cada pieza"""
        from scipy.sparse import coo_matrix
        from scipy.sparse.csgraph import connected_components
        a = np.array([f[0] for f in self.F for _ in f[1:]]); b = np.array([i for f in self.F for i in f[1:]]); _, l = connected_components(coo_matrix((np.ones(len(a)), (a, b)), shape=(self.n, self.n)), directed=False); V = self.verts(); cu = np.bincount(l); return l[[f[0] for f in self.F]], np.stack([np.bincount(l, V[:, k]) / cu for k in range(3)], 1)

    def filtra(self, si):
        """se queda con las piezas sueltas cuyo centro cumpla si(x, y, z)"""
        q, C = self.sueltas(); ok = np.array([bool(si(*c)) for c in C]); V = self.verts(); F = [f for f, k in zip(self.F, q) if ok[k]]; m = [m for m, k in zip(self.mat, q) if ok[k]]
        if not F: return Malla()
        us = np.unique(np.concatenate([np.array(f) for f in F])); inv = np.full(len(V), -1); inv[us] = np.arange(len(us)); return Malla().mete(V[us], [tuple(int(inv[i]) for i in f) for f in F], m)

    def orienta(self):
        """voltea las piezas sueltas que hayan quedado al revés (volumen negativo); regresa cuántas eran"""
        from scipy.sparse import coo_matrix
        from scipy.sparse.csgraph import connected_components
        a = np.array([f[0] for f in self.F for _ in f[1:]]); b = np.array([i for f in self.F for i in f[1:]]); _, l = connected_components(coo_matrix((np.ones(len(a)), (a, b)), shape=(self.n, self.n)), directed=False); V = self.verts(); vol = np.zeros(l.max() + 1); cen = np.zeros((l.max() + 1, 3)); cu = np.bincount(l)
        for k in range(3): cen[:, k] = np.bincount(l, V[:, k]) / cu
        for f in self.F:
            c = l[f[0]]; p = V[list(f)] - cen[c]
            for j in range(1, len(f) - 1): vol[c] += p[0] @ np.cross(p[j], p[j + 1])
        mal = vol < -1e-3; self.F = [f[::-1] if mal[l[f[0]]] else f for f in self.F]; return [tuple(cen[i].round(0)) for i in np.where(mal)[0]]


# ------------------------------------------------------------------ contornos 2D (sentido antihorario)
def area2(c): x, y = np.asarray(c, float).T; return .5 * np.sum(x * np.roll(y, -1) - np.roll(x, -1) * y)
def anti(c): c = np.asarray(c, float); return c if area2(c) > 0 else c[::-1]

def limpia(c, tol=.6):
    """quita puntos repetidos o casi encimados"""
    c = np.asarray(c, float); k = [0]
    for i in range(1, len(c)):
        if np.linalg.norm(c[i] - c[k[-1]]) > tol: k.append(i)
    if len(k) > 3 and np.linalg.norm(c[k[-1]] - c[k[0]]) <= tol: k.pop()
    return c[k]

def desfase(c, d):
    """mete el contorno d milímetros (negativo = lo saca), conservando el número de puntos.
    Si una esquina redonda es más chica que d, sus puntos se juntan en el cruce de los lados vecinos."""
    c = np.asarray(c, float); n = len(c); d = float(d)
    if d == 0: return c.copy()
    e = np.roll(c, -1, 0) - c; L = np.linalg.norm(e, axis=1); L[L == 0] = 1; u = e / L[:, None]; nor = np.stack([u[:, 1], -u[:, 0]], 1); q = c - nor * d      # cada lado, corrido
    def cruce(a, b):
        den = u[a][0] * u[b][1] - u[a][1] * u[b][0]
        if abs(den) < 1e-6: return .5 * (q[a] + u[a] * L[a] + q[b])
        w = q[b] - q[a]; return q[a] + u[a] * ((w[0] * u[b][1] - w[1] * u[b][0]) / den)
    vivo = np.ones(n, bool)
    for _ in range(n):
        k = np.where(vivo)[0]
        if len(k) < 3: return c
        P = np.array([cruce(k[i - 1], k[i]) for i in range(len(k))]); largo = np.sum((np.roll(P, -1, 0) - P) * u[k], 1)      # P[i] = principio del lado k[i]
        malos = largo < -1e-9
        if not malos.any(): break
        vivo[k[np.argmin(np.where(malos, largo / np.maximum(L[k], 1e-9), 0))]] = False
    out = np.zeros((n, 2)); m = len(k)
    for i in range(m):
        a, b = k[i - 1], k[i]; t = (a + 1) % n
        while True:
            out[t] = P[i]
            if t == b: break
            t = (t + 1) % n
    return out

def redondo(P, r=0, seg=4):
    """polígono con esquinas redondeadas; cada punto es (x, y) o (x, y, radio)"""
    P = [tuple(p) for p in P]; out = []; n = len(P)
    for i, p in enumerate(P):
        q = np.array(p[:2], float); ri = p[2] if len(p) > 2 else r
        a = np.array(P[i - 1][:2], float) - q; b = np.array(P[(i + 1) % n][:2], float) - q; la, lb = np.linalg.norm(a), np.linalg.norm(b); a /= la; b /= lb
        co = np.clip(a @ b, -1, 1); ang = np.arccos(co)
        if ri <= 0 or ang > np.pi - .02: out.append(q); continue
        t = min(ri / np.tan(ang / 2), la * .49, lb * .49); rr = t * np.tan(ang / 2); c = q + (a + b) / np.linalg.norm(a + b) * (rr / np.sin(ang / 2)); u = q + a * t - c; v = q + b * t - c; w = np.arctan2(u[0] * v[1] - u[1] * v[0], u @ v)
        k = max(1, int(np.ceil(seg * Calidad.esquina * abs(w) / (np.pi / 2) - .01)))
        for j in range(k + 1): s = w * j / k; out.append(c + np.array([np.cos(s) * u[0] - np.sin(s) * u[1], np.sin(s) * u[0] + np.cos(s) * u[1]]))
    return anti(np.array(out))

def rect(x0, x1, y0, y1, r=0, seg=4): return redondo([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], r, seg)
def disco(r, n=None, cx=0, cy=0, fase=0): n = n or Calidad.circulo(r); a = np.arange(n) * 2 * np.pi / n + fase; return np.stack([cx + r * np.cos(a), cy + r * np.sin(a)], 1)

def casco(circulos, n=64):
    """contorno que abraza varios círculos (x, y, r)"""
    n = max(8, int(n * (.3 + .7 * Calidad.esquina) / 4) * 4); pts = np.vstack([disco(r, n, x, y) for x, y, r in circulos]); pts = pts[np.lexsort((pts[:, 1], pts[:, 0]))]
    def media(P):
        h = []
        for p in P:
            while len(h) > 1 and _cruz(h[-1] - h[-2], p - h[-2]) <= 1e-9: h.pop()
            h.append(p)
        return h[:-1]
    return np.array(media(pts) + media(pts[::-1]))

def engrane(r1, r0, muescas=8, ancho=.32, fase=0., n=64):
    """círculo con muescas cuadradas (la corona de las tapas); ancho = fracción de cada paso que ocupa la muesca"""
    out = []; paso = 2 * np.pi / muescas; k = max(2, n // muescas) if Calidad.fino else 3
    for i in range(muescas):
        a0 = fase + i * paso; a1 = a0 + paso * (1 - ancho); out += [(r1 * np.cos(a), r1 * np.sin(a)) for a in np.linspace(a0, a1, k)]
        out += [(r0 * np.cos(a), r0 * np.sin(a)) for a in (a1, a0 + paso)]
    return anti(np.array(out))


# ------------------------------------------------------------------ sólidos
def _cruz(a, b): return a[..., 0] * b[..., 1] - a[..., 1] * b[..., 0]

def dentro(P, c):
    """¿los puntos P están dentro del contorno c?"""
    P = np.atleast_2d(P); a, b = c, np.roll(c, -1, 0); y = P[:, 1:2]; x = P[:, 0:1]; s = (a[:, 1] > y) != (b[:, 1] > y)
    with np.errstate(divide='ignore', invalid='ignore'): xi = (b[:, 0] - a[:, 0]) * (y - a[:, 1]) / (b[:, 1] - a[:, 1]) + a[:, 0]
    return (s & (x < xi)).sum(1) % 2 == 1

def tapa(ext, hoyos=()):
    """triángulos de una tapa plana con hoyos; índices corridos sobre [ext, *hoyos]"""
    if not len(hoyos):
        # polígono convexo o casi: una sola cara
        e = np.roll(ext, -1, 0) - ext
        if np.all(_cruz(np.roll(e, 1, 0), e) > -1e-6): return [tuple(range(len(ext)))]
    lazos = [np.asarray(ext)] + [np.asarray(h) for h in hoyos]; pts = np.vstack(lazos); E = []; k = 0
    for l in lazos: E += [(k + i, k + (i + 1) % len(l)) for i in range(len(l))]; k += len(l)
    esc = np.abs(pts).max() or 1; r = delaunay_2d_cdt([Vector(p / esc) for p in pts], E, [], 0, 1e-7, True); V, F, orig = r[0], r[2], r[3]
    m = [min(o) if o else -1 for o in orig]; out = []
    if F:
        q = np.array([[V[i][:] for i in f] for f in F]) * esc; cen = q.mean(1); ok = dentro(cen, lazos[0])
        for h in lazos[1:]: ok &= ~dentro(cen, h)
        for f, s in zip(F, ok):
            if s:
                t = [m[i] for i in f]
                if min(t) >= 0 and len(set(t)) == 3: out.append(tuple(t))
    return out

def _perfil_bisel(b, seg):
    """(desfase, cuánto baja) de afuera hacia la tapa"""
    if b <= 0: return [(0., 0.)]
    if seg <= 1: return [(0., b), (b, 0.)]
    a = np.linspace(0, np.pi / 2, seg + 1); return [(b * (1 - np.cos(t)), b * (1 - np.sin(t))) for t in a]

def prisma(c, z0, z1, b=3, b0=None, seg=1, huecos=(), huecos0=(), pasantes=(), mat='acero', abierto=(False, False)):
    """Placa: contorno c estirado de z0 a z1 con biseles. huecos = cavidades en la cara z1, huecos0 en la cara z0.
    Cada hueco: dict(c=contorno, h=profundidad, b=bisel de la orilla, bf=bisel del fondo, mat=material del fondo, sal=desplome)."""
    if not Calidad.bisel: b = 0 if b < 6 else b; b0 = b if b0 is None else b0; seg = 1
    b0 = b if b0 is None else b0; c = anti(limpia(c)); n = len(c); M = Malla(); anillos = []
    for d, h in _perfil_bisel(b0, seg)[::-1]: anillos.append((desfase(c, d), z0 + h))
    for d, h in _perfil_bisel(b, seg): anillos.append((desfase(c, d), z1 - h))
    V = [np.column_stack([a, np.full(n, z)]) for a, z in anillos]; F = []; mats = []
    for k in range(len(anillos) - 1):
        A, B = k * n, (k + 1) * n; F += [(A + i, A + (i + 1) % n, B + (i + 1) % n, B + i) for i in range(n)]
    mats += [mat] * len(F); base = len(anillos) * n; pas = [dict(p) if isinstance(p, dict) else dict(c=p) for p in pasantes]
    bordes = {}
    for cara, lista, ani, z, s in ((1, huecos, anillos[-1][0], z1, 1), (0, huecos0, anillos[0][0], z0, -1)):
        hoyos, idx = [], []; ini = (len(anillos) - 1) * n if cara else 0
        for h in list(lista) + [dict(p, _pas=True) for p in pas]:
            hc = anti(limpia(h['c'])); bh = h.get('b', 1.5) if Calidad.bisel else 0; m = len(hc); anil = [(desfase(hc, -bh), z)] if bh > 0 else []
            anil.append((hc, z - s * bh)); k0 = base; matf = h.get('mat', mat)
            if not h.get('_pas'):
                hh, bf, sal = h['h'], h.get('bf', 0) if Calidad.bisel else 0, h.get('sal', 0)
                if bf > 0: anil += [(desfase(hc, sal), z - s * (hh - bf)), (desfase(hc, sal + bf), z - s * hh)]
                else: anil.append((desfase(hc, sal), z - s * hh))
            for a, zz in anil: V.append(np.column_stack([a, np.full(m, zz)])); base += m
            for k in range(len(anil) - 1):
                A, B = k0 + k * m, k0 + (k + 1) * m
                q = [(A + (i + 1) % m, A + i, B + i, B + (i + 1) % m) for i in range(m)] if s < 0 else [(A + i, A + (i + 1) % m, B + (i + 1) % m, B + i) for i in range(m)]
                F += q; mats += [h.get('matp', matf if k and not h.get('_pas') else mat)] * m
            hoyos.append(anil[0][0]); idx.append(k0)
            if h.get('_pas'): bordes.setdefault(id(h['c']), []).append((k0 + (len(anil) - 1) * m, m))
            else:
                fin = k0 + (len(anil) - 1) * m; t = tapa(anil[-1][0]); q = [tuple(fin + i for i in f) for f in t]; q = q if s > 0 else [f[::-1] for f in q]; F += q; mats += [matf] * len(q)
        if not abierto[1 - cara]:
            t = tapa(ani, hoyos); mapa = np.concatenate([np.arange(n) + ini] + [np.arange(len(h)) + k for h, k in zip(hoyos, idx)]); q = [tuple(int(mapa[i]) for i in f) for f in t]; q = q if s > 0 else [f[::-1] for f in q]; F += q; mats += [mat] * len(q)
    for (A, m), (B, _) in bordes.values(): F += [(A + i, A + (i + 1) % m, B + (i + 1) % m, B + i) for i in range(m)]; mats += [mat] * m      # pared de los pasantes: A = cara z1, B = cara z0
    return M.mete(np.vstack(V), F, mats, True)

def caja(x0, x1, y0, y1, z0, z1, b=4, seg=1, mat='acero', **k):
    """caja con las 12 aristas biseladas"""
    bb = b if Calidad.bisel or b >= 6 else 0; c = redondo([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], bb * 1.0, 1 if seg == 1 else seg) if bb else [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
    return prisma(c, z0, z1, b, seg=seg, mat=mat, **k)

def simple(P, tol=1.6):
    """quita del perfil los escalones más chicos que tol (solo en los niveles ligeros)"""
    if Calidad.fino or len(P) < 5: return P
    out = [P[0]]
    for i in range(1, len(P) - 1):
        a, b, c = (np.array(t[:2], float) for t in (out[-1], P[i], P[i + 1])); u = c - a; L = np.linalg.norm(u); d = abs(u[0] * (b - a)[1] - u[1] * (b - a)[0]) / L if L > 1e-6 else np.linalg.norm(b - a)
        if d < tol and len(P[i]) < 3: continue
        out.append(P[i])
    return out + [P[-1]]

def torno(perfil, n=None, mat='acero', fase=0.):
    """Sólido de revolución en Z. perfil = [(r, z), ...] de abajo hacia arriba por fuera; r = 0 cierra en punta, si no, con tapa plana.
    Un tercer valor en el punto cambia el material de ahí en adelante."""
    perfil = simple(list(perfil)); P = [(max(p[0], 0.), p[1]) for p in perfil]; mt = []; m0 = mat
    for p in perfil: m0 = p[2] if len(p) > 2 else m0; mt.append(m0)
    n = n or Calidad.circulo(max(p[0] for p in P)); a = np.arange(n) * 2 * np.pi / n + fase; ca, sa = np.cos(a), np.sin(a); V, ini, F, mats = [], [], [], []; k = 0
    for r, z in P:
        ini.append(k)
        if r < 1e-6: V.append([[0, 0, z]]); k += 1
        else: V.append(np.stack([r * ca, r * sa, np.full(n, z)], 1)); k += n
    for j in range(len(P) - 1):
        A, B = ini[j], ini[j + 1]; ra, rb = P[j][0] > 1e-6, P[j + 1][0] > 1e-6
        if ra and rb: q = [(A + i, A + (i + 1) % n, B + (i + 1) % n, B + i) for i in range(n)]
        elif ra: q = [(A + i, A + (i + 1) % n, B) for i in range(n)]
        elif rb: q = [(A, B + (i + 1) % n, B + i) for i in range(n)]
        else: q = []
        F += q; mats += [mt[j]] * len(q)
    if P[0][0] > 1e-6: F.append(tuple(range(n))[::-1]); mats.append(mt[0])
    if P[-1][0] > 1e-6: F.append(tuple(ini[-1] + i for i in range(n))); mats.append(mt[-1])
    return Malla().mete(np.vstack(V), F, mats)

def cilindro(r, z0, z1, b=2, n=None, mat='acero'):
    b = b if Calidad.bisel else 0; return torno([(r - b, z0), (r, z0 + b), (r, z1 - b), (r - b, z1)] if b else [(r, z0), (r, z1)], n, mat)

def fuelle(r1, r0, z0, z1, ondas=5, mat='hule'):
    """hule corrugado"""
    k = Calidad.onda; P = [(r0 * .96, z0)]
    for i in range(ondas * k + 1):
        t = i / k; s = .5 - .5 * np.cos(2 * np.pi * t); P.append((r0 + (r1 - r0) * s ** .8, z0 + (z1 - z0) * i / (ondas * k)))
    P.append((r0 * .96, z1)); P[1] = (P[1][0], z0 + 1e-3); P[-2] = (P[-2][0], z1 - 1e-3); return torno(P, None, mat)

def tornillo(r=9, h=6, mat='tornillo'):
    """cabeza redonda con hueco de llave"""
    n = Calidad.perno
    if not Calidad.menudo: return Malla()
    if n < 9: return torno([(r * 1.3, 0), (r * 1.15, h * .3), (r * .9, h * .95), (r * .45, h), (0, h * .55)], n, mat)
    return torno([(r * 1.35, -1), (r * 1.35, h * .22), (r, h * .3), (r, h * .72), (r * .78, h), (r * .42, h), (r * .36, h * .45), (0, h * .45)], n, mat)

def codos(P, radio, seg=None):
    """camino con las esquinas redondeadas en 3D"""
    P = [np.array(p, float) for p in P]; seg = seg or Calidad.codo; out = [P[0]]
    for i in range(1, len(P) - 1):
        q = P[i]; a, b = P[i - 1] - q, P[i + 1] - q; la, lb = np.linalg.norm(a), np.linalg.norm(b); a /= la; b /= lb; ang = np.arccos(np.clip(a @ b, -1, 1))
        if ang > np.pi - .02: out.append(q); continue
        t = min(radio / np.tan(ang / 2), la * .49, lb * .49); rr = t * np.tan(ang / 2); c = q + (a + b) / np.linalg.norm(a + b) * rr / np.sin(ang / 2); u, v = q + a * t - c, q + b * t - c; w = np.arccos(np.clip(u @ v / (np.linalg.norm(u) * np.linalg.norm(v)), -1, 1)); k = max(2, int(round(seg * w / (np.pi / 2))))
        for j in range(k + 1): s = j / k; out.append(c + (np.sin((1 - s) * w) * u + np.sin(s * w) * v) / np.sin(w))
    out.append(P[-1]); return np.array(out)

def tubo(P, r, n=None, radio=None, mat='acero', tapas=True):
    """barre un círculo por un camino; r puede ser un número o uno por punto"""
    P = codos(P, radio) if radio else np.array(P, float); m = len(P); rr = np.full(m, float(r)) if np.ndim(r) == 0 else np.array(r, float); n = n or Calidad.circulo(rr.max())
    t = np.gradient(P, axis=0) if m > 2 else np.repeat((P[1:] - P[:1]), 2, 0); seg = np.diff(P, axis=0); L = np.linalg.norm(seg, axis=1, keepdims=True); seg = seg / np.where(L > 0, L, 1)
    t = np.vstack([seg[:1], seg[:-1] + seg[1:], seg[-1:]]); t /= np.linalg.norm(t, axis=1, keepdims=True); u = np.array([0, 0, 1.]) if abs(t[0][2]) < .9 else np.array([1., 0, 0]); x = np.cross(u, t[0]); x /= np.linalg.norm(x); V = []
    a = np.arange(n) * 2 * np.pi / n
    for i in range(m):
        x = x - t[i] * (x @ t[i]); x /= np.linalg.norm(x); y = np.cross(t[i], x); k = 1.0
        if 0 < i < m - 1: k = 1 / max(.5, np.sqrt((1 + seg[i - 1] @ seg[i]) / 2))
        V.append(P[i] + rr[i] * (np.cos(a)[:, None] * x + np.sin(a)[:, None] * y))
    F = [(i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j) for i in range(m - 1) for j in range(n)]
    if tapas: F += [tuple(range(n))[::-1], tuple((m - 1) * n + j for j in range(n))]
    return Malla().mete(np.vstack(V), F, mat)


def manguera(P, r1, r0, paso=12., radio=30, mat='hule'):
    """tubo corrugado que sigue un camino"""
    Q = codos(P, radio, 8); L = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(Q, axis=0), axis=1))]); n = max(2, int(round(L[-1] / paso))); s = np.linspace(0, L[-1], n * Calidad.onda + 1); X = np.stack([np.interp(s, L, Q[:, i]) for i in range(3)], 1)
    return tubo(X, r0 + (r1 - r0) * (.5 - .5 * np.cos(2 * np.pi * s / L[-1] * n)) ** .8, None, None, mat)


# ------------------------------------------------------------------ sólidos de caras planas
def plano3(a, b, c, fuera=None):
    """plano que pasa por tres puntos: (normal, distancia); la normal mira hacia 'fuera'"""
    a, b, c = (np.array(t, float) for t in (a, b, c)); n = np.cross(b - a, c - a); n /= np.linalg.norm(n)
    if fuera is not None and n @ (np.array(fuera, float) - a) < 0: n = -n
    return n, float(n @ a)

def _vertices(P):
    """vértices de la intersección de semiespacios n·x <= d"""
    N = np.array([p[0] for p in P]); D = np.array([p[1] for p in P]); m = len(P); V = []
    for i in range(m):
        for j in range(i + 1, m):
            e = np.cross(N[i], N[j]); L = np.linalg.norm(e)
            if L < 1e-5: continue
            for k in range(j + 1, m):
                det = e @ N[k]
                if abs(det) < 1e-6: continue
                v = (D[i] * np.cross(N[j], N[k]) + D[j] * np.cross(N[k], N[i]) + D[k] * e) / det
                if np.all(N @ v <= D + 1e-4): V.append(v)
    return np.array(V)

def convexo(planos, b=5, biseles=None, huecos=None, seg=1, mat='acero', mats=None):
    """Sólido convexo dado por sus caras: planos = {nombre: (normal, distancia)}. Bisela todas las aristas (b) o cada una con biseles[(cara1, cara2)].
    huecos = {cara: [dict(c=puntos 3D del contorno, h=profundidad, ...)]}"""
    nom = list(planos); P = [(np.array(planos[k][0], float) / np.linalg.norm(planos[k][0]), planos[k][1] / np.linalg.norm(planos[k][0])) for k in nom]; V = _vertices(P); extra = []
    if Calidad.bisel or b >= 8:
        for i in range(len(P)):
            for j in range(i + 1, len(P)):
                com = [v for v in V if abs(P[i][0] @ v - P[i][1]) < 1e-3 and abs(P[j][0] @ v - P[j][1]) < 1e-3]
                if len(com) < 2 or max(np.linalg.norm(v - com[0]) for v in com) < 1e-3: continue
                bb = (biseles or {}).get((nom[i], nom[j]), (biseles or {}).get((nom[j], nom[i]), b))
                if bb <= 0: continue
                n1, n2 = P[i][0], P[j][0]; co = np.clip(n1 @ n2, -1, 1); th = np.arccos(co); s = seg if bb >= 8 and Calidad.menudo else 1
                if s == 1: n = n1 + n2; n /= np.linalg.norm(n); extra.append((n, n @ com[0] - bb * np.sin(th / 2)))
                else:
                    r = bb / np.tan(th / 2); c = com[0] - (n1 + n2) / (1 + co) * r
                    for k in range(s): f = (k + 1) / (s + 1) * th; n = (np.sin(th - f) * n1 + np.sin(f) * n2) / np.sin(th); extra.append((n, n @ c + r))
    Q = P + extra; W = _vertices(Q) if len(Q) < 24 else _vertices_rapido(Q); M = Malla()
    _, uno = np.unique(np.round(W, 2), axis=0, return_index=True); W = W[uno]; VV, F, mm = [W], [], []; base = len(W)
    for i, (n, d) in enumerate(Q):
        k = np.where(np.abs(W @ n - d) < 6e-3)[0]
        if len(k) < 3: continue
        c = W[k].mean(0); u = np.cross(n, [0, 0, 1.] if abs(n[2]) < .9 else [1., 0, 0]); u /= np.linalg.norm(u); v = np.cross(n, u); a = np.arctan2((W[k] - c) @ v, (W[k] - c) @ u); k = k[np.argsort(a)]; nn = nom[i] if i < len(nom) else None; mc = (mats or {}).get(nn, mat); H = (huecos or {}).get(nn) if nn else None
        if not H: F.append(tuple(int(t) for t in k)); mm.append(mc); continue
        p2 = lambda X: np.stack([(np.atleast_2d(X) - c) @ u, (np.atleast_2d(X) - c) @ v], 1); hoyos, idx = [], []
        for h in H:
            hc = anti(limpia(p2(np.array(h['c'], float)))); m = len(hc); bh = h.get('b', 1.5) if Calidad.bisel else 0; bf = h.get('bf', 0) if Calidad.bisel else 0; sal = h.get('sal', 0); mf = h.get('mat', mc); an = ([(desfase(hc, -bh), 0.)] if bh > 0 else []) + [(hc, bh)] + ([(desfase(hc, sal), h['h'] - bf), (desfase(hc, sal + bf), h['h'])] if bf > 0 else [(desfase(hc, sal), h['h'])]); k0 = base
            for q, z in an: VV.append(c + q[:, :1] * u + q[:, 1:] * v - n * z); base += m
            for t in range(len(an) - 1): A, B = k0 + t * m, k0 + (t + 1) * m; F += [(A + s, A + (s + 1) % m, B + (s + 1) % m, B + s) for s in range(m)]; mm += [mf if t else mc] * m
            fin = k0 + (len(an) - 1) * m; t = tapa(an[-1][0]); F += [tuple(fin + s for s in f) for f in t]; mm += [mf] * len(t); hoyos.append(an[0][0]); idx.append(k0)
        t = tapa(p2(W[k]), hoyos); mapa = np.concatenate([k] + [np.arange(len(h)) + s for h, s in zip(hoyos, idx)]); F += [tuple(int(mapa[s]) for s in f) for f in t]; mm += [mc] * len(t)
    return M.mete(np.vstack(VV), F, mm, True)

def _vertices_rapido(Q):
    from scipy.spatial import HalfspaceIntersection
    from scipy.optimize import linprog
    N = np.array([p[0] for p in Q]); D = np.array([p[1] for p in Q]); r = linprog([0, 0, 0, -1], A_ub=np.hstack([N, np.ones((len(N), 1))]), b_ub=D, bounds=[(None, None)] * 3 + [(0, None)]); return HalfspaceIntersection(np.hstack([N, -D[:, None]]), r.x[:3]).intersections

def loft(lazos, mat='acero', cierra=False, tapas=(True, True), mats=None):
    """une contornos 3D con el mismo número de puntos (vistos desde afuera, antihorarios hacia el último). cierra = aro cerrado"""
    m = len(lazos[0]); n = len(lazos); V = np.vstack([np.asarray(l, float) for l in lazos]); F, mm = [], []
    for k in range(n if cierra else n - 1):
        A, B = k * m, ((k + 1) % n) * m; F += [(A + i, A + (i + 1) % m, B + (i + 1) % m, B + i) for i in range(m)]; mm += [mats[k] if mats else mat] * m
    if not cierra:
        if tapas[0]: F.append(tuple(range(m))[::-1]); mm.append(mat)
        if tapas[1]: F.append(tuple((n - 1) * m + i for i in range(m))); mm.append(mat)
    return Malla().mete(V, F, mm, True)


# ------------------------------------------------------------------ láminas dobladas y cadenas
def lamina(c, f=None, grueso=8., paso=95., hoyos=(), mat='lamina', canto=None, atras=True, corre=None):
    """Lámina de forma libre: contorno c (x, y) con hoyos, y una función f(x, y) que la abomba o la abolla. La cara buena mira a +z. grueso puede ser función de (x, y)."""
    c = anti(limpia(c, 2.)); H = [anti(limpia(h, 2.)) for h in hoyos]
    def parte(l):                                                   # más puntos en las orillas largas, para que doblen con la lámina
        out = []
        for i in range(len(l)):
            a, b = l[i], l[(i + 1) % len(l)]; n = max(1, int(np.linalg.norm(b - a) / paso + .4)); out += [a + (b - a) * k / n for k in range(n)]
        return np.array(out)
    lz = [parte(c)] + [parte(h) for h in H]; bor = np.vstack(lz); x0, y0 = c.min(0); x1, y1 = c.max(0); nx, ny = max(1, int((x1 - x0) / paso)), max(1, int((y1 - y0) / paso)); G = []
    for j in range(1, ny):
        for i in range(1, nx + 1): G.append((x0 + (x1 - x0) * (i - (.75 if j % 2 else .25)) / nx, y0 + (y1 - y0) * j / ny))
    G = np.array(G).reshape(-1, 2)
    if len(G):
        ok = dentro(G, c)
        for h in H: ok &= ~dentro(G, h)
        def lejos(p):
            a, b = bor, np.vstack([np.roll(l, -1, 0) for l in lz]); d = b - a; t = np.clip(np.sum((p - a) * d, 1) / np.maximum(np.sum(d * d, 1), 1e-9), 0, 1); return np.min(np.linalg.norm(a + d * t[:, None] - p, axis=1)) > paso * .33
        G = np.array([p for p, s in zip(G, ok) if s and lejos(p)]).reshape(-1, 2)
    P = np.vstack([bor, G]); E = []; k = 0
    for l in lz: E += [(k + i, k + (i + 1) % len(l)) for i in range(len(l))]; k += len(l)
    esc = np.abs(P).max(); r = delaunay_2d_cdt([Vector(p / esc) for p in P], E, [], 0, 1e-7, True); m = [min(o) if o else -1 for o in r[3]]; T_ = []
    for t in r[2]:
        q = [m[i] for i in t]
        if min(q) < 0 or len(set(q)) < 3: continue
        g = P[q].mean(0)[None]
        if abs(area2(P[q])) < .1 * np.ptp(P[q], axis=0).max(): continue                   # astillas pegadas a una orilla recta
        if dentro(g, c)[0] and not any(dentro(g, h)[0] for h in H): T_.append(tuple(q) if area2(P[q]) > 0 else tuple(q[::-1]))
    z = np.array([f(*p) for p in P]) if f else np.zeros(len(P)); n = len(P)
    if callable(grueso): grueso = np.array([grueso(*p) for p in P])
    if corre is not None: P = np.array([corre(a, b, h) for (a, b), h in zip(P, z)])
    V = np.vstack([np.column_stack([P, z]), np.column_stack([P, z - grueso])]); F = list(T_); mats = [mat] * len(T_)
    if atras: F += [tuple(i + n for i in t[::-1]) for t in T_]; mats += [mat] * len(T_)
    k = 0
    for j, l in enumerate(lz):
        m_ = len(l); F += [(k + (i + 1) % m_, k + i, n + k + i, n + k + (i + 1) % m_) for i in range(m_)] if True else []; mats += [canto or mat] * m_; k += m_
    # los cantos de los hoyos miran hacia adentro del hoyo
    M = Malla(); ini = len(T_) * (2 if atras else 1); kk = ini + len(lz[0])
    for l in lz[1:]: F[kk:kk + len(l)] = [q[::-1] for q in F[kk:kk + len(l)]]; kk += len(l)
    return M.mete(V, F, mats)

def tela(A, grueso=7., mat='lamina', atras=None):
    """hoja cerrada a partir de una rejilla de puntos [i][j]; el grueso va hacia adentro (o hasta la rejilla 'atras')"""
    A = np.asarray(A, float); nu, nv = A.shape[:2]
    if atras is None: n = np.cross(np.gradient(A, axis=0), np.gradient(A, axis=1)); n /= np.maximum(np.linalg.norm(n, axis=2, keepdims=True), 1e-9); atras = A - n * grueso
    V = np.vstack([A.reshape(-1, 3), np.asarray(atras, float).reshape(-1, 3)]); k = nu * nv; I = lambda a, b: a * nv + b; F = []
    for a in range(nu - 1):
        for b in range(nv - 1): F += [(I(a, b), I(a + 1, b), I(a + 1, b + 1), I(a, b + 1)), (k + I(a, b), k + I(a, b + 1), k + I(a + 1, b + 1), k + I(a + 1, b))]
    for a in range(nu - 1): F += [(I(a, 0), k + I(a, 0), k + I(a + 1, 0), I(a + 1, 0)), (I(a, nv - 1), I(a + 1, nv - 1), k + I(a + 1, nv - 1), k + I(a, nv - 1))]
    for b in range(nv - 1): F += [(I(0, b), I(0, b + 1), k + I(0, b + 1), k + I(0, b)), (I(nu - 1, b), k + I(nu - 1, b), k + I(nu - 1, b + 1), I(nu - 1, b + 1))]
    return Malla().mete(V, F, mat)

def camino(P, n=None, paso=None):
    """reparte puntos parejos sobre una línea quebrada"""
    P = np.asarray(P, float); L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; s = np.linspace(0, L[-1], n or max(2, int(round(L[-1] / paso)) + 1)); return np.stack([np.interp(s, L, P[:, i]) for i in range(P.shape[1])], 1)

def parche(arriba, abajo, izq, der, nu, nv):
    """superficie entre cuatro orillas (Coons): rejilla [i a lo largo][j de arriba a abajo]"""
    a, b, l, r = camino(arriba, nu), camino(abajo, nu), camino(izq, nv), camino(der, nv); u = np.linspace(0, 1, nu)[:, None, None]; v = np.linspace(0, 1, nv)[None, :, None]
    return (1 - v) * a[:, None] + v * b[:, None] + (1 - u) * l[None] + u * r[None] - ((1 - u) * (1 - v) * a[0] + u * (1 - v) * a[-1] + (1 - u) * v * b[0] + u * v * b[-1])

ESLABON = dict(largo=73., ancho=42., r=7.2)                               # medidas de la cadena (mm), tomadas de la imagen
def eslabon(largo=ESLABON['largo'], ancho=ESLABON['ancho'], r=ESLABON['r'], n=None, m=None, mat='cadena'):
    """un eslabón de cadena acostado en XY, a lo largo de x"""
    n = n or (12 if Calidad.fino else 6); m = m or (6 if Calidad.fino else 3); R = ancho / 2 - r; L = largo / 2 - ancho / 2; P = []
    k = max(2, n // 2)
    for i in range(k + 1): a = -np.pi / 2 + np.pi * i / k; P.append((L + R * np.cos(a), R * np.sin(a)))
    for i in range(k + 1): a = np.pi / 2 + np.pi * i / k; P.append((-L + R * np.cos(a), R * np.sin(a)))
    P = np.array(P); q = len(P); t = np.roll(P, -1, 0) - np.roll(P, 1, 0); t /= np.linalg.norm(t, axis=1, keepdims=True); nor = np.stack([t[:, 1], -t[:, 0]], 1); V = []
    for i in range(q):
        for j in range(m): a = 2 * np.pi * (j + .5) / m; V.append((*(P[i] + nor[i] * r * np.cos(a)), r * np.sin(a)))
    F = [(i * m + j, ((i + 1) % q) * m + j, ((i + 1) % q) * m + (j + 1) % m, i * m + (j + 1) % m) for i in range(q) for j in range(m)]; return Malla().mete(np.array(V), F, mat)

def cadena(P, normal=None, paso=44., pieza=None, mat='cadena'):
    """eslabones a lo largo de un camino, girados uno sí y uno no; normal(i) o vector = hacia afuera de la lámina donde descansa"""
    P = np.array(P, float); L = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]); n = max(1, int(round(L[-1] / paso))); s = (np.arange(n) + .5) * L[-1] / n; X = np.stack([np.interp(s, L, P[:, i]) for i in range(3)], 1); D = np.stack([np.interp(np.minimum(s + paso / 2, L[-1]), L, P[:, i]) - np.interp(np.maximum(s - paso / 2, 0), L, P[:, i]) for i in range(3)], 1); D /= np.linalg.norm(D, axis=1, keepdims=True); E = pieza or eslabon(mat=mat); M = Malla(); nn = np.array([0, 0, 1.]) if normal is None else normal
    for i in range(n):
        u = np.array(nn[min(i * len(nn) // n, len(nn) - 1)] if np.ndim(nn) == 2 else nn, float); u = u - D[i] * (u @ D[i]); u /= np.linalg.norm(u); w = np.cross(D[i], u); a = np.radians(38 if i % 2 else -52); y = np.cos(a) * w + np.sin(a) * u; M.pon(E, marco(X[i], D[i], y))
    return M


# ------------------------------------------------------------------ a Blender
def normales(V, F, umbral=52):
    """normales por esquina, pesadas por área: las caras grandes quedan planas y los biseles redondean la luz"""
    ini = np.cumsum([0] + [len(f) for f in F]); lv = np.fromiter((i for f in F for i in f), int, ini[-1]); nf = len(F); lf = np.repeat(np.arange(nf), np.diff(ini)); sig = np.arange(ini[-1]) + 1; sig[ini[1:] - 1] = ini[:-1]
    N = np.zeros((nf, 3)); np.add.at(N, lf, np.cross(V[lv], V[lv[sig]])); A = np.linalg.norm(N, axis=1); U = N / np.maximum(A, 1e-12)[:, None]
    o = np.argsort(lv, kind='stable'); cu = np.bincount(lv, minlength=len(V)); com = np.concatenate([[0], np.cumsum(cu)]); out = np.zeros((len(lv), 3)); co = np.cos(np.radians(umbral)); k = cu[lv]
    for j in range(cu.max()):
        s = np.where(k > j)[0]; g = lf[o[com[lv[s]] + j]]; f = lf[s]; ok = np.sum(U[g] * U[f], 1) > co; out[s[ok]] += N[g[ok]]
    L = np.linalg.norm(out, axis=1); malo = L < 1e-9; out[malo] = U[lf[malo]]; L[malo] = 1; return out / L[:, None]

def a_malla(M, nombre, materiales, escala=.001, umbral=52):
    """Malla -> bpy Mesh en metros, con normales listas"""

    V = M.verts() * escala; me = bpy.data.meshes.new(nombre); me.from_pydata(V.tolist(), [], M.F); usados = []
    for m in M.mat:
        if m not in usados: usados.append(m)
    usados = [m for m in materiales if m in usados] + [m for m in usados if m not in materiales]
    for m in usados: me.materials.append(materiales[m] if m in materiales else bpy.data.materials.get(m) or bpy.data.materials.new(m))
    idx = {m: i for i, m in enumerate(usados)}; me.polygons.foreach_set('material_index', [idx[m] for m in M.mat]); me.polygons.foreach_set('use_smooth', [True] * len(M.F)); me.update(); me.normals_split_custom_set(normales(V, M.F, umbral).tolist()); return me
