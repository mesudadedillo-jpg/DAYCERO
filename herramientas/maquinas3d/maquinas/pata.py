"""La pata del Arañoide: ocho copias de la misma pieza. Medidas en milímetros, sacadas de la imagen.
Marcos: x corre a lo largo del tramo, y es la cara de arriba / de enfrente, z el eje de las articulaciones."""
import numpy as np
from .piezas import *

LF, LT, LE, LP = 754., 704., 173., 457.          # fémur, tibia, eslabón, pivote de la pinza a la punta
OREJA = (-146., -57.)                            # ojo del vástago, en el marco de la tibia
BASE = (-66., 152.)                              # pivote de la camisa, sobre la coxa
PIN_A, PIN_B = (43., 158.), (77., -182.)         # donde empujan los vástagos de los dedos (marco de la pinza)
EJE_A, EJE_B = (40., 62.), (12., -92.)           # de donde salen (marco del eslabón)
PT0, PT1 = (268., 101.), (656., 66.)             # pistón del tobillo: base en la tibia y punta sobre el barril


def articulacion(r, z0, z1, zt, aro, corona, tapon, muescas=8, fase=.2, ancho=.2, fondo=.80):
    """Un lado de una articulación: disco con aro, corona de muescas y tapón que llega a zt"""
    k = r / 110; h = zt - z1; zc = z1 + h * .74; za = z1 + h * .22
    if Calidad.menudo:
        P = [(0, z0), (r - 5 * k, z0), (r, z0 + 5 * k), (r, z1 - 9 * k), (r - 2.6 * k, z1 - 2.6 * k), (r - 9 * k, z1), (aro + 3.5 * k, z1), (aro + 1.5 * k, z1 - 4.5 * k), (aro - 2 * k, z1 - 4.5 * k), (aro - 3.5 * k, za), (aro - 5 * k, za + 1.5 * k),
             (corona + 5.5 * k, za + 1.5 * k), (corona + 4 * k, za), (corona + 2.5 * k, z1 - 1 * k), (0, z1 - 1 * k)]
        M = torno(P); dd = corona * .70
        M.pon(prisma(engrane(corona, corona * fondo, muescas, ancho, fase, max(24, Calidad.circulo(corona))), z1 - 2, zc, 2.6 * k, 0, huecos=[dict(c=disco(dd), h=(zc - z1) * .85, b=1.5 * k)]))
        M.pon(torno([(0, z1 - 2), (tapon, z1 - 2), (tapon, zt - 4.5 * k), (tapon - 4 * k, zt - .5 * k), (tapon - 6.5 * k, zt), (tapon * .78, zt), (tapon * .76, zt - 2 * k), (tapon * .71, zt - 2 * k), (tapon * .69, zt - .4 * k), (0, zt - .4 * k)]))
        return M
    M = torno([(0, z0), (r, z0), (r, z1 - 8 * k), (r - 8 * k, z1), (corona, z1), (corona, zc), (tapon, zc), (tapon, zt), (0, zt)]); return M

def dos_lados(M): return M.con_espejo(2)
def tornillos(L, z, r=9): 
    M = Malla()
    for x, y in L: M.pon(tornillo(r, r * .62), T(x, y, z))
    return M


class Pata:
    """Arma cada tramo una sola vez; Aranoide los repite en las ocho patas."""
    TRAMOS = 'coxa femur camisa vastago tibia camisa_tobillo vastago_tobillo eslabon dedo_a dedo_b vastago_a vastago_b'.split()

    @classmethod
    def tramo(cls, n):
        """una pieza por su nombre"""
        return cls.vastago_dedo(150, True) if n == 'vastago_a' else cls.vastago_dedo(170, False) if n == 'vastago_b' else getattr(cls, n)()

    @staticmethod
    def coxa():
        M = Malla()
        # barril de la cadera, entre los dos discos del fémur
        M.pon(torno([(0, -74), (96, -74), (101, -69), (101, -46), (95, -44), (95, -38), (103, -36), (103, 36), (95, 38), (95, 44), (101, 46), (101, 69), (96, 74), (0, 74)]))
        cuerpo = redondo([(-428, -108), (-150, -116), (-84, -94), (-10, -72), (-10, 70), (-70, 74), (-128, 62), (-428, 60)], 6, 2)
        M.pon(prisma(cuerpo, -64, 64, 7, 7, huecos=[dict(c=redondo([(-262, -90), (-190, -90), (-184, -82), (-184, 30), (-192, 38), (-262, 38)], 3, 1), h=18, b=2, mat='hondo')], huecos0=[dict(c=redondo([(-262, -90), (-190, -90), (-184, -82), (-184, 30), (-192, 38), (-262, 38)], 3, 1), h=18, b=2, mat='hondo')]))
        for s in (0, 1):      # placa con barrita, en los dos costados
            P = prisma(redondo([(-256, -84), (-194, -84), (-190, -79), (-190, 26), (-196, 32), (-256, 32)], 3, 2), 36, 69, 3, 0); P.pon(caja(-246, -204, 12, 20, 67, 73, 2)); M.pon(P if not s else P.espejo(2))
        # bloque escalonado de arriba
        M.pon(prisma(redondo([(-270, 52), (-124, 52), (-124, 64), (-134, 72), (-260, 72), (-270, 64)], 3, 2), -52, 52, 5)); M.pon(caja(-248, -146, 68, 82, -40, 40, 5)); M.pon(caja(-226, -168, 78, 86, -30, 30, 3))
        for x in (-262, -140): M.pon(caja(x, x + 9, 70, 79, -44, 44, 2.5))
        # orejas donde se apoya la camisa del pistón
        c = casco([(BASE[0], BASE[1], 35), (BASE[0] - 44, 66, 8), (BASE[0] + 64, 66, 8)], 48)
        for s in (1, -1):
            L = prisma(c, 17, 33, 3); L.pon(torno([(0, 28), (30, 28), (30, 36), (27, 39), (21, 39), (20, 36.5), (17, 36.5), (16, 43), (13, 46), (0, 46)]), T(*BASE)); M.pon(L if s > 0 else L.espejo(2))
        return M

    @staticmethod
    def femur():
        M = Malla(); M.pon(dos_lados(articulacion(124, 76, 120, 149, 100, 78, 46)))
        a = np.radians(np.linspace(-49, 49, 9)); arco = [(113 * np.cos(t), 113 * np.sin(t)) for t in a]
        cont = redondo(arco[::-1] + [(74, -85), (483, -85, 4), (500, -76, 4), (500, 76, 4), (483, 85, 4), (74, 85)], 0, 2)
        lado = prisma(cont, 45, 86, 6, 2, huecos=[dict(c=rect(193, 456, -36, 36, 22), h=21, b=4, bf=3, mat='hondo')])
        lado.pon(tornillos([(144, 45), (472, 49), (136, -58), (476, -53)], 86)); M.pon(dos_lados(lado))
        M.pon(prisma(redondo([(113 * np.cos(t), 113 * np.sin(t)) for t in np.radians(np.linspace(30, -44, 7))] + [(496, -80), (496, 58)], 0), -46, 46, 0, mat='hondo'))
        M.pon(caja(476, 504, -79, 79, -79, 79, 8))                                               # brida del hule
        if Calidad.menudo:                                                                          # canal de arriba: mangueras y trabas
            for z in (-30, -17, 19, 31): M.pon(tubo([(140, 62, z), (230, 66 + (z % 7), z), (360, 62, z * .9), (480, 64, z)], 5.5, 8, 60, 'hule'))
            for x in (180, 300, 420): M.pon(caja(x, x + 16, 52, 74, -44, 44, 3))
        M.pon(fuelle(93, 76, 500, 664, 5), ZX)
        # cilindro chico de abajo
        P = [(0, 96), (17, 96), (17, 182), (24, 186), (24, 246), (27, 249), (27, 262), (24, 265), (24, 408), (27, 411), (27, 430), (22, 433), (22, 498), (17, 503), (0, 503)]
        M.pon(torno(P), T(0, -112), ZX); M.pon(caja(478, 512, -124, -80, -26, 26, 5)); M.pon(torno([(0, 24), (13, 24), (13, 32), (10, 35), (0, 35)]).con_espejo(2), T(497, -109)); M.pon(manguera([(190, -112, 0), (120, -112, 0), (74, -100, 0), (44, -70, 0)], 25, 20, 12.5, 40))
        return M

    @staticmethod
    def camisa():
        """cilindro grande del fémur: origen en el pivote de la coxa, x hacia la rodilla"""
        M = torno([(0, 24), (27, 24), (27, 126), (33, 130), (33, 196), (38, 200), (38, 216), (39.5, 218), (39.5, 222), (38, 224), (38, 352), (41, 355), (41, 398), (38, 404), (26, 404), (25, 396), (0, 396)]).movida(ZX)
        M.pon(torno([(0, -16), (31, -16), (33, -14), (33, 14), (31, 16), (0, 16)])); return M

    @staticmethod
    def vastago():
        """vástago cromado: origen en la oreja de la tibia, x hacia la camisa"""
        M = torno([(0, 40), (13.5, 40), (13.5, 330), (0, 330)], mat='cromo').movida(ZX); M.pon(torno([(0, 10), (19, 10), (19, 52), (16, 57), (0, 57)]).movida(ZX))
        M.pon(torno([(0, -13.5), (24, -13.5), (26, -11.5), (26, 11.5), (24, 13.5), (0, 13.5)])); return M

    @staticmethod
    def tibia():
        M = Malla(); lado = articulacion(110, 53, 90, 106, 90, 69, 42)
        M.pon(torno([(0, -52), (92, -52), (95, -49), (95, -40), (103, -38), (103, -28), (98, -26), (98, -23), (105, -21), (105, 21), (98, 23), (98, 26), (103, 28), (103, 38), (95, 40), (95, 49), (92, 52), (0, 52)]))      # barril del centro
        M.pon(prisma(rect(-13, 13, -26, 26, 9, 3), 0, 4, 1.5, 0, mat='hondo'), Rot('z', 38), marco((103, 0, 0), (0, 0, 1), (0, 1, 0), (1, 0, 0)))
        # oreja donde empuja el vástago
        L = prisma(casco([(*OREJA, 30), (-52, 62, 26), (-34, -58, 20)], 48), 15, 32, 3); L.pon(torno([(0, 28), (23, 28), (23, 34), (20, 37), (14, 37), (13, 34), (0, 34)]), T(*OREJA)); M.pon(dos_lados(L)); M.pon(prisma(casco([(-118, -4, 12), (-52, 62, 24), (-30, 0, 20)], 32), -16, 16, 2))
        a = np.radians(np.linspace(97, 252, 12)); g = [(98 * np.cos(t), 98 * np.sin(t)) for t in a]
        cont = redondo([(60, 113, 10), (284, 113, 5), (308, 88, 6), (322, 88), (322, -58), (308, -58, 6), (286, -67, 5), (40, -67, 14)][::-1] + g, 0, 2)
        marco_p = dict(c=rect(140, 272, -37, 90, 6, 2), h=20, b=1.5, mat='hondo')
        lado.pon(prisma(cont, 51, 88, 5, 2, huecos=[marco_p])); lado.pon(prisma(rect(144.4, 267.6, -32.6, 85.6, 5, 2), 54, 87.5, 2.2, 0)); lado.pon(tornillos([(153, 77), (255, 77), (151, -23), (253, -26)], 87, 8.5))
        # riel con ranura
        ran = dict(c=rect(312, 553, -6, 64, 15), h=15, b=4, bf=2, mat='hondo')
        lado.pon(prisma(redondo([(296, -58), (572, -58), (572, 88), (296, 88)], 3, 1), 54, 85, 5, 2, huecos=[ran]))
        if Calidad.menudo: lado.pon(prisma(redondo([(322, 24), (500, 24), (511, 14), (516, 18), (512, 36), (322, 34)], 2, 1), 58, 74, 2, 0, mat='hondo'))
        # placa y disco del tobillo
        a = np.radians(np.linspace(80, -80, 9)); d = [(LT + 76 * np.cos(t), 76 * np.sin(t)) for t in a]
        cont = redondo([(560, -66, 3), (574, -71, 3), (634, -71, 14), (672, -74)] + [(LT, -76)] + d[::-1] + [(LT, 76), (660, 84, 20), (636, 90, 14), (560, 90, 3)], 0, 2)
        lado.pon(prisma(cont, 50, 87.5, 4.5, 2)); lado.pon(tornillos([(586, 61), (586, -36)], 87.5, 9)); lado.pon(articulacion(82, 48, 89, 104, 70, 53, 32, 8, .1, .36, .84), T(LT))
        M.pon(dos_lados(lado))
        # travesaños: enfrente la placa clara con cuatro tornillos y dos grandes debajo; atrás la tapa del cilindro
        fr = marco((0, 0, 0), (1, 0, 0), (0, 0, -1), (0, 1, 0))       # x a lo largo, y = -z, z = hacia enfrente
        P = caja(143, 258, -53, 53, 60, 103, 3); P.pon(prisma(rect(148, 212, -51, 51, 6, 2), 80, 110, 2.5, 0, mat='claro')); P.pon(tornillos([(161, 41), (161, -41), (200, 41), (200, -41)], 110, 5.5)); P.pon(tornillos([(235, 35), (235, -35)], 103, 9)); M.pon(P, fr)
        M.pon(caja(118, 292, -64, -30, -53, 53, 5)); M.pon(caja(176, 262, -76, -60, -42, 42, 5))
        M.pon(caja(250, 640, -4, 26, -56, 56, 2, mat='hondo'))
        # cilindro de atrás
        P = [(0, 236), (31, 236), (31, 318), (34, 321), (34, 338), (31, 341), (31, 398), (28, 402), (14.5, 402, 'cromo'), (14.5, 538, 'acero'), (25, 538), (28, 541), (28, 566), (24, 570), (24, 596), (0, 596)]
        M.pon(torno(P), T(0, -66), ZX); M.pon(caja(572, 622, -92, -40, -52, 52, 6)); return M

    @staticmethod
    def camisa_tobillo():
        """origen en la base dentro de la tibia, x hacia el tobillo"""
        return torno([(0, -30), (31, -30), (34, -26), (34, 58), (31, 63), (29, 65, 'claro'), (29, 212, 'acero'), (32, 214), (32, 236), (29, 240), (18, 240), (18, 234), (0, 234)]).movida(ZX)

    @staticmethod
    def vastago_tobillo():
        """origen en el barril del tobillo, x hacia la camisa"""
        M = torno([(0, 20), (15, 20), (15, 232), (0, 232)], mat='cromo').movida(ZX); M.pon(torno([(0, -34), (32, -34), (28, -10), (25, 4), (25, 40), (22, 46), (0, 46)]).movida(ZX)); return M

    @staticmethod
    def eslabon():
        M = torno([(0, -47), (61, -47), (63, -45), (63, -40), (58, -38), (58, -34), (66, -31), (66, 31), (58, 34), (58, 38), (63, 40), (63, 45), (61, 47), (0, 47)])
        lado = prisma(casco([(0, 0, 70), (LE, 0, 66)], 48), 43, 56, 3)
        # la parte gruesa empieza fuera del disco de la tibia
        a = np.radians(np.linspace(58, -58, 11)); arco = [(86 * np.cos(t), 86 * np.sin(t)) for t in a]; h = casco([(0, 0, 73), (LE, 0, 68)], 48); h = h[h[:, 0] > 52]; k = np.argsort(np.arctan2(h[:, 1], h[:, 0] - 90)); h = h[k]
        lado.pon(prisma(np.vstack([h, arco]), 54, 79, 4.5, 1)); lado.pon(articulacion(65, 74, 84, 98, 56, 46, 28, 8, .3, .36, .86), T(LE)); M.pon(dos_lados(lado))
        # abrazadera y cilindrito de enfrente; el de atrás
        for (x, y), (u, v), dd in ((EJE_A, PIN_A, 1), (EJE_B, PIN_B, -1)):
            p1 = np.array([LE, 0]) + np.array([u, v]); d = p1 - (x, y); L = np.linalg.norm(d); d /= L; m = marco((x, y, 0), (0, 0, 1), (-d[1], d[0], 0), (d[0], d[1], 0))
            if dd > 0:
                M.pon(torno([(0, -22), (17, -22), (17, 62), (0, 62)]), m); M.pon(caja(-14, 14, 13, 24, 34, 60, 3, mat='claro'), m)
                M.pon(torno([(0, 84), (26, 84), (27, 66), (33, 66), (36, 70), (36, 108), (32, 112), (0, 112)]), m); M.pon(caja(-44, 44, -52, -26, 70, 106, 5), m)
            else:
                M.pon(torno([(0, -16), (19, -16), (22, -13), (22, 74), (19, 77), (0, 77)]), m); M.pon(torno([(0, 77), (28, 77), (31, 80), (31, 100), (28, 103), (0, 103)]), m)
        M.pon(caja(66, 118, -30, 36, -44, 44, 6)); M.pon(caja(18, 74, -76, -40, -42, 42, 6)); return M

    @staticmethod
    def vastago_dedo(largo, bola):
        """origen en el dedo, x hacia el eslabón"""
        M = torno([(0, 8), (12.5, 8), (12.5, largo), (0, largo)], mat='cromo').movida(ZX)
        if bola: M.pon(torno([(0, -22), (11, -20), (18, -13), (21, -4), (21, 6), (19, 16), (16, 22), (0, 22)], mat='oscuro').movida(ZX))
        else: M.pon(torno([(0, -36), (27, -36), (30, -33), (30, 33), (27, 36), (0, 36)])); M.pon(torno([(0, 8), (19, 8), (19, 40), (16, 44), (0, 44)]).movida(ZX))
        return M

    # -------- dedos: contorno de la placa (marco de la pinza)
    A = [(78, 6, 6), (134, 88, 25), (165, 101, 20), (262, 112, 60), (440, 84, 6), (438, 104, 10), (312, 197, 12), (72, 223, 18), (52, 214, 10), (-28, 80, 8), (-10, 20, 10)]
    B = [(78, -6, 6), (140, -103, 14), (257, -117, 20), (402, -16, 8), (428, -12, 5), (437, -30, 5), (437, -76, 8), (308, -206, 14), (72, -222, 40), (28, -196, 30), (-12, -120, 8), (-10, -20, 10)]

    @staticmethod
    def _dientes(p, q, n, alto, z=52, ancho=.8):
        """costillas de un lado a otro sobre la orilla que va de p a q; el lado izquierdo de p->q es el aire"""
        p, q = np.array(p, float), np.array(q, float); d = q - p; L = np.linalg.norm(d); d /= L; u = np.array([-d[1], d[0]]); M = Malla(); paso = L / n; w = paso * ancho
        for i in range(n):
            a = p + d * (paso * (i + .5)); c = [a - d * w * .62 - u * 9, a + d * w * .62 - u * 9, a + d * w * .28 + u * alto, a - d * w * .28 + u * alto]; M.pon(prisma(redondo([tuple(t) for t in c], 1.5 if Calidad.menudo else 0, 1), -z, z, 3 if Calidad.menudo else 0))
        return M

    @classmethod
    def dedo_a(cls):
        """dedo de afuera, en punta, con la rótula metida en la ranura"""
        c = redondo(cls.A, 0, 4); hueco = dict(c=redondo([(150, 140), (165, 133), (226, 144), (240, 150), (241, 163), (230, 174), (156, 182), (150, 176)], 8, 3), h=17, b=3, bf=2, mat='hondo')
        lado = prisma(c, 36, 62, 6, 2, huecos=[hueco]); lado.pon(torno([(0, 60), (19, 60), (19, 66), (16, 70), (0, 71)]), T(97, 181)); M = dos_lados(lado)
        M.pon(prisma(redondo([(80, 14), (137, 91, 25), (167, 104, 20), (262, 115, 60), (434, 88, 4), (431, 100, 8), (307, 185, 10), (74, 211, 4), (50, 120, 20), (14, 58)], 0, 3), -37, 37, 0, mat='hondo'))
        p, q = np.array([72., 223]), np.array([312., 197]); d = (q - p) / np.linalg.norm(q - p); m = marco((*p, 0), (*d, 0), (0, 0, -1), (-d[1], d[0], 0))
        M.pon(prisma(rect(4, 170, -34, 34, 6, 2), -40, -2.5, 3, 0), m); M.pon(caja(174, 250, -36.5, 36.5, -40, -.5, 3), m)
        p, q = np.array([312., 197]), np.array([438., 104]); d = (q - p) / np.linalg.norm(q - p); m = marco((*p, 0), (*d, 0), (0, 0, -1), (-d[1], d[0], 0)); M.pon(caja(-8, 22, -36.5, 36.5, -34, -.5, 3), m); M.pon(caja(122, 153, -36.5, 36.5, -16, -.5, 3), m)
        M.pon(cls._dientes((262, 112), (150, 98), 5, 9)); M.pon(cls._dientes((436, 85), (262, 112), 7, 9)); return M

    @classmethod
    def dedo_b(cls):
        """dedo de adentro, chato, con dientes y perno atravesado"""
        c = redondo(cls.B, 0, 4); hueco = dict(c=redondo([(150, -176), (160, -186), (226, -181), (240, -172), (246, -152), (236, -140), (166, -138), (152, -144)], 9, 3), h=17, b=3, bf=2, mat='hondo')
        lado = prisma(c, 36, 62, 6, 2, huecos=[hueco]); lado.pon(torno([(0, 60), (32, 60), (32, 65), (29, 68), (24, 68), (23, 66), (21, 66), (20, 75), (17, 78), (0, 78)]), T(*PIN_B)); lado.pon(tornillo(12, 7), T(293, -155, 62)); M = dos_lados(lado)
        M.pon(prisma(redondo([(80, -14), (142, -107, 14), (257, -121, 20), (404, -20, 6), (426, -18, 4), (430, -34), (430, -73, 6), (303, -194, 10), (138, -205), (118, -160, 20), (62, -122, 20), (6, -96)][::-1], 0, 3), -37, 37, 0, mat='hondo'))
        p, q = np.array([308., -206]), np.array([146., -217]); d = (q - p) / np.linalg.norm(q - p); m = marco((*p, 0), (*d, 0), (0, 0, -1), (-d[1], d[0], 0)); m2 = m
        M.pon(prisma(redondo([(-2, -36.5), (170, -36.5), (170, 36.5), (-2, 36.5)], 3, 1), -26, -.8, 3, 0, huecos=[dict(c=rect(70, 130, -19, 19, 18), h=14, b=3, bf=2, mat='hondo')]), m)
        p, q = np.array([437., -76]), np.array([308., -206]); d = (q - p) / np.linalg.norm(q - p); m = marco((*p, 0), (*d, 0), (0, 0, -1), (-d[1], d[0], 0)); M.pon(prisma(rect(8, 172, -34, 34, 6, 2), -24, -3, 3, 0), m)
        # cojín liso y dientes
        M.pon(prisma(redondo([(136, -116), (228, -128), (232, -110), (222, -98), (150, -90), (134, -100)], 3, 1), -52, 52, 4)); M.pon(cls._dientes((244, -114), (408, -14), 8, 13)); return M

