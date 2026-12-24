"""Armas y accesorios del elenco. Cada función regresa una lista de piezas en metros, ya puestas en su lugar (P = la persona: articulaciones, puño, cabeza y ropa)."""
import math
import numpy as np
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree
from scipy import ndimage as ndi
from scipy.spatial import cKDTree
import tela as T
from tela import s01
from prendas import tubo, tapete
from solidos import *

NEGRO, ACERO, PLATA = (.10, .10, .105), (.58, .59, .60), (.80, .80, .82)
def arma(L, h, **k):
    """marca las piezas como arma del hueso h (sirve para saber hasta dónde llega el golpe)"""
    for p in L: p["hueso"] = h; p["arma"] = True; p.update(k)
    return L
def en(L, M, h=None, **k):
    L = [mueve(p, M) for p in L]
    for p in L:
        if h: p["hueso"] = h
        p.update(k)
    return L

# =========================================================================== armas (mango en el origen, Z hacia arriba del puño)
def tubo_acero(largo=.52, r=.0125):
    a, b = -.13, largo - .13; V, F = torno([(r - .0022, a + .03), (r - .0022, a), (r, a), (r, a + .001), (r, b - .02), (r*1.02, b - .001), (r*1.02, b), (r - .0018, b), (r - .0022, b - .03)], 18, False); dob = lambda V: V + np.stack([.010*s01(V[:, 2], .12, b)**2, 0*V[:, 2], 0*V[:, 2]], 1); V = dob(V); L = [pz("tubo", *vivo(V, F, 50), "metal", color=(.56, .56, .56), oxido=.38, rayas=.8, sangre=[((.02, 0, b - .06), .07, .9)], sangre_local=True)]
    for z in (b - .055,): v, f = une(cil((-.018, -.010, z), (.022, -.010, z), .0042, n=8), caja((.030, .0035, .020), .0008, 1, (.004, -.0145, z))); L.append(pz("oreja_tubo", *vivo(dob(v), f), "metal", color=(.45, .45, .44), oxido=.5))
    return L

# =========================================================================== lo que va en la cabeza
def _oreja(P, l):
    K = P.K; V = K["V"]; s = 1 if l == "l" else -1; m = (K["mask"]["oreja"] > .45) & (V[:, 0]*s > 0); Q = V[m]; return Q, Q.mean(0), s

def lentes(P, forma="redondos", color=PLATA, metalicos=True, r=None, grueso=None, vidrio=True):
    """armazón a la medida de los ojos de la persona; las varillas llegan a las orejas"""
    K = P.K; k = K["k"]/.985; L = []; mat = dict(mat="metal", oxido=0., rayas=.1, r=.22) if metalicos else dict(mat="plastico", r=.28, golpes=0.); R = (r or dict(redondos=.0225, ovalados=.0225, cuadrados=.0235, suaves=.0238)[forma])*k; g = grueso or (.00115 if metalicos else .0021); baja = .0056 if forma == "suaves" else .0022; e = {l: K["ojos"][l][0] for l in "lr"}; ra = K["ojos"]["l"][1]; nar = K["V"][K["mask"]["nariz"] > .3]; an = {}
    A_ = BVHTree.FromPolygons([Vector(v) for v in K["V"]], T.tris(K["F"]).tolist()); dy = 0.                      # el aro no se mete en la ceja ni en el pómulo: si toca, todo el armazón se adelanta
    for l, s in (("l", 1), ("r", -1)):
        for a in np.linspace(0, 2*np.pi, 37)[:-1]:
            C = np.array((Matrix.Rotation(math.radians(s*7), 3, "Z") @ Matrix.Rotation(math.radians(-7), 3, "X"))) @ np.array([np.cos(a)*R, 0, np.sin(a)*R*dict(redondos=1., suaves=.86).get(forma, .80)]) + e[l] + np.array([s*.0012*k, -ra - .0105*k, -baja*k]); h = A_.ray_cast(Vector((C[0], C[1] - .08, C[2])), Vector((0, 1, 0)), .2)[0]
            if h is not None: dy = min(dy, h[1] - g - .0010*k - C[1])
    dy = max(dy, -.0075*k)
    for l, s in (("l", 1), ("r", -1)):
        c = e[l] + np.array([s*.0012*k, -ra - .0105*k + dy, -baja*k]); a = np.linspace(0, 2*np.pi, 45)[:-1]; n = dict(redondos=2, ovalados=2.3, cuadrados=4.2, suaves=2.9)[forma]; alto = dict(redondos=1., ovalados=.80, cuadrados=.80, suaves=.86)[forma]; q = np.stack([np.sign(np.cos(a))*np.abs(np.cos(a))**(2/n)*R, 0*a, np.sign(np.sin(a))*np.abs(np.sin(a))**(2/n)*R*alto], 1); M = np.array((Matrix.Rotation(math.radians(s*7), 3, "Z") @ Matrix.Rotation(math.radians(-7), 3, "X"))); C = q @ M.T + c; an[l] = (C, c, M)
        t = np.roll(C, -1, 0) - np.roll(C, 1, 0); t /= np.linalg.norm(t, axis=1, keepdims=True); nn = M @ np.array([0, -1., 0]); u = np.cross(t, nn); b = np.arange(7)*2*np.pi/7; V = (C[:, None] + g*(np.cos(b)[None, :, None]*u[:, None]*(1 if metalicos else .8) + np.sin(b)[None, :, None]*nn*(1 if metalicos else 1.25))).reshape(-1, 3); m = len(C); F = np.array([z for i in range(m) for j in range(7) for A, B, C_, D in [(i*7 + j, i*7 + (j + 1) % 7, ((i + 1) % m)*7 + (j + 1) % 7, ((i + 1) % m)*7 + j)] for z in ((A, B, C_), (A, C_, D))]); N = T.normales(V, F); F = F if ((V - np.repeat(C, 7, 0))*N).sum() > 0 else F[:, ::-1]; L.append(pz("aro_lente", V, F, color=color, esc=1.6, **mat))
        if vidrio: v = np.vstack([c[None] + nn*.0012, C]); f = np.array([(0, 1 + i, 1 + (i + 1) % m) for i in range(m)]); f = f if (np.cross(v[f[0][1]] - v[0], v[f[0][2]] - v[0]) @ nn) > 0 else f[:, ::-1]; L.append(pz("cristal", v, f, "liso", color=(.62, .72, .80), r=.04, transparente=.055))
        O, co, _ = _oreja(P, l); top = O[O[:, 2] > np.percentile(O[:, 2], 88)].mean(0); h = c + M @ np.array([s*R*1.0, 0, R*alto*.42]); tr = O[O[:, 1] > np.percentile(O[:, 1], 70)].mean(0); x = lambda y: np.interp(y, [h[1], top[1]], [h[0] + s*.0045*k, top[0] - s*.004*k]); pts = np.array([h, [h[0] + s*.0045*k, h[1] + .002, h[2]], [x(h[1] + .03), h[1] + .03, h[2] + .0005], [x(top[1] - .02), top[1] - .02, top[2] + .0035*k], [top[0] - s*.004*k, top[1] + .008*k, top[2] + .0025*k], [tr[0] - s*.007*k, tr[1] + .001, top[2] - .014*k], [tr[0] - s*.008*k, tr[1] - .001, top[2] - .030*k]])
        from scipy.interpolate import PchipInterpolator
        t = np.r_[0, np.cumsum(np.linalg.norm(np.diff(pts, axis=0), axis=1))]; q = PchipInterpolator(t, pts)(np.linspace(0, t[-1], 20)); V, F, _ = tubo(q, np.interp(np.linspace(0, 1, 20), [0, .7, .85, 1], [g*1.0, g*1.0, g*1.5, g*1.5]), 6); L.append(pz("varilla", V, F, color=color, esc=1.4, **mat)); v, f = caja((g*3.2, g*4.5, g*3.6), g*.6, 1, h + np.array([s*g, 0, 0])); L.append(pz("bisagra", v, f, color=color, **mat))
    a, b = an["l"], an["r"]; p1, p2 = a[1] + a[2] @ np.array([-R*.96, 0, R*.30]), b[1] + b[2] @ np.array([R*.96, 0, R*.30]); t = np.linspace(0, 1, 9)[:, None]; q = p1*(1 - t) + p2*t + np.array([0, -.0035, .0040])*k*np.sin(np.pi*t); V, F, _ = tubo(q, g*(1. if metalicos else 1.15), 6); L.append(pz("puente", V, F, color=color, esc=1.6, **mat))
    for p in L: p["hueso"] = "Head"
    return L

def auricular(P, l="r"):
    """el auricular de BARK: cápsula negra en la oreja con un anillo de luz azul"""
    O, c, s = _oreja(P, l); k = P.K["k"]/.985; o = np.array([O[:, 0].max()*1. if s > 0 else O[:, 0].min(), c[1] - .006*k, c[2] - .004*k]) + np.array([-s*.007*k, 0, 0]); X = np.array([s, -.25, 0]); X /= np.linalg.norm(X); R = np.array(Vector((0, 0, 1)).rotation_difference(Vector(X)).to_matrix()); f = lambda V: V*k @ R.T + o; V, F = torno([(.0045, -.006), (.0068, -.001), (.0086, .003), (.0086, .0062), (.0070, .0078)], 18); L = [pz("auricular", f(V), F, "plastico", color=(.07, .07, .075), r=.3)]; V, F = aro(.0061, .00085, 20, 6); L.append(pz("led", f(V + (0, 0, .0080)), F, "luz", color=(.15, .50, 1.), brillo=3.2)); a = f(np.array([[0, 0, .0035]]))[0]; V, F, _ = tubo(np.array([a, a + np.array([-s*.001, -.006, -.010])*k, a + np.array([-s*.003, -.014, -.022])*k, a + np.array([-s*.007, -.021, -.031])*k]), [.0032*k, .0030*k, .0026*k, .0022*k], 8); L.append(pz("auricular", V, F, "plastico", color=(.07, .07, .075), r=.3)); return en(L, Matrix.Identity(4), "Head")

# =========================================================================== mochila
class _Rejilla:
    """volumen blando a partir de una distancia: sirve para bultos de tela (mochila, bolsas, chaleco)"""
    def __init__(s, lo, hi, h=.006): s.o, s.h = np.array(lo, float), h; n = np.ceil((np.array(hi) - s.o)/h).astype(int) + 1; s.X = np.stack(np.meshgrid(*[s.o[k] + h*np.arange(n[k]) for k in range(3)], indexing="ij"), -1)
    def malla(s, D, lado):
        v, f, _, _ = T.marching_cubes(D.astype(np.float32), 0., spacing=(s.h,)*3); v = v + s.o; v, f = T.mayor(v, f); v, f = T.pareja(v, f, lado); return v, (f if (v[f[:, 0]]*np.cross(v[f[:, 1]], v[f[:, 2]])).sum() > 0 else f[:, ::-1])
def caja_r(X, c, d, r): q = np.abs(X - np.array(c)) - np.array(d)/2 + r; return np.linalg.norm(np.maximum(q, 0), axis=-1) + np.minimum(q.max(-1), 0) - r

def superficie_tronco(P, extra=()):
    """lo que cubre el tronco por fuera (ropa), con sus pesos: para correas, chalecos y armaduras"""
    L = [p for p in P.vestido if p.get("zona") is not None and p["n"] not in ("zapato", "suela")] + list(extra); V = np.vstack([p["V"] for p in L]); k = np.cumsum([0] + [len(p["V"]) for p in L]); W = np.vstack([p["W"] for p in L]); br = W[:, [i for i, h in enumerate(P.HUESOS) if "Arm" in h or "Hand" in h]].sum(1); F = np.vstack([p["F"] + a for p, a in zip(L, k)]); F = F[br[F].max(1) < .80]; return dict(V=V, F=F, W=W, A=BVHTree.FromPolygons([Vector(v) for v in V], F.tolist()), t=cKDTree(V))
def pega_a(S, o, d, alto=0., lejos=.6):
    """punto donde un rayo que viene de afuera toca el tronco"""
    o, d = np.asarray(o, float), np.asarray(d, float)/np.linalg.norm(d); r = S["A"].ray_cast(Vector(o + d*lejos), Vector(-d))
    if r[0] is None: return None
    n = np.array(r[1]); n = n if n @ d > 0 else -n; return np.array(r[0]) + n*alto, n
def pesos_en(S, Q, k=6): d, i = S["t"].query(Q, k=k); w = 1/np.maximum(d, 1e-3)**2; w /= w.sum(1, keepdims=True); return (S["W"][i]*w[..., None]).sum(1)

def correa(S, cen, dirs, xs, ancho, grueso=.004, mat="lona", color=NEGRO, n="correa", alisa=6):
    """cinta que sigue el cuerpo: cen/dirs/xs = centro, dirección del rayo y corrimiento en x de cada tramo"""
    nv = 4; G = np.full((len(dirs), nv, 3), np.nan); N = np.zeros_like(G)
    for i, (c, d, x) in enumerate(zip(cen, dirs, xs)):
        lat = np.cross(d, np.array([1., 0, 0])); lat = np.array([1., 0, 0]) - np.asarray(d)*d[0]; lat /= np.linalg.norm(lat)
        for j, v in enumerate(np.linspace(-.5, .5, nv)):
            r = pega_a(S, np.asarray(c) + np.array([x, 0, 0]) + lat*v*ancho, d, .002)
            if r: G[i, j], N[i, j] = r
    ok = ~np.isnan(G[..., 0]).any(1); G, N = G[ok], N[ok]
    for _ in range(alisa): G[1:-1] = .5*G[1:-1] + .25*(G[:-2] + G[2:]); N[1:-1] = .5*N[1:-1] + .25*(N[:-2] + N[2:])
    N = N.mean(1, keepdims=True).repeat(nv, 1); N /= np.linalg.norm(N, axis=-1, keepdims=True); m = G.mean(1, keepdims=True); sag = ((G - m)*N).sum(-1, keepdims=True); G = G - N*sag*.6; V, F, _, uv = tapete(G, N, grueso, W=None); return pz(n, V, F, mat, W=pesos_en(S, V), loc=uv, color=color, aplasta=.0035)

def mochila(P, color=NEGRO, ancho=.29, alto=.42, fondo=.135, baja=.0, rota=False, vivos=(.16, .16, .17), aparta=1.):
    """mochila de tela: cuerpo, bolsa de enfrente, bolsas de lado, cierres, asa y correas acolchadas que siguen los hombros"""
    J, e = P.J, P.J["coronilla"][2]/1.75; S = superficie_tronco(P); zt = J["hombro_L"][2] - .055*e - baja; w, h, f = ancho*e**.5, alto*e, fondo; ys = [r[0][1] for x in (-.07, 0, .07) for z in np.linspace(zt - .06, zt - h*.55, 6) for r in [pega_a(S, (x, 0, z), (0, 1, 0))] if r]; y0 = np.percentile(ys, 75) + .004; R = _Rejilla((-w/2 - .06, -.03, -h/2 - .03), (w/2 + .06, f + .09, h/2 + .03)); X = R.X; x, y, z = X[..., 0], X[..., 1], X[..., 2]
    panza = .018*np.cos(np.clip(z/h*2.2, -1.5, 1.5))*np.cos(np.clip(x/w*2.4, -1.5, 1.5)); D = caja_r(np.stack([x, y - f/2 - panza*.5*(y > f*.4), z], -1), (0, 0, 0), (w*(1 - .10*s01(z, 0, h/2) + 0*z).max(), f, h), .045); D = np.maximum(D, (np.abs(x) - w/2 + .030*s01(z, h*.18, h*.5)**2*1.)); bol = caja_r(X, (0, f + .012, -h*.17), (w*.78, .062, h*.46), .026); D2 = np.minimum(D, bol + .0); D2 = D2 + .006*np.exp(-((D - bol)/.012)**2)*0; lat = np.minimum(caja_r(X, (w/2 - .002, f*.48, -h*.26), (.046, f*.66, h*.36), .020), caja_r(X, (-w/2 + .002, f*.48, -h*.26), (.046, f*.66, h*.36), .020)); D2 = np.minimum(D2, lat); from pintura import fbm
    ru = (fbm(X.reshape(-1, 3), (.07, .07, .045), 3, 5) - .5).reshape(D2.shape)*.016*s01(y, .01, .04); V, F = R.malla(ndi.gaussian_filter(D2 + ru, 1.1), .0125); M = Matrix.Translation((0, y0, zt - h/2)); L = [pz("mochila", V, F, "lona", color=color, hueso="UpperTorso")]; A = BVHTree.FromPolygons([Vector(v) for v in V], F.tolist())
    def sobre(p, d, a=.001): r = A.ray_cast(Vector(np.array(p) + np.array(d)*.5), Vector(-np.array(d, float))); return (np.array(r[0]) + np.array(r[1])*a) if r[0] is not None else np.array(p)
    def cierre(pts, r=.0024): q = np.array(pts); q[1:-1] = .5*q[1:-1] + .25*(q[:-2] + q[2:]); v, f_, _ = tubo(q, r, 6); L.append(pz("cierre", v, f_, "plastico", color=(.05, .05, .055), hueso="UpperTorso")); v, f_ = caja((.007, .004, .015), .001, 1); L.append(mueve(pz("jaladera", v, f_, "metal", color=(.55, .55, .56), oxido=.1, hueso="UpperTorso"), Matrix.Translation(q[int(len(q)*.72)] + np.array([0, .003, -.004]))))
    cierre([sobre((w*.46*math.cos(a), f*.62, h*.10 + h*.40*math.sin(a)), (math.cos(a)*.75, .25, max(math.sin(a), 0)*.9 + .02)) for a in np.linspace(-.25, math.pi + .25, 34)]); cierre([sobre((x_, f, z_), (0, 1, .15)) for x_, z_ in zip(np.linspace(-w*.36, w*.36, 24), -h*.17 + h*.185 - .0*np.linspace(-1, 1, 24)**2)], .002)
    v, f_ = caja((.050, .003, .028), .0008, 1); L.append(mueve(pz("etiqueta", v, f_, "cuero", color=(.30, .30, .31), hueso="UpperTorso"), Matrix.Translation(sobre((0, f, -h*.24), (0, 1, 0), .0005)))); a = np.linspace(0, np.pi, 14); v, f_, _ = tubo(np.stack([.035*np.cos(a), 0*a + .022, h/2 - .008 + .030*np.sin(a)], 1), .0055, 7); L.append(pz("asa", v, f_, "lona", color=vivos, hueso="UpperTorso")); L = [mueve(p, M) for p in L]
    c = np.array([0, J["pecho"][1] + .005, J["hombro_L"][2] - .115*e])
    for s in (1, -1):
        if rota and s < 0: continue
        u = np.linspace(0, 1, 36); fi = np.radians(np.interp(u, [0, 1], [38, 202])); la = s*1.25*s01(u, .62, 1.); dirs = [np.array([x_, math.cos(t), math.sin(t)])/math.hypot(1, x_) for t, x_ in zip(fi, la)]; xs = s*e*np.interp(u, [0, .22, .5, .75, 1], [.082, .096*aparta, .104*aparta, .100*aparta, .070]); cen = [c + np.array([0, 0, -.10*e*s01(t, .58, 1.)]) for t in u]; L.append(correa(S, cen, dirs, xs, .052*e, .0095, color=color)); L.append(correa(S, cen, dirs, xs, .020*e, .0112, color=vivos, n="cinta"))
        fin = L[-2]["V"][L[-2]["loc"][:, 0] > .97].mean(0); p2 = np.array([s*w*.40, y0 + .03, zt - h*.86]); med = np.array([s*(abs(fin[0]) + .040*e), (fin[1] + p2[1])/2, (fin[2] + p2[2])/2 - .004]); t = np.linspace(0, 1, 16)[:, None]; q = (1 - t)**2*fin + 2*t*(1 - t)*med + t**2*p2; r = []
        for v in q: b = S["A"].find_nearest(Vector(v)); n_ = np.array(b[1]); d_ = (v - np.array(b[0])) @ n_; r.append(v + n_*max(0, .007 - d_) if b[0] is not None else v)
        q = np.array(r); q[1:-1] = .5*q[1:-1] + .25*(q[:-2] + q[2:]); tg = np.gradient(q, axis=0); tg /= np.linalg.norm(tg, axis=1, keepdims=True); nn = np.array([np.array(S["A"].find_nearest(Vector(v))[1]) for v in q]); la = np.cross(tg, nn); la /= np.linalg.norm(la, axis=1, keepdims=True); G = np.stack([q - la*.011, q + la*.011], 1); V, F, _, uv = tapete(G, np.repeat(nn[:, None], 2, 1), .0022); L.append(pz("cinta_baja", V, F, "lona", color=vivos, W=pesos_en(S, V), loc=uv)); v, f_ = caja((.034, .006, .026), .0015, 1); L.append(pz("hebilla", v @ np.stack([la[1], nn[1], tg[1]], 1).T + q[1] + nn[1]*.004, f_, "plastico", color=(.06, .06, .065), W=np.repeat(pesos_en(S, q[1:2]), len(v), 0)))
    return L

# =========================================================================== armas de mano (en el puño derecho: Z sale por el pulgar, -Y es el lado de los nudillos, el que pega)
def hoja(P, grueso=.0032, filo=.35, x=0.):
    """hoja de metal: contorno [(z, y_lomo, y_filo)…]; el filo se adelgaza hasta casi nada"""
    P = np.array(P, float); V = []; F = []; n = len(P)
    for z, a, b in P: m = b + (a - b)*filo; V += [(x - grueso/2, a, z), (x + grueso/2, a, z), (x + grueso/2, m, z), (x + .00025, b, z), (x - .00025, b, z), (x - grueso/2, m, z)]
    for i in range(n - 1):
        for j in range(6): a, b = i*6 + j, i*6 + (j + 1) % 6; F += [(a, b, b + 6), (a, b + 6, a + 6)]
    for i, s in ((0, 1), (n - 1, -1)): k = i*6; F += [(k, k + j, k + j + 1)[::s] for j in range(1, 5)]
    V, F = np.array(V), np.array(F); N = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]]); c = V[F].mean(1) - V.mean(0); F = F if (N*c).sum() > 0 else F[:, ::-1]; return vivo(V, F, 25)
def encintado(z0, z1, rx, ry, vueltas=17, r=.0011):
    """mango forrado de cinta: cada vuelta se nota"""
    n = vueltas*4; pr = []
    for i in range(n + 1): t = i/n; pr.append((1 + .12*((i % 4)/4.) + .03*math.sin(t*37), z0 + (z1 - z0)*t))
    V, F = torno(pr, 14); return V*np.array([rx, ry, 1.]), F

def guillotina():
    """hoja de 40 cm de una guillotina de papel, con 17 vueltas de cinta de aislar por mango"""
    b = .062; L = [pz("hoja", *hoja([(b - .03, .010, -.012), (b, .012, -.030), (b + .05, .012, -.042), (b + .30, .010, -.048), (b + .37, .006, -.046), (b + .40, .002, -.020)], .0042, .30), "metal", color=(.66, .67, .69), r=.24, oxido=.22, rayas=1., sangre=[((0, -.040, b + .30), .075, 1.), ((0, -.03, b + .12), .035, .8)], sangre_local=True)]
    for z in (b + .012, b + .034): L.append(pz("hoyo", *cil((-.0024, .002, z), (.0024, .002, z), .0042, n=12), "liso", color=(.03, .03, .03), r=.9))
    L.append(pz("cinta", *encintado(-.066, b + .002, .0125, .0185), "plastico", color=(.055, .055, .06), r=.30, golpes=.1)); return L
def machete():
    b = .066; L = [pz("hoja", *hoja([(b - .02, .010, -.014), (b, .011, -.026), (b + .10, .012, -.031), (b + .28, .013, -.042), (b + .38, .010, -.050), (b + .44, 0, -.040), (b + .475, -.012, -.018)], .0030, .22), "metal", color=(.60, .61, .62), r=.30, oxido=.40, rayas=1., sangre=[((0, -.045, b + .36), .07, .9)], sangre_local=True)]; pr = [(.80, -.072), (1.12, -.068), (1.2, -.056), (.92, -.035), (.95, 0), (1.05, .03), (1.02, .058), (.9, .068)]; V, F = torno(pr, 16); L.append(pz("cacha", V*np.array([.0125, .0170, 1]), F, "madera", color=(.42, .26, .15)))
    for z in (-.045, 0, .045): L.append(pz("remache", *cil((-.0138, 0, z), (.0138, 0, z), .0038, n=10), "metal", color=(.75, .62, .30), oxido=.05))
    return L
def cuchillo():
    b = .058; L = [pz("hoja", *hoja([(b, .008, -.012), (b + .03, .008, -.018), (b + .13, .007, -.017), (b + .17, .005, -.010), (b + .195, .003, .000)], .0018, .25), "metal", color=(.72, .73, .75), r=.20, oxido=.06, rayas=.7, sangre=[((0, -.01, b + .13), .045, .8)], sangre_local=True)]; V, F = torno([(.7, -.060), (1., -.055), (1.05, -.03), (.92, 0), (1., .035), (1.1, .056), (.8, .060)], 14); L.append(pz("cacha", V*np.array([.0095, .0145, 1]), F, "plastico", color=(.06, .06, .065))); [L.append(pz("remache", *cil((-.0104, 0, z), (.0104, 0, z), .0026, n=8), "metal", color=(.8, .8, .82), oxido=0.)) for z in (-.03, 0, .03)]; return L
def hacha():
    """hacha de emergencia: mango de madera curvo y cabeza roja con filo limpio"""
    z = np.linspace(-.13, .42, 26); y = .006*np.sin((z + .13)/.55*np.pi*1.5); r = np.interp(z, [-.13, -.11, -.05, .10, .38, .42], [.017, .0185, .0145, .0135, .0150, .0150]); V, F, _ = tubo(np.stack([0*z, y, z], 1), r, 12); L = [pz("mango", V*np.array([.78, 1, 1]), F, "madera", color=(.60, .42, .24), sangre=[((0, 0, .32), .07, .8)], sangre_local=True)]; z0 = .375; c = [(z0 - .024, .034, -.02, .011), (z0 - .034, 0, -.075, .0)]
    V, F = perfil([(.040, -.020), (.040, .022), (.012, .026), (-.030, .030), (-.078, .058), (-.100, .062), (-.108, .030), (-.110, 0), (-.106, -.034), (-.094, -.062), (-.074, -.052), (-.030, -.026), (.012, -.024)], -.011, .011, .003); V = V[:, [2, 0, 1]] + np.array([0, 0, z0]); q = np.clip((-V[:, 1] - .02)/.085, 0, 1); V[:, 0] *= 1 - .93*q**1.1; F = F if True else F; Nn = T.normales(V, F); F = F if ((V - V.mean(0))*Nn).sum() > 0 else F[:, ::-1]; fil = V[F].mean(1)[:, 1] < -.078; L += [pz("cabeza_hacha", *vivo(*T.compacta(V, F[~fil]), 30), "pintado", color=(.62, .06, .05), golpes=.9, r=.42, sangre=[((0, -.07, z0), .06, .8)], sangre_local=True), pz("filo", *vivo(*T.compacta(V, F[fil]), 30), "metal", color=(.72, .72, .73), r=.25, oxido=.12, rayas=1., sangre=[((0, -.10, z0 + .02), .05, 1.)], sangre_local=True)]; return L
def barreta():
    """pata de cabra roja, despintada donde se usa"""
    q = np.array([(0, .030, -.205), (0, .012, -.190), (0, 0, -.165), (0, 0, -.05), (0, 0, .20), (0, 0, .43), (0, -.006, .465), (0, -.030, .488), (0, -.058, .480), (0, -.078, .452)]); from scipy.interpolate import PchipInterpolator; s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(q, axis=0), axis=1))]; t = np.linspace(0, s[-1], 60); p = PchipInterpolator(s, q)(t); u = t/s[-1]; V, F, _ = tubo(p, .0112, 6); m = len(p); ap = np.interp(u, [0, .05, .10, .88, .94, 1], [.18, .5, 1, 1, .6, .16]); an = np.interp(u, [0, .06, .12, .86, .94, 1], [1.7, 1.35, 1, 1, 1.35, 1.75]); tg = np.gradient(p, axis=0); tg /= np.linalg.norm(tg, axis=1, keepdims=True); no = np.cross(tg, [1., 0, 0])
    for i in range(m): k = slice(i*6, i*6 + 6); d = V[k] - p[i]; V[k] = p[i] + np.outer(d[:, 0]*an[i], [1, 0, 0]) + np.outer(d @ no[i]*ap[i], no[i])
    V[-2], V[-1] = p[0], p[-1]; return [pz("barreta", *vivo(V, F, 28), "pintado", color=(.55, .05, .045), golpes=.62, r=.42, abajo=(.42, .41, .40), sangre=[((0, -.05, .47), .08, 1.)], sangre_local=True)]
def trapeador():
    V, F = torno([(.011, -.62), (.0125, -.615), (.0125, .70), (.011, .705)], 12); L = [pz("palo", V, F, "madera", color=(.66, .52, .33))]; V, F = torno([(.016, .67), (.024, .675), (.028, .72), (.026, .735), (.012, .74)], 14); L.append(pz("casquillo", V, F, "plastico", color=(.16, .30, .55))); rg = np.random.default_rng(4)
    for i in range(46): a = rg.uniform(0, 6.28); r0 = rg.uniform(.004, .022); lg = rg.uniform(.17, .25); s = np.linspace(0, 1, 7); ab = rg.uniform(.03, .085); d = np.array([math.cos(a), math.sin(a)]); q = np.stack([d[0]*(r0 + ab*s**1.4) + .010*np.sin(s*7 + i), d[1]*(r0 + ab*s**1.4) + .010*np.cos(s*6 + 2*i), .73 + lg*s], 1); V, F, _ = tubo(q, np.interp(s, [0, .8, 1], [.0062, .0070, .0045]), 5); L.append(pz("mecha", V, F, "tela", color=(.70, .68, .60), sucio=.55))
    return L
def macana():
    V, F = torno([(.010, -.10), (.0145, -.095), (.0145, -.088), (.0128, -.082)] + [(.0132 + .0008*(i % 2), -.08 + .0075*i) for i in range(20)] + [(.0142, .075), (.0142, .40), (.0135, .415), (.008, .422)], 18); L = [pz("macana", V, F, "plastico", color=(.05, .05, .055), r=.33, golpes=.35, sangre=[((0, 0, .36), .06, .8)], sangre_local=True)]; V, F = torno([(.0128, 0), (.0135, .004), (.0132, .10), (.0138, .115), (.010, .120)], 14); L.append(mueve(pz("macana", V, F, "plastico", color=(.05, .05, .055), r=.33, golpes=.3), M4(0, 0, .085, 90))); return L

def ballesta(lapiz=True):
    """ballesta plegable de aluminio; dispara lápices. Z = hacia donde apunta, Y+ = arriba"""
    al = dict(mat="metal", color=(.70, .71, .73), oxido=0., rayas=.7, r=.30); ne = dict(mat="plastico", color=(.07, .07, .075), r=.4, golpes=.2); L = []; add = lambda n, VF, d: L.append(pz(n, *VF, **d))
    add("riel", caja((.026, .020, .46), .003, 2, (0, .045, .16)), al); add("riel", caja((.034, .007, .40), .0015, 1, (0, .058, .18)), ne); [add("hueco", caja((.0268, .009, .040), .003, 1, (0, .045, z)), dict(mat="liso", color=(.03, .03, .03), r=.8)) for z in (.10, .16, .22, .28)]; V, F = caja((.026, .036, .105), .010, 2); add("puño", (V @ np.array(Matrix.Rotation(math.radians(78), 3, "X")).T + (0, -.012, -.002), F), ne)
    V, F = aro(.020, .0024, 18, 6, "x", (math.pi*.95, math.pi*2.05)); add("guardamonte", (V + (0, .034, .052), F), al); add("gatillo", caja((.006, .022, .005), .002, 1, (0, .024, .050)), al); [add("culata", cil((s*.011, .045, -.06), (s*.011, .038, -.235), .0055, n=10), al) for s in (1, -1)]; add("cantonera", caja((.034, .085, .016), .006, 2, (0, .030, -.243)), ne); add("mira", caja((.012, .014, .010), .002, 1, (0, .072, .02)), ne); add("mira", caja((.004, .016, .006), .001, 1, (0, .072, .35)), ne); add("bloque", caja((.060, .026, .040), .005, 2, (0, .046, .385)), al)
    for s in (1, -1): q = np.array([(s*.028, .048, .392), (s*.095, .050, .402), (s*.165, .050, .384), (s*.215, .049, .345), (s*.232, .049, .322)]); from scipy.interpolate import CubicSpline; p = CubicSpline(range(5), q)(np.linspace(0, 4, 16)); V, F, _ = tubo(p, np.interp(np.linspace(0, 1, 16), [0, 1], [.0085, .0045]), 8); V[:, 1] = .049 + (V[:, 1] - .049)*1.5; add("pala", (V, F), al); V, F = torno([(.011, -.005), (.013, -.003), (.0105, 0), (.013, .003), (.011, .005)], 16); add("polea", (V[:, [0, 2, 1]] + (s*.232, .049, .322), F[:, ::-1]), ne); add("cuerda", tubo(np.array([(s*.232, .049, .312), (s*.12, .054, .215), (0, .060, .115)]), .0014, 5)[:2], dict(mat="lona", color=(.85, .83, .76)))
    if lapiz: L += [mueve(q, M4(0, .0655, .105)) for q in lapiz_(.24)]
    return L
def lapiz_(largo=.18, color=(.93, .68, .10)):
    V, F = torno([(.0036, 0), (.0036, largo - .022)], 6); L = [pz("lapiz", *vivo(V, F, 30), "pintado", color=color, golpes=.15, abajo=(.7, .5, .3), metal_abajo=0.)]; V, F = torno([(.0036, largo - .022), (.0012, largo - .006)], 12); L.append(pz("punta_madera", V, F, "madera", color=(.80, .62, .40))); V, F = torno([(.0012, largo - .006), (.0002, largo)], 8); L.append(pz("grafito", V, F, "liso", color=(.08, .08, .085), r=.4)); V, F = torno([(.0038, -.010), (.0039, -.008), (.0036, -.005), (.0039, -.002), (.0038, .001)], 12); L.append(pz("casquillo", V, F, "metal", color=(.78, .76, .55), oxido=0.)); V, F = torno([(.0024, -.019), (.0036, -.017), (.0036, -.009)], 12); L.append(pz("goma", V, F, "goma", color=(.88, .48, .50))); return L

def botiquin():
    """maletín blanco con cruz roja: el asa va en el puño y la caja cuelga hacia -Z"""
    L = []; bl = dict(mat="plastico", color=(.88, .88, .86), r=.38, golpes=.25, abajo=(.55, .54, .52)); L.append(pz("asa", *tubo(np.array([(0, -.058, -.036), (0, -.056, -.010), (0, -.040, .0), (0, .040, .0), (0, .056, -.010), (0, .058, -.036)]), .0078, 10)[:2], "plastico", color=(.10, .10, .11), r=.45)); V, F = caja((.095, .27, .20), .016, 3, (0, 0, -.140)); L.append(pz("botiquin", V, F, **bl, sangre=[((.05, .09, -.20), .05, .7)], sangre_local=True)); V, F = caja((.0975, .2725, .005), .001, 1, (0, 0, -.092)); L.append(pz("junta", V, F, "plastico", color=(.35, .35, .36)))
    for s in (1, -1): [L.append(pz("cruz", *caja((.0035, a, b), .0012, 1, (s*.0478, 0, -.150)), "pintado", color=(.72, .05, .05), golpes=.3, abajo=(.85, .85, .83), metal_abajo=0.)) for a, b in ((.080, .027), (.027, .080))]
    for y in (-.08, .08): L.append(pz("broche", *caja((.0060, .026, .034), .002, 1, (.0480, y, -.092)), "metal", color=(.75, .75, .77), oxido=.1)); L.append(pz("broche", *caja((.0060, .026, .034), .002, 1, (-.0480, y, -.092)), "metal", color=(.75, .75, .77), oxido=.1))
    return L
def jeringa(liquido=(.30, .62, .95), brillo=1.2):
    """la dosis: émbolo hacia -Z, aguja hacia Z"""
    L = [pz("jeringa", *torno([(.0088, 0), (.0095, .001), (.0095, .088), (.0045, .096), (.0035, .104)], 18), "liso", color=(.86, .92, .95), r=.06, transparente=.28), pz("liquido", *torno([(.0080, .006), (.0082, .007), (.0082, .070), (.0075, .072)], 14), "luz", color=liquido, brillo=brillo), pz("embolo", *une(cil((0, 0, -.052), (0, 0, .004), .0032, n=8), cil((0, 0, -.056), (0, 0, -.052), .0115, n=16), cil((0, 0, .001), (0, 0, .006), .0083, n=14), caja((.036, .012, .003), .001, 1, (0, 0, 0))), "plastico", color=(.90, .90, .89), r=.35), pz("aguja", *cil((0, 0, .102), (0, 0, .145), .0009, .0003, 6), "metal", color=(.85, .85, .87), oxido=0., r=.15)]
    for i in range(7): L.append(pz("raya", *cil((0, 0, .014 + i*.0095), (0, 0, .0146 + i*.0095), .00965, n=16), "liso", color=(.1, .1, .1)))
    return L
def celular(gatos=False):
    """en la palma: la pantalla mira hacia X (sale de la palma), arriba = Z"""
    import cv2
    W, H = 230, 470; im = np.zeros((H, W, 4), np.uint8); im[...] = (20, 26, 40, 255); [cv2.rectangle(im, (22 + 50*(i % 4), 180 + 62*(i//4)), (56 + 50*(i % 4), 214 + 62*(i//4)), tuple(int(x) for x in np.random.default_rng(i).integers(70, 240, 3)) + (255,), -1) for i in range(16)]; cv2.putText(im, "12:58", (46, 110), cv2.FONT_HERSHEY_DUPLEX, 1.5, (235, 240, 245, 255), 2, cv2.LINE_AA); V, F = caja((.0088, .073, .150), .0040, 3); L = [pz("celular", V, F, "plastico", color=(.86, .62, .70) if gatos else (.07, .07, .075), r=.3, golpes=.1)]; y, z = np.meshgrid(np.linspace(-.0335, .0335, 3), np.linspace(-.072, .072, 5), indexing="ij"); V = np.stack([np.full(y.size, .0046), y.ravel(), z.ravel()], 1); F = np.array([t for i in range(2) for j in range(4) for a in [i*5 + j] for t in ((a, a + 5, a + 6), (a, a + 6, a + 1))]); L.append(pz("pantalla", V, F, "pantalla", loc=np.stack([y.ravel()/.067 + .5, z.ravel()/.144 + .5], 1), dibujo=im, brillo=.9)); L.append(pz("camara", *une(*[cil((-.0044, .020, z_), (-.0062, .020, z_), .0058, n=14) for z_ in (.058, .040)]), "plastico", color=(.05, .05, .06), r=.1))
    if gatos: g = _calca_gatos(); y, z = np.meshgrid(np.linspace(-.032, .032, 2), np.linspace(-.066, .030, 2), indexing="ij"); V = np.stack([np.full(4, -.0047), y.ravel(), z.ravel()], 1); L.append(pz("calcas", V, np.array([(0, 3, 2), (0, 1, 3)]), "papel", loc=np.stack([1 - (y.ravel() + .032)/.064, (z.ravel() + .066)/.096], 1), dibujo=g, color=(.86, .62, .70)))
    return L
def _gato(im, x, y, r, c, ojos=(20, 20, 20)):
    import cv2
    q = lambda *p: np.array(p, np.int32); c = tuple(c) + (255,); [cv2.fillConvexPoly(im, q((x + s*int(r*.95), y - int(r*1.35)), (x + s*int(r*.20), y - int(r*.75)), (x + s*int(r*.95), y - int(r*.15))), c, cv2.LINE_AA) for s in (1, -1)]; cv2.ellipse(im, (x, y), (int(r), int(r*.88)), 0, 0, 360, c, -1, cv2.LINE_AA); [cv2.ellipse(im, (x + s*int(r*.40), y - int(r*.10)), (max(1, int(r*.14)), max(1, int(r*.20))), 0, 0, 360, tuple(ojos) + (255,), -1, cv2.LINE_AA) for s in (1, -1)]; cv2.fillConvexPoly(im, q((x - int(r*.12), y + int(r*.18)), (x + int(r*.12), y + int(r*.18)), (x, y + int(r*.32))), (215, 110, 120, 255), cv2.LINE_AA)
    for s in (1, -1): [cv2.line(im, (x + s*int(r*.35), y + int(r*(.28 + .10*k))), (x + s*int(r*1.2), y + int(r*(.18 + .20*k))), tuple(ojos) + (255,), max(1, int(r*.05)), cv2.LINE_AA) for k in (0, 1)]
def _calca_gatos():
    im = np.zeros((300, 200, 4), np.uint8); [_gato(im, *a) for a in ((52, 70, 30, (250, 250, 248)), (142, 110, 32, (245, 165, 70)), (62, 178, 31, (120, 122, 128)), (146, 232, 28, (40, 40, 44), (240, 220, 90)))]; return im

# =========================================================================== extintor
def extintor(corto=1.):
    """tanque rojo: la manija queda en el origen y el cuerpo cuelga hacia -Z"""
    r = .058; z0 = -.045; h = .37*corto; L = [pz("tanque", *torno([(r*.86, z0 - h - .012), (r*.92, z0 - h - .012), (r*.92, z0 - h), (r, z0 - h + .010), (r, z0 - .075), (r*.93, z0 - .045), (r*.72, z0 - .020), (r*.36, z0 - .006), (.017, z0)], 30), "pintado", color=(.62, .045, .04), golpes=.32, r=.28)]; import cv2; im = np.zeros((300, 380, 4), np.uint8); im[...] = (232, 230, 222, 255); cv2.rectangle(im, (0, 0), (380, 62), (190, 30, 25, 255), -1); cv2.putText(im, "EXTINTOR", (56, 46), cv2.FONT_HERSHEY_DUPLEX, 1.55, (250, 250, 246, 255), 3, cv2.LINE_AA); cv2.putText(im, "PQS  ABC", (92, 108), cv2.FONT_HERSHEY_DUPLEX, 1.1, (30, 30, 30, 255), 2, cv2.LINE_AA); [cv2.rectangle(im, (24 + 118*i, 130), (118 + 118*i, 210), c + (255,), -1) for i, c in enumerate(((40, 110, 60), (190, 50, 35), (40, 80, 150)))]; [cv2.line(im, (26, 232 + 16*k), (350 - 40*(k % 3), 232 + 16*k), (90, 90, 90, 255), 3) for k in range(4)]
    a = np.radians(np.linspace(-62, 62, 17)); zz = np.linspace(z0 - .28*corto, z0 - .11, 4); A, Z = np.meshgrid(a, zz, indexing="ij"); V = np.stack([(r + .0006)*np.cos(A), (r + .0006)*np.sin(A), Z], -1).reshape(-1, 3); F = np.array([t for i in range(16) for j in range(3) for q in [i*4 + j] for t in ((q, q + 4, q + 5), (q, q + 5, q + 1))]); L.append(pz("rotulo", V, F, "papel", loc=np.stack([(A.ravel() + a[-1])/(2*a[-1]), (Z.ravel() - zz[0])/(zz[-1] - zz[0])], 1), dibujo=im, sucio=.2)); L.append(pz("valvula", *une(cil((0, 0, z0 - .004), (0, 0, z0 + .030), .015, n=16), caja((.026, .040, .024), .004, 1, (0, 0, z0 + .030))), "metal", color=(.72, .62, .36), oxido=.1)); L.append(pz("manija", *caja((.018, .115, .005), .002, 1, (0, -.030, -.010)), "metal", color=(.12, .12, .125), oxido=.05, r=.4)); L.append(mueve(pz("manija", *caja((.016, .105, .004), .0018, 1), "metal", color=(.12, .12, .125), oxido=.05, r=.4), M4(0, -.026, .012, 9))); V, F = cil((-.022, .020, z0 + .030), (-.030, .020, z0 + .030), .013, n=18); L.append(pz("manometro", V, F, "metal", color=(.8, .8, .8), oxido=0.)); V, F = aro(.010, .0012, 16, 5, "x"); L.append(pz("seguro", V + (.020, -.012, .004), F, "metal", color=(.85, .80, .55), oxido=0.)); return L
def manguera(p, r=.0078, n=10, W=None): V, F, X = tubo(p, r, n, W); q = pz("manguera", V, F, "goma", color=(.06, .06, .062)); q["W"] = X; return q
def boquilla(): return [pz("boquilla", *torno([(.0085, -.10), (.0095, -.098), (.0095, -.045), (.0080, -.040), (.0095, -.030), (.0165, .0), (.0170, .002), (.0140, .001), (.0070, -.03)], 18, False), "plastico", color=(.05, .05, .055), r=.4)]


# =========================================================================== armadura ligera (la que BARK manda en cajas)
def superficie_todo(P):
    """toda la ropa puesta, con sus pesos (para lo que va en brazos y piernas)"""
    L = [p for p in P.vestido if p.get("zona") is not None and p["n"] not in ("zapato", "suela")]; V = np.vstack([p["V"] for p in L] + [P.ctx.B]); k = np.cumsum([0] + [len(p["V"]) for p in L]); W = np.vstack([p["W"] for p in L] + [P.ctx.BW]); F = np.vstack([p["F"] + a for p, a in zip(L, k)] + [T.tris(P.ctx.BF) + k[-1]]); return dict(V=V, F=F, W=W, A=BVHTree.FromPolygons([Vector(v) for v in V], F.tolist()), t=cKDTree(V))
def _contorno(C, n):
    """polígono (a, b) -> radio según el ángulo, con las esquinas un poco redondeadas"""
    C = np.array(C, float); th = np.arange(n*4)*2*np.pi/(n*4); R = []
    for t in th:
        d = np.array([math.cos(t), math.sin(t)]); b = 9.
        for p, q in zip(C, np.roll(C, -1, 0)):
            e = q - p; den = d[0]*e[1] - d[1]*e[0]
            if abs(den) < 1e-12: continue
            r = (p[0]*e[1] - p[1]*e[0])/den; u = (p[0]*d[1] - p[1]*d[0])/den
            if r > 0 and -1e-9 <= u <= 1 + 1e-9: b = min(b, r)
        R.append(b)
    R = ndi.gaussian_filter1d(np.array(R), 1.6, mode="wrap")[::4]; return np.arange(n)*2*np.pi/n, R
ANILLOS, ALTURA = (0, .34, .64, .84, .945, 1.), (1., 1., 1., 1., .90, .30)
def _arma_placa(pos, n, grueso):
    """pos(ro, i, alto) -> punto; anillos del centro a la orilla más un faldón que se mete en la tela"""
    V, U = [pos(0, 0, grueso)], [0.]; m = len(ANILLOS)
    for r, h in list(zip(ANILLOS, ALTURA))[1:]: V += [pos(r, i, h*grueso) for i in range(n)]; U += [r]*n
    V += [pos(1., i, -.005) for i in range(n)]; U += [1.]*n; F = [(0, 1 + i, 1 + (i + 1) % n) for i in range(n)]
    for k in range(m - 1): a, b = 1 + k*n, 1 + (k + 1)*n; F += [t for i in range(n) for j in [(i + 1) % n] for t in ((a + i, b + i, b + j), (a + i, b + j, a + j))]
    V, F = np.array(V), np.array(F); return V, F, np.array(U)
def placa(P, S, c, d, contorno, grueso=.009, arriba=(0, 0, 1), n=34, nombre="placa", color=(.085, .087, .095), rigida=True, hueso=None, sube=0., **k):
    """placa sobre el cuerpo, vista desde la dirección d; se curva como lo que tiene debajo pero lisa"""
    d = np.asarray(d, float)/np.linalg.norm(d); c = np.asarray(c, float); up = np.asarray(arriba, float); up = up - d*(up @ d); up /= np.linalg.norm(up); la = np.cross(up, d); th, R = _contorno(contorno, n); Q = [(0., 0.)] + [(r*R[i]*math.cos(th[i]), r*R[i]*math.sin(th[i])) for r in (.3, .55, .8, 1.) for i in range(0, n, 2)]; H = []; A = []
    for a, b in Q:
        r = pega_a(S, c + la*a + up*b, d, 0., .45)
        if r is None: continue
        h = (r[0] - c) @ d
        if h > -.16: H.append(h); A.append((a, b))
    A, H = np.array(A), np.array(H); f = lambda a, b: np.stack([a*0 + 1, a, b, a*a, a*b, b*b, a*a*b, b*b*a], -1); w = np.ones(len(H))
    for _ in range(4): x = np.linalg.lstsq(f(A[:, 0], A[:, 1])*w[:, None], H*w, rcond=None)[0]; e = H - f(A[:, 0], A[:, 1]) @ x; w = np.where(e < -.012, .25, 1.)
    z = max(0, np.percentile(H - f(A[:, 0], A[:, 1]) @ x, 95)) + sube
    def pos(r, i, h): a, b = r*R[i]*math.cos(th[i]), r*R[i]*math.sin(th[i]); return c + la*a + up*b + d*(float(f(np.array(a), np.array(b)) @ x) + z + h)
    V, F, U = _arma_placa(pos, n, grueso); N = T.normales(V, F); F = F if (N[0] @ d) > 0 else F[:, ::-1]; mx = R.max(); loc = np.stack([(V - c) @ la/mx, (V - c) @ up/mx, U], 1); W = pesos_en(S, V); W = np.repeat(W[U < 1.1].mean(0, keepdims=True), len(V), 0) if rigida else W; q = pz(nombre, V, F, "plastico", W=W, loc=loc, placa=True, color=color, r=.42, golpes=.30, aplasta=.007); q.update(k)
    if hueso: q["hueso"] = hueso
    return q
def placa_miembro(P, S, l, a, b, t0, t1, fi, dfi, grueso=.008, n=34, nombre="placa", color=(.085, .087, .095), esquina=3.2, hueso=None, mezcla=None, **k):
    """placa que abraza un brazo o una pierna: de t0 a t1 del hueso a-b, centrada en el ángulo fi (0 = enfrente, 90 = afuera)"""
    s = 1 if l == "L" else -1; A, B = P.J[f"{a}_{l}"], P.J[f"{b}_{l}"]; L = np.linalg.norm(B - A); u = (B - A)/L; f = np.array([0, -1., 0]); f = f - u*(f @ u); f /= np.linalg.norm(f); o = np.cross(f, u); o = o if o[0]*s > 0 else -o; th = np.arange(n)*2*np.pi/n; R = (np.abs(np.cos(th))**esquina + np.abs(np.sin(th))**esquina)**(-1/esquina); rad = lambda g: f*math.cos(g) + o*math.sin(g); D, H = [], []; tc, dt = (t0 + t1)/2, (t1 - t0)/2
    for x in np.linspace(-1, 1, 7):
        for y in np.linspace(-1, 1, 9):
            t, g = tc + x*dt, math.radians(fi + y*dfi); r = S["A"].ray_cast(Vector(A + u*L*t + rad(g)*.22), Vector(-rad(g)), .24)
            if r[0] is not None: D.append((x, g)); H.append((np.array(r[0]) - A - u*L*t) @ rad(g))
    D, H = np.array(D), np.array(H); ba = lambda x, g: np.stack([x*0 + 1, x, x*x, np.cos(g), np.sin(g), np.cos(2*g), np.sin(2*g), x*np.cos(g), x*np.sin(g)], -1); X = np.linalg.lstsq(np.vstack([ba(D[:, 0], D[:, 1]), np.eye(9)*.02]), np.r_[H, np.zeros(9)], rcond=None)[0]; z = max(0, np.percentile(H - ba(D[:, 0], D[:, 1]) @ X, 94))
    def pos(r, i, h): x, y = r*R[i]*math.cos(th[i]), r*R[i]*math.sin(th[i]); g = math.radians(fi + y*dfi); return A + u*L*(tc + x*dt) + rad(g)*(float(ba(np.array(x), np.array(g)) @ X) + z + h)
    V, F, U = _arma_placa(pos, n, grueso); N = T.normales(V, F); F = F if (N[0] @ rad(math.radians(fi))) > 0 else F[:, ::-1]; loc = np.stack([(V - A) @ u/L/dt - tc/dt, U*0, U], 1); W = np.zeros((len(V), 15))
    for h, w in (mezcla or {("Left" if l == "L" else "Right") + ("UpperArm" if b == "codo" else "LowerArm" if b == "muneca" else "UpperLeg" if b == "rod" else "LowerLeg"): 1.}).items(): W[:, P.HUESOS.index(h)] = w
    q = pz(nombre, V, F, "plastico", W=W, loc=loc, placa=True, color=color, r=.42, golpes=.30, aplasta=.006); q.update(k); return q

def armadura(P, sin=(), dano=.30, rayones=False, color=(.085, .087, .095), piernas=False):
    """placas negras flexibles sobre el chaleco: pecho, espalda, abdomen, hombros, brazos, codos y antebrazos"""
    J, e = P.J, P.J["coronilla"][2]/1.75; S, Q = superficie_tronco(P), superficie_todo(P); L = []; pe, ci, ho = J["pecho"], J["cintura"], J["hombro_L"]; fem = P.K["genero"] == "female"; an = np.linalg.norm(J["hombro_L"] - J["hombro_R"])/.36; zc = ho[2] - .125*e
    def pon(n, q): L.append(dict(q, n=n)) if n not in sin else None
    a = .118*an; pon("peto", placa(P, S, (0, pe[1], zc), (0, -1, 0), [(-a*.62, .088*e), (a*.62, .088*e), (a, .030*e), (a*.96, -.045*e), (a*.55, -.098*e), (-a*.55, -.098*e), (-a*.96, -.045*e), (-a, .030*e)], .011, n=44, sube=.002, rayones=[(-.50 + .20*i, .62 - .05*i, -.18 + .20*i, -.42 - .05*i, .050) for i in range(4)] if rayones else ()))
    for i in range(2): w = a*(.80 - .05*i); pon(f"lama_{i}", placa(P, S, (0, ci[1], zc - (.128 + .050*i)*e), (0, -1, 0), [(-w, .023*e), (w, .023*e), (w*.94, -.024*e), (-w*.94, -.024*e)], .0085 - .0008*i, n=30))
    pon("espalda", placa(P, S, (0, pe[1], zc - .03*e), (0, 1, 0), [(-a*.55, .11*e), (a*.55, .11*e), (a*1.02, .05*e), (a*.92, -.10*e), (a*.5, -.15*e), (-a*.5, -.15*e), (-a*.92, -.10*e), (-a*1.02, .05*e)], .010, n=40))
    for l, s, X in (("L", 1, "Left"), ("R", -1, "Right")):
        h, c, m = J["hombro_" + l], J["codo_" + l], J["muneca_" + l]; u = (c - h)/np.linalg.norm(c - h); mz = {X + "UpperArm": .62, "UpperTorso": .38}; W1 = np.zeros((1, 15))
        for k, v in mz.items(): W1[0, P.HUESOS.index(k)] = v
        for i, (t, d, w, al, g) in enumerate(((-.02, (s*.72, 0, .70), .062, .058, .011), (.13, (s*.90, 0, .42), .060, .040, .0095), (.25, (s*.96, 0, .24), .056, .036, .0085))):
            q = placa(P, Q, h + u*np.linalg.norm(c - h)*t, d, [(w*math.cos(x)*1.05, al*math.sin(x)) for x in np.linspace(0, 2*np.pi, 13)[:-1]], g*e, n=30, sube=.0015*(2 - i)); q["W"] = np.repeat(W1, len(q["V"]), 0); pon(f"hombrera{i}_{l}", q)
        pon("brazo_" + l, placa_miembro(P, Q, l, "hombro", "codo", .42, .82, 95, 88, .0085*e)); pon("codera_" + l, placa_miembro(P, Q, l, "codo", "muneca", -.13, .13, 168, 78, .0095*e, esquina=2.3, mezcla={X + "UpperArm": .5, X + "LowerArm": .5})); pon("brazal_" + l, placa_miembro(P, Q, l, "codo", "muneca", .20, .80, 100, 118, .0085*e, n=38)); pon("brazal2_" + l, placa_miembro(P, Q, l, "codo", "muneca", .30, .70, 100, 60, .0125*e))
        if piernas: pon("muslo_" + l, placa_miembro(P, Q, l, "cad", "rod", .28, .74, 25, 80, .009*e)); pon("rodillera_" + l, placa_miembro(P, Q, l, "rod", "tob", -.12, .14, 0, 72, .011*e, esquina=2.3, mezcla={X + "UpperLeg": .5, X + "LowerLeg": .5})); pon("espinilla_" + l, placa_miembro(P, Q, l, "rod", "tob", .20, .80, 5, 88, .009*e))
    for q in L: q["golpes"] = dano; q["color"] = color
    return L

# =========================================================================== lo que se lleva puesto
def _anillo(P, S, l, t, n=28, alto=.0, a="codo", b="muneca", lejos=.12):
    """puntos alrededor de un brazo a la altura t del hueso, sobre lo que haya encima; regresa puntos, normales y eje"""
    A, B = P.J[f"{a}_{l}"], P.J[f"{b}_{l}"]; u = (B - A)/np.linalg.norm(B - A); f = np.array([0, -1., 0]); f = f - u*(f @ u); f /= np.linalg.norm(f); o = np.cross(f, u); c = A + (B - A)*t; Q, N = [], []
    for g in np.arange(n)*2*np.pi/n:
        d = f*math.cos(g) + o*math.sin(g); r = S["A"].ray_cast(Vector(c + d*lejos), Vector(-d), lejos); h = (np.array(r[0]) - c) @ d if r[0] is not None else .03; Q.append(h); N.append(d)
    h = ndi.gaussian_filter1d(np.array(Q), 1.5, mode="wrap") + alto; N = np.array(N); return c + N*h[:, None], N, u
def _hueso_brazo(l, t): return ("Left" if l == "L" else "Right") + "LowerArm"
def banda(Q, N, u, ancho, grueso, n, mat, **k):
    """cinta cerrada alrededor de una extremidad"""
    m = len(Q); pr = [(-ancho/2, -.001), (-ancho/2*.94, grueso), (ancho/2*.94, grueso), (ancho/2, -.001)]; V = np.vstack([Q[i] + u*x + N[i]*h for i in range(m) for x, h in pr]); F = np.array([t for i in range(m) for j in range(3) for a, b in [(i*4 + j, ((i + 1) % m)*4 + j)] for t in ((a, b, b + 1), (a, b + 1, a + 1))]); q = T.normales(V, F); F = F if (q[1::4]*N).sum() > 0 else F[:, ::-1]; return pz(n, *vivo(V, F, 50), mat, **k)
def pulsera(P, l="R", color=(.62, .04, .05), t=.93):
    """hilo rojo trenzado con su nudo"""
    S = superficie_todo(P); Q, N, u = _anillo(P, S, l, t, 26); L = []
    for k in range(2): a = np.arange(26)*2*np.pi/26*7 + k*np.pi; p = Q + N*(.0022 + .0012*np.cos(a))[:, None] + u*(.0016*np.sin(a))[:, None]; V, F, _ = tubo(np.vstack([p, p[:2]]), .0017, 5, tapas=False); L.append(pz("pulsera", V, F, "lona", color=color, hueso=_hueso_brazo(l, t)))
    V, F = esfera(Q[18] + N[18]*.0035, .0036, n=8); L.append(pz("pulsera", V, F, "lona", color=color, hueso=_hueso_brazo(l, t))); return L
def reloj(P, l="L", t=.90):
    S = superficie_todo(P); s = 1 if l == "L" else -1; Q, N, u = _anillo(P, S, l, t, 30); h = _hueso_brazo(l, t); L = [banda(Q, N, u, .017, .0022, "correa_reloj", "cuero", color=(.12, .10, .09), hueso=h)]; k = max(range(30), key=lambda i: N[i] @ np.array([s*.75, .55, .35])); c, n = Q[k], N[k]; la = np.cross(u, n); M = Matrix(np.vstack([np.column_stack([la, u, n, c + n*.001]), [0, 0, 0, 1]]).tolist()); L.append(mueve(pz("caja_reloj", *torno([(.0150, 0), (.0170, .001), (.0172, .0052), (.0160, .0068), (.0152, .0062)], 26), "metal", color=(.78, .78, .80), oxido=0., rayas=.3, r=.2, hueso=h), M)); import cv2; im = np.zeros((160, 160, 4), np.uint8); im[...] = (238, 238, 232, 255); [cv2.line(im, (int(80 + 62*math.sin(a)), int(80 - 62*math.cos(a))), (int(80 + 72*math.sin(a)), int(80 - 72*math.cos(a))), (25, 25, 25, 255), 4) for a in np.arange(12)*np.pi/6]; cv2.line(im, (80, 80), (80 - 16, 80 - 34), (20, 20, 20, 255), 7, cv2.LINE_AA); cv2.line(im, (80, 80), (80 + 12, 80 - 58), (20, 20, 20, 255), 5, cv2.LINE_AA); a = np.arange(24)*2*np.pi/24; V = np.vstack([[0, 0, .0064]] + [[.0153*math.cos(x), .0153*math.sin(x), .0063] for x in a]); L.append(mueve(pz("caratula", V, np.array([(0, 1 + i, 1 + (i + 1) % 24) for i in range(24)]), "papel", loc=V[:, :2]/.0306 + .5, dibujo=im, hueso=h), M)); return L
def cadena(P, color=(.82, .82, .84), baja=.085, r=.0021):
    """cadena de plata sobre la ropa, eslabón por eslabón"""
    S = superficie_tronco(P); c, e = P.ctx.cc, P.J["coronilla"][2]/1.75; a = np.linspace(-np.pi, np.pi, 90, endpoint=False); p = []
    for x in a: d = np.array([math.sin(x), -math.cos(x), 0]); f = max(0, math.cos(x)); z = c[2] + .012 - .055*e*(1 + math.cos(x))/2 - baja*e*f**2.2; o = np.array([0, c[1] - .01, z]); w = S["A"].ray_cast(Vector(o + d*.30), Vector(-d), .30); p.append(np.array(w[0]) + np.array(w[1])*.003 if w[0] is not None else o + d*.075)
    p = np.array(p)
    for _ in range(4): p = .5*p + .25*(np.roll(p, 1, 0) + np.roll(p, -1, 0))
    s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(np.vstack([p, p[:1]]), axis=0), axis=1))]; m = int(s[-1]/.0088); t = np.arange(m)*s[-1]/m; q = np.stack([np.interp(t, s, np.r_[p[:, k], p[0, k]]) for k in range(3)], 1); V, F = [], []; n0 = 0
    for i in range(m):
        d = q[(i + 1) % m] - q[i - 1]; d /= np.linalg.norm(d); n = np.array(S["A"].find_nearest(Vector(q[i]))[1]); n = n - d*(n @ d); n /= np.linalg.norm(n); l = np.cross(n, d); w = (l, n) if i % 2 else ((l + n)*.707, (n - l)*.707); v, f = aro(.0046, .0011, 7, 4, "z", esc=(1., .62)); v = v[:, :1]*d + v[:, 1:2]*w[0] + v[:, 2:]*w[1] + q[i] + n*.0012; f = f if np.linalg.det(np.array([d, w[0], w[1]])) > 0 else f[:, ::-1]; V.append(v); F.append(f + n0); n0 += len(v)
    V = np.vstack(V); return [pz("cadena", V, np.vstack(F), "metal", color=color, oxido=0., rayas=0., r=.22, W=pesos_en(S, V))]

def _credencial_im(nombre, puesto, foto=(90, 110, 140)):
    import cv2; im = np.zeros((430, 270, 4), np.uint8); im[...] = (246, 246, 243, 255); cv2.rectangle(im, (0, 0), (270, 74), (28, 60, 120, 255), -1); cv2.putText(im, "UNIVERSIDAD", (20, 48), cv2.FONT_HERSHEY_DUPLEX, 1.0, (245, 245, 245, 255), 2, cv2.LINE_AA); cv2.rectangle(im, (70, 98), (200, 252), foto + (255,), -1); cv2.circle(im, (135, 158), 33, (222, 184, 156, 255), -1, cv2.LINE_AA); cv2.ellipse(im, (135, 252), (58, 48), 0, 180, 360, (60, 60, 72, 255), -1, cv2.LINE_AA); cv2.ellipse(im, (135, 146), (36, 28), 0, 180, 360, (34, 28, 26, 255), -1, cv2.LINE_AA)
    for t, y, s in ((nombre, 300, .82), (puesto, 336, .66)): w = cv2.getTextSize(t, cv2.FONT_HERSHEY_DUPLEX, s, 2)[0][0]; cv2.putText(im, t, (135 - w//2, y), cv2.FONT_HERSHEY_DUPLEX, s, (30, 30, 34, 255), 2, cv2.LINE_AA)
    [cv2.rectangle(im, (40 + 7*i, 362), (40 + 7*i + (4 if (i*7) % 3 else 2), 404), (20, 20, 20, 255), -1) for i in range(27)]; return im
def credencial(P, nombre="ALUMNO", puesto="ESTUDIANTE", girada=False, listón=(.10, .22, .46), baja=.20, lado=0., ancho=.072, nuca=True):
    """credencial con su cordón alrededor del cuello"""
    S, S0 = superficie_tronco(P), superficie_todo(P); c, e = P.ctx.cc, P.J["coronilla"][2]/1.75; zf = P.J["hombro_L"][2] + .01 - baja*e; L = []; ext = []
    for s in (1, -1):
        p = []; W = []
        for t in np.linspace(0 if nuca else .42, 1, 26):
            if t < .42: a = np.pi - t/.42*np.pi*.62; d = np.array([s*math.sin(a), -math.cos(a), .35]); o = np.array([0, c[1], c[2] - .004 - .010*t]); w = pega_a(S0, o, d, .0040, .16); w = w if w and (w[0] - o) @ d > .025 else (o + d*.062*e, d)
            else: q = (t - .42)/.58; x = s*np.interp(q, [0, 1], [ancho*e, .010]) + lado*q; z = np.interp(q, [0, 1], [c[2] - .014, zf]); w = pega_a(S, (x, P.J["pecho"][1], z), (0, -1, 0), .0025)
            if w: p.append(w)
        G = np.array([q[0] for q in p]); N = np.array([q[1] for q in p])
        for _ in range(3):
            for _ in range(4): G[1:-1] = .5*G[1:-1] + .25*(G[:-2] + G[2:])
            for i in range(len(G)):
                w = S["A"].ray_cast(Vector(G[i] + N[i]*.09), Vector(-N[i]), .10)
                if w[0] is not None and (np.array(w[0]) - G[i]) @ N[i] > -.0030: G[i] = np.array(w[0]) + N[i]*.0035
        tg = np.gradient(G, axis=0); la = np.cross(tg, N); la /= np.linalg.norm(la, axis=1, keepdims=True); g = np.stack([G - la*.0062, G + la*.0062], 1); V, F, _, uv = tapete(g, np.repeat(N[:, None], 2, 1), .0014); L.append(pz("liston", V, F, "lona", color=listón, W=pesos_en(S, V))); ext.append((G[-1], N[-1]))
    o, n = np.mean([x[0] for x in ext], 0), np.mean([x[1] for x in ext], 0); n = n*[.4, 1, .25]; n /= np.linalg.norm(n); up = np.array([0, 0, 1.]) - n*n[2]; up /= np.linalg.norm(up); la = np.cross(up, n); M = Matrix(np.vstack([np.column_stack([la, up, n, o + n*.004]), [0, 0, 0, 1]]).tolist()) @ Matrix.Rotation(math.radians(24 if girada else 0), 4, "Z") @ Matrix.Rotation(math.radians(180 if girada == 2 else 0), 4, "Y"); im = _credencial_im(nombre, puesto); w, h = .054, .086; L2 = [pz("credencial", *caja((w + .006, h + .008, .0026), .001, 1, (0, -h/2 - .012, 0)), "plastico", color=(.80, .82, .84), r=.2, golpes=.1)]; V = np.array([(-w/2, -h - .012, .0015), (w/2, -h - .012, .0015), (w/2, -.012, .0015), (-w/2, -.012, .0015)]); L2.append(pz("credencial", V, np.array([(0, 1, 2), (0, 2, 3)]), "papel", loc=np.array([(0, 0), (1, 0), (1, 1), (0, 1.)]), dibujo=im)); L2.append(pz("gancho", *caja((.010, .022, .003), .001, 1, (0, -.004, 0)), "metal", color=(.75, .75, .77), oxido=0.)); return L + en(L2, M, "UpperTorso")
def _llave(lg):
    """una llave: cabeza redonda en el origen, el diente hacia -Y"""
    pr = [(math.cos(t)*.0105, math.sin(t)*.0105) for t in np.linspace(-1.2, 4.35, 12)] + [(-.0032, -.010 - lg)] + [q for k in range(4) for q in ((.0010 + .0018*(k % 2), -.012 - lg + .007*k), (.0034, -.0155 - lg + .007*(k + 1)))]; return vivo(*perfil(pr, -.0010, .0010, 0), 40)
def manojo(n=13, llavero_rojo=True):
    """el llavero en la mano: una llave entre los dedos lista para entrar (Z), la argolla y las demás colgando por debajo del puño (-Y)"""
    rg = np.random.default_rng(n); R = .034; c = (0, -.060, -.004); L = [mueve(pz("argolla", *aro(R, .0016, 28, 6, "x"), "metal", color=(.80, .80, .82), oxido=.05, r=.25), Matrix.Translation(c)), mueve(pz("llave", *_llave(.050), "metal", color=(.80, .68, .32), oxido=.10, rayas=.6), Matrix.Translation((0, .026, .030)) @ Matrix.Rotation(-math.pi/2, 4, "X") @ Matrix.Rotation(math.pi/2, 4, "Y"))]
    for i in range(n - 1): a = np.linspace(-1.15, 1.15, n - 1)[i]; L.append(mueve(pz("llave", *_llave(rg.uniform(.036, .056)), "metal", color=[(.76, .76, .78), (.80, .68, .32), (.62, .46, .24)][i % 3], oxido=.12, rayas=.6), Matrix.Translation(c) @ Matrix.Translation((rg.uniform(-.005, .005), -math.cos(a)*R, math.sin(a)*R)) @ Matrix.Rotation(a*.55 + rg.uniform(-.18, .18), 4, "X") @ Matrix.Rotation(rg.uniform(-1.2, 1.2), 4, "Y") @ Matrix.Translation((0, -.008, 0))))
    if llavero_rojo: L.append(mueve(pz("llavero_rojo", *caja((.009, .052, .030), .004, 2, (0, -.036, 0)), "plastico", color=(.72, .05, .06), r=.3), Matrix.Translation(c) @ Matrix.Translation((.010, -R, .004))))
    return L
def gorra_bolita(color=(.085, .09, .10), forro=(.20, .20, .22)):
    """una gorra apretada en el puño: la copa hecha bolita y la visera asomando. Z = el lado del pulgar"""
    n, m = 48, 34; az, u = np.linspace(0, 2*np.pi, n, endpoint=False), np.linspace(0, 1, m); z = np.interp(u, [0, .5, 1], [-.092, 0, .082]); r = np.interp(u, [0, .05, .22, .40, .50, .60, .78, .95, 1], [.006, .034, .052, .034, .022, .034, .050, .032, .006]); r = ndi.gaussian_filter1d(r, 1.2)
    A, U = np.meshgrid(az, u); pl = .085*np.sin(4*A + 3*U + 1.1*np.sin(2*A)) + .050*np.sin(7*A - 5*U + 1.2) + .035*np.sin(3*A + 15*U); Rr = r[:, None]*(1 + pl*np.interp(U, [0, .25, .5, .75, 1], [.7, 1., .5, 1., .7])); X, Y = Rr*np.cos(A)*1.16 + .012*np.sin(U*6.2), Rr*np.sin(A)*.80 + .008*np.sin(U*9.); Z = z[:, None] + .007*np.sin(3*A + 4*U)*np.sin(np.pi*U); V = np.stack([X, Y, Z], -1).reshape(-1, 3); F = np.array([t for i in range(m - 1) for j in range(n) for a, b in [(i*n + j, i*n + (j + 1) % n)] for t in ((a, b, b + n), (a, b + n, a + n))])
    L = [pz("gorra", V, F, "lona", color=color, loc=np.stack([A.ravel(), U.ravel()], 1), esc=1.5)]
    x, v = np.meshgrid(np.linspace(-1, 1, 15), np.linspace(0, 1, 6), indexing="ij"); do = 1.15; an = x*do; G = np.stack([np.sin(an)*.076 + .006, -.026 + (1 - np.cos(an))*.052 - .016*v, .052 + v*.068*np.sqrt(np.clip(1 - np.abs(x)**2.6, 0, 1)) + .010*np.cos(an)], -1); Nn = np.cross(np.gradient(G, axis=0), np.gradient(G, axis=1)); Nn /= np.maximum(np.linalg.norm(Nn, axis=-1, keepdims=True), 1e-9); Nn = Nn*np.sign(-Nn[..., 1].sum()); V, F, _, uv = tapete(G, Nn, .0030); L.append(pz("visera", V, F, "lona", color=color, esc=1.5)); V, F, _, _ = tapete(G + (G.mean((0, 1)) - G)*.022 - Nn*.0014, -Nn, .0012); L.append(pz("visera", V, F, "lona", color=forro)); L.append(pz("boton", *esfera((.002, .006, -.093), .0066, (1, 1, .6), 10), "lona", color=color)); return L
def llavero(P, n=12, lado=1, z=None, llavero_rojo=False):
    """argolla grande con muchas llaves, colgada de la cintura"""
    S = superficie_tronco(P); rg = np.random.default_rng(n); z = z if z is not None else P.J["cad_L"][2] + .055; w = pega_a(S, (0, P.J["cadera"][1] - .01, z), (lado, -.45, 0), .006); c, nn = w; L = []; R = .034; M0 = Matrix.Translation(Vector(c - (0, 0, .030))); L.append(mueve(pz("argolla", *aro(R, .0016, 28, 6, "x"), "metal", color=(.80, .80, .82), oxido=.05, r=.25), M0 @ Matrix.Rotation(math.atan2(nn[1], nn[0]), 4, "Z"))); L.append(mueve(pz("mosqueton", *aro(.013, .0022, 18, 6, "x", esc=(1.0, 1.5)), "metal", color=(.70, .71, .74), oxido=.05), Matrix.Translation(Vector(c + (0, 0, .018))) @ Matrix.Rotation(math.atan2(nn[1], nn[0]) + .5, 4, "Z")))
    for i in range(n):
        a = np.linspace(-1.15, 1.15, n)[i]; lg = rg.uniform(.036, .058); co = [(.80, .68, .32), (.76, .76, .78), (.62, .46, .24)][i % 3]; pr = [(math.cos(t)*.0105, math.sin(t)*.0105) for t in np.linspace(-1.2, 4.35, 12)] + [(-.0032, -.010 - lg)] + [q for k in range(4) for q in ((.0010 + .0018*(k % 2), -.012 - lg + .007*k), (.0034, -.0155 - lg + .007*(k + 1)))] ; V, F = perfil(pr, -.0010, .0010, 0); L.append(mueve(pz("llave", *vivo(V, F, 40), "metal", color=co, oxido=.12, rayas=.6), M0 @ Matrix.Rotation(math.atan2(nn[1], nn[0]), 4, "Z") @ Matrix.Translation((rg.uniform(-.004, .006), math.sin(a)*R, -math.cos(a)*R)) @ Matrix.Rotation(-a*.65 + rg.uniform(-.2, .2), 4, "X") @ Matrix.Rotation(rg.uniform(.9, 2.2), 4, "Z") @ Matrix.Translation((0, 0, -.008)) @ Matrix.Rotation(math.pi/2, 4, "X")))
    if llavero_rojo: L.append(mueve(pz("llavero_rojo", *caja((.009, .030, .052), .004, 2, (0, 0, -.036)), "plastico", color=(.72, .05, .06), r=.3), M0 @ Matrix.Rotation(math.atan2(nn[1], nn[0]), 4, "Z") @ Matrix.Translation((.010, .004, -R))))
    for p in L: p["hueso"] = "LowerTorso"
    return L
def libreta(P, color=(.66, .06, .07)):
    """libreta roja asomada en la bolsa de la bata"""
    S = superficie_tronco(P); c, n = pega_a(S, (.078, P.J["pecho"][1], P.J["pecho"][2] + .005), (.12, -1, 0), .0); la = np.cross((0, 0, 1.), n); la /= np.linalg.norm(la); M = Matrix(np.vstack([np.column_stack([la, np.cross(n, la), n, c + n*.014]), [0, 0, 0, 1]]).tolist()) @ Matrix.Rotation(.10, 4, "Z"); L = [pz("libreta", *caja((.076, .104, .003), .0012, 1, (0, 0, z)), "cuero", color=color, r=.45) for z in (.0072, -.0052)] + [pz("hojas", *caja((.071, .099, .0095), .0006, 1, (.001, 0, .001)), "papel")]; [L.append(pz("espiral", (lambda VF: VF[0])(aro(.0078, .0008, 12, 4, "y")) + (-.036, y, .001), aro(.0078, .0008, 12, 4, "y")[1], "metal", color=(.7, .7, .72), oxido=0.)) for y in np.linspace(-.044, .044, 11)]; return en(L, M, "UpperTorso")
def bolsillo_tela(P, x, z, ancho, alto, fondo, color, dir=(0, -1, 0), hueso=None, n="funda", mat="lona"):
    """funda o cartuchera pegada a la ropa"""
    S = superficie_tronco(P); c, nn = pega_a(S, (x, P.J["cintura"][1], z), dir, .0); la = np.cross((0, 0, 1.), nn); la /= np.linalg.norm(la); M = Matrix(np.vstack([np.column_stack([la, np.cross(nn, la), nn, c + nn*fondo*.45]), [0, 0, 0, 1]]).tolist()); return M, en([pz(n, *caja((ancho, alto, fondo), .006, 2), mat, color=color)], M, hueso or "UpperTorso")
def estuche_lapices(P):
    """cartuchera con lápices al costado izquierdo"""
    M, L = bolsillo_tela(P, .0, P.J["cadera"][2] + .055, .105, .115, .038, (.13, .13, .14), (.85, -.5, 0), "LowerTorso"); rg = np.random.default_rng(3)
    for i in range(8): x = np.linspace(-.040, .040, 8)[i]; c = [(.93, .68, .10), (.80, .12, .10), (.12, .35, .62)][i % 3]; L += en(lapiz_(.165, c), M @ Matrix.Translation((x, .030 + rg.uniform(-.006, .008), rg.uniform(-.004, .006))) @ Matrix.Rotation(-math.pi/2 + rg.uniform(-.05, .05), 4, "X"), "LowerTorso")
    return L
def varillas(P):
    """varillas de aluminio en una aljaba a la espalda"""
    S = superficie_tronco(P); c, n = pega_a(S, (-.075, P.J["pecho"][1], P.J["pecho"][2]), (0, 1, 0), 0.); M = Matrix.Translation(Vector(c + n*.034)) @ Matrix.Rotation(math.radians(-16), 4, "Y"); L = [pz("aljaba", *torno([(.026, -.20), (.031, -.195), (.034, .10), (.036, .105), (.036, .125), (.031, .125), (.030, .08)], 18, False), "lona", color=(.10, .10, .11))]; rg = np.random.default_rng(1)
    for i in range(7): a = i*2*np.pi/7; r = .016*(i > 0); L.append(pz("varilla", *cil((r*math.cos(a), r*math.sin(a), -.18), (r*math.cos(a)*1.5, r*math.sin(a)*1.5, .24 + rg.uniform(-.02, .02)), .0036, n=7), "metal", color=(.76, .77, .79), oxido=0.))
    return en(L, M, "UpperTorso")
def radio(P):
    M, L = bolsillo_tela(P, .0, P.J["hombro_L"][2] - .075*P.J["coronilla"][2]/1.75, .058, .100, .030, (.06, .06, .065), (.45, -1, 0), n="radio", mat="plastico"); L += en([pz("antena", *cil((.018, .048, 0), (.018, .125, 0), .0042, .0032, 10), "goma", color=(.05, .05, .055)), pz("perilla", *cil((-.012, .048, 0), (-.012, .060, 0), .0062, n=12), "plastico", color=(.08, .08, .085)), pz("bocina", *caja((.040, .036, .002), .001, 1, (0, -.018, .0155)), "lona", color=(.10, .10, .105)), pz("led", *cil((.004, .050, 0), (.004, .053, 0), .0026, n=8), "luz", color=(.1, 1., .25), brillo=2.)], M, "UpperTorso"); return L
def linterna(P, lado=-1): M, L = bolsillo_tela(P, 0, P.J["cadera"][2] + .06, .046, .070, .040, (.08, .08, .085), (lado, -.25, 0), "LowerTorso"); return L + en([mueve(pz("linterna", *torno([(.014, -.10), (.0155, -.098), (.0155, .02), (.021, .045), (.022, .066), (.018, .068)], 18), "metal", color=(.10, .10, .11), oxido=0., r=.4), Matrix.Rotation(-math.pi/2, 4, "X"))], M, "LowerTorso")

def cuerda_munecas(P):
    """soga alrededor de cada muñeca y un tramo que las une"""
    S = superficie_todo(P); L = []; co = (.66, .54, .36)
    for l in "LR":
        for k in range(3): Q, N, u = _anillo(P, S, l, .90 + .034*k, 24); V, F, _ = tubo(np.vstack([Q, Q[:2]]) + np.vstack([N, N[:2]])*.0045, .0052, 7, tapas=False); L.append(pz("cuerda", V, F, "lona", color=co, hueso=_hueso_brazo(l, 1)))
    return L
def libros_antebrazos(P):
    """dos libros por antebrazo, amarrados con cinta canela"""
    S = superficie_todo(P); L = []; col = ((.12, .20, .42), (.52, .07, .07), (.13, .32, .19), (.60, .44, .16)); k = 0
    for l in "LR":
        Q, N, u = _anillo(P, S, l, .52, 24); h = _hueso_brazo(l, .5); s = 1 if l == "L" else -1
        for a, w in ((np.array([s, .25, 0]), .150), (np.array([s*.1, -1., 0.]), .135)):
            i = int((N @ a).argmax()); n = N[i]; la = np.cross(u, n); M = Matrix(np.vstack([np.column_stack([la, u, n, Q[i] + n*.017]), [0, 0, 0, 1]]).tolist()); L += en([pz("libro", *caja((w*.72, .195, .0035), .0012, 1, (0, 0, z)), "cuero", color=col[k], r=.5) for z in (.0145, -.0145)] + [pz("hojas", *caja((w*.68, .188, .026), .0006, 1, (.002, 0, 0)), "papel", color=(.90, .87, .76)), pz("lomo", *caja((.0035, .195, .032), .0012, 1, (-w*.36, 0, 0)), "cuero", color=col[k], r=.5)], M, h); k += 1
        for t in (.30, .74):
            Q, N, u = _anillo(P, S, l, t, 24); P2 = []
            for q, n in zip(Q, N): e = .003 + .036*max(0, n @ np.array([s, .25, 0])/1.03)**3 + .036*max(0, n @ np.array([s*.1, -1., 0])/1.005)**3; P2.append(q + n*e)
            L.append(banda(np.array(P2), N, u, .034, .0010, "cinta", "plastico", color=(.64, .47, .27), r=.35, golpes=0., hueso=h))
    return L

# =========================================================================== gorras y caretas
def _casco(P, sube, n=40, m=12, bajo=.0, frente=0.):
    """superficie que rodea el cráneo (y el pelo) a `sube` metros; regresa función pos(az, el, extra)"""
    K = P.K; c = K["centro_craneo"]; V = K["V"]; F = T.tris(K["F"]); A = BVHTree.FromPolygons([Vector(v) for v in V], F.tolist())
    def pos(az, el, ex=0.):
        d = np.array([math.sin(az)*math.cos(el), -math.cos(az)*math.cos(el), math.sin(el)]); r = A.ray_cast(Vector(c + d*.4), Vector(-d), .4); h = (np.array(r[0]) - c) @ d if r[0] is not None else .09; return c + d*(h + sube + ex), d
    return pos
def gorra(P, color=(.46, .48, .50), tipo="beisbol", sube=.010, logo=None):
    """gorra de tela con visera, costuras y botón. tipo "plana" = boina con visera corta (la de Zet)"""
    pos = _casco(P, sube); k = P.K["k"]/.985; n, m = 44, 11; el0 = lambda a: np.interp(abs(a), [0, 1.2, 2.2, np.pi], [.42, .26, .10, .06]); R = np.zeros((m, n)); az = (np.arange(n) - n/2)*2*np.pi/n; G = np.zeros((m, n, 3)); D = np.zeros((m, n, 3))
    for j in range(n):
        for i in range(m):
            t = i/(m - 1); el = el0(az[j]) + (np.pi/2 - el0(az[j]))*t*.985; q, d = pos(az[j], el); G[i, j], D[i, j] = q, d
    r = np.linalg.norm(G - P.K["centro_craneo"], axis=-1); r = ndi.gaussian_filter(r, (1.3, 1.6), mode=("nearest", "wrap")); r = np.maximum(r, r*0 + r.mean()*.90)
    if tipo == "plana": t = np.linspace(0, 1, m)[:, None]; r = r + .020*k*np.sin(np.pi*np.clip(t*1.15, 0, 1))**.8*(1 + .35*np.cos(az)[None]) + .0025*np.sin(az*9)[None]*np.sin(np.pi*t)
    G = P.K["centro_craneo"] + D*r[..., None]; V = np.vstack([G.reshape(-1, 3), [G[-1].mean(0) + (0, 0, .0015)]]); F = [t for i in range(m - 1) for j in range(n) for a, b in [(i*n + j, i*n + (j + 1) % n)] for t in ((a, b, b + n), (a, b + n, a + n))] + [((m - 1)*n + j, (m - 1)*n + (j + 1) % n, m*n) for j in range(n)]; F = np.array(F); N = T.normales(V, F); F = F if ((V - P.K["centro_craneo"])*N).sum() > 0 else F[:, ::-1]; loc = np.stack([np.r_[np.tile(az, m), 0], np.r_[np.repeat(np.linspace(0, 1, m), n), 1]], 1); L = [pz("gorra", V, F, "lona", color=color, loc=loc, esc=1.5)]
    b = G[0]; bi = P.K["centro_craneo"] + (b - P.K["centro_craneo"])*.955 + (0, 0, .004); V = np.vstack([b, bi]); F = np.array([t for j in range(n) for a, c_ in [(j, (j + 1) % n)] for t in ((a, a + n, c_ + n), (a, c_ + n, c_))]); L.append(pz("gorra", V, F, "lona", color=tuple(x*.6 for x in color), doble_cara=True))
    w = 13; fr = [j for j in range(n) if abs(az[j]) < 1.02]; ce = b[fr]; u = np.linspace(-1, 1, len(fr)); lg = (.066 if tipo == "beisbol" else .046)*k; nv = 6; G2 = np.zeros((len(fr), nv, 3))
    for a, (q, x) in enumerate(zip(ce, u)):
        for j, v in enumerate(np.linspace(0, 1, nv)): G2[a, j] = q + np.array([q[0]*.10*v, -lg*v*math.sqrt(max(0, 1 - (abs(x)**2.6)))*1.0, -(.016 + .010*x*x)*k*v - .008*k*v*v + .0015]) + (0, .004*(1 - v), 0)
    Nn = np.cross(np.gradient(G2, axis=0), np.gradient(G2, axis=1)); Nn /= np.maximum(np.linalg.norm(Nn, axis=-1, keepdims=True), 1e-9); Nn = Nn*np.sign(Nn[..., 2].sum()); V, F, _, uv = tapete(G2, Nn, .0030); L.append(pz("visera", V, F, "lona", color=color, esc=1.5)); V2, F2, _, _ = tapete(G2 + (G2.mean((0, 1)) - G2)*.022 - Nn*.0014, -Nn, .0012); L.append(pz("visera", V2, F2, "lona", color=tuple(x*.75 for x in color))); L.append(pz("boton", *esfera(G[-1].mean(0) + (0, 0, .003), .0062, (1, 1, .55), 10), "lona", color=color))
    for p in L: p["entera"] = True
    for p in L: p["hueso"] = "Head"
    return L


# =========================================================================== el extintor de Elena y la lista
SALIDA_VALVULA = Vector((0, .024, -.014))
def manguera_guardada():
    """la manguera prendida al costado del tanque, con su boquilla (mismo marco que extintor())"""
    q = np.array([(0, .020, -.014), (0, .050, -.020), (0, .078, -.050), (0, .076, -.10), (0, .072, -.17)]); from scipy.interpolate import PchipInterpolator; p = PchipInterpolator(range(5), q)(np.linspace(0, 4, 18)); L = [manguera(p)]; L += [mueve(z, M4(0, .072, -.27, 180)) for z in boquilla()]; V, F = aro(.0615, .0030, 26, 6); L.append(pz("abrazadera", V + (0, 0, -.235), F, "metal", color=(.12, .12, .13), oxido=0.)); return L
def manguera_de_chorro(MR, ML, a, b, da, db, huesos, n=22):
    """de la válvula (mano derecha) a la boquilla (mano izquierda): se dibuja en la pose de rociar y se regresa a la de reposo"""
    a, b, da, db = map(np.array, (a, b, da, db)); t = np.linspace(0, 1, n)[:, None]; p1, p2 = a + da*.16, b - db*.16 - np.array([0, 0, .10]); p = (1 - t)**3*a + 3*t*(1 - t)**2*p1 + 3*t*t*(1 - t)*p2 + t**3*b; V, F, _ = tubo(p, .0078, 10); w = np.r_[np.repeat(s01(t[:, 0]), 10), 0, 1]; A = (1 - w)[:, None, None]*np.array(MR)[None] + w[:, None, None]*np.array(ML)[None]; V = np.linalg.solve(A, np.column_stack([V, np.ones(len(V))])[..., None])[:, :3, 0]; return pz("manguera", V, F, "goma", color=(.06, .06, .062), W=np.stack([1 - w, w], 1), huesos=list(huesos), entera=True)
def hoja_lista():
    """la lista de asistencia: hoja que estuvo doblada en cuatro, con renglones a mano y varios tachados. Y = a lo largo del renglón, Z = de renglón en renglón, X = hacia quien lee"""
    import cv2
    W, H = 450, 600; im = np.zeros((H, W, 4), np.uint8); im[...] = (243, 240, 226, 255); rg = np.random.default_rng(12); cv2.putText(im, "ASISTENCIA", (96, 48), cv2.FONT_HERSHEY_DUPLEX, 1.25, (30, 32, 60, 255), 2, cv2.LINE_AA); [cv2.line(im, (26, 84 + 40*i), (424, 84 + 40*i), (176, 192, 214, 255), 1, cv2.LINE_AA) for i in range(13)]
    for i in range(12):
        y = 80 + 40*i; x = 40; ln = rg.integers(150, 300)
        while x < 40 + ln:
            w = rg.integers(26, 70); t = np.linspace(0, 1, 24); q = np.stack([x + w*t, y - 8 - 8*np.sin(t*w*.35 + rg.uniform(0, 6))*rg.uniform(.6, 1.) - (t < .12)*8], 1).astype(np.int32); cv2.polylines(im, [q], False, (34, 40, 96, 255), 2, cv2.LINE_AA); x += w + 11
        if i in (0, 1, 3, 4, 6, 7): cv2.line(im, (34, y - 10), (min(x + 8, 420), y - 12 + int(rg.integers(-3, 4))), (196, 28, 26, 255), 4, cv2.LINE_AA)
        elif i in (2, 5): cv2.polylines(im, [np.array([(388, y - 12), (398, y - 3), (416, y - 24)], np.int32)], False, (24, 122, 58, 255), 4, cv2.LINE_AA)
    cv2.line(im, (W//2, 0), (W//2, H), (206, 202, 186, 255), 3); cv2.line(im, (0, H//2), (W, H//2), (206, 202, 186, 255), 3); a, b = np.meshgrid(np.linspace(-.075, .075, 7), np.linspace(-.10, .10, 9), indexing="ij"); x = -.0045*np.abs(a/.075) - .004*np.abs(b/.10) + .0030*(a/.075)**2; G = np.stack([x, a, b], -1); N = np.zeros_like(G); N[..., 0] = 1; V, F, _, uv = tapete(G, N, .0004); q = pz("lista", V, F, "papel", loc=uv, dibujo=im, entera=True); V2 = G.reshape(-1, 3) - (.0008, 0, 0); return [q, pz("lista", V2, np.array([(i*9 + j, i*9 + j + 1, (i + 1)*9 + j + 1) for i in range(6) for j in range(8)] + [(i*9 + j, (i + 1)*9 + j + 1, (i + 1)*9 + j) for i in range(6) for j in range(8)]), "papel", color=(.93, .92, .86), entera=True)]
def pluma():
    """punta en el origen, el cuerpo hacia -Z"""
    return [pz("pluma", *torno([(.0040, -.142), (.0046, -.140), (.0046, -.030), (.0040, -.022)], 12), "plastico", color=(.10, .20, .62), r=.25), pz("pluma", *torno([(.0040, -.022), (.0034, -.012), (.0010, -.001), (.0004, 0)], 12), "plastico", color=(.86, .86, .85), r=.3), pz("clip", *caja((.0016, .0034, .036), .0005, 1, (.0054, 0, -.118)), "metal", color=(.8, .8, .82), oxido=0.)]
def extintor_espalda(P):
    """el extintor cruzado en la espalda, con su correa"""
    S = superficie_tronco(P); J, e = P.J, P.J["coronilla"][2]/1.75; c, n = pega_a(S, (-.02, J["pecho"][1], J["pecho"][2] - .04), (0, 1, 0), 0.); M = Matrix.Translation(Vector(c + n*.066)) @ Matrix.Rotation(math.radians(24), 4, "Y") @ Matrix.Translation((0, 0, .235)); L = en(extintor(.86) + manguera_guardada(), M, "UpperTorso"); u = np.linspace(0, 1, 44); fi = np.radians(np.interp(u, [0, 1], [70, 250])); cen = [np.array([0, J["pecho"][1], J["hombro_L"][2] - .16*e - .10*e*t]) for t in u]; dirs = [np.array([-.35*s01(t, .62, 1.), math.cos(f), math.sin(f)]) for t, f in zip(u, fi)]; xs = np.interp(u, [0, .3, 1], [.10*e, .075*e, -.13*e]); L.append(correa(S, cen, dirs, xs, .040, .0045, color=(.09, .09, .095))); return L
