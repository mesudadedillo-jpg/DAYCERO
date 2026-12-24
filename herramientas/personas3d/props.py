"""Piezas sencillas para los efectos de los ataques (estelas, chispas, polvo)."""
import bpy, bmesh, math
import numpy as np
from mathutils import Vector, Matrix
from material import simple

def V(*a): return np.array(a, float)
def marco_mano(J, lado):
    sx = 1 if lado == "L" else -1
    w0, d0 = np.array(J["muneca_" + lado]), np.array(J["dedos_" + lado])
    u = d0 - w0; u /= np.linalg.norm(u)
    afuera = V(sx, 0, 0); n = -(afuera - u * (afuera @ u)); n /= np.linalg.norm(n)   # palma hacia el muslo
    w = np.cross(u, n)
    if w[1] > 0: w = -w                                                             # pulgar al frente (-Y)
    return w0, u, n, w


MATS = {}
def mat(nombre, *a, **k):
    if nombre not in MATS: MATS[nombre] = simple(nombre, *a, **k)
    return MATS[nombre]

def M_cache():
    MATS.clear()

PAL = {
    "acero": ((0.55, 0.56, 0.58), 0.35, 1.0), "acero_viejo": ((0.38, 0.37, 0.36), 0.6, 0.9), "cromo": ((0.8, 0.8, 0.82), 0.15, 1.0),
    "cinta": ((0.02, 0.02, 0.022), 0.45, 0.0), "cinta_canela": ((0.62, 0.45, 0.25), 0.5, 0.0), "negro": ((0.02, 0.02, 0.025), 0.5, 0.0),
    "plastico_negro": ((0.03, 0.03, 0.035), 0.35, 0.0), "rojo": ((0.6, 0.03, 0.03), 0.35, 0.0), "blanco": ((0.88, 0.88, 0.86), 0.5, 0.0),
    "madera": ((0.42, 0.26, 0.13), 0.7, 0.0), "amarillo": ((0.95, 0.72, 0.08), 0.5, 0.0), "verde": ((0.15, 0.4, 0.18), 0.5, 0.0),
    "polietileno": ((0.86, 0.86, 0.8), 0.55, 0.0), "azul_correa": ((0.08, 0.2, 0.6), 0.7, 0.0), "papel": ((0.93, 0.92, 0.86), 0.8, 0.0),
    "libro_rojo": ((0.5, 0.06, 0.06), 0.6, 0.0), "libro_azul": ((0.1, 0.18, 0.4), 0.6, 0.0), "libro_verde": ((0.12, 0.3, 0.18), 0.6, 0.0),
    "oxido": ((0.33, 0.15, 0.06), 0.85, 0.3), "goma": ((0.04, 0.04, 0.04), 0.9, 0.0), "gris": ((0.35, 0.36, 0.38), 0.6, 0.0),
    "naranja": ((0.9, 0.38, 0.06), 0.5, 0.0), "biomasa": ((0.05, 0.025, 0.03), 0.25, 0.0), "lapiz": ((0.95, 0.72, 0.1), 0.6, 0.0),
    "rosa": ((0.92, 0.5, 0.55), 0.6, 0.0), "laton": ((0.75, 0.6, 0.25), 0.3, 1.0), "tela_gris": ((0.3, 0.31, 0.33), 0.9, 0.0),
    "trapo": ((0.55, 0.52, 0.45), 0.95, 0.0), "hueso": ((0.86, 0.8, 0.66), 0.45, 0.0), "lengua": ((0.33, 0.06, 0.08), 0.35, 0.0), "vidrio_lente": ((0.7, 0.8, 0.9), 0.05, 0.0),
}
def m(nombre):
    if nombre == "led": return mat("led", (0.2, 0.55, 1.0), 0.3, 0.0, emision=(0.25, 0.6, 1.0, 12.0))
    if nombre == "ojo_rojo": return mat("ojo_rojo", (0.9, 0.05, 0.03), 0.3, 0.0, emision=(1.0, 0.06, 0.03, 9.0))
    if nombre == "acido": return mat("acido", (0.6, 0.85, 0.1), 0.15, 0.0, emision=(0.6, 0.9, 0.05, 2.0))
    if nombre == "gas": return mat("gas", (0.85, 0.75, 0.2), 0.3, 0.0, emision=(0.9, 0.75, 0.15, 1.5))
    if nombre == "vidrio": return mat("vidrio", (0.75, 0.85, 0.9), 0.05, 0.0, alfa=0.3)
    if nombre == "membrana": return mat("membrana", (0.5, 0.55, 0.3), 0.2, 0.0, alfa=0.55)
    c, r, me = PAL[nombre]
    return mat(nombre, c, r, me)

class Pieza:
    """Malla rígida armada con primitivas en coordenadas locales y colocada con una matriz."""
    def __init__(self, nombre, hueso):
        self.nombre, self.hueso = nombre, hueso
        self.bm = bmesh.new(); self.mats = []

    def _mat_idx(self, mt):
        if mt not in self.mats: self.mats.append(mt)
        return self.mats.index(mt)

    def _add(self, me, mt, M):
        tmp = bmesh.new(); tmp.from_mesh(me); bmesh.ops.transform(tmp, matrix=M, verts=tmp.verts)
        idx = self._mat_idx(mt)
        for f in tmp.faces: f.material_index = idx; f.smooth = True
        me2 = bpy.data.meshes.new("t"); tmp.to_mesh(me2); tmp.free()
        self.bm.from_mesh(me2); bpy.data.meshes.remove(me2); bpy.data.meshes.remove(me)

    def cara(self, pts, mt, M=Matrix()):
        me = bpy.data.meshes.new("q"); b = bmesh.new()
        vs = [b.verts.new(Vector(q)) for q in pts]
        b.faces.new(vs)
        b.to_mesh(me); b.free(); self._add(me, mt, M)

    def caja(self, c, d, mt, M=Matrix(), bisel=0.0):
        me = bpy.data.meshes.new("c"); b = bmesh.new()
        bmesh.ops.create_cube(b, size=1.0)
        bmesh.ops.scale(b, vec=Vector(d), verts=b.verts)
        if bisel > 0:
            bmesh.ops.bevel(b, geom=list(b.edges), offset=bisel, segments=2, affect="EDGES", profile=0.5)
        bmesh.ops.translate(b, vec=Vector(c), verts=b.verts)
        b.to_mesh(me); b.free(); self._add(me, mt, M)

    def cil(self, a, bb, r, mt, M=Matrix(), segs=20, r2=None, tapa=True):
        a, bb = Vector(a), Vector(bb); d = bb - a; L = d.length
        me = bpy.data.meshes.new("y"); b = bmesh.new()
        bmesh.ops.create_cone(b, cap_ends=tapa, cap_tris=False, segments=segs, radius1=r, radius2=(r if r2 is None else r2), depth=L)
        R = Vector((0, 0, 1)).rotation_difference(d.normalized()).to_matrix().to_4x4()
        bmesh.ops.transform(b, matrix=Matrix.Translation((a + bb) / 2) @ R, verts=b.verts)
        b.to_mesh(me); b.free(); self._add(me, mt, M)

    def esfera(self, c, r, mt, esc=(1, 1, 1), M=Matrix(), segs=16):
        me = bpy.data.meshes.new("e"); b = bmesh.new()
        bmesh.ops.create_uvsphere(b, u_segments=segs, v_segments=max(6, segs // 2), radius=r)
        bmesh.ops.scale(b, vec=Vector(esc), verts=b.verts)
        bmesh.ops.translate(b, vec=Vector(c), verts=b.verts)
        b.to_mesh(me); b.free(); self._add(me, mt, M)

    def toro(self, c, R, r, mt, eje=(0, 0, 1), M=Matrix(), segs=24, anillo=8):
        me = bpy.data.meshes.new("t"); b = bmesh.new()
        verts = []
        for i in range(segs):
            a = 2*math.pi*i/segs
            fila = []
            for j in range(anillo):
                bta = 2*math.pi*j/anillo
                p = Vector(((R + r*math.cos(bta))*math.cos(a), (R + r*math.cos(bta))*math.sin(a), r*math.sin(bta)))
                fila.append(b.verts.new(p))
            verts.append(fila)
        for i in range(segs):
            for j in range(anillo):
                b.faces.new((verts[i][j], verts[(i+1) % segs][j], verts[(i+1) % segs][(j+1) % anillo], verts[i][(j+1) % anillo]))
        Rm = Vector((0, 0, 1)).rotation_difference(Vector(eje).normalized()).to_matrix().to_4x4()
        bmesh.ops.transform(b, matrix=Matrix.Translation(Vector(c)) @ Rm, verts=b.verts)
        b.to_mesh(me); b.free(); self._add(me, mt, M)

    def prisma(self, pts2d, z0, z1, mt, M=Matrix()):
        """Extrusión de un polígono (en XY) entre z0 y z1."""
        me = bpy.data.meshes.new("p"); b = bmesh.new()
        abajo = [b.verts.new((x, y, z0)) for x, y in pts2d]; arriba = [b.verts.new((x, y, z1)) for x, y in pts2d]
        b.faces.new(list(reversed(abajo))); b.faces.new(arriba)
        n = len(pts2d)
        for i in range(n):
            b.faces.new((abajo[i], abajo[(i+1) % n], arriba[(i+1) % n], arriba[i]))
        b.to_mesh(me); b.free(); self._add(me, mt, M)

    def objeto(self):
        me = bpy.data.meshes.new(self.nombre); self.bm.to_mesh(me); self.bm.free()
        for mt in self.mats: me.materials.append(m(mt) if isinstance(mt, str) else mt)
        ob = bpy.data.objects.new(self.nombre, me); bpy.context.scene.collection.objects.link(ob)
        ob["hueso"] = self.hueso
        return ob

def marco_agarre(J, lado, caida=0.0):
    """Matriz con origen en el puño: Z = eje del mango (sale por el lado del pulgar), Y ~ hacia los nudillos.
    caida: 0 = mango atravesado (horizontal al frente); 1 = apunta hacia abajo."""
    w0, u, n, w = marco_mano({k: np.array(v) for k, v in J.items()}, lado)
    o = w0 + u*0.055 + n*0.028
    z = w*math.cos(caida*math.pi/2) + u*math.sin(caida*math.pi/2)
    Z = Vector(z).normalized(); X = Vector(n).normalized(); Y = Z.cross(X)
    R = Matrix((X, Y, Z)).transposed().to_4x4()
    return Matrix.Translation(Vector(o)) @ R

def marco_hueso(J, a, b, arriba=(0, -1, 0), punto=0.5):
    a, b = Vector(J[a]), Vector(J[b]); Z = (b - a).normalized()
    X = Vector(arriba).cross(Z).normalized(); Y = Z.cross(X)
    return Matrix.Translation(a.lerp(b, punto)) @ Matrix((X, Y, Z)).transposed().to_4x4()
