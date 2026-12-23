"""Quita las caras que nunca se ven (las que quedan metidas dentro de otra pieza del mismo tramo)."""
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from .piezas import Malla

def _dirs(n):
    i = np.arange(n) + .5; f = np.arccos(1 - i / n); t = np.pi * (1 + 5 ** .5) * i; return np.stack([np.sin(f) * np.cos(t), np.sin(f) * np.sin(t), np.cos(f)], 1)

def visible(M, rayos=48, lejos=6000., puntos=5, minimo=.07):
    """bool por cara: ¿se alcanza a ver? (al menos una parte chica de los rayos sale libre desde algún punto de la cara)"""
    V = M.verts(); tri, dueno = [], []
    for k, f in enumerate(M.F):
        for j in range(1, len(f) - 1): tri.append((f[0], f[j], f[j + 1])); dueno.append(k)
    B = BVHTree.FromPolygons([Vector(v) for v in V], [tuple(t) for t in tri], epsilon=0.0); D = _dirs(rayos); ve = np.zeros(len(M.F), bool); rng = np.random.default_rng(3); tope = max(1, int(np.ceil(rayos * minimo)))
    T = np.array(tri); A, b, c = V[T[:, 0]], V[T[:, 1]], V[T[:, 2]]; N = np.cross(b - A, c - A); L = np.linalg.norm(N, axis=1); ok = L > 1e-9; N[ok] /= L[ok, None]
    for i in range(len(T)):
        if ve[dueno[i]] or not ok[i]: continue
        n = N[i]; u = np.cross(n, [0, 0, 1.] if abs(n[2]) < .9 else [1., 0, 0]); u /= np.linalg.norm(u); w = np.cross(n, u); R = [Vector(d) for d in D[:, :1] * u + D[:, 1:2] * w + D[:, 2:] * n]
        for p in range(puntos if L[i] > 400 else 2):
            r = np.array([1 / 3] * 3) if p == 0 else rng.dirichlet((.6, .6, .6)); q = Vector(A[i] * r[0] + b[i] * r[1] + c[i] * r[2] + n * .15); libres = 0
            for k, d in enumerate(R):
                if B.ray_cast(q, d, lejos)[0] is None:
                    libres += 1
                    if libres >= tope: ve[dueno[i]] = True; break
                if libres + rayos - k - 1 < tope: break
            if ve[dueno[i]]: break
    return ve

def solo_visible(M, **k):
    ve = visible(M, **k); S = Malla(); V = M.verts(); F = [f for f, s in zip(M.F, ve) if s]; mat = [m for m, s in zip(M.mat, ve) if s]; us = np.unique(np.concatenate([np.array(f) for f in F])); inv = np.full(len(V), -1); inv[us] = np.arange(len(us)); return S.mete(V[us], [tuple(int(inv[i]) for i in f) for f in F], mat)
