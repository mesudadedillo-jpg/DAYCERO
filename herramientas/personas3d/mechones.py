"""Cabello de mechones grandes y limpios, como se modela a mano: cada mechón es una pieza cerrada, lisa y con punta, y se enciman como tejas sobre un casco liso.
Sin transparencias ni pelo por pelo: la forma la da la silueta y la dirección de los mechones.

1. semillas(…)   dónde nace cada mechón (acomodados en hileras, sin amontonarse)
2. cuerpo(…)     curva + ancho + grueso -> pieza cerrada
3. casco(…)      volumen liso de abajo
4. Pintor        color parejo con raíz oscura, brillo suave y surcos"""
import nativo
import copy, ctypes, os
import numpy as np, cv2
from scipy.spatial import cKDTree
import tela as T
from pintura import lin, fbm, paso, mez

_V = nativo.carga("visible"); _f, _i, _b = (np.ctypeslib.ndpointer(t, flags="C") for t in (np.float32, np.int32, np.uint8)); _V.visibles.argtypes = [_f, ctypes.c_int, _i, ctypes.c_int, _f, ctypes.c_int, ctypes.c_int, _b]
def vistos(V, F, tapan=(), dirs=70, res=640, abajo=-.45):
    """qué triángulos se alcanzan a ver desde afuera; tapan = [(V, F)] de la cabeza y la ropa"""
    VV, FF, k = [V], [F], len(V)
    for v, f in tapan: VV.append(v); FF.append(np.asarray(f) + k); k += len(v)
    VV, FF = np.ascontiguousarray(np.vstack(VV), np.float32), np.ascontiguousarray(np.vstack(FF), np.int32); i = np.arange(dirs) + .5; z = 1 - (1 - abajo)*i/dirs; a = np.pi*(1 + 5**.5)*i; D = np.stack([np.cos(a)*np.sqrt(1 - z*z), np.sin(a)*np.sqrt(1 - z*z), z], 1).astype(np.float32); ve = np.zeros(len(FF), np.uint8); _V.visibles(VV, len(VV), FF, len(FF), np.ascontiguousarray(D), dirs, res, ve); return ve[:len(F)] > 0
def a_la_vista(V, F, tapan=(), anillos=0, **k):
    """quita los triángulos que nunca se ven (raíces y mechones enterrados)"""
    s = vistos(V, F, tapan, **k)
    for _ in range(anillos): v = np.zeros(len(V), bool); v[F[s].ravel()] = True; s = v[F].sum(1) >= 2
    F = F[s]; us = np.unique(F); inv = np.full(len(V), -1); inv[us] = np.arange(len(us)); return us, inv[F]

def uni(v): return v/np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-9)
def s01(x, a=0., b=1.): t = np.clip((np.asarray(x, float) - a)/(b - a), 0, 1); return t*t*(3 - 2*t)

def semillas(cr, zona, peina, ancho, largo, rg, sw=.80, sl=.40, M=5000, tope=400):
    """raíces como tejas: separadas un ancho hacia los lados y una parte del largo hacia adelante"""
    F = cr.F; ar = np.linalg.norm(np.cross(cr.V[F[:, 1]] - cr.V[F[:, 0]], cr.V[F[:, 2]] - cr.V[F[:, 0]]), axis=1)*(cr.oreja[F].max(1) < .4)*(cr.V[F][:, :, 2].mean(1) > cr.ez - cr.piso*cr.k); i = rg.choice(len(F), M*3, p=ar/ar.sum()); b = rg.dirichlet((1, 1, 1), M*3); P = (cr.V[F[i]]*b[..., None]).sum(1); N = uni((cr.N[F[i]]*b[..., None]).sum(1)); q = cr.loc(P); az, al = cr.az(q), cr.al(P); m = zona(az, al, q) > .5; P, N, q, az, al = (x[m][:M] for x in (P, N, q, az, al))
    if not len(P): return P, N
    t = uni(np.asarray(peina(q, N, az, al), float)); t = uni(t - N*(t*N).sum(1, keepdims=True)); s = np.cross(N, t); v = lambda x: np.asarray(x(q, az, al), float)*np.ones(len(P)) if callable(x) else np.full(len(P), float(x)); A, L = v(ancho)*cr.k*sw, v(largo)*cr.k*sl; e = [int(np.argmax(al))]; d = np.full(len(P), np.inf)
    while len(e) < tope:
        D = P - P[e[-1]]; d = np.minimum(d, np.sqrt(((D*t).sum(1)/L)**2 + ((D*s).sum(1)/A)**2 + ((D*N).sum(1)/A)**2)); j = int(d.argmax())
        if d[j] < 1: break
        e.append(j)
    return P[e], N[e]

def cuerpo(X, O, W, forma, grueso=.40, tramos=9, roma=False, panza=(.75, 1., 1., .95, .75, .35), puntos=6):
    """mechones (m, S+1, 3) -> V, F, loc = (u de lado a lado, v de raíz a punta), número de mechón, medio ancho por vértice"""
    m, S = len(X), X.shape[1] - 1; g = np.linspace(0, S, tramos + 1); i0 = np.minimum(g.astype(int), S - 1); w = (g - i0)[None, :, None]; tm = lambda Z: Z[:, i0]*(1 - w) + Z[:, i0 + 1]*w; X, O = tm(X), tm(O); f = np.linspace(0, 1, tramos + 1); Tg = uni(np.gradient(X, axis=1)); O = uni(O - Tg*(O*Tg).sum(-1, keepdims=True)); L = np.cross(Tg, O); fo = np.interp(f, np.linspace(0, 1, len(forma)), forma); a = W[:, None]*.5*fo[None]; b = W[:, None]*grueso*np.interp(f, np.linspace(0, 1, len(panza)), panza)[None]*np.minimum(1, fo/.35)[None]
    th = np.radians(np.linspace(0, 180, puntos)); cx, cy = np.r_[np.cos(th), 0.], np.r_[np.sin(th)**.80*1.05 - .45, -.75]; c = len(cx); V = X[:, :, None] + L[:, :, None]*(a[..., None]*cx)[..., None] + O[:, :, None]*(b[..., None]*cy)[..., None]
    if not roma: V[:, -1] = X[:, -1][:, None]
    n = tramos + 1; k = np.arange(m)[:, None, None]*n*c; r = np.arange(tramos)[None, :, None]*c; j = np.arange(c)[None, None]; j2 = (j + 1) % c; A, B, C, D = k + r + j, k + r + j2, k + r + c + j2, k + r + c + j; F = np.concatenate([np.stack([A, B, C], -1).reshape(-1, 3), np.stack([A, C, D], -1).reshape(-1, 3)])
    if roma: q = (np.arange(m)[:, None]*n*c + tramos*c); F = np.concatenate([F] + [np.stack([q[:, 0], q[:, 0] + i, q[:, 0] + i + 1], -1) for i in range(1, c - 1)])
    V = V.reshape(-1, 3); ar = np.linalg.norm(np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]]), axis=1); F = F[ar > 1e-12]; loc = np.stack(np.broadcast_arrays(cx[None, None], f[None, :, None], np.arange(m)[:, None, None]), -1).reshape(-1, 3); Tv = np.broadcast_to(Tg[:, :, None], (m, n, c, 3)).reshape(-1, 3); med = np.broadcast_to(a[..., None], (m, n, c)).ravel(); lar = np.broadcast_to(np.linalg.norm(np.diff(X, axis=1), axis=-1).sum(1)[:, None, None], (m, n, c)).ravel()
    N0 = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]]); ce = (X[:, :, None] + 0*V.reshape(m, n, c, 3)).reshape(-1, 3); s = ((V[F].mean(1) - ce[F].mean(1))*N0).sum(1); F = F if (s > 0).mean() > .5 else F[:, ::-1]; return V, F, loc, Tv, med, lar

def parte_iso(V, F, f):
    """parte los triángulos justo por donde f = 0 (deja los dos lados)"""
    f = np.where(np.abs(f) < 1e-7, 1e-7, f); s = f > 0; V, F, f = list(V), [tuple(t) for t in F], list(f); R, ed = [], {}
    def corte(a, b):
        k = (min(a, b), max(a, b))
        if k not in ed: w = f[a]/(f[a] - f[b]); ed[k] = len(V); V.append(V[a]*(1 - w) + V[b]*w)
        return ed[k]
    for t in F:
        q = [s[i] for i in t]
        if all(q) or not any(q): R.append(t); continue
        i = q.index(sum(q) == 1); a, b, c = t[i], t[(i + 1) % 3], t[(i + 2) % 3]; p, r = corte(a, b), corte(a, c); R += [(a, p, r), (p, b, c), (p, c, r)]
    return np.array(V), np.array(R)

def casco(cr, pe, por=.80, vueltas=2):
    """la piel cabelluda levantada y alisada"""
    V, F = cr.V, cr.F; F = F[(cr.oreja[F].max(1) < .55) & (V[F][:, :, 2].mean(1) > cr.ez - max(.075, cr.piso)*cr.k)]
    for _ in range(vueltas): E = np.sort(np.concatenate([F[:, [0, 1]], F[:, [1, 2]], F[:, [2, 0]]]), 1); u, i = np.unique(E, axis=0, return_inverse=True); i = i.ravel(); m = len(F); a, b, c = i[:m] + len(V), i[m:2*m] + len(V), i[2*m:] + len(V); V = np.vstack([V, (V[u[:, 0]] + V[u[:, 1]])/2]); F = np.vstack([np.stack([F[:, 0], a, c], 1), np.stack([a, F[:, 1], b], 1), np.stack([c, b, F[:, 2]], 1), np.stack([a, b, c], 1)])
    us = np.unique(F); inv = np.zeros(len(V), int); inv[us] = np.arange(len(us)); V, F = V[us], inv[F]
    if pe.recorte_casco:
        def fuera(P): q_ = cr.loc(P); az_ = cr.az(q_); return pe.borde(az_)*cr.k - (P[:, 2] - cr.ez) + .0006
        V, F = T.recorta(V, F, [fuera], .0030*cr.k)
    if hasattr(pe, "region"):                              # el casco nada más vive dentro de una región, con la orilla limpia
        q = cr.loc(V); V, F = parte_iso(V, F, pe.region(q, cr.az(q), cr.al(V))); X = V[F].mean(1); q = cr.loc(X); F = F[pe.region(q, cr.az(q), cr.al(X)) > 0]; us = np.unique(F); inv = np.zeros(len(V), int); inv[us] = np.arange(len(us)); V, F = V[us], inv[F]
    if pe.raya:                                            # línea rasurada: se corta limpia, sin dientes
        an = pe.raya["ancho"]
        for l in (-1, 1): q = cr.loc(V); V, F = parte_iso(V, F, np.where(q[:, 2] > .0, q[:, 0] - pe.en_raya(q) - l*an, 1.))
        q = cr.loc(V[F].mean(1)); F = F[~((np.abs(q[:, 0] - pe.en_raya(q)) < an)*(q[:, 1] < pe.raya["y"][1])*(q[:, 2] > .02))]; us = np.unique(F); inv = np.zeros(len(V), int); inv[us] = np.arange(len(us)); V, F = V[us], inv[F]
    q = cr.loc(V); az, al = cr.az(q), cr.al(V); n, _ = cr.cerca(V); n = uni(n); A = T.vecinos(F, len(V)); g = np.maximum(np.asarray(A.sum(1)).ravel(), 1)[:, None]
    for _ in range(4): n = uni(n + A @ n/g)
    Tg = pe.grosor(q, az, al); d = np.ones(len(q)) if hasattr(pe, 'region') else pe.dentro_casco(az, al, q) if not pe.recorte_casco else (Tg > .00055)*(al - pe.borde(az) > -.003)*1.; T_ = Tg*pe.volumen*cr.k*s01(al - pe.borde(az), -.001, .0065); h = np.where(d > .02, T_*por, -.002*cr.k); X = V + n*h[:, None]; f = (d[F] > .5).all(1); F = F[f]; us = np.unique(F); inv = np.zeros(len(V), int); inv[us] = np.arange(len(us)); X, F, n, q, az, al = X[us], inv[F], n[us], q[us], az[us], al[us]; t = uni(np.asarray(pe.peine_casco(q, n, az, al), float)); t = uni(t - n*(t*n).sum(1, keepdims=True)); return X, F, t

def arma(pe, cr):
    """todo el peinado: dict de parte lista para pintar"""
    rg = np.random.default_rng(pe.semilla); X, F, t = casco(cr, pe, getattr(pe, 'casco_por', .72)); k = len(X); P = [dict(V=X, F=F, loc=np.stack([np.zeros(k), np.zeros(k) + .5, np.full(k, -1.)], 1), Tv=t, med=np.full(k, .01), lar=np.full(k, .05), cla=np.full(k, pe.casco_tono), col=np.zeros(k, int), no=np.ones(k, int), nt=np.ones(k, int), mapa=pe.mapa_casco(cr.loc(X)))] if pe.casco else []; k = k if pe.casco else 0; base = 0
    for c in pe.capas():
        if hasattr(c, 'piezas'):
            for p in c.piezas(cr, pe, rg): p["mapa"] = np.zeros((len(p["V"]), 2)); m_ = int(p["loc"][:, 2].max()) + 1; p["loc"][:, 2] += base; p["F"] = p["F"] + k; k += len(p["V"]); P.append(p)
            base += m_; continue
        X, O, W, ID = c.crece(cr, pe, rg)
        if not len(X): continue
        if c.corte is not None or (pe.tope is not None and not c.libre): X, O, vi = corta(X, O, cr, pe.tope if c.corte is None else c.corte); W = W[vi]
        if c.cae is not None and len(X): X, O = sin_brazo(X, O, cr)
        if not len(X): continue
        fo = np.asarray(c.forma, float); V, F, loc, Tv, med, lar = cuerpo(X, O, W, fo, c.grueso, c.tramos, c.roma, c.panza, c.puntos); loc[:, 2] += base; base += len(X); P.append(dict(V=V, F=F + k, loc=loc, Tv=Tv, med=med, lar=lar, cla=np.full(len(V), c.claro), col=np.arange(len(V)) % (c.puntos + 1), no=np.full(len(V), c.puntos), nt=np.full(len(V), c.puntos + 1), mapa=np.zeros((len(V), 2)))); k += len(V)
    junta = lambda: {a: np.concatenate([p[a] for p in P]) for a in P[0]}
    if pe.casco and pe.tapa and any(c.teja for c in pe.capas()):                               # donde todavía se ve el casco se ponen más mechones, empezando un poco antes
        c0 = next(c for c in pe.capas() if c.teja); nc = len(P[0]["V"])
        for vuelta in range(3):
            d = junta(); s = vistos(d["V"], d["F"], [(cr.V, cr.F)])[:len(P[0]["F"])]; f = P[0]["F"][s]; X = P[0]["V"][f].mean(1); q = cr.loc(X); az, al = cr.az(q), cr.al(X); g = pe.grosor(q, az, al); m = (g > pe.tapa) & (al - pe.borde(az) > .006); X, q, az, al = X[m], q[m], az[m], al[m]
            if len(X) < 3: break
            n, dd = cr.cerca(X); t = uni(np.asarray(c0.peina(q, n, az, al), float)); t = uni(t - n*(t*n).sum(1, keepdims=True)); A = np.asarray(c0.ancho(q, az, al) if callable(c0.ancho) else c0.ancho)*np.ones(len(X))*cr.k; L = np.asarray(c0.largo(q, az, al) if callable(c0.largo) else c0.largo)*np.ones(len(X))*cr.k; sd = np.cross(n, t); e = [0]; D_ = np.full(len(X), np.inf)
            while len(e) < 60:
                D = X - X[e[-1]]; D_ = np.minimum(D_, np.sqrt(((D*t).sum(1)/(L*.35))**2 + ((D*sd).sum(1)/(A*.62))**2 + ((D*n).sum(1)/A)**2)); j = int(D_.argmax())
                if D_[j] < 1: break
                e.append(j)
            R0 = None
            for atras in (.30, .20, .10, .0):          # si al echarla para atrás se sale de la línea del cabello, se echa menos
                R1 = X[e] - n[e]*dd[e][:, None] - t[e]*(L[e]*atras)[:, None]; n1, d1 = cr.cerca(R1); R1 = R1 - n1*d1[:, None]; q1 = cr.loc(R1); ok = cr.al(R1) - pe.borde(cr.az(q1)) > .003
                R0, n2, listo = (R1, n1, ok) if R0 is None else (np.where(listo[:, None], R0, R1), np.where(listo[:, None], n2, n1), listo | ok)
            c = pe.capas()[pe.capas().index(c0) if c0 in pe.capas() else 0]; c = copy.copy(c0); c.fijas = (R0, n2, t[e]); c.arranca = .92; X_, O, W, ID = c.crece(cr, pe, rg)
            if pe.tope is not None: X_, O, vi = corta(X_, O, cr, pe.tope); W = W[vi]
            if c.cae is not None and len(X_): X_, O = sin_brazo(X_, O, cr)
            if not len(X_): break
            V, F, loc, Tv, med, lar = cuerpo(X_, O, W, np.asarray(c.forma, float), c.grueso, c.tramos, c.roma, c.panza, c.puntos); loc[:, 2] += base; base += len(X_); P.append(dict(V=V, F=F + k, loc=loc, Tv=Tv, med=med, lar=lar, cla=np.full(len(V), c.claro), col=np.arange(len(V)) % (c.puntos + 1), no=np.full(len(V), c.puntos), nt=np.full(len(V), c.puntos + 1), mapa=np.zeros((len(V), 2)))); k += len(V)
    d = junta(); us, F = a_la_vista(d["V"], d["F"], [(cr.V, cr.F)]); return {**{a: x[us] for a, x in d.items() if a != "F"}, "F": F, "periodo": pe.periodo_casco}

def corta(X, O, cr, tope):
    """corte recto: lo que pasa de la línea se recoge hasta ella"""
    z = cr.al(X); li = tope(cr.az(cr.loc(X))) if callable(tope) else np.full(X.shape[:2], float(tope)); m, S = X.shape[0], X.shape[1] - 1; Y, Q = X.copy(), O.copy(); viva = np.ones(m, bool)
    for i in range(m):
        b = np.nonzero(z[i] < li[i])[0]
        if not len(b): continue
        if b[0] == 0: viva[i] = False; continue
        j = b[0]; a_, b_ = z[i, j - 1] - li[i, j - 1], z[i, j] - li[i, j]; w = float(np.clip(a_/max(a_ - b_, 1e-9), 0, 1)); f = np.linspace(0, j - 1 + w, S + 1); i0 = np.minimum(f.astype(int), S - 1); u = (f - i0)[:, None]; Y[i] = X[i, i0]*(1 - u) + X[i, i0 + 1]*u; Q[i] = O[i, i0]*(1 - u) + O[i, i0 + 1]*u
    return Y[viva], uni(Q)[viva], viva

def sin_brazo(X, O, cr):
    """el mechón que se iría a acostar sobre el hombro termina antes"""
    q = cr.loc(X); malo = (np.abs(q[..., 0]) > .118) & (cr.al(X) < -.100); S = X.shape[1] - 1; Y, Q = X.copy(), O.copy()
    for i in np.nonzero(malo.any(1))[0]: j = max(4, int(np.argmax(malo[i]))); f = np.linspace(0, j, S + 1); i0 = np.minimum(f.astype(int), S - 1); u = (f - i0)[:, None]; Y[i] = X[i, i0]*(1 - u) + X[i, i0 + 1]*u; Q[i] = O[i, i0]*(1 - u) + O[i, i0 + 1]*u
    return Y, uni(Q)

class Pintor:
    """color parejo: raíz oscura, cuerpo claro, brillo suave donde le pega la luz, surcos que siguen el mechón y casi nada de hebra"""
    def __init__(s, d, pe, cr): s.d, s.pe, s.cr = d, pe, cr
    def __call__(s, L, p, m, g):
        d, pe, cr = s.d, s.pe, s.cr; V = g(p["V"]).astype(np.float32); N = uni(g(p["N"])); lo = g(d["loc"]); u, v, i = np.clip(lo[:, 0], -1, 1), np.clip(lo[:, 1], 0, 1), np.round(lo[:, 2]).astype(int); t = uni(g(d["Tv"])); med, lar, cla = g(d["med"]), g(d["lar"]), g(d["cla"]); cas = i < 0; rg = np.random.default_rng(pe.semilla + 9); m_ = max(i.max() + 2, 1); r1, r2, r3 = rg.random(m_)[i], rg.random(m_)[i], rg.normal(0, 1, m_)[i]
        # hebra: rayitas suaves a lo largo del mechón (u constante), más juntas en la punta
        Q = np.stack([u*3.2 + r1*40, v*lar*9 + r2*30, r1*17], 1).astype(np.float32); h1, h2 = fbm(Q, (.55, 1.6, 1.), 2, 3) - .5, fbm(Q, (.16, 1.1, 1.), 2, 4) - .5
        if cas.any():
            c_ = np.nonzero(cas)[0]; e = max(.0014, 1.3e-3/max(L.pxmm, .3)); a_ = np.mean([fbm(V[c_] + (t[c_]*x).astype(np.float32), e*1.6, 2, 5) for x in np.linspace(-.014, .014, 9)], 0) - .5; h1[c_], h2[c_] = a_*1.6, a_*1.2; fa_ = pe.fase_casco(cr.loc(V[c_].astype(float)))
            if fa_ is not None: Qc = np.stack([fa_, r1[c_]*0, r1[c_]*0], 1).astype(np.float32); h1[c_], h2[c_] = fbm(Qc, .55, 2, 3) - .5, fbm(Qc, .16, 2, 4) - .5
        # dos o tres surcos por mechón
        an_ = np.zeros(m_); np.maximum.at(an_, i, med); an_ = an_[i]*2000/cr.k; ns = np.where(an_ < 24, 2 + (r2*2.6).astype(int), np.round(an_/8.5*(.8 + .4*r2)).astype(int)); fa = (r1 - .5)*.5; w = np.abs(((u*.5 + .5)*ns + fa + .10*np.sin(v*5 + r1*6)) % 1 - .5)*2; su = s01(w, .62, 1.)*s01(v, .02, .16)*(1 - s01(v, .84, .99))*(.55 + .45*np.sin(r3*9 + ns*1.7 + np.floor((u*.5 + .5)*ns + fa)*2.4))*(~cas)
        if cas.any() and fa_ is not None: g_ = fbm(Qc, 2.2, 2, 7); su[c_] = s01(np.abs(((fa_*.30 + g_*2.2) % 1) - .5)*2, .70, 1.)*.75
        if cas.any() and pe.pasto:                         # rapado: grano fino y mate, sin brillo de casco
            z = fbm(V[c_], .0016, 2, 21) - .5; y = fbm(V[c_], .0060, 2, 22) - .5; h1[c_], h2[c_] = z*1.5 + y*.5, z*1.2
        bo = np.abs(u)**4*(~cas); up = np.array([0, 0, 1.]); cl = pe.claridad(); ej = cr.c + np.array([0, .012, 0])*cr.k; ra = uni(V - ej); ho = uni(ra*np.array([1, 1, 0]) + 1e-6); H1 = uni(up*.85 + ho*.75); sH = np.sqrt(np.clip(1 - (t*H1).sum(1)**2, 0, 1))**14*np.clip((N*H1).sum(1), 0, 1)**2
        kc = pe.contraste; tono = (.74 + .10*(1 - kc) + .05*r3 + (.95 - .45*cl)*pe.brillo*sH*np.where(cas & bool(pe.pasto), .25, 1.)*(.60 + 1.1*np.clip(h1 + .5, 0, 1)))*(1 - .42*kc*su)*(1 - .26*kc*bo)*(1 - (1 - pe.raiz)*kc*(1 - s01(v*lar, 0, .030)))*(1 + pe.hebra*(1.1*h1 + .8*h2))*cla
        c0 = lin(pe.color); c1 = lin(pe.punta if pe.punta is not None else pe.color); C = (c0 + (c1 - c0)*s01(v*lar/np.maximum(lar, .12) if pe.punta is not None else v, *pe.corte_color)[:, None])*tono[:, None]; ra_ = 0.
        if pe.x_raya is not None: q = cr.loc(V.astype(float)); ra_ = np.exp(-((q[:, 0] - pe.x_raya)/.0011)**2)*(1 - s01(q[:, 1], .028, .050))*s01(q[:, 2], .030, .045)*(q[:, 1] > pe.raya_desde)*cas; C = C*(1 - .8*ra_[:, None]) + lin(pe.piel)*.62*(.8*ra_)[:, None]
        if pe.canas: z = fbm(Q*np.array([2.2, .3, 1], np.float32), (.22, 1., 1.), 1, 8) > 1 - pe.canas; C = np.where(z[:, None], lin((.62, .61, .60))*tono[:, None], C)
        d_ = dict(c=C.astype(np.float32), r=np.where(cas & bool(pe.pasto), .92, np.clip(.50 - .10*h1 + .12*su, .3, .8)).astype(np.float32), m=(pe.metal()*(1 - ra_)*np.where(cas & bool(pe.pasto), .3, 1.)).astype(np.float32), h=(-.75*(.5 + .5*kc)*su + pe.hebra*(.55*h1 + .30*h2)*(1 + 1.6*bool(pe.pasto))).astype(np.float32), ao=(1. - .30*cl)*(.25 + .75*kc))
        if p.get("sucio") or p.get("sangre"): import pintores; d_ = pintores.ensucia(d_, p, V, V, N.astype(np.float32))
        return d_
