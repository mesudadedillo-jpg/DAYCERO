"""Animaciones por huesos: poses en ejes del mundo (X izquierda, Y atrás, Z arriba),
piernas con IK de dos huesos para que los pies pisen el piso que avanza en el visor."""
import math
import numpy as np
import bpy
from mathutils import Matrix, Vector, Quaternion

def R(ax=0, ay=0, az=0):
    """Rotación en grados: primero Y (inclinación lateral), luego X (adelante/atrás), luego Z (giro)."""
    return (Matrix.Rotation(math.radians(az), 3, "Z") @ Matrix.Rotation(math.radians(ax), 3, "X")
            @ Matrix.Rotation(math.radians(ay), 3, "Y"))

def eje(v, ang):
    return Matrix.Rotation(math.radians(ang), 3, Vector(v))

PIERNAS = {"L": ("LeftUpperLeg", "LeftLowerLeg", "LeftFoot"), "R": ("RightUpperLeg", "RightLowerLeg", "RightFoot")}

class Rig:
    def __init__(self, arm):
        self.arm = arm
        self.b = arm.data.bones
        self.orden = []
        def rec(b):
            self.orden.append(b.name)
            for c in b.children: rec(c)
        for b in self.b:
            if b.parent is None: rec(b)
        self.rest = {b.name: b.matrix_local.to_3x3() for b in self.b}
        self.cab = {b.name: b.head_local.copy() for b in self.b}
        self.cola = {b.name: b.tail_local.copy() for b in self.b}
        self.padre = {b.name: (b.parent.name if b.parent else None) for b in self.b}
        self.l1 = {s: (self.cab[PIERNAS[s][1]] - self.cab[PIERNAS[s][0]]).length for s in "LR"}
        self.l2 = {s: (self.cab[PIERNAS[s][2]] - self.cab[PIERNAS[s][1]]).length for s in "LR"}
        self.tobillo = {s: self.cab[PIERNAS[s][2]].copy() for s in "LR"}

    def resolver(self, pose):
        """pose: dict(raiz=Vector, D={hueso: Matrix3}, pies={lado: (pos_tobillo, Matrix3 del pie)}).
        Devuelve {hueso: Quaternion local}, ubicación local de la raíz."""
        D = dict(pose.get("D", {}))
        G, pos = {}, {}
        T = pose.get("raiz", Vector((0, 0, 0)))
        for n in self.orden:
            p = self.padre[n]
            Gp = G[p] if p else Matrix.Identity(3)
            # posición posada de la cabeza del hueso
            if p is None:
                pos[n] = self.cab[n] + T
            else:
                pos[n] = pos[p] + Gp @ (self.cab[n] - self.cab[p])
            if n in ("LeftUpperLeg", "RightUpperLeg") and pose.get("pies") and n[0] in "LR":
                s = "L" if n.startswith("Left") else "R"
                if s in pose["pies"]:
                    self._ik(s, pos[n], Gp, pose["pies"][s], pose.get("rodilla", {}).get(s), D)
            G[n] = Gp @ D.get(n, Matrix.Identity(3))
        out = {}
        for n in self.orden:
            p = self.padre[n]
            Gp = G[p] if p else Matrix.Identity(3)
            Dl = Gp.inverted() @ G[n]
            L = self.rest[n].inverted() @ Dl @ self.rest[n]
            out[n] = L.to_quaternion()
        raiz = self.orden[0]
        loc = self.rest[raiz].inverted() @ T
        self.ult = (dict(pos), dict(G), Vector(T))
        return out, loc

    def muestra(self, fn, t):
        self.resolver(fn(t))
        return self.ult

    def _ik(self, s, H, Gpel, pie, polo, D):
        A, Gf = pie
        A = Vector(A)
        l1, l2 = self.l1[s], self.l2[s]
        d = A - H; L = d.length
        L = min(L, (l1 + l2) * 0.9995); dn = d.normalized()
        a = (l1*l1 - l2*l2 + L*L) / (2*L); h = math.sqrt(max(l1*l1 - a*a, 0))
        pv = Vector(polo) if polo is not None else (Gf @ Vector((0, -1, 0)))
        pv = pv - dn * pv.dot(dn)
        pv = pv.normalized() if pv.length > 1e-6 else Vector((0, -1, 0))
        K = H + dn*a + pv*h
        A2 = H + dn*L
        u1 = (K - H).normalized(); u2 = (A2 - K).normalized()
        th, sh, ft = PIERNAS[s]
        def marco(y, x):
            x = (x - y * x.dot(y)).normalized(); z = x.cross(y)
            return Matrix((x, y, z)).transposed()
        x_n = u1.cross(u2)
        if x_n.length < 1e-4: x_n = pv.cross(u1)
        x_n = x_n.normalized()
        def rest_marco(n):
            y = (self.cola[n] - self.cab[n]).normalized()
            return marco(y, Vector((1, 0, 0)))
        Gth = marco(u1, x_n) @ rest_marco(th).inverted()
        Gsh = marco(u2, x_n) @ rest_marco(sh).inverted()
        D[th] = Gpel.inverted() @ Gth
        D[sh] = Gth.inverted() @ Gsh
        D[ft] = Gsh.inverted() @ Gf

    def grabar(self, nombre, fn, cuadros, fps=30, ciclo=True, efectos=None):
        """fn(t en [0,1)) -> pose. Crea una acción con un cuadro clave por cuadro."""
        arm = self.arm
        act = bpy.data.actions.new(nombre); act.use_fake_user = True
        if arm.animation_data is None: arm.animation_data_create()
        arm.animation_data.action = act
        pb = arm.pose.bones
        for b in pb: b.rotation_mode = "QUATERNION"
        n = cuadros + (1 if ciclo else 0)
        snaps = []
        for i in range(n):
            t = (i / cuadros) % 1.0 if ciclo else i / max(cuadros - 1, 1)
            if ciclo and i == cuadros: t = 0.0
            pose = fn(t)
            qs, loc = self.resolver(pose)
            esc = pose.get("escala", {})
            for nb in self.orden:
                if nb.startswith(("Lengua", "Prop")):
                    e = esc.get(nb, 1.0); pb[nb].scale = (e, e, e); pb[nb].keyframe_insert("scale", frame=i + 1)
            for nb, q in qs.items():
                bb = pb[nb]
                if i > 0:  # continuidad del cuaternión
                    prev = bb.rotation_quaternion
                    if prev.dot(q) < 0: q = -q
                bb.rotation_quaternion = q
                bb.keyframe_insert("rotation_quaternion", frame=i + 1)
            pb[self.orden[0]].location = loc
            pb[self.orden[0]].keyframe_insert("location", frame=i + 1)
            snaps.append(self.ult)
        self._efectos(pb, fn, snaps, cuadros, n, efectos or [])
        for fc in getattr(act, "fcurves", []):
            for k in fc.keyframe_points: k.interpolation = "LINEAR"
        arm.animation_data.action = None
        return act

    def _efectos(self, pb, fn, snaps, cuadros, n, efectos):
        import fx
        fxs = [b for b in self.orden if b.startswith("FX_")]
        if not fxs: return
        for e in efectos: e.preparar(self, fn, snaps, cuadros)
        prev = {}
        for i in range(n):
            tr = {}
            for e in efectos: tr.update(e.cuadro(i, cuadros, snaps))
            T = snaps[i][2]; Gr = snaps[i][1].get(self.orden[0])
            for b in fxs:
                if b in tr:
                    P, Q, S = tr[b]
                    loc, q, S = fx.canales(self, b, P, Q, S, T, Gr)
                elif i not in (0, n - 1):
                    continue
                else:
                    loc, q, S = Vector((0, 0, 0)), Quaternion(), fx.OCULTO
                bb = pb[b]
                if b in prev and prev[b].dot(q) < 0: q = -q
                prev[b] = q
                bb.location = loc; bb.rotation_quaternion = q; bb.scale = (S, S, S)
                bb.keyframe_insert("location", frame=i + 1)
                bb.keyframe_insert("rotation_quaternion", frame=i + 1)
                bb.keyframe_insert("scale", frame=i + 1)

def suave(x):
    return x*x*(3 - 2*x)

def interp_poses(claves, t):
    """claves: [(t, dict de parámetros)] -> dict interpolado con suavizado."""
    for (t0, a), (t1, b) in zip(claves, claves[1:]):
        if t0 <= t <= t1:
            u = suave((t - t0) / max(t1 - t0, 1e-6))
            out = {}
            for k in set(a) | set(b):
                va, vb = a.get(k, b.get(k)), b.get(k, a.get(k))
                if isinstance(va, (tuple, list)):
                    out[k] = tuple(x + (y - x)*u for x, y in zip(va, vb))
                else:
                    out[k] = va + (vb - va)*u
            return out
    return dict(claves[-1][1])
