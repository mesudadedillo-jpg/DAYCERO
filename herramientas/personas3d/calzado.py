"""Zapatos: nacen del pie del maniquí (campo de distancia fino) y llevan suela, lengüeta y agujetas. Se modela el izquierdo y el derecho es su espejo."""
import numpy as np
from scipy import ndimage as ndi
from scipy.spatial import cKDTree
from mathutils import Vector
from mathutils.bvhtree import BVHTree
import tela as T
from tela import s01
from prendas import pieza, tubo
from maniqui import HUESOS15


class Calzado:
    caja, holgura, suela, tacon, punta = .105, .0055, .026, .0, .013      # altura de la caña, grueso, alto de la suela, tacón extra, cuánto sobra en la punta
    agujetas, lado, alto_punta, vuelo, mat, mat_suela = 5, .0085, .046, .0045, "tenis", "suela"
    color, color_suela, color_agujeta, franja, sucio = (.90, .90, .88), (.88, .87, .83), (.93, .93, .91), None, .15
    pies = "LR"                         # qué pies lo llevan
    alza, talle = 0., (.30, .52)        # cuánto va levantado el talón (tacones) y dónde empieza a bajar la suela
    def arco_(self, u, alto): return self.tacon*.9*s01(u, .30, .38)*(1 - s01(u, .46, .60))
    def __init__(self, **kw):
        for k, v in kw.items(): setattr(self, k, v)
    def corte(self, o, d, e, La): return lambda P: P[:, 2] - self.caja - .16*((P - o) @ d - La*.24)      # por dónde se corta la boca del zapato

    def construir(self, c):
        J = c.J; tb, pu = J["tob_L"], J["punta_L"]; d = pu - tb; d[2] = 0; d /= np.linalg.norm(d); e = np.array([d[1]*-1, d[0], 0]); e = e if e[0] > 0 else -e; pie = c.B[(c.B[:, 0] > .02) & (c.B[:, 2] < .05 + self.alza)]; a = (pie - tb) @ d; tal, dedo = a.min(), a.max(); o = np.array([tb[0], tb[1], 0]) + d*tal; La = dedo - tal; self.L_pie = La
        lo, hi = pie.min(0) - .045, pie.max(0) + .045; lo[2], hi[2] = -.02, self.caja + .06; C = T.Campo(c.B, c.BF, .003, caja=(lo, hi)); h = C.h; X = C.puntos(); u = ((X - o) @ d)/La; v = (X - o) @ e; z = X[..., 2]
        # el pie cerrado (sin dedos sueltos) más la caja de la punta
        S = C.S; S = C.dist(S < .014, 0) + .014; pt = o + d*(La*.80); q = X - pt; el = np.sqrt(((q @ d)/(La*.20 + self.punta))**2 + ((q @ e - .002)/.043)**2 + ((z - .012)/self.alto_punta)**2) - 1; S = np.minimum(S, el*.036); S = ndi.gaussian_filter(S, 1.6); U = S - self.holgura
        # suela: la huella del zapato, un poco volada
        k = int(round((.020 - C.o[2])/h)); hu = U[:, :, k] < .001 if not self.alza else (U[:, :, int(round((.008 - C.o[2])/h)):int(round((self.alza + .030 - C.o[2])/h))] < .001).any(2); h2 = ndi.gaussian_filter((ndi.distance_transform_edt(~hu) - ndi.distance_transform_edt(hu))*h, 1.5)[:, :, None]; t = s01(u, *self.talle); alto = self.suela + self.tacon*(1 - t); sube = .011*s01(u, .80, 1.06)**1.5; arco = self.arco_(u, alto); zz = z - sube; lado = h2 - self.vuelo + .0025*np.cos(np.clip((zz - alto*.5)/alto, -1, 1)*np.pi)*-1; b = np.stack([lado, zz - alto, (arco if self.tacon else 0) - zz]); r = .004; S2 = np.linalg.norm(np.maximum(b + r, 0), axis=0) + np.minimum((b + r).max(0), 0) - r
        out = []; v1, f1 = self._mc(C, np.maximum(U, (alto + sube - .006) - z), self.lado); incl = self.corte(o, d, e, La); v1, f1 = T.recorta(v1, f1, [incl], self.lado); v2, f2 = self._mc(C, S2, self.lado*1.15)
        W = lambda V: self._w(V, tb); uv = lambda V: np.stack([((V - o) @ d)/La, (V - o) @ e, V[:, 2]], 1); n0 = len(v1); v1, f1 = self._orilla(v1, f1); kw = dict(prenda=self, largo=La, sucio=self.sucio); out.append(pieza("zapato", v1, f1, W(v1), self.mat, P0=v1, loc=uv(v1), color=self.color, estorba=True, **kw)); out.append(pieza("suela", v2, f2, W(v2), self.mat_suela, P0=v2, loc=uv(v2), color=self.color_suela, suela_h=self.suela + self.tacon, **kw))
        if self.franja: out[0]["franja"] = self.franja
        if self.agujetas: out += self._agujetas(v1, f1, o, d, e, La, W)
        return (out if "L" in self.pies else []) + ([self._espejo(p) for p in out] if "R" in self.pies else [])

    def _mc(self, C, S, lado):
        v, f, _, _ = T.marching_cubes(S.astype(np.float32), 0., spacing=(C.h,)*3); v += C.o; v, f = T.mayor(v, f); v, f = T.pareja(v, f, lado)
        if ((v[f[:, 0]]*np.cross(v[f[:, 1]], v[f[:, 2]])).sum(1)).sum() < 0: f = f[:, ::-1]
        return v, f

    def _orilla(self, V, F):
        """borde acolchado en la boca del zapato"""
        L = T.orillas(F)[0]; N = T.normales(V, F); p = V[L]; t = np.roll(p, -1, 0) - np.roll(p, 1, 0); t /= np.linalg.norm(t, axis=1, keepdims=True); s = np.sign(np.cross(p - p.mean(0), t)[:, 2].mean()); m = len(L); r1 = p - N[L]*.004 + (0, 0, .0025); r2 = p - N[L]*.0075 - (0, 0, .004); r3 = p - N[L]*.009 - (0, 0, .035); k = len(V); i = np.arange(m); j = (i + 1) % m; f = []; e = {(int(a), int(b)) for a, b in np.concatenate([F[:, [0, 1]], F[:, [1, 2]], F[:, [2, 0]]]).tolist()}; de = (int(L[0]), int(L[1])) in e
        for a, b in ((L, k + i), (k + i, k + m + i), (k + m + i, k + 2*m + i)): q = np.stack([a[i], b[i], b[j], a[j]], 1) if de else np.stack([a[i], a[j], b[j], b[i]], 1); f += [q[:, [0, 1, 2]], q[:, [0, 2, 3]]]
        return np.vstack([V, r1, r2, r3]), np.vstack([F] + f)

    def _w(self, V, tb):
        W = np.zeros((len(V), 15)); a = s01(V[:, 2], tb[2] + .005, tb[2] + .055); W[:, HUESOS15.index("LeftFoot")] = 1 - a; W[:, HUESOS15.index("LeftLowerLeg")] = a; return W

    def _agujetas(self, V, F, o, d, e, La, W):
        A = BVHTree.FromPolygons([Vector(v) for v in V], F.tolist()); n = self.agujetas; out = []
        def toca(u, x, alto):
            q = o + d*(u*La) + e*x; r = A.ray_cast(Vector((*q[:2], .30)), Vector((0, 0, -1))); return np.array(r[0]) + np.array(r[1])*alto if r[0] is not None else np.r_[q[:2], .08]
        us = np.linspace(.66, .41, n) if self.caja < .13 else np.linspace(.64, .44, n); an = np.linspace(.0135, .0185, n); P = []
        for i in range(n):
            if i == 0: P.append([toca(us[0], x*an[0], .0022 + .001*(1 - x*x)) for x in np.linspace(-1, 1, 9)]); continue
            for s in (1, -1): P.append([toca(us[i - 1] + (us[i] - us[i - 1])*t, s*(an[i - 1] + (-an[i] - an[i - 1])*t), .0022 + .0022*np.sin(np.pi*t) + (.0014 if s > 0 else 0)) for t in np.linspace(0, 1, 11)])
        c = toca(us[-1] - .012, 0, .0045)
        for s in (1, -1):
            P.append([c + e*s*x + d*y + np.array([0, 0, z]) for x, y, z in ((0, 0, 0), (.012, .003, .006), (.026, .010, .004), (.036, .020, -.006), (.033, .028, -.012), (.022, .024, -.007), (.010, .012, -.001), (.001, .002, .002))]); P.append([toca(us[-1] + .02*t, s*(.004 + .036*t), .003) for t in np.linspace(0, 1, 8)])
        from scipy.interpolate import CubicSpline
        for p in P: p = np.array(p); q = CubicSpline(np.linspace(0, 1, len(p)), p)(np.linspace(0, 1, 14)); v, f, w = tubo(q, .0021, 5, W(q)); out.append(pieza("agujeta", v, f, w, "agujeta", color=self.color_agujeta))
        return out

    @staticmethod
    def _espejo(p):
        V = p["V"]*[-1, 1, 1]; W = p["W"][:, [HUESOS15.index(h.replace("Left", "#").replace("Right", "Left").replace("#", "Right")) for h in HUESOS15]]; q = dict(p, V=V, F=p["F"][:, ::-1], P0=p["P0"]*[-1, 1, 1], W=W)
        if "loc" in p: q["loc"] = p["loc"]
        return q


class Tenis(Calzado): pass
class Bota(Calzado):
    caja, holgura, suela, tacon, agujetas, alto_punta, mat, mat_suela, vuelo = .205, .0085, .024, .012, 6, .052, "bota", "suela_negra", .0065
    color, color_suela, color_agujeta = (.085, .08, .08), (.07, .07, .07), (.10, .10, .10)
class Vestir(Calzado):
    caja, holgura, suela, tacon, agujetas, alto_punta, mat, mat_suela, vuelo, punta = .078, .0045, .010, .014, 4, .040, "zapato_vestir", "suela_negra", .003, .024
    color, color_suela, color_agujeta, sucio = (.07, .065, .065), (.05, .05, .05), (.08, .08, .08), .08
class Tacon(Calzado):
    """zapatilla de tacón: el pie va levantado de atrás (lo levanta persona.deforma con `alza_talon`)"""
    caja, holgura, suela, tacon, punta, agujetas, alto_punta, mat, mat_suela, vuelo = .072, .0030, .0075, .046, .020, 0, .034, "zapato_vestir", "suela", .0006
    color, color_suela, sucio = (.93, .93, .92), (.80, .78, .74), .05
    alza, talle = .046, (.30, .64)
    def arco_(self, u, alto): return np.maximum(alto - .0085, 0)*s01(u, .19, .24)
    def corte(self, o, d, e, La): return lambda P: P[:, 2] - np.interp((P - o) @ d/La, [-.05, .10, .32, .55, .66, .74], [.112, .108, .078, .052, .058, .30])
class Calcetin(Calzado):
    """el pie sin zapato: calcetín caído y sucio"""
    caja, holgura, suela, tacon, punta, agujetas, alto_punta, mat, mat_suela, vuelo = .150, .0016, .0035, .0, .001, 0, .030, "punto", "punto", .0
    color, color_suela, sucio = (.72, .71, .68), (.46, .44, .40), .9
