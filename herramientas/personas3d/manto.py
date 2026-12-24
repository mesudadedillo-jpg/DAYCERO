"""Manto: el cabello largo es UNA superficie peinada (de la raya a la punta) calcada de la silueta de la foto, y cada mechón es una tira de esa superficie.
Por eso los mechones van parejos, no se cruzan y la forma es la de la foto; lo suelto (puntas, mechones de encima) se agrega después.

Superficie ─ Melena (raya, arco de arriba y caída) ─ Cola (tubo que cuelga del nudo) ─ Espalda (nace detrás de las orejas) ─ Banda (un mechón ancho junto a la cara)
viste(…) corta la superficie en mechones."""
import numpy as np
from scipy.interpolate import PchipInterpolator
from scipy.ndimage import gaussian_filter1d, map_coordinates
from scipy.spatial import cKDTree
from cabello import Capa, uni, s01, pto

NG, NT, SL, SR = 161, 80, .42, .56          # rejilla; parte del lado y de la coronilla a lo largo de «s» (0 = junto a la cara, 1 = centro de la nuca)
Z = np.array([0, 0, 1.])
def tabla(al, v, e=.001): o = np.argsort(al); a = np.asarray(al, float)[o]*e; f = PchipInterpolator(a, np.asarray(v, float)[o]*.001); return lambda x: f(np.clip(x, a[0], a[-1]))
def par(v): return v if np.ndim(v) == 2 else (v, v)

class Superficie:
    """rejilla (NG, NT): g de 0 a 2 a lo ancho; t de la raíz a la punta"""
    cerrado, despega = False, None
    def __init__(s, cr, pe, **kw): s.cr, s.pe = cr, pe; [setattr(s, a, b) for a, b in kw.items()]; s.termina(s.columnas())
    def pon(s, x, y, al): cr = s.cr; return np.stack(np.broadcast_arrays(cr.c[0] + cr.k*x, cr.c[1] + cr.k*y, cr.ez + cr.k*al), -1)
    def termina(s, X):
        pe, cr, k = s.pe, s.cr, s.cr.k; g = np.linspace(0, 2, NG)
        for _ in range(2):
            X = s.reparte(s.empuja(X), 120)
            Y = gaussian_filter1d(X, 2.2, axis=1, mode="nearest"); Y = Y if s.cerrado else gaussian_filter1d(Y, 1.6, axis=0, mode="nearest"); X[:, 1:-1] = Y[:, 1:-1]
        X = s.empuja(s.reparte(X, NT)); s.X = X; s.ln = np.concatenate([np.zeros((NG, 1)), np.cumsum(np.linalg.norm(np.diff(X, axis=1), axis=-1), 1)], 1); s.al = cr.al(X); fg = dict(axis=0, mode="nearest") if not s.cerrado else dict(axis=0, mode="wrap")
        Tt = uni(np.gradient(X, axis=1)); Tg = np.gradient(X, axis=0)
        if s.cerrado: Tg[0] = Tg[-1] = X[1] - X[-2]
        Tg = uni(gaussian_filter1d(uni(Tg), 2., **fg)); N = uni(np.cross(Tg, Tt)); ra = X - (X.mean(0, keepdims=True) if s.cerrado else cr.c + np.array([0, .005, 0])*k); ra = ra*(1. if s.cerrado else np.array([1, 1, .2])); N = np.where(((N*ra).sum(-1) > 0).mean() > .5, 1, -1)*N; N = uni(gaussian_filter1d(gaussian_filter1d(N, 1.5, axis=1, mode="nearest"), 1.5, **fg)); s.N, s.Tg = N, uni(Tg - N*pto(Tg, N)); i = (s.al > pe.onda[4]*.001).sum(1).clip(0, NT - 1); s.l0 = s.ln[np.arange(NG), i] if not s.cerrado else np.zeros(NG)
        rg = np.random.default_rng(pe.semilla + 3); fa = rg.uniform(0, 6.28, 4); s.fase = 1.0*np.sin(g*3.1 + fa[0]) + .7*np.sin(g*6.7 + fa[1]) + .4*np.sin(g*12.3 + fa[2]) + np.where(g <= 1, 0, 1.3)*s01(np.abs(g - 1), 0, .4)
        if s.cerrado: s.fase = 1.0*np.sin(np.pi*g + fa[0]) + .7*np.sin(2*np.pi*g + fa[1])
    def empuja(s, X):
        """nada se mete en la cabeza, el cuerpo ni la ropa"""
        k = s.cr.k; n, d = s.cr.cerca(X.reshape(-1, 3)); m = np.broadcast_to(((s.despega or s.pe.despega)*.001*k*s01(np.linspace(0, 1, X.shape[1]), .0, .10))[None], X.shape[:2]).ravel(); e = np.maximum(m - d, 0); return X + (n*e[:, None]).reshape(X.shape)
    def reparte(s, X, m):
        L = np.concatenate([np.zeros((len(X), 1)), np.cumsum(np.linalg.norm(np.diff(X, axis=1), axis=-1), 1)], 1); f = np.linspace(0, 1, m); return np.stack([np.stack([np.interp(f*L[i, -1], L[i], X[i, :, j]) for j in range(3)], 1) for i in range(len(X))])
    def env(s, g): return np.mod(g, 2.) if s.cerrado else np.clip(g, 0, 2)
    def toma(s, A, g, t): c = np.stack([s.env(g).ravel()*(NG - 1)/2, np.clip(t, 0, 1).ravel()*(NT - 1)]); return map_coordinates(A, c, order=1, mode="nearest").reshape(g.shape) if A.ndim == 2 else np.stack([map_coordinates(A[..., j], c, order=1, mode="nearest").reshape(g.shape) for j in range(A.shape[-1])], -1)

    def tira(s, gc, hw, t0, t1, alza, rg, tramos=18, puntos=6, forma=(.8, 1., 1., 1., .85, .55, 0.), panza=.0050, fondo=.0030, ladea=0., des=1., va=0., suelta=0., claro=1.):
        """un mechón: de la columna gc (se corre «va» hacia la punta), medio ancho hw (en g), de t0 a t1, levantado «alza» metros"""
        pe, k = s.pe, s.cr.k; T_ = np.linspace(0, 1, tramos + 1); t = t0 + (min(t1, 1.) - t0)*T_; fo = np.interp(T_, np.linspace(0, 1, len(forma)), forma); u = np.r_[np.linspace(-1, 1, puntos), .5, -.5]; ce = gc + va*s01(T_, .15, 1.); G = ce[:, None] + u[None]*hw*fo[:, None]; Tt = np.broadcast_to(t[:, None], G.shape); X, N, L = s.toma(s.X, G, Tt), uni(s.toma(s.N, G, Tt)), uni(s.toma(s.Tg, G, Tt)); gg = np.linspace(0, 2, NG); ln = s.toma(s.ln, G, Tt) - np.interp(s.env(ce), gg, s.l0)[:, None]; lar = s.toma(s.ln, ce[:, None], t[:, None])[:, 0]
        At, An, la, de, _ = pe.onda; At, An, la = At*.001*k, An*.001*k, la*.001*k; ph = np.interp(s.env(gc), gg, s.fase) + rg.normal(0, 1)*de; am = s01(ln, -.02*k, la*.55)*(1 + .25*s01(t, .6, 1.))[:, None]*rg.uniform(.85, 1.15)*des; th = 2*np.pi*ln/la*rg.uniform(.95, 1.05) + ph
        X = X + L*(At*am*np.sin(th))[..., None] + N*(An*am*(np.cos(th) + .35))[..., None]; X = X + N*((pe.voltea*.001*k*rg.uniform(.6, 1.4) + suelta*k)*s01(t, .70, 1.)**1.4 + suelta*.6*k*s01(T_, 0, .5))[:, None, None]
        if t1 > 1: d = uni(X[-1] - X[-3]); X = X + d[None]*((t1 - 1)*lar[-1]*s01(T_, .72, 1.))[:, None, None]
        a = np.abs(u); ab = np.where(np.arange(len(u)) < puntos, (1 - a**2.2), 0.); ba = np.where(np.arange(len(u)) < puntos, 0., 1.); en = s01(T_, 0., .06 if t0 < .02 else .22); gr = np.minimum(1, fo/.45); al_ = (alza*k*en - (.0030*k)*(1 - en))[:, None]; h = al_ + panza*k*ab[None]*gr[:, None] - fondo*k*ba[None]*gr[:, None] - .0012*k*(a[None]**4)*(1 - ba)[None] + ladea*k*u[None]*gr[:, None]
        X = X + N*h[..., None]; n, d = s.cr.cerca(X.reshape(-1, 3)); mn = (np.where(ba > 0, .0010, .0030)[None]*k*s01(t, 0, .06)[:, None])*np.ones(X.shape[:2]); e = np.maximum(mn.ravel() - d, 0)*(np.repeat(t, len(u)) > .01); X = X + (n*e[:, None]).reshape(X.shape)
        if fo[-1] < .02: X[-1] = X[-1].mean(0)
        c = len(u); r = np.arange(tramos)[:, None]*c; j = np.arange(c)[None]; j2 = (j + 1) % c; A, B, C, D = (r + j).ravel(), (r + j2).ravel(), (r + c + j2).ravel(), (r + c + j).ravel(); F = np.vstack([np.stack([A, B, C], 1), np.stack([A, C, D], 1)])
        if fo[-1] >= .02: q = tramos*c; F = np.vstack([F] + [[[q, q + i, q + i + 1]] for i in range(1, c - 1)])
        V = X.reshape(-1, 3); ar = np.linalg.norm(np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]]), axis=1); F = F[ar > 1e-10]; N0 = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]]); ce_ = X.mean(1)[(F[:, 0]//c)]; F = F if (((V[F].mean(1) - ce_)*N0).sum(1) > 0).mean() > .5 else F[:, ::-1]
        Tv = uni(np.gradient(X, axis=0)).reshape(-1, 3); me = np.linalg.norm(X[:, puntos - 1] - X[:, 0], axis=1)/2; loc = np.stack(np.broadcast_arrays(u[None], (T_*.999)[:, None], np.zeros((1, 1))), -1).reshape(-1, 3); n_ = len(V); return dict(V=V, F=F, loc=loc, Tv=Tv, med=np.repeat(me, c), lar=np.full(n_, lar[-1] - lar[0]), cla=np.full(n_, claro), col=np.tile(np.arange(c), tramos + 1), no=np.full(n_, puntos), nt=np.full(n_, c))

class _Rizos:
    """rizo: un mechón redondo que gira alrededor de su columna"""
    def rizo(s, gc, t0, t1, rg, ancho=.0150, radio=.0095, paso=.052, tramos=44, alza=0., claro=1., forma=(.55, 1., 1., 1., 1., .9, .55, 0.), grueso=.50):
        import mechones as ME
        k = s.cr.k; n = tramos*2; t = np.linspace(t0, t1, n + 1); g = np.full(n + 1, gc); X, N, L, ln = s.toma(s.X, g, t), uni(s.toma(s.N, g, t)), uni(s.toma(s.Tg, g, t)), s.toma(s.ln, g, t); ln = ln - ln[0]; f = np.linspace(0, 1, n + 1); R = radio*k*s01(f, 0, .16)*(1 - .25*s01(f, .75, 1.))*rg.uniform(.85, 1.15); th = rg.choice([-1, 1])*2*np.pi*ln/(paso*k*rg.uniform(.88, 1.14)) + rg.uniform(0, 6.28); X = X + N*(alza*k*s01(f, 0, .12))[:, None] + (N*np.cos(th)[:, None] + L*np.sin(th)[:, None])*R[:, None]; O = uni(N*np.cos(th)[:, None]*1.1 + L*np.sin(th)[:, None] + N*.25)
        nn, d = s.cr.cerca(X); X = X + nn*np.maximum(.004*k - d, 0)[:, None]; V, F, loc, Tv, med, lar = ME.cuerpo(X[None], O[None], np.array([ancho*k*rg.uniform(.85, 1.15)]), forma, grueso, tramos, False, (.8, 1., 1., 1., 1., .9, .6), 5); m = len(V); return dict(V=V, F=F, loc=loc, Tv=Tv, med=med, lar=lar, cla=np.full(m, claro), col=np.arange(m) % 6, no=np.full(m, 5), nt=np.full(m, 6))
Superficie.rizo = _Rizos.rizo

def sobre(cr, az, al, alto=.004):
    """puntos sobre la cabeza dados por ángulo (grados) y altura (mm)"""
    P = cr.p[:cr.n0]; q = cr.loc(P); a = np.degrees(cr.az(q)); T_ = cKDTree(np.stack([a*1.4, cr.al(P)*1000], 1)); az, al = np.asarray(az, float), np.asarray(al, float); d, i = T_.query(np.stack([az*1.4, al], 1), k=14); n = uni(cr.n[:cr.n0][i].mean(1)); X = P[i].mean(1); X, n = gaussian_filter1d(X, 3., axis=0, mode="nearest"), uni(gaussian_filter1d(n, 3., axis=0, mode="nearest")); _, d = cr.cerca(X, sola=True); return X + n*(alto*cr.k - d)[:, None], n
def pieza(X, O, ancho, forma, grueso=.42, tramos=20, puntos=5, claro=1., panza=(.8, 1., 1., 1., 1., .8)):
    import mechones as ME
    V, F, loc, Tv, med, lar = ME.cuerpo(X[None], O[None], np.array([ancho]), forma, grueso, tramos, False, panza, puntos); m = len(V); return dict(V=V, F=F, loc=loc, Tv=Tv, med=med, lar=lar, cla=np.full(m, claro), col=np.arange(m) % (puntos + 1), no=np.full(m, puntos), nt=np.full(m, puntos + 1))
class Sueltas:
    """piezas hechas a mano (torcidos, vueltas) que van junto con las superficies"""
    def __init__(s, P): s.P = P
def torcido(cr, az, al, ancho=.013, radio=.0042, paso=.046, alto=.0085, cabos=2):
    """dos cabos que se enredan sobre la cabeza siguiendo un camino (ángulo, altura)"""
    n = 80; f = np.linspace(0, 1, n); t = np.linspace(0, 1, len(az)); A, H = PchipInterpolator(t, az)(f), PchipInterpolator(t, al)(f); X, O = sobre(cr, A, H, alto); T_ = uni(np.gradient(X, axis=0)); L = np.cross(T_, O); ln = np.r_[0, np.cumsum(np.linalg.norm(np.diff(X, axis=0), axis=1))]; k = cr.k; R = []
    for j in range(cabos): th = 2*np.pi*ln/(paso*k) + 2*np.pi*j/cabos; c, s = np.cos(th)[:, None], np.sin(th)[:, None]; R.append(pieza(X + (O*c + L*s)*radio*k*s01(f, 0, .2)[:, None], uni(O*c*.6 + L*s*.6 + O*.7), ancho*k, (.5, 1., 1., 1., 1., .8), .50, 26, 5))
    return R
def vuelta(c, eje, radio, ancho, k):
    """mechón que envuelve el nudo de la coleta"""
    e = uni(np.array(eje, float)); u = uni(np.cross(e, [1., .1, 0])); w = np.cross(e, u); a = np.linspace(0, 2*np.pi*1.04, 40); O = u*np.cos(a)[:, None] + w*np.sin(a)[:, None]; return [pieza(c + O*radio*k + e*(np.linspace(-.18, .18, 40)*ancho*k)[:, None], O, ancho*k, (1., 1., 1.), .36, 22, 5, panza=(1., 1., 1.))]

class Melena(Superficie):
    """g de 0 (cara, su derecha) a 2 (cara, su izquierda) pasando por la nuca en 1. va = "f" (lo que cae al pecho) o "b" (a la espalda) cuando pasa del hombro"""
    va = None
    def columnas(s):
        cr, pe, k, pon = s.cr, s.pe, s.cr.k, s.pon; g = np.linspace(0, 2, NG); la = np.where(g <= 1, -1., 1.); u = np.where(g <= 1, g, 2 - g); J = pe.junta*.001; W, I, Y = ([tabla(pe.alturas, v) for v in par(x)] for x in (pe.fuera, pe.cara, pe.frente)); B = tabla(pe.alturas, pe.atras); vol = pe.volumen; i = la[:, None] > 0
        def H(al):                                        # corte horizontal: herradura arriba de los hombros; abajo, cortina del pecho o de la espalda
            al = np.broadcast_to(al, (NG, np.shape(al)[-1])); w, c, y, b = np.where(i, W[1](al), W[0](al))*vol, np.where(i, I[1](al), I[0](al)), np.where(i, Y[1](al), Y[0](al)), B(al)*vol; a = np.clip(u/SL, 0, 1)[:, None]; p = a*np.pi/2; p2 = np.clip((u - SL)/(1 - SL), 0, 1)[:, None]*np.pi/2; de = u[:, None] < SL; yS = .004
            x = np.where(de, c + (w - c)*np.sin(p), w*np.cos(p2)); y_ = np.where(de, yS - (yS - y)*np.cos(p), yS + (b - yS)*np.sin(p2)); m = s01(-al, .080, .165)*pe.hombro
            if s.va == "f": xl, yl = c + (pe.pecho*.001 - c)*a**.9, y + .014*a**2
            else: xl, yl = pe.espalda*.001*np.cos(p2)**.9, b - .012*np.cos(p2)
            return pon(la[:, None]*(x*(1 - m) + xl*m), y_*(1 - m) + yl*m, al)
        # raíces: en hilera a cada lado de la raya y en abanico en la coronilla
        P0 = cr.p[:cr.n0]; q = cr.loc(P0); al = cr.al(P0); ok = al > .050; T_ = cKDTree(q[ok][:, :2]); zz = al[ok]; x0, yc = (pe.x_raya or 0.), pe.coronilla[0]*.001; xc = pe.coronilla[1]*.001; fr = q[ok][(np.abs(q[ok][:, 0] - x0) < .008) & (zz > pe.nace(np.arctan2(q[ok][:, 0], -q[ok][:, 1])) + .001)][:, 1].min() + .001; e = np.clip(u/SR, 0, 1); be = np.clip((u - SR)/(1 - SR), 0, 1)*np.pi/2; r = .0045
        se = getattr(pe, "seccion", 0.)*.001; fx = fr + se*.42; x = np.where(u < SR, la*.0020 + x0 + (xc - x0)*s01(e, .45, 1.) + la*se*(1 - s01(e, 0, 1.)), xc + la*.0020*np.cos(be)) + la*r*np.cos(be)*s01(u, SR - .12, SR + .02); y = np.where(u < SR, fx + (yc - fx)*e, yc + r*np.sin(be)); d, j = T_.query(np.stack([x, y], 1), k=12); z = (zz[j]/np.maximum(d, 1e-4)).sum(1)/(1/np.maximum(d, 1e-4)).sum(1); z = gaussian_filter1d(z, 2.); R0 = pon(x, y, z + .0022 + .0055*s01(u, SR - .22, SR + .02))
        # de la raíz a la junta: arco que sube, abre y baja (como cae el cabello de verdad)
        H0, H1 = H(np.array([J]))[:, 0], H(np.array([J - .006]))[:, 0]; T3 = uni(H1 - H0); ab = uni(np.stack([la*np.cos(be), np.sin(be) - pe.adelante*(1 - s01(u, 0, .30)), 0*u], 1)); ho = np.linalg.norm((H0 - R0)[:, :2], axis=1); su = PchipInterpolator([0, .22, SR, 1], pe.sube)(u)*.001*k*vol; ve = R0[:, 2] + su*.5 - H0[:, 2]; P1 = R0 + ab*(ho*pe.redondo[0])[:, None] + Z*su[:, None]; P2 = H0 - T3*(ve*pe.redondo[1])[:, None]; f = np.linspace(0, 1, 40)[None, :, None]; Bz = R0[:, None]*(1 - f)**3 + 3*P1[:, None]*f*(1 - f)**2 + 3*P2[:, None]*f**2*(1 - f) + H0[:, None]*f**3
        pu = np.interp(u, *(([0, SL, 1], pe.puntas) if len(pe.puntas) == 3 else ([0, SL, .60, 1], pe.puntas)))*.001; s.pu = pu = gaussian_filter1d(pu, 3.); w = np.linspace(0, 1, 90)[None, 1:]; return np.concatenate([Bz, H(J + (pu[:, None] - J)*w)], 1)

class Cola(Superficie):
    """tubo que sale del nudo y cuelga; `gordo` = (parte del largo, medio ancho, medio fondo) en mm"""
    cerrado = True
    def columnas(s):
        cr, pe, k = s.cr, s.pe, s.cr.k; g = np.linspace(0, 2, NG); t, a, b = np.array(pe.gordo, float).T; n = 130; f = np.linspace(0, 1, n + 1); A, B = PchipInterpolator(t, a)(f)*.001*k, PchipInterpolator(t, b)(f)*.001*k; h = pe.largo_cola*k/n; d = uni(np.array(pe.sale, float)); p = pe.punto_nudo(cr) - d*.004*k; E = [p]; ab = uni(np.array([0, pe.cuelga_atras, -1.]))
        for i in range(n): d = uni(d*(1 - .070*s01(i*h/k, .012, .05)) + ab*.070*s01(i*h/k, .012, .05)); p = p + d*h; m, q = cr.cerca(p[None]); e = max(B[i + 1]*.92 + .003*k - q[0], 0)*s01(i/n, .02, .12); p = p + m[0]*e; E.append(p)
        E = np.array(E); G = gaussian_filter1d(E, 4., axis=0, mode="nearest"); w = s01(f, 0, .05)[:, None]; E = E*(1 - w) + G*w; T_ = uni(np.gradient(E, axis=0)); X_ = np.array([1., 0, 0]); X_ = uni(X_ - T_*(T_ @ X_)[:, None]); O = np.cross(T_, X_); ph = np.pi*g; return E[None] + X_[None]*(A[None]*np.sin(ph)[:, None])[..., None] + O[None]*(B[None]*np.cos(ph)[:, None])[..., None]

class Hongo(Superficie):
    """sin raya: sale de la coronilla para todos lados y cae alrededor (g = 0 al frente, 1 en la nuca). Tablas por ángulo, en grados y mm: grueso_az, punta_az y mete_az (cuánto se cierra al bajar, 0.1 = 10%)"""
    cerrado = True
    def columnas(s):
        cr, pe, k, pon = s.cr, s.pe, s.cr.k, s.pon; g = np.linspace(0, 2, NG); fi = np.where(g <= 1, g, g - 2)*180.; t_ = lambda q, e=.001: PchipInterpolator(q[0], np.asarray(q[1], float)*e)(np.abs(fi)); J = pe.junta*.001; P, n = sobre(cr, fi, np.full(NG, pe.junta), 0.); q = cr.loc(P)[:, :2]; q[-1] = q[0]; r = np.linalg.norm(q, axis=1, keepdims=True); q = q*(1 + t_(pe.grueso_az)[:, None]*pe.volumen/r); q = gaussian_filter1d(q, 4., axis=0, mode="wrap"); pu, me = t_(pe.punta_az), t_(pe.mete_az, 1.)
        def H(al): f = s01((J - al)/np.maximum(J - pu[:, None], .02), 0, 1.); r = 1 - me[:, None]*f; return pon(q[:, :1]*r, q[:, 1:]*r, al)
        P0 = cr.p[:cr.n0]; q0 = cr.loc(P0); al = cr.al(P0); ok = al > .050; T_ = cKDTree(q0[ok][:, :2]); c = np.array([pe.coronilla[1], pe.coronilla[0]])*.001; d = uni(q - c); x, y = (c + d*.0045).T; D, j = T_.query(np.stack([x, y], 1), k=12); z = al[ok][j].mean(1); R0 = pon(x, y, z + .009); H0, H1 = H(np.full((NG, 1), J))[:, 0], H(np.full((NG, 1), J - .006))[:, 0]; T3 = uni(H1 - H0); ho = np.linalg.norm((H0 - R0)[:, :2], axis=1); su = PchipInterpolator([0, 60, 120, 180], pe.sube)(np.abs(fi))*.001*k; ve = R0[:, 2] + su*.5 - H0[:, 2]; P1 = R0 + np.c_[d, 0*z]*(ho*pe.redondo[0])[:, None] + Z*su[:, None]; P2 = H0 - T3*(ve*pe.redondo[1])[:, None]; f = np.linspace(0, 1, 40)[None, :, None]; Bz = R0[:, None]*(1 - f)**3 + 3*P1[:, None]*f*(1 - f)**2 + 3*P2[:, None]*f**2*(1 - f) + H0[:, None]*f**3; w = np.linspace(0, 1, 90)[None, 1:]; X = np.concatenate([Bz, H(J + (pu[:, None] - J)*w)], 1); X[-1] = X[0]; return X

class Franja(Superficie):
    """cabello corto pegado a los lados y atrás: de la orilla de arriba a la línea del cabello. arriba(az) en metros"""
    def columnas(s):
        cr, pe = s.cr, s.pe; g = np.linspace(-1, 1, NG); a0 = pe.desde_az; fi = g*a0 if pe.al_frente else np.sign(g + 1e-9)*(180 - np.abs(g)*(180 - a0))*-1; n = 60; f = np.linspace(0, 1, n); q = np.zeros((NG, 3)); ar = np.asarray(pe.arriba(np.radians(fi)), float); ab = np.asarray(pe.abajo(np.radians(fi)), float) if pe.al_frente else np.maximum(pe.borde(np.radians(fi)), pe.nace(np.radians(fi))); ar, ab = gaussian_filter1d(ar, 2., mode="nearest"), gaussian_filter1d(ab, 1.5, mode="nearest"); H = ar[:, None] + (ab - ar)[:, None]*f[None]; A = np.repeat(fi[:, None], n, 1); X = []
        for i in range(NG): P, N = sobre(cr, A[i], H[i]*1000, .001); X.append(P + N*(pe.esp*pe.volumen*cr.k*((.62 + .38*s01(f, 0, .25)) if pe.al_frente else (.10 + .90*s01(f, 0, .42)))*(1 - .55*s01(f, .55, 1.))*(1 - .62*(1 - s01(f, .1, .5))*(abs(fi[i]) < 14) if pe.al_frente else 1.))[:, None])
        return np.stack(X)
def viste_franja(M, pe, rg, hw=1.62):
    """hileras de mechones cortos y parejos, peinados hacia atrás"""
    P = []; n = pe.por_hilera
    for j, (a, b) in enumerate(pe.hileras):
        for i in range(n): g = (i + .5 + .5*(j % 2))*2/n; h = hw/n; g = np.clip(g, h, 2 - h); d = 1 if g < 1 else -1; P.append(M.tira(g, h*rg.uniform(.9, 1.15), max(0., a + rg.uniform(-.05, .05)*(a > 0)), min(1.25, b + rg.uniform(-.07, .06)), .0012 if i % 2 else -.0004, rg, 9, 5, (.12, .62, .95, 1., .92, .62, 0.), pe.panza_corta*.001, .0020, va=d*(pe.peina_atras + rg.normal(0, .25))*h, claro=1. + .06*rg.normal()))
    for i, p in enumerate(P): p["loc"][:, 2] = i
    return P

class Espalda(Superficie):
    """cabello suelto por la espalda: nace de oreja a oreja por debajo de lo recogido. Usa `caida` = (alturas, medio ancho, qué tan atrás)"""
    def columnas(s):
        cr, pe, pon = s.cr, s.pe, s.pon; g = np.linspace(0, 2, NG); x = np.sin((g - 1)*np.pi/2); al, w, b = pe.caida; W, B = tabla(al, w), tabla(al, b); P = cr.p[:cr.n0]; q = cr.loc(P); a = cr.al(P); m = (q[:, 1] > .0) & (a > -.03); T_ = cKDTree(np.stack([q[m][:, 0], a[m]], 1)); a0 = pe.nace_atras[0]*.001 + (pe.nace_atras[1] - pe.nace_atras[0])*.001*np.cos((g - 1)*np.pi/2)**.8; d, j = T_.query(np.stack([x*.066, a0], 1), k=10); y0 = q[m][:, 1][j].mean(1); y0 = gaussian_filter1d(y0, 4., mode="nearest"); R0 = pon(x*.066, y0 + .001, a0)
        pu = (pe.punta_atras[0] + (pe.punta_atras[1] - pe.punta_atras[0])*np.cos((g - 1)*np.pi/2))*.001; f = np.linspace(0, 1, 110)[None]; h = a0[:, None] + (pu - a0)[:, None]*f; w = s01(f, 0, .16); xx = x[:, None]*W(h); yy = B(h) - .034*np.abs(x[:, None])**2.6*(1 - .6*s01(-h, .12, .22)); X = pon(xx, yy, h); return R0[:, None]*(1 - w[..., None]) + X*w[..., None] - np.array([0, 0, 0.])

class Fleco(Superficie):
    """fleco recto: una sola hoja que sale de la coronilla, pasa por arriba de la frente y cae pareja. Medidas en mm: medio ancho abajo, altura de la punta, desde dónde sale"""
    medio, punta, desde, sube, sale_, curva = 50, 15, 24, 8.5, 9., 5.
    def columnas(s):
        cr, k = s.cr, s.cr.k; g = np.linspace(-1, 1, NG); P0 = cr.p[:cr.n0]; q = cr.loc(P0); al = cr.al(P0); ok = al > .040; T_ = cKDTree(q[ok][:, :2]); zz = al[ok]; me, pu = s.medio*.001, s.punta*.001; e = np.linspace(0, 1, 60)[None]; ce = q[ok][np.abs(q[ok][:, 0]) < .010]; yf = ce[ce[:, 1] < 0]; y0 = yf[np.argmin(np.abs(al[ok][np.abs(q[ok][:, 0]) < .010][ce[:, 1] < 0] - .064))][1]
        x = g[:, None]*me*(.10 + .90*s01(e, 0, .95)); yb = y0 + .012*np.abs(g[:, None])**2.2; y = s.desde*.001 + (yb - s.desde*.001)*e; d, j = T_.query(np.stack([x, y], -1).reshape(-1, 2), k=14); z = zz[j].mean(1).reshape(x.shape); z = gaussian_filter1d(gaussian_filter1d(z, 3., axis=1, mode="nearest"), 5., axis=0, mode="nearest"); A = s.pon(x, y - .004*s01(e, .7, 1.), z + s.sube*.001*s01(e, -.12, .25))
        f = np.linspace(0, 1, 46)[None, 1:]; z1 = z[:, -1:] + s.sube*.001; yy = yb - .004 - s.sale_*.001*np.sin(np.clip(f*1.35, 0, 1)*np.pi/2) + s.curva*.001*s01(f, .55, 1.) + 0*x[:, :1]; B = s.pon(np.broadcast_to(g[:, None]*me*(1 + .02*f), (NG, f.shape[1])), yy, z1 + (pu - z1)*f**1.05); return np.concatenate([A, B], 1)

class Banda(Superficie):
    """un mechón ancho que cae junto a la cara. eje = puntos (x, y, altura) en mm; ancho en mm; mira = hacia dónde da la cara del mechón"""
    eje, ancho, mira = None, 34, (.6, -.8, 0)
    def columnas(s): E = np.array(s.eje, float)*.001; t = np.r_[0, np.cumsum(np.linalg.norm(np.diff(E, axis=0), axis=1))]; f = np.linspace(0, t[-1], 100); E = PchipInterpolator(t, E)(f); L = uni(np.cross(Z, np.array(s.mira, float))); g = np.linspace(-1, 1, NG); w = s.ancho*.0005*(.55 + .45*s01(f/f[-1], 0, .2)); Q = E[None] + L[None, None]*(g[:, None]*w[None])[..., None]; return s.pon(Q[..., 0], Q[..., 1], Q[..., 2])

def viste(M, pe, rg, cuantos=None, traslape=1.28, sueltos=None, elige=None, claro=1.):
    """corta la superficie en mechones. cuantos = (de fondo, grandes, de encima, sueltos); elige(g) -> superficie que le toca a esa columna"""
    if isinstance(M, Franja): return viste_franja(M, pe, rg)
    if isinstance(M, Sueltas):
        for i, p in enumerate(M.P): p["loc"][:, 2] = i
        return M.P
    P = []; n0, n1, n2, n3 = cuantos or pe.cuantos; roma = pe.recto; fp = (.8, 1., 1., 1., 1., 1., 1.) if roma else pe.final; q = lambda n: (np.arange(n) + .5)*2/max(n, 1); S = elige or (lambda g: M); lim = (lambda g, h: g) if M.cerrado else (lambda g, h: np.clip(g, min(h, 1.), max(2 - h, 1.))); sueltos = pe.sueltos if sueltos is None else sueltos; hw = traslape/max(n1, 1)
    for g in q(n0): h = 1.5/n0; g = lim(g, h*.92); P.append(S(g).tira(g, h, 0., 1. if roma else (.72 if pe.chino else .92) + .05*rg.random(), -.0078, rg, 14, 5, fp if roma else (.8, 1., 1., 1., 1., .8, 0.), .0020, .0020, des=.8, claro=.68*claro))
    if pe.chino:
        for i, g in enumerate(q(n1)): P.append(S(g).rizo(np.clip(g, .03, 1.97) if not M.cerrado else g, 0., 1 + pe.disparejo*rg.uniform(-1.2, 0.), rg, pe.rizo[0]*.001, pe.rizo[1]*.001, pe.rizo[2]*.001, pe.tramos, .001*(i % 2), claro=claro))
        for i, g in enumerate(q(n2)): t0 = rg.uniform(0., .5); P.append(S(g).rizo(np.clip(g + rg.uniform(-.5, .5)*2/n2, .03, 1.97) if not M.cerrado else g + rg.uniform(-.5, .5)*2/n2, t0, rg.uniform(max(.72, t0 + .4), 1.), rg, pe.rizo[0]*.00078, pe.rizo[1]*.00095, pe.rizo[2]*.0009, int(pe.tramos*.7), rg.uniform(.004, .009), claro=1.06*claro))
        for i, p in enumerate(P): p["loc"][:, 2] = i
        return P
    for i, g in enumerate(q(n1)): g = lim(g + rg.normal(0, .10)*hw, hw*.95); P.append(S(g).tira(g, hw*rg.uniform(.90, 1.15), 0., 1. if roma else 1 + pe.disparejo*rg.uniform(-1, .8), .0016 if i % 2 else -.0014, rg, pe.tramos, 6, fp, pe.panza*.001, .0030, ladea=.0009*(1 if g < 1 else -1), va=0. if roma else rg.normal(0, .30)*hw, claro=claro))
    for i, g in enumerate(q(n2)):
        g = lim(g + rg.uniform(-.4, .4)*2/n2, .05); t0 = rg.uniform(.08, .34) if i % 2 else rg.uniform(.40, .62); t1 = min(.98, t0 + rg.uniform(.50, .66)) if i % 2 else rg.uniform(.97, 1.04); P.append(S(g).tira(g, hw*rg.uniform(.38, .60), t0, 1. if roma else t1, .0032, rg, 14, 5, (.08, .62, 1., 1., .82, .5, 0.) if not roma else (.1, .7, 1., 1., 1., 1., 1.), pe.panza*.0008, .0030, des=1.10, va=0. if roma else rg.normal(0, .7)*hw, claro=1.05*claro))
    for i in range(n3): g = sueltos[i] if i < len(sueltos) else rg.uniform(.1, 1.9); P.append(S(g).tira(g, hw*rg.uniform(.16, .24), .05 if g < .15 or g > 1.85 else rg.uniform(.15, .35), 1., .0034, rg, 20, 4, (.25, .8, 1., .95, .75, .45, 0.), .0028, .0020, des=1.25, suelta=rg.uniform(.002, .006), claro=1.08*claro))
    for i, p in enumerate(P): p["loc"][:, 2] = i
    return P

class Manto(Capa):
    """capa que corta una o varias superficies: superficies(cr, pe) -> lista de (superficie, opciones de viste)"""
    superficies = None
    def piezas(s, cr, pe, rg):
        P, b = [], 0
        for M, op in (s.superficies or melena)(cr, pe):
            for p in viste(M, pe, rg, **op): p["loc"][:, 2] += b; P.append(p)
            b = int(P[-1]["loc"][0, 2]) + 1 if P else b
        return P
def melena(cr, pe):
    if not pe.hombro: return [(Melena(cr, pe), {})]
    f, b = Melena(cr, pe, va="f"), Melena(cr, pe, va="b"); return [(b, dict(elige=lambda g: f if min(g, 2 - g) < SL else b))]
