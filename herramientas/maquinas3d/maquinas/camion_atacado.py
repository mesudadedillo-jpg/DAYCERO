"""El camión después del asalto: el mismo camión blindado con puertas faltantes, una colgando, cadenas rotas, golpes,
quemaduras, el parabrisas estrellado y sangre oscura con huellas de manos. Hereda todo de CamionBlindado."""
import os, pickle
import numpy as np, cv2
from .piezas import *
from .camion import Cadenas
from .camion_blindado import CamionBlindado, ESTORBA_NO
from .horneado import fbm, paso, rellena, srgb

R_ = lambda *a: np.array(a, float)


class CamionAtacado(CamionBlindado):
    CLAVE, NOMBRE = 'atacado', 'camion_atacado'
    FALTAN = ('puerta_roja', 'bajo_rojo2', 'puerta_crema', 'bajo_azul')                    # lo que le arrancaron
    CUELGA = 'puerta_azul'; ROTAS = {'D10': (34, R_(-856, -1400, 1831)), 'D9': (24, R_(-2132, -1385, 1813))}; SIN = ('D7', 'D8', 'R3', 'X2')     # cadenas: cuántos eslabones quedan colgando y de dónde
    SUELTOS = dict(puerta_colgada=R_(-3500., -1300., 1392.), cadena_rota_1=ROTAS['D10'][1], cadena_rota_2=ROTAS['D9'][1])
    DURA = dict(CamionBlindado.DURA, balanceo=2.4)

    # ---------------------------------------------------------------- qué falta
    def modela(self):
        super().modela(); self.entero = (self.L, self.P, self.cad, self.eslabones); self.L = [dict(d) for d in self.L if d['n'] not in self.FALTAN]; self.P = {d['n']: d for d in self.L}
        cad = Cadenas([d['M'].movida(k) for d in self.L if d['n'] not in ESTORBA_NO + (self.CUELGA,) for k in d['en']]).matrices(); self.cad = {}
        for n, l in cad.items():
            if n in self.SIN: continue
            if n in self.ROTAS:                            # la que se rompió cuelga derecho desde donde sigue agarrada
                m, a = self.ROTAS[n]; q = []
                for i in range(m): b = i / m; p = a + (26 * np.sin(i * .5) * b, -30 * np.sin(b * 2.4) + 10 * np.cos(i * .8) * b, -44. * (i + .5)); d = R_(.06 * np.cos(i * .5), 0, -1); d /= np.linalg.norm(d); g = np.radians(90 * (i % 2) + 12 * np.sin(i * 1.7)); u = np.cross(d, (0, 1, 0)); u /= np.linalg.norm(u); w = np.cross(d, u); q.append((marco(p, d, np.cos(g) * u + np.sin(g) * w), i % 4))
                l = q
            self.cad[n] = l
        self.eslabones = [k for l in self.cad.values() for k, _ in l]

    # ---------------------------------------------------------------- dónde quedó
    def nodo_de(self, q, i): return 'puerta_colgada' if q['n'] == self.CUELGA and i == 0 else super().nodo_de(q, i)
    def nodo_cadena(self, n, K): return dict(D10='cadena_rota_1', D9='cadena_rota_2').get(n) or super().nodo_cadena(n, K)

    GOLPES = [((150., -820., 960.), 270., (-95., 30., 0.)), ((-420., -1300., 1330.), 210., (0., 75., 0.)), ((-420., -1290., 720.), 190., (0., 62., 0.)), ((-1330., -1330., 1300.), 200., (0., 60., 0.)), ((-2200., -1330., 1000.), 230., (0., 50., 0.))]
    def deforma(self, V):
        """abolladuras: cada golpe empuja la lámina que tiene cerca; la pala quedó doblada del lado derecho"""
        V = np.array(V, float); D = np.zeros_like(V)
        for c, s, e in self.GOLPES: D += np.exp(-((V - c) ** 2).sum(1) / (2 * s * s))[:, None] * e
        p = (V[:, 0] > 215) & (V[:, 2] < 1120); t = np.clip((-150 - V[:, 1]) / 900, 0, None) * p; D[:, 0] -= 250 * t ** 1.4; D[:, 2] += 95 * t ** 1.6; return V + D

    # ---------------------------------------------------------------- pintura
    def pinta(self, ajuste=None):
        """primero se pinta como estaba (con todas sus piezas, para que nada de lo que falta se copie en la pared) y encima va el daño"""
        roto = (self.L, self.P, self.cad, self.eslabones); self.L, self.P, self.cad, self.eslabones = self.entero; super().pinta(ajuste); self.L, self.P, self.cad, self.eslabones = roto
        for h in self.HOJAS: self.dana(h)

    FUEGO = [((-3080, -1240, 1330), (640, 420, 460)), ((190, -760, 1500), (420, 470, 420)), ((-7050, -1240, 1330), (520, 420, 430)), ((-4300, -500, 2900), (800, 700, 260)), ((-1500, -1240, 2050), (360, 300, 260)), ((-8250, 500, 1700), (300, 520, 420))]
    SANGRE = [((420, -350, 520), 640), ((-480, -1280, 760), 400), ((-5150, -1300, 1250), 380), ((-1450, -1330, 640), 300), ((200, 620, 1200), 300), ((-7900, -1250, 1200), 300), ((160, -520, 1950), 240)]
    MANOS = [(-930, 1600, -14, 1.), (-640, 1180, 12, 1.05), (-1180, 1500, 6, .95), (-2350, 1640, -8, 1.), (-5700, 1490, 10, 1.), (-6480, 1640, -20, 1.), (-4700, 1650, 4, .95), (-1980, 2060, 16, 1.05), (-3900, 2020, -10, 1.), (-5900, 2090, 8, 1.), (-400, 700, -6, 1.), (-2050, 1250, 18, 1.), (-7750, 1980, -12, 1.)]
    MANOS_F = [(-620, 1330, 10, 1.), (420, 1380, -12, 1.05), (-150, 1080, 6, 1.), (820, 1500, 14, 1.), (-420, 2360, -8, 1.), (520, 2350, 12, 1.)]        # en el frente: (y, z)

    @staticmethod
    def _mano(u, v, sem):
        """qué tan dentro de una huella (con la palma arriba y los dedos marcados) está cada punto; u, v en mm desde el centro de la palma"""
        r = np.random.default_rng(sem); d = np.maximum(1 - ((u / 43) ** 2 + ((v + 6) / 47) ** 2), 0)
        for i, (x, a, l) in enumerate(((-37, 9, 66), (-13, 3, 80), (11, -2, 76), (33, -9, 58), (-58, 48, 48))):
            a = np.radians(a + r.uniform(-5, 5)); y0 = 36 if i < 4 else -6; k = np.clip((u - x) * np.sin(-a) + (v - y0) * np.cos(a), 0, l); d = np.maximum(d, 1.25 * np.maximum(1 - (np.hypot(u - x + k * np.sin(a), v - y0 - k * np.cos(a)) / 11.5) ** 2, 0))
        baja = (v < -20) & (v > -20 - 210 * r.uniform(.4, 1)); return np.maximum(d, .55 * baja * np.maximum(1 - (u / 38) ** 2, 0) * np.clip(1 + (v + 20) / 230, 0, 1))      # se resbaló hacia abajo

    def dana(self, h):
        d = pickle.load(open(self._guarda(h), 'rb')); hay, P, n = d['hay'], d['pos'].astype(np.float32), d['nor'].astype(np.float32); r = os.path.join(self.dir, 'tex', f'{self.CLAVE}_{h}_{self.nivel}'); I = {k: cv2.imread(f'{r}_{k}.png')[::-1, :, ::-1].astype(np.float32) / 255 for k in ('color', 'orm')}; C, O = I['color'][hay], I['orm'][hay]; L = np.where(C <= .04045, C / 12.92, ((C + .055) / 1.055) ** 2.4)
        mat = np.array([e.split('@')[0] for e in d['et']])[d['mat']]; vid = mat == 'vidrio'; suelto = np.isin(np.array(d['nombres'])[d['pie']], ['eslabon0', 'eslabon1', 'eslabon2', 'eslabon3', 'rueda', 'rueda_doble', 'interior']); g1, g2, g3, ch = fbm(P, 330, 4, 31), fbm(P, 85, 4, 32), fbm(P, 20, 3, 33), fbm(P, (55, 55, 640), 4, 34)
        # quemaduras: negro al centro, café en la orilla y lenguas de humo hacia arriba
        q = np.zeros(len(P), np.float32)
        for c, s in self.FUEGO: e = P - np.array(c, np.float32); e[:, 2] = np.where(e[:, 2] > 0, e[:, 2] * .40, e[:, 2]); q = np.maximum(q, 1.35 - np.sqrt(((e / np.array(s, np.float32)) ** 2).sum(1)))
        q = np.where(suelto, .35 * np.clip(q, 0, 1), q + .75 * (g1 - .5) + .55 * (g2 - .5) + .35 * (ch - .5)); cafe, negro = paso(q, .02, .34), paso(q, .22, .74); ceniza = paso(q, .80, 1.05) * paso(g3, .52, .68); L *= (1 - cafe[:, None] * np.array([.38, .52, .66])); L += (np.array([.0065, .0058, .0052]) - L) * (.955 * negro * (.86 + .28 * g3).clip(0, 1))[:, None]; L += (np.array([.10, .094, .088]) - L) * (.34 * ceniza)[:, None]; O[:, 1] += (.93 - O[:, 1]) * .9 * cafe; O[:, 2] *= 1 - .92 * cafe
        # sangre oscura: manchas mojadas que escurren
        b = np.zeros(len(P), np.float32)
        for c, s in self.SANGRE: e = P - np.array(c, np.float32); b = np.maximum(b, np.exp(-(e ** 2).sum(1) / (2 * (s * .55) ** 2)))
        man = paso(.62 * g2 + .38 * g3 + .30 * b, .69, .73) * (b > .10); gota = paso(ch + .30 * b, .74, .78) * (b > .16) * (np.abs(n[:, 2]) < .6); chis = paso(fbm(P, 17, 2, 35) + .10 * b, .77, .80) * (b > .12); b = np.maximum(np.maximum(man, .9 * gota), .85 * chis)
        for i, (x, z, a, k) in enumerate(self.MANOS): s = (np.abs(P[:, 0] - x) < 260) & (np.abs(P[:, 2] - z) < 260) & (n[:, 1] < -.45) & (P[:, 1] < 0); u, v = (P[s, 0] - x) / k, (P[s, 2] - z) / k; a = np.radians(a); m = self._mano(u * np.cos(a) + v * np.sin(a), -u * np.sin(a) + v * np.cos(a), i); b[s] = np.maximum(b[s], paso(m * (.55 + .9 * g3[s]), .22, .42) * .93)
        for i, (y, z, a, k) in enumerate(self.MANOS_F): s = (np.abs(P[:, 1] - y) < 260) & (np.abs(P[:, 2] - z) < 260) & (n[:, 0] > .45) & (P[:, 0] > 0); u, v = (P[s, 1] - y) / k, (P[s, 2] - z) / k; a = np.radians(a); m = self._mano(u * np.cos(a) + v * np.sin(a), -u * np.sin(a) + v * np.cos(a), 40 + i); b[s] = np.maximum(b[s], paso(m * (.55 + .9 * g3[s]), .22, .42) * .93)
        b = np.where(suelto, .5 * b, b); rojo = np.array([.0215, .0040, .0044]) * (.45 + 1.1 * g3)[:, None]; L += (rojo - L) * (.94 * b)[:, None]; O[:, 1] += (.34 + .3 * g2 - O[:, 1]) * .9 * b; O[:, 2] *= 1 - b
        # parabrisas estrellado: dos golpes con rayos y anillos
        v = vid & (P[:, 0] > 40) & (n[:, 0] > .3)
        if v.any():
            p = P[v]; t = np.zeros(len(p), np.float32)
            for k, (y0, z0, R) in enumerate(((-560, 2090, 620), (330, 1960, 430))):
                y, z = p[:, 1] - y0, p[:, 2] - z0; rr = np.hypot(y, z); an = np.arctan2(z, y); rg = np.random.default_rng(70 + k); A = np.sort(np.linspace(-np.pi, np.pi, 17)[:-1] + rg.uniform(-.13, .13, 16)); w = an + .10 * np.sin(rr / 38 + k) + .05 * np.sin(rr / 13); da = np.abs((w[:, None] - A + np.pi) % (2 * np.pi) - np.pi); j = da.argmin(1); lar = R * rg.uniform(.45, 1., 16)[j]; t = np.maximum(t, (rr < lar) * np.clip(1.3 - da.min(1) * rr / (3.6 * (1 - .55 * rr / R)), 0, 1))
                for q0 in (52, 104, 172, 262): c = q0 * (1 + .10 * np.cos(da.min(1) * 9 + q0)) * (1 + .05 * rg.uniform(-1, 1, 16)[j]); t = np.maximum(t, (rg.uniform(0, 1, 16)[j] > .22 + q0 / 700) * np.clip(1.3 - np.abs(rr - c) / 3.0, 0, 1))
                t = np.maximum(t, paso(1 - rr / 46, 0, .5) * (.55 + .45 * fbm(p, 9, 2, 71)))
            L[v] += (np.array([.52, .56, .56]) - L[v]) * (.9 * t)[:, None]
        for k, X in (('color', srgb(np.clip(L, 0, 1))), ('orm', np.clip(O, 0, 1))): I[k][hay] = X; Y = rellena(I[k], hay, 6); cv2.imwrite(f'{r}_{k}.png', (np.clip(Y[::-1], 0, 1) * 255 + .5).astype(np.uint8)[..., ::-1])

    # ---------------------------------------------------------------- movimiento
    def cuadro(self, a, t):
        q = super().cuadro('motor_apagado', t * 2 / 2.4) if a == 'balanceo' else super().cuadro(a, t); D = self.DURA[a]; w = 2 * np.pi * t / D; k = max(1, round(D * .85)); m = dict(motor_apagado=.5, abrir_puerta=.8, motor_encendido=1.1, avanzar=4., maxima_marcha=8., balanceo=6.)[a]; tr = 0 if a in ('motor_apagado', 'balanceo') else m * .16; atras = dict(avanzar=5., maxima_marcha=15.).get(a, 0.); g = np.radians; uno = (1., 1., 1.); cero = (0., 0., 0.)
        q['puerta_colgada'] = ((0., -.085, -.012), (g(-5 - .35 * m + .30 * m * np.sin(k * w + .6)), g(-27 + atras * .5 + m * np.sin(k * w) + tr * np.sin(7 * k * w)), g(.25 * m * np.sin(k * w + 1.5))), uno)
        for i, n in enumerate(('cadena_rota_1', 'cadena_rota_2')): c = max(1, round(D * (.72 + .22 * i))); q[n] = (cero, (g(-1.5 + .55 * m * np.sin(c * w + i)), g(atras + 1.25 * m * np.sin(c * w + 2 * i) + tr * np.sin(5 * c * w)), 0.), uno)
        q['fx_faro_der'] = (cero, cero, (.0001,) * 3); return q                                                              # ese faro ya no prende
