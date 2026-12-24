"""Cómo se pinta cada material. Cada pintor recibe el lienzo, la parte y sus texeles, y regresa color, aspereza, metal y relieve (mm).
La piel, la tela y los objetos usan la posición en 3D, por eso no se notan los cortes de la textura."""
import math
import numpy as np
from scipy.spatial import cKDTree
import tela as T
from pintura import lin, paso, mez, fbm, celdas, venas, ruido

RADIO = 0.5
def _n(v): return v/np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-9)
def fino(L): return max(.0009, 1.15e-3/max(L.pxmm, .3))         # el detalle más chico que cabe en la textura
def raya(d, ancho): return 1 - paso(np.abs(d), ancho*.45, ancho*1.05)       # línea de ese ancho (m)
def frente_b(N): return paso(-N[:, 1] + .75, -.05, .35)
def puntadas(s, d, paso_=.0042, ancho=.0011): return raya(d, ancho)*(np.abs((s/paso_) % 1 - .5) < .33)

# =========================================================================== mugre y sangre (sirven para todo)
SANGRE, SECA, LODO = lin((.350, .008, .010)), lin((.215, .020, .018)), lin((.30, .235, .165))
def sangre_en(V, cen, r, semilla=0, escurre=.6):
    """mancha de sangre alrededor de un punto, con salpicaduras y escurrimientos hacia abajo"""
    q = V - np.asarray(cen, np.float32); d = np.linalg.norm(q, axis=1)/r; n = fbm(V, r*.55, 4, semilla + 3); a = paso(1.0 - d + (n - .5)*1.15, 0, .16); rg = np.random.default_rng(semilla)
    if escurre:
        x = q[:, 0]*.8 + q[:, 1]*.6 + (fbm(V, .02, 2, semilla) - .5)*.006
        for _ in range(5): x0, lg, w = rg.uniform(-.6, .6)*r, r*rg.uniform(.8, 2.2)*escurre, r*rg.uniform(.035, .07); b = q[:, 2] + .2*r; a = np.maximum(a, raya(x - x0, w)*paso(-b, 0, .01)*paso(lg + b, 0, .015)*(d < 3))
    g1, _ = celdas(V, r*.32, semilla + 9); a = np.maximum(a, (g1 < .17 + .10*n)*paso(2.1 - d, 0, .5)*(n > .42)); return np.clip(a, 0, 1)

def ensucia(d, p, X, V, N):
    """capas de arriba: polvo, lodo, sangre (de la parte y de toda la persona)"""
    s = p.get("sucio", 0.)
    if s: k = s*paso(fbm(V, .11, 4, 71), .42, .72); k2 = s*.55*paso(fbm(V, .018, 3, 72), .5, .75); z = s*paso(.55 - V[:, 2], 0, .5)*paso(fbm(V, .05, 3, 73), .35, .7); d["c"] = mez(d["c"], LODO*.8, np.clip(.55*k + .4*k2 + .5*z, 0, .8)); d["r"] = np.clip(d["r"] + .12*k, 0, 1)
    for i, (cen, r, f) in enumerate(p.get("sangre", ())): a = sangre_en(X if p.get("sangre_local") else V, cen, r, 100 + i*17)*f; seca = paso(fbm(V, .03, 2, 55 + i), .42, .72); a = np.clip(a*1.35, 0, 1); d["c"] = mez(d["c"], mez(SANGRE, SECA, seca), a); d["r"] = d["r"]*(1 - a) + (.76 + .16*seca)*a
    return d

# =========================================================================== la cara
class _Cara:
    """pinta la cara en capas suaves: color natural de la piel, párpados, labios, cejas y filo de las pestañas.
    Nada de contorno de maquillaje: los huesos los marca la forma y la luz, no la pintura."""
    def __init__(s, V, N, K, g, dib, inf, n1, n2):
        s.V, s.K, s.dib, s.inf, s.n1, s.n2 = V, K, dib, inf, n1, n2; s.M = {k: g(v) for k, v in K["mask"].items()}; s.eL, s.eR = K["ojos"]["l"], K["ojos"]["r"]; s.k = k = K["k"]/.985; s.x = np.abs(V[:, 0]); s.e = e = s.eL[0]; s.ra = s.eL[1]
        s.dx, s.dz = (s.x - abs(e[0]))/k, (V[:, 2] - e[2])/k; s.Ny = N[:, 1]; s.frente = paso(-N[:, 1], -.1, .35); s.fem = K["genero"] == "female"; s.D = np.minimum(np.linalg.norm(V - s.eL[0], axis=1), np.linalg.norm(V - s.eR[0], axis=1))/s.ra; s.pt = K["ptos"]
        # labios: curva de la boca, arco de cupido y orillas
        pt = s.pt; s.bo, s.co = pt["boca"], pt["comisura"]; s.xc = s.co[0] + .0004*k; s.X = np.clip(s.x/s.xc, 0, 1); s.zb = np.interp(s.x, *K["linea_boca"]); s.hs, s.hi = pt["labio_a"][2] - s.bo[2], s.bo[2] - pt["labio_b"][2]; s.U = (1 - s.X**2.5)*(1.0 + .10*np.exp(-((s.X - .27)/.15)**2) - .10*np.exp(-(s.X/.12)**2)); s.L = (1 - s.X**2.6)**.92
    def pinta(s, C, r, h, c0, oscura):
        for f in (s.rubor, s.parpados, s.nariz, s.labios, s.cejas, s.filo): C, r, h = f(C, r, h, c0, oscura)
        return C, r, h
    def rubor(s, C, r, h, c0, oscura):
        """sangre bajo la piel: mejilla, punta de la nariz y orejas, muy tenue y sin orillas"""
        M, inf, fr = s.M, s.inf, s.frente; w = s.dib.get("rubor", 1.)*(1 - .75*inf); nu = .75 + .5*s.n1; ch = np.exp(-(((s.dx - .006)/.024)**2 + ((s.dz + .032)/.019)**2))*fr*nu; C = mez(C, C*lin((1., .78, .74)), np.clip(w*((.42 if s.fem else .20)*s.dib.get("chapas", 1.)*ch + .26*M["punta"] + .08*M["nariz"] + .26*M["pabellon"]), 0, .8)); r = r - .06*M["punta"] - .03*M["nariz"]*fr
        oj = s.dib.get("ojera", .22) + 1.1*inf; return mez(C, C*(lin((.80, .68, .69)) if inf < .2 else lin((.55, .36, .40))), np.clip(oj*M["ojera"]*paso(.004 - s.dz, 0, .012), 0, .85)), r, h
    def parpados(s, C, r, h, c0, oscura):
        k, e, V, pt, inf, fem, D = s.k, s.e, s.V, s.pt, s.inf, s.fem, s.D; C = mez(C, C*lin((.86, .70, .66)), .38*(1 - paso(D, 1.0, 1.48)))
        ex, en, pa = pt["ojo_f"], pt["ojo_d"], pt["parpado_a"]; xm, hw = (ex[0] + en[0])/2, (ex[0] - en[0])/2; u = (s.x - xm)/hw; zc = en[2] + (ex[2] - en[2])*np.clip((u + 1)/2, -.2, 1.25); zp = zc + max(pa[2] - (en[2] + ex[2])/2, .002)*np.sqrt(np.clip(1 - u*u, 0, 1)); dm = (V[:, 2] - zp)/k; ce = s.frente*(V[:, 1] < e[1] + .004*k); an = 1 - paso(np.abs(u), .86, 1.22)
        pl = s.dib.get("pliegue", .0046 if fem else .0032); pli = np.exp(-((dm - pl*(1 - .35*np.clip(u, 0, 1)**2))/.00105)**2)*an*ce; mo = paso(dm, -.001, .001)*(1 - paso(dm, pl*.5, pl*1.3))*an*ce
        if inf < .5: C = mez(C, C*lin((.84, .62, .57)), s.dib.get("sombra_ojos", .22 if fem else .10)*mo); C = mez(C, C*lin((.64, .45, .40)), (.50 if fem else .42)*pli); h = h - .12*pli
        else: C = mez(C, C*lin((.52, .28, .32)), .55*inf*(1 - paso(D, 1.05, 1.95)))
        return C, r, h
    def nariz(s, C, r, h, c0, oscura):
        """sombra suave donde el ala de la nariz toca la mejilla, y el brillo del puente"""
        if s.inf > .5: return C, r, h
        k, pt = s.k, s.pt; al, su = pt["ala"], pt["subnasal"]; q = np.exp(-(((s.x - al[0] - .0006*k)/(.0022*k))**2 + ((s.V[:, 2] - al[2])/(.0050*k))**2))*s.frente; C = mez(C, C*lin((.74, .58, .53)), .34*q); na, pu = pt["nasion"][2], pt["punta"][2]; t = np.clip((s.V[:, 2] - pu)/max(na - pu, 1e-4), -.2, 1.2); b = paso(t, -.05, .15)*(1 - paso(t, .7, 1.05))*(s.V[:, 1] < s.e[1])*np.exp(-(s.x/(.0036*k))**2); return mez(C, C*1.07, .5*b), r - .05*b, h
    def labios(s, C, r, h, c0, oscura):
        V, k, fem, inf, su, xc = s.V, s.k, s.fem, s.inf, V_(s.V, s.zb), s.xc; m1, m2 = (.0007*k, .0014*k) if fem else (.0012*k, .0022*k); en = (s.x < xc*1.01)*(V[:, 1] < s.co[1] + .008*k)*paso(-s.Ny, -.6, -.3); s.lab = lab = np.where(su >= 0, 1 - paso(su - s.hs*s.U*1.0, -m1, m1), 1 - paso(-su - s.hi*s.L, -m2, m2*.8))*en*(1 - paso(s.x, xc*.93, xc*1.01)*.6)
        pide = s.dib.get("labios"); bl = c0*lin((.985, .735, .715) if fem else (.965, .80, .765)); bl = bl if pide is None else bl*.55 + lin(pide)*(1 - .35*max(oscura, 0))*.45; bl = bl*(1 - .5*inf) + lin((.40, .33, .36))*.5*inf
        gr = fbm(V, (.0011, .004, .009), 2, 8) - .5; C = mez(C, bl*(1 + .22*gr)[:, None], lab*(.88 if fem else .74)); r = r*(1 - lab) + .42*lab; h = h + lab*.12*gr
        li = np.exp(-((V[:, 2] - s.zb)/(.00075*k))**2)*(1 - paso(s.x, xc*.90, xc*1.03))*s.frente; C = mez(C, C*lin((.58, .38, .36)), np.clip(.70*li, 0, .9)); so = np.exp(-(((s.x)/(.014*k))**2 + ((V[:, 2] - (s.pt["surco"][2]*.6 + s.pt["labio_b"][2]*.4))/(.0032*k))**2))*s.frente*(1 - lab); C = mez(C, C*lin((.86, .74, .70)), .22*so)
        de = (s.x < xc*1.02)*(np.abs(V[:, 2] - s.zb) < .0075*k)*paso(V[:, 1] - np.interp(s.x, [0, xc], [s.bo[1], s.co[1]]), .0035*k, .0065*k)*(V[:, 1] < s.co[1] + .045*k); C = mez(C, lin((.30, .12, .11)), de*.95); br = np.exp(-(((s.x - .004*k)/(.0085*k))**2 + ((V[:, 2] - (s.pt["boca"][2]*.42 + s.pt["labio_b"][2]*.58))/(.0028*k))**2)); C = mez(C, C*1.12 + .006, .40*br*lab); return C, r - .10*lab*(.3 + br), h
    def cejas(s, C, r, h, c0, oscura):
        """pelito por pelito, peinados hacia afuera; empiezan difuminadas y acaban en punta"""
        c, k, fem, dx, dz, pt, e = s.dib.get("cejas", {}), s.k, s.fem, s.dx, s.dz, s.pt, s.e; col = lin(c.get("color", s.K["pelo_color"])); al, gr, lg, arc = c.get("alto", .0190 if fem else .0158), c.get("grueso", .0038 if fem else .0056), c.get("largo", 1.), c.get("arco", .0036 if fem else .0014); xi, xo = (pt["ojo_d"][0] - abs(e[0]))/k + .0006, (pt["ojo_f"][0] - abs(e[0]))/k + .0060*lg; t = np.clip((dx - xi)/(xo - xi), 0, 1)
        eje = al + arc*np.sin(np.pi*np.clip(t*.80 + .02, 0, 1)) - .0046*paso(t, .58, 1.) + c.get("inclina", .0010)*(t - .5); w = gr*np.interp(t, [0, .10, .30, .55, .80, 1], [.55, .84, 1, .90, .52, .10]); d = (dz - eje)/np.maximum(w, 1e-5); ang = np.interp(t, [0, .25, .6, 1], [1.25, .70, .25, -.20]); a_ = dx*np.cos(ang) + dz*np.sin(ang); b_ = dz*np.cos(ang) - dx*np.sin(ang)
        p1, p2 = fbm(np.stack([a_, b_, s.x*0], 1), (.0046, .00066, 1), 2, 12), fbm(np.stack([a_, b_, s.x*0], 1), (.0030, .00095, 1), 2, 13); hebra = np.clip(.62*paso(p1, .34, .62) + .55*paso(p2, .36, .66), 0, 1); den = 1 - paso(np.abs(d) + (p1 - .5)*.75, .50, 1.12); den = den*np.interp(dx, [xi - .0022, xi + .0065], [0, 1])*(1 - paso(dx, xo - .004, xo + .0015)); ba = c.get("base", .62 if fem else .72); a = np.clip(den*(ba + (1.08 - ba)*hebra), 0, 1)*s.frente*c.get("fuerza", .90); return mez(C, col, a*.88), r*(1 - a) + .62*a, h + a*.08
    def filo(s, C, r, h, c0, oscura):
        """orilla del párpado de arriba (nacimiento de las pestañas) y línea húmeda abajo"""
        b = (1 - paso(s.D, 1.0, 1.085))*s.frente; C = mez(C, lin((.13, .09, .075)), np.clip(b*(.95 if s.fem else .62)*paso(s.dz, -.002, .004), 0, .88)); C = mez(C, lin((.66, .40, .36)), b*.42*paso(-s.dz, 0, .004)); return C, r*(1 - b*.5) + .1*b, h
def V_(V, z): return V[:, 2] - z

# =========================================================================== piel
TONOS = dict(clara=(.80, .625, .525), rosada=(.81, .605, .515), media=(.72, .53, .415), morena_clara=(.665, .475, .355), morena=(.555, .38, .275), oscura=(.40, .27, .20), gris=(.70, .685, .66), infectada=(.60, .615, .565), verdosa=(.50, .53, .455), ceniza=(.50, .50, .49), alfa=(.33, .325, .325))

def piel(L, p, m, g):
    """piel del cuerpo y de la cara. p["tono"], p["infeccion"] 0..1, p["cara"] = lo que devolvió Cabeza.malla (o nada)"""
    V = g(p["V"]); N = _n(g(p["N"])); c0 = lin(TONOS[p["tono"]] if isinstance(p["tono"], str) else p["tono"]); inf = p.get("infeccion", 0.); oscura = 1 - c0.mean()/.5; rojo = lin((.80, .30, .24)); C = np.broadcast_to(c0, (len(m), 3)).astype(np.float32).copy()
    n1, n2, n3 = fbm(V, .045, 3, 1), fbm(V, .009, 3, 2), fbm(V, fino(L)*1.6, 2, 3); su = .50 if p.get('fina') else 1.; C *= (1 + su*(.16*(n1 - .5) + .10*(n2 - .5) + .10*(n3 - .5)))[:, None]; C = mez(C, C*lin((1., .82, .76)), .5*su*paso(n1, .5, .8)*(1 - inf)); r = np.full(len(m), .52, np.float32) + .10*(n2 - .5); h = su*(.10*(n3 - .5) + .05*(n2 - .5))
    for t in p.get("dedos_", ()):                                           # uñas y nudillos
        q = V - t["p"]; x, y = q @ t["d"], q @ t["l"]; dor = (N @ t["n"]) > .25; cerca = (np.linalg.norm(q, axis=1) < .02) & dor; u = np.clip(1 - np.maximum(np.abs(y)/t["a"], np.abs(x + t["la"]*.52)/(t["la"]*.55)), -1, 1)*6; u = np.clip(u, 0, 1)*cerca; un = mez(lin((.92, .74, .68)), C, .35) if not p.get("garras") else lin((.12, .10, .085)); C = mez(C, un, u*.9); borde = raya(np.maximum(np.abs(y)/t["a"], np.abs(x + t["la"]*.52)/(t["la"]*.55)) - 1, .16)*cerca; C = mez(C, C*.62, borde*.6); r = r*(1 - u) + .30*u; h = h + .12*u
        for k in t["nud"]: d = np.linalg.norm(V - k, axis=1); a = (1 - paso(d, .003, .010))*(N @ t["n"] > .1); C = mez(C, C*lin((.93, .72, .66)), a*.55); h = h + a*.22*(fbm(V @ np.stack([t["d"], t["l"], t["n"]], 1), (.0014, .009, .009), 1, 6) - .5)
    K = p.get("cara")
    if K:
        q_c = _Cara(V, N, K, g, p.get("pinta", {}), inf, n1, n2); C, r, h = q_c.pinta(C, r, h, c0, oscura); M, dib, k, x, e, dx, dz, frente, fem, D, pt = q_c.M, q_c.dib, q_c.k, q_c.x, q_c.e, q_c.dx, q_c.dz, q_c.frente, q_c.fem, q_c.D, K["ptos"]; bo_, xc, zb, hs, hi_, U_, lab = q_c.bo, q_c.xc, q_c.zb, q_c.hs, q_c.hi, q_c.U, q_c.lab; su_, ba_ = V[:, 2] - zb, zb - V[:, 2]
        # barba al ras, sombra o barba completa
        bb = dib.get("barba")
        if bb and bb.get("recortada"):                                         # barba corta de unos días, con las líneas recortadas: mejilla, cuello, bigote y candado
            cr = K["cr"]; q_ = cr.loc(V.astype(float)); ga, al_ = np.degrees(np.abs(cr.az(q_))), cr.al(V.astype(float)); zm = (bo_[2] - e[2])/cr.k; d1 = zm + np.interp(ga, [0, 6, 12, 17, 22, 32, 44, 56, 67, 76, 84, 90], [-12., -13., -11.5, -4., 3., 7., 13., 25., 42., 60., 66., 66.])*.001 - al_; d2 = al_ - zm - np.interp(ga, [0, 14, 30, 48, 62, 74, 84, 90], [-44., -43., -39., -31., -23., -13., -2., 2.])*.001; n_ = (fbm(V, .004, 2, 15) - .5)*.0016; zona = paso(np.minimum(d1, d2) + n_, -.0004, .0026)*(1 - paso(ga, 84, 89)); yb_ = su_ - hs*U_; x_ = np.abs(V[:, 0]); bi = paso(yb_, .0008*k, .0024*k)*(1 - paso(yb_ - np.interp(x_, [0, .010*k, .026*k], [.0052*k, .0072*k, .0050*k]) + n_, -.0006*k, .0012*k))*(1 - paso(x_, .0245*k, .0285*k))*(1 - .55*np.exp(-(x_/(.0022*k))**2)); ca = (1 - paso(np.abs(x_ - xc - .0042*k), .0026*k, .0048*k))*(1 - paso(V[:, 2] - zb, .0050*k, .0105*k))*paso(V[:, 2] - zb, -.021*k, -.013*k); mo_ = (1 - paso(x_, .0030*k, .0050*k))*paso(ba_ - hi_, .0010*k, .0024*k)*(1 - paso(ba_ - hi_, .009*k, .013*k)); zona = np.maximum(np.maximum(zona, bi), np.maximum(ca*.95, mo_*.9))*frente_b(N)*(1 - lab)*(1 - np.clip(M["pabellon"]*2, 0, 1)); f1, f2 = fbm(V, (.0011, .0011, .0026), 2, 14), fbm(V, .006, 2, 16); a = np.clip(zona*bb["fuerza"]*(.70 + .42*paso(f1, .30, .70))*(.90 + .2*f2), 0, .94); C = mez(C, lin(bb["color"]), a); r += .16*zona; h += .30*zona*(f1 - .5)
        elif bb: bz = (fbm(V, .0011, 2, 14)); zona = np.clip(M["barba"]*1.25, 0, 1); bo = K["boca"]; bajo = paso(bo[2] + .040*k - V[:, 2], 0, .02)*(1 - paso(np.abs(V[:, 0]), .06*k, .078*k)); fr = paso(-N[:, 1] + .45, -.1, .5); zona = np.maximum(zona, bajo*.9)*fr*(1 - lab)*(V[:, 2] > K["menton"][2] - .035); C = mez(C, lin(bb["color"]), np.clip(zona*bb["fuerza"]*(.35 + .9*paso(bz, .35, .7)), 0, .93)); r += .1*zona*bb["fuerza"]; h += .10*zona*bb["fuerza"]*(bz - .5)
        for pe in range(int(dib.get("pecas", 0) > 0)):
            c1, _ = celdas(V, .0042, 21); z = np.clip(1 - np.hypot((x - .028*k)/(.034*k), (V[:, 2] - (e[2] - .024*k))/(.022*k)), 0, 1)*1.6 + .8*(1 - paso(np.hypot(V[:, 0], V[:, 2] - (e[2] - .022*k)), .008, .02)); C = mez(C, C*lin((.72, .50, .40)), np.clip((1 - paso(c1, .13, .24 + .1*n1))*np.clip(z, 0, 1)*dib["pecas"], 0, .8)*frente)
        for (lx, lz, lr) in dib.get("lunares", ()):                          # (izquierda+/derecha−, alto) en mm desde el ojo
            s = 1 if lx > 0 else -1; q = np.hypot(V[:, 0] - s*abs(e[0]) - lx*.001*k + s*0, V[:, 2] - e[2] - lz*.001*k); a = (1 - paso(q, lr*.0007, lr*.0012))*frente; C = mez(C, lin((.20, .115, .085)), a*.95); h = h + a*.25
        for ci in dib.get("cicatrices", ()):                                 # lista de puntos (x, z) en mm desde el ojo del lado que toca
            s = ci.get("lado", 1); P = np.array(ci["p"], float)*.001*k; q = np.stack([V[:, 0] - s*abs(e[0]), V[:, 2] - e[2]], 1); d = np.full(len(V), 9.)
            for a_, b_ in zip(P[:-1], P[1:]): ab = b_ - a_; tt = np.clip((q - a_) @ ab/(ab @ ab), 0, 1); d = np.minimum(d, np.linalg.norm(q - a_ - tt[:, None]*ab, axis=1))
            a = raya(d + (n2 - .5)*.0006, ci.get("ancho", .0016))*frente*np.sign(np.maximum(s*V[:, 0], 0)); C = mez(C, C*lin((.98, .74, .70))*1.10 + .02, a*.72); C = mez(C, C*lin((.80, .56, .52)), raya(d - .0014, .0012)*frente*(s*V[:, 0] > 0)*.35); h = h - a*.35; r = r*(1 - a) + .36*a
        pe = K.get("peinado")
        if pe is not None:                                                    # nacimiento del cabello y degradado del corte, pintados en la piel
            cr = K["cr"]; q = cr.loc(V.astype(float)); az, alz = cr.az(q), cr.al(V.astype(float)); ph = pe.fase_casco(q) if pe.suave else None; r1 = (fbm(V, (fino(L)*1.1, fino(L)*1.1, fino(L)*2.2), 2, 17) if ph is None else fbm(np.stack([ph*.001, alz*.085, ph*0], 1), (max(fino(L), .0008), .0050, 1), 3, 17)) - .5; a = np.clip(pe.cuero(az, alz, r1*2, q), 0, 1)*(1 - np.clip(M["pabellon"]*1.4, 0, 1)); a = 1 - (1 - np.clip(a + r1*2.6*a*(1 - a), 0, 1))**2.2 if not pe.suave else np.clip(a + r1*1.5*a*(1 - a), 0, 1); a = a*pe.sombra
            if pe.raya: a = a*(1 - pe.rasura(q, az, alz))
            C = mez(C, lin(pe.color)*(.10 + .42*pe.claridad()), a); r = r*(1 - a) + .74*a; h = h*(1 - a) + a*.12*r1; metal_ = (a*pe.metal()*.9).astype(np.float32)
        if dib.get("arrugas"):
            w = dib["arrugas"]; fz = (V[:, 2] - e[2])/k; cur = .0035*np.cos(np.clip(x/(.045*k), 0, 1)*np.pi) + (fbm(V, .03, 2, 51) - .5)*.0035; fr = sum(raya(fz - z0 - cur, .0013)*(1 - paso(x, a_*.7*k, a_*k))*f_ for z0, a_, f_ in ((.038, .034, .8), (.0465, .041, 1.), (.056, .037, .7)))*frente*paso(fbm(V, .018, 2, 52), .22, .42); lado_ = 1 - paso(V[:, 1] - e[1], -.004*k, .010*k); pata = raya(np.sin(np.arctan2(dz + .001, dx - .008)*11 + (n1 - .5)*3)*.0012, .0009)*paso(dx, .0195, .0235)*(1 - paso(dx, .029, .037))*(1 - paso(np.abs(dz), .006, .014))*lado_; a = np.clip(fr + pata, 0, 1)*w; C = mez(C, C*lin((.80, .66, .62)), a*.55); h -= .35*a
        bz = K["boca"]
        if inf > .3 or dib.get("sangre_boca"): f = dib.get("sangre_boca", .8*inf); d = np.hypot(V[:, 0], (V[:, 2] - bz[2] + .012*k)*.75)/(.030*k); q = fbm(V, .012, 3, 24); a = np.clip(paso(1.15 - d + (q - .5)*1.1, 0, .25)*frente*f, 0, 1); x_ = V[:, 0] + (fbm(V, .02, 2, 25) - .5)*.008; esc = sum(raya(x_ - x0*k, .0045)*paso(bz[2] - V[:, 2], 0, .01)*(V[:, 2] > bz[2] - lg*k) for x0, lg in ((.013, .075), (-.009, .10), (.002, .055), (-.019, .06)))*frente*f; a = np.clip(np.maximum(a, esc), 0, 1); C = mez(C, mez(SANGRE*.75, SECA*.6, q), a*.93); r = r*(1 - a) + .34*a
    if inf:
        v1 = venas(V, .044, 40, .044, .70); v2 = venas(V, .019, 41, .055, .75); br_ = paso(fbm(V, .050, 3, 45), .40, .60); zona = paso(fbm(V, .075, 2, 42), .40, .66)
        if K: ce_v = np.exp(-(D/2.6)**2) + .9*np.exp(-(np.hypot(V[:, 0], (V[:, 2] - K["boca"][2] + .055*k))/(.055*k))**2) + .7*np.exp(-(((np.abs(V[:, 0]) - .066*k)/(.020*k))**2 + ((V[:, 2] - e[2] - .010*k)/(.030*k))**2)); br_ = np.clip(br_*.75 + ce_v, 0, 1); zona = np.clip(zona*.6 + ce_v, 0, 1)
        a = np.clip(v1*br_ + v2*.48*zona, 0, 1)*inf; vc = lin(p.get("vena", (.135, .105, .15))); C = mez(C, C*lin((.80, .70, .80)), np.clip(venas(V, .044, 40, .16, .70)*br_, 0, 1)*.5*inf); C = mez(C, vc, a*.84); h = h + .32*a; mo = paso(fbm(V, .06, 3, 43), .58, .78)*inf; C = mez(C, C*lin((.74, .60, .66)), mo*.75)
        a = paso(fbm(V, .035, 4, 44), .64, .74)*inf*p.get("llagas", .6); C = mez(C, lin((.30, .10, .09)), a*.8); r = r*(1 - a) + .38*a; h -= .3*a
    for q_ in p.get("tinta", ()):                                             # algo escrito a mano sobre la piel: im = imagen (0 a 1), u = a lo largo del renglón, v = hacia arriba, n = hacia dónde mira
        X_ = V - np.asarray(q_["p"], np.float32); a_, b_ = X_ @ np.asarray(q_["u"], np.float32)/q_["w"], X_ @ np.asarray(q_["v"], np.float32)/q_["h"]; im_ = q_["im"]; ok_ = (np.abs(a_) < .5) & (np.abs(b_) < .5) & (N @ np.asarray(q_["n"], np.float32) > .1) & (np.abs(X_ @ np.asarray(q_["n"], np.float32)) < .06); t_ = np.zeros(len(V), np.float32); t_[ok_] = im_[((.5 - b_[ok_])*(im_.shape[0] - 1)).astype(int), ((a_[ok_] + .5)*(im_.shape[1] - 1)).astype(int)]; C = mez(C, lin(q_.get("color", (.05, .07, .22))), t_*.88); r = r*(1 - t_) + .60*t_
    for i, w in enumerate(p.get("mordidas", ())):                            # dos arcos de dientes, moretón, carne viva y sangre que escurre
        o_, n_, u_, R_ = (np.asarray(w[x], np.float32) if x != "r" else w[x] for x in ("p", "n", "u", "r")); t_ = np.cross(u_, n_); q = V - o_; x, y, z = q @ t_/R_, q @ u_/R_, np.abs(q @ n_)/R_; ce = (z < 1.3)*(N @ n_ > -.1); rr = np.hypot(x, y/.86); nr = fbm(V, R_*.45, 3, 200 + i); mo = (1 - paso(rr + (nr - .5)*.7, .75, 1.75))*ce; C = mez(C, C*lin((.60, .38, .46)), mo*.85); carne_ = (1 - paso(rr + (nr - .5)*1.1 + .25*y, .42, .62))*ce; C = mez(C, mez(lin((.42, .05, .045)), lin((.20, .02, .025)), paso(nr, .4, .65)), carne_*.95); h = h - .9*carne_ - .15*mo; r = r*(1 - carne_) + .26*carne_
        for ar in (1, -1):
            for j in range(8): an = np.radians(22 + 136*j/7)*ar; dx_, dy_ = x - np.cos(an), y/.86 - np.sin(an); rot_ = dx_*np.cos(an) + dy_*np.sin(an); tan_ = -dx_*np.sin(an) + dy_*np.cos(an); de = (1 - paso(np.hypot(rot_/.150, tan_/.105), .65, 1.05))*ce; C = mez(C, lin((.16, .018, .022)), de*.95); h = h - .8*de; r = r*(1 - de) + .30*de
        a = np.clip(sangre_en(V, o_ - u_*R_*.35, R_*1.15, 300 + i*7, 1.5)*(N @ n_ > -.35), 0, 1); C = mez(C, mez(SANGRE, SECA, nr), a*.85); r = r*(1 - a) + .40*a
    cl = p.get("calcetin")
    if cl:                                                                    # calcetín acanalado con el resorte arriba
        n_ = fbm(V, (.0016, .0016, .010), 2, 95); en = 1 - paso(V[:, 2] + .003*(fbm(V, .03, 2, 96) - .5), cl["alto"] - .0012, cl["alto"] + .0012); re = en*paso(V[:, 2], cl["alto"] - .022, cl["alto"] - .020); C = mez(C, lin(cl["color"])*(.84 + .26*n_)[:, None]*(1 - .10*re)[:, None], en); h = h*(1 - en) + en*(.34*(n_ - .5) + .10*re); r = r*(1 - en) + .92*en; bo = raya(V[:, 2] - cl["alto"] - .0020, .0022); C = mez(C, C*lin((.84, .66, .60)), bo*.5)
    gu = p.get("guante")
    if gu:                                                                    # guante de nitrilo, con arrugas; roto = pedazos que ya no están
        t_ = g(p["tb"]); n_ = fbm(V, .017, 3, 90); en = paso(t_, gu.get("desde", 1.80) - .006, gu.get("desde", 1.80) + .006)
        if gu.get("roto"): en = en*(1 - paso(fbm(V, .030, 3, 91) + .22*(t_ > 2.35), .60 - .16*gu["roto"], .63 - .16*gu["roto"]))
        cg = lin(gu.get("color", (.20, .42, .78))); C = mez(C, cg*(.72 + .55*n_)[:, None], en); h = h*(1 - en) + en*(.22*(fbm(V, (.006, .006, .020), 2, 92) - .5)); r = r*(1 - en) + .42*en; bo = raya(t_ - gu.get("desde", 1.80), .020); C = mez(C, cg*.55, bo*.8*en)
    d = ensucia(dict(c=C, r=np.clip(r, .2, 1), h=h), p, V, V, N); d["tinte"] = 1; d["m"] = metal_ if K and K.get("peinado") is not None else 0.; d["ao"] = .74*(1 - .45*g(p["mano"])) if "mano" in p else .74; return d

# =========================================================================== ojos
def ojo(L, p, m, g):
    q = _n(g(p["loc"])); th = np.degrees(np.arccos(np.clip(q[:, 2], -1, 1))); ph = np.arctan2(q[:, 1], q[:, 0]); t = p["tipo"]; ri, rp = p.get("ri", 29.), p.get("pupila", 10.5); Q = np.stack([np.cos(ph)*3, np.sin(ph)*3, th*.03], 1).astype(np.float32); f1, f2 = fbm(Q, .16, 3, 5), fbm(Q, .5, 2, 6); V = g(p["V"]); es = np.broadcast_to(lin((.835, .810, .785)), (len(m), 3)).copy(); es = mez(es, lin((.80, .60, .56)), .55*paso(th, 38, 72)); es = mez(es, lin((.72, .20, .18)), .5*venas(V, .0058, 8, .05, .6)*paso(th, 33, 55)*p.get("irritado", .35)); r = np.full(len(m), .10)
    if t == "normal":
        c = lin(p["iris"]); ir = c*(.42 + 1.25*f1)[:, None]; ir = mez(ir, c*1.9 + .015, .55*(1 - paso(np.abs(th - 15.5), 2, 6))*f2); ir = mez(ir, c*.16, paso(th, 23.5, 28.5)); ir = mez(ir, lin((.012, .010, .010)), 1 - paso(th, rp - .8, rp + .8)); C = mez(ir, es, paso(th, ri - 1.2, ri + 1.4))
    elif t == "lechoso": ir = lin((.80, .82, .81))*(.80 + .3*f1)[:, None]; ir = mez(ir, lin((.62, .66, .67)), .6*(1 - paso(th, 8, 13))); ir = mez(ir, lin((.52, .55, .56)), .5*(1 - paso(np.abs(th - ri), 1, 4))); C = mez(ir, mez(es, lin((.80, .74, .68)), .4), paso(th, ri - 2, ri + 2))
    else: ir = lin((.85, .05, .03))*(.55 + .9*f1)[:, None]; ir = mez(ir, lin((.03, .005, .005)), 1 - paso(th, rp*.75, rp*.75 + 2)); ir = mez(ir, lin((.12, .01, .01)), paso(th, 25, 29)); C = mez(ir, mez(es, lin((.55, .16, .13)), .75), paso(th, ri - 1, ri + 2))
    y_ = q[:, 1]; som = paso(y_, .06, .40); C = C*(1 - p.get("sombra", .42)*som)[:, None]*(1 - .16*paso(-y_, .22, .40))[:, None]
    if t == "normal": den = (1 - paso(th, ri - 4, ri))*paso(th, rp, rp + 5); C = mez(C, C*1.75 + .012, .55*den*paso(-y_, .02, .30)); C = mez(C, C*.40, .55*(1 - paso(np.abs(th - ri + 1.5), .8, 3.0)))
    d = dict(c=C.astype(np.float32), r=r, h=0.)
    if t == "rojo": d["e"] = (lin((1., .10, .05))*p.get("brillo", 1.1))[None]*((1 - paso(th, 24, 30))*paso(th, rp*.6, rp*.6 + 3))[:, None]
    d["ao"] = .55; return d

def boca(L, p, m, g):
    """dientes, encías y lengua"""
    V = g(p["V"]); n = fbm(V, .004, 3, 3)
    if p["n"] == "lengua": c = lin((.55, .20, .20))*(.8 + .4*n)[:, None]; return dict(c=c, r=.30, h=.3*(fbm(V, .0012, 2, 4) - .5))
    en = paso(np.abs(V[:, 2] - p["z"]), p["largo"]*.86, p["largo"]*1.05); c = mez(lin((.86, .79, .64) if not p.get("podrido") else (.62, .50, .33))*(.8 + .35*n)[:, None], lin((.58, .22, .22) if not p.get("podrido") else (.34, .10, .11)), en); c = mez(c, SANGRE*.8, p.get("podrido", 0.)*.7*paso(fbm(V, .01, 3, 9), .45, .7)); return dict(c=c, r=.25, h=0.)

# =========================================================================== telas
class _Tela:
    """todas las telas: color parejo con variación, tejido, costuras y mugre. Cada material cambia el tejido"""
    r, arruga, vario = .88, .22, .10
    def tejido(s, L, X, V, C): f = fino(L); n = fbm(X, f*1.25, 2, 3); return C*(1 + .16*(n - .5))[:, None], .10*(n - .5)
    def __call__(s, L, p, m, g):
        X, V = g(p["P0"]), g(p["V"]); N = _n(g(p["N"])); pr = p.get("prenda"); col = p.get("color") or getattr(pr, "color", None) or (.5, .5, .5); C = np.broadcast_to(lin(col), (len(m), 3)).astype(np.float32).copy(); a = fbm(X, .10, 3, 11); C *= (1 + s.vario*2*(a - .5))[:, None]; C, h = s.tejido(L, X, V, C); h = h + s.arruga*(fbm(X, (.021, .021, .009), 3, 12) - .5); r = np.full(len(m), s.r, np.float32); d = dict(c=C, r=r, h=h)
        if "orilla" in p and p.get("prenda") is not None and hasattr(pr, "marca"): pr.marca(d, p, L, X, V, N, g)
        if "hem" in p: d["ao"] = .52*(1 - .85*g(p["hem"]))
        return ensucia(d, p, X, V, N)
class _Punto(_Tela):                      # playera de algodón
    pass
class _Felpa(_Tela):                      # sudadera: tejido más grueso y con motitas
    r, arruga, vario = .93, .30, .12
    def tejido(s, L, X, V, C): f = fino(L); n = fbm(X, (f*1.1, f*1.1, f*2.6), 2, 3); q = fbm(X, .0045, 2, 4); mo = paso(fbm(X, f*1.5, 1, 5), .80, .92); return mez(C*(1 + .24*(n - .5) + .10*(q - .5))[:, None], C*1.5 + .01, mo*.35), .17*(n - .5) + .10*(q - .5)
class _Mezclilla(_Tela):
    r, arruga, vario = .86, .22, .14
    def tejido(s, L, X, V, C):
        f = fino(L); u, w = (X[:, 0] + X[:, 1]*.7 + X[:, 2])*.707, (X[:, 2] - X[:, 0] - X[:, 1]*.7)*.707; n = fbm(np.stack([u, w, X[:, 1]*0], 1), (f*.8, f*2.6, 1), 2, 6); q = fbm(X, (f*.8, f*.8, .016), 2, 7); return mez(C*(1 + .34*(q - .5))[:, None], C*1.7 + lin((.24, .25, .28)), .26*paso(n, .50, .80)), .15*(n - .5) + .07*(q - .5)
class _Lona(_Tela):                       # mochila, chaleco, correas: hilo grueso que se ve
    r, arruga, vario = .80, .16, .08
    def tejido(s, L, X, V, C): f = fino(L)*1.5; n = .5 + .25*(np.sin((X[:, 0] + X[:, 1])*2*np.pi/(f*2)) + np.sin(X[:, 2]*2*np.pi/(f*2))); q = fbm(X, f, 2, 8); return C*(1 + .22*(n - .5) + .16*(q - .5))[:, None], .16*(n - .5)
class _Lisa(_Tela):                       # pants deportivos, bata, camisa
    r, arruga, vario = .74, .26, .07

def venda(L, p, m, g):
    """venda enrollada: vueltas que se enciman, a lo largo de la extremidad (loc = (vuelta, ángulo))"""
    V = g(p["V"]); N = _n(g(p["N"])); u = g(p["loc"])[:, 0]; s = u % 1; C = np.broadcast_to(lin(p.get("color", (.90, .87, .79))), (len(m), 3)).astype(np.float32).copy(); f = fino(L); n = fbm(V, f*1.2, 2, 5); C *= (1 + .18*(n - .5) + .25*(fbm(V, .03, 3, 6) - .5))[:, None]; C = mez(C, C*.60, (1 - paso(s, 0, .16))*.75); h = .55*s + .12*(n - .5); return ensucia(dict(c=C, r=np.full(len(m), .92), h=h), p, V, V, N)

# =========================================================================== objetos
def _obj(L, p, m, g): X = g(p["P0"]); V = g(p["V"]); return X, V, _n(g(p["N"]))
def metal(L, p, m, g):
    X, V, N = _obj(L, p, m, g); c = lin(p.get("color", (.62, .63, .65))); ox = p.get("oxido", .25); ray = p.get("rayas", .5); n = fbm(X, .02, 4, 2); f = fbm(X, (fino(L)*.9, .02, fino(L)*.9), 2, 3); C = np.broadcast_to(c, (len(m), 3))*(1 + .22*(n - .5) + .16*(f - .5))[:, None]; r = p.get("r", .36) + .22*(n - .5) + .10*(f - .5); k = paso(fbm(X, .028, 4, 5), .70 - .42*ox, .84 - .35*ox)*min(1, ox*2.2); C = mez(C, mez(lin((.36, .17, .075)), lin((.17, .085, .05)), fbm(X, .006, 3, 6)), k*.94); M = np.full(len(m), p.get("metal", 1.))*(1 - .85*k); r = r*(1 - k) + .88*k; q = venas(X, .017, 9, .018, .3)*ray; C = mez(C, C*1.5 + .03, q*.5*(1 - k)); return ensucia(dict(c=C.astype(np.float32), r=np.clip(r, .12, 1), m=M, h=.12*k*(fbm(X, .002, 2, 7) - .3) - .05*q), p, X, V, N)
def pintado(L, p, m, g):
    """metal o plástico pintado, con raspones donde asoma lo de abajo"""
    X, V, N = _obj(L, p, m, g); c = lin(p.get("color", (.1, .1, .1))); n = fbm(X, .03, 3, 2); f = fbm(X, fino(L)*1.2, 2, 3); C = np.broadcast_to(c, (len(m), 3))*(1 + .20*(n - .5) + .10*(f - .5))[:, None]; g_ = p.get("golpes", .3); k = paso(fbm(X, .010, 4, 4) + .25*(fbm(X, .06, 2, 5) - .5), .80 - .22*g_, .86 - .2*g_)*min(1, 3*g_); q = venas(X, .024, 8, .012, .25)*g_; base = lin(p.get("abajo", (.45, .45, .46))); C = mez(C, base, np.clip(k*.9 + q*.22, 0, 1)); h = -.10*k + .04*(f - .5); r_ = p.get("r", .45) + .14*(n - .5) + .25*k
    if p.get("placa"):                    # placas de armadura: canto gastado, ranura alrededor y, si toca, uñazos
        u, v, ro = g(p["loc"]).T; bo = paso(ro, .93, .985)*paso(fbm(X, .02, 3, 21), .30, .62); C = mez(C, C*1.6 + .05, bo*.55); ra = raya(ro - .82, .022); C = mez(C, C*.45, ra*.8); h = h - .5*ra
        for i, (x0, y0, x1, y1, an) in enumerate(p.get("rayones", ())):
            a_, b_ = np.array([x0, y0]), np.array([x1, y1]); q_ = np.stack([u, v], 1); ab = b_ - a_; tt = np.clip((q_ - a_) @ ab/(ab @ ab), 0, 1); w = an*(1 - .75*np.abs(2*tt - 1)**2.5)*(.75 + .5*fbm(X, .012, 2, 30 + i)); d_ = np.linalg.norm(q_ - a_ - tt[:, None]*ab, axis=1); a1 = 1 - paso(d_, w*.55, w); C = mez(C, lin((.80, .80, .78))*(.7 + .5*f)[:, None], a1*.92); h = h - 1.1*a1; r_ = r_ + .25*a1; C = mez(C, C*.5, raya(d_ - w*1.15, w*.5)*.5)
    return ensucia(dict(c=C.astype(np.float32), r=np.clip(r_, .08, 1), m=p.get("metal_abajo", .8)*k, h=h), p, X, V, N)
def plastico(L, p, m, g): p = dict(dict(golpes=.12, abajo=tuple(min(1, x*1.6 + .08) for x in p.get("color", (.1, .1, .1))), metal_abajo=0.), **p); return pintado(L, p, m, g)
def goma(L, p, m, g):
    X, V, N = _obj(L, p, m, g); c = lin(p.get("color", (.88, .87, .83))); n = fbm(X, .03, 3, 2); f = fbm(X, fino(L)*1.4, 2, 3); C = np.broadcast_to(c, (len(m), 3))*(1 + .14*(n - .5) + .10*(f - .5))[:, None]; h = .08*(f - .5); u = p.get("suela_h")
    if u is not None:                     # suela: línea alrededor y dibujo de abajo
        z = V[:, 2]; C = mez(C, C*.55, raya(z - u*.70, .0016)*(np.abs(N[:, 2]) < .6)); h = h - .5*raya(z - u*.70, .0016); ab = paso(-N[:, 2], .6, .9); q = paso(np.sin((X[:, 0] + X[:, 1])*2*np.pi/.009)*np.sin((X[:, 1] - X[:, 0])*2*np.pi/.009), -.1, .25); C = mez(C, C*.45, ab*q*.8); h = h - ab*q*.8; C = mez(C, LODO*.7, np.clip(.45*(1 - paso(z, .004, .016))*paso(n, .3, .6), 0, 1)*p.get("uso", .7))
    return ensucia(dict(c=C.astype(np.float32), r=np.full(len(m), .82), h=h), p, X, V, N)
def cuero(L, p, m, g):
    X, V, N = _obj(L, p, m, g); c = lin(p.get("color", (.12, .11, .11))); a, b = celdas(X, max(.0022, fino(L)*2.2), 4); n = fbm(X, .04, 3, 2); C = np.broadcast_to(c, (len(m), 3))*(1 + .20*(n - .5))[:, None]; gr = 1 - paso(b - a, .03, .22); C = mez(C, C*.72, gr*.45); h = -.09*gr; r = p.get("r", .46) + .16*(n - .5) + .10*gr
    if p["n"] == "zapato": C, h, r = _zapato(L, p, X, V, N, g, C, h, r)
    return ensucia(dict(c=C.astype(np.float32), r=np.clip(r, .1, 1), h=h), p, X, V, N)
def _zapato(L, p, X, V, N, g, C, h, r):
    """costuras y piezas del zapato según su molde: u = talón→punta, v = de lado, z = alto"""
    u, v, z = g(p["loc"]).T; z0 = p["prenda"]; ca = z0.caja; t = p["mat"]; av = np.abs(v); L_ = p["largo"]; hilo = lin(p.get("hilo", (.78, .78, .76))); oj = np.interp(u, [.30, .40, .66, .72], [.030, .022, .016, .010]); borde = av - oj; lengua = (borde < 0)*(u > .30)*(u < .705)*(z > .035); C = mez(C, C*.80, lengua*.8); s1 = raya(borde, .0016)*(u < .70)*(u > .28)*(z > .035); sp = np.hypot((u - .70)*L_*.9, v*1.0); pun = .705 + .10*(1 - np.clip(av/.045, 0, 1)**2)*-.4; s2 = raya((u - pun)*L_, .0015)*(z > z0.suela + .003); tal = raya((u - (.17 + .55*(z - .03)))*L_, .0015)*(z > z0.suela + .003); S = np.clip(s1 + s2 + tal, 0, 1)
    if t in ("tenis", "lona_tenis"): pt = np.clip(puntadas(u*L_, borde - .0032) + puntadas(v, (u - pun)*L_ + .003) + puntadas(z, (u - (.17 + .55*(z - .03)))*L_ + .003), 0, 1)*(z > z0.suela + .004)*(1 - lengua); C = mez(C, C*.45, S*.8); C = mez(C, hilo, pt*.6); h = h - .5*S + .12*pt; fr = p.get("franja"); C = C if fr is None else mez(C, lin(fr), paso(u, .36, .40)*(1 - paso(u + .5*(z - .05), .60, .62))*(np.abs(((u*L_ - .45*z)/.020) % 1 - .5) < .28)*(av > .02)*(z > z0.suela + .008)*(z < .066))
    elif t == "bota": bo = raya(z - .118, .002)*(av > oj); C = mez(C, C*.5, np.clip(S + bo, 0, 1)*.7); h = h - .4*np.clip(S + bo, 0, 1) + .6*(fbm(X, (.05, .05, .012), 2, 3) - .5)*(z > .085)
    else: C = mez(C, C*.5, np.clip(s1 + .6*s2, 0, 1)*.7); h = h - .25*np.clip(s1 + s2, 0, 1); r = r - .16
    q = np.hypot((u - .60)*L_, 0); ar = raya(np.sin((u*L_ + .004*np.sin(v*120))*2*np.pi/.011)*.0016, .0012)*paso(u, .56, .60)*(1 - paso(u, .72, .76))*(z > .035); return C, h - .3*ar, r
def madera(L, p, m, g):
    X, V, N = _obj(L, p, m, g); c = lin(p.get("color", (.56, .38, .21))); q = X + .012*(np.stack([fbm(X, .06, 2, k) for k in (1, 2, 3)], 1) - .5); a = fbm(q, (.0035, .0035, .09), 3, 4); b = fbm(q, (.012, .012, .30), 2, 5); C = c*(1 + .75*(a - .5) + .5*(b - .5))[:, None]; C = mez(C, C*.45, paso(a, .68, .80)*.6); return ensucia(dict(c=C.astype(np.float32), r=np.full(len(m), .66), h=.18*(a - .5)), p, X, V, N)
def papel(L, p, m, g):
    X, V, N = _obj(L, p, m, g); C = np.broadcast_to(lin(p.get("color", (.94, .93, .88))), (len(m), 3)).astype(np.float32)*(1 + .10*(fbm(X, .02, 3, 2) - .5))[:, None]; d = dict(c=C, r=np.full(len(m), .85), h=.05*(fbm(X, .004, 2, 3) - .5)); im = p.get("dibujo")
    if im is not None: d["c"] = calca(C, g(p["loc"])[:, :2], im)
    return ensucia(d, p, X, V, N)
def calca(C, uv, im):
    """pega un dibujo RGBA (0..1 en u, v; v hacia arriba) sobre el color"""
    H, W = im.shape[:2]; x, y = uv[:, 0]*W - .5, (1 - uv[:, 1])*H - .5; ok = (uv > 0).all(1) & (uv < 1).all(1); x0, y0 = np.floor(x).astype(int), np.floor(y).astype(int); fx, fy = (x - x0)[:, None], (y - y0)[:, None]; t = lambda a, b: im[np.clip(b, 0, H - 1), np.clip(a, 0, W - 1)].astype(np.float32)/255; q = (t(x0, y0)*(1 - fx) + t(x0 + 1, y0)*fx)*(1 - fy) + (t(x0, y0 + 1)*(1 - fx) + t(x0 + 1, y0 + 1)*fx)*fy; return mez(C, lin(q[:, :3]), q[:, 3]*ok).astype(np.float32)
def pantalla(L, p, m, g): X, V, N = _obj(L, p, m, g); C = np.broadcast_to(lin(p.get("color", (.02, .02, .025))), (len(m), 3)).astype(np.float32); im = p.get("dibujo"); C = C if im is None else calca(C, g(p["loc"])[:, :2], im); return dict(c=C, r=.08, h=0., e=C*p.get("brillo", 0.))
def luz(L, p, m, g): c = lin(p.get("color", (.2, .55, 1.))); return dict(c=np.broadcast_to(c, (len(m), 3)), r=.3, h=0., e=np.broadcast_to(c*p.get("brillo", 3.), (len(m), 3)))
def liso(L, p, m, g): X, V, N = _obj(L, p, m, g); return ensucia(dict(c=np.broadcast_to(lin(p.get("color", (.5, .5, .5))), (len(m), 3)).astype(np.float32)*(1 + .1*(fbm(X, .01, 2, 2) - .5))[:, None], r=np.full(len(m), p.get("r", .6)), m=p.get("metal", 0.), h=0.), p, X, V, N)

# =========================================================================== lo que hace la infección (mutaciones.py)
def saco(L, p, m, g):
    """bolsa llena de líquido: burbujas claras, venas y brillo propio"""
    X, V, N = _obj(L, p, m, g); c = lin(p.get("color", (.7, .8, .2))); n = fbm(X, .034, 4, 3); a, b = celdas(X, p.get("celda", .02), 5); bu = 1 - paso(a, .10, .46); v = venas(X, .046, 6, .05, .5); C = np.broadcast_to(c, (len(m), 3))*(.50 + .95*n)[:, None]; C = mez(C, np.minimum(c*1.7 + .03, 1.), bu*.55); C = mez(C, c*lin((.62, .55, .30)), paso(n, .56, .74)*.6); C = mez(C, lin(p.get("vena", (.17, .19, .06))), v*.75); br = p.get("brillo", .5); return ensucia(dict(c=C.astype(np.float32), r=np.full(len(m), .13) + .05*n, h=.30*bu + .30*v, e=(C*(br*(.42 + .95*bu + .4*n)*(1 - .7*v))[:, None]).astype(np.float32)), p, X, V, N)
def pua(L, p, m, g):
    """uña, garra o espina: de la raíz (c0) a la punta (c1), con estrías a lo largo; brillo = la punta alumbra"""
    X, V, N = _obj(L, p, m, g); s, a, _ = g(p["loc"]).T; n = fbm(X, .006, 3, 2); es = fbm(np.stack([np.cos(a)*.004, np.sin(a)*.004, s*.004], 1), (.0011, .0011, .02), 2, 4); f = paso(s, .12, .62); C = mez(np.broadcast_to(lin(p.get("c0", (.3, .28, .22))), (len(m), 3)), lin(p.get("c1", (.05, .045, .04))), f)*(1 + .30*(n - .5) + .34*(es - .5))[:, None]; C = mez(C, C*.45, 1 - paso(s, .0, .10)); br = p.get("brillo", 0.); return ensucia(dict(c=C.astype(np.float32), r=np.clip(p.get("r", .35) + .18*(n - .5), .08, 1), h=.16*(es - .5), e=(C*(br*f*f)[:, None]).astype(np.float32)), p, X, V, N)
def carne(L, p, m, g):
    """carne húmeda; segmentos = anillos (lengua), estirada = pliegues radiales (orilla de un saco)"""
    X, V, N = _obj(L, p, m, g); c = lin(p.get("color", (.6, .08, .07))); n = fbm(X, .010, 4, 3); f = fbm(X, fino(L)*1.6, 2, 5); v = venas(X, .013, 7, .06, .6); C = np.broadcast_to(c, (len(m), 3))*(.68 + .70*n + .14*(f - .5))[:, None]; C = mez(C, c*lin((.45, .30, .36)), v*.55); h = .30*(n - .5) + .20*v; r = p.get("r", .28) + .14*(n - .5)
    if p.get("segmentos"): s = g(p["loc"])[:, 2]; u = (s/p["segmentos"]) % 1; q = raya(np.minimum(u, 1 - u)*p["segmentos"], .0030); C = mez(C, C*.38, q*.85); C = mez(C, C*1.35 + .02, np.exp(-((u - .5)/.17)**2)*.35); h = h - .8*q
    if p.get("estirada"): u, t, _ = g(p["loc"]).T; es = fbm(np.stack([u, t*.03, 0*u], 1), (.0040, .06, 1), 2, 8); C = mez(C, C*.55, paso(es, .52, .70)*(1 - t)*.8); C = mez(C, lin((.42, .10, .08)), paso(t, .55, 1.)*.75); h = h + .55*(es - .5)*(1 - .5*t)
    return ensucia(dict(c=C.astype(np.float32), r=np.clip(r, .08, 1), h=h), p, X, V, N)
def hueso(L, p, m, g):
    X, V, N = _obj(L, p, m, g); n = fbm(X, .012, 4, 3); v = venas(X, .010, 8, .035, .5); C = np.broadcast_to(lin(p.get("color", (.90, .85, .73))), (len(m), 3))*(.80 + .40*n)[:, None]; C = mez(C, lin((.46, .33, .20)), np.clip(v*.6 + .45*paso(n, .58, .74), 0, 1)); s = g(p["loc"])[:, 0]; C = mez(C, lin((.50, .08, .06)), (1 - paso(s, .02, .20))*.8); return ensucia(dict(c=C.astype(np.float32), r=np.full(len(m), .42), h=-.25*v), p, X, V, N)
def careta(L, p, m, g):
    """plástico transparente rayado; rota = estrellada"""
    X, V, N = _obj(L, p, m, g); u, v, _ = g(p["loc"]).T; C = np.broadcast_to(lin(p.get("color", (.8, .88, .93))), (len(m), 3)).astype(np.float32); ra = venas(X, .030, 9, .010, .15); C = mez(C, lin((1., 1., 1.)), ra*.5)
    if p.get("rota"):
        for (a, b), k in (((.66, .40), 9), ((.30, .74), 11)): dx, dy = (u - a)*1.6, v - b; r_ = np.hypot(dx, dy); t = np.arctan2(dy, dx) + .5*(fbm(X, .02, 2, 12) - .5); q = raya(np.abs(((t*k/(2*np.pi)) % 1) - .5)*r_*2*np.pi/k, .012)*(r_ < .42 + .2*fbm(X, .04, 2, 13)) + raya(((r_*8 + .4*fbm(X, .03, 2, 14)) % 1) - .5, .10)*(r_ < .24); C = mez(C, lin((1., 1., 1.)), np.clip(q, 0, 1)*.95)
    return ensucia(dict(c=C.astype(np.float32), r=np.full(len(m), .07) + .3*ra, h=0.), p, X, V, N)

PINTORES = dict(piel=piel, ojo=ojo, boca=boca, punto=_Punto(), felpa=_Felpa(), mezclilla=_Mezclilla(), lisa=_Lisa(), tela=_Punto(), lona=_Lona(), cordon=_Lona(), agujeta=_Lona(), venda=venda, metal=metal, pintado=pintado, plastico=plastico, goma=goma, suela=goma, suela_negra=goma, cuero=cuero, tenis=cuero, bota=cuero, zapato_vestir=cuero, madera=madera, papel=papel, pantalla=pantalla, luz=luz, liso=liso, saco=saco, pua=pua, carne=carne, hueso=hueso, careta=careta)
