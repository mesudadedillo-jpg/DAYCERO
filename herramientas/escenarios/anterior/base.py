"""Piezas básicas para armar escenarios con Blender (bpy): cajas, cilindros y textos, agrupados por material.

Cada pieza se apunta en un grupo (piso, muros, techo, muebles…). Al final cada grupo se une en una malla por
material y se llama «grupo_material», igual que las piezas del mapa que ya están en la página. El grupo «techo»
lo esconde el visor para ver desde arriba. Las partes que se animan (puertas, cortinas, rejas) quedan sueltas.
Medidas en metros, Z hacia arriba, el frente del escenario mira hacia -Y.
"""
import math, os
import bpy, bmesh
import texturas
from mathutils import Vector, Euler, Matrix

# material: (color RGB 0..1, rugosidad, metal, transparencia, emisión)
MATS = {
    "loseta": ((0.62, 0.62, 0.6), 0.55, 0, 1, 0), "loseta_oscura": ((0.33, 0.34, 0.35), 0.6, 0, 1, 0),
    "pared": ((0.78, 0.77, 0.72), 0.9, 0, 1, 0), "pared_gris": ((0.55, 0.57, 0.58), 0.85, 0, 1, 0),
    "zoclo": ((0.22, 0.28, 0.34), 0.6, 0, 1, 0), "concreto": ((0.5, 0.5, 0.48), 0.95, 0, 1, 0),
    "concreto_oscuro": ((0.3, 0.3, 0.29), 0.95, 0, 1, 0), "asfalto": ((0.12, 0.12, 0.13), 0.95, 0, 1, 0),
    "pintura_blanca": ((0.85, 0.85, 0.82), 0.7, 0, 1, 0), "pintura_amarilla": ((0.85, 0.65, 0.1), 0.7, 0, 1, 0),
    "techo": ((0.7, 0.7, 0.68), 0.9, 0, 1, 0), "luz": ((1.0, 0.98, 0.92), 0.4, 0, 1, 3.0),
    "lamina": ((0.52, 0.54, 0.56), 0.45, 0.8, 1, 0), "lamina_oxido": ((0.42, 0.27, 0.17), 0.8, 0.4, 1, 0),
    "acero": ((0.6, 0.62, 0.64), 0.35, 1.0, 1, 0), "fierro": ((0.05, 0.05, 0.06), 0.5, 0.8, 1, 0),
    "aluminio": ((0.75, 0.76, 0.78), 0.3, 1.0, 1, 0), "cromo": ((0.85, 0.85, 0.87), 0.15, 1.0, 1, 0),
    "vidrio": ((0.6, 0.75, 0.8), 0.05, 0, 0.3, 0), "vidrio_esmerilado": ((0.85, 0.9, 0.92), 0.4, 0, 0.6, 0),
    "madera": ((0.45, 0.29, 0.16), 0.7, 0, 1, 0), "madera_clara": ((0.72, 0.55, 0.36), 0.7, 0, 1, 0),
    "negro": ((0.03, 0.03, 0.035), 0.5, 0, 1, 0), "cubierta_negra": ((0.02, 0.02, 0.025), 0.25, 0, 1, 0),
    "plastico_blanco": ((0.88, 0.88, 0.86), 0.5, 0, 1, 0), "plastico_gris": ((0.4, 0.41, 0.43), 0.55, 0, 1, 0),
    "plastico_rojo": ((0.65, 0.08, 0.07), 0.5, 0, 1, 0), "plastico_azul": ((0.1, 0.25, 0.55), 0.5, 0, 1, 0),
    "plastico_verde": ((0.12, 0.38, 0.18), 0.6, 0, 1, 0), "plastico_naranja": ((0.9, 0.4, 0.07), 0.5, 0, 1, 0),
    "goma": ((0.06, 0.06, 0.06), 0.85, 0, 1, 0), "tela_blanca": ((0.9, 0.9, 0.88), 0.95, 0, 1, 0),
    "tela_azul": ((0.18, 0.25, 0.42), 0.95, 0, 1, 0), "papel": ((0.92, 0.9, 0.84), 0.95, 0, 1, 0),
    "pasto": ((0.24, 0.34, 0.15), 0.95, 0, 1, 0), "tierra": ((0.33, 0.26, 0.18), 0.95, 0, 1, 0),
    "sangre": ((0.3, 0.02, 0.03), 0.3, 0, 1, 0), "biomasa": ((0.12, 0.04, 0.05), 0.35, 0, 1, 0),
    "pantalla": ((0.05, 0.12, 0.16), 0.2, 0, 1, 0.4), "aceite": ((0.04, 0.035, 0.03), 0.15, 0, 1, 0),
}
MATS.update({
    "ladrillo": ((1, 1, 1), 0.9, 0, 1, 0), "azulejo": ((1, 1, 1), 0.3, 0, 1, 0),
    "metal_casillero": ((1, 1, 1), 0.45, 0.6, 1, 0), "pared_azul": ((1, 1, 1), 0.85, 0, 1, 0),
    "plastico_amarillo": ((0.85, 0.65, 0.1), 0.5, 0, 1, 0), "tela_roja": ((0.45, 0.06, 0.06), 0.95, 0, 1, 0),
    "carton": ((0.55, 0.42, 0.27), 0.95, 0, 1, 0), "piel_maniqui": ((0.8, 0.7, 0.6), 0.6, 0, 1, 0),
    "verde_salida": ((0.05, 0.6, 0.15), 0.4, 0, 1, 2.0), "rojo_luz": ((0.9, 0.05, 0.02), 0.4, 0, 1, 2.0),
    "follaje": ((0.16, 0.28, 0.12), 0.9, 0, 1, 0),
    "corcho": ((0.6, 0.42, 0.25), 0.95, 0, 1, 0), "pizarron": ((0.9, 0.91, 0.92), 0.15, 0, 1, 0),
    "pizarron_verde": ((0.1, 0.22, 0.16), 0.8, 0, 1, 0), "plastico_beige": ((0.78, 0.74, 0.64), 0.5, 0, 1, 0),
    "plumon_azul": ((0.02, 0.05, 0.45), 0.5, 0, 1, 0), "plumon_rojo": ((0.5, 0.02, 0.02), 0.5, 0, 1, 0),
})
# texturas procedurales (color + relieve); los materiales con textura usan color blanco y la imagen da el tono
CARPETA_TEX = os.environ.get("TEX_ESC", "/home/claude/out/tex_esc")
TEX = texturas.generar(CARPETA_TEX)
for _n in TEX:
    if _n in MATS:
        c, rug, met, alfa, emi = MATS[_n]
        MATS[_n] = ((1, 1, 1), rug, met, alfa, emi)
# los libros de la biblioteca: lomos de colores
for i, c in enumerate([(0.5, 0.1, 0.1), (0.12, 0.2, 0.45), (0.15, 0.35, 0.2), (0.6, 0.45, 0.15), (0.3, 0.15, 0.35), (0.75, 0.72, 0.65), (0.1, 0.1, 0.12)]):
    MATS[f"libro{i}"] = (c, 0.8, 0, 1, 0)

_mat_cache = {}
def material(nombre):
    if nombre in _mat_cache: return _mat_cache[nombre]
    col, rug, met, alfa, emi = MATS[nombre]
    m = bpy.data.materials.new(nombre)
    m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*col, 1)
    b.inputs["Roughness"].default_value = rug
    b.inputs["Metallic"].default_value = met
    if alfa < 1:
        b.inputs["Alpha"].default_value = alfa
        m.blend_method = "BLEND" if hasattr(m, "blend_method") else None
        try: m.surface_render_method = "BLENDED"
        except Exception: pass
    if emi:
        b.inputs["Emission Color"].default_value = (*col, 1)
        b.inputs["Emission Strength"].default_value = emi
    if nombre in TEX:
        rc, rn, _ = TEX[nombre]
        nt = m.node_tree
        ic = nt.nodes.new("ShaderNodeTexImage"); ic.image = bpy.data.images.load(rc, check_existing=True)
        nt.links.new(ic.outputs["Color"], b.inputs["Base Color"])
        im = nt.nodes.new("ShaderNodeTexImage"); im.image = bpy.data.images.load(rn, check_existing=True)
        im.image.colorspace_settings.name = "Non-Color"
        nm = nt.nodes.new("ShaderNodeNormalMap"); nm.inputs["Strength"].default_value = 1.0
        nt.links.new(im.outputs["Color"], nm.inputs["Color"])
        nt.links.new(nm.outputs["Normal"], b.inputs["Normal"])
    _mat_cache[nombre] = m
    return m


def limpiar():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    _mat_cache.clear()


class Escenario:
    def __init__(self, nombre):
        self.nombre = nombre
        self.grupos = {}        # grupo -> material -> [bmesh]
        self.sueltos = []       # objetos animados
        self.T = Matrix.Identity(4)   # transformación actual (ver en())

    def en(self, x=0, y=0, z=0, rz=0, espejo=False):
        """Contexto para armar una pieza en otra posición/giro: with E.en(10, 0, 4, 90): kit.salon(E, ...).
        espejo=True refleja en X (el salón 407 es el 503 «al revés»)."""
        E = self
        class _Ctx:
            def __enter__(s):
                s.prev = E.T.copy()
                M = Matrix.Translation(Vector((x, y, z))) @ Matrix.Rotation(math.radians(rz), 4, "Z")
                if espejo: M = M @ Matrix.Diagonal((-1, 1, 1, 1))
                E.T = E.T @ M
                return E
            def __exit__(s, *a):
                E.T = s.prev
        return _Ctx()

    # ---- piezas
    def _bm(self, grupo, mat):
        g = self.grupos.setdefault(grupo, {})
        if mat not in g: g[mat] = bmesh.new()
        return g[mat]

    def caja(self, grupo, mat, tam, pos, rot=(0, 0, 0), bisel=0.0):
        bm = self._bm(grupo, mat)
        M = self.T @ Matrix.Translation(Vector(pos)) @ Euler([math.radians(a) for a in rot]).to_matrix().to_4x4() @ Matrix.Diagonal((*tam, 1))
        r = bmesh.ops.create_cube(bm, size=1.0, matrix=M)
        return r

    def cilindro(self, grupo, mat, r, alto, pos, rot=(0, 0, 0), lados=12, r2=None):
        bm = self._bm(grupo, mat)
        M = self.T @ Matrix.Translation(Vector(pos)) @ Euler([math.radians(a) for a in rot]).to_matrix().to_4x4()
        bmesh.ops.create_cone(bm, cap_ends=True, segments=lados, radius1=r, radius2=r if r2 is None else r2, depth=alto, matrix=M)

    def esfera(self, grupo, mat, r, pos, esc=(1, 1, 1)):
        bm = self._bm(grupo, mat)
        M = self.T @ Matrix.Translation(Vector(pos)) @ Matrix.Diagonal((*esc, 1))
        bmesh.ops.create_uvsphere(bm, u_segments=10, v_segments=6, radius=r, matrix=M)

    def entre(self, grupo, mat, a, b, grosor, alto=None):
        """Caja de A a B (vigas, barandales, líneas del piso)."""
        a, b = Vector(a), Vector(b)
        d = b - a
        L = d.length
        yaw = math.degrees(math.atan2(d.y, d.x))
        pitch = -math.degrees(math.atan2(d.z, math.hypot(d.x, d.y)))
        self.caja(grupo, mat, (L, grosor, alto or grosor), (a + b)/2, (0, pitch, yaw))

    def texto(self, grupo, mat, txt, pos, tam=0.3, rot=(90, 0, 0), grosor=0.01):
        bpy.ops.object.text_add(location=pos, rotation=[math.radians(a) for a in rot])
        ob = bpy.context.object
        ob.data.body = txt; ob.data.size = tam; ob.data.extrude = grosor
        ob.data.align_x = "CENTER"; ob.data.align_y = "CENTER"
        bpy.ops.object.convert(target="MESH")
        bm = self._bm(grupo, mat)
        me = ob.data
        me.transform(self.T @ ob.matrix_world)
        bm.from_mesh(me)
        bpy.data.objects.remove(ob)

    # ---- cuarto: piso, cuatro muros con huecos y techo con lámparas
    def cuarto(self, ancho, fondo, alto, huecos=(), piso="loseta", pared="pared", techo=True, lamparas=(2, 3), zoclo="zoclo"):
        """huecos: (muro "N"|"S"|"E"|"O", centro, ancho, base, alto, tipo "puerta"|"ventana"). N = fondo (+Y)."""
        self.caja("piso", piso, (ancho, fondo, 0.1), (0, 0, -0.05))
        e = 0.2
        muros = {"S": ((-ancho/2, ancho/2), -fondo/2, "x"), "N": ((-ancho/2, ancho/2), fondo/2, "x"),
                 "O": ((-fondo/2, fondo/2), -ancho/2, "y"), "E": ((-fondo/2, fondo/2), ancho/2, "y")}
        for lado, ((a0, a1), fijo, eje) in muros.items():
            hs = sorted([h for h in huecos if h[0] == lado], key=lambda h: h[1])
            cur = a0
            def bloque(s0, s1, z0, z1, mat=pared):
                if s1 - s0 < 0.01 or z1 - z0 < 0.01: return
                c = ((s0 + s1)/2, fijo) if eje == "x" else (fijo, (s0 + s1)/2)
                t = (s1 - s0, e, z1 - z0) if eje == "x" else (e, s1 - s0, z1 - z0)
                self.caja("muros", mat, t, (c[0], c[1], (z0 + z1)/2))
            for (_, cen, w, base, h, tipo) in hs:
                s0, s1 = cen - w/2, cen + w/2
                bloque(cur, s0, 0, alto); bloque(s0, s1, 0, base); bloque(s0, s1, base + h, alto)
                if tipo == "ventana":
                    c = ((s0 + s1)/2, fijo) if eje == "x" else (fijo, (s0 + s1)/2)
                    t = (w, 0.02, h) if eje == "x" else (0.02, w, h)
                    self.caja("ventanas", "vidrio", t, (c[0], c[1], base + h/2))
                    for k in range(int(w // 1.2) + 2):    # marcos
                        s = s0 + min(k*1.2, w)
                        cc = (s, fijo) if eje == "x" else (fijo, s)
                        tt = (0.05, 0.08, h) if eje == "x" else (0.08, 0.05, h)
                        self.caja("ventanas", "aluminio", tt, (cc[0], cc[1], base + h/2))
                    for z in (base, base + h):
                        tt = (w, 0.09, 0.05) if eje == "x" else (0.09, w, 0.05)
                        self.caja("ventanas", "aluminio", tt, (c[0], c[1], z))
                cur = s1
            bloque(cur, a1, 0, alto)
            if zoclo:
                L = a1 - a0
                c = ((a0 + a1)/2, fijo - math.copysign(0.105, fijo)) if eje == "x" else (fijo - math.copysign(0.105, fijo), (a0 + a1)/2)
                t = (L, 0.01, 0.12) if eje == "x" else (0.01, L, 0.12)
                self.caja("muros", zoclo, t, (c[0], c[1], 0.06))
        if techo:
            self.caja("techo", "techo", (ancho, fondo, 0.08), (0, 0, alto + 0.04))
            nx, ny = lamparas
            for i in range(nx):
                for j in range(ny):
                    x = -ancho/2 + ancho*(i + 0.5)/nx; y = -fondo/2 + fondo*(j + 0.5)/ny
                    self.caja("techo", "aluminio", (1.24, 0.34, 0.05), (x, y, alto - 0.02))
                    self.caja("techo", "luz", (1.18, 0.28, 0.02), (x, y, alto - 0.05))

    # ---- objeto animado suelto
    def suelto(self, nombre, construir, origen=(0, 0, 0)):
        """construir(esc_temp) arma la pieza con la misma API; queda como un objeto aparte con su origen."""
        tmp = Escenario(nombre)
        construir(tmp)
        obs = tmp._unir(prefijo=nombre)
        bpy.ops.object.empty_add(location=origen)
        raiz = bpy.context.object
        raiz.name = nombre
        for o in obs:
            o.parent = raiz
            o.matrix_parent_inverse = raiz.matrix_world.inverted()
        self.sueltos.append(raiz)
        return raiz

    def _unir(self, prefijo=None):
        obs = []
        for grupo, porMat in self.grupos.items():
            for mat, bm in porMat.items():
                nombre = f"{prefijo or grupo}_{mat}" if not prefijo else f"{prefijo}_{grupo}_{mat}"
                me = bpy.data.meshes.new(nombre)
                bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
                uvs_en_caja(bm, TEX[mat][2] if mat in TEX else 1.0)
                bm.to_mesh(me); bm.free()
                me.materials.append(material(mat))
                ob = bpy.data.objects.new(nombre, me)
                bpy.context.scene.collection.objects.link(ob)
                obs.append(ob)
        self.grupos = {}
        return obs

    def terminar(self):
        obs = self._unir()
        for o in obs:
            for p in o.data.polygons: p.use_smooth = False
        return obs + self.sueltos


def uvs_en_caja(bm, escala):
    """UV por proyección en caja en coordenadas del mundo: la textura mide `escala` metros en todas las caras."""
    bm.normal_update()
    capa = bm.loops.layers.uv.verify()
    for f in bm.faces:
        n = f.normal
        ax = max(range(3), key=lambda k: abs(n[k]))
        for l in f.loops:
            c = l.vert.co
            if ax == 0: u, v = (c.y if n.x > 0 else -c.y), c.z
            elif ax == 1: u, v = (-c.x if n.y > 0 else c.x), c.z
            else: u, v = c.x, (c.y if n.z > 0 else -c.y)
            l[capa].uv = (u / escala, v / escala)


def animar_objeto(ob, accion, claves, ruta="rotation_euler", fps=30):
    """claves: [(segundos, valor (tupla))]."""
    ob.animation_data_create()
    act = bpy.data.actions.new(accion)
    ob.animation_data.action = act
    for t, v in claves:
        setattr(ob, ruta, v)
        ob.keyframe_insert(ruta, frame=1 + round(t*fps))
    bpy.context.scene.frame_end = max(bpy.context.scene.frame_end, 1 + round(claves[-1][0]*fps))
    return act


def exportar_glb(ruta, objetos):
    bpy.ops.object.select_all(action="DESELECT")
    for o in objetos:
        o.select_set(True)
        for c in o.children_recursive: c.select_set(True)
    bpy.ops.export_scene.gltf(filepath=ruta, export_format="GLB", use_selection=True, export_animations=True,
                              export_animation_mode="ACTIONS", export_yup=True, export_apply=True)


LIMITE_ROBLOX = 18000   # Roblox acepta hasta 20 000 triángulos por MeshPart; dejamos margen


def _tris(o):
    return sum(len(p.vertices) - 2 for p in o.data.polygons)


def partir_grandes(objetos, limite=LIMITE_ROBLOX):
    """Parte en franjas (por la posición de cada cara a lo largo de su eje más largo) las mallas que pasan el
    límite de Roblox. No separa pieza por pieza, para no crear miles de objetos. Devuelve la lista nueva."""
    import math as _m
    salida = []
    for o in objetos:
        if o.type != "MESH" or _tris(o) <= limite:
            salida.append(o); continue
        me = o.data
        cs = [p.center for p in me.polygons]
        eje = max(range(3), key=lambda k: max(c[k] for c in cs) - min(c[k] for c in cs))
        orden = sorted(range(len(me.polygons)), key=lambda i: cs[i][eje])
        n = _m.ceil(_tris(o) / limite) + 1
        tam = _m.ceil(len(orden) / n)
        nombre = o.name
        trozos = [o]
        for k in range(n - 1, 0, -1):
            base_ob = trozos[0]
            # marca las caras del último trozo en el objeto que queda y sepáralas
            bpy.ops.object.select_all(action="DESELECT")
            base_ob.select_set(True); bpy.context.view_layer.objects.active = base_ob
            md = base_ob.data
            centros = sorted(((p.center[eje], p.index) for p in md.polygons))
            corte = set(i for _, i in centros[-tam:]) if k == n - 1 else set(i for _, i in centros[len(centros) - tam:])
            for v in md.vertices: v.select = False
            for e in md.edges: e.select = False
            for p in md.polygons:
                p.select = p.index in corte
                if p.select:
                    for vi in p.vertices: md.vertices[vi].select = True
            bpy.context.tool_settings.mesh_select_mode = (False, False, True)
            bpy.ops.object.mode_set(mode="EDIT")
            bpy.ops.mesh.separate(type="SELECTED")
            bpy.ops.object.mode_set(mode="OBJECT")
            nuevos = [x for x in bpy.context.selected_objects if x is not base_ob]
            trozos += nuevos
        for i, x in enumerate(trozos):
            x.name = f"{nombre}_{i + 1}"
            salida.append(x)
    return salida


def exportar_fbx(ruta, objetos):
    """Para Roblox: sin animaciones, una malla por material (cada una sale como MeshPart).
    Las que pasan de 18 000 triángulos se parten antes de exportar."""
    objetos = partir_grandes(list(objetos))
    bpy.ops.object.select_all(action="DESELECT")
    for o in objetos:
        o.select_set(True)
        for c in o.children_recursive: c.select_set(True)
    bpy.ops.export_scene.fbx(filepath=ruta, use_selection=True, object_types={"MESH", "EMPTY"}, bake_anim=False,
                             apply_scale_options="FBX_SCALE_ALL", axis_forward="-Z", axis_up="Y")


def contar_caras(objetos):
    n = 0
    for o in objetos:
        for x in [o] + list(o.children_recursive):
            if x.type == "MESH": n += sum(len(p.vertices) - 2 for p in x.data.polygons)
    return n
