"""Desgaste del Arañoide sacado de la propia imagen: a cada punto del metal se le pregunta qué tan claro u oscuro sale respecto a lo que lo rodea.
Las ocho patas son la misma pieza, así que cada punto se toma de la pata donde mejor se ve; el cuerpo es parejo, y lo que no se ve de un lado se toma del otro."""
import json, os, cv2
import numpy as np
from .foto import Foto
from .fotopintura import rasteriza, lineal
from . import postura

LUGAR = os.path.dirname(__file__)


class Fotometal:
    def __init__(self, imagen, mallas):
        """mallas = {'pata': {tramo: dict(V, T)}, 'cuerpo': [dict(V, T)...]} en milímetros"""
        J = json.load(open(os.path.join(LUGAR, 'aranoide_foto.json'))); self.f = Foto(J['camara']); I = cv2.imread(imagen).astype(np.float32) / 255; I = np.clip(I + .6 * (I - cv2.GaussianBlur(I, (0, 0), 1.2)), 0, 1)[..., ::-1]; self.L = (lineal(I) @ np.array([.2126, .7152, .0722])).astype(np.float32)
        self.patas = {n: postura.pata(np.array(a[0]), *a[1:]) for n, a in J['patas'].items()}; self.cuerpo = np.array(J['cuerpo']); V, T, D, k, self.quien = [], [], [], 0, []
        for n, P in self.patas.items():
            for t, m in mallas['pata'].items(): self.quien.append((n, t)); M = P[t]; V.append(m['V'] @ M[:3, :3].T + M[:3, 3]); T.append(m['T'] + k); D += [len(self.quien) - 1] * len(m['T']); k += len(m['V'])
        self.quien.append(('cuerpo', None)); M = self.cuerpo
        for m in mallas['cuerpo']: V.append(m['V'] @ M[:3, :3].T + M[:3, 3]); T.append(m['T'] + k); D += [len(self.quien) - 1] * len(m['T']); k += len(m['V'])
        V, T, D = np.vstack(V), np.vstack(T), np.array(D); P, z = self.f.proyecta(V); i, _, _, self.Z = rasteriza(P, T, self.f.ANCHO, self.f.ALTO, prof=z); q = np.where(i >= 0, D[np.maximum(i, 0)], -1)
        # cerca de donde una pieza tapa a otra no se puede confiar: se quita una orilla de 3 px
        Zf = np.where(np.isfinite(self.Z), self.Z, 1e5).astype(np.float32); k3 = np.ones((3, 3), np.uint8); salto = (cv2.dilate(Zf, k3) - cv2.erode(Zf, k3)) > 45; self.lejos = cv2.distanceTransform((~(cv2.dilate(salto.astype(np.uint8), k3) > 0)).astype(np.uint8), cv2.DIST_L2, 5)

    def mira(self, X, N, M):
        """(claridad, confianza) de los puntos X con normales N puestos en el lugar M"""
        W = X @ M[:3, :3].T + M[:3, 3]; n = N @ M[:3, :3].T; v = self.f.C - W; d = np.linalg.norm(v, axis=1); nv = np.sum(n * v, 1) / d; P, z = self.f.proyecta(W); p = P.astype(np.float32); m = len(p); w = 4096; g = np.zeros((-(-m // w), w, 2), np.float32); g.reshape(-1, 2)[:m] = p; s = lambda A, k: cv2.remap(A, g[..., 0], g[..., 1], k, borderMode=cv2.BORDER_REPLICATE).reshape(-1)[:m]; q = np.clip(np.round(P).astype(int), 0, [self.f.ANCHO - 1, self.f.ALTO - 1]); libre = (z < self.Z[q[:, 1], q[:, 0]] + 9) & (nv > .16); c = np.clip((nv - .16) / .5, 0, 1) * np.clip((s(self.lejos, cv2.INTER_LINEAR) - .5) / 3, 0, 1) * libre * np.clip(9500 / d, .6, 1.2) ** 2; return np.maximum(s(self.L, cv2.INTER_CUBIC), 0), c

    def hoja(self, clave, d):
        """detalle (logaritmo de qué tan claro es cada punto comparado con su cara) y peso, en la textura de la pata o del cuerpo"""
        hay = d['ide'] < 255; X, N, pie = d['pos'][hay].astype(np.float64), d['nor'][hay].astype(np.float64), d['pie'][hay]; n = len(X); A, C = np.zeros(n, np.float32), np.zeros(n, np.float32)
        lleno = lambda x: self._lleno(x, hay)
        lugares = [(np.where(pie == i)[0], [(P[t], 1) for P in self.patas.values()]) for i, t in enumerate(d['tramos'])] if clave == 'pata' else [(np.arange(n), [(self.cuerpo, 1), (self.cuerpo, -1)])]
        H = hay.astype(np.float32); ba = lambda x, s: (cv2.GaussianBlur(lleno(x) * H, (0, 0), s) / np.maximum(cv2.GaussianBlur(H, (0, 0), s), .02))[hay]; mejor = np.zeros(n, np.float32)
        for s, L in lugares:
            for M, lado in L:
                e = np.array([1, lado, 1.]); a, c = self.mira(X[s] * e, N[s] * e, M); cs = np.zeros(n, np.float32); cs[s] = c; cs = ba(cs, 5) * (cs > 0); g = cs[s] > mejor[s]; q = s[g]; mejor[q] = cs[q]; A[q] = a[g]; C[q] = c[g]
        # se compara contra el promedio de la misma cara (puntos vecinos que miran hacia el mismo lado)
        w = np.clip(C * 2.2, 0, 1); D = np.array([(x, y, z) for x in (-1, 0, 1) for y in (-1, 0, 1) for z in (-1, 0, 1) if x or y or z], float); D /= np.linalg.norm(D, axis=1, keepdims=True); b = np.argmax(N @ D.T, 1); R = np.zeros(n, np.float32); lg = np.log(A + .006)
        for k in range(len(D)):
            m = (b == k); u = w * m
            if u.sum() < 50: continue
            p, q = lleno(lg * u), lleno(u.astype(np.float32)); base = 0; tot = 0
            for s_, pe in ((16, .7), (44, .3)): bq = cv2.GaussianBlur(q, (0, 0), s_); base = base + pe * cv2.GaussianBlur(p, (0, 0), s_) / np.maximum(bq, 1e-3); tot = tot + pe
            R[m] = (lg - (base / tot)[hay])[m]
        return lleno(np.clip(R, -1.5, 1.25)), lleno(w)

    @staticmethod
    def _lleno(x, hay): A = np.zeros(hay.shape, np.float32); A[hay] = x; return A
