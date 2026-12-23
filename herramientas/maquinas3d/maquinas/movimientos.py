"""Animaciones del Arañoide, calculadas con cinemática inversa (sin Blender).
Cada movimiento es una función del tiempo que dice dónde está el cuerpo y dónde pisa cada pata."""
import numpy as np
from .piezas import T, Rot
from .pata import LF, LT, LE, LP
from .postura import pata, RC, ZC
from .cuerpo import EJES, REJE

LC = RC - REJE                                             # del eje de giro a la cadera
PATAS = [f'pata_{l}_{i}' for l in ('izq', 'der') for i in (1, 2, 3, 4)]
SALE = [28., 66., 106., 152.]                              # hacia dónde apunta cada pata en reposo
G_PINZA, G_ESLABON, G_TIBIA = -73., -69., -51.5
cos, sin, rad = (lambda g: np.cos(np.radians(g))), (lambda g: np.sin(np.radians(g))), np.radians

def s01(t): t = np.clip(t, 0, 1); return t * t * (3 - 2 * t)
def curva(t, P):
    """interpola suave entre puntos [(tiempo, valor), ...] (Hermite sin rebote)"""
    P = [(a, np.array(b, float)) for a, b in P]; k = max(0, min(len(P) - 2, sum(1 for a, _ in P if a <= t) - 1)); (a, x), (b, y) = P[k], P[k + 1]; u = np.clip((t - a) / (b - a), 0, 1); return x + (y - x) * s01(u)


class Movimientos:
    DURA = dict(caminar=1.1, cojear=1.6, reposo=3.0, estocadas=1.6, pisoton=1.4, barrido=1.8)
    VELOCIDAD = dict(caminar=1.7, cojear=.7)

    def __init__(self):
        self.eje, self.pie0 = {}, {}
        for n in PATAS:
            s = 1 if 'izq' in n else -1; i = int(n[-1]) - 1; a = EJES[i] * s; self.eje[n] = np.array([REJE * cos(a), REJE * sin(a)]); r = LC + LF * cos(42.3) + LT * cos(G_TIBIA) + LE * cos(G_ESLABON) + LP * cos(G_PINZA); f = SALE[i] * s; self.pie0[n] = np.array([self.eje[n][0] + r * cos(f), self.eje[n][1] + r * sin(f), 0.])

    # ---------------------------------------------------------------- una pata
    def resuelve(self, n, p, pinza=None, eslabon=None):
        """ángulos de la pata n para que la punta de la pinza llegue a p (marco del cuerpo). Regresa (azimut, fémur, tibia, eslabón, pinza)"""
        e = self.eje[n]; d = np.array(p[:2]) - e; az = np.degrees(np.arctan2(d[1], d[0])); s = 1 if 'izq' in n else -1; ro = np.hypot(*d) - LC; z = p[2] - ZC; tb = G_TIBIA
        for _ in range(12):
            gl = G_ESLABON + .30 * (tb - G_TIBIA) if eslabon is None else eslabon; gp = G_PINZA + .12 * (tb - G_TIBIA) if pinza is None else pinza
            A = np.array([ro - LP * cos(gp) - LE * cos(gl), z - LP * sin(gp) - LE * sin(gl)]); D = np.hypot(*A); lim = LF + LT - 6
            if D > lim: A *= lim / D; D = lim
            c = np.clip((LF ** 2 + D ** 2 - LT ** 2) / (2 * LF * D), -1, 1); f = np.degrees(np.arctan2(A[1], A[0]) + np.arccos(c)); K = LF * np.array([cos(f), sin(f)]); nt = np.degrees(np.arctan2(A[1] - K[1], A[0] - K[0]))
            if abs(nt - tb) < 1e-4: break
            tb = nt
        return az, f, tb, gl, gp

    def coloca(self, cuerpo, pies, abre=None, pinzas=None, eslabones=None, fijas=None):
        """cuerpo = (x, y, z, giro, cabeceo, ladeo) sobre la postura de reposo (mm, grados); pies = punta de cada pata en el mundo.
        Regresa {nombre: matriz 4x4 en mm} de todos los tramos."""
        x, y, z, g, c, l = cuerpo; piv = np.array([0, 0, 900.]); B = T(x, y, z) @ T(*piv) @ Rot('z', g) @ Rot('y', -c) @ Rot('x', l) @ T(*-piv); Bi = np.linalg.inv(B); out = dict(cuerpo=B); self.angulos = {}
        for n in PATAS:
            if fijas and n in fijas: az, f, tb, gl, gp = fijas[n]
            else: az, f, tb, gl, gp = self.resuelve(n, (Bi @ np.r_[pies[n], 1.])[:3], (pinzas or {}).get(n), (eslabones or {}).get(n))
            self.angulos[n] = (az, f, tb, gl, gp); H = np.array([self.eje[n][0] + LC * cos(az), self.eje[n][1] + LC * sin(az), ZC]); o = (abre or {}).get(n, 0.)
            for k, M in pata(H, az, f, tb, gl, gp, o, -o).items(): out[f'{n}_{k}'] = B @ M
        return out

    # ---------------------------------------------------------------- movimientos
    def cuadro(self, nombre, t): return getattr(self, nombre)(t / self.DURA[nombre] % 1. if nombre in ('caminar', 'cojear', 'reposo') else t / self.DURA[nombre])

    def reposo(self, u):
        w = 2 * np.pi * u; ab = {n: 3.0 * np.sin(w + i * 1.3) for i, n in enumerate(PATAS)}; pies = {k: v.copy() for k, v in self.pie0.items()}
        # las dos de enfrente tantean el piso
        for n, f in (('pata_izq_1', .18), ('pata_der_1', .62)): k = np.exp(-((u - f + .5) % 1 - .5) ** 2 / .0045); pies[n][2] += 95 * k; pies[n][0] += 40 * k; ab[n] += 13 * k
        return self.coloca((6 * np.sin(w), 9 * np.sin(w + .6), -10 + 13 * np.sin(w), .8 * np.sin(w + .4), .5 * np.sin(w + 1.), .7 * np.cos(w)), pies, ab)

    def _paso(self, u, fase, avance, apoyo, alto, centro):
        """una pisada: regresa (x relativo, z, abre) para la fase dada; en apoyo el pie va hacia atrás a velocidad constante"""
        f = (u - fase) % 1.
        if f < apoyo: return centro + avance * (.5 - f / apoyo), 0., 0.
        v = (f - apoyo) / (1 - apoyo); e = v - np.sin(2 * np.pi * v) / (2 * np.pi); m = (1 - apoyo) / apoyo       # sale y llega con la velocidad del piso
        x = -.5 - m * v * (1 - v) * (1 - 2 * v) * 1.0 + e; return centro + avance * x, alto * np.sin(np.pi * v) ** 1.15 * (1.12 - .24 * v), np.sin(np.pi * v)

    CENTRO = [-170., -20., 40., 150.]                      # el paso de cada pata va corrido para no estirarla de más
    ADENTRO = [60., 70., 70., 60.]

    def caminar(self, u):
        ap = .55; av = self.VELOCIDAD['caminar'] * 1000 * self.DURA['caminar'] * ap; pies, ab, pin = {}, {}, {}
        for n in PATAS:
            i = int(n[-1]) - 1; iz = 'izq' in n; fase = (0. if (i % 2 == 0) == iz else .5) + .035 * i; x, z, a = self._paso(u, fase, av, ap, 235, self.CENTRO[i]); p = self.pie0[n].copy(); p[0] += x; p[1] -= self.ADENTRO[i] * np.sign(p[1]); p[2] = z; pies[n] = p; ab[n] = 7 * a
        w = 2 * np.pi * u; return self.coloca((10 * np.sin(2 * w), 13 * np.sin(w + .5), -14 + 11 * np.sin(2 * w + .8), 1.3 * np.sin(w), .7 * np.sin(2 * w), 1.1 * np.sin(w + 1.2)), pies, ab)

    def cojear(self, u):
        """la trasera izquierda ya no responde: va arrastrando y el cuerpo se cae hacia ese lado con cada paso"""
        ap = .66; av = self.VELOCIDAD['cojear'] * 1000 * self.DURA['cojear'] * ap; pies, ab, w = {}, {}, 2 * np.pi * u; orden = dict(pata_der_4=.0, pata_der_3=.14, pata_der_2=.30, pata_der_1=.44, pata_izq_3=.50, pata_izq_2=.66, pata_izq_1=.82)
        for n in PATAS:
            i = int(n[-1]) - 1; p = self.pie0[n].copy(); p[1] -= self.ADENTRO[i] * np.sign(p[1])
            if n == 'pata_izq_4': p += (-120 + 55 * np.sin(w), 60 + 18 * np.sin(w + .7), 0); pies[n] = p; ab[n] = -9; continue
            x, z, a = self._paso(u, orden[n], av, ap, 150, self.CENTRO[i]); p[0] += x; p[2] = z; pies[n] = p; ab[n] = 6 * a
        golpe = np.exp(-((u - .08 + .5) % 1 - .5) ** 2 / .006); return self.coloca((14 * np.sin(w), 16 + 14 * np.sin(w), -58 - 30 * golpe + 10 * np.sin(2 * w), 2.6 * np.sin(w + .3), 2.4 + 1.3 * golpe + .7 * np.sin(w), -3.0 - 2.0 * golpe + .8 * np.sin(w)), pies, ab, {'pata_izq_4': -52.}, {'pata_izq_4': -56.})

    def estocadas(self, u):
        """dos lanzadas con las pinzas de enfrente, primero la izquierda y luego la derecha"""
        pies = {k: v.copy() for k, v in self.pie0.items()}; ab, pin, esl = {}, {}, {}; cu = np.zeros(6)
        for n, u0, s in (('pata_izq_1', 0., 1), ('pata_der_1', .5, -1)):
            v = (u - u0) * 2
            if v < 0 or v > 1: continue
            b = self.pie0[n]; pies[n] = curva(v, [(0, b), (.30, (1760, 800 * s, 1240)), (.40, (1740, 800 * s, 1290)), (.56, (2560, 360 * s, 830)), (.68, (2540, 360 * s, 820)), (1, b)]); k = s01(v / .28) * (1 - s01((v - .72) / .28)); ab[n] = float(curva(v, [(0, 0), (.30, 24), (.52, 26), (.60, -15), (.72, -15), (1, 0)])); pin[n] = float(curva(v, [(0, self._gp(n, b)), (.30, 10), (.56, -5), (.70, -7), (1, self._gp(n, b))])); esl[n] = float(curva(v, [(0, self._gl(n, b)), (.30, -8), (.56, -10), (.70, -8), (1, self._gl(n, b))]))
            e = curva(v, [(0, (0, 0, 0, 0, 0, 0)), (.36, (-70, -30 * s, 15, 5 * s, 3.0, 1.5 * s)), (.57, (120, 10 * s, -30, -7 * s, -3.2, -2 * s)), (.68, (105, 10 * s, -26, -6 * s, -2.6, -1.6 * s)), (1, (0, 0, 0, 0, 0, 0))]); cu += e
        return self.coloca(cu, pies, ab, pin, esl)

    def _gp(self, n, p): return self.resuelve(n, p)[4]
    def _gl(self, n, p): return self.resuelve(n, p)[3]

    def pisoton(self, u):
        """se levanta sobre las de atrás y azota las dos de enfrente"""
        pies = {k: v.copy() for k, v in self.pie0.items()}; ab, pin, esl = {}, {}, {}
        for n, s in (('pata_izq_1', 1), ('pata_der_1', -1)):
            b = self.pie0[n]; pies[n] = curva(u, [(0, b), (.34, (1980, 760 * s, 1620)), (.46, (1960, 780 * s, 1700)), (.58, (2230, 700 * s, 0)), (.72, (2230, 700 * s, 0)), (.86, (2080, 860 * s, 150)), (1, b)]); ab[n] = float(curva(u, [(0, 0), (.34, 20), (.46, 24), (.58, 4), (.72, 4), (1, 0)])); pin[n] = float(curva(u, [(0, self._gp(n, b)), (.36, 6), (.46, 14), (.58, -82), (.72, -82), (1, self._gp(n, b))])); esl[n] = float(curva(u, [(0, self._gl(n, b)), (.36, -6), (.46, 2), (.58, -76), (.72, -76), (1, self._gl(n, b))]))
        reb = np.exp(-max(u - .58, 0) * 16) * np.sin(max(u - .58, 0) * 62) if u > .58 else 0.; cu = curva(u, [(0, (0, 0, 0, 0, 0, 0)), (.36, (-150, 0, 70, 0, 10.5, 0)), (.46, (-160, 0, 78, 0, 11.5, 0)), (.585, (60, 0, -120, 0, -4.5, 0)), (.72, (30, 0, -70, 0, -2.0, 0)), (1, (0, 0, 0, 0, 0, 0))]); cu = cu + np.array([0, 0, 46, 0, 1.5, .8]) * reb; return self.coloca(cu, pies, ab, pin, esl)

    def barrido(self, u):
        """guadañazo a ras del piso con la delantera derecha, de lado a lado"""
        pies = {k: v.copy() for k, v in self.pie0.items()}; n = 'pata_der_1'; b = self.pie0[n]; e = self.eje[n]; az = float(curva(u, [(0, -28), (.24, -50), (.34, -53), (.62, 30), (.70, 34), (1, -28)])); r = float(curva(u, [(0, np.hypot(*(b[:2] - e))), (.22, 1560), (.34, 1580), (.50, 1960), (.66, 1860), (1, np.hypot(*(b[:2] - e)))])); z = float(curva(u, [(0, 0), (.14, 420), (.30, 520), (.44, 300), (.64, 330), (.84, 330), (1, 0)])); pies[n] = np.array([e[0] + r * cos(az), e[1] + r * sin(az), z]); pin = {n: float(curva(u, [(0, self._gp(n, b)), (.24, -30), (.44, -8), (.68, -12), (1, self._gp(n, b))]))}; esl = {n: float(curva(u, [(0, self._gl(n, b)), (.24, -36), (.44, -18), (.68, -20), (1, self._gl(n, b))]))}; ab = {n: float(curva(u, [(0, 0), (.24, 16), (.5, 20), (.7, 6), (1, 0)]))}
        # la delantera izquierda se quita del camino
        m = 'pata_izq_1'; c = self.pie0[m]; pies[m] = curva(u, [(0, c), (.30, (1560, 1500, 260)), (.38, (1500, 1560, 0)), (.76, (1500, 1560, 0)), (.86, (1700, 1350, 220)), (1, c)]); cu = curva(u, [(0, (0, 0, 0, 0, 0, 0)), (.30, (-40, -50, -20, -13, 1.0, 2.0)), (.62, (40, 60, -50, 12, -2.0, -2.8)), (.72, (30, 50, -40, 11, -1.5, -2.2)), (1, (0, 0, 0, 0, 0, 0))]); return self.coloca(cu, pies, ab, pin, esl)
