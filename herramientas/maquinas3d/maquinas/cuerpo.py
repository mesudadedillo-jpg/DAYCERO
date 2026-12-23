"""El cuerpo del Arañoide: domo de ocho lados, rostro con los dos ojos, rejillas, tubos y chasis.
Marco: x al frente, y a la izquierda del robot, z arriba, milímetros desde el piso. Medido en la imagen por pares simétricos."""
import numpy as np
from .piezas import *

EJES = [30., 71., 112., 150.]        # por dónde salen las patas (grados desde el frente, de cada lado)
REJE = 695.                          # radio del eje de giro de cada coxa
ZC = 637.
up = np.array([0, 0, 1.])

def en_cara(n, o, giro=(0, 0, 1)):
    """marco sobre una cara: z hacia afuera, y lo más parecido a 'giro'"""
    n = np.array(n, float); n /= np.linalg.norm(n); y = np.array(giro, float); y = y - n * (y @ n); y /= np.linalg.norm(y); return marco(o, np.cross(y, n), y, n)

def sobre(plano, x, y):
    """punto del plano (n, d) con esa x, y"""
    n, d = plano; return np.array([x, y, (d - n[0] * x - n[1] * y) / n[2]])


class Cuerpo:
    @classmethod
    def todo(cls):
        M = Malla(); M.pon(cls.cubierta()); M.pon(cls.tapa_de_arriba()); M.pon(cls.rostro())
        lado = Malla(); lado.pon(cls.diagonal()); lado.pon(cls.costado()); lado.pon(cls.tubos()); lado.pon(cls.diagonal(True)); M.pon(lado.con_espejo(1)); M.pon(cls.zaga()); M.pon(cls.chasis()); M.orienta(); return M

    # ---------------------------------------------------------------- arriba
    @staticmethod
    def cubierta():
        """placa plana alrededor del aro, con los cojines cuadrados"""
        P = [(300, 60), (330, 172), (397, 242), (254, 432), (150, 440), (120, 404), (-190, 404), (-215, 440), (-262, 432), (-404, 242), (-420, 200)]; c = np.array(P + [(x, -y) for x, y in P[::-1]], float)
        M = prisma(c, 1080, 1150, 4, 0)
        for x, y, a in ((302, 287, 43.5), (302, -287, -43.5), (-298, 314, 133.4), (-298, -314, -133.4)):
            M.pon(prisma(rect(-37, 37, -32, 32, 3, 1), 0, 14, 7, 0), T(x, y, 1149), Rot('z', a))
        for s in (1, -1):                                      # ranura de tres tramos junto a la rejilla
            M.pon(tubo([(-150, 352 * s, 1150.5), (-138, 384 * s, 1150.5), (98, 384 * s, 1150.5), (110, 356 * s, 1150.5)], 4.2, 6, mat='hondo'))
        return M

    @staticmethod
    def tapa_de_arriba():
        """aro cónico con muescas y escotilla"""
        MU = ((0, 9.5), (46, 6), (-46, 6), (92, 6), (-92, 6), (137, 6), (-137, 6), (180, 9.5))
        if not Calidad.menudo: return torno([(0, 1130), (328, 1130), (328, 1160), (284, 1197), (250, 1200), (0, 1200)], 40)
        g = set(np.round(np.arange(0, 360, 5.0), 3))
        for c, w in MU: g = {a for a in g if abs((a - c + 180) % 360 - 180) > w + .6 or abs((a - c + 180) % 360 - 180) < w - .8} | {round((c + k) % 360, 3) for k in (-w, -w + .28, w - .28, w)}
        g = np.array(sorted(g)); a = np.radians(g); n = len(a); mu = np.zeros(n)
        for c, w in MU: mu[np.abs((g - c + 180) % 360 - 180) < w - .1] = 1
        def cir(r, z, h=0): return np.stack([(r - h * mu * .677) * np.cos(a), (r - h * mu * .677) * np.sin(a), z - h * mu * .735], 1)
        L = [cir(334, 1140), cir(334, 1149), cir(323, 1152), cir(323, 1160), cir(318, 1165), cir(313, 1169.5), cir(312.6, 1169.9, 13), cir(292.4, 1188.4, 13), cir(292, 1188.8), cir(286, 1194.5), cir(281, 1197.5), cir(256, 1198), cir(254, 1194), cir(250.5, 1194), cir(249.2, 1186), cir(249, 1160)]
        M = Malla(); M.pon(loft(L, mats=['hondo', 'hondo'] + ['acero'] * 9 + ['hondo'] * 4))
        G = []                                                        # la escotilla con cuatro grapas marcadas
        for t in (47, 133, -47, -133):
            m = Rot('z', t); q = lambda P: (np.column_stack([np.array(P, float), np.zeros(len(P))]) @ m[:3, :3].T)[:, :2]
            G += [dict(c=q([(176, -30), (232, -30), (232, -25), (181, -25), (181, 25), (232, 25), (232, 30), (176, 30)]), h=4, b=0, mat='hondo')]
        b = np.arange(72) * 2 * np.pi / 72; M.pon(prisma(np.column_stack([248.5 * np.cos(b), 248.5 * np.sin(b)]), 1150, 1199.6, 1.2, 0, huecos=G))
        for t, r in ((20, 225), (75, 238), (-20, 236), (110, 232), (-75, 233), (200, 236), (160, 238)): M.pon(tornillo(3.4, 2), Rot('z', t), T(r, 0, 1199.5))
        return M

    # ---------------------------------------------------------------- rostro
    ARR = [(309, 1150), (470, 1147), (661, 1076), (723, 1041)]                  # perfil de enfrente (x, z)
    MARCO = [(223, 1041), (284, 1002), (286, 878), (216, 810), (104, 811), (86, 787)]      # contorno del marco (y, z), mitad izquierda
    ABRE = [(213, 1024), (263, 985), (264, 885), (208, 830), (93, 831), (76, 806)]          # abertura

    @classmethod
    def rostro(cls):
        nc, dc = plano3((723, 0, 1041), (723, 1, 1041), (751, 0, 810), (2000, 0, 900)); x_cara = lambda z: (dc - nc[2] * z) / nc[0]
        E = cls.ARR; ja, q, jb = (397, 242, 1149), (668, 216, 1077), (640, 310, 1027); cen = (400, 0, 950); lej = lambda v: 2 * np.array(v, float) - cen
        ca, cl, cb, cd = [(x_cara(z), y, z) for y, z in cls.MARCO[:4]]
        P = dict(plano=((0, 0, 1), 1150.), cuesta=plano3((E[1][0], 0, E[1][1]), (E[1][0], 1, E[1][1]), (E[2][0], 0, E[2][1]), (500, 0, 3000)), cofre=plano3((E[2][0], 0, E[2][1]), (E[2][0], 1, E[2][1]), (E[3][0], 0, E[3][1]), (700, 0, 3000)), cara=(nc, dc - 42), atras=((-1, 0, 0), -300.))
        for s, n in ((1, 'i'), (-1, 'd')):
            f = lambda v: (v[0], v[1] * s, v[2]); fu = (500, 4000 * s, 900)
            P['cachete' + n] = plano3(f(ja), f(q), f(jb), (500, 2000 * s, 3000)); P['ceja' + n] = plano3(f(q), f(ca), f(cl), (800, 3000 * s, 2500)); P['sien' + n] = plano3(f(cl), f(cb), f(jb), (1500, 3000 * s, 900)); P['quijada' + n] = plano3(f(cb), f(cd), (640, 300 * s, 830), (1200, 2500 * s, -1500))
            P['junta' + n] = plano3(f((330, 176, 1150)), f((397, 242, 1150)), f((397, 242, 800)), (300, 4000 * s, 1000)); P['poste' + n] = ((0, s, 0), 318.)
        P['abajo'] = plano3((760, 0, 806), (760, 1, 806), (560, 0, 790), (600, 0, -3000)); nz = np.array(P['cuesta'][0]); base = np.array([E[1][0], 0, E[1][1]]); K = en_cara(nz, base, (1, 0, 0)); L = np.hypot(E[2][0] - E[1][0], E[2][1] - E[1][1]); xs = (601 - 470) / np.cos(np.arcsin(nz[0]))
        borde = lambda k: [(-150 + k, 8 + k), (-151 + k, xs - k * .4), (-112 + k * .4, L - 13 - k), (112 - k * .4, L - 13 - k), (151 - k, xs - k * .4), (150 - k, 8 + k)]; en3 = lambda c, h: [tuple((K @ np.array([a, b, h, 1.]))[:3]) for a, b in c]
        CH = dict(cuesta=[dict(c=en3(borde(-2.4), 0), h=16, b=0, mat='hondo')], plano=[dict(c=[(318, -147.4, 1150), (453, -151.6, 1150), (453, 151.6, 1150), (318, 147.4, 1150)], h=16, b=0, mat='hondo')])
        M = convexo(P, 5, {('cuesta', 'cofre'): 7, ('plano', 'cuesta'): 4, ('cara', 'cofre'): 0, ('cara', 'cejai'): 0, ('cara', 'cejad'): 0, ('cara', 'sieni'): 0, ('cara', 'siend'): 0, ('cara', 'quijadai'): 0, ('cara', 'quijadad'): 0, ('cara', 'abajo'): 0}, CH, mats=dict(cara='interior'))
        # marco de los ojos: aro hecho con cuatro contornos
        com = lambda L, dx, k=0: np.array([(x_cara(z) + dx, y, z) for y, z in L] + [(x_cara(z) + dx, -y, z) for y, z in L[::-1]], float)
        ext = com(cls.MARCO, 0); cenm = np.array([0, 0, 920.]); atras = ext.copy()
        # hacia atrás sigue la inclinación de cada faceta
        g = dict(zip(range(6), [(-44, 1.0, 25), (-44, 13, 17), (-44, 12, -2), (-44, 14, -3), (-44, 2, -3), (-44, 0, -3)]))
        for i in range(6):
            dx, dy, dz = g[i]; atras[i] += (dx, dy, dz); atras[11 - i] += (dx, -dy, dz)
        def encoge(L, k, dx):
            c = np.array([(y, z) for y, z in L] + [(-y, z) for y, z in L[::-1]], float); c2 = desfase(c[::-1], k)[::-1] if area2(c) < 0 else desfase(c, k); return np.array([(x_cara(z) + dx, y, z) for y, z in c2])
        lz = [atras, encoge(cls.MARCO, 0, -5), encoge(cls.MARCO, 4.5, 0), encoge(cls.ABRE, -4, 0), encoge(cls.ABRE, 0, -4), encoge(cls.ABRE, 2, -43)]; M.pon(loft(lz, cierra=True, mats=['acero', 'claro', 'acero', 'claro', 'interior', 'interior']) if True else M)
        # la pestaña de abajo cierra por detrás
        M.pon(caja(690, 716, -92, 92, 789, 838, 2, mat='interior'))
        # panel de enfrente con su ranura alrededor, tornillos, línea y asas
        z = lambda x: float(np.interp(x, [E[0][0], E[1][0], E[2][0]], [E[0][1], E[1][1], E[2][1]]))
        M.pon(prisma(borde(0), -30, 2.0, 1.4, 0), K); M.pon(prisma([(320.4, -145), (450.6, -149.2), (450.6, 149.2), (320.4, 145)], 1118, 1151.8, 1.4, 0, huecos=[dict(c=rect(342, 354, -74, 74, 6, 3), h=7, b=1, mat='hondo')]))
        M.pon(tubo([(434, -112, 1152), (434, 112, 1152)], 3.4, 6, mat='claro'))
        for y in (-116, 116): M.pon(tornillo(6, 4), T(434, y, 1151.5))
        for x, y in ((503, 114), (603, 122)):
            for s in (1, -1): p = sobre(P['cuesta'], x, y * s); M.pon(tornillo(8.5, 5), en_cara(nz, p + nz * 1.8))
        for s, n in ((1, 'i'), (-1, 'd')):
            M.pon(tornillo(8.5, 5), en_cara(P['cuesta'][0], sobre(P['plano'], 436, 184 * s))); nn = P['cachete' + n]; M.pon(tornillo(7, 5), en_cara(nn[0], sobre(nn, 612, 258 * s)))
            a, b = sobre(P['cuesta'], 612, 182 * s), sobre(P['cofre'], 672, 186 * s); M.pon(tubo([a - (0, 0, 6), a + (4, 0, 13), b + (-4, 0, 13), b - (2, 0, 8)], 7, 10, 9, mat='claro'))
            # poste vertical junto a la junta
            M.pon(convexo(dict(z1=((.1, 0, 1), 1022 + 64), z0=((0, 0, -1), -838), x1=((1, 0, 0), 652), x0=((-1, 0, 0), -540), y1=((-.0, s, 0), 346), y0=((0, -s, 0), -250)), 5)); M.pon(caja(640, 655, min(322 * s, 336 * s), max(322 * s, 336 * s), 872, 884, 1.5, mat='hondo'))
        M.pon(cls.ojos(x_cara)); return M

    @staticmethod
    def ojos(x_cara):
        M = Malla(); fondo = x_cara(936) - 42
        eje = lambda y, z: marco((fondo, y, z), (0, 1, 0), (0, 0, 1))
        for y in (148, -148):
            m = eje(y, 936)
            M.pon(torno([(0, -6), (80, -6), (80, 16), (76, 20), (70, 20), (69, 14), (0, 14)], mat='interior'), m)                                  # carcasa de atrás
            M.pon(torno([(52, 6), (62, 6), (62, 58), (60, 63), (54, 65), (50, 62), (48.5, 56), (48.5, 12), (52, 6)][:-1], 48, 'aro_ojo') if False else torno([(0, 8), (63, 8), (63, 60), (60.5, 64.5), (54, 66), (50.5, 63), (49, 58), (47, 34, 'vidrio'), (44, 32), (43, 24), (36, 22), (35, 14), (0, 14)], 48, 'aro_ojo'), m)
            M.pon(torno([(0, 12), (33, 12), (33, 20), (31, 24), (24, 28), (13, 31), (0, 32)], 32, 'ojo'), m)
        # centro: placa en X, pantallita, perillas
        m = eje(0, 936); X = redondo([(-44, 84), (-30, 84), (-24, 62), (24, 62), (30, 84), (44, 84), (52, 66), (34, 38), (30, 20), (30, -10), (40, -26), (58, -44), (50, -66), (36, -72), (24, -40), (-24, -40), (-36, -72), (-50, -66), (-58, -44), (-40, -26), (-30, -10), (-30, 20), (-34, 38), (-52, 66)], 3, 2)
        M.pon(prisma(X, 0, 15, 2.5, 0, mat='interior'), m); M.pon(prisma(rect(-25, 25, -20, 32, 5, 2), 10, 20, 2, 0, huecos=[dict(c=rect(-20, 20, -14, 27, 3, 2), h=6, b=1)], mat='interior'), m); M.pon(caja(-13, 13, 4, 21, 12, 24, 2.5, mat='aro_ojo'), m); M.pon(caja(-46, 46, 40, 60, 0, 9, 2, mat='interior'), m)
        for s in (1, -1):
            M.pon(torno([(0, 0), (17, 0), (17, 14), (13, 18), (13, 24), (10, 28), (5, 28), (4, 24), (0, 24)], 16, 'aro_ojo'), m, T(54 * s, 76)); M.pon(torno([(0, 0), (15, 0), (15, 24), (12, 27), (12, 44), (9, 48), (9, 56), (6, 59), (0, 59)], 16, 'aro_ojo'), m, T(57 * s, -70))
            M.pon(prisma(redondo([(20 * s, -52), (32 * s, -52), (32 * s, -84), (22 * s, -88), (17 * s, -82), (17 * s, -60)], 2, 1), 0, 20, 3, 0, mat='interior'), m)
            for y, z in ((236, 64), (240, -70), (110, -92)): M.pon(tornillo(5, 5, 'aro_ojo'), m, T(y * s, z, 0))
        M.pon(caja(-88, 88, -128, -96, -2, 8, 3, mat='interior'), m); return M

    # ---------------------------------------------------------------- diagonales
    @staticmethod
    def diagonal(tras=False):
        """sector con la perilla; el de atrás lleva una tapa de servicio"""
        az = np.radians(39.7); h = np.array([np.cos(az), np.sin(az), 0]); t = np.array([-np.sin(az), np.cos(az), 0]); d0, z0, d1, z1 = 453., 1149., 727.5, 1026.
        cue = plano3(h * d0 + up * z0, h * d0 + up * z0 + t, h * d1 + up * z1, up * 5000); P = dict(cuesta=cue, pared=(h, d1), dentro=((-h[0], -h[1], 0), -d0 + 6), abajo=((0, 0, -1), -846.), falda=plano3(h * d1 + up * 872, h * d1 + up * 872 + t, h * 690 + up * 846, h * 3000 + up * 700))
        P['junta'] = plano3((399, 246, 900), (640, 352, 900), (640, 352, 1000), (700, -3000, 950)); P['tubos'] = plano3((254, 432, 900), (402, 655, 900), (402, 655, 1000), (-3000, 3000, 950))
        s2 = lambda x, y: sobre(cue, x, y); H = {}; bis = {('cuesta', 'pared'): 15, ('pared', 'junta'): 7, ('pared', 'tubos'): 10, ('pared', 'falda'): 8}
        nicho = [s2(*p) for p in ((388, 292), (408, 296), (530, 366), (531, 384), (412, 566), (396, 560), (302, 430), (306, 418))]; H['cuesta'] = [dict(c=nicho, h=19, b=3, bf=2, mat='hondo2')]
        S = lambda y, z: h * d1 + t * ((y - d1 * h[1]) / t[1]) + up * z; H['pared'] = [dict(c=[S(427, 954), S(436, 966), S(566, 966), S(578, 954), S(578, 906), S(566, 894), S(436, 894), S(427, 906)], h=24, b=4, bf=0, mat='hondo')]
        M = convexo(P, 6, bis, H, seg=3)
        # rejilla de la pared: barras redondas
        for k in range(9): y = 440 + k * 15.6; p = S(y, 930) - h * 15; M.pon(tubo([p - up * 38, p + up * 38], 7.2, 8, mat='acero'))
        # perilla
        n = cue[0]; c = s2(410, 410); K = en_cara(n, c - n * 19, (-1, 0, 0))
        if not tras:
            M.pon(torno([(0, -4), (74, -4), (74, 6), (71, 9), (66, 9), (65, 5), (0, 5)]), K); M.pon(torno([(0, 2), (61, 2), (62, 8), (62, 21), (56, 29), (44, 31), (42.5, 28.5), (40.5, 28.5), (39, 31), (0, 31)]), K)
            for i in range(8): a = 45 * i + 12; M.pon(caja(55, 66, -10, 10, 8, 23, 2.5), K, Rot('z', a))
            M.pon(torno([(0, 30), (4, 30), (4, 32), (0, 32)], 8, 'hondo'), K, T(50, 8, -2)); M.pon(tornillo(5, 4), K, T(-78, 72, 0)); M.pon(tornillo(6, 4), K, T(96, -52, 0))
        else:
            M.pon(caja(-70, 70, -58, 58, -3, 13, 5), K); M.pon(caja(-52, 52, -40, 40, 10, 17, 3), K)
            for i in range(5): M.pon(caja(-38 + 17 * i, -30 + 17 * i, -28, 28, 14, 22, 2), K)
            for x in (-60, 60):
                for y in (-48, 48): M.pon(tornillo(5, 4), K, T(x, y, 13))
        for x, y in ((582, 356), (389, 602)): M.pon(tornillo(9.5, 5.5), en_cara(n, s2(x, y)))
        for x, y in ((402, 270), (290, 420)): M.pon(torno([(0, -3), (6, -3), (6, 1), (4, 1.5), (0, 1.5)], 10, 'hondo'), en_cara(n, s2(x, y)))
        for y, z in ((386, 978), (386, 880), (628, 990), (628, 893)): M.pon(tornillo(9, 5.5), en_cara(h, S(y, z)))
        if tras: E = np.eye(4); E[0, 0] = -1; M = M.movida(T(-8, 0, 0), E)
        return M

    # ---------------------------------------------------------------- costados
    @staticmethod
    def costado():
        M = Malla(); base = plano3((0, 402, 1158), (1, 402, 1158), (0, 704, 1078), up * 9000); fuera = plano3((0, 704, 1078), (1, 704, 1078), (0, 805, 1030), up * 9000)
        P = dict(base=base, fuera=fuera, pared=((0, 1, 0), 805.), dentro=((0, -1, 0), -396.), abajo=((0, 0, -1), -850.), falda=plano3((0, 805, 884), (1, 805, 884), (0, 764, 850), (0, 3000, 500)), frente=plano3((108, 402, 900), (148, 805, 900), (148, 805, 1000), (3000, 600, 950)), tras=plano3((-184, 402, 900), (-196, 805, 900), (-196, 805, 1000), (-3000, 600, 950)))
        f = lambda x, y: sobre(fuera, x, y); w = lambda x, z: np.array([x, 805., z]); H = dict(fuera=[dict(c=[f(-140, 738), f(84, 738), f(90, 782), f(-148, 782)], h=5, b=2, mat='acero')], pared=[dict(c=[w(-150, 1004), w(76, 1004), w(76, 908), w(60, 894), w(-134, 894), w(-150, 908)], h=9, b=3, bf=2)])
        M.pon(convexo(P, 6, {('fuera', 'pared'): 16, ('frente', 'pared'): 12, ('tras', 'pared'): 12, ('pared', 'falda'): 8}, H, seg=3)); M.pon(prisma(rect(-128, 54, 912, 986, 8, 2), 770, 800, 2, 0, huecos=[dict(c=rect(-112 + 34 * i, -96 + 34 * i, 926, 972, 7, 2), h=5, b=1, mat='hondo') for i in range(5)]), marco((0, 0, 0), (1, 0, 0), (0, 0, 1), (0, -1, 0)), T(0, 0, -1594 + 0))
        # ranura larga entre la rejilla y la orilla
        g = f(0, 712); K = marco(g, (1, 0, 0), np.cross(fuera[0], (1, 0, 0)), fuera[0]); M.pon(prisma(rect(-146, 128, -3, 3, 1, 1), -5, .8, 0, 0, mat='hondo'), K)
        # rejilla en V: marco y aletas
        perf = lambda dz, y0=402, y1=704: [(y0, 1161 + (y0 - 402) * .236 + dz), (527, 1190.5 + dz), (y1, 1081 + (704 - y1) * .617 + dz)]
        def chev(x0, x1, y0, y1, alto, dz=0, b=2, mat='acero', sesgo=0):
            a = perf(dz, y0, y1); c = [(y0, a[0][1] - alto)] + [a[0], a[1], a[2]] + [(y1, a[2][1] - alto), (527, a[1][1] - alto)]; return prisma(np.array(c, float), x0, x1, b, mat=mat).movida(marco((0, 0, 0), (0, 1, 0), (0, 0, 1), (1, 0, 0)))
        M.pon(chev(-168, 122, 404, 702, 70, -26, 0, 'hondo')); M.pon(chev(110, 130, 402, 706, 95, 0, 3)); M.pon(chev(-176, -158, 402, 706, 95, 0, 3))
        n = 12; paso = (110 + 158) / n
        for i in range(n): x = -158 + paso * (i + .5); M.pon(chev(x - 4.6, x + 4.6, 412, 694, 30, -2.5, 1.5 if Calidad.menudo else 0))
        for y0, y1 in ((400, 416), (690, 707)):
            a, b_ = [np.interp(y, [402, 527, 704], [1161, 1190.5, 1081]) for y in (y0, y1)]; M.pon(prisma(np.array([(y0, a - 60), (y1, b_ - 60), (y1, b_), (y0, a)]), -170, 124, 2).movida(marco((0, 0, 0), (0, 1, 0), (0, 0, 1), (1, 0, 0))))
        # cejas verticales de las orillas y tornillos
        for x0, x1, s in ((184, 214, 1), (146, 176, 1), (-214, -186, -1)): M.pon(convexo(dict(x0=((-1, 0, 0), -x0), x1=((1, 0, 0), x1), y1=((0, 1, 0), 797. if x0 > 180 else 813.), y0=((0, -1, 0), -690.), z1=(fuera[0], fuera[1] + 5.), z0=((0, 0, -1), -852.)), 5, {('y1', 'z1'): 26, ('y1', 'z0'): 20}, seg=3))
        M.pon(tornillo(9, 5), en_cara(fuera[0], f(110, 726) + fuera[0] * 0)); M.pon(tornillo(6, 4), en_cara(fuera[0], f(30, 772) - fuera[0] * 5)); return M

    # ---------------------------------------------------------------- tubos
    @staticmethod
    def tubo_con_coples(P, r, coples, radio=34):
        M = tubo(P, r, radio=radio); Q = codos(P, radio); L = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(Q, axis=0), axis=1))])
        for s, largo, dr in coples:
            p = np.array([np.interp(s, L, Q[:, i]) for i in range(3)]); q = np.array([np.interp(s + largo, L, Q[:, i]) for i in range(3)]); h = np.linalg.norm(q - p); M.pon(torno([(r - 2, 0), (r + dr * .7, 0), (r + dr, 2.5), (r + dr, h - 2.5), (r + dr * .7, h), (r - 2, h)] if h > 8 else [(r - 2, 0), (r + dr, 0), (r + dr, h), (r - 2, h)]), hacia(p, q))
        return M

    @classmethod
    def tubos(cls):
        M = Malla(); r = 19.
        M.pon(cls.tubo_con_coples([(128, 288, 1160), (186, 381, 1164), (238, 474, 1166), (290, 608, 1102), (308, 730, 1042), (308, 730, 872), (290, 690, 838)], r, [(14, 26, 3), (108, 7, 4), (121, 7, 4), (205, 5, 2.5), (322, 8, 4), (338, 44, 7), (388, 7, 4), (520, 4, 2), (590, 4, 2)]))
        M.pon(cls.tubo_con_coples([(196, 440, 1150), (218, 560, 1132), (240, 664, 1106), (238, 772, 1044), (238, 772, 872), (222, 728, 838)], r, [(150, 7, 4), (196, 40, 7), (240, 7, 4), (372, 4, 2)]))
        M.pon(cls.tubo_con_coples([(-168, 292, 1164), (-203, 392, 1168), (-246, 462, 1160), (-268, 650, 1108), (-340, 728, 1042), (-340, 728, 872), (-320, 690, 838)], r, [(18, 24, 3), (112, 7, 4), (125, 7, 4), (188, 5, 2.5), (330, 8, 4), (344, 42, 7), (392, 7, 4)]))
        M.pon(cls.tubo_con_coples([(-222, 470, 1150), (-230, 640, 1112), (-268, 768, 1048), (-268, 768, 872), (-250, 724, 838)], r, [(170, 42, 7), (218, 7, 4)]))
        M.pon(cls.tubo_con_coples([(-262, 158, 1174), (-352, 200, 1184), (-430, 238, 1182), (-508, 280, 1120), (-520, 288, 1040)], r, [(16, 24, 3), (100, 8, 4), (114, 34, 6), (156, 8, 4), (262, 5, 3)]))
        # esquinas hundidas por donde bajan los tubos
        for sx, az in ((1, 60.), (-1, 120.)):
            h = np.array([np.cos(np.radians(az)), np.sin(np.radians(az)), 0]); t = np.array([-h[1], h[0], 0]); P = dict(cuesta=plano3(h * 527 + up * 1136, h * 527 + up * 1136 + t, h * 669 + up * 1073, up * 9000), arriba=((0, 0, 1), 1144.), pared=(h, 757.), abajo=((0, 0, -1), -846.), dentro=(-h, -430.), a=plano3((sx * 96 - 4, 402, 0), (sx * 134 - 4, 805, 0), (sx * 134 - 4, 805, 1), (-sx * 3000, 600, 0)), b=plano3((sx * 266 - 4, 432, 0), (sx * 414 - 4, 655, 0), (sx * 414 - 4, 655, 1), (sx * 3000, 0, 0))); M.pon(convexo(P, 6, {('cuesta', 'pared'): 26, ('pared', 'abajo'): 14}, seg=3, mat='hondo2'))
        return M

    # ---------------------------------------------------------------- atrás
    @staticmethod
    def zaga():
        """parte trasera (no se ve en la imagen): repite el lenguaje del frente, con el radiador de aletas arriba"""
        P = dict(arriba=((0, 0, 1), 1150.), cuesta=plano3((-470, 0, 1150), (-470, 1, 1150), (-690, 0, 1046), up * 9000), pared=((-1, 0, 0), 728.), dentro=((1, 0, 0), -300.), abajo=((0, 0, -1), -838.), falda=plano3((-728, 0, 868), (-728, 1, 868), (-690, 0, 838), (-3000, 0, 500)))
        for s, n in ((1, 'i'), (-1, 'd')): P['junta' + n] = plano3((-400, 244 * s, 900), (-650, 356 * s, 900), (-650, 356 * s, 1000), (-500, 4000 * s, 900)); P['sien' + n] = plano3((-650, 356 * s, 900), (-728, 268 * s, 900), (-728, 268 * s, 1000), (-3000, 3000 * s, 900))
        w = lambda y, z: np.array([-728., y, z]); H = dict(pared=[dict(c=[w(-170, 1000), w(170, 1000), w(190, 980), w(190, 900), w(170, 880), w(-170, 880), w(-190, 900), w(-190, 980)], h=20, b=4, bf=2, mat='hondo')])
        M = convexo(P, 6, {('cuesta', 'pared'): 15, ('pared', 'falda'): 8, ('pared', 'sieni'): 8, ('pared', 'siend'): 8}, H, seg=3); K = marco((-708, 0, 940), (0, -1, 0), (0, 0, 1), (-1, 0, 0))
        for y in (-118, 0, 118): M.pon(torno([(0, -2), (46, -2), (46, 20), (43, 24), (36, 24), (34, 16), (22, 14), (20, 20), (0, 20)]), K, T(y, 0))
        for y, z in ((-222, 60), (222, 60), (-222, -56), (222, -56)): M.pon(tornillo(9, 5.5), K, T(y, z, 20))
        # aletas
        per = [(-356, 1150), (-386, 1207), (-396, 1213), (-452, 1213), (-470, 1204), (-548, 1132), (-548, 1100), (-356, 1100)]; ac = marco((0, 0, 0), (1, 0, 0), (0, 0, 1), (0, -1, 0)); n = 11
        for i in range(n): y = -124 + 24.8 * i; M.pon(prisma(redondo(per, 3, 1), -y - 6, -y + 6, 2 if Calidad.menudo else 0), ac)
        for s in (1, -1): M.pon(convexo(dict(x1=plano3((-352, 0, 1150), (-352, 1, 1150), (-384, 0, 1212), (0, 0, 1400)), z1=((0, 0, 1), 1214.), x0=plano3((-462, 0, 1214), (-462, 1, 1214), (-556, 0, 1130), (-900, 0, 1500)), z0=((0, 0, -1), -1100.), y0=((0, -s, 0), -134.), y1=plano3((0, 150 * s, 1214), (1, 150 * s, 1214), (0, 196 * s, 1140), (0, 900 * s, 1300))), 4))
        M.pon(prisma(redondo([(-364, 1140), (-392, 1188), (-462, 1188), (-540, 1115)], 0), -130, 130, 0, mat='hondo'), ac); return M

    # ---------------------------------------------------------------- abajo
    @staticmethod
    def chasis():
        """faldón, bastidor, tambores y las ocho bocas por donde salen las patas"""
        M = Malla(); pts = np.array([(640, 330), (400, 640), (150, 770), (-196, 770), (-408, 640), (-690, 330)], float); c = np.vstack([pts, (pts * [1, -1])[::-1]]); mid = np.array([(560, 290), (356, 560), (140, 668), (-180, 668), (-360, 560), (-600, 290)], float); m2 = np.vstack([mid, (mid * [1, -1])[::-1]])
        f = lambda c, z: np.column_stack([c, np.full(len(c), float(z))]); M.pon(loft([f(m2, 776), f(m2 * 1.02, 786), f(c, 842), f(c, 900)], mat='acero2'))
        nuc = np.array([(470, 170), (330, 400), (110, 500), (-130, 500), (-350, 400), (-490, 170)], float); n2 = np.vstack([nuc, (nuc * [1, -1])[::-1]]); M.pon(loft([f(n2 * .80, 452), f(n2 * .96, 486), f(n2, 510), f(n2, 800)], mat='acero2'))
        for s in (1, -1):
            for a in EJES:
                m = T(0, 0, 582) @ Rot('z', a * s) @ marco((0, 0, 0), (0, 1, 0), (0, 0, 1), (1, 0, 0))      # z sale por la pata, x a un lado, y arriba
                M.pon(torno([(0, 380), (126, 380), (126, 520), (133, 524), (133, 540), (126, 544)] + ([(126, 566), (133, 570), (133, 586), (126, 590)] if Calidad.fino else []) + [(126, 606), (0, 606)], None if Calidad.fino else 16, 'acero2'), m)
                o = redondo([(-118, -92), (-66, -150), (66, -150), (118, -92), (118, 92), (70, 146), (-70, 146), (-118, 92)], 30, 4); i = redondo([(-98, -84), (-54, -130), (54, -130), (98, -84), (98, 84), (58, 127), (-58, 127), (-98, 84)], 24, 4); M.pon(prisma(o, 590, 664, 7, pasantes=[dict(c=i, b=4)]), m); M.pon(prisma(i, 584, 604, 0, mat='hondo'), m)
                M.pon(caja(-46, 46, 140, 158, 598, 652, 4), m); M.pon(caja(-34, 34, 150, 166, 608, 640, 3), m)
                for x in (-1, 1): M.pon(tornillo(8, 5), m, marco((x * 118, 60, 628), (0, 1, 0), (0, 0, x), (x, 0, 0)))
        for x, s in ((555, 1), (-580, -1)):                 # tambores de enfrente y de atrás
            m = marco((x, 0, 578), (0, 0, 1), (1, 0, 0), (0, 1, 0)); M.pon(torno([(0, -230), (112, -230), (124, -218), (124, -176), (118, -172), (118, -168), (132, -164), (132, -150), (118, -146), (118, 146), (132, 150), (132, 164), (118, 168), (118, 172), (124, 176), (124, 218), (112, 230), (0, 230)], None if not Calidad.fino else 56, 'acero2'), m)
            for y in (-110, 110): M.pon(torno([(118, y - 13), (146, y - 13), (150, y - 9), (150, y + 9), (146, y + 13), (118, y + 13)], None if not Calidad.fino else 56), m); M.pon(caja(-176, -128, -22, 22, y - 13, y + 13, 5), m); M.pon(tornillo(9, 6), m, Rot('z', 90 if s > 0 else -90), marco((149, 0, y), (0, 1, 0), (0, 0, 1), (1, 0, 0)))
            # tapa abisagrada, montada sobre el barril a 30 grados
            k = marco((x, 0, 578), (0, s, 0), (0, 0, 1), (s, 0, 0)) @ Rot('x', -30) @ T(0, 0, 118)
            for u in (-1, 1): M.pon(caja(min(u * 50, u * 92), max(u * 50, u * 92), -44, 34, -26, 5, 3, mat='acero2'), k)
            M.pon(prisma(redondo([(-34, 48), (34, 48), (46, 30), (46, -40), (38, -48), (-38, -48), (-46, -40), (-46, 30)], 4, 2), -26, 13, 4, 0, huecos=[dict(c=rect(-30, 30, -34, -12, 8, 2), h=8, b=2, mat='hondo')], mat='acero2'), k); M.pon(caja(-20, 20, 14, 26, -6, 17, 2, mat='acero2'), k)
        return M
