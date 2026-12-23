"""El camión blindado de la Universidad de Zamburgo, en milímetros. x al frente, y a la izquierda del camión, z arriba; el origen queda
en el piso, bajo la esquina delantera. Las puertas, láminas, luces y cadenas salen de camion_datos.json (trazadas sobre la imagen con su cámara)."""
import json, os
import numpy as np
from .piezas import *
from .foto import Foto

DATOS = json.load(open(os.path.join(os.path.dirname(__file__), 'camion_datos.json')))
FOTO, PX = Foto(DATOS['camara']), DATOS['px']
AN, ATRAS, CENTRO = 1220., -8170., -4085.
RL = 450.; RUEDA = dict(d=(-1505., 1040.), t=(-5790., 1040.))
DER = marco((0, -AN, 0), (1, 0, 0), (0, 0, 1))                         # lámina del costado derecho: (x, z) -> hacia afuera
IZQ = marco((0, AN, 0), (1, 0, 0), (0, 0, 1), (0, 1, 0))               # lo mismo del lado izquierdo (en espejo: solo para piezas parejas)
PERFIL = np.array([(1220, 2425), (1212, 2500), (1180, 2590), (1110, 2680), (1000, 2755), (850, 2815), (620, 2868), (320, 2905), (0, 2918)], float)     # techo amarillo, mitad izquierda (y, z)
CAPA = np.array([(1222, 2425), (1217, 2480), (1190, 2561), (1134, 2654), (1061, 2700), (958, 2742), (828, 2784), (668, 2838), (500, 2887), (300, 2926), (0, 2948)], float)     # por donde corren los cofres (medido con las cadenas)
CORREAS = [-8030, -7390, -6690, -6050, -5410, -4740, -4085, -3420, -2775, -2100, -1480, -800, -10]       # cadenas que cruzan el techo
GAJOS = [-8095, -7456, -6758, -6120, -5450, -4790, -4150, -3485, -2816, -2162, -1517, -810, -38]         # juntas entre cofres


def mil(P): return [tuple(float(t) * 1000 for t in p) for p in P]
def media_vuelta(xc): return T(2 * xc, 0, 0) @ Rot('z', 180)              # para repetir una pieza en el otro costado sin que quede en espejo
def ruido1(s):
    """función suave al azar de dos variables (senos): sirve para abollar"""
    r = np.random.default_rng(s); W = r.normal(size=(7, 2)) / np.array([[520], [430], [330], [260], [210], [170], [140]]); f = r.uniform(0, 6.28, 7); a = np.array([1, .9, .8, .6, .45, .35, .25]); a = a / a.sum(); return lambda x, y: float(np.sum(a * np.sin(W @ np.array([x, y]) * 3.1 + f)))
def arruga(s, amp, quiebre=.6):
    """lámina golpeada: ondas con aristas"""
    g, h = ruido1(s), ruido1(s + 50); return lambda x, y: amp * ((1 - quiebre) * g(x, y) + quiebre * (1 - 2 * abs(h(x * 1.2, y * 1.2))))
def x_frente(y, z):
    """la cara de enfrente: plana al centro, redonda en las esquinas"""
    b = np.interp(z, [400, 1000, 1700, 1767, 2420], [150, 158, 163, 167, 61]); a = np.clip((abs(y) - 960) / 260, 0, 1); return b * np.sqrt(np.maximum(1 - a * a, 0))
def planta(z, dx=0., n=9):
    """contorno del frente visto desde arriba, de la esquina derecha a la izquierda, a la altura z"""
    a = np.linspace(0, np.pi / 2, n); ys = np.concatenate([-960 - 260 * np.cos(a), np.linspace(-960, 960, 9)[1:-1], 960 + 260 * np.sin(a)]); P = [(x_frente(y, z), y) for y in ys]; P = np.array(P)
    if dx: t = np.gradient(P, axis=0); t /= np.linalg.norm(t, axis=1, keepdims=True); P = P + np.stack([t[:, 1], -t[:, 0]], 1) * dx
    return P


class Curva:
    """media vuelta del techo, medida por lo que se camina desde el escurridor derecho (s) y separada k milímetros"""
    def __init__(self, P):
        P = np.vstack([P * (-1, 1), P[::-1][1:]]); self.P = P; self.L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; t = np.gradient(P, axis=0); t /= np.linalg.norm(t, axis=1, keepdims=True); self.N = np.stack([-t[:, 1], t[:, 0]], 1); self.largo = self.L[-1]
    def normal(self, s): n = np.array([np.interp(s, self.L, self.N[:, i]) for i in (0, 1)]); return n / np.linalg.norm(n)
    def punto(self, s, k=0.):
        q = np.clip(s, 0, self.largo); p = np.array([np.interp(q, self.L, self.P[:, i]) for i in (0, 1)]) + self.normal(q) * k; p[1] += min(s, 0) + min(self.largo - s, 0); return p
    def toca(self, px, k=0.):
        """rayo de la imagen contra la curva: regresa (x, s)"""
        S = np.r_[-400, np.linspace(0, 560, 57)]; Q = np.array([self.punto(s, k) for s in S]); r = FOTO.rayo(px); mejor = None
        for a, b, s0, s1 in zip(Q[:-1], Q[1:], S[:-1], S[1:]):
            d = b - a; A = np.array([[r[1], -d[0]], [r[2], -d[1]]]); u = np.linalg.solve(A, a - FOTO.C[1:])
            if -1e-6 <= u[1] <= 1 + 1e-6 and u[0] > 0 and (mejor is None or u[0] < mejor[0]): mejor = (u[0], FOTO.C[0] + r[0] * u[0], s0 + (s1 - s0) * u[1])
        return mejor and mejor[1:]

LOMO, BASE = Curva(CAPA), Curva(PERFIL)


class Camion:
    """Cada método regresa la malla de una parte; 'partes' dice de qué nodo cuelga cada una."""

    # ---------------------------------------------------------------- láminas trazadas
    @staticmethod
    def contorno(n, cual='c', de='paneles'):
        q = DATOS[de][n][cual]; return redondo(mil(q), 0, 3) if q else None

    @classmethod
    def puerta_coche(cls, n, de='paneles'):
        """puerta de coche: panza abajo, marco inclinado, vidrio tapado con lámina, empaque, manija y moldura"""
        if de == 'paneles': i = list(DATOS['paneles']).index(n); K = DER @ T(0, 0, DATOS[de][n]['d'] * 1000); c = cls.contorno(n, 'c', de); v = cls.contorno(n, 'ventana', de)
        else: i = 40 + len(n); q = PX[n]; X0 = dict(verde_f=243., roja_f=258.)[n]; K = marco((X0, 0, 0), (0, 1, 0), (0, 0, 1)); c, v = [redondo([FOTO.x(p, X0)[1:] for p in q[k]], 0, 3) for k in 'cv']
        corre = FOTO.resbala(K); z0, z1 = c[:, 1].min(), c[:, 1].max(); zs = v[:, 1].min(); g = ruido1(i + 3); hondo = 30 if de == 'paneles' else 20
        def f(x, z):
            if z > zs: return -(z - zs) * .10 + 3 * g(x, z)
            u = (zs - z) / (zs - z0); return hondo * np.sin(np.pi * min(u * 1.05, 1.) ** .8) - 14 * u ** 3 + 5 * g(x, z)
        def en(x, z, h=0.): h = h + f(x, z); return np.array([*corre(x, z, h), h])
        M = lamina(c, f, lambda x, z: 46 - 31 * np.clip((z - zs) / 70, 0, 1), 105, [v], 'lamina', corre=corre); M.pon(lamina(desfase(v, -9), lambda x, z: f(x, z) + 5, 18, 160, [desfase(v, 9)], 'goma', corre=corre))
        if de == 'paneles' and n != 'puerta_blanca': g2 = ruido1(i + 80); M.pon(lamina(cls.contorno(n, 'tapa'), lambda x, z: f(x, z) - 22 + 5 * g2(x, z), 5, 150, mat='oxido', corre=corre))
        elif n == 'puerta_blanca': M.pon(lamina(np.array([(q @ K[:3, 0], q @ K[:3, 1]) for q in (FOTO.plano(p, K[:3, 3], K[:3, 2]) - K[:3, 3] for p in ((557.3, 807.3), (624, 813.5), (628.5, 781.5), (563.3, 779.3)))]), lambda x, z: f(x, z) - 24 + 4 * g(x, z), 5, 150, mat='oxido', corre=corre)); a = v[v[:, 1] < zs + 25]; M.pon(caja(a[:, 0].min(), a[:, 0].max(), zs - 6, zs + 20, -40, -8, 4, mat='negro'))            # sin vidrio: solo una barra
        man = dict(puerta_verde=(275, 829), puerta_crema=(303.5, 831), puerta_blanca=(542.4, 850), puerta_azul=(649, 865), puerta_roja=(779.4, 882), puerta_plata=(936, 846), puerta_malva=(1125.2, 752.5), verde_f=(1788, 786), roja_f=(2224.5, 768)).get(n)
        if man:
            q = FOTO.plano(man, K[:3, 3], K[:3, 2]) - K[:3, 3]; k = T(*en(q @ K[:3, 0], q @ K[:3, 1])); plata = n == 'puerta_plata'; M.pon(prisma(rect(-66, 66, -24, 24, 12, 3), -8, 3, 2, 0, huecos=[dict(c=rect(-57, 57, -17, 17, 10, 3), h=8, b=1, mat='lamina' if plata else 'negro')], mat='lamina'), k)
            if plata: M.pon(torno([(0, -6), (15, -6), (15, 2), (11, 5), (0, 5)], None, 'negro'), k @ T(-62, 4, 4))                  # a esa puerta le falta la manija: solo queda la chapa
            else: M.pon(caja(-52, 52, -5, 13, -4, 9, 4, mat='negro' if n not in ('puerta_verde', 'puerta_crema') else 'lamina'), k)
        mol = dict(puerta_blanca=.769, puerta_azul=.757, puerta_roja=.744, puerta_malva=1.215, verde_f=FOTO.x((1840, 856), 250)[2] / 1000, roja_f=FOTO.x((2190, 838), 265)[2] / 1000).get(n)
        if mol:
            z = mol * 1000; xs = [x for x in np.linspace(c[:, 0].min(), c[:, 0].max(), 80) if dentro(np.array([[x, z]]), c)[0]]; sec = [(-15, -4), (15, -4), (15, 7), (10, 11), (-10, 11), (-15, 7)]; M.pon(loft([[(p[0], p[1] + s, p[2] + h) for s, h in sec] for p in (en(x, z) for x in np.linspace(xs[0] + 12, xs[-1] - 12, 6))], 'moldura'))
        return M.movida(K)

    @classmethod
    def hoja(cls, n, amp=16, quiebre=.7, grueso=10, paso=90, extra=None, mat='lamina', K=None):
        """lámina suelta y golpeada; K = otro lugar donde ponerla (sin recorrerla)"""
        i = (list(DATOS['paneles']) + list(DATOS['frente'])).index(n); f0 = arruga(i * 7 + 1, amp, quiebre); f = (lambda x, z: f0(x, z) + extra(x, z)) if extra else f0; k = DER @ T(0, 0, DATOS['paneles'][n]['d'] * 1000); return lamina(cls.contorno(n), f, grueso, paso, mat=mat, corre=None if K is not None else FOTO.resbala(k)).movida(k if K is None else K)

    # ---------------------------------------------------------------- costado
    # las salpicaderas no son medios círculos: su radio (mm) cada 10 grados, medido en la imagen por fuera y por dentro del hule
    ARCOS = {-1473: ([544, 545, 553, 563, 576, 589, 593, 584, 556, 541, 542, 556, 586, 588, 583, 572, 553, 545, 545, 545], [472, 473, 472, 477, 487, 502, 518, 531, 516, 503, 502, 513, 536, 534, 520, 508, 500, 492, 489, 489]),
             -5643: ([615, 614, 615, 613, 614, 619, 616, 602, 586, 575, 578, 592, 613, 616, 610, 601, 603, 609, 615, 615], [525, 522, 516, 516, 524, 537, 547, 550, 543, 534, 533, 543, 557, 552, 540, 529, 521, 516, 516, 516])}

    @classmethod
    def _arco(cls, cx, r, a0=-3, a1=183, n=26, cz=505):
        """r = 500 es la orilla de adentro del hule y 556 la de afuera"""
        g = np.linspace(a0, a1, n if Calidad.fino else 16); e, i = (np.interp(g, np.arange(-5, 186, 10), v) for v in cls.ARCOS[cx]); R = i + (e - i) * (r - 500) / 56; t = np.radians(g); return list(zip((cx + R * np.cos(t)).tolist(), (cz + R * np.sin(t)).tolist()))

    @classmethod
    def pared(cls, derecha=True):
        """costado amarillo con las salpicaderas y, a la derecha, el hueco de la entrada"""
        s = RUEDA; ad, at = cls._arco(-1473, 512), cls._arco(-5643, 512); c = [(ATRAS, 640), (at[-1][0], 640)] + [p for p in at[::-1] if p[1] > 640] + [(at[0][0], 640), (ad[-1][0], 640)] + [p for p in ad[::-1] if p[1] > 640] + [(ad[0][0] + 0, 640), (-960, 400), (-880, 360)]
        c += [(-880, 2428), (ATRAS, 2428)] if derecha else [(-20, 400), (-20, 1765), (-820, 1765), (-820, 2428), (ATRAS, 2428)]
        M = prisma(np.array(c, float), -30, 0, 0, mat='amarillo')
        if not derecha: M.pon(caja(-820, -20, 2330, 2428, -30, 0, 0, mat='amarillo')); M.pon(caja(-180, -20, 1765, 2330, -30, 0, 0, mat='amarillo'))
        for cx in cls.ARCOS:
            e, i = cls._arco(cx, 556, -2, 182), cls._arco(cx, 500, -2, 182); M.pon(prisma(np.array(e + i[::-1]), -20, 42, 12, 4, 2, mat='negro')); a, b = cls._arco(cx, 516, -8, 188), cls._arco(cx, 506, -8, 188); X = prisma(np.array(a + b[::-1], float), -560, -16, 0, mat='negro_mate'); X.pon(prisma(np.array(a, float), -572, -558, 0, mat='negro_mate')); M.pon(X.etiqueta('tolva'))
        return M

    @staticmethod
    def rieles(derecha=True):
        """bandas negras de hule, costillas amarillas y el escurridor"""
        M = Malla(); x1 = -884 if derecha else -24; ex = lambda sec, a, b, mat: M.pon(loft([[(x, z, h) for h, z in sec] for x in (a, b)], mat))
        rie = lambda z0, z1: [(0, z0), (17, z0 + 3), (24, z0 + (z1 - z0) * .18), (24, z0 + (z1 - z0) * .32), (13, z0 + (z1 - z0) * .42), (13, z0 + (z1 - z0) * .56), (24, z0 + (z1 - z0) * .66), (24, z0 + (z1 - z0) * .84), (17, z1 - 3), (0, z1)]
        ex(rie(1646, 1732), ATRAS, x1, 'negro'); ex(rie(1352, 1436), ATRAS, -884, 'negro'); ex(rie(1052, 1140), -5060, -2060, 'negro'); ex(rie(1052, 1140), ATRAS, -6270, 'negro')
        for i in range(5): z = 1160 + i * 38; ex([(0, z), (13, z + 6), (13, z + 22), (0, z + 28)], ATRAS, -884, 'amarillo')
        for a, b in ((ATRAS, -6270), (-5050, -2025)): ex([(0, 612), (26, 616), (26, 642), (0, 646)], a, b, 'negro')
        ex([(0, 2392), (30, 2396), (36, 2406), (36, 2428), (22, 2440), (0, 2446)], ATRAS, -20, 'amarillo')
        if derecha: M.pon(caja(-968, -886, 1046, 1113, 0, 24, 5, mat='negro')); M.pon(caja(-924, -868, 530, 628, 0, 20, 4, mat='negro')); M.pon(torno([(0, 0), (44, 0), (44, 10), (38, 22), (20, 28), (0, 29)], 20, 'ambar'), T(-968, 971, 0))
        return M

    @classmethod
    def ventanas(cls):
        """las once láminas de las ventanas con rendijas; aparte, sus aldabas y varillas"""
        S = DATOS['rendijas']; P = DATOS['paneles']; V = {}
        for k in range(1, 12):
            n = f'v{k}'; d = P[n]['d'] * 1000; c = cls.contorno(n); g = ruido1(k + 20); M = V[n] = Malla()
            if k == 11: M.pon(cls.hoja(n, 20, .55, 8, 95)); continue
            H = [np.array(rect(*np.array([S[n][0], S[n][2]]) * 1000 + [22, -22], *(np.sort([S[n][1], S[n][3]]) * 1000 + [20, -20])))] if n in S else []; M.pon(lamina(c, lambda x, z: 2.2 * g(x, z), 14, 170, H, 'lamina'), DER @ T(0, 0, d))
            if n in S: M.pon(cls.rendija(S[n][0] * 1000, S[n][2] * 1000, *np.sort([S[n][1], S[n][3]]) * 1000), DER @ T(0, 0, d))
        al = lambda i, X, Y: ({1: -8.4, 2: -5.5, 3: -2.7}[i] * 1000 + X * 2, 3100 - Y * 2); M = V['herrajes'] = Malla()
        for i, X, Y, g in ((1, 782, 388, 0), (1, 1088, 380, 8), (1, 1090, 402, -6), (1, 1435, 634, 0), (1, 432, 398, 0), (2, 330, 398, 0), (2, 645, 390, 0), (2, 345, 566, 0), (2, 628, 582, 0), (2, 668, 648, 0), (2, 983, 392, 0), (2, 1300, 640, 0), (2, 1328, 380, 0), (2, 1290, 570, 90), (3, 250, 390, -6), (3, 240, 570, 0), (3, 266, 640, 0), (3, 542, 380, 0), (3, 546, 636, 0), (3, 890, 385, 0)):
            x, z = al(i, X, Y); x += .045 * (4150 - x) / 4.86; k = DER @ T(x, z, 38) @ Rot('z', g); M.pon(caja(-46, 46, -15, 15, 0, 7, 3, mat='herraje'), k); M.pon(tubo([(-58, 0, 13), (40, 0, 13)], 7, 6, mat='herraje'), k); M.pon(caja(-12, 14, -20, 20, 5, 20, 4, mat='herraje'), k)
        v = lambda a, b, r=11, h=46: M.pon(tubo([(a[0], a[1], h), (b[0], b[1], h)], r, 8 if Calidad.fino else 5, mat='herraje'), DER)
        p = lambda i, X, Y: (lambda q: (q[0] + .045 * (4150 - q[0]) / 4.86, q[1]))(al(i, X, Y)); v(p(2, 2, 368), p(2, 292, 632), 14, 60); v(p(2, -20, 512), p(2, 308, 512)); v(p(2, -20, 560), p(2, 262, 560), 9); v(p(1, 140, 399), p(1, 415, 398)); v(p(1, 397, 376), p(1, 324, 524), 13); v(p(2, 1003, 562), p(2, 1300, 560), 9); v(p(1, 1130, 617), p(1, 1230, 617), 6); v(p(1, 773, 400), p(1, 768, 590), 9); v(p(1, 1100, 400), p(1, 1100, 640), 9)
        return V

    @staticmethod
    def rendija(x0, x1, z0, z1):
        """mirilla: marco con tornillos, barrotes y fondo negro"""
        M = prisma(rect(x0, x1, z0, z1, 4, 1), -2, 20, 3, 0, pasantes=[dict(c=rect(x0 + 24, x1 - 24, z0 + 22, z1 - 22), b=2)], mat='oxido'); M.pon(caja(x0 + 10, x1 - 10, z0 + 10, z1 - 10, -30, -15, 0, mat='hueco')); n = 10
        for i in range(1, n): x = x0 + 24 + (x1 - x0 - 48) * i / n; M.pon(caja(x - 3, x + 3, z0 + 18, z1 - 18, 2, 8, 0, mat='hierro'))
        for i in (1, 2): z = z0 + 22 + (z1 - z0 - 44) * i / 3; M.pon(caja(x0 + 20, x1 - 20, z - 3, z + 3, 6, 11, 0, mat='hierro'))
        for x in np.linspace(x0 + 12, x1 - 12, 5):
            for z in (z0 + 11, z1 - 11): M.pon(tornillo(5, 4, 'herraje'), T(x, z, 20))
        return M

    GRUPOS = dict(atras='puerta_verde puerta_crema lamina_esquina bajo_cafe bajo_azul bajo_rojo', medio='puerta_blanca puerta_azul puerta_roja puerta_plata bajo_negro bajo_blanco bajo_rojo2 bajo_verde', frente='puerta_malva', tapa_t='lamina_oxido salpicadera_verde tapa_tras', tapa_d='tapa_del', chofer='cofre_entrada cofre_entrada2')
    GIRA = dict(atras=-7190., medio=-3600., frente=-1480., tapa_t=-5752., tapa_d=-1505., chofer=-455.)        # centro de la media vuelta con que cada grupo se repite del otro lado

    @classmethod
    def lamina_colgada(cls, n):
        """cualquiera de las piezas que van colgadas del costado: puertas de coche, láminas, tapas de rueda y cofres de la entrada"""
        if n.startswith('puerta_'): return cls.puerta_coche(n)
        s = lambda z, a, b: np.sin(np.clip((z - a) / b, 0, 1) * np.pi)
        if n.startswith('bajo_'): return cls.hoja(n, 24, .8, 14, 80, lambda x, z: 26 * s(z, 250, 350))
        if n == 'tapa_tras':                                                                       # su ceja delantera se dobla hacia adentro
            dy = -FOTO.C[1] - AN - DATOS['paneles'][n]['d'] * 1000; dob = lambda z: np.interp(z, [271, 497, 586, 898], [-5157, -5222, -5221, -5262]); return cls.hoja(n, 20, .8, 12, 80, lambda x, z: (34 * s(z, 280, 670) + 6 * np.sin(z / 24)) * np.clip((dob(z) - x) / 160, 0, 1) - max(x - dob(z), 0) * .92 * dy / (FOTO.C[0] - x))
        a = dict(lamina_esquina=(26, .8), lamina_oxido=(10, .4), salpicadera_verde=(22, .6, 10, 90, lambda x, z: 30 * s(z, 1060, 400)), tapa_del=(20, .7, 14, 90, lambda x, z: 40 * s(z, 270, 660)), cofre_entrada=(26, .6, 12, 80, lambda x, z: 26 * s(z, 1080, 560)), cofre_entrada2=(20, .6, 12, 85, lambda x, z: 18 * s(z, 430, 700)))[n]; return cls.hoja(n, *a)

    # ---------------------------------------------------------------- techo
    @staticmethod
    def perfil(k=0.):
        """el techo entero, de la derecha a la izquierda, inflado k milímetros"""
        P = np.vstack([PERFIL[::-1] * 1.0, PERFIL[1:] * 1.0]); P[:len(PERFIL), 0] = -PERFIL[:, 0]; P[len(PERFIL):, 0] = PERFIL[::-1][1:, 0]; P[:len(PERFIL), 1] = PERFIL[:, 1]; P[len(PERFIL):, 1] = PERFIL[::-1][1:, 1]
        if k: t = np.gradient(P, axis=0); t /= np.linalg.norm(t, axis=1, keepdims=True); P = P + np.stack([-t[:, 1], t[:, 0]], 1) * k
        return P

    @classmethod
    def techo(cls):
        P = cls.perfil(); c = np.vstack([P[::-1], [(-1200, 2380), (1200, 2380)]]); return loft([[(x, y, z) for y, z in c] for x in (ATRAS + 60, -20)], 'amarillo')

    @classmethod
    def cofres(cls):
        """doce cofres de coche encimados en la mitad derecha del techo; la orilla de abajo va calcada de la imagen"""
        M = Malla(); nu, nv = (9, 13) if Calidad.fino else (7, 9)
        for i in range(12):
            O = np.array([LOMO.toca(p, 35) for p in PX['orillas'][i]]); g, h = ruido1(i * 3 + 100), arruga(i * 5 + 140, 9, .7); A = np.zeros((nu, nv, 3)); x0, x1 = GAJOS[i] - 5, GAJOS[i + 1] + 5; q0 = .55 + .1 * np.sin(i * 2.3)
            for a in range(nu):
                u = a / (nu - 1); x = x0 + (x1 - x0) * u; s0 = np.interp(x, O[:, 0], O[:, 1])
                for b in range(nv):
                    w = b / (nv - 1); s = s0 + (590 - s0) * w; k = 33 + h(x, s) + 9 * np.sin(np.pi * u) * (1 - w) + 9 * np.exp(-(s - s0) / 45.) + 7 * np.exp(-((w - q0) / .05) ** 2) - 4 * np.exp(-((w - q0 - .09) / .05) ** 2); y, z = LOMO.punto(s, k); A[a, b] = x, y, z
            M.pon(tela(A, 7, f'cofre{i}'))
            for u, s in ((.12, 70), (.88, 95), (.5, 60), (.15, 330), (.86, 350)): x = x0 + (x1 - x0) * u; p, q = LOMO.punto(s, 40), LOMO.punto(s, 60); M.pon(tornillo(9, 6, 'herraje'), hacia((x, *p), (x, *q)))
        return M

    @classmethod
    def laminas_techo(cls):
        """las láminas grises que tapan el lomo, una por cofre, con la orilla levantada; entre una y otra queda la canal por donde cruza la cadena"""
        M = Malla(); nu, nv = (5, 15) if Calidad.fino else (4, 11)
        for i in range(12):
            h = arruga(i + 300, 7, .6); A = np.zeros((nu, nv, 3)); x0, x1 = CORREAS[i] + 37, CORREAS[i + 1] - (37 if i < 11 else 28)
            for a in range(nu):
                u = a / (nu - 1); x = x0 + (x1 - x0) * u; s0 = 352 - 42 * u + 10 * np.sin(i * 1.9)
                for b in range(nv): w = b / (nv - 1); s = s0 + (LOMO.largo - 2 * s0) * w; o = np.exp(-min(s - s0, LOMO.largo - s0 - s) / 60.); t = max(np.clip((x + 760) / 640, 0, 1), np.clip((-7560 - x) / 480, 0, 1)); p = LOMO.punto(s, 49 + h(x, s) * (1 - o) + (14 - 9 * u) * o) * (1 - t) + BASE.punto(s / LOMO.largo * BASE.largo, 20 + 4 * o) * t; A[a, b] = x, *p
            M.pon(tela(A, 9, 'lamina_techo'))
        return M

    # ---------------------------------------------------------------- frente
    @staticmethod
    def _nivel(z, dx=0., atras=-60.): p = planta(z, dx, 7 if Calidad.fino else 5); return np.vstack([[(x, y, z) for x, y in p], [(atras, 1190, z), (atras, -1190, z)]])

    @classmethod
    def frente(cls):
        M = loft([cls._nivel(z) for z in (430, 700, 1000, 1400, 1700, 1762)], 'amarillo')
        # molduras: cromo bajo el parabrisas y pestaña del letrero
        def mold(z0, z1, s, mat, b=6):
            a = [cls._nivel(z0, 1), cls._nivel(z0 + b, s), cls._nivel(z1 - b, s), cls._nivel(z1, 1)]; return loft(a, mat)
        M.pon(mold(1707, 1720, 13, 'cromo', 4)); M.pon(mold(1723, 1747, 20, 'cromo', 6))
        # marco negro del parabrisas y vidrios
        for z0, z1 in ((1762, 1800), (2380, 2424)): M.pon(loft([cls._nivel(z0, 2), cls._nivel(z1, 2)], 'negro_mate'))
        def poste(y0, y1, mat='negro_mate', s=4.):
            ys = np.linspace(y0, y1, 3); lv = [[(x_frente(y, z) + s, y, z) for y in ys] + [(x_frente(y, z) - 60, y, z) for y in ys[::-1]] for z in (1770, 2100, 2420)]; return loft(lv, mat)
        for s in (1, -1): M.pon(poste(*sorted((1000 * s, 1060 * s)))); M.pon(poste(*sorted((1165 * s, 1216 * s)), 'amarillo', 1.)); M.pon(loft([[(x_frente(y, z) - 8, y, z) for y in np.linspace(*sorted((1055 * s, 1170 * s)), 4)] + [(x_frente(y, z) - 14, y, z) for y in np.linspace(*sorted((1055 * s, 1170 * s)), 4)[::-1]] for z in (1790, 2390)], 'vidrio'))
        M.pon(poste(-22, 22)); 
        for a, b in ((-1004, -18), (18, 1004)): M.pon(loft([[(x_frente(y, z) - 12, y, z) for y in (a, b)] + [(x_frente(y, z) - 18, y, z) for y in (b, a)] for z in (1790, 2390)], 'vidrio'))
        return M

    # rejas del parabrisas, calcadas: (x, y) en pixeles de cada barra, de una punta a la otra, y sus remaches
    REJA = dict(
        d=dict(barras=[((1780, 317.3), (1973.3, 340.7), 26), ((1780, 408.7), (1980, 427.6), 26), ((1780, 488.3), (1990, 502.9), 22), ((1776.7, 582.4), (2003.3, 591.6), 26)], postes=[None, ((1973.7, 340.5), (1999.3, 591.5), 34)]),
        i=dict(barras=[((1990, 344.3), (2173.3, 372.3), 26), ((1998.3, 430.7), (2181.7, 450), 26), ((2008.3, 503.3), (2189, 518.3), 22), ((2013.3, 592.6), (2200, 600), 26)], postes=[((1987.3, 343.5), (2013, 592.5), 34), ((2174.6, 372.4), (2198.6, 600), 34)]))
    REMACHES = [(1789, 317), (1829, 321.5), (1871, 327.5), (1907.5, 332.5), (1971.5, 342.5), (1792.5, 407), (1821, 411.5), (1866, 417), (1895, 418.5), (1917, 419.5), (1933, 421.5), (1950.5, 425), (1978.5, 428.5), (1782.5, 488.5), (1868.5, 492.5), (1909.5, 500), (1937, 500), (1989.5, 503.5), (1814.5, 585), (1860, 585), (1884, 586.5), (1955.5, 589), (1997.5, 591), (1987.5, 344), (2002.5, 349.5), (2026.5, 352.5), (2068.5, 356.5), (2091, 360.5), (2133.5, 365), (2165, 372.5), (1997.5, 428.5), (2023.5, 432.5), (2049, 434), (2097.5, 440.5), (2135, 445.5), (2181.5, 450), (2010, 503.5), (2079.5, 509), (2121, 512.5), (2188.5, 519), (2027.5, 591.5), (2070, 592.5), (2155.5, 597.5), (2199, 600), (1990.5, 382), (2016, 548)]

    @classmethod
    def jaula(cls):
        """rejas del parabrisas"""
        M = Malla(); n = np.array([653., 0, 106.]); n /= np.linalg.norm(n); o = np.array([x_frente(0, 1767) + 20, 0, 1767.]); X = lambda p: FOTO.plano(p, o, n)
        def barra(a, b, w, h=11, mat='oxido', s=0.): d = (b - a) / np.linalg.norm(b - a); w_ = np.cross(n, d); return loft([[p + w_ * u * w / 2 + n * (v + s) for u, v in ((-1, 0), (1, 0), (1, h), (-1, h))] for p in (a, b)], mat)
        for lado, R in cls.REJA.items():
            B = [(X(a), X(b), w) for a, b, w in R['barras']]; izq, der = R['postes']; en = lambda a, b, y: a + (b - a) * (y - a[1]) / (b[1] - a[1])
            if izq is None: B = [(en(a, b, -1046.), b, w) for a, b, w in B]; P = [(B[0][0], B[3][0], 38)]          # el poste del rincón queda atrás de los espejos
            else: P = [(X(izq[0]), X(izq[1]), izq[2])]
            P.append((X(der[0]), X(der[1]), der[2]))
            for a, b, w in B: M.pon(barra(a, b, w, 10))
            for a, b, w in P: d = (b - a) / np.linalg.norm(b - a); M.pon(barra(a - d * 14, b + d * 13, w, 12))
            hilo = lambda a, b, q: M.pon(tubo([a + n * q, b + n * q], 3.2, 4, mat='hierro', tapas=False)); paso = 40 if Calidad.fino else 50
            for k in (0, 2):                                                            # las dos mallas de alambre: entre las barras 1-2 y 3-4
                (a, b, _), (c, d, _) = B[k], B[k + 1]; m = int(np.linalg.norm(b - a) / paso)
                for i in range(1, m): t = i / m; hilo(a + (b - a) * t, c + (d - c) * t, 5)
                for i in range(1, 5): t = i / 5; hilo(a + (c - a) * t, b + (d - b) * t, 9)
        for p in cls.REMACHES: M.pon(tornillo(7, 6, 'perno'), marco(X(p) + n * 10, (0, 1, 0), np.cross(n, (0, 1, 0)), n))
        return M

    @classmethod
    def copete(cls):
        """la visera amarilla del letrero, con los dos huecos negros de las luces, sus cejas y las luces de galibo"""
        P = cls.perfil(); base = np.vstack([P[::-1], [(-1220, 2424), (1220, 2424)]]); L = []; xc = 80.
        for a in np.radians(np.linspace(0, 90, 6 if Calidad.fino else 5)): k = 1 - np.cos(a); L.append([(-24 + 104 * np.sin(a), y * (1 - .052 * k), 2424 + (z - 2424) * (1.046 - .136 * k)) for y, z in base])
        M = loft(L, 'amarillo', tapas=(True, False)); cara = np.array(L[-1])[:, 1:]; H = [anti(limpia(np.array([FOTO.x(p, xc)[1:] for p in PX[n]]), 4)) for n in ('hueco_der', 'hueco_izq')]
        V = np.vstack([cara] + H); M.mete(np.column_stack([np.full(len(V), xc), V]), tapa(cara, H), 'amarillo'); Kf = marco((xc, 0, 0), (0, 1, 0), (0, 0, 1))
        M.pon(loft([[(x_frente(y, 2424) * 1.0 + dx, y, z) for y in np.linspace(-1212, 1212, 17)] + [(-40, 1212, z), (-40, -1212, z)] for dx, z in ((18, 2408), (44, 2418), (48, 2436), (26, 2462))], 'amarillo'))
        for s, h, labio, luces in ((-1, H[0], 'labio_der', ((-870, 'rojo_luz'), (-663, 'ambar'))), (1, H[1], 'labio_izq', ((775, 'rojo_luz'), (567, 'ambar')))):
            M.pon(prisma(h, -48, 4, 3, 0, huecos=[dict(c=desfase(h, 17), h=44, b=5, bf=8, mat='negro')], mat='negro'), Kf)
            for y, m in luces: k = Kf @ T(y, 2581, -42); M.pon(torno([(0, 0), (85, 0), (85, 42), (80, 50), (76, 46), (0, 46)], None, 'negro'), k); M.pon(torno([(0, 38), (75, 38), (74, 50), (66, 62), (48, 70), (26, 75), (0, 76)], None, m), k)
            # ceja: del fondo del hueco al labio, que está calcado
            A = np.array([FOTO.x(p, 140) for p in PX[labio]]); A = camino(A, 15 if Calidad.fino else 11); yc = sum(y for y, _ in luces) / 2; n = len(A); u = np.linspace(-1, 1, n); B = A.copy(); B[:, 0] = xc - 40; B[:, 1] = yc + (A[:, 1] - yc) * .97; B[:, 2] -= 62 * np.abs(u) ** 5; C_ = (A + B) / 2; C_[:, 2] += 5
            X = tela(np.stack([B, C_, A], 1), 6, 'negro'); X.orienta(); M.pon(X.etiqueta('visera'))
        for y in (-182, 0, 182):
            z = 2882 - abs(y) * .06; k = marco((50, y + 18, z), (0, 1, 0), (-.55, 0, .83)); M.pon(prisma(redondo([(-29, -47), (29, -47), (35, 18), (19, 43), (-19, 43), (-35, 18)], 8, 2), -14, 6, 2, 0, mat='negro'), k); M.pon(prisma(redondo([(-26, -44), (26, -44), (32, 16), (17, 40), (-17, 40), (-32, 16)], 8, 2), 4, 30, 9, 0, 2, mat='ambar'), k)
        for s in (1, -1):                                                       # luz lateral en forma de gota
            n = np.array([.409, .913 * s, 0]); k = marco(np.array([38., 1192. * s, 2525.]) - n * 4, (-n[1], n[0], 0), (0, 0, 1), n); g = np.array([(-61, -4), (-36, 22), (21, 34), (55, 25), (61, -4), (52, -27), (21, -31), (-39, -20)], float) * (-s, 1); g = anti(redondo(g, 9, 3)); M.pon(prisma(desfase(g, -1), -8, 6, 2, 0, mat='negro'), k); M.pon(prisma(g, 4, 34, 13, 0, 3, mat='ambar'), k)
        for y in (-478, 402):
            M.pon(caja(xc - 4, xc + 6, y - 11, y + 11, 2440, 2848, 2, mat='oxido'))
            for z in np.linspace(2470, 2800, 5): M.pon(tornillo(7, 7, 'herraje'), marco((xc + 6, y, z), (0, 1, 0), (0, 0, 1)))
        for y in np.linspace(-1000, 1000, 46 if Calidad.fino else 24): M.pon(torno([(0, -2), (7, -2), (6, 3), (0, 5)], 6, 'amarillo'), marco((x_frente(y, 2424) + 40, y, 2450), (0, 1, 0), (-.5, 0, .86)))
        return M

    @staticmethod
    def en_frente(y, z, s=0.):
        """marco pegado al frente: x = hacia la izquierda del camión, y = arriba, z = hacia afuera"""
        e = 4.; n = np.array([1., -(x_frente(y + e, z) - x_frente(y - e, z)) / (2 * e), 0]); n /= np.linalg.norm(n); u = np.cross((0, 0, 1), n); return marco(np.array([x_frente(y, z), y, z]) + n * s, u, (0, 0, 1), n)

    @classmethod
    def cara(cls):
        """faros, direccionales, defensa, limpiadores, placas y las dos puertas de coche del frente"""
        M = Malla()
        def sobre_frente(m, d): V = m.verts(); W = np.array([(x_frente(y, z) + d + h, y, z) for y, z, h in V]); return Malla().mete(W, m.F, m.mat)
        for n, amp in (('placa_centro', 5), ('placa_esquina', 6)): g = arruga(60 + amp, amp, .4); M.pon(sobre_frente(lamina(cls.contorno(n, 'c', 'frente'), lambda y, z: g(y, z), 14, 110 if n == 'placa_centro' else 42, mat='lamina'), 16).etiqueta(n))
        for n in ('verde_f', 'roja_f'): M.pon(cls.puerta_coche(n, 'px').etiqueta(n))
        for y, a, b in ((-873, -80, 46), (790, -78, 32)): k = cls.en_frente(y, 1540, 0); g = redondo([(a, -72), (b, -72), (b + 3, 24), (b - 14, 78), (a + 20, 78), (a - 3, 34)], 24, 3); M.pon(prisma(desfase(g, -5), -10, 9, 3, 0, mat='negro'), k); M.pon(prisma(g, 6, 50, 18, 0, 3, mat='ambar'), k)
        for s in (1, -1):
            k = cls.en_frente(s * 818, 872, 2); M.pon(prisma(rect(-124, 124, -98, 92, 30, 4), -20, 34, 10, 0, 2, huecos=[dict(c=rect(-98, 98, -74, 68, 14, 3), h=22, b=6, mat='cromo')], mat='cromo'), k); M.pon(prisma(rect(-94, 94, -70, 64, 12, 3), 8, 26, 8, 0, 2, mat='faro'), k)
            k = cls.en_frente(s * 652, 838, 2); M.pon(prisma(rect(-34, 34, -40, 40, 8, 2), -10, 24, 6, 0, mat='ambar'), k); k = cls.en_frente(s * 536, 862, 2); M.pon(prisma(rect(-100, 100, -66, 66, 18, 3), -10, 28, 5, 0, huecos=[dict(c=rect(-84, 84, -50, 50, 12, 3), h=12, b=3, mat='negro')], mat='negro'), k); M.pon(prisma(rect(-82, 82, -48, 48, 12, 3), 6, 31, 8, 0, 2, mat='ambar_rojo'), k)
        M.pon(cls.hoja_esquina()); k = cls.en_frente(-1112, 852, 26); M.pon(prisma(rect(-68, 68, -54, 54, 10, 3), -14, 32, 8, 0, 2, mat='ambar'), k); k = cls.en_frente(-1196, 550, 0); M.pon(torno([(0, -4), (46, -4), (46, 8), (40, 14), (0, 14)], None, 'negro'), k)
        for a in range(6): M.pon(tornillo(6, 5, 'herraje'), k @ T(34 * np.cos(a * 1.047), 34 * np.sin(a * 1.047), 12))
        # defensa negra de tres lomos, que abraza las esquinas, y faldón
        a = np.linspace(.60, np.pi / 2, 7); ys = np.r_[-960 - 260 * np.cos(a), np.linspace(-960, 960, 9)[1:-1], 960 + 260 * np.cos(a[::-1])]; sec = [(-16, 432), (52, 434), (74, 448), (82, 470), (82, 506), (75, 520), (82, 534), (82, 580), (75, 594), (82, 608), (80, 660), (66, 690), (40, 704), (-16, 708)]
        sale = lambda y, z, d: (cls.en_frente(y, 700, d)[:3, 3] * (1, 1, 0) + (0, 0, z)); X = loft([[sale(y, z, d) for d, z in sec] for y in ys], 'negro'); X.orienta(); M.pon(X)
        M.pon(loft([[(x_frente(y, 700) + dx, y, z) for y in np.linspace(-1215, 1215, 17)] + [(-60, 1215, z), (-60, -1215, z)] for dx, z in ((-50, 330), (-6, 350), (4, 432))], 'negro_mate'))
        # limpiadores
        for base, punta, eje in (((1846, 634), (1938, 563), (-672, 1670)), ((2148, 640), (2058, 563), (566, 1676))):
            p, q = FOTO.x(base, 212), FOTO.x(punta, 200); X = Malla(); X.pon(tubo([p, p * .35 + q * .65 + (9, 0, 0), q], [12, 8, 6], 8, mat='negro')); X.pon(caja(-26, 25, -13, 13, -44, 10, 5, mat='negro'), marco(p, (0, 1, 0), (0, 0, 1))); X.pon(tubo([q + (-2, -262, -4), q + (2, -80, 2), q + (-2, 95, -3)], 5, 6, mat='negro')); M.pon(X.etiqueta('limpiadores'))
        # varilla con tensor en la esquina
        P = [np.array(cls.en_frente(y, z, 24)[:3, 3]) for y, z in ((-1217, 1447), (-1160, 1452), (-1090, 1457), (-1010, 1463))]; M.pon(tubo(P, 7, 8, mat='hierro'))
        for p, q in ((P[0], P[1]), (P[2], P[3])): M.pon(tubo([p + (q - p) * .25, p + (q - p) * .6], 15, 8, mat='hierro'))
        # herrajes a los lados del letrero TRANSPORTE
        for y in (-398, 372):
            M.pon(sobre_frente(lamina(rect(y - 15, y + 15, 1442, 1694, 3, 1), None, 8, 140, mat='oxido'), 9))
        for p in ((1913, 638), (1920, 638), (1908, 664), (1903, 673), (1907, 699), (1921.5, 706.5), (1928, 707.5), (1920.5, 717), (1928, 722.5), (2092, 637), (2097.5, 643.5), (2097, 666), (2105, 667.5), (2091, 706), (2091.5, 714), (2105, 698)): q = FOTO.x(p, x_frente(-398 if p[0] < 2000 else 372, 1560) + 12); M.pon(tornillo(8, 9, 'perno'), cls.en_frente(q[1], q[2], 6))
        return M

    @classmethod
    def hoja_esquina(cls):
        """remaches de la placa de la esquina"""
        M = Malla()
        for p in ((1645, 941), (1737, 954), (1757, 950), (1752, 1003), (1750, 1045), (1646, 1033), (1700, 943)):
            q = np.array([-1100., 860.])
            for _ in range(30): r = FOTO.x(p, x_frente(q[0], q[1]) + 26); q = q * .5 + r[1:] * .5
            M.pon(tornillo(9, 6, 'perno'), cls.en_frente(*q, 17))
        return M

    @classmethod
    def espejos(cls):
        """espejo doble en su arco de tubo (el izquierdo va plegado, como en la imagen) y espejos redondos con brazo"""
        M = Malla()
        def doble(tubo_xy, soporte, zs, n):
            """tubo_xy = tramo vertical del arco, n = hacia dónde dan la espalda las cabezas"""
            (x, y), (zt, zb) = tubo_xy, zs; X = Malla(); sx, sy = soporte; X.pon(tubo([(sx, sy, 2334), (x, y, zt), (x, y, zb), (sx, sy, 1739)], 9.5, None, 62, 'negro')); n = np.array([*n, 0]) / np.hypot(*n); h = np.array([-n[1], n[0], 0]) * np.sign(-n[1] * 1.) if n[1] < 0 else np.array([-1., 0, 0])
            for z in (2334, 1739): X.pon(caja(sx - 34, sx + 22, min(sy, np.sign(sy) * 1214), max(sy, np.sign(sy) * 1214), z - 28, z + 28, 4, mat='negro'))
            return X, n
        x, y, _ = FOTO.y((1776, 450), -1300); X, n = doble((x, y), (-6, -1240), (FOTO.y((1776, 308), -1300)[2], FOTO.y((1776, 603), -1300)[2]), (.8, -.6)); o = np.array([x, y, 0])
        for (a, b), zb in ((((1697, 350), (1763, 458)), 404), (((1702, 471), (1764, 580)), 525)):
            p, q = FOTO.plano(a, o, n), FOTO.plano(b, o, n); u = np.cross((0, 0, 1), n); w, hh = abs((q - p) @ u) / 2, abs(p[2] - q[2]) / 2; K = marco((p + q) / 2, u, (0, 0, 1), n); zz = FOTO.plano((1740, zb), o, n)[2] - (p + q)[2] / 2
            X.pon(prisma(rect(-w, w, -hh, hh, 13, 3), -44, 12, 13, 5, 2, mat='negro'), K); X.pon(prisma(rect(-w + 9, w - 9, -hh + 9, hh - 9, 9, 2), -47, -43, 0, 2, mat='espejo'), K); t = (np.array([x, y, 0]) - (p + q) / 2 * (1, 1, 0)) @ u; X.pon(caja(-w * .35, t, zz - 13, zz + 13, 8, 30, 4, mat='negro'), K)
            for e in (-.3, .1, .5): X.pon(tornillo(5, 4, 'herraje'), K @ T(e * w, zz + 9, 30))
        M.pon(X); x, y, _ = FOTO.y((2243, 450), 1400); X, n = doble((x, y), (-6, 1240), (FOTO.y((2240, 420), 1400)[2], FOTO.y((2243, 590), 1400)[2]), (.35, .94)); u = np.cross((0, 0, 1), n)
        for z0, z1 in ((2066, 2308), (1790, 2036)):
            K = marco(np.array([x, y, (z0 + z1) / 2]) + u * 70 * (1 if u[0] < 0 else -1), u, (0, 0, 1), n); w, hh = 72, (z1 - z0) / 2; X.pon(prisma(rect(-w, w, -hh, hh, 13, 3), -44, 12, 13, 5, 2, mat='negro'), K); X.pon(prisma(rect(-w + 9, w - 9, -hh + 9, hh - 9, 9, 2), -47, -43, 0, 2, mat='espejo'), K); X.pon(caja(min(0, 74 * np.sign(u[0])), max(0, 74 * np.sign(u[0])), -13, 13, 8, 30, 4, mat='negro'), K)
        M.pon(X)
        # redondos: la forma sale de la imagen, vista por la espalda
        X = Malla(); c = np.array([326., -1217., 1581.]); n = np.array([.62, -.76, .17]); n /= np.linalg.norm(n); u = np.cross((0, 0, 1), n); u /= np.linalg.norm(u); v = np.cross(n, u); K = marco(c, u, v, n); borde = [(1693, 652), (1703, 643), (1720, 636), (1755, 632), (1790, 637), (1808, 645), (1817, 653), (1811, 671), (1797, 690), (1780, 704), (1758, 710), (1738, 708), (1720, 697), (1704, 678), (1695, 663)]
        q = np.array([[(p - c) @ u, (p - c) @ v] for p in (FOTO.plano(b, c, n) for b in borde)]); q = redondo(q, 0); X.pon(prisma(q, -78, 6, 12, 10, 2, mat='negro'), K); X.pon(prisma(rect(-52, 56, -30, 36, 5, 2), 4, 14, 2, 0, mat='negro'), K); X.pon(loft([[(a * k, b * k + 4, z) for a, b in desfase(q, 9)] for k, z in ((1., -76), (.93, -90), (.70, -101), (.35, -107))][::-1], 'espejo'), K)
        for a, b in ((-40, 24), (2, 24), (44, 24), (-36, -20), (4, -21)): X.pon(tornillo(5, 4, 'herraje'), K @ T(a, b, 14))
        k = cls.en_frente(-1109, 1193, 0); X.pon(caja(-36, 36, -53, 53, -8, 12, 4, mat='negro'), k); b = k[:3, 3] + k[:3, 2] * 20
        P = [b + (0, 0, -40), b + (0, 0, 52), FOTO.x((1717, 800), b[0] + 26), FOTO.x((1745, 752), b[0] + 86), FOTO.x((1760, 716), b[0] + 148), K[:3, 3] + v * -62 + n * 16, K[:3, 3] + v * -24 + n * 12]; X.pon(tubo(P, 9, None, 34, 'negro'))
        for a, e in ((-26, 42), (26, 42), (-26, -42), (26, -42)): X.pon(tornillo(6, 5, 'herraje'), k @ T(a, e, 12))
        M.pon(X); M.pon(cls.espejo_lejano().etiqueta('espejo_lejano')); M.orienta(); return M

    @staticmethod
    def espejo_lejano():
        """el espejo redondo del lado izquierdo, visto casi de canto: cara, concha y brazo calcados"""
        X = Malla(); nf = np.array([-.769, -.639, 0.]); c = FOTO.x((2311, 660), 326.); u = np.cross((0, 0, 1), nf); K = marco(c, u, (0, 0, 1), nf); en = lambda p, h=0.: (lambda q: (q @ u, q[2]))(FOTO.plano(p, c + nf * h, nf) - c - nf * h)
        cara = redondo(np.array([en(p) for p in ((2289.3, 634), (2295, 630.5), (2303.3, 631.5), (2310.5, 636), (2312.6, 642), (2312.2, 657), (2311.4, 677), (2310.6, 690), (2305, 685), (2298.3, 676.7), (2292.7, 665), (2288.6, 650))]), 0)
        if area2(cara) < 0: cara = cara[::-1]
        m = cara.mean(0); fondo = np.mean([en(p, -96.) for p in ((2334, 640), (2335, 646), (2331, 661), (2326, 671), (2319, 684), (2322, 632))], 0); aro = lambda k, h, t=0.: [((m + (fondo - m) * t)[0] + (a - m[0]) * k, (m + (fondo - m) * t)[1] + (b - m[1]) * k, h) for a, b in cara]
        X.pon(loft([aro(.95, -3), aro(1., 4), aro(1.03, -4), aro(1.01, -22), aro(.93, -48, .22), aro(.74, -78, .62), aro(.44, -98, .9)][::-1], 'negro'), K); X.pon(loft([aro(.94, 2), aro(.80, 7), aro(.55, 11), aro(.25, 13)], 'espejo'), K)
        k = marco(FOTO.x((2328, 667), 408.), (0, 1, 0), (0, 0, 1), (1, 0, 0)); X.pon(caja(-16, 26, -18, 18, -14, 10, 4, mat='negro'), k); [X.pon(tornillo(6, 6, 'perno'), k @ T(a, b, 10)) for a, b in ((-6, 8), (14, 10), (6, -9))]
        P = [FOTO.x(p, x) for p, x in (((2330, 670), 404), ((2338.3, 679.5), 406), ((2339.3, 687), 402), ((2333.3, 697), 390), ((2316.7, 710), 362), ((2296.7, 723.3), 330), ((2276.7, 738.3), 298), ((2258.3, 755), 266), ((2240, 768.3), 236), ((2222, 781), 200))]; X.pon(tubo(P, 12.5, 10, 30, 'negro'))
        a, b = FOTO.x((2201.7, 710.7), 160), FOTO.x((2303, 711), 338); X.pon(tubo([a, b], 7.5, 8, mat='negro')); k = marco(b, (0, 1, 0), (0, 0, 1), (1, 0, 0)); X.pon(caja(-17, 17, -20, 20, -16, 18, 5, mat='perno'), k); [X.pon(tornillo(6, 7, 'perno'), k @ T(e, f, 18)) for e, f in ((-8, 10), (8, -10))]
        X.pon(tornillo(20, 6, 'negro'), marco(a, (0, 1, 0), (0, 0, 1), (1, 0, 0))); return X

    # ---------------------------------------------------------------- pala quitanieves
    GIRO = np.radians(-3.); PALA = marco((290., -1097., 0), (np.cos(GIRO), np.sin(GIRO), 0), (-np.sin(GIRO), np.cos(GIRO), 0), (0, 0, 1)); LARGA = 2140.
    piso = staticmethod(lambda u: 262. - .112 * u)

    @classmethod
    def en_pala(cls, p, v): K = cls.PALA; q = FOTO.plano(p, K[:3, 3] + K[:3, 0] * v, K[:3, 0]) - K[:3, 3]; return np.array([v, q @ K[:3, 1], q[2]])      # pixel -> (v al frente, u a lo largo, z)

    @classmethod
    def pala(cls):
        """hoja quitanieves hechiza, en su propio marco; se calcó de la imagen, donde va un poco girada y más baja de su punta izquierda"""
        M = Malla(); f, L, en = cls.piso, cls.LARGA, cls.en_pala; arr = [en(p, 0)[1:] for p in ((1782, 1018), (1900, 1011), (2000, 1007), (2100, 1003), (2190, 998), (2250, 975), (2303, 947))]; arr[0][0], arr[-1][0] = 0, L
        M.pon(loft([[(-60, u, f(u)), (-60, u, z - 4), (-54, u, z), (-6, u, z), (0, u, z - 6), (0, u, f(u))] for u, z in arr], 'oxido')); d = 292.
        M.pon(loft([[(-60, u, f(u) - 14), (-60, u, f(u)), (d - 8, u, f(u)), (d, u + k * 40, f(u) - 6), (d - 10, u + k * 40, f(u) - 14)] for k, u in zip((0, 0, 0, 0, 1), np.linspace(0, L + 8, 5))], 'oxido'))
        for u, z in ((4, 423), (L - 4, 690)): M.pon(prisma(np.array([(0, f(u) - 4), (d - 6, f(u) - 4), (0, z)], float), -6, 6, 1.5, mat='oxido'), marco((0, u, 0), (1, 0, 0), (0, 0, 1)))
        def costilla(a, b, w, va=26, vb=262): a, b = en(a, va), en(b, vb); b[1] = min(b[1], L - 8); b[2] = max(b[2], f(b[1]) + 6); M.pon(caja(-w, w, -w, w, -16, np.linalg.norm(b - a) + 8, 4, mat='oxido'), hacia(a, b, (0, 1, 0)))
        costilla((1791, 1097), (1892, 1279), 21); costilla((1988, 1027), (2132, 1268), 22); costilla((2253, 987), (2421, 1266), 18, 10, 250)
        def superficie(ar, ab, iz, de, v, grueso, mat, nu, nv, onda=lambda a, b: 0.):
            q = parche(PX[ar], PX[ab], PX[iz], PX[de], nu, nv); A = np.array([[en(q[i, j], v(i / (nu - 1), j / (nv - 1)) + onda(i / (nu - 1), j / (nv - 1))) for j in range(nv)] for i in range(nu)]); X = tela(A[:, ::-1], grueso, mat); X.orienta(); M.pon(X.etiqueta('pala_' + ar[:-7]))
        a_, b_ = (13, 13) if Calidad.fino else (9, 9); h = arruga(700, 1, .7); superficie('verde_arriba', 'verde_abajo', 'verde_izq', 'verde_der', lambda a, b: np.interp(b, [0, .42, .50, 1], [50, 96, 116, 240]), 9, 'lamina', a_, b_, lambda a, b: 9 * h(a * 640, b * 500))
        h2 = arruga(702, 1, .5); cr = lambda a, b: 10 * np.exp(-((a - .33 - .02 * b) / .05) ** 2) - 7 * np.exp(-((a - .42 - .02 * b) / .04) ** 2) + 12 * np.exp(-((a - .74 - .05 * b) / .06) ** 2) + 16 * np.sin(np.pi * a); superficie('azul_arriba', 'azul_abajo', 'azul_izq', 'azul_der', lambda a, b: np.interp(b, [0, .78, .86, .93, 1], [48, 300, 326, 334, 322]), 11, 'lamina', a_ + 4, b_ + 3, lambda a, b: cr(a, b) * min(1, 6 * b) * (1 - max(b - .86, 0) * 5) + 5 * h2(a * 1100, b * 700))
        # postes, travesaño, tirantes y brazos al bastidor
        u1, u2 = 789., 1618.
        for u in (u1, u2): M.pon(caja(-140, -48, u - 47, u + 47, 330 - u * .1, 1062, 5, mat='oxido')); M.pon(caja(-146, -42, u - 53, u + 53, 1058, 1070, 2, mat='oxido')); M.pon(caja(-840, -120, u - 38, u + 38, 352, 430, 5, mat='oxido')); M.pon(tubo([(-215, u, 392), (-110, u, 640)], 24, 8, mat='oxido'))
        M.pon(caja(-126, -62, u1, u2, 950, 1016, 5, mat='oxido'))
        for a, b in (((1963, 903), (1874, 1010)), ((2206, 913), (2247, 972))): a, b = en(a, -72), en(b, -32); M.pon(caja(-24, 24, -24, 24, -20, np.linalg.norm(b - a) + 12, 4, mat='oxido'), hacia(a, b, (1, 0, 0)))
        for p in ((2283, 990), (1797, 1040), (2190, 999)): q = en(p, 0); M.pon(tornillo(13, 12, 'herraje'), marco(q, (0, 1, 0), (0, 0, 1)))
        return M.movida(cls.PALA)

    # ---------------------------------------------------------------- entrada
    BISAGRA = (-52., -1238.)

    @classmethod
    def marco_entrada(cls):
        M = Malla(); K = DER
        for a, b, m in ((-884, -846, 'amarillo'), (-64, -2, 'amarillo')): M.pon(caja(a, b, 372, 2428, -60, 6, 3, mat=m), K)
        M.pon(caja(-884, -2, 2352, 2428, -60, 4, 3, mat='amarillo'), K); M.pon(caja(-846, -64, 372, 420, -60, 2, 3, mat='amarillo'), K); M.pon(caja(-836, -96, 336, 366, -60, 22, 4, mat='claro_metal'), K); X = caja(-846, -64, 372, 416, -420, -60, 2, mat='negro_mate'); X.pon(caja(-846, -64, 640, 660, -760, -330, 2, mat='negro_mate')); X.pon(caja(-846, -64, 372, 650, -350, -330, 2, mat='negro_mate')); [X.pon(caja(-836, -74, 414, 420, z - 6, z + 6, 0, mat='claro_metal')) for z in (-400, -90)]; X.pon(caja(-846, -64, 636, 664, -334, -322, 2, mat='claro_metal')); [X.pon(caja(*q, 2, mat='negro_mate')) for q in ((-868, -846, 372, 800, -760, -18), (-64, -44, 372, 800, -760, -62), (-846, -64, 650, 800, -772, -756))]; M.pon(X.etiqueta('escalon'), K)
        for z in np.linspace(470, 2320, 12): M.pon(torno([(0, -2), (6, -2), (5, 3), (0, 4)], 6, 'amarillo'), K, T(-30, z, 6)); M.pon(torno([(0, -2), (6, -2), (5, 3), (0, 4)], 6, 'amarillo'), K, T(-866, z, 6))
        return M

    @classmethod
    def puerta(cls):
        """las dos hojas con sus rejas y los dos cofres que las blindan (gira completa sobre el poste delantero)"""
        M = Malla(); K = DER
        for a, b, m0, m1 in ((-838, -451, -748, -475), (-368, -52, -353, -67)):                       # hoja y marco de su ventana, medidos en la imagen
            v = rect(m0 + 18, m1 - 18, 1701, 2336, 10, 2); M.pon(prisma(rect(a, b, 426, 2362), -44, -6, 4, pasantes=[dict(c=v, b=4)], mat='amarillo'), K); M.pon(caja(m0 + 6, m1 - 6, 1691, 2346, -34, -30, 0, mat='vidrio'), K)
            m = rect(m0, m1, 1687, 2350, 6, 2); i = rect(m0 + 27, m1 - 27, 1715, 2320, 4, 1); M.pon(prisma(m, -8, 12, 3, 0, pasantes=[dict(c=i, b=2)], mat='oxido'), K)
            for u in range(1, 5): x = m0 + 27 + (m1 - m0 - 54) * u / 5; M.pon(tubo([(x, 1711, 0), (x, 2324, 0)], 3.6, 4, mat='hierro', tapas=False), K)
            for u in range(1, 13): z = 1715 + 605 * u / 13; M.pon(tubo([(m0 + 23, z, 4), (m1 - 23, z, 4)], 3.6, 4, mat='hierro', tapas=False), K)
            for x in np.linspace(m0 + 14, m1 - 14, 4):
                for z in (1701, 2336): M.pon(tornillo(6, 5, 'herraje'), K, T(x, z, 12))
        for x, w, m in ((-441, 8, 'claro_metal'), (-410.5, 22, 'negro'), (-378, 8, 'claro_metal')): M.pon(caja(x - w, x + w, 426, 2362, -40, 2 if m == 'negro' else -4, 3, mat=m), K)
        return M

    # ---------------------------------------------------------------- letreros
    @staticmethod
    def letreros():
        """tres placas delgadas donde va rotulado el camión: banda del costado, copete y TRANSPORTE ESTUDIANTIL"""
        b = prisma(rect(-5862, -2105, 1437, 1645), -2, 2, 0, mat='amarillo').movida(DER); P = Camion.perfil(); f = lambda y: 2424 + (np.interp(y, P[:, 0], P[:, 1]) - 2424) * .875 - 34; ys = np.linspace(-460, 384, 9)
        c = prisma(np.array([(-460, 2446), (384, 2446)] + [(y, f(y)) for y in ys[::-1]], float), -2, 3, 0, mat='amarillo').movida(marco((80, 0, 0), (0, 1, 0), (0, 0, 1))); z0, z1 = 1444, 1692; t = loft([[(x_frente(0, z) + 3, y, z) for y in (-380, 354)] + [(x_frente(0, z) - 3, y, z) for y in (354, -380)] for z in (z0, z1)], 'amarillo'); return dict(banda=b, copete=c, transporte=t)

    # ---------------------------------------------------------------- atrás
    @classmethod
    def trasera(cls):
        """no se ve en la imagen: puerta de emergencia blindada con las mismas láminas, luces y defensa"""
        P = cls.perfil(); base = np.vstack([P[::-1], [(-1220, 640), (1220, 640)]]); L = []
        for a in np.radians(np.linspace(0, 90, 5)): k = 1 - np.cos(a); L.append([(ATRAS + 60 - 110 * np.sin(a), y * (1 - .07 * k), 640 + (z - 640) * (1 - .045 * k)) for y, z in base])
        M = loft(L, 'amarillo'); M.orienta(); x = ATRAS - 50; K = marco((x, 0, 0), (0, -1, 0), (0, 0, 1)); v = rect(-300, 300, 1500, 2140, 30, 3)
        M.pon(prisma(rect(-430, 430, 700, 2280, 30, 3), -20, 14, 6, 0, mat='amarillo'), K); M.pon(prisma(rect(-340, 340, 1450, 2190, 20, 3), 8, 26, 4, 0, pasantes=[dict(c=rect(-296, 296, 1494, 2146, 6, 1), b=2)], mat='oxido'), K); M.pon(caja(-300, 300, 1490, 2150, 6, 17, 0, mat='hueco'), K)
        for u in range(1, 10): M.pon(tubo([(-300 + 60 * u, 1490, 20), (-300 + 60 * u, 2150, 20)], 3.6, 4, mat='hierro', tapas=False), K)
        for u in range(1, 11): M.pon(tubo([(-300, 1490 + 60 * u, 24), (300, 1490 + 60 * u, 24)], 3.6, 4, mat='hierro', tapas=False), K)
        for s in (1, -1):
            for y, m in ((860, 'rojo_luz'), (650, 'ambar')): k = K @ T(s * y, 2560, -4); M.pon(torno([(0, -10), (92, -10), (92, 14), (84, 20), (0, 20)], None, 'negro'), k); M.pon(torno([(0, 12), (82, 12), (82, 26), (72, 42), (40, 56), (0, 60)], None, m), k)
            k = K @ T(s * 1010, 1330, 6); M.pon(prisma(rect(-62, 62, -150, 150, 14, 3), -14, 14, 4, 0, mat='negro'), k)
            for z, m in ((92, 'rojo_luz'), (0, 'ambar'), (-92, 'rojo_luz')): M.pon(torno([(0, 8), (42, 8), (42, 20), (30, 32), (0, 36)], None, m), k @ T(0, z, 0))
            M.pon(torno([(0, -10), (48, -10), (46, 26), (30, 44), (0, 50)], None, 'rojo_luz'), K @ T(s * 1120, 2470, -30))
        ext = lambda sec, a, b, mat: M.pon(loft([[(x, z, h) for h, z in sec] for x in (a, b)], mat), K); rie = lambda z0, z1: [(-4, z0), (14, z0 + 3), (21, z0 + (z1 - z0) * .2), (21, z0 + (z1 - z0) * .34), (11, z0 + (z1 - z0) * .44), (11, z0 + (z1 - z0) * .56), (21, z0 + (z1 - z0) * .66), (21, z0 + (z1 - z0) * .82), (14, z1 - 3), (-4, z1)]
        for s in (1, -1):
            for z0, z1 in ((1600, 1676), (1052, 1130)): ext(rie(z0, z1), *sorted((s * 446, s * 1108)), 'negro')
            for z in (960, 1420, 2330): M.pon(prisma(rect(*sorted((s * 446, s * 1092)), z - 15, z + 15, 2, 1), -4, 4, 2, 0, mat='amarillo'), K); [M.pon(torno([(0, 2), (7, 2), (6, 8), (0, 10)], 6, 'amarillo'), K @ T(s * y, z, 0)) for y in np.linspace(476, 1070, 11)]
            [M.pon(torno([(0, 12), (7, 12), (6, 18), (0, 20)], 6, 'amarillo'), K @ T(s * 404, z, 0)) for z in np.linspace(740, 2240, 19)]
            for z in (930, 1500, 2110): M.pon(caja(s * 430 - 26, s * 430 + 26, z - 44, z + 44, 8, 20, 4, mat='herraje'), K); M.pon(tubo([(s * 430, z - 50, 20), (s * 430, z + 50, 20)], 8, 8, mat='herraje'), K)
        M.pon(prisma(rect(-150, -60, 1345, 1372, 6, 2), 12, 30, 3, 0, mat='herraje'), K); M.pon(caja(-300, -60, 1348, 1369, 28, 40, 6, mat='herraje'), K)
        M.pon(caja(ATRAS - 150, ATRAS + 10, -1236, 1236, 560, 800, 18, 2, mat='negro')); M.pon(caja(ATRAS - 170, ATRAS + 10, -1250, 1250, 836, 850, 5, mat='negro_mate')); M.pon(prisma(rect(-190, 190, 1190, 1290, 8, 2), 14, 20, 2, 0, mat='claro_metal'), K); return M

    # ---------------------------------------------------------------- canastilla y carga
    @staticmethod
    def canastilla():
        M = Malla(); x0, x1, y0, z0, z1 = -7660., -5120., 860., 2905., 3098.; b = lambda a, c, w=14, h=14: M.pon(caja(-w, w, -h, h, 0, np.linalg.norm(np.subtract(c, a)), 3, mat='oxido'), hacia(a, c)); w = 14
        for z in (z0, z1):
            for s in (1, -1): b((x0, s * y0, z), (x1, s * y0, z))
            for x in (x0, x1): b((x, -y0, z), (x, y0, z))
        for s in (1, -1):
            for x in np.linspace(x0, x1, 7): b((x, s * y0, z0 - (96 if abs(x - x0) < 5 or abs(x - x1) < 5 else 20)), (x, s * y0, z1), 15, 15)
            for x in np.linspace(x0 + 420, x1 - 420, 4): b((x, s * y0, z0 - 100), (x, s * y0, z0), 13, 13)
            b((x0, s * y0, (z0 + z1) / 2 + 12), (x0 + 1500, s * y0, (z0 + z1) / 2 + 12), 7, 7)
        for x in (x0, x1):
            for y in np.linspace(-y0, y0, 5)[1:-1]: b((x, y, z0), (x, y, z1), 13, 13)
        for x in np.linspace(x0 + 200, x1 - 200, 7): b((x, -y0, z0 - 4), (x, y0, z0 - 4), 13, 8)
        return M

    @staticmethod
    def bulto(c, r, s, mat, n=(26, 13), alto=1., gira=0., amp=.14, boca=1):
        """costal lleno: panza floja, asiento plano, pliegues que se juntan en la boca amarrada (boca = hacia qué lado, 0 = sin boca)"""
        nu, nv = n if Calidad.fino else (16, 8); g = ruido1(s); az = np.random.default_rng(s); f1, f2 = az.uniform(0, 6.28, 2); V, F = [], []
        for j in range(nv + 1):
            for i in range(nu):
                t, f = 2 * np.pi * i / nu, np.pi * j / nv - np.pi / 2; p = np.array([np.sin(f), np.cos(f) * np.cos(t), np.cos(f) * np.sin(t)]); p = np.sign(p) * np.abs(p) ** .74; x = p[0] * (boca or 1); plie = np.clip((x - .15) / .85, 0, 1) if boca else 0.
                q = p * (1 + amp * g(p[0] * 260 + p[2] * 90, p[1] * 260 + p[2] * 60)); q[1:] *= 1 - .55 * plie ** 3 + (.045 + .07 * plie) * np.sin(5 * t + f1 + 1.5 * p[0]) + .035 * np.sin(9 * t + f2 - 2 * p[0]); q = q * r; q[2] = max(q[2], -r[2] * .62) + (0 if q[2] < 0 else -.10 * r[2] * plie); V.append(q)
        for j in range(nv):
            for i in range(nu): F.append((j * nu + i, j * nu + (i + 1) % nu, (j + 1) * nu + (i + 1) % nu, (j + 1) * nu + i))
        M = Malla().mete(np.array(V), F, mat, True)
        if boca: x = boca * r[0]; M.pon(torno([(0, -8), (.20 * r[1], -8), (.13 * r[1], 26), (.17 * r[1], 60), (.10 * r[1], 84), (0, 80)], 9, mat), T(x * .97, 0, 0) @ marco((0, 0, 0), (0, 1, 0), (0, 0, 1), (boca, 0, 0)))
        return M.movida(T(*c), Rot('z', gira))

    @classmethod
    def carga(cls):
        """lo que va amarrado en la canastilla, acomodado como se ve en la imagen"""
        M = Malla(); z = 2924.
        def bulto(px, y, fondo, s, mat, gira=0., amp=.14):
            """ocupa el recuadro (x0, y0, x1, y1) de la imagen, a la altura y del camión"""
            a, b = FOTO.y(px[:2], y), FOTO.y(px[2:], y); q = FOTO.proyecta(np.array([(0, 0, 0), (100, 0, 0), (0, 100, 0)]) + (a + b) / 2)[0][:, 0]; ax, ay = abs(q[1:] - q[0]) / 100; H = (px[2] - px[0]) / 2; fondo = min(fondo, .72 * H / ay); r = np.array([np.sqrt(H ** 2 - (fondo * ay) ** 2) / ax, fondo, max(a[2] - z, 60) / 1.74]); M.pon(cls.bulto(((a[0] + b[0]) / 2, y, z + r[2] * .62), r, s, mat, gira=gira, amp=amp * .6, boca=(-1, 1)[s % 2] if mat != 'lona_azul' else 0))
        bulto((338, 304, 408, 362), -690, 190, 1, 'lona_azul', 4, .10); bulto((410, 281, 480, 355), -600, 240, 2, 'costal', 0, .12); bulto((484, 296, 560, 345), -600, 220, 3, 'hule', 8); bulto((522, 290, 612, 332), -560, 260, 4, 'costal', -5, .16); bulto((604, 284, 690, 320), -420, 300, 5, 'costal', 10, .16); bulto((690, 284, 770, 318), -120, 340, 6, 'hule', 0); bulto((735, 288, 806, 318), 240, 330, 7, 'hule', 12)
        for c, r, s, m in (((-7300, 380, z + 86), (300, 250, 138), 8, 'hule'), ((-6660, 420, z + 102), (320, 270, 165), 9, 'lona_azul'), ((-6010, 470, z + 92), (300, 230, 150), 10, 'costal')): M.pon(cls.bulto(c, r, s, m, gira=(70, 82, 96)[s - 8], amp=.09, boca=int(m != 'lona_azul')))
        # dos tubos y las mangueras
        t = lambda P, y, r, m, **k: M.pon(tubo([FOTO.y(p, y) for p in P], r, 12 if Calidad.fino else 8, mat=m, **k)); t([(594, 225), (652, 260)], -260, 33, 'tubo_gris'); t([(636, 262), (668, 263), (706, 267), (738, 272)], -60, [46, 54, 50, 40], 'hule'); t([(733, 273), (764, 244)], -60, [34, 26], 'tubo_gris')
        t([(632, 262), (640, 244), (654, 233), (672, 232), (686, 246), (697, 274), (706, 316)], -420, 8, 'hule', radio=60); t([(640, 268), (660, 288), (690, 302), (706, 318)], -430, 17, 'hule', radio=100)
        for i in range(6 if Calidad.fino else 4): a = np.linspace(0, 2 * np.pi, 15); c = FOTO.y((520, 300), -600); M.pon(tubo([(c[0] + (210 - 6 * i) * np.cos(t_) + 8 * i, c[1] + 200 * np.sin(t_), z + 130 + 24 * i + 10 * np.sin(3 * t_ + i)) for t_ in a], 11, 5, mat='hule', tapas=False))
        return M

    # ---------------------------------------------------------------- ruedas
    @staticmethod
    def rueda(doble=False):
        """eje en y, centro en el origen, la cara de afuera mira a -y"""
        M = Malla(); R, w = RL, 122.; n = 48 if Calidad.fino else 30; P = [(292, -w + 26), (300, -w + 6), (340, -w - 6), (400, -w - 8), (432, -w), (452, -w + 12), (R, -w + 26), (R, w - 26), (452, w - 12), (432, w), (400, w + 8), (340, w + 6), (300, w - 6), (292, w - 26)]
        def llanta():
            m = torno(P + [P[0]], n, 'llanta'); m.F = [f for f in m.F if len(f) < n]; m.mat = m.mat[:len(m.F)]
            if Calidad.menudo:
                for i in range(n):                                                      # tacos del dibujo
                    if i % 2: continue
                    for z0, z1 in ((-w + 30, -34), (34, w - 30), (-26, 26)): a = 360 * (i + (.5 if z0 == -26 else 0)) / n; m.pon(caja(R - 6, R + 5, -17, 17, z0, z1, 0, mat='llanta'), Rot('z', a))
            return m
        rin = lambda: torno([(296, -w + 24), (290, -w + 16), (278, -w + 22), (270, -w + 60), (262, -40), (230, -26), (150, -34), (128, -58), (96, -60), (90, -96), (60, -104), (0, -106)] if False else [(0, -104), (56, -104), (62, -98), (66, -62), (128, -58), (150, -34), (228, -26), (262, -40), (272, -w + 58), (280, -w + 20), (292, -w + 12), (298, -w + 24), (292, -w + 40), (286, w - 40), (0, w - 46)], n, 'rin')
        A = Malla(); A.pon(llanta()); A.pon(rin())
        for i in range(10): a = np.radians(36 * i); A.pon(torno([(0, -4), (13, -4), (13, 16), (9, 20), (0, 20)], 6, 'herraje'), marco((172 * np.cos(a), 172 * np.sin(a), -32), (1, 0, 0), (0, -1, 0)))
        for i in range(8): a = np.radians(45 * i + 10); A.pon(torno([(0, -2), (22, -2), (22, 2), (0, 2)], 10, 'hueco'), marco((246 * np.cos(a), 246 * np.sin(a), -31), (1, 0, 0), (0, -1, 0)))
        E = marco((0, 0, 0), (1, 0, 0), (0, 0, -1)); M.pon(A, E)                    # z del torno -> y
        if doble: B = llanta(); B.pon(torno([(0, -60), (290, -60), (290, 60), (0, 60)], n, 'rin')); M.pon(B, E, T(0, 0, 2 * w + 34) if E[1, 2] > 0 else T(0, 0, -(2 * w + 34)))
        return M

    # ---------------------------------------------------------------- lo de abajo y lo de adentro
    @staticmethod
    def bastidor():
        M = Malla()
        for s in (1, -1): M.pon(caja(ATRAS + 60, 120, s * 420 - 38, s * 420 + 38, 560, 760, 6, mat='negro_mate'))
        for x in np.linspace(ATRAS + 200, -200, 8): M.pon(caja(x - 40, x + 40, -400, 400, 580, 720, 4, mat='negro_mate'))
        for x in (RUEDA['d'][0], RUEDA['t'][0]): M.pon(caja(x - 60, x + 60, -820, 820, RL - 60, RL + 60, 14, mat='negro_mate')); M.pon(torno([(0, -170), (120, -150), (190, -60), (190, 60), (120, 150), (0, 170)], None, 'negro_mate'), T(x, 0, RL) @ ZY)
        for x in (RUEDA['d'][0], RUEDA['t'][0]):
            for s in (1, -1):
                for i in range(4): M.pon(caja(x - 560 + 60 * i, x + 560 - 60 * i, s * 560 - 36, s * 560 + 36, 520 + 14 * i, 532 + 14 * i, 0, mat='negro_mate'))
        M.pon(tubo([(RUEDA['d'][0], 0, RL), (RUEDA['t'][0], 0, RL + 20)], 48, 10, mat='negro_mate')); M.pon(caja(-4700, -3500, 480, 1080, 380, 700, 40, 2, mat='negro_mate')); M.pon(tubo([(-1200, -300, 520), (-3200, -300, 470), (-7600, -520, 470), (ATRAS - 120, -760, 430)], 42, 10, 200, 'oxido')); M.pon(torno([(0, 0), (120, 0), (130, 12), (130, 700), (120, 712), (0, 712)], None, 'oxido'), T(-3400, -300, 470) @ marco((0, 0, 0), (0, 1, 0), (0, 0, 1)))
        for s in (1, -1):
            for a, b in ((ATRAS + 50, -6262), (-5168, -2032)): M.pon(caja(a, b, min(s * 1120, s * 1184), max(s * 1120, s * 1184), 430, 652, 8, mat='negro_mate'))          # viga de donde cuelgan las láminas de abajo
        M.pon(prisma(np.array([(ATRAS + 40, -1186), (-868, -1186), (-868, -760), (-60, -760), (-60, 1186), (ATRAS + 40, 1186)], float), 760, 800, 3, mat='negro_mate')); return M

    @staticmethod
    def interior():
        """asientos, volante, tablero y forros: se ven por el parabrisas y cuando se abre la puerta"""
        M = Malla(); z = 800; P = Camion.perfil(-46)
        for K, x1 in ((IZQ, -30), (DER, -872)):
            c = [(ATRAS + 84, 800)] + [p for cx in (-5643, -1473) for p in Camion._arco(cx, 524)[::-1] if p[1] > 800] + [(x1, 800), (x1, 2420), (ATRAS + 84, 2420)]; M.pon(prisma(np.array(c, float), -42, -34, 0, mat='interior_c'), K)
        M.pon(tela(np.array([[(x, y, zz) for y, zz in P] for x in (ATRAS + 84, -4000, -30)]), 5, 'interior_c'))
        M.pon(caja(-868, -836, -1176, -330, 800, 1560, 6, mat='interior_c')); M.pon(tubo([(-852, -340, 820), (-852, -340, 2150), (-852, -900, 2150)], 17, 8, 120, 'claro_metal')); M.pon(caja(-300, -100, -560, -330, 800, 1330, 20, 2, mat='negro_mate'))
        for i in range(9):
            x = -1500 - 720 * i
            for s in (1, -1): M.pon(caja(x - 210, x + 210, s * 330 if s > 0 else -1130, 1130 if s > 0 else -330, z + 330, z + 450, 20, mat='asiento')); q = caja(-45, 45, 330 if s > 0 else -1130, 1130 if s > 0 else -330, 0, 640, 20, mat='asiento'); M.pon(q, T(x - 200, 0, z + 420) @ Rot('y', -9)); M.pon(caja(x - 160, x + 160, s * 700 - 20, s * 700 + 20, z, z + 330, 0, mat='negro_mate'))
        M.pon(caja(-190, 40, -300, 1100, z + 60, 1740, 30, 2, mat='negro_mate')); M.pon(caja(-40, 40, -1100, -290, z - 300, 1740, 10, mat='negro_mate')); M.pon(caja(-700, -300, 420, 900, z + 360, z + 470, 24, mat='asiento')); M.pon(caja(-45, 45, 420, 900, 0, 700, 24, mat='asiento'), T(-700, 0, z + 440) @ Rot('y', -10)); a = np.linspace(0, 2 * np.pi, 19); c = np.array([-190., 660, 1800]); n = np.array([-.62, 0, .78]); u = np.array([0, 1., 0]); w = np.cross(n, u); M.pon(tubo([c + 225 * (np.cos(t) * u + np.sin(t) * w) for t in a], 14, 6, mat='negro_mate', tapas=False))
        for t in (0.5, 2.6, 4.7): M.pon(tubo([c, c + 220 * (np.cos(t) * u + np.sin(t) * w)], 11, 5, mat='negro_mate'))
        M.pon(tubo([c, c - n * 420], 26, 8, mat='negro_mate')); M.pon(prisma(np.array([(-1190, 800), (1190, 800), (1190, 2380), (900, 2700), (-900, 2700), (-1190, 2380)], float), 0, 20, 0, mat='interior_c'), marco((ATRAS + 80, 0, 0), (0, 1, 0), (0, 0, 1))); return M

    # ---------------------------------------------------------------- lado izquierdo (no se ve en la imagen)
    @classmethod
    def ventana_chofer(cls):
        """reja y vidrio de la ventana del chofer, hechos como los de la puerta"""
        M = Malla(); a, b, z0, z1 = -820, -180, 1765, 2330; M.pon(caja(a - 6, b + 6, z0 - 6, z1 + 6, -26, -20, 0, mat='vidrio')); M.pon(prisma(rect(a - 34, b + 34, z0 - 34, z1 + 34, 8, 2), -4, 14, 3, 0, pasantes=[dict(c=rect(a + 6, b - 6, z0 + 6, z1 - 6, 4, 1), b=2)], mat='oxido')); nx, nz = (13, 11) if Calidad.fino else (11, 9)
        for i in range(1, nx): x = a + (b - a) * i / nx; M.pon(tubo([(x, z0, 3), (x, z1, 3)], 3.4, 4, mat='hierro', tapas=False))
        for i in range(1, nz): z = z0 + (z1 - z0) * i / nz; M.pon(tubo([(a, z, 7), (b, z, 7)], 3.4, 4, mat='hierro', tapas=False))
        for x in np.linspace(a - 18, b + 18, 6):
            for z in (z0 - 18, z1 + 18): M.pon(tornillo(7, 6, 'herraje'), T(x, z, 14))
        return M


def media(xc): return T(2 * xc, 0, 0) @ Rot('z', 180)


def todo():
    """Las piezas únicas del camión. Cada una: n = nombre, M = malla, nodo del que cuelga, en = lugares donde va (la primera es donde se ve en la imagen),
    hoja = textura que le toca (A costado, B frente, C lo demás) y esc = qué tanta textura merece"""
    C = Camion; I = np.eye(4); L = []; K = marco((ATRAS - 50, 0, 0), (0, -1, 0), (0, 0, 1)); suyo = lambda n: DER @ T(0, 0, DATOS['paneles'][n]['d'] * 1000); atras = lambda n, dx, dz, h: K @ T(dx, dz, h) @ np.linalg.inv(suyo(n))
    def p(n, M, hoja, esc=1., nodo='cuerpo', en=(I,)): M.orienta(); L.append(dict(n=n, M=M.etiqueta(n), hoja=hoja, esc=esc, nodo=nodo, en=list(en)))
    # --- costado
    TRAS = dict(v2=(7095 - 800, 60, 38), v6=(4475 + 800, 60, 38), v8=(3155, -780, 22), bajo_rojo2=(3095 - 770, 520, 30), bajo_verde=(2380 + 770, 520, 30))
    for g, ns in C.GRUPOS.items():
        for n in ns.split(): p(n, C.lamina_colgada(n), 'A', .72 if n in ('puerta_verde', 'puerta_crema', 'lamina_esquina', 'bajo_cafe', 'bajo_azul', 'bajo_rojo', 'lamina_oxido', 'salpicadera_verde', 'tapa_tras') else 1.12 if g == 'chofer' else 1.05 if g in ('frente', 'tapa_d') else .9, 'puerta' if g == 'chofer' else 'cuerpo', [I] + ([] if n == 'lamina_esquina' else [media(C.GIRA[g])]) + ([atras(n, *TRAS[n])] if n in TRAS else []))
    for n, M in C.ventanas().items():
        k = int(n[1:]) if n[0] == 'v' else 0; p(n, M, 'A', .62 + .034 * k if k else .7, en=[I, media(-7765. if k == 1 else CENTRO)] + ([atras(n, *TRAS[n])] if n in TRAS else []))
    # --- frente
    e = C.letreros(); p('letrero_banda', e['banda'], 'B', 1.25, en=[I, media(-3983.5)]); p('letrero_copete', e['copete'], 'B', 1.35); p('letrero_transporte', e['transporte'], 'B', 1.35)
    p('cara', C.cara(), 'B', 1.2); p('copete', C.copete(), 'B', .95); p('frente', C.frente(), 'B', .8); p('jaula', C.jaula(), 'B', .75); p('espejos', C.espejos(), 'B', 1.); p('pala', C.pala(), 'B', .95, 'pala'); p('marco_entrada', C.marco_entrada(), 'B', .85); p('puerta', C.puerta(), 'B', .85, 'puerta')
    # --- lo demás
    p('pared', C.pared(True).movida(DER), 'C', .8); p('pared_izq', C.pared(False).movida(IZQ), 'C', .7); r = C.rieles(True).movida(DER); p('rieles', r, 'C', .7); p('rieles_izq', C.rieles(False).movida(IZQ), 'C', .5); p('ventana_chofer', C.ventana_chofer().movida(IZQ), 'B', .6)
    c = C.cofres()
    for i in range(12): x0, x1 = GAJOS[i], GAJOS[i + 1]; X = Malla(); V = c.verts(); q, cen = c.sueltas(); k = np.array([x0 <= cen[j][0] < x1 for j in q]); F = [f for f, s in zip(c.F, k) if s]; m = [m for m, s in zip(c.mat, k) if s]; X.mete(V, F, m); p(f'cofre{i}', X.filtra(lambda x, y, z: True), 'C', .8 + .025 * i, en=[I, media(CENTRO)])
    p('laminas_techo', C.laminas_techo(), 'C', .34); p('techo', C.techo(), 'C', .3); p('trasera', C.trasera(), 'C', .6); p('canastilla', C.canastilla(), 'C', .5); p('carga', C.carga(), 'C', .6); p('bastidor', C.bastidor(), 'C', .22); p('interior', C.interior(), 'C', .22)
    ru = lambda k, s: T(RUEDA[k][0], s * RUEDA[k][1], RL) @ (I if s < 0 else Rot('z', 180)); p('rueda', C.rueda(), 'C', .6, 'rueda', [ru('d', -1), ru('d', 1)]); p('rueda_doble', C.rueda(True), 'C', .5, 'rueda', [ru('t', -1), ru('t', 1)]); [p(f'eslabon{v}', eslabon().etiqueta('eslabon'), 'C', 1.15, 'cadena', []) for v in range(4)]
    return L


class Cadenas:
    """Las cadenas se dibujaron en pixeles sobre la imagen; aquí se lanzan sobre el modelo ya armado y quedan descansando en lo que tocan."""
    ALTO, GIRO = 14.5, (38., -52.)

    def __init__(self, mallas):
        """mallas = lo que estorba a las cadenas (ya en su lugar)"""
        from mathutils.bvhtree import BVHTree
        V, F, k = [], [], 0
        for m in mallas: V.append(m.verts()); F += [tuple(i + k for i in f) for f in m.F]; k += m.n
        self.V = np.vstack(V); self.B = BVHTree.FromPolygons([Vector(v) for v in self.V], F, epsilon=0.)

    def pega(self, o, d, lejos=30000.):
        h = self.B.ray_cast(Vector(o), Vector(d), lejos)
        if h[0] is None: return None
        n = np.array(h[1]); return h[3], n if n @ d < 0 else -n

    @staticmethod
    def suave(x, s, ancho):
        """promedio con pesos de campana a lo largo del camino"""
        W = np.exp(-.5 * ((s[:, None] - s[None]) / ancho) ** 2); W /= W.sum(1, keepdims=True); return W @ x

    def sobre(self, P, D, hueco=60.):
        """camino de rayos (origen P, dirección D) -> línea tendida sobre el modelo, sin meterse en los huecos angostos"""
        H = [self.pega(p, d) for p, d in zip(P, D)]; t = np.array([h[0] if h else np.nan for h in H]); N = np.array([h[1] if h else (np.nan,) * 3 for h in H]); i = np.arange(len(t)); ok = ~np.isnan(t); t = np.interp(i, i[ok], t[ok]); N = np.stack([np.interp(i, i[ok], N[ok, k]) for k in range(3)], 1)
        X = P + D * t[:, None]; s = np.r_[0, np.cumsum(np.minimum(np.linalg.norm(np.diff(X, axis=0), axis=1), 60.))]; ab = np.abs(s[:, None] - s[None]); m = np.where(ab < hueco, t[None], np.inf).min(1); m = np.minimum(self.suave(m, s, 34.), t); N = self.suave(N, s, 30.); N /= np.linalg.norm(N, axis=1, keepdims=True)
        sube = self.ALTO / np.clip(-np.sum(N * D, 1), .45, 1); return P + D * (m - sube)[:, None], N

    def de_pixeles(self, px, hueco=60.):
        q = camino(px, paso=5.); D = np.array([FOTO.rayo(p) for p in q]); return self.sobre(np.repeat(FOTO.C[None], len(q), 0), D, hueco)

    def correa(self, i, meta=None):
        """del lado derecho: de abajo (hasta donde se ve en la imagen) hasta media altura del techo, donde cruza por la canal que dejan las láminas (x = meta)"""
        abajo = DATOS['cadenas_px'][f'S{i}']; arriba = PX['correas'].get(f'S{i}', []); px = [p for p in abajo if not arriba or p[1] > arriba[0][1] + 6][::-1] + arriba[:4 if i else None]; X, N = self.de_pixeles(px); x1 = X[-1, 0]; s = np.linspace(330, LOMO.largo / 2, 16); s0 = LOMO.toca(px[-1], 50); s = s[s > (s0[1] if s0 else 0) + 25]
        meta = CORREAS[i] if meta is None else meta; x = meta + (x1 - meta) * np.exp(-(s - s[0]) / 70.); P, D = [], []
        for a, b in zip(x, s): n = LOMO.normal(b); p = LOMO.punto(b, 260); P.append((a, *p)); D.append((0, *-n))
        Y, M = self.sobre(np.array(P), np.array(D))
        if i: w = np.clip((s - 440) / 150, 0, 1)[:, None]; w = w * w * (3 - 2 * w); Z = np.array([(a, *LOMO.punto(b, 27.)) for a, b in zip(x, s)]); Y = Y * (1 - w) + Z * w          # en la canal va tensa, apenas abajo del filo de las láminas
        return np.vstack([X, Y]), np.vstack([N, M])

    def gola(self, px):
        """la cadena del copete: corre por la canal entre el techo y el copete, brinca la visera y baja junto al letrero. Cada punto se queda en su pixel;
        lo que se decide es qué tan adelante va (x): lo que dice gola_x o, si ahí hay algo que estorbe, encima de eso"""
        p = np.array(px, float); L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]; t = np.linspace(0, L[-1], int(L[-1] / 4)); q = np.stack([np.interp(t, L, p[:, k]) for k in (0, 1)], 1); x = np.interp(t, L, DATOS['gola_x'])
        for i, a in enumerate(q):
            r = FOTO.rayo(a); h = self.pega(FOTO.C, r)
            if h and x[i] > -20: x[i] = max(x[i], (FOTO.C + r * h[0])[0] + 13)
        x = self.suave(x[:, None], t, 7.)[:, 0]; X = np.array([FOTO.x(a, b) for a, b in zip(q, x)]); f = self.suave(np.clip((x + 34) / 110, 0, 1)[:, None], t, 7.); n = np.array([LOMO.normal(np.interp(y, LOMO.P[:, 0], LOMO.L)) for y in X[:, 1]]); N = np.hstack([f, n * (1 - f)]); return X, N / np.linalg.norm(N, axis=1, keepdims=True)

    def todas(self):
        """lista de (nombre, puntos, normales)"""
        out = []; R = {i: self.correa(i) for i in range(12)}; g = lambda X, N, c: ((X * (-1, -1, 1)) + (2 * c, 0, 0), N * (-1, -1, 1))
        for i in range(12):
            X, N = R[i]
            if i: Y, M = g(*self.correa(12 - i, 2 * CENTRO - CORREAS[i]), CENTRO)
            else: Y, M = g(*R[0], CORREAS[0]); Y, M = self.sobre(Y + M * 220., -M)          # la última se repite del otro lado y se vuelve a tender
            X, N = np.vstack([X, Y[::-1]]), np.vstack([N, M[::-1]])
            out.append((f'S{i}', X, N))
        grupos = {-7190.: 'D1 D2 D3 D5', -3600.: 'D6 D7 D8 D9', CENTRO: 'X1 X2', RUEDA['d'][0]: 'R1 R2', RUEDA['t'][0]: 'R3 R4 R5', -455.: 'D11 D12 E1'}
        for n, px in DATOS['cadenas_px'].items():
            if n[0] == 'S' and n != 'S12': continue
            X, N = self.gola(px) if n == 'S12' else self.de_pixeles(px, 140. if n[0] == 'P' else 60.); out.append((n, X, N))
            for c, v in grupos.items():
                if n in v.split():
                    Y, M = g(X, N, c); q = (Y[:, 0] < -30) & (Y[:, 0] > ATRAS + 20)          # sin puntas al aire fuera del costado
                    if q.sum() > 8: out.append((n + '_izq', Y[q], M[q]))
        return out

    def matrices(self, paso=44.):
        """nombre -> lista de (matriz, variante), una por eslabón (x a lo largo). La variante dice la postura (0-1) y el tono (+2) de su textura"""
        sal = {}
        for n, X, N in self.todas():
            L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(X, axis=0), axis=1))]; X = np.stack([self.suave(X[:, k], L, 16.) for k in range(3)], 1); L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(X, axis=0), axis=1))]; m = max(1, int(round(L[-1] / paso))); s = (np.arange(m) + .5) * L[-1] / m; f = lambda A, q: np.stack([np.interp(q, L, A[:, k]) for k in range(A.shape[1])], 1); P, Q = f(X, s), f(N, s); D = f(X, np.minimum(s + 21, L[-1])) - f(X, np.maximum(s - 21, 0)); D /= np.linalg.norm(D, axis=1, keepdims=True); rng = np.random.default_rng(len(n) + m); sal[n] = []
            for i in range(m):
                u = Q[i] - D[i] * (Q[i] @ D[i]); u /= np.linalg.norm(u); w = np.cross(D[i], u); a = np.radians(self.GIRO[i % 2] + rng.normal() * 6); y = np.cos(a) * w + np.sin(a) * u; sal[n].append((marco(P[i], D[i], y), i % 2 + 2 * int(rng.random() < .4)))
        return sal
