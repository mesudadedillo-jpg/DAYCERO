"""Clase Objeto: junta piezas, reparte la textura, hornea el desgaste y saca el .glb y el .fbx.

- Un objeto tiene nodos (cuerpo, puerta, helice_0…): son las partes que se mueven, con el nombre que usa la página.
- Dentro de un nodo se ponen piezas (geometria.py) con un material (materiales.py).
- Un molde es una pieza que se repite (un motor, una bolsa de papas): se pinta una vez y se copia, así alcanza la textura.
"""
import math, os, random
import bpy, bmesh
import numpy as np
from contextlib import contextmanager
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree
import geometria as G, materiales as Mt
from geometria import M


class Objeto:
    nombre = ''; u = 1.0; tex = 2048; tapadas = True        # u: tamaño típico en metros (escala rayones y mugre)
    anim = {}

    def __init__(s, sem=7):
        bpy.ops.wm.read_factory_settings(use_empty=True)
        s.nodos = {}; s.moldes = {}; s.inst = []; s.img = {}; s.T = Matrix.Identity(4); s.actual = None; s.r = random.Random(sem); s.dens = 1.0; s.proy = {}; s.transp = set(); s.modelar()

    # ---- armar
    @contextmanager
    def nodo(s, nombre, pos=(0, 0, 0)):
        if nombre not in s.nodos: s.nodos[nombre] = Vector(pos); s.inst.append(('@'+nombre, nombre, Matrix.Identity(4)))
        a, t = s.actual, s.T; s.actual, s.T = '@'+nombre, Matrix.Identity(4); s.moldes.setdefault(s.actual, [])
        yield s
        s.actual, s.T = a, t

    @contextmanager
    def parte(s, nombre, eje):
        """pieza que se mueve aparte. Se sigue modelando en las mismas coordenadas de donde se llama; eje: su punto de giro, en esas coordenadas"""
        base = Matrix.Translation(s.nodos[s.actual[1:]]) @ s.T; piv = s.nodos.get(nombre) or base @ Vector(eje)
        with s.nodo(nombre, piv): s.T = Matrix.Translation(-piv) @ base; yield s

    def copia(s, molde, nodo, m):
        """pone otra copia de un molde en un nodo ya creado; m: matriz en coordenadas del objeto"""
        s.inst.append((molde, nodo, Matrix.Translation(-s.nodos[nodo]) @ m))

    @contextmanager
    def molde(s, nombre, copias):
        """copias: matrices dentro del nodo actual (o {nodo: matriz})"""
        a, t, base = s.actual, s.T, s.T.copy(); s.moldes[nombre] = []
        if isinstance(copias, dict): s.inst += [(nombre, n, x) for n, x in copias.items()]
        else:       # un molde dentro de otro se repite en cada copia del de afuera
            s.inst += [(nombre, n, y @ base @ x) for m, n, y in list(s.inst) if m == a for x in copias]
        s.actual, s.T = nombre, Matrix.Identity(4)
        yield s
        s.actual, s.T = a, t

    @contextmanager
    def en(s, pos=(0, 0, 0), rot=(0, 0, 0), eje='z', esc=(1, 1, 1)):
        t = s.T; s.T = t @ M(pos, rot, eje, esc); yield s; s.T = t

    def pon(s, bm, mat, pos=(0, 0, 0), rot=(0, 0, 0), eje='z', dens=1.0, ang=38, az=None):
        cs = [v.co for v in bm.verts]; d = [max(c[k] for c in cs)-min(c[k] for c in cs) for k in range(3)]; o = sorted(range(3), key=lambda k: -d[k])
        az = s.r.random() if az is None else az; la = bm.verts.layers.float.new('azar'); lv = bm.verts.layers.float_vector.new('veta'); ld = bm.faces.layers.float.new('dens'); des = Vector((s.r.random()*7, s.r.random()*7, s.r.random()*7))
        for v in bm.verts: v[la] = az; v[lv] = Vector([v.co[k] for k in o])+des*s.u
        T = s.T @ M(pos, rot, eje); dn = dens*s.dens; L = bm.loops.layers.uv['uv']; C = bm.loops.layers.uv['calca']; cl = mat.split('|')[0]
        for f in bm.faces:
            f[ld] = dn; f.smooth = True
            for l in f.loops: l[L].uv = l[C].uv if cl in ('pantalla', 'resplandor', 'calcomania') else l[L].uv*dn
        bm.transform(T)
        if T.determinant() < 0: bmesh.ops.reverse_faces(bm, faces=bm.faces)
        me = bpy.data.meshes.new(mat); bm.to_mesh(me); bm.free(); me.set_sharp_from_angle(angle=math.radians(ang)); s.moldes[s.actual].append((mat, me))

    def al_piso(s, molde, cuales):
        """baja (o sube) esas copias del molde hasta que toquen el piso"""
        mios = [i for i, q in enumerate(s.inst) if q[0] == molde]; V = [v.co for _, me in s.moldes[molde] for v in me.vertices]
        for k in cuales: m, n, x = s.inst[mios[k]]; s.inst[mios[k]] = (m, n, Matrix.Translation((0, 0, -min((x @ v).z for v in V))) @ x)

    def centra(s, nodos, c):
        """pasa el punto de giro de esos nodos al punto c de su primera pieza"""
        for n in nodos:
            i = next(k for k, q in enumerate(s.inst) if q[1] == n and q[0][0] != '@'); p = s.inst[i][2] @ Vector(c); s.nodos[n] = s.nodos[n]+p
            s.inst = [(m, a, Matrix.Translation(-p) @ x) if a == n else (m, a, x) for m, a, x in s.inst]

    # atajos
    def caja(s, mat, tam, pos=(0, 0, 0), rot=(0, 0, 0), b=.004, seg=1, **k): s.pon(G.caja(tam, b, seg), mat, pos, rot, **k)
    def cil(s, mat, r, alto, pos=(0, 0, 0), eje='z', b=.002, lados=20, r2=None, rot=(0, 0, 0), **k): s.pon(G.cil(r, alto, b, lados, r2), mat, pos, rot, eje, **k)
    def tornillo(s, pos, eje='x', r=.005, mat='acero', h=.003):
        s.pon(G.torno([(0, h*.45), (r*.45, h*.45), (r*.5, h), (r*.85, h), (r, h*.5), (r, -h*.3)][::-1], 8), mat, pos, eje=eje)
    def remaches(s, nombre, copias, r=.004, mat='acero', h=.45, lados=9):
        """muchos remaches iguales. copias: [(posición, eje)] o matrices"""
        with s.molde(nombre, [c if isinstance(c, Matrix) else M(c[0], eje=c[1]) for c in copias]): s.pon(G.torno([(0, r*h), (r*.62, r*h*.82), (r, 0)][::-1], lados), mat, dens=.8, ang=70)
    def tornillos(s, nombre, copias, r=.004, mat='acero', h=.0025):
        with s.molde(nombre, [c if isinstance(c, Matrix) else M(c[0], eje=c[1]) for c in copias]): s.tornillo((0, 0, 0), 'z', r, mat, h)
    def tubo(s, mat, pts, r, lados=8, suave=1, **k):
        kk = {a: k.pop(a) for a in ('seccion', 'cerrado') if a in k}; s.pon(G.tubo(pts, r, lados, suave, **kk), mat, **k)
    def calca(s, mat, img, w, h, pos, rot=(0, 0, 0), eje='z', dens=2.0, fondo=None, **k):
        """letrero. Si la imagen es opaca es una etiqueta pegada (una hojita); si tiene partes transparentes se imprime directo sobre la pieza que está debajo"""
        if img not in s.transp or mat not in Mt.MAT: s.pon(G.placa(w, h), f'{mat}|{img}', pos, rot, eje, dens=dens, **k); return
        s.proy.setdefault((s.actual, mat), []).append(('plano', img, s.T @ M(pos, rot, eje), (w, h, fondo or max(.004, .16*max(w, h)))))

    def calca_cil(s, mat, img, r, a0, a1, z0, z1, lados=8, dens=1.6, **k):
        if img not in s.transp or mat not in Mt.MAT: s.pon(G.torno([(r, z0), (r, z1)], lados, a0, a1), f'{mat}|{img}', dens=dens, **k); return
        s.proy.setdefault((s.actual, mat), []).append(('cil', img, s.T.copy(), (r, a0, a1, z0, z1)))

    def imagen(s, clave, pil):
        """guarda una imagen de PIL (RGBA) para usarla como letrero"""
        a = np.asarray(pil.convert('RGBA'), dtype=np.float32)[::-1]/255; s.transp.discard(clave); a[..., 3].min() < .5 and s.transp.add(clave); im = bpy.data.images.new(clave, pil.width, pil.height, alpha=True); im.alpha_mode = 'CHANNEL_PACKED'; im.pixels.foreach_set(a.ravel()); im.update(); im.pack(); s.img[clave] = im

    # ---- terminar
    def _mundo(s, nodo, m): return Matrix.Translation(s.nodos[nodo]) @ m

    def cerrar(s):
        """une cada molde en una malla horneable y sus partes sueltas (vidrio, luces)"""
        sc = bpy.context.scene; s.obs = {}; s.sueltas = {}; prim = {}
        for m, n, x in s.inst: prim.setdefault(m, s._mundo(n, x))
        s.prim = prim; mats = {}; s.mats = mats
        for nom, partes in s.moldes.items():
            grupos = {}
            for mat, me in partes: grupos.setdefault('@' if mat.split('|')[0] in Mt.MAT else mat, []).append((mat, me))
            for g, ps in grupos.items():
                os_ = []
                for mat, me in ps:
                    if g == '@':
                        k = (mat, nom) if (nom, mat) in s.proy else mat
                        if k not in mats: mats[k] = Mt.construir(mat, s.u, s.img, [(t, im, s.prim[nom] @ x, q) for t, im, x, q in s.proy.get((nom, mat), [])])
                        me.materials.append(mats[k][0])
                    else: me.materials.append(Mt.suelto(mat, s.img))
                    ob = bpy.data.objects.new(nom, me); sc.collection.objects.link(ob); os_.append(ob)
                ob = s._une(os_, f'{nom}|{g}'); (s.obs if g == '@' else s.sueltas)[nom if g == '@' else (nom, g)] = ob
        if s.tapadas: s._quita_tapadas()
        for ob in list(s.obs.values())+list(s.sueltas.values()): s._normales(ob)

    @staticmethod
    def _une(os_, nombre):
        bpy.ops.object.select_all(action='DESELECT')
        for o in os_: o.select_set(True)
        bpy.context.view_layer.objects.active = os_[0]
        if len(os_) > 1: bpy.ops.object.join()
        o = os_[0]; o.name = nombre; return o

    @staticmethod
    def _normales(ob):
        mo = ob.modifiers.new('n', 'WEIGHTED_NORMAL'); mo.keep_sharp = True; mo.weight = 60; mo.mode = 'FACE_AREA'
        bpy.ops.object.select_all(action='DESELECT'); ob.select_set(True); bpy.context.view_layer.objects.active = ob; bpy.ops.object.modifier_apply(modifier='n')

    def _quita_tapadas(s):
        """borra las caras que quedan dentro de otra pieza del mismo nodo: nadie las ve y gastan textura (lo que tapa otro nodo se queda, porque al moverse se destapa)"""
        de = {}; [de.setdefault(m, n) for m, n, _ in s.inst]
        for nodo in dict.fromkeys(de.values()): s._tapadas_de({n: o for n, o in s.obs.items() if de[n] == nodo})

    def _tapadas_de(s, obs):
        V, F, bases = [], [], {}
        for n, ob in obs.items():
            bases[n] = len(F); b = len(V); X = s.prim[n]; V += [X @ v.co for v in ob.data.vertices]; F += [[b+i for i in p.vertices] for p in ob.data.polygons]
        bvh = BVHTree.FromPolygons(V, F); nor = [None]*len(F); rng = random.Random(3); eps = s.u*1e-4
        dirs = [Vector((rng.gauss(0, 1), rng.gauss(0, 1), rng.gauss(0, 1))).normalized() for _ in range(26)]
        for n, ob in obs.items():
            X = s.prim[n]; R = X.to_3x3(); quita = []; base = bases[n]
            for p in ob.data.polygons:
                N = (R @ p.normal).normalized(); pts = [X @ p.center]+[X @ (p.center.lerp(ob.data.vertices[i].co, .8)) for i in p.vertices]; visto = False
                for c in pts:
                    for d in dirs[:26 if c is pts[0] else 10]:
                        d = d if d.dot(N) > 0 else -d
                        h = bvh.ray_cast(c+N*eps, d)
                        if h[2] == base+p.index: h = bvh.ray_cast(h[0]+d*eps, d)      # cara curva: el rayo salió de atrás de sí misma
                        if h[0] is None or h[1].dot(d) < 0: visto = True; break
                    if visto: break
                if not visto: quita.append(p.index)
            s.quitadas = getattr(s, 'quitadas', 0)+len(quita)
            if quita:
                bm = bmesh.new(); bm.from_mesh(ob.data); bm.faces.ensure_lookup_table(); bmesh.ops.delete(bm, geom=[bm.faces[i] for i in quita], context='FACES'); bm.to_mesh(ob.data); bm.free()

    def desplegar(s, margen=.0022):
        bpy.ops.object.select_all(action='DESELECT'); obs = list(s.obs.values())
        for o in obs: o.select_set(True); o.data.uv_layers.active = o.data.uv_layers['uv']; o.data.uv_layers['uv'].active_render = True
        bpy.context.view_layer.objects.active = obs[0]; bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.select_all(action='SELECT')
        bpy.ops.uv.pack_islands(rotate=True, rotate_method='AXIS_ALIGNED', scale=True, margin_method='FRACTION', margin=margen, shape_method='AABB'); bpy.ops.object.mode_set(mode='OBJECT')

    def hornear(s, dst, muestras=10):
        """un solo objeto temporal con el primer ejemplar de cada molde en su lugar: así la mugre sabe qué tiene al lado"""
        os.makedirs(dst, exist_ok=True); sc = bpy.context.scene; cop = []
        for n, ob in s.obs.items():
            c = ob.copy(); c.data = ob.data.copy(); sc.collection.objects.link(c); c.matrix_world = s.prim[n]; cop.append(c)
        bpy.context.view_layer.update(); t = s._une(cop, 'horno')
        # las demás copias también tapan luz
        extra = []; vistos = set()
        for m, n, x in s.inst:
            if m not in s.obs: continue
            if m not in vistos: vistos.add(m); continue
            c = bpy.data.objects.new('tapa', s.obs[m].data); sc.collection.objects.link(c); c.matrix_world = s._mundo(n, x); extra.append(c)
        for o in list(s.obs.values())+list(s.sueltas.values()): o.hide_render = True
        sc.render.engine = 'CYCLES'; sc.cycles.samples = muestras; sc.cycles.use_denoising = False; sc.render.bake.margin = max(4, s.tex//170); sc.render.bake.margin_type = 'EXTEND'
        s.tx = {}
        for pase in ('color', 'orm', 'normal'):
            im = bpy.data.images.new(f'{s.nombre}_{pase}', s.tex, s.tex, alpha=False, float_buffer=False); im.colorspace_settings.name = 'sRGB' if pase == 'color' else 'Non-Color'
            for m, sal, fin in s.mats.values():
                nt = m.node_tree; nt.links.new(fin[pase], sal.inputs[0]); ti = nt.nodes.get('horno') or nt.nodes.new('ShaderNodeTexImage'); ti.name = 'horno'; ti.image = im; nt.nodes.active = ti
            bpy.ops.object.select_all(action='DESELECT'); t.select_set(True); bpy.context.view_layer.objects.active = t
            bpy.ops.object.bake(type='NORMAL' if pase == 'normal' else 'EMIT', use_clear=True)
            r = os.path.join(dst, f'{s.nombre}_{pase}.png'); im.filepath_raw = r; im.file_format = 'PNG'; im.save(); s.tx[pase] = r
        for o in extra+[t]: bpy.data.objects.remove(o)

    def _material_final(s, roblox=False):
        m = bpy.data.materials.new(s.nombre); m.use_nodes = True; nt = m.node_tree; b = nt.nodes['Principled BSDF']; m.use_backface_culling = True
        uv = nt.nodes.new('ShaderNodeUVMap'); uv.uv_map = 'uv'
        def tex(r, dato):
            t = nt.nodes.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(r, check_existing=True); t.image.colorspace_settings.name = 'Non-Color' if dato else 'sRGB'; nt.links.new(uv.outputs[0], t.inputs[0]); return t.outputs[0]
        nt.links.new(tex(s.tx['color'], 0), b.inputs['Base Color'])
        if roblox: nt.links.new(tex(s.tx['rugosidad'], 1), b.inputs['Roughness']); nt.links.new(tex(s.tx['metal'], 1), b.inputs['Metallic'])
        else: se = nt.nodes.new('ShaderNodeSeparateColor'); nt.links.new(tex(s.tx['orm'], 1), se.inputs[0]); nt.links.new(se.outputs[1], b.inputs['Roughness']); nt.links.new(se.outputs[2], b.inputs['Metallic'])
        nm = nt.nodes.new('ShaderNodeNormalMap'); nm.uv_map = 'uv'; nt.links.new(tex(s.tx['normal'], 1), nm.inputs['Color']); nt.links.new(nm.outputs[0], b.inputs['Normal']); return m

    def montar(s, roblox=False):
        """arma los nodos finales. En Roblox cada material va en su propia malla."""
        for o in getattr(s, 'final', []): bpy.data.objects.remove(o)
        sc = bpy.context.scene; mf = s._material_final(roblox); fin = []; listos = {}
        for ob in s.obs.values():
            ob.data.materials.clear(); ob.data.materials.append(mf)
            ob.data.polygons.foreach_set('material_index', [0]*len(ob.data.polygons))
        for n, pos in s.nodos.items():
            mios = [(m, x) for m, nn, x in s.inst if nn == n]; trozos = {}
            for m, x in mios:
                for g, ob in [('', s.obs.get(m))]+[(k[1], o) for k, o in s.sueltas.items() if k[0] == m]:
                    if ob: trozos.setdefault(g if roblox else '', []).append((ob, x))
            if roblox and n.startswith('fx'): continue
            if roblox: trozos = {(g, k): t for g, ts in trozos.items() for k, t in enumerate(s._parte(ts))}
            for g, ts in trozos.items():
                g, parte = g if roblox else (g, 0)
                clave = tuple((o.name, tuple(round(v, 5) for r in x for v in r)) for o, x in ts)
                if clave in listos: o = bpy.data.objects.new(n, listos[clave])
                else:
                    cs = []
                    for ob, x in ts:
                        c = bpy.data.objects.new('t', ob.data.copy()); c.data.transform(x); sc.collection.objects.link(c); cs.append(c)
                    o = s._une(cs, n); listos[clave] = o.data
                    for a in ('azar', 'veta', 'dens'):
                        if a in o.data.attributes: o.data.attributes.remove(o.data.attributes[a])
                    if 'calca' in o.data.uv_layers: o.data.uv_layers.remove(o.data.uv_layers['calca'])
                    if roblox:
                        mo = o.modifiers.new('t', 'TRIANGULATE'); mo.keep_custom_normals = True if hasattr(mo, 'keep_custom_normals') else None
                        bpy.context.view_layer.objects.active = o; bpy.ops.object.modifier_apply(modifier='t')
                o.name = f'{s.nombre}_{n}_{g.replace("|", "_") or "solido"}{f"_{parte+1}" if parte else ""}' if roblox else n; o.data.name = o.name; o.location = pos; o.hide_render = False
                if o.name not in sc.collection.objects: sc.collection.objects.link(o)
                fin.append(o)
        s.final = fin; return fin

    @staticmethod
    def _parte(ts, tope=19000):
        """Roblox no acepta mallas de más de 20 000 triángulos: reparte las copias en varias"""
        o = [[]]; n = 0
        for ob, x in ts:
            t = sum(len(p.vertices)-2 for p in ob.data.polygons); assert t < 20000, (ob.name, t)
            if n+t > tope and o[-1]: o.append([]); n = 0
            o[-1].append((ob, x)); n += t
        return o

    def a_glb(s, ruta):
        bpy.ops.object.select_all(action='DESELECT'); [o.select_set(True) for o in s.final]
        bpy.ops.export_scene.gltf(filepath=ruta, export_format='GLB', use_selection=True, export_yup=True, export_animations=False, export_texcoords=True, export_normals=True, export_attributes=False, export_vertex_color='NONE')

    def a_fbx(s, ruta):
        """para Roblox: rugosidad y metal en imágenes separadas, texturas adentro del archivo"""
        from PIL import Image
        r, g, b = Image.open(s.tx['orm']).convert('RGB').resize((1024, 1024), 3).split(); d = os.path.dirname(s.tx['orm']); web = dict(s.tx)     # Roblox trabaja con texturas de 1024
        for k in ('color', 'normal'): s.tx[k] = os.path.join(d, f'{s.nombre}_{k}_1024.png'); Image.open(web[k]).convert('RGB').resize((1024, 1024), 3).save(s.tx[k])
        for k, c in (('rugosidad', g), ('metal', b)): s.tx[k] = os.path.join(d, f'{s.nombre}_{k}.png'); c.save(s.tx[k])
        s.montar(True); bpy.ops.object.select_all(action='DESELECT'); [o.select_set(True) for o in s.final]
        bpy.ops.export_scene.fbx(filepath=ruta, use_selection=True, object_types={'MESH'}, bake_anim=False, apply_scale_options='FBX_SCALE_ALL', axis_forward='-Z', axis_up='Y', path_mode='COPY', embed_textures=True, mesh_smooth_type='OFF')
        return max(len(o.data.polygons) for o in s.final)

    def tris(s): return sum(sum(len(p.vertices)-2 for p in o.data.polygons) for o in s.final)

    def modelar(s): raise NotImplementedError
