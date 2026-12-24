"""Maniquíes base (mujer y hombre) como objetos.

Maniqui
 ├─ ManiquiMujer        malla de cuadros trazada sobre la imagen de referencia
 └─ ManiquiHombre

La malla, los pesos, las articulaciones y la pose de la imagen están en maniqui_datos.json: solo la mitad izquierda del
cuerpo, la otra se refleja. Lo que se corrige en una clase madre lo heredan todas sus hijas; una hija solo escribe lo
que cambia:

    class Josh(ManiquiHombre):
        alto = 1.78
        zonas = {"hombros": 1.04, "brazos": 1.06}      # 1 = como el maniquí
        retoques = {"K4_0": (0, -3, 0)}                # mueve un vértice, en milímetros (el del otro lado se mueve igual)

Blender: Z arriba, mira a -Y, su izquierda es +X, pies en Z = 0. Esqueleto R15 con los mismos nombres y ejes que
cuerpo.armar_esqueleto, así que sirven anim.Rig y movimientos tal como están.
"""
import json, math, os
import numpy as np
import bpy
from mathutils import Matrix, Quaternion, Vector
from cuerpo import armar_esqueleto

AQUI = os.path.dirname(os.path.abspath(__file__))
_DATOS = {}

def datos(sexo):
    if not _DATOS:
        with open(os.path.join(AQUI, "maniqui_datos.json"), encoding="utf-8") as f: _DATOS.update(json.load(f))
    return _DATOS[sexo]

def _s(t):
    t = np.clip(t, 0, 1); return t*t*(3 - 2*t)

ESPEJO = np.array([-1.0, 1.0, 1.0])
HUESOS15 = ["LowerTorso", "UpperTorso", "Head"] + [l + p for l in ("Left", "Right") for p in ("UpperArm", "LowerArm", "Hand", "UpperLeg", "LowerLeg", "Foot")]


def rig_de(arm, suelas=None):
    """anim.Rig para el maniquí. En reposo sus brazos ya descansan un poco doblados; aquí se le presentan a la biblioteca
    de movimientos como los espera (rectos, a 38° de la vertical), para que todos los movimientos del elenco salgan igual.
    suelas: {"L": puntos de la suela, "R": ...}; con ellas el pie rueda sobre el talón y la punta sin meterse en el piso."""
    from anim import Rig

    class RigManiqui(Rig):
        def __init__(self, arm):
            super().__init__(arm); self.real = dict(self.cab); self.normal = {}
            a = math.radians(38)
            for l, sx in (("Left", 1), ("Right", -1)):
                u, f, h = (l + p for p in ("UpperArm", "LowerArm", "Hand")); d = Vector((sx*math.sin(a), 0, -math.cos(a))); H, C, M, D = self.cab[u], self.cab[f], self.cab[h], self.cola[h]
                Nu = (C - H).rotation_difference(d).to_matrix(); Nf = (M - C).rotation_difference(d).to_matrix(); self.normal[u] = (None, Nu); self.normal[f] = (Nu, Nf); self.normal[h] = (Nf, Nf)
                c = H + d*(C - H).length; m = c + d*(M - C).length; self.cola[u] = self.cab[f] = c; self.cola[f] = self.cab[h] = m; self.cola[h] = m + Nf @ (D - M)

        def pisar(self, s, A, Gf, libre=0.):
            """Sube el tobillo lo justo para que nada del pie quede bajo Z = 0 (o a menos de «libre» del piso, si va en el aire)."""
            if not suelas: return A, Gf
            T = self.real[("Left" if s == "L" else "Right") + "Foot"]; z = min((Gf @ (Vector(p) - T)).z for p in suelas[s]) + A[2]
            return Vector((A[0], A[1], A[2] - min(z - libre, 0))), Gf

        def resolver(self, pose):
            if not pose.get("exacta"):
                D = dict(pose.get("D", {}))
                for n, (A, B) in self.normal.items(): X = D.get(n, Matrix.Identity(3)) @ B; D[n] = X if A is None else A.inverted() @ X
                pose = {**pose, "D": D, "pies": {s: self.pisar(s, *p, pose.get("libre", {}).get(s, 0.)) for s, p in pose.get("pies", {}).items()}}
            otra, self.cab = self.cab, self.real
            try: return super().resolver(pose)
            finally: self.cab = otra
    return RigManiqui(arm)


class Maniqui:
    sexo = None                    # "mujer" | "hombre"
    alto = None                    # metros, de la suela a la coronilla
    color = (0.205, 0.225, 0.262)  # gris azulado de la referencia
    aspereza = 0.62
    zonas = {}                     # perillas: factor por zona (1 = igual que la referencia)
    retoques = {}                  # {vértice: (dx, dy, dz) en mm}
    estilo = {}                    # movimientos.Estilo
    # nombre: (movimiento, ajustes de estilo solo para ese movimiento; "pies" = distancia de cada tobillo al centro, en metros)
    anims = {"pose_imagen": ("pose_imagen", {}), "reposo": ("reposo", {}), "caminar": ("caminar", {}), "correr": ("correr", {})}
    ZONAS = ("hombros", "pecho", "cintura", "cadera", "brazos", "piernas", "cabeza", "cuello", "manos", "pies", "largo_brazos", "largo_piernas")

    # ---- herencia de los diccionarios: la hija solo escribe lo que cambia (igual que Personaje)
    def _mezcla(self, nombre):
        d = {}
        for k in reversed(type(self).__mro__):
            if nombre in vars(k): d.update(vars(k)[nombre])
        return d

    # ---------------------------------------------------------------- forma
    def media(self):
        """Mitad izquierda ya corregida: vértices, articulaciones y pesos (n, 15)."""
        d = datos(self.sexo); V = np.array(d["vertices"], float); J = {k: np.array(v, float) for k, v in d["articulaciones"].items()}
        W = np.zeros((len(V), 15))
        for i, w in enumerate(d["pesos"]):
            for h, p in w.items(): W[i, HUESOS15.index(h)] = p
        W /= W.sum(1, keepdims=True)
        z = {**{k: 1.0 for k in self.ZONAS}, **self._mezcla("zonas")}
        malas = set(z) - set(self.ZONAS)
        if malas: raise ValueError(f"zonas desconocidas: {sorted(malas)}. Hay: {', '.join(self.ZONAS)}")
        V, J = self._zonas(V, J, W, z)
        i = {k: n for n, k in enumerate(d["nombres"])}
        for k, mv in self._mezcla("retoques").items(): V[i[k]] += np.array(mv, float)*0.001
        V[d["centro"], 0] = 0
        k = self.alto/V[:, 2].max(); return V*k, {a: b*k for a, b in J.items()}, W

    def _zonas(self, V, J, W, z):
        V = V.copy(); J = {k: v.copy() for k, v in J.items()}; w = lambda *h: W[:, [HUESOS15.index(x) for x in h]].sum(1)
        brazo = w("LeftUpperArm", "LeftLowerArm", "LeftHand"); cab, mano, pie = w("Head"), w("LeftHand"), w("LeftFoot"); esc = J["coronilla"][2]/1.75
        # largo de piernas y brazos (sin engrosar)
        f = z["largo_piernas"] - 1
        if f:
            zc = J["cad_L"][2]; V[:, 2] += f*np.where(brazo > 0, brazo*zc + (1 - brazo)*np.minimum(V[:, 2], zc), np.minimum(V[:, 2], zc))
            for k in J: J[k][2] += f*(zc if k[:4] in ("codo", "mune", "dedo", "homb") else min(J[k][2], zc))
        f = z["largo_brazos"] - 1
        if f:
            h, c, m = J["hombro_L"], J["codo_L"], J["muneca_L"]; l1, l2 = np.linalg.norm(c - h), np.linalg.norm(m - c); d1, d2 = (c - h)/l1, (m - c)/l2
            V += f*brazo[:, None]*(np.clip((V - h) @ d1, 0, l1)[:, None]*d1 + np.clip((V - c) @ d2, 0, l2)[:, None]*d2*w("LeftLowerArm", "LeftHand")[:, None])
            for s, e in (("L", 1), ("R", ESPEJO)): J["codo_"+s] += f*l1*d1*e; J["muneca_"+s] += f*(l1*d1 + l2*d2)*e; J["dedos_"+s] += f*(l1*d1 + l2*d2)*e
        # grosor alrededor del hueso
        for zona, tramos in (("brazos", (("LeftUpperArm", "hombro_L", "codo_L"), ("LeftLowerArm", "codo_L", "muneca_L"))), ("piernas", (("LeftUpperLeg", "cad_L", "rod_L"), ("LeftLowerLeg", "rod_L", "tob_L")))):
            f = z[zona] - 1
            if not f: continue
            mv = np.zeros_like(V)
            for h, a, b in tramos: d = J[b] - J[a]; t = np.clip(((V - J[a]) @ d)/(d @ d), 0, 1); mv += f*w(h)[:, None]*(V - J[a] - t[:, None]*d)
            V += mv
        # ancho de hombros: se corre el brazo completo
        f = (z["hombros"] - 1)*J["hombro_L"][0]
        if f:
            hx, hz, pz = J["hombro_L"][0], J["hombro_L"][2], J["pecho"][2]; V[:, 0] += f*np.maximum(brazo, _s((V[:, 0]/hx - .2)/.7)*_s((V[:, 2] - pz)/(hz - pz))*(1 - cab))
            for k in ("hombro_", "codo_", "muneca_", "dedos_"): J[k+"L"][0] += f; J[k+"R"][0] -= f
        # tronco: ancho y fondo a una altura
        for zona, c, s in (("pecho", J["pecho"], .075), ("cintura", J["cintura"], .055), ("cadera", (J["cad_L"] + J["cadera"])/2*[0, 1, 1], .085)):
            f = z[zona] - 1
            if f: g = f*np.exp(-((V[:, 2] - c[2])/(s*esc))**2/2)*(1 - brazo); V[:, 0] *= 1 + g; V[:, 1] = c[1] + (V[:, 1] - c[1])*(1 + g)
        f = z["cuello"] - 1
        if f: c = J["cuello"]; g = f*np.exp(-((V[:, 2] - c[2] - .02*esc)/(.035*esc))**2/2)*(1 - brazo); V[:, 0] *= 1 + g; V[:, 1] = c[1] + (V[:, 1] - c[1])*(1 + g)
        f = z["cabeza"] - 1
        if f:
            c = J["cuello"] + [0, 0, .06*esc]; V += f*cab[:, None]*(V - c)
            for k in ("cabeza", "coronilla"): J[k] = c + (J[k] - c)*(1 + f)
        f = z["manos"] - 1
        if f:
            V += f*mano[:, None]*(V - J["muneca_L"])
            for s in "LR": J["dedos_"+s] = J["muneca_"+s] + (J["dedos_"+s] - J["muneca_"+s])*(1 + f)
        f = z["pies"] - 1
        if f:
            V += f*pie[:, None]*(V - J["tob_L"]*[1, 1, 0])*[1, 1, .6]
            for s in "LR": c = J["tob_"+s]*[1, 1, 0]; J["punta_"+s] = c + (J["punta_"+s] - c)*(1 + f)
        V[:, 2] -= V[:, 2].min(); return V, J

    def completa(self):
        """Malla entera (media + espejo, sin vértices dobles): vértices, cuadros, articulaciones, pesos y nombres."""
        d = datos(self.sexo); V, J, W = self.media(); n = len(V); cen = np.zeros(n, bool); cen[d["centro"]] = True
        de = np.arange(n); de[~cen] = n + np.arange((~cen).sum()); F = np.array(d["caras"])
        esp = [HUESOS15.index(h.replace("Left", "#").replace("Right", "Left").replace("#", "Right")) for h in HUESOS15]
        nom = d["nombres"]
        return (np.concatenate([V, V[~cen]*ESPEJO]), np.concatenate([F, de[F][:, ::-1]]), J, np.concatenate([W, W[~cen][:, esp]]),
                list(nom) + [nom[i] + "'" for i in np.nonzero(~cen)[0]])

    # ---------------------------------------------------------------- Blender
    def construir(self):
        """Crea el esqueleto R15 y la malla con sus pesos. Devuelve (esqueleto, malla)."""
        V, F, J, W, nom = self.completa(); nombre = "Maniqui_" + self.sexo; self.J = J
        self.suelas = {l[0]: V[(W[:, HUESOS15.index(l + "Foot")] > .85) & (V[:, 2] < .025)] for l in ("Left", "Right")}
        arm = armar_esqueleto({k: Vector(v) for k, v in J.items()}); arm.name = "Esqueleto_" + self.sexo; arm.data.name = arm.name
        me = bpy.data.meshes.new(nombre); me.from_pydata(V.tolist(), [], F.tolist()); me.update(); me.polygons.foreach_set("use_smooth", [True]*len(me.polygons))
        ob = bpy.data.objects.new(nombre, me); bpy.context.scene.collection.objects.link(ob); me.materials.append(self.material())
        for k, h in enumerate(HUESOS15):
            g = ob.vertex_groups.new(name=h)
            for i in np.nonzero(W[:, k])[0]: g.add([int(i)], float(W[i, k]), "REPLACE")
        ob.parent = arm; md = ob.modifiers.new("Esqueleto", "ARMATURE"); md.object = arm
        self.desplegar(ob, nom); return arm, ob

    def material(self):
        m = bpy.data.materials.new("gris_maniqui"); m.use_nodes = True; b = m.node_tree.nodes["Principled BSDF"]
        b.inputs["Base Color"].default_value = (*self.color, 1); b.inputs["Roughness"].default_value = self.aspereza; m.diffuse_color = (*self.color, 1); return m

    def desplegar(self, ob, nom):
        """UV: costuras por la espalda, por dentro de brazos y piernas, y por los costados de manos y pies."""
        import maniqui_uv; maniqui_uv.desplegar(ob, nom, self.sexo)

    # ---------------------------------------------------------------- movimiento
    def pose_imagen(self, rig):
        """La postura de la imagen de referencia, con las suelas planas en el piso."""
        d = datos(self.sexo); p = d["pose_imagen"]; D = {h: Quaternion(q).to_matrix() for h, q in p["giros"].items()}; raiz = Vector(p["raiz"])*(self.alto/d["alto"])
        rig.resolver({"raiz": raiz, "D": dict(D), "exacta": True}); pos, G, _ = rig.ult
        for l in ("Left", "Right"):
            f = G[l+"Foot"] @ Vector((0, -1, 0)); D[l+"Foot"] = G[l+"LowerLeg"].inverted() @ Matrix.Rotation(math.atan2(f.x, -f.y), 3, "Z")
        raiz.z -= sum(pos[l+"Foot"].z - rig.real[l+"Foot"].z for l in ("Left", "Right"))/2
        return lambda t: {"raiz": raiz, "D": dict(D), "exacta": True}

    def animar(self, arm):
        """Graba las animaciones con las herramientas que ya usa el elenco (anim.Rig y movimientos)."""
        import movimientos as mv
        rig = rig_de(arm, self.suelas); info = {}; tob = {s: v.copy() for s, v in rig.tobillo.items()}
        for nombre, (tipo, extra) in self._mezcla("anims").items():
            extra = dict(extra); pies = extra.pop("pies", None); E = mv.Estilo(**{**self._mezcla("estilo"), **extra})
            for s, v in tob.items(): rig.tobillo[s] = Vector((v.x if pies is None else math.copysign(pies, v.x), v.y, v.z))
            fn, n = (self.pose_imagen(rig), 30) if tipo == "pose_imagen" else getattr(mv, tipo)(E, rig)
            act = rig.grabar(nombre, fn, n); info[nombre] = n; self._hombros(arm, rig, act, n, 1 if tipo == "pose_imagen" else 0)
        for b in arm.pose.bones: b.location = (0, 0, 0); b.rotation_quaternion = (1, 0, 0, 0)
        return info

    def _hombros(self, arm, rig, act, n, cuanto):
        """En la imagen un hombro va más alto que el otro: ese par de centímetros se graba como posición del brazo
        (en las demás animaciones se graba en cero, para que no se arrastre de una a otra)."""
        d = datos(self.sexo); arm.animation_data.action = act
        for h, v in d["pose_imagen"]["hombros"].items():
            b = arm.pose.bones[h]; b.location = rig.rest[h].inverted() @ (Vector(v)*(cuanto*self.alto/d["alto"]))
            for f in (1, n + 1): b.keyframe_insert("location", frame=f)
        arm.animation_data.action = None


class ManiquiMujer(Maniqui):
    sexo = "mujer"
    alto = 1.70
    anims = {"reposo": ("reposo", {"pies": 0.115}), "caminar": ("caminar", {"pies": 0.075}), "correr": ("correr", {"pies": 0.055})}


class ManiquiHombre(Maniqui):
    sexo = "hombre"
    alto = 1.80
    anims = {"reposo": ("reposo", {"pies": 0.150}), "caminar": ("caminar", {"pies": 0.090}), "correr": ("correr", {"pies": 0.065})}


MANIQUIES = {"mujer": ManiquiMujer, "hombre": ManiquiHombre}
