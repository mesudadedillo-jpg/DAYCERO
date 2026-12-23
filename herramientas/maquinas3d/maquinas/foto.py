"""La cámara de la imagen: pasa de pixeles a milímetros y de regreso. Con ella se calcaron las piezas y con ella se pinta."""
import numpy as np


class Foto:
    ANCHO, ALTO = 2576, 1449

    def __init__(self, d): self.f, self.C, self.R = d['f'], np.array(d['pos'], float) * 1000, np.array(d['R'], float); self.c0 = np.array([self.ANCHO, self.ALTO]) / 2
    def rayo(self, p): d = np.r_[(np.asarray(p, float) - self.c0) / self.f, 1] @ self.R; return d / np.linalg.norm(d)
    def plano(self, p, o, n): r = self.rayo(p); return self.C + r * ((np.asarray(o, float) - self.C) @ np.asarray(n, float)) / (r @ np.asarray(n, float))
    def x(self, p, v): return self.plano(p, (v, 0, 0), (1, 0, 0))
    def y(self, p, v): return self.plano(p, (0, v, 0), (0, 1, 0))
    def z(self, p, v): return self.plano(p, (0, 0, v), (0, 0, 1))
    def proyecta(self, X): q = (np.asarray(X, float) - self.C) @ self.R.T; return q[..., :2] * self.f / q[..., 2:] + self.c0, q[..., 2]

    def resbala(self, K):
        """para láminas dibujadas en un plano (marco K): al levantarlas h mm las recorre sobre el rayo de la cámara,
        así una lámina abombada se sigue viendo exactamente donde está en la imagen"""
        c = np.linalg.inv(K) @ np.r_[self.C, 1]; return lambda u, v, h: (u + (c[0] - u) * h / c[2], v + (c[1] - v) * h / c[2])

def mira(desde, hacia, grados=45., ancho=1100, alto=720):
    """otra cámara cualquiera (mm), con la misma interfaz que Foto"""
    c, h = np.array(desde, float), np.array(hacia, float); z = h - c; z /= np.linalg.norm(z); x = np.cross(z, (0, 0, 1.)); x /= np.linalg.norm(x); y = np.cross(z, x); F = Foto.__new__(Foto); F.C, F.R = c, np.array([x, y, z]); F.ANCHO, F.ALTO = ancho, alto; F.c0 = np.array([ancho, alto]) / 2; F.f = ancho / 2 / np.tan(np.radians(grados) / 2); return F
