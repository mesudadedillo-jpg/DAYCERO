"""Una persona completa sobre el maniquí aprobado: cuerpo, cara, pelo, ropa que cayó de verdad, objetos, texturas, esqueleto R15 y animaciones.

Persona
 ├─ Hombre / Mujer                 maniquí, cabeza y medidas base
 │    ├─ Josh1 → Josh2 → Josh3     cada versión hereda y solo cambia lo suyo
 │    └─ …
 └─ (mezcla) Infectado             piel, venas, ojos, mugre y movimientos de zombi

Una hija solo escribe lo que cambia: estatura, zonas del cuerpo, cara, pelo, ropa, objetos.
"""
import copy, math, os, sys, time
import numpy as np, bpy
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree
from scipy.spatial import cKDTree
import tela as T, cabello as CB, peinados as PN, mechones as ME, manto as MA, mh, capas as CA
from lienzo_pelo import LienzoPelo
from tela import s01, tris
from maniqui import ManiquiHombre, ManiquiMujer, HUESOS15, datos, ESPEJO
from cabeza import Cabeza
from rostros import RostroHombre, RostroMujer
from prendas import Contexto
from cuerpo import armar_esqueleto
from pintura import Lienzo, lin, srgb
from pintores import PINTORES

AQUI = os.path.dirname(os.path.abspath(__file__))
SALIDA = os.environ.get("SALIDA_PJ", os.path.join(AQUI, "salida"))
MEMORIA = os.environ.get("MEMORIA_PJ", os.path.join(AQUI, "memoria"))      # telas y peinados ya calculados: si nada cambió, no se repiten
def _u(v): v = np.asarray(v, float); return v/np.linalg.norm(v)
def giro(eje, g): return np.array(Matrix.Rotation(math.radians(g), 3, Vector(eje)))

# =========================================================================== manos
MANOS = {                                      # flexión (nudillo, medio, punta) de índice a meñique, y pulgar (cierra, dobla, base, punta)
    "suelta": None,
    "agarre": dict(d=((52, 78, 40), (60, 84, 44), (64, 86, 46), (66, 84, 48)), p=(62, 20, 22, 38)),
    "puno": dict(d=((78, 96, 58), (82, 98, 60), (84, 98, 60), (84, 94, 60)), p=(70, 30, 30, 48)),
    "abierta": dict(d=((-4, 8, 4), (0, 8, 4), (2, 10, 5), (0, 10, 5)), p=(8, 0, 4, 6)),
    "garra": dict(d=((-16, 56, 44), (-10, 60, 46), (-8, 60, 46), (-10, 54, 44)), p=(20, 10, 20, 40)),
    "pinza": dict(d=((48, 46, 30), (56, 52, 34), (60, 70, 40), (62, 74, 44)), p=(52, 26, 14, 16)),
    "telefono": dict(d=((26, 44, 26), (30, 46, 28), (32, 48, 28), (34, 46, 28)), p=(34, 6, 10, 14)),
}
def posar_mano(V, n, lado, tipo, J):
    """dobla los dedos del maniquí. Regresa los vértices, el marco del puño (Z hacia el pulgar, X sale de la palma) y los datos de las uñas"""
    suf, E = ("", np.ones(3)) if lado == "L" else ("'", ESPEJO); V = V.copy(); idx = [i for k, i in n.items() if k.endswith("'") == (lado == "R")]; P = V*E; g = lambda k: n[k + suf]; esc = np.linalg.norm(J["dedos_L"] - J["muneca_L"])/.13
    pal = np.array([P[g(k)] for k in ("H2p1", "H3p1", "H3p2", "H3p3")]).mean(0) if "H3p3" + suf in n else np.array([P[i] for k, i in n.items() if k[:1] == "H" and "p" in k and k.endswith("'") == (lado == "R")]).mean(0); dor = np.array([P[i] for k, i in n.items() if k[:1] == "H" and "d" in k and k.endswith("'") == (lado == "R")]).mean(0)
    an = {f: [[g(f"D{f}r{r}_{k}") for k in range(10) if f"D{f}r{r}_{k}{suf}" in n] for r in range(1, 9) if f"D{f}r{r}_1{suf}" in n or f"D{f}r{r}_0{suf}" in n] for f in range(1, 6)}; ce = {f: [P[a].mean(0) for a in an[f]] + [P[g(f"D{f}y")]] for f in an}
    b2, b5 = ce[2][0], ce[5][0]; u = _u((ce[2][0] + ce[3][0] + ce[4][0] + ce[5][0])/4 - J["muneca_L"]); w = b2 - b5; w = _u(w - u*(w @ u)); nn = pal - dor; nn = _u(nn - u*(nn @ u) - w*(nn @ w)); q = MANOS[tipo]; uñas = []
    for f in range(1, 6):
        c = ce[f]; m = len(c) - 1; d = _u(c[-1] - c[0]); jn = (0, 3, 5) if f > 1 else (0, 3, 4); R = np.eye(3); c2 = [c[0]]; giros = {}
        if q is None: ang = (0, 0, 0); eje = _u(np.cross(d, nn)); pre = np.eye(3)
        elif f > 1: ang = q["d"][f - 2]; eje = _u(np.cross(d, nn)); pre = giro(nn, 0)
        else: a = q["p"]; pre = giro(np.cross(w, nn), a[0]); d2 = pre @ d; meta = _u(-w*.75 + nn*.1 + u*.35); eje = _u(np.cross(d2, meta)); ang = (a[1], a[2], a[3])
        R = np.eye(3); base = pre; Rr = []
        for i in range(m + 1):
            if i > 0: c2.append(c2[-1] + R @ base @ (c[i] - c[i - 1]))
            if i in jn: h = giro(eje, ang[jn.index(i)]*(.5 if i else .35)); Rr.append(h @ R @ base if i else (h if f > 1 else giro(np.cross(w, nn), (q["p"][0] if q else 0)*.5) @ np.eye(3))); R = giro(eje, ang[jn.index(i)]) @ R
            else: Rr.append(R @ base)
        for i, a in enumerate(an[f]): P[a] = c2[i] + (P[a] - c[i]) @ Rr[i].T
        P[g(f"D{f}y")] = c2[-1]; Rf = R @ base; df = _u(c2[-1] - c2[-3]); nd = -(Rf @ nn) if f > 1 else _u(Rf @ (-nn*.35 + np.cross(d, w)*np.sign(np.cross(d, w) @ -nn + 1e-9)*.0 - nn*.65)); nd = _u(nd - df*(nd @ df)); r_ = np.linalg.norm(P[an[f][-1]] - c2[m - 1], axis=1).mean()
        an_ = {1: .0066, 2: .0052, 3: .0054, 4: .0051, 5: .0043}[f]*esc; uñas.append(dict(p=c2[-1]*E, d=df*E, l=np.cross(df, nd)*E, n=nd*E, a=an_, la=an_*2.35, nud=[(c2[i] - (Rr[i] @ nn)*r_)*E for i in jn[1:]] + [(c2[0] - nn*r_*1.2)*E]))
        ce[f] = c2
    V[idx] = P[idx]*E; o = np.mean([np.mean([ce[f][k] for k in (0, 2, 4, len(ce[f]) - 1)], 0) for f in (2, 3, 4, 5)], 0); z = np.mean([ce[2][k] - ce[5][k] for k in (0, 3)], 0); z = _u(z); x = _u(nn - z*(nn @ z)); o, z, x = o*E, z*E, x*E; y = np.cross(z, x)
    if tipo in ("suelta", "abierta"): o = (J["muneca_L"] + u*.075 + nn*.02)*E
    return V, Matrix(np.column_stack([np.vstack([np.column_stack([x, y, z]), [0, 0, 0]]), [*o, 1]]).tolist()), uñas

# =========================================================================== cabeza y pelo
class RigPersona:
    """el esqueleto visto como lo espera la biblioteca de movimientos (brazos rectos a 38°, palma hacia el muslo), también para armas y dedos"""
    def __new__(cls, arm, suelas=None, tuerce=None, agarres=None):
        from maniqui import rig_de
        r = rig_de(arm, suelas); a = math.radians(38); I = Matrix.Identity(3)
        for l, s in (("Left", "L"), ("Right", "R")):
            u, f, h = l + "UpperArm", l + "LowerArm", l + "Hand"; Nu, Nf = r.normal[u][1], r.normal[f][1]; d = (r.cola[f] - r.cab[f]).normalized(); t = (tuerce or {}).get(s, 0.); T2, T1 = Matrix.Rotation(t, 3, d), Matrix.Rotation(t*.5, 3, d); B, C = T1 @ Nf, T2 @ Nf; r.normal[f] = (Nu, B); r.normal[h] = (B, C); M, m = r.real[h], r.cab[h]
            def hijos(b):
                for x in b.children: yield x; yield from hijos(x)
            for x in hijos(arm.data.bones[h]): r.normal[x.name] = (C, C); r.cab[x.name] = m + C @ (r.real[x.name] - M); r.cola[x.name] = m + C @ (Vector(x.tail_local) - M)
        base = r.resolver; F0 = Vector((0, -1, 0)); marco = lambda y, x: Matrix((x, y, x.cross(y))).transposed()
        def sin_manos(pose):
            """las manos con destino (pose["manos"]) se vuelven giros de brazo. Cada una: dict(p=muñeca en el mundo, o (hueso, punto en reposo); polo=hacia dónde apunta el codo; d=dedos, n=palma)"""
            if not pose.get("manos"): return pose
            base({**pose, "manos": None}); pos, G, _ = r.ult; D = dict(pose.get("D", {}))
            for s, m in pose["manos"].items():
                X = "Left" if s == "L" else "Right"; u, f, h = X + "UpperArm", X + "LowerArm", X + "Hand"; H = pos[u]; A = m["p"]
                if isinstance(A, tuple) and isinstance(A[0], str): A = pos[A[0]] + G[A[0]] @ (Vector(A[1]) - r.real[A[0]])
                d0 = (r.cab[f] - r.cab[u]).normalized(); b0 = d0.cross(F0).normalized(); l1, l2 = (r.cab[f] - r.cab[u]).length, (r.cab[h] - r.cab[f]).length; v = Vector(A) - H; L = max(abs(l1 - l2)*1.02, min(v.length, (l1 + l2)*.999)); n = v.normalized(); a = (l1*l1 - l2*l2 + L*L)/(2*L); al = math.sqrt(max(l1*l1 - a*a, 0)); po = Vector(m.get("polo", (0, 1, 0))); po = (po - n*po.dot(n)).normalized(); K = H + n*a + po*al; u1 = (K - H).normalized(); u2 = (H + n*L - K).normalized(); x = u1.cross(u2); x = x.normalized() if x.length > 1e-4 else po.cross(u1).normalized(); A0 = marco(d0, b0).inverted(); G1, G2 = marco(u1, x) @ A0, marco(u2, x) @ A0
                if m.get("d") is not None: dh = (r.cola[h] - r.cab[h]).normalized(); n0 = Vector((-.788 if s == "L" else .788, 0, -.616)); n0 = (n0 - dh*n0.dot(dh)).normalized(); d1 = Vector(m["d"]).normalized(); n1 = Vector(m["n"]); n1 = (n1 - d1*n1.dot(d1)).normalized(); G3 = marco(d1, d1.cross(n1)) @ marco(dh, dh.cross(n0)).inverted()
                else: G3 = G2
                Gt = G["UpperTorso"]; D[u], D[f], D[h] = Gt.inverted() @ G1, G1.inverted() @ G2, G2.inverted() @ G3
            return {**pose, "D": D, "manos": None}
        r.sin_manos = sin_manos
        def resolver(pose):
            pose = sin_manos(pose); q = base(pose); pos, G, Tr = r.ult; r.ult = (pos, {n: (g @ r.normal[n][1].inverted() if n in r.normal and not pose.get("exacta") else g) for n, g in G.items()}, Tr); return q
        r.resolver = resolver; return r


class Persona:
    cid = nombre = None
    alto, zonas = None, {}
    Cara = Cabeza
    tono, infeccion, ojos = "clara", 0., dict(tipo="normal", iris=(.24, .13, .07))
    pinta_cara = {}                            # cejas, labios, lunares, pecas, cicatrices, barba…
    peinado = PN.LowTaper()                    # de la biblioteca de peinados
    mano_L = mano_R = "suelta"
    garras = False
    mugre = 0.
    estilo = {}                                # cómo se mueve (movimientos.Estilo)
    anims = {"reposo": ("reposo", None), "caminar": ("caminar",), "trotar": ("trotar",), "correr": ("correr",)}      # nombre: (movimiento, gesto…); None = esa no
    calvo = False
    mandibula = False                          # True: lleva hueso en la quijada (mastica, muerde, grita)
    dedos_sueltos = ""                         # "R": cada dedo de esa mano lleva su hueso
    N_pelo = 1024

    HUESOS = HUESOS15
    def puño(self, l="R", caida=0., corre=(0, 0, 0)):
        """marco para poner algo en la mano: Z sale por el pulgar; caida 0 = atravesado, 1 = hacia los dedos"""
        return self.agarre[l] @ Matrix.Rotation((1 if l == "R" else -1)*caida*math.pi/2, 4, "X") @ Matrix.Translation(Vector(corre))
    def cuelga(self, l="R", corre=(0, 0, 0)):
        """marco para algo que cuelga del puño: el asa sigue al pulgar (Y) y el objeto baja hacia -Z"""
        A = np.array(self.agarre[l]); x, y, z, o = A[:3, 0], A[:3, 1], A[:3, 2], A[:3, 3]; R_ = np.column_stack([-x, z, y] if l == "R" else [x, z, -y]); return Matrix(np.vstack([np.column_stack([R_, o]), [0, 0, 0, 1]]).tolist()) @ Matrix.Translation(Vector(corre))
    def _mezcla(self, nombre):
        d = {}
        for k in reversed(type(self).__mro__):
            v = vars(k).get(nombre)
            if isinstance(v, dict): d = dict(v) if v.get("solo") else {**d, **v}
        d.pop("solo", None)
        return {k: v for k, v in d.items() if v is not None} if nombre == "anims" else d      # None = esa animación ya no aplica en esta versión
    # ---- lo que cada quien define
    def ropa(self): return []                  # de adentro hacia afuera; el calzado primero
    def objetos(self): return []               # piezas sueltas (armas, lentes, mochila…)
    def retoca(self, partes): return partes    # último cambio antes de pintar

    # ------------------------------------------------------------------ cuerpo
    def cuerpo(self):
        M = type("M", (self.Base,), dict(alto=self.alto or self.Base.alto, zonas=self._mezcla("zonas"), retoques=self._mezcla("retoques"))); self.man = m = M(); V, F, J, W, nom = m.completa(); n = {k: i for i, k in enumerate(nom)}; self.J = J; self.agarre, self.uñas = {}, []
        for l in "LR": V, self.agarre[l], u = posar_mano(V, n, l, getattr(self, "mano_" + l), J); self.uñas += u
        V, J, W = self.deforma(V, J, W, n); self.J = J; self.ctx = c = Contexto(V, F, J, W, nom); z = datos(m.sexo)["zonas"]; self.cab4 = np.repeat(np.array(z + z) == "cabeza", 4); self.n = n; return c
    def deforma(self, V, J, W, n): return V, J, W       # panza, jorobas, brazos largos…

    def cabeza(self):
        c = self.ctx; an = np.array([c.V[c.n[k]] for k in ("N10", "N11", "N12", "N13", "N14", "N15", "N14'", "N13'", "N12'", "N11'")]); al = c.V[:, 2].max(); fr = c.V[(np.abs(c.V[:, 0]) < .004) & (np.abs(c.V[:, 2] - (al - .09)) < .03)][:, 1].min(); K = self.Cara(); r = K.malla(al + getattr(self, "sube_cabeza", 0.), fr, an, (c.B, [list(map(int, f)) for f in c.BF])); r["k"] = K.k; r["genero"] = K.genero; r["cab"] = K; r["pelo_color"] = getattr(self, "color_cejas", None) or (tuple(np.array(self.peinado.color)*.42) if self.peinado else (.08, .06, .05)); self.K = r
        V = r["V"]; la = np.maximum(r["mask"]["labio_a"], r["mask"]["labio_b"]); r["boca"] = (V*la[:, None]).sum(0)/la.sum(); eL = r["ojos"]["l"][0]; r["centro_craneo"] = np.array([0, eL[1] + .078*K.k, eL[2] + .028*K.k])
        self.baja_cuello(r); V = r["V"]
        if self.peinado and not self.peinado.orejas and not self.calvo: q = (V - r["centro_craneo"])/K.k; lim = .072 if K.genero == "female" else .076; m = r["mask"]["pabellon"]*(np.abs(q[:, 0]) > lim); x = np.sign(q[:, 0])*(lim + (np.abs(q[:, 0]) - lim)*.25); V[:, 0] = np.where(m > .02, r["centro_craneo"][0] + K.k*(q[:, 0]*(1 - m) + x*m), V[:, 0])
        r["cr"] = CB.Craneo(V, tris(r["F"]), r["centro_craneo"], K.k, eL[2], r["mask"]["pabellon"]); r["peinado"] = None if self.calvo else self.peinado
        F = tris(r["F"]); d, i = c.arbol.query(V, k=4); w = 1/np.maximum(d, 1e-4)**2; w /= w.sum(1, keepdims=True); Wc = (c.BW[i]*w[..., None]).sum(1); a = s01(V[:, 2] - an[:, 2].mean(), .012, .070)[:, None]; H = np.zeros((1, 15)); H[0, 2] = 1; Wc = Wc*(1 - a) + H*a; p = dict(n="cabeza", V=V, F=F, P0=V, W=Wc/Wc.sum(1, keepdims=True), mat="piel", fina=r["genero"] == "female", cara=r, tono=self.tono, infeccion=self.infeccion, pinta=self._mezcla("pinta_cara"), esc=2.3, grupo="cuerpo", plano=False); L = [p]
        for l in "lr": L.append(self.ojo(l, r))
        if self.infeccion < .5: L += self.pestanas(r)
        if K._mezcla("gesto") and any("mouth-open" in g for g in K._mezcla("gesto")) or getattr(self, "dientes", False) or self.mandibula: L += self.dientes_(r)
        if self.mandibula: self.quijada(r, L)
        return L
    def baja_cuello(self, r, anillos=13, paso=.0065):
        """la piel del cuello sigue pegada al cuerpo hasta quedar debajo de la ropa: así la unión de cabeza y cuerpo nunca se ve"""
        c = self.ctx; V = r["V"]; F = tris(r["F"]); b = max(T.orillas(F), key=lambda l: -V[l][:, 2].mean() if len(l) > 20 else -9); b = np.asarray(b); A = BVHTree.FromPolygons([Vector(v) for v in c.B], [list(map(int, f)) for f in c.BF]); P = V[b].copy(); o = P.mean(0); n = len(b); VV, FF, k0 = [], [], len(V)
        for i in range(anillos):
            Q, N = np.zeros_like(P), np.zeros_like(P)
            for j in range(n): q, m, _, _ = A.find_nearest(Vector(P[j])); Q[j], N[j] = q, m
            rd = (P - o)*np.array([1, 1, 0]); rd /= np.linalg.norm(rd, axis=1, keepdims=True); d = rd*.6 + np.array([0, 0, -.85]); d -= N*(d*N).sum(1, keepdims=True); d /= np.maximum(np.linalg.norm(d, axis=1, keepdims=True), 1e-6); P = Q + d*paso
            for _ in range(2): P = P*.5 + (np.roll(P, 1, 0) + np.roll(P, -1, 0))*.25
            for j in range(n): q, m, _, _ = A.find_nearest(Vector(P[j])); P[j] = np.array(q) + np.array(m)*.0010
            VV.append(P.copy()); a0 = b if i == 0 else np.arange(n) + k0 + (i - 1)*n; a1 = np.arange(n) + k0 + i*n; j2 = (np.arange(n) + 1) % n; FF += [[int(a0[j]), int(a0[j2[j]]), int(a1[j2[j]]), int(a1[j])] for j in range(n)]
        X = np.vstack([V] + VV); f0 = np.array(FF[:n]); N0 = np.cross(X[f0[:, 1]] - X[f0[:, 0]], X[f0[:, 3]] - X[f0[:, 0]]); fu = X[f0[:, 0]] - o; fu[:, 2] = 0
        if ((N0*fu).sum(1) > 0).mean() < .5: FF = [f[::-1] for f in FF]
        m = len(X) - len(V); r["V"] = X; r["F"] = list(r["F"]) + FF; r["orig"] = np.concatenate([r["orig"], np.tile(r["orig"][b], anillos)]); r["w"] = np.concatenate([r["w"], np.ones(m)]); r["mask"] = {a: np.concatenate([q, np.zeros(m)]) for a, q in r["mask"].items()}; r["falda"] = (k0, n, anillos)
    def bajo_la_cabeza(self, q):
        """quita la piel del cuerpo que ya tapa la del cuello"""
        r = self.K; V = r["V"]; F = tris(r["F"]); k0, n, m = r["falda"]; A = BVHTree.FromPolygons([Vector(v) for v in V], F.tolist()); bo = cKDTree(V[k0 + (m - 1)*n:]); ta = np.zeros(len(q["V"]), bool); ce = np.nonzero(np.linalg.norm(q["V"] - V[k0:k0 + n].mean(0), axis=1) < .30)[0]
        for i in ce: d = A.find_nearest(Vector(q["V"][i]))[3]; ta[i] = d is not None and d < .0045
        ta[ce] &= bo.query(q["V"][ce])[0] > .009; f = ~ta[q["F"]].all(1); us = np.unique(q["F"][f]); inv = np.full(len(q["V"]), -1); inv[us] = np.arange(len(us)); nv = len(q["V"])
        for a, x in list(q.items()):
            if isinstance(x, np.ndarray) and len(x) == nv and a != "F": q[a] = x[us]
        q["F"] = inv[q["F"][f]]; return q
    def quijada(self, r, L):
        """hueso de la quijada: gira junto a la oreja; el peso de cada punto sale de la forma «boca abierta» de MakeHuman"""
        V, k = r["V"], r["k"]; O = V[r["mask"]["pabellon"] > .5]; eje = np.array([0, O[:, 1].min() - .004*k, O[:, 2].mean() - .008*k]); d = np.linalg.norm(mh.objetivo("expression/units/caucasian/mouth-open")[r["orig"]], axis=1); b = np.hypot(V[:, 1] - eje[1], V[:, 2] - eje[2]); m = np.argsort(np.linalg.norm(V - r["menton"], axis=1))[:24]; g = np.median((d/b)[m]); w = np.clip(d/(np.maximum(b, .02*k)*g), 0, 1)*s01(eje[1] + .012*k - V[:, 1], 0, .03*k); self.eje_q = (eje, np.asarray(r["menton"], float))
        for p in L:
            if p["n"] == "cabeza":
                A_ = T.vecinos(p["F"], len(V)); g_ = np.maximum(np.asarray(A_.sum(1)).ravel(), 1)
                for _ in range(2): w = .5*w + .5*np.asarray(A_ @ w).ravel()/g_
                p["wx_Mandibula"] = w
            elif p["n"] in ("d_abajo", "lengua"): p["wx_Mandibula"] = np.ones(len(p["V"]))
    def boca_en(self, nombre, t): return 0.    # cuánto se abre la quijada (grados) en cada momento de cada animación

    def ojo(self, l, r):
        """globo del ojo: solo el pedazo que se ve, con la córnea abultada"""
        ce, ra = r["ojos"][l]; gx, gy = self.Cara.mirada; g = _u((math.sin(math.radians(gx)), -1, math.sin(math.radians(gy)))); x = _u(np.cross((0, 0, 1.), g)); y = np.cross(g, x); th = np.radians([0, 7, 13, 19, 25, 29, 34, 42, 52, 64, 78]); nf = 22; V, F, U = [ce + g*ra*1.045], [], [(0, 0, 1.)]
        for t in th[1:]:
            for k in range(nf): a = 2*np.pi*k/nf; q = np.array([math.sin(t)*math.cos(a), math.sin(t)*math.sin(a), math.cos(t)]); V.append(ce + (x*q[0] + y*q[1] + g*q[2])*ra*(.985 + .06*math.exp(-(t/.36)**4))); U.append(q)
        for k in range(nf): F.append((0, 1 + k, 1 + (k + 1) % nf))
        for i in range(len(th) - 2):
            for k in range(nf): a, b = 1 + i*nf + k, 1 + i*nf + (k + 1) % nf; F += [(a, a + nf, b + nf), (a, b + nf, b)]
        V, F = np.array(V), np.array(F); n = T.normales(V, F); F = F if (n[0] @ g) > 0 else F[:, ::-1]; W = np.zeros((len(V), 15)); W[:, 2] = 1; return dict(dict(n="ojo_" + l, V=V, F=F, P0=V, loc=np.array(U), W=W, mat="ojo", esc=4., grupo="cuerpo", plano=False), **self._mezcla("ojos"))

    def pestanas(self, r):
        """pestañas macizas: piquitos curvos que salen del filo del párpado de arriba (sin transparencias)"""
        fem = r["genero"] == "female"; VV, FF, n0 = [], [], 0; k = r["k"]
        for l in "lr":
            ce, ra = r["ojos"][l]; V = r["V"]; s = 1 if ce[0] > 0 else -1; A = BVHTree.FromPolygons([Vector(v) for v in V], tris(r["F"]).tolist()); en, ex = (np.degrees(np.arctan2(s*r["ptos"][q][0] - abs(ce[0]), ce[1] - r["ptos"][q][1])) for q in ("ojo_d", "ojo_f")) if s > 0 else (np.degrees(np.arctan2(r["ptos"][q][0] - abs(ce[0]), ce[1] - r["ptos"][q][1])) for q in ("ojo_d", "ojo_f")); th = np.radians(np.linspace(en + 5, ex - 1, 41 if fem else 27))*s; P = []
            for t in th:                                                 # el filo: lo primero de piel que se encuentra bajando desde arriba, pegado al globo
                d = np.array([math.sin(t), -math.cos(t), 0]); q, libre = None, False      # se baja desde arriba hasta donde se acaba la piel: ese es el filo del párpado de arriba
                for e in np.radians(np.linspace(58, -30, 111)):
                    u = d*math.cos(e) + np.array([0, 0, math.sin(e)]); h = A.ray_cast(Vector(ce), Vector(u), ra*1.6)
                    if h[0] is None: libre = q is not None; break
                    q = np.array(h[0])
                P.append(q if libre else None)
            esq = [r["ptos"][n_]*np.array([s, 1, 1]) for n_ in ("ojo_d", "ojo_f")]; va = [i for i, x in enumerate(P) if x is not None]; i0, i1 = va[0], va[-1]; P = [P[i] if P[i] is not None else esq[0] + (P[i0] - esq[0])*(i/max(i0, 1)) if i < i0 else P[i] if P[i] is not None else P[i1] + (esq[1] - P[i1])*((i - i1)/max(len(P) - 1 - i1, 1)) if i > i1 else P[i] if P[i] is not None else P[i1] for i in range(len(P))]
            P = np.array(P)
            for _ in range(3): P[1:-1] = P[:-2]*.25 + P[1:-1]*.5 + P[2:]*.25
            n = len(P); f = np.linspace(0, 1, n); T_ = np.gradient(P, axis=0)*s; T_ /= np.linalg.norm(T_, axis=1, keepdims=True); o = P - ce; o /= np.linalg.norm(o, axis=1, keepdims=True); up = np.array([0, 0, 1.])      # f: 0 = lagrimal, 1 = afuera
            g = ((.0004 + .0010*s01(f, 0, .75)*(1 - .85*s01(f, .86, 1.))) if fem else (.0003 + .0003*f*(1 - s01(f, .85, 1.))))[:, None]*k; b0, b1, b2 = P + o*.0002*k - up*g*.25, P + o*.0010*k + up*g*.35, P + o*.0005*k + up*g*1.25; i = np.arange(n - 1); VV.append(np.vstack([b0, b1, b2])); FF.append(np.vstack([np.stack([a + i, a + i + 1, b + i + 1], 1) for a, b in ((0, n), (n, 2*n))] + [np.stack([a + i, b + i + 1, b + i], 1) for a, b in ((0, n), (n, 2*n))]) + n0); n0 += 3*n      # línea que se engrosa hacia afuera
            for j in range(3, n - 5):
                x = f[j]; lg = (.0062 if fem else .0026)*k*(.42 + .72*s01(x, 0, .68) - .45*s01(x, .80, .95))*(1, .80, .92, .74)[j % 4]; a = T_[j]*(.00034 if fem else .00030)*k; ab = T_[j]*(x - .38)*.80; ab = ab + up*max(0, x - .7)*.9; d1 = o[j]*.95 - up*.06 + ab*.45; d2 = o[j]*.62 + up*.62 + ab*.95; d3 = o[j]*.25 + up*.95 + ab; q = P[j] + o[j]*.0006*k; u1, u2, u3 = (d/np.linalg.norm(d) for d in (d1, d2, d3)); p1 = q + u1*lg*.40; p2 = p1 + u2*lg*.34; p3 = p2 + u3*lg*.26; VV.append(np.array([q - a, q + a, p1 - a*.85, p1 + a*.85, p2 - a*.5, p2 + a*.5, p3])); FF.append(np.array([[0, 1, 3], [0, 3, 2], [2, 3, 5], [2, 5, 4], [4, 5, 6]]) + n0); n0 += 7
        V, F = np.vstack(VV), np.vstack(FF); W = np.zeros((len(V), 15)); W[:, 2] = 1; return [dict(n="pestanas", V=V, F=F, P0=V, W=W, mat="liso", color=(.075, .055, .048), aspero=.75, esc=1., grupo="cuerpo", plano=False, entera=True, doble=True)]
    def dientes_(self, r):
        out = []; k = r["k"]
        for n, l in (("upper-teeth", "d_arriba"), ("lower-teeth", "d_abajo"), ("tongue", "lengua")): V, F = r["dientes"][n]; F = tris(F); W = np.zeros((len(V), 15)); W[:, 2] = 1; fr = V[V[:, 1] < V[:, 1].min() + .01*k]; out.append(dict(n=l, V=V, F=F, P0=V, W=W, mat="boca", z=float(fr[:, 2].min() if "arriba" in l else fr[:, 2].max()), largo=.0085*k, esc=2., grupo="cuerpo", plano=False, podrido=1. if self.infeccion > .3 else 0.))
        return out

    mordidas_en = ()                           # ((lugar, lado, radio en m), …): "cuello", "antebrazo", "hombro", "mejilla", "pantorrilla"
    guante = None                              # dict(color, desde (1 = codo, 2 = muñeca), roto 0..1)
    calcetin = dict(color=(.87, .87, .85), alto=.26)      # pintado en la piel: se asoma al doblar la rodilla; None = sin calcetín
    def marcas(self, pieles, seguro=False):
        """mordidas (se buscan sobre la piel con un rayo) y guantes pintados"""
        J = self.J; tel = [q for q in pieles if q["mat"] == "piel"]; k = np.cumsum([0] + [len(q["V"]) for q in tel]); A = BVHTree.FromPolygons([Vector(v) for v in np.vstack([q["V"] for q in tel])], np.vstack([q["F"] + a for q, a in zip(tel, k)]).tolist()); L = []
        for lugar, s, r in self.mordidas_en:
            l = "L" if s > 0 else "R"; e = lambda a, b, t: J[a + "_" + l]*(1 - t) + J[b + "_" + l]*t
            o, d = {"cuello": lambda: (np.array([0, self.ctx.cc[1], self.ctx.cc[2] + .030]), (s*.86, -.42, .10)), "hombro": lambda: (e("hombro", "codo", .12), (s*.5, -.65, .5)), "antebrazo": lambda: (e("codo", "muneca", .45), (s*.55, -.75, .25)), "pantorrilla": lambda: (e("rod", "tob", .4), (s*.8, .5, 0)), "mejilla": lambda: (np.array([0, self.K["ptos"]["pomulo"][1] + .05, self.K["ptos"]["cachete"][2]]), (s*.72, -.62, 0))}[lugar]()
            d = np.asarray(d, float)/np.linalg.norm(d); h = A.ray_cast(Vector(o + d*.30), Vector(-d), .30)
            if h[0] is None and not seguro: continue
            h = h if h[0] is not None else (o + d*.05, d)          # la herida quedó debajo de la ropa: basta saber por dónde anda
            n = np.array(h[1]); n = n if n @ d > 0 else -n; u = np.array([0, 0, 1.]) - n*n[2]; u /= max(np.linalg.norm(u), 1e-6); L.append(dict(p=np.array(h[0]), n=n, u=u, r=r))
        for q in tel:
            if L: q["mordidas"] = L
            if self.calcetin and q["n"] == "piel": q["calcetin"] = self.calcetin
            if self.guante and q["n"] == "piel": z = self.ctx.zona(q["V"]); q["guante"] = self.guante; q["tb"] = np.where(np.isin(z, (1, 2, 6)), self.ctx.tb(q["V"]), 0.)
        self.heridas = L
    def piel_cuerpo(self):
        c = self.ctx; F = tris([f for f, q in zip(c.BF, self.cab4) if not q]); V, F, W = T.compacta(c.B, F, c.BW); q = dict(n="piel", V=V, F=F, P0=V, W=W, mat="piel", fina=self.Cara.genero == "female", tono=self.tono, infeccion=self.infeccion, dedos_=self.uñas, garras=self.garras, mano=W[:, [HUESOS15.index("LeftHand"), HUESOS15.index("RightHand")]].sum(1), esc=1.35, grupo="cuerpo", plano=False)
        for l in self.dedos_sueltos:
            ma = W[:, HUESOS15.index(("Left" if l == "L" else "Right") + "Hand")] > .5; D, S = [], []
            for h, a, b in self.ejes_dedos(l): u = b - a; t = (V - a) @ u/(u @ u); D.append(np.linalg.norm(V - a - np.clip(t, 0, 1.1)[:, None]*u, axis=1)); S.append(s01(t, -.02, .20))
            j = np.argmin(D, 0)
            for i, (h, _, _) in enumerate(self.ejes_dedos(l)): q["wx_" + h] = np.where(ma & (j == i), S[i], 0.)
        return q
    def ejes_dedos(self, l):
        """(hueso, nudillo, punta) de índice a meñique y pulgar"""
        u = self.uñas[:5] if l == "L" else self.uñas[5:]; X = "Left" if l == "L" else "Right"; return [(f"{X}Dedo{i}", np.array(d["nud"][-1]) - np.array(d["n"])*d["a"]*1.2, np.array(d["p"])) for i, d in enumerate([*u[1:], u[0]])]

    def vello(self): return []                 # barba, bigote: [PN.Bigote(self.boca_z), …]
    @property
    def boca_z(self): r = self.K; return float((r["boca"][2] - r["ojos"]["l"][0][2])/r["k"])
    def pelo_(self):
        """cabello de mechones grandes (una pieza por peinado) apoyado sobre la cabeza y la ropa"""
        import hashlib, inspect, pickle
        r = self.K; c = self.ctx; k = r["k"]; ps = ([self.peinado] if self.peinado else []) + self.vello()
        if not ps: return None
        cu = [f for f, q in zip(c.BF, self.cab4) if not q]; BF = tris(cu); BF = BF[c.B[BF][:, :, 2].mean(1) > r["ojos"]["l"][0][2] - .55*k]; ex = [(c.B, BF)]
        for d in c.capas:
            if d["n"] in ("cordon", "herrete", "agujeta") or d["mat"] in ("suela",): continue
            z = d["V"][d["F"]][:, :, 2].mean(1); f = d["F"][z > r["ojos"]["l"][0][2] - .55*k]
            if len(f) > 20: ex.append((d["V"], f))
        L = []
        for p in ps:
            h = hashlib.sha1(repr((type(p).__name__, sorted((a, b) for a, b in vars(p).items() if a not in ("color", "punta", "brillo", "contraste", "canas")))).encode()); h.update(np.round(r["V"], 4).tobytes()); [h.update(np.round(a, 4).tobytes()) for a, _ in ex]; [h.update(inspect.getsource(m).encode()) for m in (CB, ME, MA, PN)]; ruta = f"{MEMORIA}/pelo_{h.hexdigest()}.pkl"; cr = CB.Craneo(r["V"], tris(r["F"]), r["centro_craneo"], k, r["ojos"]["l"][0][2], r["mask"]["pabellon"], ex if p.con_ropa else ex[:1], con_orejas=p.orejas); cr.piso = getattr(p, "piso", .085)
            if os.path.exists(ruta): d = pickle.load(open(ruta, "rb"))
            else: d = ME.arma(p, cr); pickle.dump(d, open(ruta, "wb"))
            V, F = d["V"], d["F"]; zc = c.cc[2]; ab = s01(zc + .035 - V[:, 2], 0, .16)*s01(np.linalg.norm(V[:, :2] - c.cc[:2], axis=1), .03, .07); W = np.zeros((len(V), 15)); W[:, 1] = ab*.8; W[:, 2] = 1 - ab*.8; L.append(dict(n="cabello", V=V, F=F, P0=V, W=W, N=T.normales(V, F), mat=f"cabello{len(L)}", plano=False, esc=1., datos=d, peinado=p, pintor=ME.Pintor(d, p, cr), sucio=self.mugre, sangre=self.sangre_pelo))
        return L
    sangre_pelo = ()
    def liga(self):
        """la liga de la coleta"""
        p = self.peinado
        if not p or not getattr(p, "liga", None): return []
        import solidos as SO
        r = self.K; k = r["k"]; d = _u(p.sale); o = r["centro_craneo"] + k*(np.array(p.nudo) + np.array([0, .004, .001]) + d*.003); V, F = SO.aro(.0140*k, .0050*k, 26, 8); M = Vector((0, 0, 1)).rotation_difference(Vector(d)).to_matrix(); V = V @ np.array(M).T + o; W = np.zeros((len(V), 15)); W[:, 2] = 1; return [dict(n="liga", V=V, F=F, P0=V, W=W, mat="cordon", color=p.liga, grupo="cuerpo", plano=False, esc=1., entera=True)]

    # ------------------------------------------------------------------ todo junto
    def partes(self):
        t0 = time.time(); c = self.cuerpo(); L = []; self.vestido = []
        for q in self.ropa():
            D = self.de_cache(q, c); c.capas += [d for d in D if not any(d is x for x in c.capas)]
            for d in D: d.setdefault("color", getattr(q, "color", None)); d.setdefault("ctx", c); d["prenda"] = d.get("prenda") or q; d["grupo"] = getattr(q, "grupo", None) or ("abajo" if 3 in getattr(q, "zonas", (3,)) else "ropa"); d["sucio"] = max(d.get("sucio", 0), self.mugre); d["sangre"] = list(d.get("sangre", ())) + list(getattr(q, "sangre", ())); L.append(d)
            self.vestido = L
        self.mete_interiores(L); print(f"  {self.cid}: ropa {time.time() - t0:.0f} s", flush=True); L = self.sin_agujetas_tapadas(L); L = [self.piel_cuerpo()] + self.cabeza() + L; L[0] = self.bajo_la_cabeza(L[0]); self.marcas(L[:2]); ob = []
        for o in self.objetos(): ob += o if isinstance(o, list) else [o]
        for o in ob: o.setdefault("grupo", "objetos"); o["sucio"] = max(o.get("sucio", 0), self.mugre*.6)
        self.hunde(L, ob); CA.acompasa(self, L)
        self.pelo_malla = self.pelo_(); L += self.liga(); L = self.quita_tapado(L, ob); L = self.retoca(L + ob)
        for p in L:
            p["N"] = T.normales(p["V"], p["F"])
            if p.get("transparente"): p["grupo"] = "vidrio"
        return L

    def de_cache(self, q, c):
        """la caída de la tela tarda: si la prenda, el cuerpo y lo que trae debajo no cambiaron, se usa la que ya cayó"""
        import hashlib, inspect, pickle, calzado, prendas
        k = {a: v for t in reversed(type(q).__mro__) for a, v in vars(t).items() if isinstance(v, (int, float, str, bool, tuple, dict, type(None))) and not a.startswith("__")}; k.update(vars(q)); fuera = ("color", "color_suela", "color_agujeta", "franja", "sucio", "estampado", "sangre", "gastado", "vaquero", "hilo", "bordes", "mat", "resorte_color"); k = {a: v for a, v in k.items() if a not in fuera}; h = hashlib.sha1(repr((type(q).__name__, sorted(k.items(), key=lambda x: x[0]))).encode()); h.update(np.round(c.B, 4).tobytes()); [h.update(np.round(p["V"], 4).tobytes()) for p in c.capas if p.get("estorba", True)]; h.update(inspect.getsource(calzado if isinstance(q, calzado.Calzado) else prendas).split("# ------------------------------------------------------------------ pintar")[0].encode()); r = f"{MEMORIA}/{h.hexdigest()}.pkl"
        if os.path.exists(r):
            D, at = pickle.load(open(r, "rb")); q.__dict__.update(at); D = [dict(d, ctx=c, prenda=q) for d in D]
        if not os.path.exists(r) or self.pellizcada(q, D):
            D = q.construir(c); D = D if isinstance(D, list) else [D]; pickle.dump(([{a: v for a, v in d.items() if a not in ("ctx", "prenda")} for d in D], dict({a: getattr(q, a) for a in ("bordes", "faldon", "L_pie") if hasattr(q, a)}, tendida=True)), open(r, "wb"))
        for d in D:
            if isinstance(q, calzado.Calzado): d["mat"] = q.mat_suela if d["n"] == "suela" else "agujeta" if d["n"] == "agujeta" else q.mat; d["color"] = q.color_suela if d["n"] == "suela" else q.color_agujeta if d["n"] == "agujeta" else q.color; d["franja"] = q.franja; d["sucio"] = q.sucio
            elif d["mat"] not in ("cordon", "metal", "plastico", "liso"): d["mat"] = q.mat
        return D

    def pellizcada(self, q, D):
        """¿la prenda guardada trae un punto atorado? (antes de que tela.desengancha existiera)"""
        import calzado
        if isinstance(q, calzado.Calzado) or not getattr(q, "cuadros", 0) or getattr(q, "tendida", False): return False
        d = D[0]; f = d["F"][(d["orilla"][d["F"]] == 0).all(1)]; e, r = T.estirones(d["P0"], d["V"], f); m = r > 3.; print(f"  {self.cid}: {type(q).__name__} con {int(m.sum())} hilos atorados, se vuelve a tender", flush=True) if 0 < m.sum() < .02*len(r) else None; return 0 < m.sum() < .02*len(r)

    def mete_interiores(self, L):
        """lo de adentro nunca asoma a través de lo de afuera (en el cuello y las bastillas sí se deja ver)"""
        no = ("cordon", "herrete", "bolsa", "agujeta", "capucha", "vivo", "cuello", "solapa", "boton", "suela")
        for i, p in enumerate(L):
            if p["n"] in no or p.get("prenda") is None: continue
            it = getattr(p["prenda"], "interior", False)
            for q in L[i + 1:]:
                if q["n"] in no or q["n"] == "zapato" or q.get("prenda") is p["prenda"] or "orilla" not in q or getattr(q["prenda"], "interior", False): continue
                A = BVHTree.FromPolygons([Vector(v) for v in q["V"]], q["F"][(q["orilla"][q["F"]] == 0).all(1)].tolist()); V = p["V"]; b = cKDTree(q["V"][q["orilla"] == 1]) if (q["orilla"] == 1).any() else None; lo, hi = q["V"].min(0) - .01, q["V"].max(0) + .01
                for k in np.nonzero(((V > lo) & (V < hi)).all(1))[0]:
                    v = Vector(V[k]); c, n, _, d = A.find_nearest(v, .03)
                    if c is None or (b is not None and b.query(np.array(c))[0] < (.010 if it else .006)): continue
                    if (-.0035 if it else -.0015) < (v - c).dot(n) < .012: V[k] = np.array(c - n*(.0035 if it else .0020))

    def hunde(self, L, ob):
        """la ropa cede debajo de lo que lleva encima (bolsa, correas, chaleco, armadura) para que no asome"""
        for p in [x for x in L if x["n"] == "bolsa"] + [x for x in ob if x.get("aplasta")]:
            A = BVHTree.FromPolygons([Vector(v) for v in p["V"]], p["F"].tolist()); uv = p.get("uv", p.get("loc")); bo = cKDTree(p["V"][(np.minimum(uv, 1 - uv).min(1) < 1e-6)]) if uv is not None and uv.shape[1] == 2 else None; lo, hi = p["V"].min(0) - .02, p["V"].max(0) + .02; g = p.get("aplasta") if isinstance(p.get("aplasta"), float) else .006
            co = .020 if p["n"].startswith(("correa", "cinta")) else .030
            for q in L:
                if q is p or q["n"] in ("zapato", "suela", "agujeta", "cordon", "herrete", "bolsa", "capucha", "vivo") or q["mat"] == "ojo" or q["n"] == "cabeza" or q["n"].startswith(("pesta", "d_", "lengua")): continue
                mov = []; g0 = g; g = g0 + (.003 if q["n"] == "piel" or getattr(q.get("prenda"), "interior", False) else 0.)      # lo de más adentro cede más
                for k in np.nonzero(((q["V"] > lo) & (q["V"] < hi)).all(1))[0]:
                    v = Vector(q["V"][k]); c, n, i, d = A.find_nearest(v, .028)
                    if c is None or (bo is not None and bo.query(np.array(c))[0] < max(.007, g*1.08)): continue
                    s = (v - c).dot(n)
                    if -g < s and abs(s) > .55*d and not (s > .002 and (s > co or s < .86*d)): q["V"][k] = np.array(c - n*g); mov.append(k)      # lo que queda al lado de una correa o una placa (el cuello, el hombro) no se jala
                g = g0
                if mov and "orilla" in q:                                      # sin ojales: lo de alrededor se empareja
                    S = T.vecinos(q["F"], len(q["V"])); g_ = np.maximum(np.asarray(S.sum(1)).ravel(), 1)[:, None]; m = np.zeros(len(q["V"])); m[mov] = 1; ce = m > 0
                    for _ in range(4): m = np.maximum(m, np.asarray(S @ m).ravel()/g_[:, 0]*1.0)
                    w = np.clip(m*2.5, 0, 1)*(~ce)*(q["orilla"] == 0)
                    for _ in range(5): q["V"] = q["V"] + (np.asarray(S @ q["V"])/g_ - q["V"])*(.55*w)[:, None]

    def sin_agujetas_tapadas(self, L):
        pa = [p for p in L if p.get("prenda") is not None and 3 in getattr(p["prenda"], "zonas", ()) and p["n"] != "agujeta"]
        if not pa: return L
        A = BVHTree.FromPolygons([Vector(v) for v in pa[0]["V"]], pa[0]["F"].tolist()); out = []
        for p in L:
            if p["n"] == "agujeta":
                m = 0
                for v in p["V"][::5]: q, n, _, d = A.find_nearest(Vector(v)); m += (Vector(v) - q).dot(n) < .004 and d < .05
                if m > .25*len(p["V"][::5]): continue
            out.append(p)
        return out

    def quita_tapado(self, L, ob=(), rayos=80, anillos=2):
        """lo que nunca se ve (piel debajo de la ropa, camiseta debajo de la sudadera) no se exporta"""
        L = [p for p in L if len(p["F"])]; i = np.arange(rayos) + .5; ph = np.arccos(1 - i/rayos*.98); th = np.pi*(1 + 5**.5)*i; D = np.stack([np.cos(th)*np.sin(ph), np.sin(th)*np.sin(ph), np.cos(ph)], 1); out = []
        def tapa(p):
            """todo lo que puede tapar a p (sin contarla a ella: un doblez no se quita solo porque otro doblez lo tape)"""
            tel = [q for q in L if q is not p and not q.get("transparente") and q["n"] not in ("agujeta", "cordon", "herrete", "boton") and not (p["n"] == "piel" and q["n"] == "cabeza")]; k = np.cumsum([0] + [len(q["V"]) for q in tel]); return BVHTree.FromPolygons([Vector(v) for v in np.vstack([q["V"] for q in tel])], np.vstack([q["F"] + a for q, a in zip(tel, k)]).tolist()), np.concatenate([lim_(q)[q["F"][:, 0]] for q in tel])
        gr = np.array([0 if "Torso" in h or h == "Head" else 1 + ("Right" in h) + 2*("Leg" in h or "Foot" in h) for h in HUESOS15])      # tronco, brazos y piernas: lo que tapa un brazo pegado al cuerpo no cuenta, porque al moverse se destapa
        def lim_(q): return gr[q["W"].argmax(1)] if q.get("W") is not None and np.ndim(q["W"]) == 2 and q["W"].shape[1] >= 15 else np.zeros(len(q["V"]), int)
        for p in L:
            if p["n"].startswith(("ojo", "d_", "lengua")) or p.get("entera") or p.get("doble") or len(p["F"]) < 260: out.append(p); continue
            (A, gA), gp = tapa(p), lim_(p); N = T.normales(p["V"], p["F"]); ve = np.zeros(len(p["V"]), bool); lim = .045*D[:, 2].sum()
            for j, (v, n) in enumerate(zip(p["V"], N)):          # cuánto cielo ve cada punto (los rayos rasantes casi no cuentan: así lo hondo de una manga o de la pierna del pantalón se quita)
                z = Vector(n); x = z.orthogonal().normalized(); y = z.cross(x); o = Vector(v) + z*.0016; k = 0.
                for a, b, c in D:
                    t_ = A.ray_cast(o, x*a + y*b + z*c, 1.2)
                    if t_[0] is None or (gA[t_[2]] != gp[j] and t_[3] > .012):
                        k += c
                        if k > lim: ve[j] = True; break
            S = T.vecinos(p["F"], len(p["V"]))
            for _ in range(anillos if p["mat"] == "piel" else anillos + 1): ve = ve | (np.asarray(S @ ve.astype(float)).ravel() > 0)
            if p.get("honda") is not None: ve &= ~p["honda"]
            f = p["F"][ve[p["F"]].any(1)]
            if not len(f): continue
            us = np.unique(f); inv = np.full(len(p["V"]), -1); inv[us] = np.arange(len(us)); q = dict(p); nv = len(p["V"]); q["F"] = inv[f]
            for kk, x in p.items():
                if isinstance(x, np.ndarray) and x.ndim and len(x) == nv and kk != "F": q[kk] = x[us]
            if "cara" in p: q["cara"] = dict(p["cara"], mask={a: b[us] for a, b in p["cara"]["mask"].items()}, **{a: p["cara"][a][us] for a in ("sombra_pelo", "rapado") if p["cara"].get(a) is not None})
            out.append(q)
        return out

    # ------------------------------------------------------------------ texturas
    N_tex = 2048
    def pintar(self, L, carpeta):
        t0 = time.time(); os.makedirs(carpeta, exist_ok=True); z = Lienzo(L, self.N_tex); z.tapan = [(p["V"], p["F"]) for p in (self.pelo_malla or []) if not isinstance(p["peinado"], PN.Facial)]; z.sombras(); self.junta_cuello(L, z); print(f"  sombras {time.time() - t0:.0f} s", flush=True); z.pinta(PINTORES); self.info_tex = z.guarda(f"{carpeta}/{self.cid}"); self.lienzo = z; import cv2
        if self.pelo_malla:
            z2 = LienzoPelo(self.pelo_malla, None, self.N_pelo); z2.muestras = 6; ex = [q for q in L if q["n"] not in ("pestañas",)]; z2.tapan = [(q["V"], q["F"]) for q in ex]; z2.sombras(dist=(.030, .007), N=min(1024, self.N_pelo)); z2.pinta({p["mat"]: p["pintor"] for p in self.pelo_malla}); z2.guarda(f"{carpeta}/{self.cid}_pelo")
        print(f"  pintura {time.time() - t0:.0f} s", flush=True); self.carpeta = carpeta

    def junta_cuello(self, L, z):
        """la sombra pasa pareja de la cabeza al cuerpo: en la unión, la piel del cuello toma la que trae la orilla de la cabeza"""
        n = {p["n"]: k for k, p in enumerate(L)}
        if "cabeza" not in n or "piel" not in n: return
        q = self.K; k0 = q["falda"][0]; m, g = z.de(n["cabeza"]); X = g(L[n["cabeza"]]["V"]); e = s01(q["menton"][2] - .004 - X[:, 2], 0, .03)[:, None]; z.ao[m] = z.ao[m]*(1 - e) + e*(.42 + .58*z.ao[m])      # dentro del cuello de la ropa no se hace negro
        p = L[n["cabeza"]]; V = p["V"]; b = max(T.orillas(p["F"]), key=lambda l: -V[l][:, 2].mean() if len(l) > 20 else -9); t = cKDTree(V[b]); m, g = z.de(n["cabeza"]); P = g(V); d, _ = t.query(P, workers=2); e = (d > .004) & (d < .014); A = cKDTree(P[e]); a0 = z.ao[m][e]; m2, g2 = z.de(n["piel"]); Q = g2(L[n["piel"]]["V"]); d2, _ = t.query(Q, workers=2); c = d2 < .05; _, i = A.query(Q[c], k=24, workers=2); w = (1 - s01(d2[c], .006, .046))[:, None]; q = z.ao[m2]; q[c] = q[c]*(1 - w) + a0[i].mean(1)*w; z.ao[m2] = q

    # ------------------------------------------------------------------ Blender
    def material(self, nombre, pelo=False):
        r = f"{self.carpeta}/{self.cid}"; m = bpy.data.materials.new(nombre); m.use_nodes = True; nt = m.node_tree; b = nt.nodes["Principled BSDF"]
        def tex(s, dato=False): t = nt.nodes.new("ShaderNodeTexImage"); t.image = bpy.data.images.load(f"{r}_{s}.png"); t.image.name = f"{os.path.basename(r)}_{s}"; t.image.colorspace_settings.name = "Non-Color" if dato else "sRGB"; return t
        if pelo: r += "_pelo"
        nt.links.new(tex("color").outputs[0], b.inputs["Base Color"]); o = tex("orm", True); s = nt.nodes.new("ShaderNodeSeparateColor"); nt.links.new(o.outputs[0], s.inputs[0]); nt.links.new(s.outputs[1], b.inputs["Roughness"]); nt.links.new(s.outputs[2], b.inputs["Metallic"]); n = tex("normal", True); nm = nt.nodes.new("ShaderNodeNormalMap"); nt.links.new(n.outputs[0], nm.inputs["Color"]); nt.links.new(nm.outputs[0], b.inputs["Normal"])
        if self.info_tex["luz"] and not pelo: e = tex("luz"); nt.links.new(e.outputs[0], b.inputs["Emission Color"]); b.inputs["Emission Strength"].default_value = getattr(self, "fuerza_luz", 2.)
        g = bpy.data.node_groups.get("glTF Material Output") or bpy.data.node_groups.new("glTF Material Output", "ShaderNodeTree")
        if not g.interface.items_tree: g.interface.new_socket("Occlusion", in_out="INPUT", socket_type="NodeSocketFloat")
        q = nt.nodes.new("ShaderNodeGroup"); q.node_tree = g; nt.links.new(s.outputs[0], q.inputs[0]); return m

    def objeto(self, nombre, L, mat, arm):
        V = np.vstack([p["V"] for p in L]); k = np.cumsum([0] + [len(p["V"]) for p in L]); F = np.vstack([p["F"] + a for p, a in zip(L, k)]); U = np.vstack([p["uvc"].reshape(-1, 2) for p in L]); me = bpy.data.meshes.new(nombre); me.from_pydata(V.tolist(), [], F.tolist()); me.uv_layers.new(name="UVMap").data.foreach_set("uv", U.astype(np.float32).ravel()); me.polygons.foreach_set("use_smooth", [True]*len(F)); me.materials.append(mat); o = bpy.data.objects.new(nombre, me); bpy.context.scene.collection.objects.link(o); G = {}
        for p, a in zip(L, k):
            if p.get("hueso"): G.setdefault(p["hueso"], []).append((np.arange(len(p["V"])) + a, np.ones(len(p["V"])))); continue
            X = {q[3:]: p[q] for q in p if q.startswith("wx_")}; resto = 1 - np.clip(sum(X.values()), 0, 1) if X else 1.
            for n, w in X.items():
                i = np.nonzero(w > 1e-3)[0]
                if len(i): G.setdefault(n, []).append((i + a, w[i]))
            for h, n in enumerate(p.get("huesos", HUESOS15)):
                w = p["W"][:, h]*resto; i = np.nonzero(w > 1e-3)[0]
                if len(i): G.setdefault(n, []).append((i + a, w[i]))
        for h, X in G.items():
            g = o.vertex_groups.new(name=h)
            for I, w in X:
                r = np.round(w, 3)
                for x in np.unique(r): g.add(I[r == x].tolist(), float(x), "REPLACE")
        if len(L) == 1 and "normales" in L[0]: me.normals_split_custom_set_from_vertices(L[0]["normales"].astype(np.float32))
        o.parent = arm; md = o.modifiers.new("Esqueleto", "ARMATURE"); md.object = arm; return o

    def huesos_extra(self):                    # (nombre, padre, punto, punto2)
        L = [("Mandibula", "Head", *self.eje_q)] if self.mandibula else []; return L + [(h, "LeftHand" if h[0] == "L" else "RightHand", a, b) for l in self.dedos_sueltos for h, a, b in self.ejes_dedos(l)]
    def planea_fx(self):
        import fx, types
        self._efectos_fx, h = fx.plan(types.SimpleNamespace(cid=self.cid, anims=self._mezcla("anims"), estilo=self._mezcla("estilo"))); return h
    def mallas_fx(self):
        out = []
        for ef in self._efectos_fx.values():
            for e in ef:
                for h, z in e.mallas(self.rig.cab[e.huesos[0]]):
                    o = z.objeto(); g = o.vertex_groups.new(name=h); g.add(list(range(len(o.data.vertices))), 1., "REPLACE"); o.parent = self.arm; m = o.modifiers.new("Esqueleto", "ARMATURE"); m.object = self.arm; out.append(o)
        return out
    def ensamblar(self, carpeta=None, limpio=True):
        """todo hasta tener los objetos en Blender (sin animar)"""
        carpeta = carpeta or f"{SALIDA}/tex"; bpy.ops.wm.read_factory_settings(use_empty=True); L = self.partes(); self.pintar(L, carpeta); bpy.ops.wm.read_factory_settings(use_empty=True); bpy.context.scene.render.fps = 30; ex = [(n, p, Vector(a), Vector(b)) for n, p, a, b in self.huesos_extra()] + self.planea_fx(); self.arm = arm = armar_esqueleto({k: Vector(v) for k, v in self.J.items()}, extra=ex); arm.name = "Esqueleto"; mat = self.material(self.cid); G = {}
        for p in L: G.setdefault(p["grupo"], []).append(p)
        self.obs = []
        for g, X in G.items():
            tope, lote, n = 19500, [], 0; lotes = []
            for p in X:
                if n + len(p["F"]) > tope and lote: lotes.append(lote); lote, n = [], 0
                lote.append(p); n += len(p["F"])
            lotes.append(lote)
            mt = mat
            if g == "vidrio": mt = self.material(self.cid + "_vidrio"); b = mt.node_tree.nodes["Principled BSDF"]; b.inputs["Alpha"].default_value = X[0]["transparente"]; mt.surface_render_method = "BLENDED"
            for i, l in enumerate(lotes): self.obs.append(self.objeto(g + (f"_{i + 1}" if len(lotes) > 1 else ""), l, mt, arm))
        if self.pelo_malla: self.obs.append(self.objeto("pelo", self.pelo_malla, self.material(self.cid + "_pelo", True), arm))
        self.L = L; pies = np.vstack([p["V"] for p in L if p["mat"] in ("suela", "suela_negra") or p["n"] == "piel"]); pies = pies[pies[:, 2] < .03]; self.suelas = {s: pies[(pies[:, 0]*x > .01)][::3] for s, x in (("L", 1), ("R", -1))}; print("  triángulos:", {o.name: len(o.data.polygons) for o in self.obs}, sum(len(o.data.polygons) for o in self.obs), flush=True); return self

    # ------------------------------------------------------------------ movimiento
    def tuerce(self):
        """giro de muñeca para que la palma del maniquí quede como la espera la biblioteca de movimientos (solo la mano que lleva algo)"""
        out = {}; a = math.radians(38)
        for l, sx in (("L", 1), ("R", -1)):
            if getattr(self, "mano_" + l) in ("suelta",): continue
            d = Vector((sx*math.sin(a), 0, -math.cos(a))); f = Vector(self.J["muneca_" + l]) - Vector(self.J["codo_" + l]); N = f.rotation_difference(d).to_matrix(); x = N @ self.agarre[l].to_3x3().col[0]; x = (x - d*x.dot(d)).normalized(); af = Vector((sx, 0, 0)); n = -(af - d*af.dot(d)).normalized(); t = math.atan2(x.cross(n).dot(d), x.dot(n)); out[l] = max(-1.25, min(1.25, t))
        return out
    @staticmethod
    def movimiento(E, rig, sp):
        import movimientos as mv
        k, g = sp[0], (sp[1] if len(sp) > 1 else None)
        if callable(k): return k(E, rig)
        if k in ("contagio", "despertar"): import contagio as CT; return CT.escena(getattr(E, "cid", "comun")).movimiento(E, rig, k)
        if k == "reposo": return mv.reposo(E, rig, gesto=g)
        if k == "caminar": return mv.caminar(E, rig, g)
        if k == "correr": return mv.correr(E, rig, g)
        if k == "trotar": return mv.trotar(E, rig, g)
        if k == "gesto": return mv.reposo(E, rig, gesto=g, dur=sp[2])
        return mv.ataque(E, rig, k)
    def momentos(self, anim, ts):
        """cómo quedan los huesos en ciertos momentos de una animación: [{hueso: matriz que lleva la malla de reposo a esa pose}]. Sirve para acomodar lo que se toma con las dos manos"""
        import movimientos as mv
        arm = armar_esqueleto({k: Vector(v) for k, v in self.J.items()}); rig = RigPersona(arm, None, self.tuerce()); E = mv.Estilo(**self._mezcla("estilo")); E.cid = self.cid; E.persona = self; fn, _ = self.movimiento(E, rig, self._mezcla("anims")[anim]); fn = self.enlaza(anim, fn, E, rig); out = []
        for t in ts: rig.resolver(fn(t)); pos, G, _ = rig.ult; out.append({h: Matrix.Translation(pos[h]) @ (G[h] @ rig.normal[h][1] if h in rig.normal else G[h]).to_4x4() @ Matrix.Translation(-rig.real[h]) for h in G})
        d = arm.data; bpy.data.objects.remove(arm); bpy.data.armatures.remove(d); return out
    def animar(self):
        import movimientos as mv
        import props; props.M_cache(); E = mv.Estilo(**self._mezcla("estilo")); E.cid = self.cid; E.persona = self; self.rig = rig = RigPersona(self.arm, self.suelas, self.tuerce()); rig.puntas = self.puntas(rig); ef = getattr(self, "_efectos_fx", {}); info = {}
        for n, sp in self._mezcla("anims").items():
            fn, nn = self.movimiento(E, rig, sp); fn = self.enlaza(n, fn, E, rig); fn = self.con_boca(n, fn) if self.mandibula else fn
            rig.grabar(n, fn, nn, ciclo=getattr(sp[0], "ciclo", sp[0] not in ("contagio", "despertar")), efectos=ef.get(n)); info[n] = nn      # las que se ven una sola vez acaban en su último cuadro, no regresan al primero
        self.velocidades = dict(caminar=round(E.v_caminar, 2), **(dict(trotar=round(mv.v_trotar(E), 2)) if "trotar" in info else {}), correr=round(E.v_correr, 2)); self.info = info; self.fx = self.mallas_fx(); return info
    def enlaza(self, nombre, fn, E, rig):
        """al despertar, el último cuadro queda igual que el primero de su reposo: así no brinca al cambiar. Los momentos (momentos.py) dicen si entran y salen de él"""
        A = self._mezcla("anims"); m = A[nombre][0]
        if getattr(m, "entra", 0) or getattr(m, "sale", 0):
            import contagio as CT; q, nq = self.movimiento(E, rig, A["reposo"]); return CT.entre(rig, fn, q, m.dura, nq/30, m.entra, m.sale)
        if nombre != "despertar" or "reposo" not in A: return fn
        import contagio as CT; return CT.hacia(rig, fn, self.movimiento(E, rig, A["reposo"])[0])
    def con_boca(self, nombre, fn):
        from anim import R
        def f(t): p = fn(t); D = dict(p.get("D", {})); D["Mandibula"] = R(self.boca_en(nombre, t)); return {**p, "D": D}
        return f
    def puntas(self, rig):
        out = {}
        for p in self.L:
            h = {"PropArma": "RightHand"}.get(p.get("hueso"), p.get("hueso"))
            if h not in ("RightHand", "LeftHand") or not p.get("arma"): continue
            C = rig.normal[h][1]; X = (p["V"] - np.array(rig.real[h])) @ np.array(C).T + np.array(rig.cab[h]); d = np.linalg.norm(X - np.array(rig.cab[h]), axis=1); i = d.argmax()
            if d[i] > (out.get(h, rig.cola[h]) - rig.cab[h]).length: out[h] = Vector(X[i])
        return out

    def glb(self, ruta):
        for o in bpy.data.objects: o.select_set(True)
        bpy.ops.export_scene.gltf(filepath=ruta, export_format="GLB", use_selection=True, export_animations=bool(bpy.data.actions), export_animation_mode="ACTIONS", export_force_sampling=True, export_optimize_animation_size=False, export_skins=True, export_all_influences=False, export_yup=True, export_image_format="AUTO", export_tangents=False)


class Hombre(Persona): Base = ManiquiHombre; Cara = RostroHombre
CaraMujer = RostroMujer
class Mujer(Persona): Base = ManiquiMujer; Cara = CaraMujer
