"""python unir_roblox.py salida DiaCero_Objetos_v2.fbx
Para el juego de Roblox: junta los objetos en un solo FBX, cada uno como UNA malla con su nombre (lockers, trampa_piso…) y una sola textura.
Los vidrios se quitan (una malla de Roblox no puede ser mitad transparente) y las luces y pantallas se pintan en una franja de la textura."""
import os, sys, tempfile
import bpy, numpy as np
from PIL import Image
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, AQUI)
from construir_objetos import CLASES
from materiales import SUELTOS
sal, dst = map(os.path.abspath, sys.argv[1:3]); T = 1024; F = 64; tmp = tempfile.mkdtemp(); LIM = 19000
s8 = lambda c: tuple(int(255*(12.92*x if x <= .0031308 else 1.055*x**(1/2.4)-.055)+.5) for x in c)
bpy.ops.wm.read_factory_settings(use_empty=True); listos = []
for n in CLASES:
    r = os.path.join(sal, 'glb', n+'.glb')
    if not os.path.exists(r): continue
    a = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=r); nuevos = [o for o in bpy.data.objects if o not in a]
    im = {k: Image.new('RGB', (T, T), c) for k, c in (('color', (0, 0, 0)), ('normal', (128, 128, 255)), ('rugosidad', (70,)*3), ('metal', (0,)*3))}
    cr = Image.open(f'{sal}/texturas/{n}_orm.png').convert('RGB').split()
    for k, src in (('color', Image.open(f'{sal}/texturas/{n}_color.png').convert('RGB')), ('normal', Image.open(f'{sal}/texturas/{n}_normal.png').convert('RGB')), ('rugosidad', cr[1].convert('RGB')), ('metal', cr[2].convert('RGB'))): im[k].paste(src.resize((T, T-F), 3), (0, 0))
    x = 0; celda = {}; mallas = []
    for o in nuevos:
        if o.type != 'MESH' or o.name.startswith(('fx', 'sin_asentar_rojo', 'sin_asentar_blanco')) : continue
        me = o.data = o.data.copy(); uv = me.uv_layers[0].data; quita = []
        for p in me.polygons:
            m = me.materials[p.material_index].name.split('.')[0]; cl = m.split('|')[0]
            if m == n:
                for l in p.loop_indices: uv[l].uv = (uv[l].uv[0], F/T+uv[l].uv[1]*(1-F/T))
                continue
            if cl in ('vidrio', 'membrana', 'calcomania', 'resplandor'): quita.append(p.index); continue
            if m not in celda:
                w = 60
                if cl == 'pantalla': g = next(t.image for t in me.materials[p.material_index].node_tree.nodes if t.type == 'TEX_IMAGE'); q = np.empty(len(g.pixels), np.float32); g.pixels.foreach_get(q); W, H = g.size; w = min(240, int(56*W/H)); im['color'].paste(Image.fromarray((q.reshape(H, W, -1)[::-1, :, :3]*255).astype(np.uint8)).resize((w, 56), 3), (x+2, T-60))
                else: c, _, _, e = SUELTOS[m]; im['color'].paste(s8([min(1, a_+.8*b_) for a_, b_ in zip(c, e or (0, 0, 0))]), (x, T-F, x+w, T))
                celda[m] = (x, w, cl == 'pantalla'); x += w+6
            x0, w, pan = celda[m]
            for l in p.loop_indices: u, v = uv[l].uv; uv[l].uv = ((x0+2+u*w)/T, (4+v*56)/T) if pan else ((x0+w/2)/T, F/2/T)
        if quita:
            import bmesh
            b = bmesh.new(); b.from_mesh(me); b.faces.ensure_lookup_table(); bmesh.ops.delete(b, geom=[b.faces[i] for i in quita], context='FACES'); b.to_mesh(me); b.free()
        if len(me.polygons): mallas.append(o)
    assert x <= T, n
    bpy.ops.object.select_all(action='DESELECT'); [o.select_set(True) for o in mallas]; bpy.context.view_layer.objects.active = mallas[0]
    bpy.ops.object.parent_clear(type='CLEAR_KEEP_TRANSFORM'); bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    if len(mallas) > 1: bpy.ops.object.join()
    o = bpy.context.view_layer.objects.active
    for q in nuevos:
        try:
            if q != o: bpy.data.objects.remove(q)
        except ReferenceError: pass
    t = len(o.data.polygons)
    if t > LIM:      # primero se van las piezas más chicas (tornillos, remaches): de lejos no se notan y así la carcasa queda intacta
        import bmesh
        b = bmesh.new(); b.from_mesh(o.data); vistos = set(); islas = []; lugar = {}
        for v in b.verts: lugar.setdefault(tuple(round(c, 5) for c in v.co), []).append(v)      # el glb parte los vértices en cada costura: se siguen por posición
        for v0 in b.verts:
            if v0 in vistos: continue
            pila = [v0]; vistos.add(v0); isla = []
            while pila:
                v = pila.pop(); isla.append(v)
                for w_ in [e.other_vert(v) for e in v.link_edges]+lugar[tuple(round(c, 5) for c in v.co)]:
                    if w_ not in vistos: vistos.add(w_); pila.append(w_)
            d_ = max(max(v.co[k] for v in isla)-min(v.co[k] for v in isla) for k in range(3)); islas.append((d_, isla, len({f for v in isla for f in v.link_faces})))
        tope = max(o.dimensions)*.022; q = t; fuera = []
        for d_, isla, nf in sorted(islas, key=lambda i: i[0]):
            if q <= LIM or d_ > tope: break
            fuera += isla; q -= nf
        bmesh.ops.delete(b, geom=fuera, context='VERTS'); bmesh.ops.remove_doubles(b, verts=b.verts[:], dist=2e-5)      # soldado, para que al reducir no se abran grietas en las costuras
        for f in b.faces: f.smooth = True
        b.to_mesh(o.data); b.free(); o.data.set_sharp_from_angle(angle=.66); print('  piezas chicas fuera:', t-q); t = len(o.data.polygons)
    if t > LIM: d = o.modifiers.new('d', 'DECIMATE'); d.ratio = LIM/t; bpy.ops.object.modifier_apply(modifier='d')
    o.name = n; o.data.name = n; o.data.materials.clear(); m = bpy.data.materials.new(n); m.use_nodes = True; nt = m.node_tree; b = nt.nodes['Principled BSDF']
    for k, ent in (('color', 'Base Color'), ('rugosidad', 'Roughness'), ('metal', 'Metallic'), ('normal', None)):
        f = os.path.join(tmp, f'{n}_{k}.png'); im[k].save(f); te = nt.nodes.new('ShaderNodeTexImage'); te.image = bpy.data.images.load(f)
        if k != 'color': te.image.colorspace_settings.name = 'Non-Color'
        if ent: nt.links.new(te.outputs[0], b.inputs[ent])
        else: nm = nt.nodes.new('ShaderNodeNormalMap'); nt.links.new(te.outputs[0], nm.inputs['Color']); nt.links.new(nm.outputs[0], b.inputs['Normal'])
    o.data.materials.append(m); o.data.polygons.foreach_set('material_index', [0]*len(o.data.polygons)); print('unido', n, t, '->', len(o.data.polygons), 'triángulos', [round(v, 2) for v in o.dimensions], flush=True); listos.append(o)
bpy.ops.object.select_all(action='DESELECT'); [o.select_set(True) for o in listos]
for k, o in enumerate(listos): o.location = ((k % 5)*2.4, (k//5)*2.8, 0)     # separados para que se vean al importar
bpy.ops.export_scene.fbx(filepath=dst, use_selection=True, object_types={'MESH'}, bake_anim=False, apply_scale_options='FBX_SCALE_ALL', axis_forward='-Z', axis_up='Y', path_mode='COPY', embed_textures=True, mesh_smooth_type='OFF')
print('LISTO', dst, round(os.path.getsize(dst)/1e6, 1), 'MB')
