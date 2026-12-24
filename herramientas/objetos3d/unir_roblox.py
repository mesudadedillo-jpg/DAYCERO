"""python unir_roblox.py salida DiaCero_Objetos_v2.fbx DiaCero_Animaciones.rbxmx
Para el juego de Roblox, los 13 objetos en un solo FBX. De cada uno van:
  lockers                      la malla entera, sin vidrio, con el nombre que busca el juego (la que se ve cuando está quieto)
  lockers__puerta_102          sus piezas sueltas, una por nodo de animaciones.json (las que se ven cuando se mueve)
  lockers__puerta_102__vidrio  … y aparte el vidrio y las luces, porque en Roblox llevan otro material
Las luces y pantallas de la malla entera se pintan en una franja de la textura. El rbxmx lleva las llaves de las animaciones y los scripts de roblox/."""
import json, os, struct, sys, tempfile
import bpy, numpy as np
from PIL import Image
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, AQUI)
from construir_objetos import CLASES
from materiales import SUELTOS
sal, dst, rbx = map(os.path.abspath, sys.argv[1:4]); T = 1024; F = 64; tmp = tempfile.mkdtemp(); LIM = 19000
s8 = lambda c: tuple(int(255*(12.92*x if x <= .0031308 else 1.055*x**(1/2.4)-.055)+.5) for x in c)
bpy.ops.wm.read_factory_settings(use_empty=True); listos = []; import bmesh
ANIM = json.load(open(os.path.join(AQUI, 'animaciones.json'))); DATOS = {}; Y = lambda p: (p[0], p[2], -p[1])      # ejes de Blender → Y arriba


def clase(m): c = m.split('|')[0]; return 'nada' if c in ('calcomania', 'resplandor') else 'vidrio' if c in ('vidrio', 'membrana') else c if c.startswith('luz_') else 'solido'


def piezas(n, mallas):
    """las piezas sueltas de un objeto, cada una centrada en su caja; apunta en DATOS dónde va cada una"""
    sal_ = []; D = DATOS[n]
    for o in mallas:
        nodo = o.name.split('.')[0]; nom = [clase(m.name.rsplit('.', 1)[0] if m.name[-4:-3] == '.' else m.name) for m in o.data.materials]
        for c in dict.fromkeys(nom):
            if c == 'nada': continue
            base = f'{n}__{nodo}'+('' if c == 'solido' else '__'+c); caras = [p.index for p in o.data.polygons if nom[p.material_index] == c]
            if not caras: continue
            caras.sort(key=lambda i: o.data.polygons[i].center.z); g = -(-len(caras)//LIM)
            for k in range(g):
                me = o.data.copy(); b = bmesh.new(); b.from_mesh(me); b.faces.ensure_lookup_table(); si = set(caras[k*len(caras)//g:(k+1)*len(caras)//g]); bmesh.ops.delete(b, geom=[f for f in b.faces if f.index not in si], context='FACES'); b.transform(o.matrix_world)
                lo, hi = [[f(v.co[i] for v in b.verts) for i in range(3)] for f in (min, max)]; ce = [(x+y)/2 for x, y in zip(lo, hi)]; bmesh.ops.translate(b, vec=[-x for x in ce], verts=b.verts[:]); b.to_mesh(me); b.free()
                q = bpy.data.objects.new(base+(f'__{k+1}' if k else ''), me); me.name = q.name; q.location = ce; bpy.context.scene.collection.objects.link(q); sal_.append((q, c)); d = [y-x for x, y in zip(lo, hi)]
                col = None if c == 'solido' else [int(255*(12.92*v if v <= .0031308 else 1.055*v**(1/2.4)-.055)+.5) for v in [min(1, a_+.8*b_) for a_, b_ in zip(SUELTOS[c if c != 'vidrio' else next(m.name.split('.')[0] for m, z in zip(o.data.materials, nom) if z == 'vidrio')][0], (SUELTOS[c][3] if c != 'vidrio' else 0) or (0, 0, 0))]]
                D['piezas'].append(dict(nombre=q.name, nodo=nodo, clase='luz' if c.startswith('luz_') else c, color=col, c=[round(v, 5) for v in Y(ce)], d=[round(v, 5) for v in (d[0], d[2], d[1])]))
    return sal_


for n in CLASES:
    r = os.path.join(sal, 'glb', n+'.glb')
    if not os.path.exists(r): continue
    DATOS[n] = dict(piezas=[]); a = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=r); nuevos = [o for o in bpy.data.objects if o not in a]
    im = {k: Image.new('RGB', (T, T), c) for k, c in (('color', (0, 0, 0)), ('normal', (128, 128, 255)), ('rugosidad', (70,)*3), ('metal', (0,)*3))}
    cr = Image.open(f'{sal}/texturas/{n}_orm.png').convert('RGB').split()
    for k, src in (('color', Image.open(f'{sal}/texturas/{n}_color.png').convert('RGB')), ('normal', Image.open(f'{sal}/texturas/{n}_normal.png').convert('RGB')), ('rugosidad', cr[1].convert('RGB')), ('metal', cr[2].convert('RGB'))): im[k].paste(src.resize((T, T-F), 3), (0, 0))
    x = 0; celda = {}; mallas = []
    for o in nuevos:
        if o.type != 'MESH' or o.name.startswith('fx'): continue
        me = o.data = o.data.copy(); uv = me.uv_layers[0].data
        for p in me.polygons:
            m = me.materials[p.material_index].name.split('.')[0]; cl = m.split('|')[0]
            if m == n:
                for l in p.loop_indices: uv[l].uv = (uv[l].uv[0], F/T+uv[l].uv[1]*(1-F/T))
                continue
            if cl in ('vidrio', 'membrana', 'calcomania', 'resplandor'): continue
            if m not in celda:
                w = 60
                if cl == 'pantalla': g = next(t.image for t in me.materials[p.material_index].node_tree.nodes if t.type == 'TEX_IMAGE'); q = np.empty(len(g.pixels), np.float32); g.pixels.foreach_get(q); W, H = g.size; w = min(240, int(56*W/H)); im['color'].paste(Image.fromarray((q.reshape(H, W, -1)[::-1, :, :3]*255).astype(np.uint8)).resize((w, 56), 3), (x+2, T-60))
                else: c, _, _, e = SUELTOS[m]; im['color'].paste(s8([min(1, a_+.8*b_) for a_, b_ in zip(c, e or (0, 0, 0))]), (x, T-F, x+w, T))
                celda[m] = (x, w, cl == 'pantalla'); x += w+6
            x0, w, pan = celda[m]
            for l in p.loop_indices: u, v = uv[l].uv; uv[l].uv = ((x0+2+u*w)/T, (4+v*56)/T) if pan else ((x0+w/2)/T, F/2/T)
        if len(me.polygons): mallas.append(o)
    assert x <= T, n
    suel = piezas(n, mallas); fuera = [o for o in mallas if o.name in ANIM[n]['ocultos']]; mallas = [o for o in mallas if o not in fuera]
    for o in mallas:             # la malla entera va sin vidrio
        q = {i for i, m in enumerate(o.data.materials) if clase(m.name.split('.')[0]) in ('vidrio', 'nada')}
        if q: b = bmesh.new(); b.from_mesh(o.data); bmesh.ops.delete(b, geom=[f for f in b.faces if f.material_index in q], context='FACES'); b.to_mesh(o.data); b.free()
    mallas = [o for o in mallas if len(o.data.polygons)]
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
    o.data.materials.append(m); o.data.polygons.foreach_set('material_index', [0]*len(o.data.polygons)); 
    V = [v.co for v in o.data.vertices]; lo, hi = [[f(v[i] for v in V) for i in range(3)] for f in (min, max)]; DATOS[n].update(centro=[round(v, 5) for v in Y([(p+q)/2 for p, q in zip(lo, hi)])], medida=[round(hi[i]-lo[i], 5) for i in (0, 2, 1)])
    mats = {}
    for q, c in suel:
        if c == 'solido': mm = m
        elif c in mats: mm = mats[c]
        else:
            mm = mats[c] = bpy.data.materials.new(f'{n}_{c}'); mm.use_nodes = True; pb = mm.node_tree.nodes['Principled BSDF']; e = SUELTOS[c] if c in SUELTOS else SUELTOS['vidrio']; pb.inputs['Base Color'].default_value = (*e[0], 1)
            if c == 'vidrio': pb.inputs['Alpha'].default_value = .35
        q.data.materials.clear(); q.data.materials.append(mm); q.data.polygons.foreach_set('material_index', [0]*len(q.data.polygons))
    mayor = max(len(q.data.polygons) for q, _ in suel); assert mayor < 20000
    print('unido', n, t, '->', len(o.data.polygons), 'triángulos;', len(suel), 'piezas, la mayor', mayor, [round(v, 2) for v in o.dimensions], flush=True); listos.append((o, [q for q, _ in suel]))
bpy.ops.object.select_all(action='DESELECT')
for k, (o, ps) in enumerate(listos):       # separados para que se vean al importar; las piezas, encima de su malla entera
    for q in [o]+ps: q.location.x += (k % 5)*2.4; q.location.y += (k//5)*2.8; q.select_set(True)
bpy.ops.export_scene.fbx(filepath=dst, use_selection=True, object_types={'MESH'}, bake_anim=False, apply_scale_options='FBX_SCALE_ALL', axis_forward='-Z', axis_up='Y', path_mode='COPY', embed_textures=True, mesh_smooth_type='OFF')
print('LISTO', dst, round(os.path.getsize(dst)/1e6, 1), 'MB')


# ---- el rbxmx: llaves + scripts
def lua(v):
    if isinstance(v, dict): return '{'+','.join(f'{k}={lua(x)}' if str(k).isidentifier() else f'["{k}"]={lua(x)}' for k, x in v.items() if x is not None)+'}'
    if isinstance(v, (list, tuple)): return '{'+','.join(map(lua, v))+'}'
    if isinstance(v, bool): return 'true' if v else 'false'
    if isinstance(v, str): return json.dumps(v, ensure_ascii=False)
    r = f'{v:.5f}'.rstrip('0').rstrip('.'); return '0' if r in ('-0', '') else r.replace('0.', '.', 1) if r.startswith('0.') else r.replace('-0.', '-.', 1) if r.startswith('-0.') else r


def datos(n):
    A, D = ANIM[n], DATOS[n]; f = open(os.path.join(sal, 'glb', n+'.glb'), 'rb').read(); j = json.loads(f[20:20+struct.unpack('<I', f[12:16])[0]]); pos = {x['name']: x.get('translation', [0, 0, 0]) for x in j['nodes'] if 'name' in x}; pos.update(A['grupos'])
    D['piezas'] += [dict(nodo=x, clase='bola', c=pos[x], d=[.26]*3) for x in pos if x.startswith('fx_polvo')]          # el polvo del extintor: bolitas que hace el script
    usa = set()
    for p in D['piezas']:
        x = p['nodo']
        while x: usa.add(x); x = A['padres'].get(x)
    orden = []
    def mete(x):
        if x in orden: return
        if x in A['padres']: mete(A['padres'][x])
        orden.append(x)
    [mete(x) for x in pos if x in usa]; ix = {x: i+1 for i, x in enumerate(orden)}
    return dict(centro=D['centro'], medida=D['medida'], nodos=[dict(nombre=x, p=[round(v, 5) for v in pos[x]], padre=ix.get(A['padres'].get(x)), oculto=True if x in A['ocultos'] else None) for x in orden],
                piezas=[dict(nombre=p.get('nombre'), n=ix[p['nodo']], clase=p['clase'], color=p.get('color'), c=p['c'], d=p['d']) for p in D['piezas']],
                clips={c: dict(dura=x['dura'], util=x['util'], canales=[dict(n=ix[k['nodo']], r=k['ruta'][0], t=k['t'], v=k['v']) for k in x['canales'] if k['nodo'] in ix]) for c, x in A['clips'].items()})


def item(cl, nombre, fuente=None, extra='', hijos=''):
    item.n = getattr(item, 'n', 0)+1; f = '' if fuente is None else f'<ProtectedString name="Source"><![CDATA[{fuente}]]></ProtectedString>'
    return f'<Item class="{cl}" referent="RBX{item.n:08X}"><Properties><string name="Name">{nombre}</string>{f}{extra}</Properties>{hijos}</Item>'


lee = lambda f: open(os.path.join(AQUI, 'roblox', f), encoding='utf8').read(); tam = {}
mods = ''
for n in DATOS: t_ = '--!nocheck\n-- Llaves de las animaciones de '+n+'. Las escribe herramientas/objetos3d/unir_roblox.py: no se editan a mano.\nreturn '+lua(datos(n))+'\n'; tam[n] = len(t_); mods += item('ModuleScript', n, t_)
assert max(tam.values()) < 199000, tam        # Studio no abre scripts de más de 200 000 letras
x = '<roblox version="4">'+item('Folder', 'AnimacionesObjetos', hijos=item('Script', 'LEEME', lee('LEEME.lua'), '<bool name="Disabled">true</bool>')+item('BoolValue', 'Muestrario', extra='<bool name="Value">false</bool>')
     +item('Script', 'Cliente', lee('Cliente.lua'), '<bool name="Disabled">false</bool><token name="RunContext">2</token>')+item('ModuleScript', 'Reproductor', lee('Reproductor.lua'))+item('ModuleScript', 'Datos', lee('Datos.lua'), hijos=mods))+'</roblox>\n'
open(rbx, 'w', encoding='utf8').write(x); print('LISTO', rbx, len(x)//1024, 'KB', {k: v//1024 for k, v in tam.items()})
