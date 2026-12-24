"""Lo que la infección le hace al cuerpo: garras, sacos que brillan, púas, bultos, lengua con anzuelo y baba. También el equipo del guardia.
Cada función regresa piezas ya puestas en su lugar (P = la persona)."""
import math
import numpy as np
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree
from scipy import ndimage as ndi
from scipy.interpolate import PchipInterpolator
import tela as T
from tela import s01
from prendas import tubo, tapete
from solidos import *
import objetos as O
from objetos import en, superficie_tronco, superficie_todo, pega_a, pesos_en


def u_(v): v = np.asarray(v, float); return v/np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-12)
def malla_tubo(C, up, rx, rz, n=8, punta=True):
    """tubo de sección aplanada: centros C, arriba `up`, medios anchos rx (de lado) y rz (de alto). Regresa V, F y (a lo largo, alrededor)"""
    C = np.asarray(C, float); m = len(C); tg = u_(np.gradient(C, axis=0)); up = np.broadcast_to(up, C.shape); up = u_(up - tg*(up*tg).sum(1, keepdims=True)); la = np.cross(tg, up); a = np.arange(n)*2*np.pi/n; rx, rz = (np.broadcast_to(r, m) for r in (rx, rz)); V = (C[:, None] + la[:, None]*(np.cos(a)[None, :, None]*rx[:, None, None]) + up[:, None]*(np.sin(a)[None, :, None]*rz[:, None, None])).reshape(-1, 3); F = [t for i in range(m - 1) for j in range(n) for p, q in [(i*n + j, i*n + (j + 1) % n)] for t in ((p, q, q + n), (p, q + n, p + n))]; loc = np.stack([np.repeat(np.linspace(0, 1, m), n), np.tile(a, m), np.zeros(m*n)], 1)
    V = np.vstack([V, C[-1:] + tg[-1:]*rz[-1]*.6, C[:1]]); F += [((m - 1)*n + j, (m - 1)*n + (j + 1) % n, m*n) for j in range(n)] + [((j + 1) % n, j, m*n + 1) for j in range(n)]; loc = np.vstack([loc, [[1, 0, 0], [0, 0, 0]]]); F = np.array(F); N = T.normales(V, F); s = ((V[:m*n] - np.repeat(C, n, 0))*N[:m*n]).sum(); return V, (F if s > 0 else F[:, ::-1]), loc


# =========================================================================== manos
def garras(P, largo=.020, lados="LR", curva=.55, base=(.34, .30, .25), punta=(.045, .04, .038), gordo=1., cuales=range(5)):
    """uñas que crecieron: salen de la uña de cada dedo, se encorvan hacia la palma y terminan en punta"""
    L = []
    for l in lados:
        for i, t in enumerate(P.uñas[:5] if l == "L" else P.uñas[5:]):
            if i not in cuales: continue
            d, n = u_(t["d"]), u_(t["n"]); a, la = t["a"]*gordo, t["la"]; g = largo*(.80 if i == 0 else 1.); S = np.linspace(0, 1, 10); lg = la*.85 + g; q = np.asarray(t["p"], float) - d*la*.85 + n*a*.10
            C = q + d[None]*(lg*S*(1 - .10*S*curva))[:, None] + n[None]*(a*.34*np.sin(np.pi*np.minimum(S*1.6, 1)*.5) - curva*g*s01(S, .25, 1.)**1.4)[:, None]; V, F, loc = malla_tubo(C, n, a*(1.02 - .20*S - .74*S**3), a*(.34 + .18*np.sin(np.pi*S) - .30*S**3), 8); X = "Left" if l == "L" else "Right"; h = f"{X}Dedo{i - 1 if i else 4}" if l in P.dedos_sueltos else X + "Hand"
            L.append(pz("garra", V, F, "pua", hueso=h, loc=loc, c0=base, c1=punta, brillo=0., r=.34, esc=1.5, entera=True, plano=False))
    return L


# =========================================================================== bultos y sacos
def _esfera(c, r, semilla=0, n=(26, 17), aplasta=(1, 1, 1), bola=.05):
    from pintura import fbm
    V, F = esfera((0, 0, 0), 1., n=n[0]); V = u_(V); k = 1 + bola*2*(fbm(V.astype(np.float32) + semilla*3.1, .75, 3, semilla) - .5); return V*k[:, None]*r*np.asarray(aplasta) + np.asarray(c), F

def saco(P, c, r, W, color=(.70, .80, .20), brillo=.9, alfa=.62, dentro=9, venas=9, hacia=(0, -1, 0), aplasta=(1, 1, 1), semilla=2, cuello=True, piel=(.52, .50, .44)):
    """saco translúcido lleno de líquido que brilla: cáscara, bolsas de adentro, venas por fuera y la piel estirada de donde sale"""
    c = np.asarray(c, float); h = u_(hacia); rg = np.random.default_rng(semilla); L = []; k = dict(W=None, entera=True, plano=False)
    def pon(n, V, F, mat, **q): L.append(pz(n, V, F, mat, **{**k, "W": np.repeat(W, len(V), 0), **q}))
    V, F = _esfera(c, r, semilla, (34, 22), aplasta); pon("saco", V, F, "saco", color=color, brillo=brillo*.45, transparente=alfa, esc=1.3, celda=r*.16)
    V, F = _esfera(c + h*r*.05 + (0, 0, -r*.10), r*.52, semilla + 1, (20, 13), aplasta, .16); pon("saco_nucleo", V, F, "saco", color=tuple(min(1, x*1.25) for x in color), brillo=brillo*1.5, celda=r*.12)
    for i in range(dentro):
        d = u_(rg.normal(size=3)); d = d - h*min(0, d @ h)*1.2; q = c + u_(d)*r*rg.uniform(.48, .72)*np.asarray(aplasta); V, F = _esfera(q, r*rg.uniform(.11, .23), semilla + 5 + i, (12, 8), (1, 1, 1), .06); pon("saco_bolsa", V, F, "saco", color=tuple(min(1, x*rg.uniform(.8, 1.35)) for x in color), brillo=brillo*rg.uniform(.7, 1.6), celda=r*.10)
    e1 = u_(np.cross(h, (0, 0, 1.)) if abs(h[2]) < .9 else np.cross(h, (0, 1., 0))); e2 = np.cross(h, e1)
    for i in range(venas):                                        # venas que suben desde donde sale el saco hacia el frente
        a = 2*np.pi*i/venas + rg.uniform(-.2, .2); th = np.linspace(2.05, rg.uniform(.35, .95), 15); az = a + np.cumsum(rg.normal(0, .075, 15)); D = h[None]*np.cos(th)[:, None] + (e1[None]*np.cos(az)[:, None] + e2[None]*np.sin(az)[:, None])*np.sin(th)[:, None]; C = c + D*r*1.012*np.asarray(aplasta); V, F, _ = tubo(C, np.linspace(.0034, .0007, 15)*(r/.13)**.7, 5); pon("vena", V, F, "carne", color=(.20, .22, .10), r=.35)
        if i % 2 == 0: j = 7; b = az[j] + np.linspace(0, rg.choice([-1, 1])*.55, 9); t2 = np.linspace(th[j], th[j] - .55, 9); D = h[None]*np.cos(t2)[:, None] + (e1[None]*np.cos(b)[:, None] + e2[None]*np.sin(b)[:, None])*np.sin(t2)[:, None]; V, F, _ = tubo(c + D*r*1.012*np.asarray(aplasta), np.linspace(.0020, .0005, 9)*(r/.13)**.7, 5); pon("vena", V, F, "carne", color=(.20, .22, .10), r=.35)
    if cuello:                                                    # aro de piel estirada
        m = 34; a = np.arange(m)*2*np.pi/m; pr = np.linspace(0, 1, 7); G = np.zeros((m, 7, 3))
        for i in range(m):
            w = 1 + .07*math.sin(3*a[i] + 1) + .05*math.sin(7*a[i]); R_ = e1*math.cos(a[i]) + e2*math.sin(a[i])
            for j, t in enumerate(pr): th = 2.25 - .72*t*w; G[i, j] = c + (h*math.cos(th) + R_*math.sin(th))*r*np.asarray(aplasta)*(1.035 + .085*(1 - t)**1.5 - .030*t**3)
        V = G.reshape(-1, 3); F = np.array([t for i in range(m) for j in range(6) for p, q in [(i*7 + j, ((i + 1) % m)*7 + j)] for t in ((p, q, q + 1), (p, q + 1, p + 1))]); N = T.normales(V, F); F = F if ((V - c)*N).sum() > 0 else F[:, ::-1]; pon("piel_estirada", V, F, "carne", color=piel, r=.45, loc=np.stack([np.repeat(a, 7)*r, np.tile(pr, m), np.zeros(m*7)], 1), estirada=True, doble=True)
    return L

def bultos(P, puntos, color=(.80, .70, .22), brillo=.35, S=None, hunde=.35, alfa=None):
    """bolsas de pus que levantan la ropa: puntos = [(origen, dirección, radio)]"""
    S = S or superficie_todo(P); L = []
    for i, (o, d, r) in enumerate(puntos):
        w = pega_a(S, o, d, 0., .35)
        if w is None: continue
        q, n = w; V, F = _esfera(q + n*r*(1 - 2*hunde), r, 11 + i, (18, 12), (1, 1, 1), .05); W = np.repeat(pesos_en(S, q[None], 12), len(V), 0); L.append(pz("bulto", V, F, "saco", W=W, color=tuple(min(1, x*(.86 + .07*(i % 5))) for x in color), brillo=brillo*(1 + .5*(i % 3)), celda=r*.42, entera=True, plano=False, vena=(.42, .20, .10), **(dict(transparente=alfa) if alfa else {})))
        an = np.arange(16)*2*np.pi/16; e1 = u_(np.cross(n, (0, .3, 1.))); e2 = np.cross(n, e1); Q = q + n*r*.10 + (e1[None]*np.cos(an)[:, None] + e2[None]*np.sin(an)[:, None])*r*(.95 + .10*np.sin(an*3 + i))[:, None]; V, F, _ = tubo(np.vstack([Q, Q[:1]]), r*.13, 6, tapas=False); L.append(pz("orilla_bulto", V, F, "carne", W=np.repeat(W[:1], len(V), 0), color=(.36, .22, .17), r=.4, entera=True, plano=False))
    return L

def puas(P, puntos, c0=(.13, .15, .09), c1=(.50, 1., .10), brillo=1.6, S=None, curva=.25):
    """espinas que atraviesan la ropa: puntos = [(origen, dirección, largo, grueso)]"""
    S = S or superficie_todo(P); L = []; rg = np.random.default_rng(8)
    for o, d, lg, r in puntos:
        w = pega_a(S, o, d, 0., .35)
        if w is None: continue
        q, n = w; d = u_(u_(d)*.7 + n*.5); b = u_(np.cross(d, rg.normal(size=3))); t = np.linspace(-.12, 1, 11); C = q + d*(lg*t)[:, None] + b*(curva*lg*np.clip(t, 0, 1)**2)[:, None]; V, F, loc = malla_tubo(C, b, r*(1 - .93*np.clip(t, 0, 1)**1.15), r*(1 - .93*np.clip(t, 0, 1)**1.15), 8); L.append(pz("pua", V, F, "pua", W=np.repeat(pesos_en(S, q[None], 12), len(V), 0), loc=loc, c0=c0, c1=c1, brillo=brillo, r=.32, entera=True, plano=False))
    return L


# =========================================================================== boca
def baba(P, hilos=((-.012, .055), (.004, .085), (.014, .040)), color=(.74, .69, .60)):
    """hilos de saliva que cuelgan del labio de abajo"""
    K = P.K; k = K["k"]; b = K["ptos"]; L = []; h = "Mandibula" if P.mandibula else "Head"
    for x, lg in hilos:
        o = np.array([x*k, b["labio_b"][1] - .0005*k + abs(x)*.25, b["labio_b"][2] + .003*k]); t = np.linspace(0, 1, 9); C = o + np.stack([.002*np.sin(t*5 + x*300), -.004*np.sin(t*2.2), -lg*t], 1)*[1, k, k]; V, F, _ = tubo(C, .0007 + .0003*np.cos(t*9) + .0011*np.exp(-((t - 1)/.10)**2), 6); L.append(pz("baba", V, F, "liso", hueso=h, color=color, r=.06, entera=True, plano=False, transparente=.60))
    return L

HUESOS_LENGUA = ("Lengua1", "Lengua2", "Lengua3", "Lengua4")
def camino_lengua(P, largo=.44):
    K = P.K; b = K["ptos"]; k = K["k"]; z = K["linea_boca"][1][0] - .003*k; y = b["boca"][1]; return np.array([(0, y + .040*k, z + .004*k), (0, y + .010*k, z), (0, y - .014*k, z - .004*k), (.002, y - .030*k, z - .022*k), (.004, y - .036*k, z - .055*k), (.000, y - .034*k, z - largo*.36), (-.008, y - .030*k, z - largo*.62), (-.004, y - .034*k, z - largo*.84), (.004, y - .040*k, z - largo)])
def lengua(P, largo=.44, r=.0145):
    """lengua roja en segmentos que sale de la boca y cuelga, con un anzuelo de hueso en la punta. Se mueve con cuatro huesos"""
    Q = camino_lengua(P, largo); l = np.r_[0, np.cumsum(np.linalg.norm(np.diff(Q, axis=0), axis=1))]; n = 78; s = np.linspace(0, l[-1], n); C = PchipInterpolator(l, Q)(s); t = s/l[-1]; seg = .0135; anillo = 1 + .15*np.abs(np.sin(np.pi*s/seg))**.6 - .10; rx = r*np.interp(t, [0, .12, .5, .9, 1], [1.15, 1.25, .95, .66, .48])*anillo; V, F, loc = malla_tubo(C, np.array([0, -1., .15]), rx, rx*np.interp(t, [0, .3, 1], [.62, .74, .92]), 10); loc[:, 2] = np.r_[np.repeat(s, 10), s[-1], 0]; pl = pz("lengua_larga", V, F, "carne", color=(.60, .075, .07), r=.22, loc=loc, segmentos=seg, entera=True, plano=False, esc=1.3); ta = np.r_[np.repeat(t, 10), 1., 0.]; co = np.array([.10, .34, .60, .86]); w = np.maximum(0, 1 - np.abs(ta[:, None] - co[None])/.27); w[:, 0] = np.where(ta < co[0], 1, w[:, 0]); w[:, 3] = np.where(ta > co[3], 1, w[:, 3]); w /= w.sum(1, keepdims=True); pl["W"] = np.zeros((len(V), len(P.HUESOS)))
    for i, h in enumerate(HUESOS_LENGUA): pl["wx_" + h] = w[:, i]
    # anzuelo: una caña que baja, da la vuelta y sube hacia el frente, con su rebaba
    p = C[-1]; a = np.linspace(-.1, np.pi*1.12, 16); R_ = .026; ca = [p + (0, 0, .012), p + (0, 0, -.004), p + (0, .001, -.020), p + (0, .003, -.040)]; ar = [p + np.array([0, .003 - R_ + R_*math.cos(x), -.046 - R_*1.05*math.sin(x)]) for x in a]; H = np.array(ca + ar); f = np.linspace(0, 1, len(H)); V, F, loc = malla_tubo(H, np.array([1., 0, 0]), .0066*np.interp(f, [0, .15, .55, .9, 1], [.8, 1.15, 1., .55, .06]), .0066*np.interp(f, [0, .15, .55, .9, 1], [.8, 1.15, 1., .55, .06]), 8); L = [pl, pz("anzuelo", V, F, "hueso", hueso="Lengua4", loc=loc, entera=True, plano=False, esc=1.3)]
    q = H[-4]; d = u_(H[-1] - H[-5]); b_ = u_(np.array([0, 1., -.4])); B = np.array([q, q + b_*.006 - d*.002, q + b_*.012 - d*.010]); V, F, loc = malla_tubo(B, np.array([1., 0, 0]), np.array([.0034, .0024, .0004]), np.array([.0034, .0024, .0004]), 6); L.append(pz("rebaba", V, F, "hueso", hueso="Lengua4", loc=loc, entera=True, plano=False)); return L
def huesos_lengua(P, largo=.44):
    Q = camino_lengua(P, largo); l = np.r_[0, np.cumsum(np.linalg.norm(np.diff(Q, axis=0), axis=1))]; f = PchipInterpolator(l, Q); A = [f(x*l[-1]) for x in (.0, .22, .47, .73, 1.)]; pa = ["Mandibula" if P.mandibula else "Head", *HUESOS_LENGUA[:3]]; return [(h, pa[i], A[i], A[i + 1]) for i, h in enumerate(HUESOS_LENGUA)]


# =========================================================================== equipo del guardia
def parche(P, im, x, z, ancho, alto, cara="atras", alza=.0030, S=None, hueso=None, mat="papel", dobla=8):
    """letrero cosido o impreso que sigue la curva de la ropa. im = dibujo RGBA"""
    S = S or superficie_tronco(P); s = 1 if cara == "atras" else -1; U, V_ = np.linspace(-.5, .5, dobla + 3), np.linspace(-.5, .5, dobla); G, N = np.zeros((len(U), len(V_), 3)), np.zeros((len(U), len(V_), 3)); y = P.J["pecho"][1]
    for i, a in enumerate(U):
        for j, b in enumerate(V_):
            w = pega_a(S, (x + a*ancho*(-s), y, z + b*alto), (0, s, 0), alza); G[i, j], N[i, j] = w if w else (G[i - 1, j], N[i - 1, j])
    for k in range(3): G[..., k] = ndi.gaussian_filter(G[..., k], 1.0, mode="nearest")
    m, n = len(U), len(V_); V = G.reshape(-1, 3); F = np.array([t for i in range(m - 1) for j in range(n - 1) for a in [i*n + j] for t in ((a, a + n, a + n + 1), (a, a + n + 1, a + 1))]); q = T.normales(V, F); F = F if (q*N.reshape(-1, 3)).sum() > 0 else F[:, ::-1]; uv = np.stack(np.meshgrid(np.linspace(0, 1, m), np.linspace(0, 1, n), indexing="ij"), -1).reshape(-1, 2); return pz("parche", V, F, mat, loc=uv, dibujo=im, color=(.1, .1, .1), entera=True, plano=False, doble_cara=True, **(dict(hueso=hueso) if hueso else dict(W=pesos_en(S, V))))
def letrero(texto, w=900, h=230, fondo=(24, 26, 32), tinta=(232, 234, 236), borde=True, tam=5.2, grueso=18):
    import cv2
    im = np.zeros((h, w, 4), np.uint8); im[...] = (*fondo, 255); f = cv2.FONT_HERSHEY_DUPLEX; e = tam; tw, th = cv2.getTextSize(texto, f, e, grueso)[0]; e *= min((w*.90)/tw, (h*.62)/th); tw, th = cv2.getTextSize(texto, f, e, grueso)[0]; cv2.putText(im, texto, ((w - tw)//2, (h + th)//2), f, e, (*tinta, 255), grueso, cv2.LINE_AA)
    if borde: cv2.rectangle(im, (10, 10), (w - 10, h - 10), (*tinta, 255), 6)
    return im

def cinturon(P, z=None, ancho=.044, color=(.07, .07, .075), hebilla=True, bolsas=()):
    """cinturón ancho de equipo, con hebilla y bolsas: bolsas = [(ángulo, ancho, alto)] (0 = enfrente, 90 = su izquierda)"""
    S = superficie_todo(P); ca = P.J["cadera"]; z = z if z is not None else P.J["cad_L"][2] + .070*P.J["coronilla"][2]/1.75; a = np.arange(48)*2*np.pi/48; c = np.array([0, ca[1], z]); N = np.stack([np.sin(a), -np.cos(a), 0*a], 1); h = []
    for n in N: r = S["A"].ray_cast(Vector(c + n*.40), Vector(-n), .40); h.append((np.array(r[0]) - c) @ n if r[0] is not None else .13)
    h = ndi.gaussian_filter1d(np.array(h), 1.4, mode="wrap") + .0025; Q = c + N*h[:, None]; W = np.zeros((1, 15)); W[0, P.HUESOS.index("LowerTorso")] = 1; k = dict(hueso="LowerTorso", color=color, entera=True, plano=False); L = [O.banda(Q, N, np.array([0, 0, 1.]), ancho, .0050, "cinturon", "cuero", **k)]
    def sobre(g, extra): g = np.radians(g) % (2*np.pi); n = np.array([math.sin(g), -math.cos(g), 0]); r = float(np.interp(g, np.r_[a, 2*np.pi], np.r_[h, h[0]])); la = np.array([math.cos(g), math.sin(g), 0]); return Matrix(np.vstack([np.column_stack([la, np.array([0, 0, 1.]), n, c + n*(r + extra)]), [0, 0, 0, 1]]).tolist())
    if hebilla: L += en([pz("hebilla", *caja((.050, ancho*1.12, .006), .0018, 2), "metal", color=(.55, .55, .57), oxido=.10), pz("hebilla", *caja((.030, ancho*.62, .0075), .0015, 1), "cuero", color=color)], sobre(0, .0058), "LowerTorso", entera=True)
    for g, w, al in bolsas: L += en([pz("bolsita", *caja((w, al, .034), .007, 2, (0, -al*.18, 0)), "lona", color=tuple(x*1.35 for x in color)), pz("tapa_bolsita", *caja((w*1.04, al*.42, .038), .006, 2, (0, al*.14, .0012)), "lona", color=tuple(x*1.6 for x in color)), pz("broche", *cil((0, al*.0, .019), (0, al*.0, .0235), .0048, n=12), "metal", color=(.45, .45, .47))], sobre(g, .020), "LowerTorso", entera=True)
    P.sobre_cinturon = sobre; return L
def macana_colgada(P, g=-78):
    """la macana metida en su aro del cinturón"""
    M = P.sobre_cinturon(g, .024) @ Matrix.Rotation(math.radians(8), 4, "Z"); L = [pz("macana", *torno([(.0145, .085), (.0165, .083), (.0165, .015), (.0145, .010), (.0145, -.30), (.0125, -.32), (.004, -.324)], 16), "goma", color=(.055, .055, .06)), pz("aro_macana", *aro(.0205, .0034, 20, 6), "cuero", color=(.08, .08, .085))]; L += [pz("macana_mango", *cil((0, .0145, .060), (0, .085, .060), .0125, n=14), "goma", color=(.055, .055, .06))]
    return en([mueve(p, Matrix.Rotation(math.radians(-90), 4, "X")) for p in L], M, "LowerTorso", entera=True)

def casco_motin(P, visera="abajo", color=(.085, .125, .27), sube=.021, texto="SEGURIDAD"):
    """casco antidisturbios con careta de plástico. visera: "abajo", "arriba" (se le ve la cara) o "rota" (a medias, con un pedazo menos y estrellada)"""
    from pintura import fbm
    K = P.K; k = K["k"]; cc = K["centro_craneo"]; pos = O._casco(P, sube); n, m = 48, 15; az = (np.arange(n) - n/2)*2*np.pi/n; e0 = lambda a: np.interp(abs(a), [0, .75, 1.05, 1.35, 1.9, 2.4, np.pi], [.30, .22, -.02, -.42, -.50, -.60, -.62]); G, D = np.zeros((m, n, 3)), np.zeros((m, n, 3))
    for j in range(n):
        for i in range(m): el = e0(az[j]) + (np.pi/2 - e0(az[j]))*(i/(m - 1))*.985; G[i, j], D[i, j] = pos(az[j], el)
    r = np.linalg.norm(G - cc, axis=-1); r = np.minimum(r, np.median(r)*1.16); r = ndi.gaussian_filter(r, (1.8, 2.4), mode=("nearest", "wrap")); r = np.maximum(r, ndi.gaussian_filter(r, (4, 5), mode=("nearest", "wrap"))); G = cc + D*r[..., None]
    def cupula(G, n_, mat, **q): V = np.vstack([G.reshape(-1, 3), G[-1].mean(0)[None]]); F = np.array([t for i in range(m - 1) for j in range(n) for a, b in [(i*n + j, i*n + (j + 1) % n)] for t in ((a, b, b + n), (a, b + n, a + n))] + [((m - 1)*n + j, (m - 1)*n + (j + 1) % n, m*n) for j in range(n)]); N = T.normales(V, F); s = ((V - cc)*N).sum() > 0; return pz(n_, V, F if s == q.pop("fuera", True) else F[:, ::-1], mat, **q)
    k_ = dict(hueso="Head", entera=True, plano=False); L = [cupula(G, "casco", "pintado", color=color, r=.34, golpes=.35, abajo=(.30, .31, .33), metal_abajo=.1, esc=1.2, **k_), cupula(cc + D*(r[..., None] - .0065), "casco_dentro", "lona", color=(.05, .05, .055), fuera=False, **k_)]
    E = G[0]; V, F, _ = tubo(np.vstack([E - D[0]*.003, E[:1] - D[0][:1]*.003]), .0050, 7, tapas=False); L.append(pz("orilla_casco", V, F, "goma", color=(.05, .05, .055), **k_))
    # careta: lámina curva que gira en dos pernos arriba de las orejas
    h = cc + np.array([0, -.012*k, .030*k]); zb, za = K["menton"][2] - .022*k, cc[2] + .062*k; Ry = (cc[1] - K["ptos"]["punta"][1]) + .030*k; Rx = float(np.abs(G[:, :, 0]).max()) + .010; A = np.linspace(-1.42, 1.42, 31); Z_ = np.linspace(0, 1, 16); Q = np.zeros((31, 16, 3))
    for i, a in enumerate(A):
        for j, t in enumerate(Z_): z = za + (zb - za)*t; q = 1 - .10*t**2*math.cos(a) + .012*(1 - t); Q[i, j] = (Rx*math.sin(a)*(1 - .05*t), cc[1] - .004 - Ry*math.cos(a)*q, z + (.030*k*(1 - math.cos(a)))*(1 if t < .5 else -.0) - .010*k*math.sin(np.pi*t))
    gi = {"abajo": 0, "arriba": -74, "rota": -10}[visera]; M = np.array(Matrix.Rotation(math.radians(gi), 3, "X")); gira = lambda X: (X - h) @ M.T + h
    N = np.cross(np.gradient(Q, axis=0), np.gradient(Q, axis=1)); N = u_(N); N = N*np.sign((N*(Q - cc)).sum()); V, F, _, uv = tapete(Q, N, .0032)
    if visera == "rota":                                          # le falta un pedazo de abajo, con orilla astillada
        o_ = Q[9, 13]; ce = V[F].mean(1); d = np.linalg.norm(ce - o_, axis=1); an = np.arctan2(ce[:, 2] - o_[2], ce[:, 0] - o_[0]); F = F[d > .058*k*(1 + .32*np.sin(an*3 + 1) + .22*np.sin(an*7) + .12*np.sin(an*13))]
    L.append(pz("careta", gira(V), F, "careta", color=(.78, .87, .93), r=.05, transparente=.24, loc=np.c_[uv[:, :2], 0*uv[:, 0]] if uv.shape[1] == 2 else uv, rota=visera == "rota", **k_))
    b = Q[:, 0]; g = Q[:, :3].copy(); g[:, 1] = g[:, 0] + (Q[:, 1] - Q[:, 0])*.9; V, F, _, _ = tapete(np.stack([Q[:, 0] + N[:, 0]*.001 + (0, 0, .004), Q[:, 1] + N[:, 1]*.001], 1), np.repeat(N[:, :1], 2, 1), .0055); L.append(pz("marco_careta", gira(V), F, "plastico", color=(.06, .06, .065), r=.4, **k_))
    for s in (1, -1): o = np.array([s*(Rx + .001), h[1], h[2]]); V, F = cil(o - (s*.008, 0, 0), o + (s*.007, 0, 0), .017*k, n=22); L.append(pz("perno_careta", V, F, "plastico", color=(.05, .05, .055), **k_)); V, F = cil(o + (s*.006, 0, 0), o + (s*.0095, 0, 0), .0075*k, n=14); L.append(pz("perno_careta", V, F, "metal", color=(.55, .55, .57), oxido=.2, **k_))
    if texto:                                                     # letrero en la parte de atrás
        J_ = [j for j in range(n) if abs(abs(az[j]) - np.pi) < .75]; J_ = sorted(J_, key=lambda j: (az[j] % (2*np.pi))); X = np.stack([np.stack([G[i, j] + D[i, j]*.0012 for i in (4, 5, 6)]) for j in J_]); a_, b_ = len(J_), 3; V = X.reshape(-1, 3); F = np.array([t for i in range(a_ - 1) for j in range(b_ - 1) for q in [i*b_ + j] for t in ((q, q + b_, q + b_ + 1), (q, q + b_ + 1, q + 1))]); q = T.normales(V, F); F = F if ((V - cc)*q).sum() > 0 else F[:, ::-1]; uv = np.stack(np.meshgrid(np.linspace(0, 1, a_), np.linspace(0, 1, b_), indexing="ij"), -1).reshape(-1, 2); L.append(pz("parche", V, F, "papel", loc=uv, dibujo=letrero(texto, 900, 170, tuple(int(x*255) for x in color), borde=False), color=color, **k_))
    return L
