"""Motor de los escenarios: piezas con bordes biselados, texturas, piezas repetidas y rótulos.

Se dibuja en metros, Z hacia arriba, el frente mira hacia -Y. Cada pieza va a un grupo (piso, muros, techo, muebles…) y
a un material; al final hay una malla por grupo y material llamada «grupo_material» (el visor esconde «techo…» y
«lamparas…» por ese nombre). Las piezas repetidas (butacas, casilleros, coches) se modelan una vez con `pieza` y se
guardan como copias, así el detalle no pesa. Aquí no se usa Blender: solo se arman los triángulos (ver luz.py y glb.py).
"""
import math, random, zlib
import numpy as np
import texturas

RAD = math.pi/180


def hexa(h):
    return tuple(int(h[i:i + 2], 16)/255 for i in (0, 2, 4))


class Mat:
    """color sRGB; rug = rugosidad media; tex = textura (None: sin imagen); neutra: la textura es casi blanca y pinta el color."""
    def __init__(s, color="ffffff", rug=None, metal=0.0, alfa=1.0, emi=0.0, tex=None, veta=False, doble=False, mascara=False, brillo=0.0):
        s.color = hexa(color) if isinstance(color, str) else color
        s.rug, s.metal, s.alfa, s.emi, s.tex, s.veta, s.doble, s.mascara = rug, metal, alfa, emi, tex, veta, doble, mascara; s.brillo = brillo       # brillo: luz propia tenue con su misma textura (plafones)


def P(c, rug=.45): return Mat(c, rug, tex="neutro_plastico")
def T(c): return Mat(c, .95, tex="neutro_tela")
def PM(c, rug=.45): return Mat(c, rug, .15, tex="neutro_pintado")
def ME(c, rug=.32): return Mat(c, rug, .9, tex="neutro_metal")


MATS = {
    # pisos, muros y techos
    **{k: Mat(tex=k) for k in ("loseta", "loseta_oscura", "adoquin", "concreto", "concreto_oscuro", "asfalto", "duela", "madera_piso", "pared", "paneles",
                                "ladrillo", "block_rojo", "azulejo", "plafon", "pasto", "tierra", "corteza", "corcho")},
    "pared": Mat(tex="pared", brillo=.07), "madera": Mat(tex="madera", veta=True), "madera_clara": Mat(tex="melamina", veta=True),
    "lamina": Mat(tex="lamina", metal=.22), "tragaluz": Mat("e3ecee", .5, 0, 1, 0, tex="lamina", brillo=.60), "lamina_oxido": Mat(tex="lamina_oxido", metal=.15),
    "techo": Mat(tex="plafon", brillo=.20), "exterior": Mat(tex="exterior", emi=.92), "pared_gris": Mat(tex="paneles"), "pared_azul": Mat("9fb4c8", tex="pared"),
    "fachada": Mat("fff9e6", tex="pared", brillo=.16), "pared_verde": Mat("cfdccb", tex="pared"), "pared_clinica": Mat("f8fdff", tex="pared", brillo=.17),
    "zoclo": P("4a5560", .55), "corte": Mat("2b3036", .9), "azotea": Mat("c9745c", tex="concreto"), "vidrio_oscuro": Mat(tex="reflejo", rug=.14, brillo=.42), "persiana": P("cfc8b6", .7), "malla": Mat("ffffff", .6, .3, .99, tex="malla", doble=True), "pared_talleres": Mat("d9a79a", tex="pared"),
    "pintura_blanca": P("e9e8e2", .7), "pintura_amarilla": P("dca92a", .7), "pintura_roja": P("a8322a", .7),
    # metales
    "acero": ME("b9bdc1", .34), "aluminio": ME("c9ccce", .38), "cromo": ME("dfe2e5", .16), "fierro": Mat("2c2d30", .5, .5, tex="neutro_pintado"),
    "oxido": Mat("6b4a35", .85, .3, tex="neutro_pintado"), "metal_casillero": PM("6d8fb3"), "metal_gris": PM("8d969c"), "metal_verde": PM("3f6b4c"), "metal_mampara": PM("86a39b"),
    "metal_blanco": PM("d9dcda"), "metal_rojo": PM("a3271f"), "metal_amarillo": PM("d9a520"), "metal_azul": PM("2f5b8f"), "metal_negro": PM("26282b"), "pintura_auto": PM("ffffff"),
    # plásticos, tela, papel
    "negro": P("202124", .5), "cubierta_negra": P("232528", .28), "plastico_blanco": P("e6e6e1"), "plastico_gris": P("7d8286"), "plastico_rojo": P("b3261e"),
    "plastico_azul": P("2b5da1"), "plastico_verde": P("2f7a45"), "plastico_naranja": P("e07a1f"), "plastico_amarillo": P("e8b423"), "plastico_beige": P("d2c8ae"),
    "butaca_amarilla": P("e3ae27", .42), "goma": P("2b2b2c", .9), "ceramica": P("eef0ee", .12), "carton": P("b08a5c", .95), "papel": P("eeeae0", .95), "yeso": P("e4e1d8", .9),
    "tela_blanca": T("e9e8e4"), "tela_azul": T("33507e"), "tela_roja": T("8e2323"), "tela_negra": T("2a2a2e"), "tela_gris": T("70757b"), "tela_naranja": T("e0701c"), "tela_verde": T("4d6b45"),
    **{f"libro{i}": P(c, .7) for i, c in enumerate(("8a2f2c", "2c4a7c", "3c6b48", "b98f35", "5c3a63", "c9c2ae", "2b2d33"))},
    # vidrio, luz y otros
    "vidrio": Mat("a9c3cc", .06, 0, .20), "vidrio_esmerilado": Mat("dfe8ea", .5, 0, .72), "vidrio_auto": Mat("23303a", .08, 0, .82), "espejo": Mat("c3cdd2", .06, .95),
    "luz": Mat("fff6e2", .5, 0, 1, 1.0), "luz_apagada": P("cfd2d0", .4), "verde_salida": Mat("38d66b", .4, 0, 1, .9), "rojo_luz": Mat("ff3a26", .4, 0, 1, .9), "azul_luz": Mat("4aa8ff", .4, 0, 1, .9),
    "luz_verde": Mat("8dffb0", .5, 0, 1, .9), "oscuro": Mat("0a0b0d", 1.0), "follaje": Mat(tex="hojas", rug=.85, mascara=True),
    "hojarasca": Mat(rug=.9, tex="@calcas", alfa=.99), "rotulos": Mat(rug=.6, tex="@rotulos"), "pantallas": Mat(rug=.25, tex="@rotulos", emi=.55),
    "calcas": Mat(rug=.95, tex="@calcas", alfa=.99), "sangre": Mat(rug=.6, tex="@calcas", alfa=.99), "sombra": Mat("000000", 1.0, tex="@sombra", alfa=.99),
    "liquido_verde": Mat("7fd08a", .1, 0, .7), "liquido_azul": Mat("4f9be0", .1, 0, .75), "liquido_ambar": Mat("d79a3a", .1, 0, .75),
}
MUNDO = {"piso", "muros", "techo", "fachada", "estructura", "terreno"}      # grupos con la textura alineada al mundo


# ------------------------------------------------------------------ matrices
def tras(x=0, y=0, z=0):
    M = np.eye(4); M[:3, 3] = (x, y, z); return M


def giro(rx=0, ry=0, rz=0):
    """Euler XYZ en grados (como Blender)."""
    a, b, c = rx*RAD, ry*RAD, rz*RAD
    X = np.array([[1, 0, 0], [0, math.cos(a), -math.sin(a)], [0, math.sin(a), math.cos(a)]])
    Y = np.array([[math.cos(b), 0, math.sin(b)], [0, 1, 0], [-math.sin(b), 0, math.cos(b)]])
    Z = np.array([[math.cos(c), -math.sin(c), 0], [math.sin(c), math.cos(c), 0], [0, 0, 1]])
    M = np.eye(4); M[:3, :3] = Z @ Y @ X; return M


def norm(v):
    return v/np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-12)


def orientar(V, Nn, F):
    """voltea los triángulos cuyo giro no coincide con sus normales y quita los degenerados."""
    F = np.asarray(F, np.int64).reshape(-1, 3)
    a, b, c = V[F[:, 0]], V[F[:, 1]], V[F[:, 2]]
    g = np.cross(b - a, c - a); m = Nn[F].sum(1); s = (g*m).sum(1)
    F = np.where((s < 0)[:, None], F[:, [0, 2, 1]], F)
    return F[np.linalg.norm(g, axis=1) > 1e-10]


class Malla:
    def __init__(s): s.v, s.n, s.uv, s.c, s.f, s.k, s.t = [], [], [], [], [], 0, 0
    def mas(s, V, Nn, UV, C, F):
        s.v.append(V); s.n.append(Nn); s.uv.append(UV); s.c.append(C); s.f.append(F + s.k); s.k += len(V); s.t += len(F)
    def junta(s):
        return tuple(np.concatenate(x) for x in (s.v, s.n, s.uv, s.c, s.f))


class Escenario:
    def __init__(s, nombre="", movil=False):
        s.nombre, s.movil = nombre, movil
        s.M = {}                 # (grupo, material) -> Malla
        s.T = np.eye(4)
        s.marcas = {}; s.protos, s.copias = {}, {}          # piezas repetidas: clave -> Escenario; clave -> [(matriz, tono)]
        s.sueltos = []           # (nombre, Escenario, origen, animaciones)
        s.rot, s.cal = {}, {}    # imágenes de rótulos y calcas: clave -> PIL
        s.sombras = []           # pisos con sombra de contacto horneada: (x0, y0, x1, y1, z, px)
        s.luz = dict(cielo=1.0, lamparas=3.0, sol=0.0)
        s.paso = .55             # tamaño máximo de cuadro en superficies grandes (para que la luz horneada tenga dónde ir)
        s.fino = True            # False: sin biseles ni curvas finas (cosas que se ven de lejos)
        s.r = random.Random(zlib.crc32(nombre.encode()))
        s.raiz = s

    # ---------------------------------------------------------------- acomodo
    def en(s, x=0, y=0, z=0, rz=0, espejo=False, rx=0, ry=0):
        class _C:
            def __enter__(c):
                c.a = s.T.copy(); M = tras(x, y, z) @ giro(rx, ry, rz)
                if espejo: M = M @ np.diag([-1., 1, 1, 1])
                s.T = s.T @ M; return s
            def __exit__(c, *a): s.T = c.a
        return _C()

    def burdo(s):
        class _C:
            def __enter__(c): c.a = s.fino; s.fino = False
            def __exit__(c, *a): s.fino = c.a
        return _C()

    def pieza(s, clave, fn, tono=None, marca=None):
        """Pieza repetida: fn(E) la dibuja en el origen una sola vez; aquí se coloca una copia en la posición actual."""
        if not s.fino: clave += "|b"
        if s.raiz is not s: fn(s); return          # dentro de otra pieza se dibuja directo
        R = s.raiz; Z = np.diag([-1., 1, 1, 1]); esp = np.linalg.det(s.T[:3, :3]) < 0
        if esp: clave += "|e"                    # en un cuarto espejo la pieza se modela ya volteada
        if clave not in R.protos:
            e = Escenario(clave, s.movil); e.raiz = R; e.paso = 9; e.fino = s.fino; e.T = Z.copy() if esp else e.T; e.r = random.Random(zlib.crc32(clave.encode())); R.protos[clave] = e; fn(e)
        if marca: R.marcas.setdefault(clave, []).append(marca)      # qué material es el color de esta copia (para Roblox)
        R.copias.setdefault(clave, []).append((s.T @ Z if esp else s.T.copy(), tono))

    def suelto(s, nombre, construir, origen=(0, 0, 0), anim=()):
        """Parte que se mueve. anim: [(nombre, "rot"|"pos", [(seg, valor)])]; rot en radianes; pos absoluta."""
        e = Escenario(nombre, s.movil); e.raiz = s.raiz; e.paso = 9; construir(e)
        s.sueltos.append((nombre, e, origen, list(anim)))

    # ---------------------------------------------------------------- salida de cada pieza
    def _pon(s, grupo, mat, V, Nn, F, L=None, uv=None, tono=None, uvtal=False):
        V = np.asarray(V, float); Nn = norm(np.asarray(Nn, float)); T_ = s.T if L is None else s.T @ L
        F = orientar(V, Nn, F)
        if not len(F): return
        W = V @ T_[:3, :3].T + T_[:3, 3]
        NW = norm(Nn @ np.linalg.inv(T_[:3, :3]))
        esp = np.linalg.det(T_[:3, :3]) < 0
        if esp: F = F[:, [0, 2, 1]]
        m = MATS[mat]
        if tono is None:
            tono = 1.0 if grupo in MUNDO or m.tex in ("@rotulos", "@calcas") else 1 - s.r.random()*.09
        if uv is None:
            e = texturas.TABLA[m.tex][1] if m.tex and m.tex in texturas.TABLA else 1.0
            mundo = grupo in MUNDO and not m.veta
            A, B = (W, NW) if mundo else (V, Nn)
            ax = np.abs(B).argmax(1)
            U = np.empty((len(V), 2))
            for k, (i, j) in enumerate(((1, 2), (0, 2), (0, 1))):
                q = ax == k; U[q, 0] = A[q, i]; U[q, 1] = A[q, j]
            if m.veta:                        # la veta corre a lo largo de la pieza
                L3 = np.ptp(V, axis=0); lar = int(L3.argmax())
                for k in range(3):
                    q = ax == k; o = [i for i in range(3) if i != k]
                    if lar in o: U[q, 0] = V[q, lar]; U[q, 1] = V[q, [i for i in o if i != lar][0]]
            if not mundo: U += (s.r.random()*7, s.r.random()*7)
            uv = U/e
        else:
            uv = np.asarray(uv, float)
            if esp and uvtal: uv = np.stack([1 - uv[:, 0], uv[:, 1]], 1)       # los letreros no salen al revés en un cuarto espejo
        C = np.tile(np.atleast_1d(np.asarray(tono, float)), (len(V), 1)) if np.ndim(tono) else np.full((len(V), 3), float(tono))
        if C.shape[1] == 1: C = np.repeat(C, 3, 1)
        s.M.setdefault((grupo, mat), Malla()).mas(W, NW, uv, C, F)

    # ---------------------------------------------------------------- cajas
    def caja(s, grupo, mat, tam, pos, rot=(0, 0, 0), bisel=None, sin="", tono=None):
        """Caja con bordes biselados (los biseles no cuestan vértices). sin: caras que no se ven y se quitan, p. ej. "-z +y"."""
        tam = np.abs(np.array(tam, float)); mn = tam.min(); h = tam/2
        if bisel is None: bisel = 0 if (grupo in MUNDO or not s.fino or mn < .008) else min(.010, mn*.22)
        if s.movil and mn < .035: bisel = 0
        b = min(bisel, mn*.45)
        ej = []
        for k in range(3):
            n = max(1, math.ceil((tam[k] - 2*b)/s.paso)) if tam[k] > s.paso*1.25 else 1
            ej.append(np.linspace(-h[k] + b, h[k] - b, n + 1))
        quita = set(sin.split()); V, Nn, F, k0 = [], [], [], 0; idx = {}
        for k in range(3):
            i, j = [q for q in range(3) if q != k]
            for sg, nom in ((-1, "-"), (1, "+")):
                if nom + "xyz"[k] in quita: continue
                a, c = np.meshgrid(ej[i], ej[j], indexing="ij"); p = np.zeros(a.shape + (3,)); p[..., i] = a; p[..., j] = c; p[..., k] = sg*h[k]
                n = np.zeros_like(p); n[..., k] = sg
                I = np.arange(a.size).reshape(a.shape) + k0; k0 += a.size; idx[(k, sg)] = I
                V.append(p.reshape(-1, 3)); Nn.append(n.reshape(-1, 3)); F += cuadros(I)
        if b > 0:
            for k in range(3):                    # aristas paralelas al eje k
                i, j = [q for q in range(3) if q != k]
                for si in (-1, 1):
                    for sj in (-1, 1):
                        A, B = idx.get((i, si)), idx.get((j, sj))
                        if A is None or B is None: continue
                        # en la cara i los índices van por (ejes distintos de i, en orden)
                        A = A if [q for q in range(3) if q != i][0] == k else A.T
                        B = B if [q for q in range(3) if q != j][0] == k else B.T
                        la = A[:, -1 if sj > 0 else 0]; lb = B[:, -1 if si > 0 else 0]
                        F += [(la[t], la[t + 1], lb[t + 1]) for t in range(len(la) - 1)] + [(la[t], lb[t + 1], lb[t]) for t in range(len(la) - 1)]
            for sx in (-1, 1):
                for sy in (-1, 1):
                    for sz in (-1, 1):
                        X, Y, Z = idx.get((0, sx)), idx.get((1, sy)), idx.get((2, sz))
                        if X is None or Y is None or Z is None: continue
                        q = lambda t: -1 if t > 0 else 0
                        F.append((X[q(sy), q(sz)], Y[q(sx), q(sz)], Z[q(sx), q(sy)]))
        if not V: return
        s._pon(grupo, mat, np.concatenate(V), np.concatenate(Nn), F, tras(*pos) @ giro(*rot), tono=tono)

    def entre(s, grupo, mat, a, b, grosor, alto=None, tono=None):
        a, b = np.array(a, float), np.array(b, float); d = b - a; L = np.linalg.norm(d)
        s.caja(grupo, mat, (L, grosor, alto or grosor), (a + b)/2, (0, -math.degrees(math.atan2(d[2], math.hypot(d[0], d[1]))), math.degrees(math.atan2(d[1], d[0]))), tono=tono)

    def bloque_redondo(s, grupo, mat, tam, pos, r, rot=(0, 0, 0), seg=3, tono=None):
        """Caja con esquinas redondas y suaves (cojines, tableros de coche, mochilas)."""
        if s.movil or not s.fino: seg = min(seg, 2)
        tam = np.array(tam, float); h = tam/2; r = min(r, h.min()*.999); ang = np.linspace(-1, 1, 2*seg + 1)*math.pi/4
        t = np.tan(ang); V, Nn, F, k0 = [], [], [], 0
        for k in range(3):
            i, j = [q for q in range(3) if q != k]
            # rejilla: la parte curva a cada lado y el centro plano
            li = np.concatenate([t[:seg + 1], t[seg:]]); ci = np.concatenate([-np.ones(seg + 1), np.ones(seg + 1)])
            for sg in (-1, 1):
                a, c = np.meshgrid(np.arange(len(li)), np.arange(len(li)), indexing="ij"); d = np.zeros(a.shape + (3,)); o = np.zeros_like(d)
                d[..., k] = sg; d[..., i] = li[a]; d[..., j] = li[c]; d = norm(d)
                o[..., k] = sg*(h[k] - r); o[..., i] = ci[a]*(h[i] - r); o[..., j] = ci[c]*(h[j] - r)
                I = np.arange(a.size).reshape(a.shape) + k0; k0 += a.size
                V.append((o + d*r).reshape(-1, 3)); Nn.append(d.reshape(-1, 3)); F += cuadros(I)
        s._pon(grupo, mat, np.concatenate(V), np.concatenate(Nn), F, tras(*pos) @ giro(*rot), tono=tono)

    # ---------------------------------------------------------------- redondos
    def lados(s, r, minimo=6):
        n = 6 if r < .013 else 8 if r < .03 else 12 if r < .09 else 16 if r < .25 else 22 if r < .8 else 32 if r < 2.5 else 44
        if s.movil or not s.fino: n = max(5, int(n*.62))
        return max(n, minimo)

    def cilindro(s, grupo, mat, r, alto, pos, rot=(0, 0, 0), lados=None, r2=None, bisel=None, sin="", tono=None):
        r2 = r if r2 is None else r2; R = max(r, r2); b = min(.008, alto*.2, min(r, r2)*.25) if bisel is None else bisel
        if not s.fino or R < .012 or (s.movil and R < .05): b = 0
        pf = [] if "-z" in sin else [(0, -alto/2), (max(r - b, 0), -alto/2)]
        if b and pf: pf.append(None)
        c = [(r, -alto/2 + b), (r2, alto/2 - b)]; t = [] if "+z" in sin else [(max(r2 - b, 0), alto/2), (0, alto/2)]
        s.torno(grupo, mat, [pf, c, t], pos, rot, lados or s.lados(R), cose=b > 0, tono=tono)

    def torno(s, grupo, mat, perfil, pos=(0, 0, 0), rot=(0, 0, 0), lados=None, cose=False, tono=None, vuelta=360, suave=40):
        """Pieza de torno. perfil: [(radio, z), …] de abajo hacia arriba por fuera; las esquinas fuertes quedan marcadas.
        También acepta tramos ya separados [[…], […]]; cose=True une tramos vecinos con el bisel."""
        if perfil and isinstance(perfil[0], tuple):
            tr, act = [], [perfil[0]]
            for q in range(1, len(perfil)):
                act.append(perfil[q])
                if q < len(perfil) - 1:
                    d1 = np.subtract(perfil[q], perfil[q - 1]); d2 = np.subtract(perfil[q + 1], perfil[q])
                    a = abs((math.degrees(math.atan2(d2[1], d2[0]) - math.atan2(d1[1], d1[0])) + 180) % 360 - 180)
                    if a > suave: tr.append(act); act = [perfil[q]]
            tr.append(act)
        else: tr = [[p for p in t if p is not None] for t in perfil if t]
        R = max(p[0] for t in tr for p in t); n = lados or s.lados(R); an = np.linspace(0, vuelta*RAD, n + 1); co, se = np.cos(an), np.sin(an)
        V, Nn, F, UV, k0, orillas = [], [], [], [], 0, []
        esc = 1.0; m = MATS[mat]
        if m.tex and m.tex in texturas.TABLA: esc = texturas.TABLA[m.tex][1]
        for t in tr:
            p = np.array(t, float); d = np.gradient(p, axis=0) if len(p) > 1 else np.zeros_like(p)
            nn = norm(np.stack([d[:, 1], -d[:, 0]], 1)); q = len(p)
            v = np.stack([p[:, 0, None]*co, p[:, 0, None]*se, np.repeat(p[:, 1, None], n + 1, 1)], -1)
            w = np.stack([nn[:, 0, None]*co, nn[:, 0, None]*se, np.repeat(nn[:, 1, None], n + 1, 1)], -1)
            larg = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]) if q > 1 else [0]
            plano = q > 1 and abs(p[-1, 1] - p[0, 1]) < 1e-6
            if plano: u = v[..., :2]/esc
            else: u = np.stack([np.repeat((an*max(R, .02))[None], q, 0), np.repeat((p[0, 1] + np.array(larg))[:, None], n + 1, 1)], -1)/esc
            I = np.arange(q*(n + 1)).reshape(q, n + 1) + k0; k0 += I.size
            V.append(v.reshape(-1, 3)); Nn.append(w.reshape(-1, 3)); UV.append(u.reshape(-1, 2)); F += cuadros(I)
            if cose and orillas: F += cuadros(np.stack([orillas[-1], I[0]]))
            orillas.append(I[-1])
        o = np.array((s.r.random()*5, s.r.random()*5)) if grupo not in MUNDO else 0
        s._pon(grupo, mat, np.concatenate(V), np.concatenate(Nn), F, tras(*pos) @ giro(*rot), uv=np.concatenate(UV) + o, tono=tono)

    def esfera(s, grupo, mat, r, pos, esc=(1, 1, 1), tono=None, rot=(0, 0, 0)):
        k = 5 if s.movil or r < .06 else 8 if r < .5 else 10
        a = np.linspace(-90, 90, k + 1)*RAD; L = tras(*pos) @ giro(*rot) @ np.diag([*esc, 1.])
        t0 = s.T; s.T = s.T @ L; s.torno(grupo, mat, [[(r*math.cos(x), r*math.sin(x)) for x in a]], lados=k*2, tono=tono); s.T = t0

    def tubo(s, grupo, mat, puntos, r, lados=None, dobla=0.0, cerrado=False, tono=None, tapas=True):
        """Tubo que sigue una línea quebrada; dobla = radio de curva en las esquinas."""
        p = [np.array(q, float) for q in puntos]
        if s.lejos and r < .03: dobla, lados, tapas = 0, 3, False
        if dobla:
            q = [] if cerrado else [p[0]]; rg = range(len(p)) if cerrado else range(1, len(p) - 1); ns = 2 if s.movil or not s.fino else 4
            for i in rg:
                a, b, c = p[i - 1], p[i], p[(i + 1) % len(p)]; la, lc = np.linalg.norm(a - b), np.linalg.norm(c - b); d = min(dobla, la*.48, lc*.48)
                A, C = b + (a - b)/la*d, b + (c - b)/lc*d
                q += [(1 - t)**2*A + 2*t*(1 - t)*b + t*t*C for t in np.linspace(0, 1, ns + 1)]
            p = q if cerrado else q + [p[-1]]
        p = np.array(p); m = len(p); n = lados or s.lados(r)
        if cerrado: d = np.roll(p, -1, 0) - np.roll(p, 1, 0)
        else: d = np.gradient(p, axis=0)
        d = norm(d); up = np.array((0, 0, 1.)) if abs(d[0][2]) < .9 else np.array((1., 0, 0))
        u = norm(np.cross(d[0], up)); aros, nors = [], []; an = np.linspace(0, 2*math.pi, n + 1); lar = 0; UV = []
        for i in range(m + (1 if cerrado else 0)):
            j = i % m; u = norm(u - d[j]*np.dot(u, d[j])); w = np.cross(d[j], u); nn = np.cos(an)[:, None]*u + np.sin(an)[:, None]*w
            if i: lar += np.linalg.norm(p[j] - p[(i - 1) % m])
            aros.append(p[j] + nn*r); nors.append(nn); UV.append(np.stack([np.full(n + 1, lar), an*max(r, .02)], 1))
        q = len(aros); I = np.arange(q*(n + 1)).reshape(q, n + 1); V = np.concatenate(aros); Nn = np.concatenate(nors); F = cuadros(I); U = np.concatenate(UV)
        if tapas and not cerrado and r > .006:
            for k, sg in ((0, -1), (q - 1, 1)):
                b = len(V); V = np.concatenate([V, aros[k][:n]]); Nn = np.concatenate([Nn, np.tile(d[0 if k == 0 else m - 1]*sg, (n, 1))]); U = np.concatenate([U, UV[k][:n]])
                F += [(b, b + t, b + t + 1) for t in range(1, n - 1)]
        e = texturas.TABLA[MATS[mat].tex][1] if MATS[mat].tex in texturas.TABLA else 1
        s._pon(grupo, mat, V, Nn, F, uv=U/e + s.r.random(), tono=tono)

    # ---------------------------------------------------------------- superficies
    @property
    def lejos(s): return s.movil and not s.fino       # celular y escenario enorme: los muebles se ven de lejos y van sencillos

    def hoja(s, grupo, mat, fn, nu=8, nv=8, grosor=0.0, pos=(0, 0, 0), rot=(0, 0, 0), tono=None, uv=None):
        """Superficie curva fn(u, v) -> (x, y, z), con grosor opcional (respaldos, telas, techos)."""
        if s.movil or not s.fino: nu, nv = max(1, round(nu*.6)), max(1, round(nv*.6))
        if s.lejos: nu, nv = min(nu, 2), min(nv, 2)
        U, W = np.meshgrid(np.linspace(0, 1, nu + 1), np.linspace(0, 1, nv + 1), indexing="ij")
        p = np.array([[fn(a, b) for a, b in zip(x, y)] for x, y in zip(U, W)], float)
        du = np.gradient(p, axis=0); dv = np.gradient(p, axis=1); nn = norm(np.cross(du, dv)); I = np.arange(p.shape[0]*p.shape[1]).reshape(p.shape[:2])
        pl = p.reshape(-1, 3); nl = nn.reshape(-1, 3); L = tras(*pos) @ giro(*rot)
        if not grosor:
            s._pon(grupo, mat, pl, nl, cuadros(I), L, tono=tono, uv=None if uv is None else np.stack([U.ravel(), W.ravel()], 1)); return
        k = len(pl); V = np.concatenate([pl, pl - nl*grosor]); N2 = np.concatenate([nl, -nl]); F = cuadros(I) + cuadros(I + k)
        for li in (I[0], I[-1], I[:, 0], I[:, -1]): F += cuadros(np.stack([li, li + k]))
        # las orillas comparten vértices: quedan redondeadas a la vista
        F = np.array(F); g = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]])
        c = pl.mean(0) - nl.mean(0)*grosor/2; cen = V[F].mean(1); m = N2[F].sum(1); amb = np.linalg.norm(m, axis=1) < 1.2
        ref = np.where(amb[:, None], cen - c, m); F = np.where(((g*ref).sum(1) < 0)[:, None], F[:, [0, 2, 1]], F)
        s._crudo(grupo, mat, V, N2, F, L, tono)

    def _crudo(s, grupo, mat, V, Nn, F, L, tono):
        global orientar
        viejo = orientar; orientar = lambda v, n, f: np.asarray(f, np.int64)
        try: s._pon(grupo, mat, V, Nn, F, L, tono=tono)
        finally: orientar = viejo

    def extrusion(s, grupo, mat, poly, fondo, pos=(0, 0, 0), rot=(90, 0, 0), bisel=.006, suave=35, tono=None, sin=""):
        """Silueta poly [(x, y)…] (contrario al reloj) con fondo a lo largo de Z local, centrada; bordes biselados."""
        p = np.array(poly, float); n = len(p)
        if (np.roll(p, -1, 0)[:, 1]*p[:, 0] - p[:, 1]*np.roll(p, -1, 0)[:, 0]).sum() < 0: p = p[::-1]
        if not s.fino or s.movil and fondo < .05: bisel = 0
        e = np.roll(p, -1, 0) - p; en = norm(np.stack([e[:, 1], -e[:, 0]], 1)); ant = np.roll(en, 1, 0); bi = norm(en + ant)
        co = np.clip((bi*en).sum(1), .35, 1); dentro = p - bi*(bisel/co)[:, None]
        tri = triangular(dentro); V, Nn, F = [], [], []; k = 0; h = fondo/2; caras = {}
        for sg, nm in ((-1, "-z"), (1, "+z")):
            if nm in sin: continue
            V.append(np.c_[dentro, np.full(n, sg*h)]); Nn.append(np.tile((0, 0, sg), (n, 1))); F += [tuple(k + np.array(t)) for t in tri]; caras[sg] = k; k += n
        hb = h - bisel
        for i in range(n):
            j = (i + 1) % n; ni = bi[i] if (en[i]*ant[i]).sum() > math.cos(suave*RAD) else en[i]; nj = bi[j] if (en[i]*en[j]).sum() > math.cos(suave*RAD) else en[i]
            V.append([(p[i, 0], p[i, 1], -hb), (p[j, 0], p[j, 1], -hb), (p[j, 0], p[j, 1], hb), (p[i, 0], p[i, 1], hb)]); Nn.append([(*ni, 0), (*nj, 0), (*nj, 0), (*ni, 0)])
            F += [(k, k + 1, k + 2), (k, k + 2, k + 3)]
            if bisel:
                for sg, a, b in ((-1, k, k + 1), (1, k + 3, k + 2)):
                    if sg in caras: F += [(a, b, caras[sg] + j), (a, caras[sg] + j, caras[sg] + i)]
            k += 4
        s._pon(grupo, mat, np.concatenate(V), np.concatenate(Nn), F, tras(*pos) @ giro(*rot), tono=tono)

    def plano(s, grupo, mat, ancho, alto, pos, rot=(90, 0, 0), uv=(0, 0, 1, 1), tono=None, clave=None, n=1):
        """Rectángulo de una cara. rot (90,0,0): parado mirando a -Y; (0,0,0): acostado mirando arriba."""
        g = np.linspace(0, 1, n + 1); a, b = np.meshgrid(g, g, indexing="ij"); a, b = a.ravel(), b.ravel()
        V = np.stack([(a - .5)*ancho, (b - .5)*alto, 0*a], 1); I = np.arange((n + 1)**2).reshape(n + 1, n + 1)
        U = np.stack([uv[0] + a*(uv[2] - uv[0]), uv[1] + b*(uv[3] - uv[1])], 1)
        if clave is not None: U = U*.996 + .002; U[:, 0] += 10*clave         # el entero dice qué imagen del atlas le toca (se acomoda al final)
        s._pon(grupo, mat, V, np.tile((0., 0, 1), (len(V), 1)), cuadros(I), tras(*pos) @ giro(*rot), uv=U, tono=tono, uvtal=False)

    def rotulo(s, grupo, imagen, clave, ancho, alto, pos, rot=(90, 0, 0), mat="rotulos", tono=1.0):
        """Imagen (letrero, hoja, pantalla) sobre un plano; `imagen` es una PIL o una función que la dibuja."""
        d = s.raiz.cal if mat in ("calcas", "sangre", "hojarasca") else s.raiz.rot
        if clave not in d: d[clave] = (len(d), imagen() if callable(imagen) else imagen)
        esp = np.linalg.det(s.T[:3, :3]) < 0
        s.plano(grupo, mat, ancho, alto, pos, rot, uv=(1, 0, 0, 1) if esp and mat in ("rotulos", "pantallas") else (0, 0, 1, 1), tono=tono, clave=d[clave][0])

    def sombra(s, x0, y0, x1, y1, z=0.0, px=640, dz=.004, hueco=None):
        """Pide sombra de contacto horneada para un piso (rectángulo en coordenadas del escenario)."""
        s.raiz.sombras.append((x0, y0, x1, y1, z + dz, px))

    # ---------------------------------------------------------------- cuentas
    def triangulos(s):
        return sum(m.t for m in s.M.values()) + sum(p.triangulos()*len(s.copias[k]) for k, p in s.protos.items()) + sum(e.triangulos() for _, e, _, _ in s.sueltos)


def cuadros(I):
    a, b, c, d = I[:-1, :-1].ravel(), I[1:, :-1].ravel(), I[1:, 1:].ravel(), I[:-1, 1:].ravel()
    return list(map(tuple, np.concatenate([np.stack([a, b, c], 1), np.stack([a, c, d], 1)])))


def triangular(p):
    """recorta orejas (polígonos simples, contrario al reloj)."""
    idx = list(range(len(p))); T = []
    cr = lambda a, b, c: (b[0] - a[0])*(c[1] - a[1]) - (b[1] - a[1])*(c[0] - a[0])
    vueltas = 0
    while len(idx) > 3 and vueltas < 4000:
        for k in range(len(idx)):
            vueltas += 1
            i, j, l = idx[k - 1], idx[k], idx[(k + 1) % len(idx)]; a, b, c = p[i], p[j], p[l]
            if cr(a, b, c) <= 1e-12: continue
            if any(cr(a, b, p[q]) > 1e-12 and cr(b, c, p[q]) > 1e-12 and cr(c, a, p[q]) > 1e-12 for q in idx if q not in (i, j, l)): continue
            T.append((i, j, l)); idx.pop(k); break
        else: break
    if len(idx) >= 3: T += [(idx[0], idx[q], idx[q + 1]) for q in range(1, len(idx) - 1)]
    return T


def unir(e):
    """junta mallas y copias de un Escenario suelto en {(grupo, mat): (V, N, UV, C, F)}"""
    return {k: m.junta() for k, m in e.M.items()}


def transformar(A, M, tono=None):
    V, Nn, UV, C, F = A
    V = V @ M[:3, :3].T + M[:3, 3]; Nn = norm(Nn @ np.linalg.inv(M[:3, :3]))
    if np.linalg.det(M[:3, :3]) < 0: F = F[:, [0, 2, 1]]
    if tono is not None: C = C*np.asarray(tono)
    return V, Nn, UV, C, F
