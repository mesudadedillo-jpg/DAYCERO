"""Escultura por campos de distancia (SDF): conos redondeados, elipsoides y cajas
unidos con mezcla suave, y malla por marching cubes. Cada primitiva lleva una etiqueta
(piel, ropa, pelo...) que decide el material de la superficie que la toca."""
import numpy as np
from skimage.measure import marching_cubes

def _q2m(q):
    w, x, y, z = q
    return np.array([[1-2*(y*y+z*z), 2*(x*y-z*w), 2*(x*z+y*w)],
                     [2*(x*y+z*w), 1-2*(x*x+z*z), 2*(y*z-x*w)],
                     [2*(x*z-y*w), 2*(y*z+x*w), 1-2*(x*x+y*y)]])

def eje_a_matriz(x, y=None):
    """Base ortonormal con el eje local X a lo largo de x."""
    x = np.asarray(x, float); x = x / np.linalg.norm(x)
    t = np.array([0, 0, 1.0]) if y is None else np.asarray(y, float)
    if abs(np.dot(t, x)) > 0.95: t = np.array([0, 1.0, 0])
    z = np.cross(x, t); z /= np.linalg.norm(z); y = np.cross(z, x)
    return np.stack([x, y, z], 1)  # columnas = ejes locales

class Prim:
    def __init__(self, tipo, tag, k, **kw):
        self.tipo, self.tag, self.k, self.kw = tipo, tag, k, kw
        self.op = kw.pop("op", "union")
        self.cortes = kw.pop("cortes", None) or []
        self.region = kw.pop("region", None)
        self.prioridad = kw.pop("prioridad", 0.0)
        self.hueco = kw.pop("hueco", 0.0)          # >0: solo una cáscara de ese grosor (tela suelta)
        self.aabb = self._aabb()

    def _aabb(self):
        kw = self.kw
        if self.tipo == "cono":
            a, b = np.array(kw["a"]), np.array(kw["b"]); r = max(kw["ra"], kw["rb"])
            return np.minimum(a, b) - r, np.maximum(a, b) + r
        if self.tipo == "elip":
            c = np.array(kw["c"]); r = max(kw["r"])
            return c - r, c + r
        if self.tipo == "caja":
            c = np.array(kw["c"]); r = np.linalg.norm(kw["d"]) / 2 + kw.get("redondeo", 0)
            return c - r, c + r
        if self.tipo == "toro":
            c = np.array(kw["c"]); r = kw["R"] + kw["r"]
            return c - r, c + r
        if self.tipo == "tubo":
            P = np.asarray(kw["P"]); r = max(np.max(kw["RX"]), np.max(kw["RY"]))
            return P.min(0) - r, P.max(0) + r

    def dist(self, p):
        d = self._dist(p)
        if self.hueco: d = np.abs(d) - self.hueco
        for (q, n) in self.cortes:   # conserva el lado donde (p-q)·n < 0
            d = np.maximum(d, (p - np.asarray(q)) @ np.asarray(n))
        return d

    def _dist(self, p):
        kw = self.kw
        if self.tipo == "cono":
            a, b, r1, r2 = np.array(kw["a"]), np.array(kw["b"]), kw["ra"], kw["rb"]
            ba = b - a; l2 = ba @ ba; rr = r1 - r2; a2 = l2 - rr*rr; il2 = 1.0/l2
            pa = p - a; y = pa @ ba; z = y - l2
            q = pa*l2 - np.outer(y, ba); x2 = np.einsum("ij,ij->i", q, q)
            y2 = y*y*l2; z2 = z*z*l2; k = np.sign(rr)*rr*rr*x2
            d = (np.sqrt(np.maximum(x2*a2*il2, 0)) + y*rr)*il2 - r1
            c1 = np.sign(z)*a2*z2 > k; c2 = np.sign(y)*a2*y2 < k
            d = np.where(c2, np.sqrt(x2 + y2)*il2 - r1, d)
            d = np.where(c1, np.sqrt(x2 + z2)*il2 - r2, d)
            return d
        if self.tipo == "elip":
            c, r = np.array(kw["c"]), np.array(kw["r"], float)
            M = kw.get("M")
            q = p - c
            if M is not None: q = q @ M
            k0 = np.linalg.norm(q / r, axis=1); k1 = np.linalg.norm(q / (r*r), axis=1)
            return k0*(k0 - 1.0)/np.maximum(k1, 1e-9)
        if self.tipo == "caja":
            c, d, rd = np.array(kw["c"]), np.array(kw["d"])/2, kw.get("redondeo", 0.0)
            M = kw.get("M")
            q = p - c
            if M is not None: q = q @ M
            q = np.abs(q) - (d - rd)
            return np.linalg.norm(np.maximum(q, 0), axis=1) + np.minimum(np.max(q, axis=1), 0) - rd
        if self.tipo == "tubo":
            # tubo de sección elíptica que cambia suave a lo largo de una curva (loft)
            P, RX, RY, X = (np.asarray(kw[k_], float) for k_ in ("P", "RX", "RY", "X"))
            best = np.full(len(p), 1e9)
            for i in range(len(P) - 1):
                a, b = P[i], P[i + 1]; d = b - a; L2 = d @ d; T = d / np.sqrt(L2)
                tr = ((p - a) @ d) / L2
                t = np.clip(tr, 0, 1)
                lo_ = 0.0 if i == 0 else -0.6; hi_ = 1.0 if i == len(P) - 2 else 1.6   # uniones internas sin tapas: sin abolladuras
                tp = np.clip(tr, lo_, hi_)
                v = p - (a + tp[:, None] * d)
                rx = RX[i] + t * (RX[i + 1] - RX[i]); ry = RY[i] + t * (RY[i + 1] - RY[i])
                Xp = X[i] + t[:, None] * (X[i + 1] - X[i]); Xp -= (Xp @ T)[:, None] * T; Xp /= np.linalg.norm(Xp, axis=1)[:, None]
                Yp = np.cross(T, Xp)
                lx = np.einsum("ij,ij->i", v, Xp); ly = np.einsum("ij,ij->i", v, Yp); al = np.abs(v @ T)
                k0 = np.sqrt((lx/rx)**2 + (ly/ry)**2); k1 = np.sqrt((lx/rx**2)**2 + (ly/ry**2)**2)
                de = np.where(k1 > 1e-6, k0 * (k0 - 1.0) / np.maximum(k1, 1e-9), -np.minimum(rx, ry))
                dd = np.where(de > 0, np.sqrt(de*de + al*al), np.where(al > 1e-7, np.maximum(de, al), de))
                best = np.minimum(best, dd)
            return best
        if self.tipo == "toro":
            c, R, r = np.array(kw["c"]), kw["R"], kw["r"]
            M = kw.get("M"); q = p - c
            if M is not None: q = q @ M
            qx = np.sqrt(q[:, 0]**2 + q[:, 1]**2) - R
            return np.sqrt(qx*qx + q[:, 2]**2) - r

def smin(a, b, k):
    if k <= 0: return np.minimum(a, b)
    h = np.maximum(k - np.abs(a - b), 0) / k
    return np.minimum(a, b) - h*h*k*0.25

def smax(a, b, k):
    return -smin(-a, -b, k)

class Escultura:
    def __init__(self):
        self.prims = []
        self.region = None

    def _add(self, tipo, tag, k, **kw):
        kw.setdefault("region", self.region)
        p = Prim(tipo, tag, k, **kw); self.prims.append(p); return p

    def capa(self, regiones, t, tag, k=0.012, cortes=(), extra_r=None, prioridad=0.0):
        """Copia las primitivas de esas regiones, infladas t metros: ropa o pelo sobre el cuerpo."""
        nuevas = []
        for p in list(self.prims):
            if p.region not in regiones or p.op != "union" or p.tag in ("pelo",): continue
            kw = dict(p.kw)
            tt = t if extra_r is None else extra_r.get(p.region, t)
            if p.tipo == "cono": kw["ra"] = kw["ra"] + tt; kw["rb"] = kw["rb"] + tt
            elif p.tipo == "elip": kw["r"] = tuple(np.array(kw["r"]) + tt)
            elif p.tipo == "caja": kw["d"] = tuple(np.array(kw["d"]) + 2*tt)
            elif p.tipo == "tubo": kw["RX"] = np.asarray(kw["RX"]) + tt; kw["RY"] = np.asarray(kw["RY"]) + tt
            else: continue
            q = Prim(p.tipo, tag, max(k, p.k*0.8), op="union", cortes=list(cortes), region="capa_" + tag, prioridad=prioridad, **kw)
            nuevas.append(q)
        self.prims.extend(nuevas)
        return nuevas

    # --- primitivas ---
    def cono(self, a, b, ra, rb=None, tag="piel", k=0.02, op="union", cortes=None, prioridad=0.0, hueco=0.0):
        rb = ra if rb is None else rb
        a = np.array(a, float); b = np.array(b, float)
        if np.linalg.norm(b - a) < 1e-5: b = a + np.array([0, 0, 1e-4])
        return self._add("cono", tag, k, a=a, b=b, ra=ra, rb=rb, op=op, cortes=cortes, prioridad=prioridad, hueco=hueco)

    def tubo(self, P, RX, RY, X, tag="piel", k=0.02, op="union", cortes=None, prioridad=0.0, hueco=0.0, region=None):
        kw = dict(region=region) if region else {}
        return self._add("tubo", tag, k, P=np.asarray(P, float), RX=np.asarray(RX, float), RY=np.asarray(RY, float), X=np.asarray(X, float), op=op, cortes=cortes, prioridad=prioridad, hueco=hueco, **kw)

    def elip(self, c, r, tag="piel", k=0.02, M=None, op="union", cortes=None, prioridad=0.0):
        r = (r, r, r) if np.isscalar(r) else r
        return self._add("elip", tag, k, c=np.array(c, float), r=r, M=M, op=op, cortes=cortes, prioridad=prioridad)

    def caja(self, c, d, tag="ropa", k=0.01, redondeo=0.005, M=None, op="union", cortes=None, prioridad=0.0):
        return self._add("caja", tag, k, c=np.array(c, float), d=d, redondeo=redondeo, M=M, op=op, cortes=cortes, prioridad=prioridad)

    def toro(self, c, R, r, tag="ropa", k=0.01, M=None, op="union", cortes=None, prioridad=0.0):
        return self._add("toro", tag, k, c=np.array(c, float), R=R, r=r, M=M, op=op, cortes=cortes, prioridad=prioridad)

    # --- campo ---
    def malla(self, paso=0.004, margen=0.03):
        kmax = max(p.k for p in self.prims)
        lo = np.min([p.aabb[0] for p in self.prims if p.op == "union"], 0) - margen - kmax
        hi = np.max([p.aabb[1] for p in self.prims if p.op == "union"], 0) + margen + kmax
        n = np.ceil((hi - lo) / paso).astype(int) + 1
        F = np.full(tuple(n), 1.0, np.float32)
        for p in self.prims:
            mg = margen + p.k          # la mezcla suave llega hasta k más allá de la pieza: sin esto quedan cortes rectos
            if p.tipo == "elip":       # en elipsoides planos la distancia aproximada crece lento: hay que ir más lejos
                r_ = np.array(p.kw["r"], float); mg = margen + p.k * min(4.0, r_.max() / r_.min())
            a0 = np.clip(np.floor((p.aabb[0] - mg - lo) / paso).astype(int), 0, n - 1)
            a1 = np.clip(np.ceil((p.aabb[1] + mg - lo) / paso).astype(int) + 1, 0, n)
            xs = lo[0] + paso*np.arange(a0[0], a1[0]); ys = lo[1] + paso*np.arange(a0[1], a1[1]); zs = lo[2] + paso*np.arange(a0[2], a1[2])
            G = np.stack(np.meshgrid(xs, ys, zs, indexing="ij"), -1).reshape(-1, 3)
            d = p.dist(G).reshape(len(xs), len(ys), len(zs)).astype(np.float32)
            sl = (slice(a0[0], a1[0]), slice(a0[1], a1[1]), slice(a0[2], a1[2]))
            if p.op == "union":
                F[sl] = smin(F[sl], d, p.k)
            elif p.op == "resta":
                F[sl] = smax(F[sl], -d, p.k)
        v, f, nrm, _ = marching_cubes(F, 0.0, spacing=(paso, paso, paso))
        v = v + lo
        return v, f

    def etiquetas(self, puntos):
        """Etiqueta de cada punto: la primitiva (de unión) más cercana. Si dos prendas quedan casi a la misma
        distancia (pasa donde se juntan las capas), gana la que se puso después: la de encima."""
        tags = sorted(set(p.tag for p in self.prims if p.op == "union"))
        orden = {}
        for p in self.prims:
            if p.op == "union" and p.tag not in orden: orden[p.tag] = len(orden)
        rango = {t: (-1 if t in ("piel", "pelo", "rapado") else orden[t]) for t in orden}
        mejor = np.full(len(puntos), 1e9); idx = np.zeros(len(puntos), int)
        cache = []
        for p in self.prims:
            if p.op != "union": continue
            lo, hi = p.aabb[0] - 0.02, p.aabb[1] + 0.02
            m = np.where(np.all((puntos >= lo) & (puntos <= hi), 1))[0]
            if not len(m): continue
            d = p.dist(puntos[m]) - p.prioridad
            if p.tag == "pelo": d = d + 0.004      # el pelo no tiñe la ropa donde la toca: gana solo si está claramente más cerca
            elif p.tag == "piel": d = d + 0.0025   # la piel que apenas roza la tela por dentro no sale como parche sobre la ropa
            cache.append((m, d, p.tag))
            upd = d < mejor[m]
            mejor[m[upd]] = d[upd]; idx[m[upd]] = tags.index(p.tag)
        # desempate entre capas: dentro de 3 mm de la mejor, gana la prenda de encima
        rk = np.array([rango[tags[i]] for i in idx])
        for m, d, tag in cache:
            r = rango[tag]
            if r < 0: continue
            sel = (d <= mejor[m] + 0.003) & (r > rk[m])
            if sel.any():
                ii = m[sel]; idx[ii] = tags.index(tag); rk[ii] = r
        return [tags[i] for i in idx], tags, idx

    def regiones(self, puntos):
        """Región del cuerpo (no ropa) más cercana a cada punto."""
        mejor = np.full(len(puntos), 1e9); reg = np.array([""] * len(puntos), dtype=object)
        for p in self.prims:
            if p.op != "union" or not p.region or p.region.startswith("capa_"): continue
            lo, hi = p.aabb[0] - 0.08, p.aabb[1] + 0.08
            m = np.all((puntos >= lo) & (puntos <= hi), 1)
            if not m.any(): continue
            d = p.dist(puntos[m])
            sel = np.where(m)[0]; upd = d < mejor[sel]
            mejor[sel[upd]] = d[upd]; reg[sel[upd]] = p.region
        return reg
