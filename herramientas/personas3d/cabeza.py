"""Cabeza con cara para los maniquíes: la forma sale de la malla libre de MakeHuman (CC0) y se pega al cuello del maniquí.

    class CabezaJosh(Cabeza):
        rasgos = {"nose/nose-scale-horiz-decr": .3}
        iris = (.10, .055, .03)

Cada persona hereda de Cabeza y solo escribe lo que cambia (género, mezcla, edad, rasgos, piel, ojos, cejas…)."""
import functools, math
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
import mh

def s01(x, a=0., b=1.): t = np.clip((x - a)/(b - a), 0, 1); return t*t*(3 - 2*t)
def lados(*r): return [x for q in r for x in (q.replace("#", "l"), q.replace("#", "r"))]

@functools.lru_cache(None)
def mascara(*rutas, corte=.12):
    """dónde está cada rasgo: qué tanto mueve cada vértice una forma de MakeHuman (0..1)"""
    m = 0
    for r in rutas: d = np.linalg.norm(mh.objetivo(r), axis=1); m = np.maximum(m, d/max(d.max(), 1e-9))
    return s01(m, corte*.3, corte + .35)


@functools.lru_cache(None)
def dentro_boca():
    """lo de adentro de los labios (no se ve con la boca cerrada): vértices y cuánto hay que hundirlos para que nunca se asomen junto a la nariz o la barbilla"""
    V0, F, T, FT, G = mh.base(); V = mh.forma("female", etnia=(("caucasian", .6), ("asian", .3), ("african", .1)), musculo=.4, peso=.45); cu = [f for f, g in zip(F, G) if g == "body"]; t = np.array([x for f in cu for x in ((f[0], f[1], f[2]), (f[0], f[2], f[3]) if len(f) == 4 else (f[0], f[1], f[2]))]); top = V[np.unique(t)][:, 2].max(); t = t[V[t].mean(1)[:, 2] > top - .24]; A = BVHTree.FromPolygons([Vector(v) for v in V], t.tolist()); N = np.cross(V[t[:, 1]] - V[t[:, 0]], V[t[:, 2]] - V[t[:, 0]]); VN = np.zeros_like(V); [np.add.at(VN, t[:, k], N) for k in range(3)]; VN /= np.maximum(np.linalg.norm(VN, axis=1, keepdims=True), 1e-12)
    bo = V[520]; us = np.unique(t); q = V[us] - bo; m = (np.abs(q[:, 0]) < .036) & (np.abs(q[:, 2]) < .042) & (q[:, 1] < .045); us = us[m]; n = 140; k = np.arange(n) + .5; z = 1 - 2*k/n; a = np.pi*(1 + 5**.5)*k; D = np.stack([np.cos(a)*np.sqrt(1 - z*z), np.sin(a)*np.sqrt(1 - z*z), z], 1); D = [Vector(d) for d in D if d[1] < -.12]
    h = np.array([sum(A.ray_cast(Vector(V[i] + VN[i]*4e-4), d)[0] is None for d in D) <= 2 for i in us]); us = us[h]; z = V[us][:, 2] - bo[2]; w = np.maximum(s01(z, .004, .016), s01(-z, .008, .020)); return us, w


@functools.lru_cache(None)
def _piel(): V, F, T, FT, G = mh.base(); return np.unique([i for f, g in zip(F, G) if g == "body" for i in f])

class Cabeza:
    genero, etnia = "male", (("caucasian", .62), ("asian", .28), ("african", .10))
    viejo, peso, musculo = 0., .45, .5
    alto_cabeza = .222                 # de la barbilla a la coronilla, en metros
    ancho = 1.05                       # un poco más ancha, como el maniquí
    rasgos = {}                        # {forma de MakeHuman: cuánto}; con # se aplica a los dos lados
    gesto = {}                         # {gesto: cuánto}: cejas, boca abierta…
    mirada = (0., 0.)                  # hacia dónde ven los ojos (grados: izquierda, arriba)
    ojos_abiertos = 1.
    suave = 0.                         # rasgos más finos: qué tanto se mezcla con la forma del otro género (hombres jóvenes: .2 a .35)
    redondea = 0.                      # cuánto ensancha la bóveda del cráneo (la malla libre la trae en pico)

    def _mezcla(self, nombre):
        d = {}
        for k in reversed(type(self).__mro__):
            if nombre in vars(k): d.update(vars(k)[nombre])
        return d

    def objetivos(self):
        out = {}
        for k, w in self._mezcla("rasgos").items():
            for r in (lados(k) if "#" in k else [k]): out[r] = out.get(r, 0) + w
        for k, w in self._mezcla("gesto").items():
            for r in ([k.replace("#", x) for x in ("left", "right")] if "#" in k else [k]): out["expression/units/caucasian/" + r] = w
        return out

    def forma(self, gesto=True):
        """vértices de la malla libre con todos los rasgos; gesto=False para medir con la cara en reposo"""
        o = {k: w for k, w in self.objetivos().items() if gesto or not k.startswith("expression")}; V = mh.forma(self.genero, etnia=self.etnia, musculo=self.musculo, peso=self.peso, viejo=self.viejo, objetivos=o)
        if self.suave: V = V + self.suave*(mh.forma("female" if self.genero == "male" else "male", etnia=self.etnia, musculo=self.musculo, peso=self.peso, viejo=self.viejo) - mh.forma(self.genero, etnia=self.etnia, musculo=self.musculo, peso=self.peso, viejo=self.viejo))
        if self.redondea: cu, z0 = _piel(), V[_piel()][:, 2].max(); t = (z0 - V[cu][:, 2])/.105; b = np.sin(np.pi*np.clip(t, 0, 1))**1.0*(t > 0); V[cu, 0] *= 1 + self.redondea*b*np.clip(1.6*(1 - t) + .25, 0, 1)
        return V

    # ------------------------------------------------------------------ forma
    def malla(self, alto, frente, anillo, piel_base, cruda=False):
        """alto = altura de la persona; frente = y de la cara del maniquí; anillo = puntos (n, 3) de la base del cuello, en orden; piel_base = (V, F) del maniquí para pegar el cuello.
        Regresa dict con V, F, uvmh, máscaras por vértice, ojos y puntos de referencia"""
        V, F, T, FT, G = mh.base(); V = self.forma(); cu = np.unique([i for f, g in zip(F, G) if g == "body" for i in f]); P = V[cu]; top = P[:, 2].max()
        idx, w_ = dentro_boca(); V[idx] = V[idx]*np.stack([1 - .16*w_, 1 + 0*w_, 1 + 0*w_], 1) + np.stack([0*w_, .0085*w_, -.0045*w_*np.sign(V[idx][:, 2] - V[520][2])], 1)
        # sin el gesto, para medir igual aunque la boca vaya abierta
        N = self.forma(False); Q = N[cu]; m = (np.abs(Q[:, 0]) < .006) & (Q[:, 2] > top - .26); q = Q[m]; me = q[np.argmin(q[:, 1] + .55*q[:, 2])]; H = top - me[2]; k = self.alto_cabeza/H
        fr = q[np.abs(q[:, 2] - (top - .38*H)) < .012][:, 1].min(); A = np.array([k*self.ancho, k, k]); B = np.array([0, frente - fr*k, alto - top*k]); V = V*A + B; self.k, self.A, self.B = k, A, B
        # cuello: se pega a la superficie del maniquí conforme baja
        arbol = BVHTree.FromPolygons([Vector(v) for v in piel_base[0]], piel_base[1]); an = np.asarray(anillo); o = an.mean(0); th = np.arctan2(an[:, 1] - o[1], an[:, 0]); q = np.argsort(th); per = lambda x, c: np.interp(x, np.r_[th[q] - 2*np.pi, th[q], th[q] + 2*np.pi], np.tile(c[q], 3)); a = np.arctan2(V[:, 1] - o[1], V[:, 0]); z0, r0 = per(a, an[:, 2]), per(a, np.hypot(an[:, 0], an[:, 1] - o[1])); rr = np.hypot(V[:, 0], V[:, 1] - o[1]); t = V[:, 2] - z0; w = 1 - s01(t, .006, .062); cerca = np.zeros(len(V), bool); cerca[cu] = True; cerca &= (w > 0) & (t > -.07) & (np.abs(V[:, 0]) < .2); Np = np.zeros_like(V)
        for i in np.nonzero(cerca)[0]:
            c, n, _, _ = arbol.find_nearest(Vector(V[i])); c, n = np.array(c), np.array(n); V[i] += w[i]*(c + n*(.0005 - .0018*(1 - s01(t[i], -.026, -.006))) - V[i]); Np[i] = n*w[i]
        si = [j for j, (f, g) in enumerate(zip(F, G)) if g == "body" and min(t[i] for i in f) > -.030 and all(rr[i] < r0[i] + .024 + max(t[i], 0)*1.6 for i in f)]
        us = np.unique([i for j in si for i in F[j]]); inv = np.full(len(V), -1); inv[us] = np.arange(len(us)); out = dict(V=V[us], F=[[int(inv[i]) for i in F[j]] for j in si], orig=us, w=w[us], uvmh=[[T[i] for i in FT[j]] for j in si])
        L = lambda *r, c=.12: mascara(*lados(*r) if any("#" in x for x in r) else r, corte=c)[us]
        out["mask"] = dict(labio_a=L("mouth/mouth-upperlip-volume-incr", c=.35), labio_b=L("mouth/mouth-lowerlip-volume-incr", c=.35), labio_x=L("mouth/mouth-upperlip-ext-up", "mouth/mouth-lowerlip-ext-down", c=.45), nariz=L("nose/nose-volume-incr", "nose/nose-flaring-incr"), punta=L("nose/nose-point-width-incr"), mejilla=L("cheek/#-cheek-volume-incr"), pomulo=L("cheek/#-cheek-bones-incr"), oreja=L("ears/#-ear-scale-incr"), pabellon=s01(np.maximum(*[(lambda d: d/d.max())(np.linalg.norm(mh.objetivo(f"ears/{l}-ear-trans-up"), axis=1)) for l in "lr"]), .90, .985)[us], ojera=L("eyes/#-eye-bag-incr"), barba=np.maximum(L("chin/chin-jaw-drop-incr"), L("chin/chin-width-incr")))
        # ojos: centro y radio de cada globo
        out["ojos"] = {}
        for l in "lr": e = np.unique([i for f, g in zip(F, G) if g == f"helper-{l}-eye" for i in f]); E = V[e]; c = (E.max(0) + E.min(0))/2; out["ojos"][l] = (c, float((E.max(0) - E.min(0))[2]/2))
        out["pest"] = {}
        for l in "lr":
            for n in "12": j = [f for f, g in zip(F, G) if g == f"helper-{l}-eyelashes-{n}"]; u = np.unique([i for f in j for i in f]); out["pest"][l + n] = (V[u], [[int(np.searchsorted(u, i)) for i in f] for f in j])
        out["dientes"] = {}
        for n in ("upper-teeth", "lower-teeth", "tongue"): j = [f for f, g in zip(F, G) if g == "helper-" + n]; u = np.unique([i for f in j for i in f]); out["dientes"][n] = (V[u], [[int(np.searchsorted(u, i)) for i in f] for f in j])
        out["menton"] = me*A + B; out["top"] = alto; out["VT"] = V; import medidas as ME; out["ptos"] = {n: V[i].copy() for n, i in ME._fijos().items()}; out["linea_boca"] = self.linea_boca(V, [f for f, g in zip(F, G) if g == "body" and V[f[0]][2] > me[2]*k + B[2] - .02], out["ptos"]); self.r = out; return out


def _linea_boca(self, V, F, pt):
    """por dónde se juntan los labios, medido de frente: (distancia al centro, altura)"""
    A = BVHTree.FromPolygons([Vector(v) for v in V], F); xc, z0 = pt["comisura"][0], pt["boca"][2]; X = np.linspace(0, 1.08*xc, 28); Z = []; hu, hl = max(.004, (pt["labio_a"][2] - z0)*.85), max(.004, (z0 - pt["labio_b"][2])*.85); z = z0
    for x in X:
        q = np.linspace(z - hl, z + hu, 61); y = np.array([(lambda h: h[1] if h is not None else -9.)(A.ray_cast(Vector((x, -1., a)), Vector((0, 1, 0)))[0]) for a in q]); m = len(q)//2 if x == 0 else int(np.argmin(np.abs(q - z))); u, l = m + int(np.argmin(y[m:])), int(np.argmin(y[:m + 1])); s = y[l:u + 1]; w = q[l:u + 1]
        if len(s) > 2: d = s - np.interp(w, [w[0], w[-1]], [s[0], s[-1]]); z = float(w[np.argmax(d)]) if d.max() > .0003 else z
        Z.append(z)
    Z = np.array(Z)
    for _ in range(3): Z[1:-1] = .25*Z[:-2] + .5*Z[1:-1] + .25*Z[2:]
    return X, Z
Cabeza.linea_boca = _linea_boca
