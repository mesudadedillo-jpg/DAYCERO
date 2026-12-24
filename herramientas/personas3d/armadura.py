"""La armadura ligera de BARK como objeto del juego: el traje negro flexible y sus placas puestos en el maniquí base, junto a la caja chica en que la carga el dron.
Animaciones: «desplegar» (la caja se abre y las placas salen y se arman solas), «guardar» (lo mismo de regreso) y «exhibir»."""
import math, os
import numpy as np, bpy
from mathutils import Matrix, Quaternion, Vector
import persona as P, prendas as R, objetos as O, solidos as SO, mutaciones as MU, calzado as Z, tela as T
from solidos import M4, mueve, pz, vivo
from cuerpo import armar_esqueleto
from persona import tris

NEGRO = (.072, .074, .082); AZUL_BARK = (.16, .55, 1.)

def _uv(V, ax, ay): a, b = V @ np.asarray(ax, float), V @ np.asarray(ay, float); return np.stack([(a - a.min())/np.ptp(a), (b - b.min())/np.ptp(b)], 1)

def caja_bark(d=(.46, .30, .155)):
    """caja de aluminio negro con espuma; el origen es el centro de su base y se abre hacia atrás. Regresa las piezas del cuerpo y las de la tapa (con la bisagra en y = d/2, z = alto)"""
    w, h, z = d; g = .008; hb = z*.66; C, L = [], []; k = dict(color=(.085, .087, .095), golpes=.30, r=.45)
    V, F = SO.une(SO.caja((w, h, g), .002, 1, (0, 0, g/2)), SO.caja((w, g, hb), .003, 2, (0, -h/2 + g/2, hb/2)), SO.caja((w, g, hb), .003, 2, (0, h/2 - g/2, hb/2)), SO.caja((g, h - g, hb), .003, 2, (-w/2 + g/2, 0, hb/2)), SO.caja((g, h - g, hb), .003, 2, (w/2 - g/2, 0, hb/2))); C.append(pz("caja", *vivo(V, F, 40), "pintado", **k))
    V, F = SO.caja((w - 2*g, h - 2*g, .020), .004, 2, (0, 0, hb - .034)); C.append(pz("espuma", *vivo(V, F, 40), "goma", color=(.10, .10, .11)))
    for x, y, a, b in ((-.105, .0, .165, .205), (.095, .060, .170, .085), (.095, -.060, .170, .085)): V, F = SO.caja((a, b, .012), .012, 3, (x, y, hb - .024)); C.append(pz("hueco", *vivo(V, F, 40), "goma", color=(.030, .031, .034)))
    for sx in (1, -1):                                                        # cantoneras y broches
        for sy in (1, -1): V, F = SO.caja((.030, .030, .032), .005, 2, (sx*(w/2 - .011), sy*(h/2 - .011), .013)); C.append(pz("cantonera", *vivo(V, F, 40), "metal", color=(.34, .35, .37), oxido=.05))
        V, F = SO.caja((.042, .010, .040), .003, 2, (sx*.130, -h/2 - .003, hb - .020)); C.append(pz("broche", *vivo(V, F, 40), "metal", color=(.52, .53, .55), oxido=.05))
    V, F = SO.caja((w*.52, .006, .007), .002, 1, (0, -h/2 - .0015, .030)); C.append(pz("led", V, F, "luz", color=AZUL_BARK, brillo=2.4))
    V, F = SO.caja((.150, .0025, .046), .0005, 1, (0, -h/2 - .0008, .066)); q = pz("letrero", V, F, "papel", loc=np.c_[_uv(V, (1, 0, 0), (0, 0, 1)), V[:, 0]*0], dibujo=MU.letrero("BARK", fondo=(20, 21, 25), borde=False)); C.append(q)
    a = z - hb; V, F = SO.une(SO.caja((w, h, g), .003, 2, (0, 0, z - g/2)), SO.caja((w, g, a - .0015), .003, 2, (0, -h/2 + g/2, hb + a/2 + .0008)), SO.caja((w, g, a - .0015), .003, 2, (0, h/2 - g/2, hb + a/2 + .0008)), SO.caja((g, h - g, a - .0015), .003, 2, (-w/2 + g/2, 0, hb + a/2 + .0008)), SO.caja((g, h - g, a - .0015), .003, 2, (w/2 - g/2, 0, hb + a/2 + .0008))); L.append(pz("tapa", *vivo(V, F, 40), "pintado", **k))
    V, F = SO.caja((w - 2*g, h - 2*g, .012), .004, 2, (0, 0, z - g - .007)); L.append(pz("espuma_t", *vivo(V, F, 40), "goma", color=(.10, .10, .11)))
    for x in (-.15, -.05, .05, .15): V, F = SO.caja((.014, h*.78, .006), .002, 1, (x, 0, z + .0015)); L.append(pz("costilla", *vivo(V, F, 40), "pintado", **k))
    V, F = SO.une(SO.caja((.150, .012, .010), .003, 2, (0, -.012, z + .034)), SO.caja((.010, .012, .034), .003, 2, (-.070, -.012, z + .017)), SO.caja((.010, .012, .034), .003, 2, (.070, -.012, z + .017))); L.append(pz("asa", *vivo(V, F, 40), "goma", color=(.05, .05, .055)))
    return C, L, np.array([0, h/2, hb])

class Armadura(P.Hombre):
    cid = "armadura"; alto = 1.80; peinado = None; N_tex = 2048; mandibula = False
    CAJA = np.array([-.66, -.30, 0.]); GIRO = 24.
    def traje(self):
        """malla negra ajustada: torso, brazos hasta el antebrazo, cuello y piernas"""
        zc = lambda c: c.cc[2] + .030
        def cond(c, V): z = c.zona(V); return (z == 0) | ((z == 5) & (V[:, 2] < zc(c))) | (np.isin(z, (1, 2)) & (c.tb(V) < 1.94)) | (np.isin(z, (3, 4)) & (c.tp(V) < 1.94))
        return R.Cascaron(cond=cond, zonas=(0,), n="traje", mat="lona", color=(.052, .053, .060), grueso=.0036)
    def ropa(self): self.traje_ = self.traje(); return [self.traje_, R.Chaleco(largo=-.05, cuello=dict(radio=.026, baja=.030))]
    def gola(self):
        """protector del cuello, de dos aros"""
        c = self.ctx; S = O.superficie_todo(self); o, e = np.array(c.cc), np.asarray(c.eje_c, float); ex = np.array([1., 0, 0]); ey = np.cross(e, ex); L = []
        for i, (z, al) in enumerate(((.012, .034), (.043, .026))):
            Q, N = [], []
            for g in np.arange(36)*2*np.pi/36:
                d = ex*math.cos(g) + ey*math.sin(g); b = o + e*z; r = S["A"].ray_cast(Vector(b + d*.16), Vector(-d), .16); Q.append(np.array(r[0]) if r[0] is not None else b + d*.075); N.append(d)
            Q, N = np.array(Q), np.array(N); q = O.banda(Q + N*.001, N, e, al, .0065, f"gola_{i}", "plastico", color=NEGRO, golpes=.12); q.update(W=None, hueso=None); L.append(q)
        return L
    def punos(self):
        """resorte liso donde acaba el traje: muñecas y tobillos"""
        S = O.superficie_todo(self); L = []
        for l in "LR":
            for t, a, b, w in ((.850, "codo", "muneca", .056), (.835, "rod", "tob", .058)): Q, N, u = O._anillo(self, S, l, t, 32, .0008, a, b); L.append(O.banda(Q, N, u, w, .0034, "puno", "goma", color=(.045, .046, .052)))
        return L
    def maniqui(self): c = self.ctx; F = tris([list(map(int, f)) for f in c.BF]); return dict(n="maniqui", V=np.array(c.B), F=F, P0=np.array(c.B), W=np.asarray(c.BW), mat="liso", color=(.60, .61, .63), r=.62, grupo="maniqui", plano=False, esc=1.6, sucio=0.)
    def pedestal(self):
        V, F = SO.torno([(.0, 0), (.470, 0), (.480, .006), (.480, .026), (.470, .034), (.0, .034)], 56, False); a = pz("pedestal", *vivo(V, F, 35), "pintado", color=(.105, .108, .118), golpes=.10, r=.5); V, F = SO.aro(.4815, .0045, 56, 8); V[:, 2] += .017; return [a, pz("aro_luz", V, F, "luz", color=AZUL_BARK, brillo=2.2)]
    def partes(self):
        c = self.cuerpo(); self.K = dict(genero="male", k=1.); L = []; self.vestido = []
        for q in self.ropa():
            D = self.de_cache(q, c) if not isinstance(q, R.Cascaron) else [q.construir(c)]; c.capas += [d for d in D if not any(d is x for x in c.capas)]
            for d in D: d.setdefault("color", getattr(q, "color", None)); d.setdefault("ctx", c); d["prenda"] = d.get("prenda") or q; d["grupo"] = "traje"; L.append(d)
            self.vestido = L
        pl = O.armadura(self, dano=.10, piernas=True, color=NEGRO) + self.gola(); self.hunde(L, pl)
        for p in pl: p["grupo"] = "placas"; p["aparte"] = True      # sin manchar de sombra lo que tapan: mientras vuelan no están ahí
        C, K, bis = caja_bark(); M = Matrix.Translation(Vector(self.CAJA)) @ Matrix.Rotation(math.radians(self.GIRO), 4, "Z"); C, K = mueve(C, M), mueve(K, M); self.bisagra = (np.array(M @ Vector(bis)), np.array(M.to_3x3() @ Vector((1, 0, 0)))); self.boca_caja = np.array(M @ Vector((0, 0, .11)))
        pe = self.pedestal(); alza = np.array([0, 0, .034])
        L = [self.maniqui()] + L + [dict(p, grupo="traje") for p in self.punos()]
        for p in L + pl: p["V"] = np.asarray(p["V"], float) + alza
        # cada cosa rígida lleva su hueso
        self.placas = []
        for p in pl: p["W"] = None; p["hueso"] = "p_" + p["n"]; self.placas.append((p["hueso"], p["V"].mean(0), p))
        for p in C + pe: p["hueso"] = "base"; p["grupo"] = "caja"
        for p in K: p["hueso"] = "tapa"; p["grupo"] = "caja"
        for p in L: p["hueso"] = "base"
        L = self.quita_debajo(L, pl) + pl + C + K + pe
        for p in L:
            p["N"] = T.normales(p["V"], p["F"])
            for a in ("orilla",): p.setdefault(a, np.zeros(len(p["V"])))
        return L
    def quita_debajo(self, L, pl):
        """del maniquí solo queda lo que asoma del traje (y una orilla que se mete debajo)"""
        m = L[0]; c = self.ctx; d = self.traje_.cond(c, np.array(c.B)); f = m["F"]; S = T.vecinos(f, len(d)); fuera = ~d
        for _ in range(3): fuera = fuera | (np.asarray(S @ fuera.astype(float)).ravel() > 0)
        f = f[fuera[f].all(1)]; us = np.unique(f); inv = np.full(len(d), -1); inv[us] = np.arange(len(us)); V = m["V"].copy(); b = d & fuera; V[b] -= T.normales(m["V"], m["F"])[b]*.0022
        return [dict(m, V=V[us], P0=m["P0"][us], W=None, F=inv[f])] + L[1:]

    # ---------------------------------------------------------------- esqueleto y movimiento
    def ensamblar(self, carpeta=None, limpio=True):
        carpeta = carpeta or f"{P.SALIDA}/tex"; bpy.ops.wm.read_factory_settings(use_empty=True); L = self.partes(); self.pelo_malla = None; self.pintar(L, carpeta); bpy.ops.wm.read_factory_settings(use_empty=True); bpy.context.scene.render.fps = 30
        ar = bpy.data.armatures.new("Armadura"); self.arm = arm = bpy.data.objects.new("Armadura", ar); bpy.context.scene.collection.objects.link(arm); bpy.context.view_layer.objects.active = arm; bpy.ops.object.mode_set(mode="EDIT")
        for n, c in [("base", np.zeros(3)), ("tapa", self.bisagra[0])] + [(h, c) for h, c, _ in self.placas]: e = ar.edit_bones.new(n); e.head = Vector(c); e.tail = Vector(c) + Vector((0, 0, .06))
        bpy.ops.object.mode_set(mode="OBJECT"); mat = self.material("armadura"); G = {}; self.obs = []
        for p in L: G.setdefault(p["grupo"], []).append(p)
        for g, X in G.items():
            tope, lote, n = 19500, [], 0; lotes = []
            for p in X:
                if n + len(p["F"]) > tope and lote: lotes.append(lote); lote, n = [], 0
                lote.append(p); n += len(p["F"])
            lotes.append(lote)
            for i, l in enumerate(lotes): self.obs.append(self.objeto(g + (f"_{i + 1}" if len(lotes) > 1 else ""), l, mat, arm))
        self.L = L; print("  triángulos:", {o.name: len(o.data.polygons) for o in self.obs}, sum(len(o.data.polygons) for o in self.obs), flush=True); return self
    ORDEN = ("peto", "espalda", "lama_0", "lama_1", "gola_0", "gola_1", "hombrera0", "hombrera1", "hombrera2", "brazo", "codera", "brazal_", "brazal2", "muslo", "rodillera", "espinilla")
    def animar(self):
        arm = self.arm; pb = arm.pose.bones; o = Vector(self.boca_caja)
        for b in pb: b.rotation_mode = "QUATERNION"
        def lugar(h): n = h[2:]; i = next((k for k, x in enumerate(self.ORDEN) if n.startswith(x)), len(self.ORDEN)); return i + (.45 if n.endswith("_R") else 0.)
        pl = sorted(self.placas, key=lambda q: lugar(q[0])); n = len(pl); rg = np.random.default_rng(4); giro = {h: (Vector(rg.normal(size=3)).normalized(), rg.uniform(120, 260)) for h, _, _ in pl}; ini = {h: .62 + 3.0*i/max(1, n - 1) for i, (h, _, _) in enumerate(pl)}
        def salto(u): u = min(1., max(0., u)); s = 1.35; v = u - 1; return v*v*((s + 1)*v + s) + 1 if u > 0 else 0.
        su = lambda u: (lambda x: x*x*(3 - 2*x))(min(1., max(0., u)))
        def placa(h, c, t):
            """de la caja a su lugar: sale chica y girando, sube en arco y encaja con un golpecito"""
            u = min(1., max(0., (t - ini[h])/.95)); c = Vector(c); e = su(u/.86); w = salto((u - .62)/.38) if u > .62 else 0.; afuera = Vector((c.x, c.y, 0)); afuera = (afuera.normalized() if afuera.length > .02 else Vector((0, -1, 0)))*.17; meta = c + afuera*(1 - w); al = Vector((0, -.16, .42 + .25*c.z/1.8))
            p = o*(1 - e)**2 + (o*.45 + meta*.55 + al)*2*e*(1 - e) + meta*e*e; ax, gr = giro[h]; q = Quaternion(ax, math.radians(gr*(1 - su(u/.80)))); s = .04 + .96*su(u/.45); return p, q, (s if u > 0 else .0001)
        ax = Vector(self.bisagra[1]).normalized(); info = {}
        def tapa(t): return 108*(salto(t/.62) if t < 3.2 else 1 - su((t - 4.85)/.45))
        def graba(nombre, f, dur):
            act = bpy.data.actions.new(nombre); act.use_fake_user = True; arm.animation_data_create() if arm.animation_data is None else None; arm.animation_data.action = act; N = round(dur*30); prev = {}
            for k in range(N + 1):
                t = f(k/30)
                for h, c, _ in self.placas:
                    p, q, s = placa(h, c, t); b = pb[h]; R_ = b.bone.matrix_local.to_3x3(); b.location = R_.transposed() @ (p - Vector(c)); q = (R_.transposed() @ q.to_matrix() @ R_).to_quaternion()
                    if h in prev and prev[h].dot(q) < 0: q.negate()
                    prev[h] = q.copy(); b.rotation_quaternion = q; b.scale = (s, s, s); [b.keyframe_insert(x, frame=k + 1) for x in ("location", "rotation_quaternion", "scale")]
                b = pb["tapa"]; R_ = b.bone.matrix_local.to_3x3(); b.rotation_quaternion = (R_.transposed() @ Matrix.Rotation(math.radians(-tapa(t)), 3, ax) @ R_).to_quaternion(); b.keyframe_insert("rotation_quaternion", frame=k + 1)
            arm.animation_data.action = None; info[nombre] = N
        fin = 5.4; graba("desplegar", lambda t: t, fin + 2.2); graba("guardar", lambda t: max(0., fin - max(0., t - .4)*1.15), fin/1.15 + 1.2); graba("exhibir", lambda t: 9., 4.)
        for b in pb: b.location, b.rotation_quaternion, b.scale = (0, 0, 0), (1, 0, 0, 0), (1, 1, 1)
        self.info = info; self.velocidades = {}; return info
if __name__ == "__main__":
    import sys, time, json, pintura; pintura.Lienzo.muestras = int(os.environ.get("MUESTRAS", 4)); t = time.time(); x = Armadura(); x.ensamblar(); x.animar(); os.makedirs(P.SALIDA + "/objetos", exist_ok=True); r = P.SALIDA + "/objetos/armadura.glb"; x.glb(r); print("OK armadura", round(time.time() - t), "s", os.path.getsize(r)//1000, "KB", x.info)
