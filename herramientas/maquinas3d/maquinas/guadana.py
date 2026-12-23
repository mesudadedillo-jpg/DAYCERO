"""El Arañoide con guadañas (parte 1.6 del libro): dos guadañas encadenadas a las patas de enfrente.
AranoideGuadanas hereda todo del Arañoide y solo agrega las guadañas, su guardia y sus tres ataques."""
import os, pickle
import bpy, numpy as np, cv2
from .piezas import Malla, Calidad, T, Rot, tubo, torno, loft, prisma, rect, eslabon, cadena, camino, tornillo
from .pata import Pata, LP
from .aranoide import Aranoide, nodo, MATS
from .movimientos import Movimientos, PATAS, s01, curva
from . import horneado as H, material
from .horneado import fbm, paso, rayones, rellena, srgb, normal_de_altura

FRENTE = ('pata_izq_1', 'pata_der_1')
CIERRE = -9.                                               # cuánto aprieta la pinza el mango (grados por dedo)
MANGO = 730.                                               # hasta dónde sale el mango desde el eje de la pinza (mm)
MATG = ['hoja', 'filo', 'madera', 'cinta', 'herraje', 'cadena']


class Guadana:
    """en el marco de la pinza: x = hacia la punta de la pata, y = arriba, z = hacia adentro (la hoja sale hacia +z)"""
    @staticmethod
    def hoja(n=26):
        t = np.linspace(0, 1, n); A, B, C = np.array([MANGO - 22, 0, -14.]), np.array([MANGO + 270, -6, 520.]), np.array([MANGO - 290, -46, 1060.]); u = t[:, None]; P = (1 - u) ** 2 * A + 2 * u * (1 - u) * B + u ** 2 * C; D = 2 * (1 - u) * (B - A) + 2 * u * (C - B); D /= np.linalg.norm(D, axis=1, keepdims=True)
        ancho = 108 * np.clip(1 - t, 0, 1) ** .42 * (.80 + .20 * np.minimum(t / .12, 1)) + 1.5; g = 1 - .72 * t; L = []
        for p, d, w, k in zip(P, D, ancho, g):
            y = np.array([0, 1., 0]); y = y - d * (y @ d); y /= np.linalg.norm(y); c = np.cross(d, y); c = -c if c[0] > 0 else c      # c = hacia el filo (lado cóncavo, de vuelta al robot)
            S = [(-3.5 * k, 5.5 * k), (5 * k, 6.5 * k), (min(12 * k, .4 * w), 1.9), (.80 * w, 1.3), (w, 0), (.80 * w, -1.3), (min(12 * k, .4 * w), -1.9), (5 * k, -6.5 * k), (-3.5 * k, -5.5 * k)]; L.append([p + c * a + y * b for a, b in S])
        m = 9; V = np.vstack(L); F = [(k * m + i, k * m + (i + 1) % m, (k + 1) * m + (i + 1) % m, (k + 1) * m + i) for k in range(n - 1) for i in range(m)] + [tuple(range(m))[::-1], tuple((n - 1) * m + i for i in range(m))]
        M = Malla().mete(V, F, [('filo' if i in (3, 4) else 'hoja') for k in range(n - 1) for i in range(m)] + ['hoja'] * 2, True); M.orienta()
        return M

    @staticmethod
    def mango():
        M = Malla(); P = np.array([(-175, 0, 0), (-40, 3, 2), (140, -2, 0), (320, 3, -2), (480, 1, 1), (MANGO + 6, 0, 0)], float); M.pon(tubo(camino(P, paso=26), 19, 16, mat='madera'))
        # la hoja va atornillada con una placa doblada y una abrazadera
        M.pon(torno([(0, MANGO - 74), (25, MANGO - 74), (27, MANGO - 70), (27, MANGO - 14), (25, MANGO - 10), (0, MANGO - 10)], 18, 'herraje'), marco_x()); pl = prisma(rect(MANGO - 66, MANGO + 34, -20, 74, 9), 6.8, 12.8, 1.6, mat='herraje'); R = np.eye(4); R[:3, :3] = np.array([[1., 0, 0], [0, 0, 1.], [0, 1., 0]]).T; M.pon(pl, R)
        for x, z in ((MANGO - 40, 0), (MANGO + 14, 24), (MANGO + 4, 56), (MANGO - 26, 40)): M.pon(tornillo(7.5, 6, 'herraje'), marco_y(x, 12.6, z))
        # cinta de aislar en varias vueltas, dispareja
        r = np.random.default_rng(5)
        for x0, k in ((438, 7), (-150, 5)):
            for i in range(k): a = x0 + 13.5 * i + r.uniform(-1.5, 1.5); q = 20.6 + r.uniform(0, 1.7); M.pon(torno([(17, a), (q - .7, a), (q, a + 1), (q + .5, a + 15), (q - .4, a + 16), (17, a + 16)], 18, 'cinta'), marco_x())
        M.orienta(); return M

    @staticmethod
    def amarre():
        """la cadena que aprieta la pinza contra el mango: sigue el contorno de los dos dedos cerrados"""
        from scipy.spatial import ConvexHull
        V = np.vstack([Pata.tramo(n).verts() @ Rot('z', s * CIERRE)[:3, :3].T for n, s in (('dedo_a', 1), ('dedo_b', -1))]); M = Malla(); pz = eslabon(36, 23, 4.2, 10, 5, 'cadena'); r = np.random.default_rng(3)
        def contorno(x, dx=16, d=7.):
            q = V[np.abs(V[:, 0] - x) < dx][:, 1:]; q = np.vstack([q, [(20, 20), (-20, 20), (20, -20), (-20, -20)]]); c = q[ConvexHull(q).vertices]; o = c.mean(0); n = c - o; c = c + n / np.linalg.norm(n, axis=1, keepdims=True) * d; c = camino(np.vstack([c, c[:1]]), 65)[:-1]; a = np.arctan2(c[:, 1] - o[1], c[:, 0] - o[0]); k = np.argsort(a); return c[k]
        for x0, x1, vueltas in ((262, 372, 3.15), (28, 78, 1.6)):
            k = int(64 * vueltas); xs = x0 + (x1 - x0) * np.arange(k) / k; P, N = [], []
            for i, x in enumerate(xs): c = contorno(round(x / 8) * 8); p = c[i % 64]; P.append((x + 3 * np.sin(i * .35), p[0], p[1])); N.append((0, p[0], p[1]))
            M.pon(cadena(P, np.array(N), 23.5, pz))
            if x0 > 200:                                    # la punta que quedó colgando
                a = np.array(P[-1]); M.pon(cadena([a, a + (6, -26, 14), a + (2, -92, 20), a + (10, -168, 16), a + (4, -236, 21)], None, 23.5, pz))
        return M

    PARTES = dict(hoja=hoja, mango=mango, amarre=amarre)


def marco_x(): M = np.eye(4); M[:3, :3] = np.array([[0, 0, 1.], [1., 0, 0], [0, 1., 0]]); return M          # el torno gira sobre z: se acuesta sobre x
def marco_y(x, y, z): M = np.eye(4); M[:3, :3] = np.array([[1., 0, 0], [0, 0, 1.], [0, -1., 0]]); M[:3, 3] = (x, y, z); return M


def pinta(d, ruta, N):
    """acero oxidado con el filo recién pulido, madera vieja, cinta de aislar y cadena"""
    ide, S, P, nor = d['ide'], np.clip(d['S'].astype(np.float32), 0, 1), d['pos'], d['nor'].astype(np.float32); k = ide < 255; Q = (P + d['pie'][..., None].astype(np.float32) * 311.)[k]; ii = ide[k]; ancha, rincon, orilla = S[..., 0][k], S[..., 1][k], S[..., 2][k]; px = d['pxmm']
    B = dict(hoja=(.150, .146, .138, 1., .40), filo=(.42, .42, .41, 1., .20), madera=(.105, .062, .034, 0., .72), cinta=(.013, .013, .014, 0., .42), herraje=(.105, .072, .050, .8, .62), cadena=(.105, .066, .042, .85, .58)); T_ = np.array([B[m] for m in MATG], np.float32)[ii]; c, met, rug = T_[:, :3].copy(), T_[:, 3].copy(), T_[:, 4].copy(); es = {m: ii == i for i, m in enumerate(MATG)}
    g1, g2, g3 = fbm(Q, 180, 4, 1), fbm(Q, 42, 4, 2), fbm(Q, 9, 3, 3); h = .05 * (fbm(Q, 6, 2, 5) - .5)
    m = es['madera']; veta = fbm(Q, (150, 3.2, 3.2), 4, 7); c[m] *= (.45 + 1.15 * veta[m] * (.7 + .6 * g1[m]))[:, None]; h[m] += .55 * (veta[m] - .5); grieta = paso(fbm(Q, (120, 2.2, 2.2), 3, 9), .66, .74); c[m] *= (1 - .7 * grieta[m])[:, None]; h[m] -= .5 * grieta[m]
    fierro = es['hoja'] | es['herraje'] | es['cadena'] | es['filo']; c[fierro] *= (.72 + .56 * g2)[fierro][:, None]; ox = paso(.55 * g1 + .45 * g2 + .30 * (1 - rincon), .50, .66); ox = np.where(es['filo'], .25 * paso(g2, .62, .72), np.where(es['hoja'], ox, np.where(fierro, np.maximum(ox, .55), 0))); hue = np.array([.082, .030, .010]) * (.55 + .95 * g3)[:, None]; c += (hue - c) * (.86 * ox)[:, None]; met *= 1 - .8 * ox; rug += (.80 - rug) * .85 * ox; h += .22 * ox * (g3 - .4)
    ra = rayones(Q, None, 5, 21, 60, 30, .5 / px) * (es['hoja'] | es['filo']) * (1 - ox); c += (np.array([.46, .455, .44]) - c) * (.5 * ra)[:, None]; e = paso(1 - orilla, .2, .65) * (es['hoja'] | es['herraje'] | es['cadena']) * (1 - .4 * ox); c += (np.array([.40, .39, .37]) - c) * (.55 * e)[:, None]; rug -= .12 * e
    ci = es['cinta']; c[ci] *= (.7 + .7 * g2[ci])[:, None]; polvo = np.clip((1 - rincon) * .9 + .25 * (g1 - .45), 0, 1); c += (np.array([.050, .042, .032]) - c) * (.42 * polvo * ~es['filo'])[:, None]
    def lleno(x): A = np.zeros(k.shape + (3,), np.float32); A[k] = x; return rellena(A, k, 8)
    H_ = np.zeros(k.shape, np.float32); H_[k] = h; C, R, NM = lleno(srgb(np.clip(c, 0, 1))), lleno(np.stack([np.clip(.15 + .85 * ancha, 0, 1) * np.clip(.4 + .6 * rincon, 0, 1), np.clip(rug, .1, .95), np.clip(met, 0, 1)], 1)), normal_de_altura(H_, k, px, 4.)
    NM[~k] = (.5, .5, 1)
    for nom, I in (('color', C), ('orm', R), ('normal', NM)): cv2.imwrite(f'{ruta}_{nom}.png', (np.clip(I[::-1], 0, 1) * 255 + .5).astype(np.uint8)[..., ::-1])


class MovGuadanas(Movimientos):
    """camina con seis patas; las dos de enfrente van en guardia con las guadañas al frente"""
    DURA = dict(Movimientos.DURA, guadanas_tajos=1.7, guadanas_barrido=1.5, guadanas_frenesi=2.0)
    GUARDIA = {'pata_izq_1': ((40., 1430., 1040.), 8.), 'pata_der_1': ((-40., 1430., 900.), 2.)}        # (azimut, alcance, altura de la punta), ángulo de la pinza

    def __init__(self):
        super().__init__(); self.actual, self.u, self.ang = None, 0., {}
        for n, (g, a) in self.GUARDIA.items(): self.pie0[n] = self.punta(n, *g)

    def punta(self, n, az, r, z): a = np.radians(az); return np.array([self.eje[n][0] + r * np.cos(a), self.eje[n][1] + r * np.sin(a), z])

    def cuadro(self, nombre, t): self.actual = nombre; self.u = t / self.DURA[nombre] % 1.; return super().cuadro(nombre, t) if nombre in Movimientos.DURA else getattr(self, nombre)(t / self.DURA[nombre])

    def coloca(self, cuerpo, pies, abre=None, pinzas=None, eslabones=None, fijas=None):
        pies, abre, pinzas, eslabones = dict(pies), dict(abre or {}), dict(pinzas or {}), dict(eslabones or {}); w = 2 * np.pi * self.u
        for i, n in enumerate(FRENTE):
            g, a = self.GUARDIA[n]; abre[n] = CIERRE
            if self.actual in ('caminar', 'cojear', 'reposo', None): v = 1 if self.actual == 'reposo' else 2; pies[n] = self.punta(n, g[0] + 3.5 * np.sin(w + i * 2.2), g[1] + 25 * np.sin(w + 1 + i), g[2] + 34 * np.sin(v * w + i * 1.7)) if self.actual else self.pie0[n]; pinzas[n] = a + 4 * np.sin(v * w + .8 + i); eslabones[n] = .5 * pinzas[n] - 12
            else:
                if self.actual in Movimientos.DURA: pies[n] = np.array(pies[n], float); pies[n][2] = max(pies[n][2], 230.); p = pinzas.get(n); pinzas[n] = a if p is None else float(np.clip(p, -26, 40)); eslabones[n] = float(np.clip(eslabones.get(n, .5 * pinzas[n] - 12) or 0, -45, 40))
                eslabones.setdefault(n, .5 * pinzas.get(n, a) - 12); pinzas.setdefault(n, a)
        return super().coloca(cuerpo, pies, abre, pinzas, eslabones, fijas)

    def _ataque(self, u, cl, cuerpo):
        """cl = {pata: [(t, azimut, alcance, altura, ángulo de pinza), ...]}"""
        pies = {k: v.copy() for k, v in self.pie0.items()}; pin = {}
        for n, C in cl.items(): q = curva(u, [(c[0], c[1:]) for c in C]); pies[n] = self.punta(n, *q[:3]); pin[n] = float(q[3])
        return self.coloca(curva(u, cuerpo), pies, None, pin)

    def _g(self, n, t): (a, r, z), p = self.GUARDIA[n]; return (t, a, r, z, p)

    def guadanas_tajos(self, u):
        """un tajo en diagonal con cada guadaña: sube y se abre, corta cruzando al otro lado y regresa"""
        i, d = FRENTE
        return self._ataque(u, {i: [self._g(i, 0), (.17, 84, 1240, 1640, 34), (.23, 87, 1220, 1690, 38), (.35, 4, 1620, 560, -14), (.42, -8, 1580, 500, -16), (.62, 40, 1400, 1000, 6), self._g(i, 1)], d: [self._g(d, 0), (.34, -44, 1400, 960, 6), (.55, -84, 1240, 1640, 34), (.61, -87, 1220, 1690, 38), (.73, -4, 1620, 560, -14), (.80, 8, 1580, 500, -16), self._g(d, 1)]},
                            [(0, (0, 0, 0, 0, 0, 0)), (.20, (-90, 40, 40, 9, 5, 3)), (.36, (110, -30, -30, -10, -4, -3)), (.45, (95, -28, -24, -9, -3, -2.6)), (.58, (-90, -40, 40, -9, 5, -3)), (.74, (110, 30, -30, 10, -4, 3)), (.82, (95, 28, -24, 9, -3, 2.6)), (1, (0, 0, 0, 0, 0, 0))])

    def guadanas_barrido(self, u):
        """abre las dos guadañas a ras del piso y las cierra como tijera"""
        i, d = FRENTE
        return self._ataque(u, {i: [self._g(i, 0), (.26, 92, 1330, 470, -6), (.34, 96, 1320, 440, -8), (.50, 6, 1640, 470, -8), (.60, 0, 1620, 480, -8), self._g(i, 1)], d: [self._g(d, 0), (.26, -92, 1330, 300, -6), (.34, -96, 1320, 270, -8), (.50, -6, 1640, 300, -8), (.60, 0, 1620, 310, -8), self._g(d, 1)]},
                            [(0, (0, 0, 0, 0, 0, 0)), (.30, (-150, 0, 20, 0, 3, 0)), (.36, (-160, 0, 16, 0, 3, 0)), (.51, (170, 0, -70, 0, -5, 0)), (.62, (150, 0, -60, 0, -4, 0)), (1, (0, 0, 0, 0, 0, 0))])

    def guadanas_frenesi(self, u):
        """tajos seguidos, uno tras otro, girando el cuerpo; empieza y termina en guardia"""
        k = s01(u / .12) * (1 - s01((u - .88) / .12)); w = 2 * np.pi * 3 * u; pies = {n: v.copy() for n, v in self.pie0.items()}; pin = {}
        for n, s, f in ((FRENTE[0], 1, 0.), (FRENTE[1], -1, np.pi)):
            (a, r, z), p = self.GUARDIA[n]; c, q = np.cos(w + f), np.sin(w + f); m = np.array([s * (36 + 50 * c), 1450 - 130 * c + 60 * q, 1020 + 480 * c + 120 * q, 8 + 22 * c]); x = np.array([a, r, z, p]) * (1 - k) + m * k; pies[n] = self.punta(n, *x[:3]); pin[n] = float(x[3])
        return self.coloca((60 * k * np.sin(2 * w), 30 * k * np.sin(w), 18 * k * np.sin(2 * w), 9 * k * np.cos(w + .4), 2.5 * k * np.sin(2 * w), 3.5 * k * np.cos(w)), pies, None, pin)


class AranoideGuadanas(Aranoide):
    NOMBRE = 'aranoide_guadanas'
    def __init__(self, *a, **k): super().__init__(*a, **k); self.mov = MovGuadanas()

    def hornea_guadana(self, muestras=16, N=1024):
        P = [f() for f in (Guadana.hoja, Guadana.mango, Guadana.amarre)]; print('guadaña', [p.triangulos() for p in P], 'triángulos'); D, d = H.despliega(P, N); o = H.malla_uv('horno_guadana', D); S = H.hornea_sombras(o, N, muestras); G = H.cuadricula(D, N, MATG); bpy.data.objects.remove(o)
        pickle.dump(dict(D=D, pxmm=d, S=S.astype(np.float16), pos=G[0], nor=G[1].astype(np.float16), ide=G[2], pie=G[3], mats=MATG, N=N), open(self._guarda('guadana'), 'wb'))

    def pinta_guadana(self): d = pickle.load(open(self._guarda('guadana'), 'rb')); pinta(d, os.path.join(self.dir, 'tex', f'guadana_{self.nivel}'), d['N'])

    @staticmethod
    def espejo(d): z = np.array([1, 1, -1.]); return dict(d, V=d['V'] * z, N=d['N'] * z, T=d['T'][:, ::-1])

    def partes_guadana(self):
        """[(hueso, matriz en el mundo, datos de la malla)] : la derecha es el espejo de la izquierda"""
        D = pickle.load(open(self._guarda('guadana'), 'rb'))['D']; return [(p, nodo(f'{p}_dedo_a'), self.base[f'{p}_dedo_a'] @ Rot('z', -CIERRE), [self.espejo(d) for d in D] if 'der' in p else D) for p in FRENTE]

    def arma(self):
        arm = super().arma(); m = material.con_texturas('guadana', os.path.join(os.path.abspath(os.path.join(self.dir, 'tex')), f'guadana_{self.nivel}'))
        for p, h, M, D in self.partes_guadana():
            for d, n in zip(D, ('hoja', 'mango', 'cadena')): self.objetos.append(self.cuelga(f'{p}_guadana_{n}', material.malla(f'{p}_guadana_{n}', d, m), M, h))
        bpy.context.view_layer.update(); return arm

    def anima(self, fps=30):
        s = super().anima(fps); a = s.pop('pose_imagen', None)
        if a is not None: bpy.data.actions.remove(a)
        return s
