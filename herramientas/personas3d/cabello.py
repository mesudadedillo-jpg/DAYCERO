"""Cabello esculpido por mechones macizos (sin transparencias).

Peinado                 elige raya, línea de nacimiento, degradado, color y sus capas
 ├─ casco               volumen base pegado a la cabeza, para que nunca se vea hueco
 └─ Capa                un grupo de mechones: dónde nacen, qué tan largos son, hacia dónde se peinan y cuánto volumen llevan
     └─ mechón          curva guía que nace en el cuero cabelludo, sigue el peine, se levanta hasta su altura y cae
         └─ hijos       gajos alrededor de la guía, que se juntan en la punta

Unidades: metros a escala de una cabeza normal. Ejes: +X su izquierda, -Y al frente, +Z arriba. az = ángulo alrededor (0 = frente, + = su izquierda), al = altura desde los ojos."""
import functools, json, struct
import numpy as np, cv2
from scipy.spatial import cKDTree
import hebras as HB
import tela as T

def uni(v): return v/np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-9)
def s01(x, a=0., b=1.): t = np.clip((np.asarray(x, float) - a)/(b - a), 0, 1); return t*t*(3 - 2*t)
def pto(a, b): return (a*b).sum(-1, keepdims=True)
def mezcla(a, b, t): t = np.asarray(t, float); t = t[..., None] if np.ndim(t) == np.ndim(a) - 1 else t; return a*(1 - t) + b*t
def gira(v, eje, a):
    """gira v alrededor de eje (unitario) un ángulo a por renglón"""
    a = np.asarray(a, float)[..., None]; c, s = np.cos(a), np.sin(a); return v*c + np.cross(eje, v)*s + eje*pto(eje, v)*(1 - c)
def ondita(q, tam, semilla=0):
    """ruido suave -1..1 por punto"""
    from pintura import fbm
    return (fbm(np.asarray(q, np.float32), tam, 2, semilla) - .5)*3.2


class Craneo:
    """superficie donde nace y se apoya el cabello: cabeza, cuello, hombros y, si trae, la ropa"""
    def __init__(s, V, F, c, k, ez, oreja=None, extra=(), paso=.0017, semilla=1, con_orejas=True):
        s.c, s.k, s.ez = np.asarray(c, float), k, ez; F = np.asarray(F); rg = np.random.default_rng(semilla); N = T.normales(V, F); s.V, s.F, s.N = V, F, N; s.oreja = np.zeros(len(V)) if oreja is None else oreja; ps, ns = [], []
        F0 = F if con_orejas or oreja is None else F[oreja[F].max(1) < .30]
        for X, G in [(V, F0)] + [(a, np.asarray(b)) for a, b in extra]:
            M = N if X is V else T.normales(X, G); ar = np.linalg.norm(np.cross(X[G[:, 1]] - X[G[:, 0]], X[G[:, 2]] - X[G[:, 0]]), axis=1)/2; n = int(ar.sum()/paso**2); i = rg.choice(len(G), n, p=ar/ar.sum()); b = rg.dirichlet((1, 1, 1), n); ps.append((X[G[i]]*b[..., None]).sum(1)); ns.append(uni((M[G[i]]*b[..., None]).sum(1)))
        s.n0 = len(ps[0]); s.p, s.n = np.vstack(ps), np.vstack(ns); s.arbol = cKDTree(s.p); s.arbol0 = cKDTree(ps[0]) if extra else s.arbol; q = s.loc(V); a = np.degrees(np.abs(np.arctan2(q[:, 0], -q[:, 1]))); m = s.oreja > .6; s.az_oreja = float((a[m].min() + a[m].max())/2) if m.any() else 92.
    def cerca(s, P, sola=False):
        """normal de la superficie más cercana y distancia con signo; sola = nada más la cabeza, sin ropa ni hombros"""
        d, i = (s.arbol0 if sola else s.arbol).query(P, k=4, workers=2); w = 1/np.maximum(d, 2e-4)[..., None]**2; w /= w.sum(1, keepdims=True); n = uni((s.n[i]*w).sum(1)); q = (s.p[i]*w).sum(1); return n, ((P - q)*n).sum(1)
    piso = .085                                                            # lo más abajo donde puede nacer cabello (la barba lo baja)
    def loc(s, P): return (P - s.c)/s.k
    def az(s, q):
        """ángulo alrededor, acomodado para que la oreja siempre quede en 92° (así las líneas del corte sirven en cualquier cabeza)"""
        a = np.arctan2(q[..., 0], -q[..., 1]); return np.sign(a)*np.radians(np.interp(np.degrees(np.abs(a)), [0, s.az_oreja, 180], [0, 92, 180]))
    def al(s, P): return (P[..., 2] - s.ez)/s.k
    def raices(s, n, zona, rg, borde=1.):
        """n raíces bien repartidas dentro de la zona (densidad 0..1)"""
        ar = np.linalg.norm(np.cross(s.V[s.F[:, 1]] - s.V[s.F[:, 0]], s.V[s.F[:, 2]] - s.V[s.F[:, 0]]), axis=1); f = (s.oreja[s.F].max(1) < .4) & (s.V[s.F][:, :, 2].mean(1) > s.ez - s.piso*s.k); ar = ar*f; M = max(4000, n*14); i = rg.choice(len(s.F), M, p=ar/ar.sum()); b = rg.dirichlet((1, 1, 1), M); P = (s.V[s.F[i]]*b[..., None]).sum(1); N = uni((s.N[s.F[i]]*b[..., None]).sum(1)); q = s.loc(P); w = np.clip(zona(s.az(q), s.al(P), q), 0, 1); m = w > .02; P, N, w = P[m], N[m], w[m]
        if len(P) <= n: return P, N
        e = [int(rg.integers(len(P)))]; d = np.linalg.norm(P - P[e[0]], axis=1); g = w**.5
        for _ in range(n - 1): j = int((d*g).argmax()); e.append(j); d = np.minimum(d, np.linalg.norm(P - P[j], axis=1))
        return P[e], N[e]


# =========================================================================== hacia dónde se peina (campos que se combinan)
def remolino(centro=(.008, .058, .082), giro=.7):
    """sale de la coronilla en espiral"""
    c = np.array(centro)
    def f(q, n, az, al): v = q - c; v = uni(v - n*pto(v, n)); return uni(v + np.cross(n, v)*giro)
    return f
def rumbo(x, y, z):
    v = np.array([x, y, z], float); return lambda q, n, az, al: np.broadcast_to(v, q.shape)
def de_raya(x0=0., cae=1.2, atras=.25, abre=1.):
    """se abre a los dos lados de una raya de adelante hacia atrás"""
    def f(q, n, az, al): l = np.tanh((q[:, 0] - x0)/.004); return np.stack([l*abre, np.full(len(q), atras), -cae*s01(np.abs(q[:, 0] - x0), .02, .075)], 1)
    return f
def combina(a, b, peso): return lambda q, n, az, al: mezcla(uni(a(q, n, az, al)), uni(b(q, n, az, al)), peso(q, az, al))


class Capa:
    n, hijos = 60, 1                       # mechones y gajos por mechón
    superficies = None                     # en Manto: qué superficies se cortan
    solido, grueso, lados = True, .24, 5   # macizo: sección abombada (grueso respecto al ancho) con tantos puntos a lo ancho
    corte = None                           # corte recto propio de esta capa (altura desde los ojos)
    libre = False                          # True: puede pasar de la línea del corte (flecos y mechones sueltos)
    fijas = None                           # raíces ya escogidas: (puntos, normales, dirección)
    arranca = 0.                           # a qué altura nace: 0 = en la piel, 1 = ya arriba, encima del casco
    teja, roma, puntos = None, False, 5    # teja = (separación de lado, separación a lo largo): acomoda las raíces en hileras; roma = punta cortada recta
    panza = (.70, 1., 1., .95, .75, .35)   # cómo cambia el grueso de la raíz a la punta
    zona = None                            # (az, al, q) -> 0..1; si no se dice, toda la zona con cabello
    largo, parejo = .06, .12               # largo del mechón y cuánto varía
    ancho, forma = .016, (.62, .95, 1., .86, .55, .0)
    radio, cierra = .0065, .70             # qué tan gordo es el mechón y cuánto se juntan sus tiras en la punta
    peina = staticmethod(rumbo(0, -1, 0))
    alto = .010                            # a qué altura del cuero cabelludo corre: número o función (q, az, al, f)
    sale = .32                             # en qué parte del largo llega a su altura
    nace = .7                              # 0 = nace acostado, 3 = nace parado
    sigue = .42                            # qué tan rápido obedece al peine
    gravedad, cae, abre = 0., None, .10    # cae = altura (desde los ojos) donde deja la cabeza y cuelga; abre = qué tanto se separa al caer
    cuelga = None                          # hacia dónde cae cada mechón: función (q de la raíz, ángulo, altura) -> vector
    voltea = 0.                            # la punta se voltea hacia afuera (+) o hacia adentro (-)
    pega = .0025                           # separación mínima
    onda = None                            # (amplitud, largo de onda, desorden 0..1)
    rizo = None                            # (radio, largo de vuelta)
    tuerce = 0.                            # curvatura propia de cada mechón (1/m)
    despeina = .03
    punta = 0.                             # levanta (+) o mete (-) la punta
    loseta, techo, tramos, pasos = "liso", 0., 7, 18
    parte_loseta = 1.
    ladea = .10                            # giro al azar de cada tira sobre sí misma
    claro = 1.
    recorta = None                         # corta el mechón al llegar a la línea del corte (margen en m)
    filo = None                            # desde qué parte del largo la punta va aparte, con pico (None = se funde con la masa)
    origen = None                          # nudo de una coleta: dict(p, hacia, cono, r)
    def __init__(s, **kw):
        for a, b in kw.items():
            if not hasattr(type(s), a): raise AttributeError(a)
            setattr(s, a, b)

    def _v(s, x, *a): return np.asarray(x(*a), float) if callable(x) else x
    def crece(s, cr, pe, rg):
        """-> tiras X (m, tramos+1, 3), normales hacia afuera O, ancho por punto, mechón al que pertenece"""
        k = cr.k; z = s.zona or (lambda az, al, q: np.ones(len(az))); dentro = lambda az, al, q: z(az, al, q)*pe.dentro(az, al)
        if s.origen: o = s.origen; m = s.n; ha = uni(np.array(o["hacia"], float)); v = uni(rg.normal(0, 1, (m, 3))); v = uni(v - ha*pto(v, ha)*.7); P = cr.c + k*(np.array(o["p"]) + v*o.get("r", .010)*rg.uniform(.35, 1, (m, 1))**.5); N = uni(v*o.get("cono", .5) + ha)
        elif s.fijas is not None: fj = s.fijas(cr) if callable(s.fijas) else s.fijas; P, N = fj[:2]; m = len(P)
        elif s.teja: import mechones as ME; P, N = ME.semillas(cr, dentro, s.peina, s.ancho, s.largo, rg, *s.teja, tope=s.n); m = len(P)
        else: P, N = cr.raices(s.n, dentro, rg); m = len(P)
        fj = fj if s.fijas is not None and not s.origen else ()
        if not m: return np.zeros((0, s.pasos + 1, 3)), np.zeros((0, s.pasos + 1, 3)), np.zeros(0), np.zeros(0, int)
        q0 = cr.loc(P); a0, h0 = cr.az(q0), cr.al(P); lg = s._v(s.largo, q0, a0, h0)*np.ones(m)*(1 + s.parejo*rg.uniform(-1, 1, m))*k*pe.largo; vol = pe.volumen*k; S = s.pasos; h = (lg/S)[:, None]; id_ = rg.uniform(0, 1, m); cu = rg.normal(0, 1, m)*s.tuerce
        cu_ = np.asarray(s.cuelga(q0, a0, h0), float) if s.cuelga else None
        def peine(q, n, az, al, f): t = uni(np.asarray(s.peina(q, n, az, al), float)); return uni(t - n*pto(t, n))
        n = N; t = (peine(q0, n, a0, h0, 0) if len(fj) < 3 else uni(fj[2] - n*pto(fj[2], n))) if not s.origen else N; di = uni(n*s.nace + t + rg.normal(0, s.despeina, (m, 3))) if not s.origen else N.copy(); X = [P - n*.0012*k]; O = [n]; p = P.copy()
        if s.arranca: p = P + n*(np.ones(m)*s._v(s.alto, q0, a0, h0, 0.)*vol*s.arranca)[:, None]; X = [p.copy()]
        for i in range(1, S + 1):
            f = i/S; q = cr.loc(p); az, al = cr.az(q), cr.al(p); n, d = cr.cerca(p); t = peine(q, n, az, al, f)
            if len(fj) > 2: g0 = fj[2]; g0 = uni(g0 - n*pto(g0, n)); t = uni(mezcla(g0, t, np.full(m, s01(f, .20, .55))))      # el relleno arranca derecho hacia el hueco
            D = s._v(s.alto, q, az, al, f)*vol*(s01(f, 0, s.sale) if not s.arranca else s.arranca + (1 - s.arranca)*s01(f, 0, s.sale))*(.80 + .4*id_ if not s.teja else .92 + .16*id_) + s.punta*k*s01(f, .55, 1); v = uni(t + n*np.clip((D - d)/(h[:, 0]*1.7), -.95, .95)[:, None]*.95)
            if s.cae is not None: w = s01(s.cae + .02*(id_ - .5) - al, 0, .040); ra = uni(q*np.array([1., 1., 0])); g_ = (cu_ if cu_ is not None else ra*s.abre + np.array([0, 0, -1.])) + ra*(s.voltea*s01(f, .62, 1)*(.6 + .8*id_))[:, None]; v = uni(mezcla(v, g_, w))
            if s.gravedad: v = v + np.array([0, 0, -1.])*s.gravedad*f
            di = uni(di*(1 - s.sigue) + uni(v)*s.sigue + rg.normal(0, s.despeina*.35, (m, 3)))
            if s.tuerce: di = gira(di, n, cu*h[:, 0]*s01(f, .15, .5))
            p = p + di*h; n, d = cr.cerca(p); mn = s.pega*k*min(1, f*4)*(.6 + .8*id_); e = np.maximum(mn - d, 0)[:, None]; p = p + n*e; di = uni(np.where(e > 0, di - n*np.minimum(pto(di, n), 0)*.9, di)); X.append(p.copy()); O.append(n)
        X, O = np.stack(X, 1), np.stack(O, 1); f = np.linspace(0, 1, S + 1); ra = uni(X - (cr.c + np.array([0, .01, 0])*k)); ra[..., 2] *= s01(X[..., 2], cr.ez - .09*k, cr.ez + .03*k); O = uni(O*.55 + ra*.75); Tg = uni(np.gradient(X, axis=1)); O = uni(O - Tg*pto(O, Tg)); L = np.cross(Tg, O)
        fa = 2*np.pi*(ondita(q0, .075, 7)*.5 + rg.uniform(-.5, .5, m)*(s.onda[2] if s.onda else 1)); ln = (f[None]*lg[:, None])
        if s.onda and len(s.onda) > 3: fa = np.full(m, s.onda[3]) + (fa*s.onda[2])
        if s.onda: A, la = s.onda[0]*k, s.onda[1]*k; fO = s.onda[4] if len(s.onda) > 4 else .55; am = A*(s01(f, .12, .55)[None] if s.cae is None or s.origen else s01(.066 - cr.al(X), 0, .085)*s01(f, .10, .35)[None])*(.75 + .5*rg.random((m, 1))); th = 2*np.pi*ln/la + fa[:, None]; X = X + L*(am*np.sin(th))[..., None] + O*(am*fO*(np.cos(th*1.0 + .8) + .6))[..., None]
        if s.rizo: R, la = s.rizo[0]*k, s.rizo[1]*k; am = R*s01(ln, 0, .02*k)*(.7 + .6*rg.random((m, 1))); se = rg.choice([-1, 1], m)[:, None]; th = se*2*np.pi*ln/la*(.85 + .3*rg.random((m, 1))) + rg.uniform(0, 6.28, (m, 1)); X = X + L*(am*np.sin(th))[..., None] + O*(am*(np.cos(th) + .8))[..., None]; O = uni(O*np.cos(th)[..., None]*1.2 + L*np.sin(th)[..., None] + O*.35)
        Tg = uni(np.gradient(X, axis=1)); O = uni(O - Tg*pto(O, Tg)); L = np.cross(Tg, O); H = s.hijos; R = s.radio*k; XX, OO, WW, ID = [], [], [], []
        per = (1 - s.cierra*s01(f, .15, .95))
        for j in range(H):
            an = 2*np.pi*(j/H) + rg.uniform(-.5, .5, m) + (.5*np.pi if H == 2 else 0); r = R*(rg.uniform(.45, 1., m) if H > 1 else np.zeros(m)); de = 1 - .22*rg.random(m)*(j > 0); x = X
            if H > 1:
                g = np.linspace(0, S, S + 1)[None]*de[:, None]; i0 = np.minimum(g.astype(int), S - 1); w = (g - i0)[..., None]; J = np.arange(m)[:, None]; toma = lambda Z: Z[J, i0]*(1 - w) + Z[J, i0 + 1]*w; x, o_, l_ = toma(X), uni(toma(O)), uni(toma(L)); ca, sa = np.cos(an)[:, None], np.sin(an)[:, None]; pl = s01(f, 0, .30)[None]; tg0 = np.cross(o_, l_); suelo = l_*ca[..., None] + tg0*sa[..., None]; aire = l_*ca[..., None] + o_*(sa*.75 + .15)[..., None]; x = x + mezcla(suelo, aire, np.broadcast_to(pl, x.shape[:2]))*(r[:, None]*per[None])[..., None]; o = uni(o_*.95 + l_*ca[..., None]*.75)
            else: o = O
            if s.ladea: tt = uni(np.gradient(x, axis=1)); o = gira(uni(o - tt*pto(o, tt)), tt, np.broadcast_to((rg.normal(0, s.ladea, m))[:, None], x.shape[:2]))
            XX.append(x); OO.append(o); WW.append(s._v(s.ancho, q0, a0, h0)*k*(rg.uniform(.88, 1.14, m) if s.teja else rg.uniform(.78, 1.22, m))); ID.append(np.arange(m))
        return np.concatenate(XX), np.concatenate(OO), np.concatenate(WW), np.concatenate(ID)

    def guias(s, cr, pe, rg):
        """las curvas con su ancho y grosor, para esculpirlas en una sola pieza"""
        X, O, W, ID = s.crece(cr, pe, rg); m, S = len(X), X.shape[1] - 1; f = np.linspace(0, 1, S + 1); Tg = uni(np.gradient(X, axis=1)); O = uni(O - Tg*pto(O, Tg)); L = np.cross(Tg, O); fo = np.interp(f, np.linspace(0, 1, len(s.forma)), s.forma); a = W[:, None]*fo[None]*.5; b = np.maximum(a*s.grueso*2, np.minimum(a, .0011*cr.k))
        if s.recorta is not None:                                             # corte de peluquero: nada pasa de la línea (se mide en la orilla del mechón, no en su centro)
            r = 9.
            for y in (-.8, 0, .8): Y = (X + L*(a*y)[..., None]).reshape(-1, 3); q = cr.loc(Y); r = np.minimum(r, (cr.al(Y) - pe.borde(cr.az(q)) - s.recorta).reshape(m, S + 1))
            r = np.minimum.accumulate(np.where(np.arange(S + 1)[None] < 2, 1., r), 1); t = s01(r, -.0045, .0025); a, b = a*t, b*(.3 + .7*t)*(t > .02)
        if s.cae is not None: q = cr.loc(X); r = np.where((np.abs(q[..., 0]) > .112) & (cr.al(X) < -.105), -1., 1.); t = np.minimum.accumulate(r, 1) > 0; a, b = a*t, b*t      # nada se queda acostado en el brazo
        if pe.tope is not None: t = s01(cr.al(X) - (pe.tope(cr.az(cr.loc(X))) if callable(pe.tope) else pe.tope), -.0015, .0015); a, b = a*(t > .02), b*(t > .02)      # corte recto
        g = dict(X=X, L=L, O=O, a=a, b=b, claro=s.claro)
        if s.filo is not None: g.update(a0=a.copy(), b0=b.copy(), punta_desde=s.filo); c = 1 - s01(f, s.filo, min(1., s.filo + .30)); g["a"], g["b"] = a*c[None], b*c[None]
        return g

    def tiras(s, cr, pe, rg):
        X, O, W, ID = s.crece(cr, pe, rg); m, S = len(X), X.shape[1] - 1; g = np.linspace(0, S, s.tramos + 1); i0 = np.minimum(g.astype(int), S - 1); w = (g - i0)[None, :, None]; X = X[:, i0]*(1 - w) + X[:, i0 + 1]*w; O = O[:, i0]*(1 - w) + O[:, i0 + 1]*w; Tg = uni(np.gradient(X, axis=1)); O = uni(O - Tg*pto(O, Tg)); L = np.cross(Tg, O); f = np.linspace(0, 1, s.tramos + 1); an = W[:, None]*np.interp(f, np.linspace(0, 1, len(s.forma)), s.forma)[None]
        if s.solido: th = np.radians(np.linspace(-78, 78, s.lados)); c0, s0 = np.cos(th[0]), np.sin(th[-1]); lados = [(np.sin(t)/s0*.5, (np.cos(t) - c0)/(1 - c0)*s.grueso - s.grueso*.60, i/(s.lados - 1)) for i, t in enumerate(th)]; nor = [(np.sin(t)/.5, np.cos(t)/s.grueso) for t in th]
        else: lados = [(-.5, 0., 0.), (0., s.techo, .5), (.5, 0., 1.)] if s.techo else [(-.5, 0., 0.), (.5, 0., 1.)]; nor = [(a*(.95 if s.techo else .6), 1.) for a, _, _ in lados]
        c = len(lados); V = np.stack([X + L*(an*a)[..., None] + O*(an*b)[..., None] for a, b, _ in lados], 2); Nr = np.stack([uni(O*b + L*a) for a, b in nor], 2); los = HB.LOSETAS[s.loseta]; e = rg.integers(0, len(los), m); es = rg.random(m) < .5; B = np.array(los, float)[e]; u = np.array([x for *_, x in lados])[None]; u = np.where(es[:, None], 1 - u, u)*.96 + .02; U = np.stack(np.broadcast_arrays((B[:, 0, None, None] + u[:, None]*B[:, 2, None, None])/HB.LADO, 1 - (B[:, 1, None, None] + (f*s.parte_loseta*.992 + .004)[None, :, None]*B[:, 3, None, None])/HB.LADO), -1)
        a = np.arange(m)[:, None, None]*(s.tramos + 1)*c; r = np.arange(s.tramos)[None, :, None]*c; b = np.arange(c - 1)[None, None]; i = a + r + b; Fc = np.stack([np.stack([i, i + 1, i + c + 1], -1), np.stack([i, i + c + 1, i + c], -1)], -2).reshape(-1, 3)
        return dict(V=V.reshape(-1, 3), N=Nr.reshape(-1, 3), T=np.broadcast_to(Tg[:, :, None], V.shape).reshape(-1, 3), U=U.reshape(-1, 2), F=Fc, f=np.broadcast_to(f[None, :, None], V.shape[:3]).ravel(), m=np.broadcast_to(ID[:, None, None], V.shape[:3]).ravel(), claro=np.full(V.shape[0]*V.shape[1]*c, s.claro)*(np.broadcast_to(np.array([1 - .30*abs(2*x - 1)**2.5 for *_, x in lados])[None, None], V.shape[:3]).ravel() if s.solido else 1))


# =========================================================================== líneas de nacimiento (grados, mm desde los ojos)
LINEAS = {"natural_h": ([0, 22, 38, 46, 54, 64, 71, 75, 86, 90, 96, 107, 114, 130, 155, 180], [61, 59, 56, 47, 40, 33, 22, -6, -9, 5, 11, 9, -6, -24, -42, -50]),
          "cuadrada": ([0, 20, 36, 41, 44, 48, 55, 62, 67, 69, 71, 86, 90, 96, 107, 114, 130, 155, 180], [60, 60, 59.5, 58, 50, 41, 35, 32, 29, 10, -10, -11, 5, 11, 9, -6, -24, -40, -47]),
          "natural_m": ([0, 10, 20, 29, 37, 45, 53, 60, 66, 72, 78, 85, 90, 96, 107, 114, 130, 155, 180], [63, 62.5, 60.5, 57, 51.5, 44.5, 36, 26, 12, -4, -12, -8, 5, 11, 9, -6, -26, -44, -53])}      # de mujer: la frente es un arco, no una caja
# degradados: entre «cero» (piel) y «lleno» el cabello recortado va apareciendo. Grados, y mm desde los ojos
LINEAS["recogida_m"] = ([0, 10, 24, 34, 43, 51, 58, 64, 70, 76, 83, 88.5, 96, 107, 114, 130, 155, 180], [60, 61, 63, 61, 54, 43, 31, 15, -3, -13, -11, 5, 12, 11, -4, -24, -42, -51])
_g = [0, 45, 68, 82, 98, 112, 130, 150, 180]
DEGRADADOS = {"bajo": dict(cero=(_g, [-60, -60, -8, 0, 5, -8, -25, -40, -46]), lleno=(_g, [-50, -50, 14, 24, 28, 14, -4, -18, -24])),
              "medio": dict(cero=(_g, [-60, -60, -4, 6, 12, 4, -12, -26, -32]), lleno=(_g, [-50, -40, 34, 46, 50, 42, 26, 10, 4])),
              "alto": dict(cero=(_g, [-60, -60, 8, 18, 24, 18, 4, -10, -16]), lleno=(_g, [-50, -20, 46, 58, 62, 58, 44, 30, 24])),
              "piel_alto": dict(cero=(_g, [-60, -60, 14, 26, 32, 28, 14, 0, -6]), lleno=(_g, [-50, 10, 48, 60, 64, 60, 48, 36, 30]))}

class Peinado:
    nombre = "Peinado"
    color, punta, corte_color = (.17, .145, .138), None, (.35, .75)       # sRGB del cabello iluminado (raíz y punta)
    contraste, brillo, tupido, canas = 1., 1., 1.35, 0.
    linea = "natural_h"
    largo, volumen, densidad = 1., 1., 1.                                 # perillas
    semilla = 5
    sombra = .92                                                           # cuánto se pinta el cuero cabelludo debajo
    degradado = None                                                       # "bajo", "medio", "alto", "piel_alto" o dict(cero=(grados, mm), lleno=(grados, mm))
    raya = None                                                            # línea rasurada: dict(x, y, ancho)
    raya_desde = -.20                                                      # la raya de peine se ve de aquí hacia atrás (y de la cabeza)
    tope = None                                                            # corte recto a esa altura (desde los ojos)
    piel = (.74, .57, .47)                                                 # color de la piel que se asoma en la raya
    x_raya = None                                                          # raya de peine: dónde cruza (+ = su izquierda)
    def __init__(s, **kw):
        for a, b in kw.items(): setattr(s, a, b)
    def nace(s, az): g, h = LINEAS[s.linea] if isinstance(s.linea, str) else s.linea; return np.interp(np.degrees(np.abs(az)), g, h)*.001
    def dentro(s, az, al): return s01(al - s.nace(az), -.001, .0035)
    def capas(s): return []
    # ---- 0..1 qué tanto cabello hay en un punto de la piel (para pintarlo)
    def cuero(s, az, al, ruido=0., q=None):
        a = s01(al - s.nace(az) + ruido*.0018, -.0012, .0022)
        if s.suave: a = s01(al - s.nace(az) + ruido*.0030, -.0078, .0046)**1.25          # pelusa: se va perdiendo poco a poco, sin dientes
        if s.x_raya is not None and q is not None: a = a*(1 - .45*np.exp(-((q[:, 0] - s.x_raya + ruido*.0005)/.0010)**2)*(1 - s01(q[:, 1], .035, .050)))
        if s.degradado: D = DEGRADADOS[s.degradado] if isinstance(s.degradado, str) else s.degradado; g = np.degrees(np.abs(az)); c, l = (np.interp(g, *D[x])*.001 for x in ("cero", "lleno")); a = a*np.clip((al - c)/np.maximum(l - c, .002), 0, 1)**D.get("curva", 1.15)
        return a

    tapa = .0045                                                           # donde el volumen pasa de esto no se deja ver el casco
    casco_tono, hebra = .55, .34                                           # qué tan oscuro es el casco de abajo; cuánto se nota la hebra (0 = liso)
    def dentro_casco(s, az, al, q): return s01(al - s.borde(az), -.0015, .0015)
    recorte_casco = True                                                   # la orilla del casco se corta justo en la línea del cabello
    def libre_casco(s, az, al, q): return np.ones(len(q))                  # 0 donde el casco no debe estar (línea rasurada)
    al_frente, por_hilera, panza_corta, hileras = False, 34, 1.5, ((.0, .62), (.32, 1.0))     # franjas de pelo corto (manto.Franja): al frente (barba) o alrededor de la nuca
    pasto = False                                                          # cabello rapado: el casco lleva grano fino y mate
    periodo_casco, detalle_casco, chino, rizo = 0., .40, False, (15, 9.5, 52)                    # cómo se extiende el casco en la textura y con cuánto detalle; chino = rizos que giran
    def mapa_casco(s, q): r = np.linalg.norm(q, axis=1); t = np.arccos(np.clip(q[:, 2]/np.maximum(r, 1e-6), -1, 1)); a = np.arctan2(q[:, 0], -q[:, 1]); return np.stack([np.sin(a), -np.cos(a)], 1)*(t*.095)[:, None]
    def fase_casco(s, q): return None                                      # en los recogidos: ángulo alrededor del nudo, en milímetros, para rayar el casco hacia él
    def peine_casco(s, q, n, az, al): return s.capas()[0].peina(q, n, az, al)
    raiz = .62                                                             # qué tan oscura es la raíz (1 = igual que lo demás)
    suave = False                                                          # orilla difuminada (cabello estirado hacia atrás)
    casco = .006                                                           # grosor del volumen base (número o función de q, az, al); 0 = sin casco
    def zona_casco(s, az, al): return s.dentro(az, al - .002)
    def hace_casco(s, cr):
        """la piel cabelluda levantada: cierra el volumen debajo de los mechones"""
        V, F = cr.V, cr.F; f = (cr.oreja[F].max(1) < .5) & (V[F][:, :, 2].mean(1) > cr.ez - .07*cr.k); F = F[f]
        for _ in range(1): E = np.sort(np.concatenate([F[:, [0, 1]], F[:, [1, 2]], F[:, [2, 0]]]), 1); u, i = np.unique(E, axis=0, return_inverse=True); m = len(F); a, b, c = i[:m] + len(V), i[m:2*m] + len(V), i[2*m:] + len(V); V = np.vstack([V, (V[u[:, 0]] + V[u[:, 1]])/2]); F = np.vstack([np.stack([F[:, 0], a, c], 1), np.stack([a, F[:, 1], b], 1), np.stack([c, b, F[:, 2]], 1), np.stack([a, b, c], 1)])
        q = cr.loc(V); az, al = cr.az(q), cr.al(V); w = s.zona_casco(az, al, q) if s.raya else s.zona_casco(az, al); F = F[(w[F] > .3).all(1)]; us = np.unique(F); inv = np.zeros(len(V), int); inv[us] = np.arange(len(us)); V, F = V[us], inv[F]; q, az, al = q[us], az[us], al[us]; n, _ = cr.cerca(V); bo = s.dentro(az, al - .012)*.85 + .15; g = (s.casco(q, az, al) if callable(s.casco) else s.casco)*bo*s.volumen*cr.k; X = V + n*g[:, None]; x, y, w_, h_ = HB.LOSETAS["liso"][0]
        U = np.stack([(x + (.1 + .8*(np.abs(q[:, 0])*9 % 1))*w_)/HB.LADO, 1 - (y + (.3 + .3*(np.abs(q[:, 1])*5 % 1))*h_)/HB.LADO], 1); return dict(V=X, N=n, T=uni(np.cross(n, np.array([1., 0, 0]))), U=U, F=F, f=np.full(len(V), .5), m=np.zeros(len(V), int) - 1, claro=np.full(len(V), .42))
    def malla(s, cr, W=None):
        """todo el cabello en una malla: V, F, uv por esquina, normales, tono por vértice"""
        rg = np.random.default_rng(s.semilla); P, k = [], 0
        if s.casco: t = s.hace_casco(cr); k = len(t["V"]); P.append(t)
        for c in s.capas():
            if s.densidad != 1: c.n = max(1, int(c.n*s.densidad))
            t = c.tiras(cr, s, rg); t["F"] = t["F"] + k; k += len(t["V"]); t["m"] = t["m"] + 1000*len(P); P.append(t)
        d = {a: np.concatenate([p[a] for p in P]) for a in P[0]}; d.update(s.ilumina(cr, d)); return d

    con_masa, bultos, orejas, con_ropa = True, .07, True, True             # orejas: ¿el cabello las rodea (True) o las tapa?; con_ropa: ¿se apoya en la ropa?
    def borde(s, az): return s.nace(az)                                     # hasta dónde baja el volumen base
    def grosor(s, q, az, al): return np.full(len(q), .008)                  # espesor del volumen base
    def ilumina(s, cr, d):
        """normales redondeadas (cráneo + mechón) y tono por vértice: hondura, brillo según hacia dónde va la hebra, y variación"""
        V, k = d["V"], cr.k; ej = cr.c + np.array([0, .012, 0])*k; ra = V - ej; ra[:, 2] *= s01(V[:, 2], cr.ez - .06*k, cr.ez + .04*k); ra = uni(ra); N = d["N"]*np.sign(pto(d["N"], ra) + 1e-6); n = uni(ra*.35 + uni(N)*.80)
        ar = cKDTree(V); D, I = ar.query(V, k=48, distance_upper_bound=.020*k, workers=2); ok = np.isfinite(D); I = np.where(ok, I, 0); e = V[I] - V[:, None]; af = (e*ra[:, None]).sum(-1); la = np.linalg.norm(e - af[..., None]*ra[:, None], axis=-1); w = ok*np.exp(-(la/(.008*k))**2); tapa = (w*s01(af, .0012*k, .007*k)).sum(1)/np.maximum(w.sum(1), 1e-6); nc, dc = cr.cerca(V); hondo = 1 - .72*s01(tapa, .10, .75)
        ar_ = np.array([0, 0, 1.]); ho = uni(ra*np.array([1, 1, 0]) + 1e-6); Tg = d["T"]; Nm = uni(uni(N)*.8 + ra*.35); sL = np.sqrt(np.clip(1 - (Tg @ uni(ar_ + np.array([0, -.35, 0])))**2, 0, 1)); dif = np.clip(.55 + .45*(Nm[:, 2]*.8 + (Nm*ho).sum(1)*.4), 0, 1); H1 = uni(ar_*.85 + ho*.75); sH = np.sqrt(np.clip(1 - (Tg*H1).sum(1)**2, 0, 1))**64*np.clip((Nm*H1).sum(1), 0, 1)**4; gr = .55 + .9*np.clip(ondita(cr.loc(V), .016, 21)*.5 + .5, 0, 1); rg = np.random.default_rng(s.semilla + 1); u = np.unique(d["m"]); va = rg.normal(0, .8, len(u)); q = va[np.searchsorted(u, d["m"])]; cl = s.claridad()
        t = (.34 + .10*cl + .36*sL*dif + (.60 - .20*cl)*s.brillo*sH*gr)*(hondo**(.80 - .20*cl))*(1 + .13*q)*(.50 + .15*cl + (.50 - .15*cl)*s01(d["f"], 0, .28))*d["claro"]; return dict(N=n, C=np.clip(t, .03, 1.))
    def claridad(s): return float(s01(HB.lin(s.color).max(), .02, .16))      # 0 = negro, 1 = claro
    def metal(s): cl = s.claridad(); return (.75 - .40*cl)*(1 - .93*s01(cl, .75, 1.))                              # al negro se le quita el velo gris del reflejo

    def textura(s): return HB.tine(s.color, s.punta, s.corte_color, s.contraste, s.brillo, s.tupido, s.canas)


# =========================================================================== archivo .glb suelto (para revisar un peinado sin armar a la persona)
def escribe_glb(ruta, d, color, normal, corte=.35, aspero=.52, metal=.75):
    """malla de cabello sola; Y arriba, como en la página"""
    y = lambda v: np.stack([v[:, 0], v[:, 2], -v[:, 1]], 1).astype(np.float32); png = lambda I: cv2.imencode(".png", (np.clip(I[..., [2, 1, 0, 3]] if I.shape[2] == 4 else I[..., ::-1], 0, 1)*255 + .5).astype(np.uint8))[1].tobytes(); U = d["U"].astype(np.float32).copy(); U[:, 1] = 1 - U[:, 1]; C = np.repeat(np.clip(d["C"], 0, 1)[:, None], 3, 1).astype(np.float32); B = [y(d["V"]).tobytes(), y(d["N"]).tobytes(), U.tobytes(), C.tobytes(), d["F"].astype(np.uint32).tobytes(), png(color), png(normal)]; bv, o, bl = [], 0, b""
    for b in B: bv.append(dict(buffer=0, byteOffset=o, byteLength=len(b))); b += b"\0"*(-len(b) % 4); bl += b; o += len(b)
    n = len(d["V"]); P = y(d["V"]); acc = [dict(bufferView=0, componentType=5126, count=n, type="VEC3", min=P.min(0).tolist(), max=P.max(0).tolist()), dict(bufferView=1, componentType=5126, count=n, type="VEC3"), dict(bufferView=2, componentType=5126, count=n, type="VEC2"), dict(bufferView=3, componentType=5126, count=n, type="VEC3"), dict(bufferView=4, componentType=5125, count=len(d["F"])*3, type="SCALAR")]
    j = dict(asset=dict(version="2.0"), scene=0, scenes=[dict(nodes=[0])], nodes=[dict(mesh=0, name="cabello")], meshes=[dict(primitives=[dict(attributes=dict(POSITION=0, NORMAL=1, TEXCOORD_0=2, COLOR_0=3), indices=4, material=0)])], accessors=acc, bufferViews=bv, buffers=[dict(byteLength=len(bl))], images=[dict(bufferView=5, mimeType="image/png"), dict(bufferView=6, mimeType="image/png")], textures=[dict(source=0), dict(source=1)], materials=[dict(name="cabello", doubleSided=True, alphaMode="MASK", alphaCutoff=corte, pbrMetallicRoughness=dict(baseColorTexture=dict(index=0), metallicFactor=metal, roughnessFactor=aspero), normalTexture=dict(index=1))]); J = json.dumps(j).encode(); J += b" "*(-len(J) % 4); open(ruta, "wb").write(struct.pack("<III", 0x46546C67, 2, 12 + 8 + len(J) + 8 + len(bl)) + struct.pack("<II", len(J), 0x4E4F534A) + J + struct.pack("<II", len(bl), 0x004E4942) + bl)
