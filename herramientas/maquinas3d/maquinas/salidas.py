"""Los archivos finales: .blend con la cámara de la imagen puesta, y FBX para Roblox con menos triángulos, un material por malla y una animación por archivo."""
import json, os, pickle, tempfile
import bpy, numpy as np, cv2
from mathutils import Matrix, Vector

AQUI = os.path.dirname(os.path.abspath(__file__))
FRENTE = Matrix.Rotation(-np.pi / 2, 4, 'Z')              # los modelos miran a +X; en Roblox se entregan mirando igual que los maniquíes (-Y)


def limpia():
    bpy.ops.wm.read_factory_settings(use_empty=True); s = bpy.context.scene; s.render.fps = 30; s.unit_settings.system = 'METRIC'; return s


# ---------------------------------------------------------------- .blend
def camara_imagen(cam, imagen, origen=(0, 0, 0)):
    """cámara con la que se tomó la imagen, con la imagen de fondo: con Numpad 0 se ve el modelo encima. origen (mm) = lo que se recorrió el modelo"""
    c = bpy.data.cameras.new('camara_imagen'); o = bpy.data.objects.new('camara_imagen', c); bpy.context.collection.objects.link(o); R = np.array(cam['R']); I = bpy.data.images.load(imagen); W, H = I.size; f = cam['f'] * W / 2576.
    c.sensor_width = 36.; c.lens = f * 36. / W; M = np.eye(4); M[:3, 0], M[:3, 1], M[:3, 2] = R[0], -R[1], -R[2]; M[:3, 3] = np.array(cam['pos']) - np.array(origen) * .001; o.matrix_world = Matrix(M); c.clip_end = 200
    c.show_background_images = True; b = c.background_images.new(); b.image = I; b.alpha = .55; b.display_depth = 'BACK'; I.pack(); s = bpy.context.scene; s.camera = o; s.render.resolution_x, s.render.resolution_y = W, H; return o

def luces(estudio=True):
    """estudio: piso gris con cuadrícula y cuatro cajas de luz, como en la imagen del Arañoide. Si no: sol velado y piso de asfalto, para el camión"""
    sc = bpy.context.scene; w = bpy.data.worlds.new('cielo'); sc.world = w; w.use_nodes = True; f = w.node_tree.nodes['Background']; c = (.30, .31, .33) if estudio else (.62, .66, .72); f.inputs[0].default_value = (*c, 1); f.inputs[1].default_value = .55 if estudio else 1.45
    def caja(n, p, hacia, lado, watts, color=(1, 1, 1)): l = bpy.data.lights.new(n, 'AREA'); l.shape = 'DISK'; l.size = lado; l.energy = watts; l.color = color; o = bpy.data.objects.new(n, l); bpy.context.collection.objects.link(o); o.location = p; o.rotation_euler = (Vector(p) - Vector(hacia)).to_track_quat('Z', 'Y').to_euler()
    if estudio: caja('luz_principal', (3.2, .8, 5.2), (.2, 0, .8), 3.6, 950); caja('luz_atras', (-5.5, 3., 4.), (0, 0, .8), 3., 620, (.92, .96, 1.)); caja('luz_lado', (1.5, -6., 2.6), (0, 0, .7), 3., 300); caja('luz_fondo', (-14.7, -3., 9.), (-14.7, -3., 0.), 14., 1300)
    else: l = bpy.data.lights.new('sol', 'SUN'); l.energy = 2.4; l.angle = .5; o = bpy.data.objects.new('sol', l); bpy.context.collection.objects.link(o); o.location = (6, -5, 12); o.rotation_euler = Vector((6, -5, 12)).to_track_quat('Z', 'Y').to_euler()
    me = bpy.data.meshes.new('piso'); me.from_pydata([(-60, -60, 0), (60, -60, 0), (60, 60, 0), (-60, 60, 0)], [], [(0, 1, 2, 3)]); o = bpy.data.objects.new('piso', me); bpy.context.collection.objects.link(o); m = bpy.data.materials.new('piso'); m.use_nodes = True; nt = m.node_tree; q = nt.nodes['Principled BSDF']; q.inputs['Roughness'].default_value = .62 if estudio else .95; q.inputs['Base Color'].default_value = (.078, .082, .088, 1) if estudio else (.16, .155, .15, 1); me.materials.append(m)
    if estudio:
        g = nt.nodes.new('ShaderNodeTexBrick'); g.offset = 0; g.squash = 1; g.inputs['Color1'].default_value = g.inputs['Color2'].default_value = (.078, .082, .088, 1); g.inputs['Mortar'].default_value = (.125, .130, .137, 1); g.inputs['Scale'].default_value = 1.; g.inputs['Mortar Size'].default_value = .006; g.inputs['Brick Width'].default_value = g.inputs['Row Height'].default_value = 1.; k = nt.nodes.new('ShaderNodeTexCoord'); r = nt.nodes.new('ShaderNodeMapping'); r.inputs['Rotation'].default_value[2] = .52; r.inputs['Scale'].default_value = (1.25,) * 3; nt.links.new(k.outputs['Object'], r.inputs['Vector']); nt.links.new(r.outputs[0], g.inputs['Vector']); nt.links.new(g.outputs['Color'], q.inputs['Base Color'])
    sc.view_settings.view_transform = 'AgX'

def empaca(calidad=94):
    """mete las texturas al .blend en webp, para que pese poco"""
    t = tempfile.mkdtemp()
    for im in list(bpy.data.images):
        r = bpy.path.abspath(im.filepath)
        if im.packed_file or not r.lower().endswith('.png') or not os.path.exists(r): continue
        n = os.path.splitext(os.path.basename(r))[0]; q = os.path.join(t, n + '.webp'); cv2.imwrite(q, cv2.imread(r), [cv2.IMWRITE_WEBP_QUALITY, calidad]); cs = im.colorspace_settings.name; im.filepath = q; im.reload(); im.colorspace_settings.name = cs; im.pack(); im.filepath = '//' + n + '.webp'; im.name = n

def a_blend(ruta, cam, imagen, origen=(0, 0, 0), estudio=True):
    camara_imagen(cam, imagen, origen); luces(estudio); empaca(); s = bpy.context.scene; s.render.engine = 'BLENDER_EEVEE' if 'BLENDER_EEVEE' in [e.identifier for e in s.render.bl_rna.properties['engine'].enum_items] else s.render.engine; s.frame_set(1); bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(ruta), compress=True)


# ---------------------------------------------------------------- mallas para Roblox
def simplifica(d, meta, error=.03):
    """baja los triángulos de d = dict(V, N, T, uv) sin abrir las costuras de la textura (meshoptimizer)"""
    import ctypes as c, meshoptimizer as mo
    T = np.asarray(d['T'])
    if len(T) <= meta: return dict(V=d['V'], N=d['N'], T=T, uv=d['uv'])
    V = np.ascontiguousarray(d['V'], np.float32); A = np.ascontiguousarray(np.hstack([d['N'], np.asarray(d['uv']) * 4.]), np.float32); i = np.ascontiguousarray(T.ravel(), np.uint32); s = np.empty_like(i); z = c.c_size_t
    n = mo.simplify_with_attributes(s, i, V, A, np.array([.22, .22, .22, .5, .5], np.float32), z(len(i)), z(len(V)), z(12), z(20), z(5), target_index_count=z(int(meta) * 3), target_error=c.c_float(error), options=c.c_uint(mo.SIMPLIFY_PRUNE))
    T2 = s[:n].reshape(-1, 3).astype(int); us = np.unique(T2); k = np.full(len(V), -1); k[us] = np.arange(len(us)); return dict(V=np.asarray(d['V'])[us], N=np.asarray(d['N'])[us], T=k[T2], uv=np.asarray(d['uv'])[us])

def pega(L):
    """junta varias piezas en una"""
    k = np.cumsum([0] + [len(d['V']) for d in L]); return dict(V=np.vstack([d['V'] for d in L]), N=np.vstack([d['N'] for d in L]), T=np.vstack([d['T'] + a for d, a in zip(L, k)]), uv=np.vstack([d['uv'] for d in L]))

def mueve(d, K): R = K[:3, :3]; return dict(d, V=d['V'] @ R.T + K[:3, 3], N=d['N'] @ R.T, T=d['T'] if np.linalg.det(R) > 0 else d['T'][:, ::-1])

def malla(nombre, d, mat, escala=.001):
    me = bpy.data.meshes.new(nombre); T = np.asarray(d['T']); me.from_pydata((d['V'] * escala).tolist(), [], T.tolist()); u = me.uv_layers.new(name='UVMap'); u.data.foreach_set('uv', np.asarray(d['uv'])[T.ravel()].ravel().astype(np.float32)); me.polygons.foreach_set('use_smooth', [True] * len(T)); me.normals_split_custom_set(np.asarray(d['N'])[T.ravel()].tolist()); me.materials.append(mat); return me

def material_suelto(nombre, base, carpeta, N=1024, alfa=1., luz=None):
    """las texturas como las pide Roblox: color (ALB), normal (NRM), rugosidad (RGH) y metal (MTL), cada una en su archivo. La sombra horneada se mezcla con el color, porque Roblox no la lee aparte"""
    lee = lambda s: cv2.resize(cv2.imread(f'{base}_{s}.png'), (N, N), interpolation=cv2.INTER_AREA); C, O, M = lee('color').astype(np.float32) / 255, lee('orm').astype(np.float32) / 255, lee('normal'); C *= (1 - .80 * (1 - O[..., 2:3]))
    if luz: C = np.maximum(C, np.clip(lee('luz').astype(np.float32) / 255 * luz, 0, 1))
    r = {}; os.makedirs(carpeta, exist_ok=True)
    for s, I in (('ALB', C * 255), ('NRM', M), ('RGH', O[..., 1] * 255), ('MTL', O[..., 0] * 255)): r[s] = os.path.join(carpeta, f'{nombre}_{s}.png'); cv2.imwrite(r[s], np.clip(I + .5 * (s != 'NRM'), 0, 255).astype(np.uint8))
    m = bpy.data.materials.new(nombre); m.use_nodes = True; nt = m.node_tree; b = nt.nodes['Principled BSDF']; b.inputs['Alpha'].default_value = alfa
    for s, e in (('ALB', 'Base Color'), ('RGH', 'Roughness'), ('MTL', 'Metallic')): t = nt.nodes.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(r[s]); t.image.colorspace_settings.name = 'sRGB' if s == 'ALB' else 'Non-Color'; nt.links.new(t.outputs[0], b.inputs[e])
    t = nt.nodes.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(r['NRM']); t.image.colorspace_settings.name = 'Non-Color'; q = nt.nodes.new('ShaderNodeNormalMap'); nt.links.new(t.outputs[0], q.inputs['Color']); nt.links.new(q.outputs[0], b.inputs['Normal']); return m

def a_fbx(ruta, obs, animado=False, tipos=('ARMATURE', 'MESH', 'EMPTY'), texturas=True):
    """los ajustes que pide la documentación de Roblox: FBX Unit Scale, sin huesos hoja y una sola animación"""
    bpy.ops.object.select_all(action='DESELECT'); [o.select_set(True) for o in obs]; bpy.context.view_layer.objects.active = obs[0]
    bpy.ops.export_scene.fbx(filepath=os.path.abspath(ruta), use_selection=True, object_types=set(tipos), apply_scale_options='FBX_SCALE_UNITS', add_leaf_bones=False, primary_bone_axis='Y', secondary_bone_axis='X', mesh_smooth_type='FACE', use_tspace=False, path_mode='COPY' if texturas else 'STRIP', embed_textures=texturas,
                             bake_anim=animado, bake_anim_use_all_actions=False, bake_anim_use_nla_strips=False, bake_anim_force_startend_keying=False, bake_anim_simplify_factor=0.)


# ---------------------------------------------------------------- Arañoide
def aranoide_roblox(A, carpeta, por_pata=4600, cuerpo=(8500, 3200)):
    """un esqueleto y once mallas: ocho patas, cubierta, panza y ojos (aparte, para ponerles material Neon)"""
    os.makedirs(carpeta, exist_ok=True); limpia(); arm = A.arma(); acc = A.anima(); dp, dc = (pickle.load(open(A._guarda(c), 'rb')) for c in ('pata', 'cuerpo'))
    for o in A.objetos: bpy.data.objects.remove(o)
    t = os.path.join(A.dir, 'tex'); tx = tempfile.mkdtemp(); mp, mc = material_suelto('aranoide_patas', f'{t}/pata_{A.nivel}', tx), material_suelto('aranoide_cuerpo', f'{t}/cuerpo_{A.nivel}', tx, luz=2.2); arm.data.transform(FRENTE); F = np.array(FRENTE)
    from .aranoide import nodo, PATAS
    tot = sum(len(d['T']) for d in dp['D']); S = {n: simplifica(d, max(60, por_pata * len(d["T"]) / tot), .028) for n, d in zip(dp['tramos'], dp['D'])}; mini = {n: simplifica(d, max(16, 420 * len(d['T']) / tot), .3) for n, d in S.items()}
    def piel(nombre, L, mat):
        """L = [(hueso, pieza ya en su lugar)]"""
        d = pega([q for _, q in L]); o = bpy.data.objects.new(nombre, malla(nombre, mueve(d, F), mat)); bpy.context.collection.objects.link(o); o.parent = arm; k = 0
        for h, q in L: g = o.vertex_groups.get(h) or o.vertex_groups.new(name=h); g.add(list(range(k, k + len(q['V']))), 1., 'REPLACE'); k += len(q['V'])
        m = o.modifiers.new('esqueleto', 'ARMATURE'); m.object = arm; return o
    def patas(S, suf=''): return [piel(p + suf, [(nodo(f'{p}_{k}'), mueve(S[k], A.base[f'{p}_{k}'])) for k in S], mp) for p in PATAS]
    def parte(d, si): T = d['T'][si]; us = np.unique(T); k = np.full(len(d['V']), -1); k[us] = np.arange(len(us)); return dict(V=d['V'][us], N=d['N'][us], T=k[T], uv=d['uv'][us])
    ojo = [np.isin(np.array(d['mat']), ['ojo', 'vidrio']) for d in dc['D']]; C = [simplifica(parte(d, ~e), m) for d, e, m in zip(dc['D'], ojo, cuerpo)]; ojos = parte(dc['D'][0], ojo[0]); obs = patas(S) + [piel(n, [('cuerpo', d)], mc) for n, d in (('cubierta', C[0]), ('panza', C[1]), ('ojos', ojos))]
    nom = getattr(A, 'NOMBRE', 'aranoide'); extra = []
    if hasattr(A, 'partes_guadana'):                       # dos mallas más: una guadaña con su cadena por pata
        mg = material_suelto('guadanas', f'{t}/guadana_{A.nivel}', tx)
        for p, h, M, D in A.partes_guadana(): extra.append(piel(('guadana_izq' if 'izq' in p else 'guadana_der'), [(h, mueve(simplifica(d, k, .02), M)) for d, k in zip(D, (400, 1500, 5200))], mg))
        obs += extra
    A.usa(None); bpy.context.view_layer.update(); a_fbx(os.path.join(carpeta, nom + '.fbx'), [arm] + obs); r = {o.name: len(o.data.polygons) for o in obs}
    for o in obs: bpy.data.objects.remove(o)
    lig = patas(mini) + [piel('cubierta', [('cuerpo', simplifica(C[0], 300, .3))], mc)]; s = bpy.context.scene; os.makedirs(os.path.join(carpeta, 'animaciones'), exist_ok=True)
    for n, a in acc.items():
        if n == 'pose_imagen' or (nom != 'aranoide' and not n.startswith('guadanas') and n not in ('reposo', 'caminar', 'cojear')): continue
        A.usa(n); s.frame_start, s.frame_end = 1, int(a.frame_end); s.frame_set(1); a_fbx(os.path.join(carpeta, 'animaciones', f'{nom}_{n}.fbx'), [arm] + lig, True, texturas=False)
    return r


# ---------------------------------------------------------------- camión
def eslabon_ligero(d):
    """eslabón plano de seis tramos (24 triángulos) que toma su color del eslabón completo"""
    from .piezas import ESLABON as E_; r = E_['r']; L, R = (E_['largo'] - E_['ancho']) / 2, E_['ancho'] / 2 - r; P = np.array([(L, -R), (L + R, 0), (L, R), (-L, R), (-L - R, 0), (-L, -R)]); V, N, T, U = [], [], [], []; c3 = d['V'][d['T']].mean(1); n3 = d['N'][d['T']].mean(1)
    for i in range(6):
        p, q = P[i], P[(i + 1) % 6]; f = lambda a: (np.array(a) - (np.clip(a[0], -L, L), 0)) / max(np.hypot(a[0] - np.clip(a[0], -L, L), a[1]), 1e-6); a0, a1 = p - f(p) * r, p + f(p) * r; b0, b1 = q - f(q) * r, q + f(q) * r
        for s in (1, -1):
            for t in ((a0, a1, b1), (a0, b1, b0)):
                t = np.array(t if s > 0 else t[::-1]); k = len(V); c = np.r_[t.mean(0), s * r * .8]; g = np.where(n3[:, 2] * s > .2)[0]; j = g[np.argmin(np.linalg.norm(c3[g] - c, axis=1))]; V += [(*x, 0.) for x in t]; N += [(0, 0, s)] * 3; U += d['uv'][d['T'][j]].tolist(); T.append((k, k + 1, k + 2))
    return dict(V=np.array(V), N=np.array(N, float), T=np.array(T), uv=np.array(U))

def camion_roblox(X, carpeta, tope=19400):
    """mallas sueltas (sin esqueleto): carrocería, puerta con el eje en su bisagra, pala, llantas, vidrios y cadenas aparte, todas de menos de 20,000 triángulos"""
    os.makedirs(carpeta, exist_ok=True); limpia(); X.arma(); P = X.partes; cen = X.centros; D = X.eslabones_d; ids = {id(d['V']): d for d in D}; [bpy.data.objects.remove(o) for o in list(bpy.data.objects)]; t = os.path.join(X.dir, 'tex'); tx = tempfile.mkdtemp(); M = {h: material_suelto(f'{X.CLAVE}_{h}', f'{t}/{X.CLAVE}_{h}_{X.nivel}', tx) for h in X.HOJAS}; M['vidrio'] = material_suelto(f'{X.CLAVE}_vidrio', f'{t}/{X.CLAVE}_B_{X.nivel}', tx, alfa=.8); F = np.array(FRENTE); O = X.ORIGEN; obs = []
    raiz = bpy.data.objects.new(X.NOMBRE, None); bpy.context.collection.objects.link(raiz)
    def pon(nombre, d, h, centro):
        """parte la malla a lo largo si se pasa del límite"""
        n = int(np.ceil(len(d['T']) / tope)); x = d['V'][d['T']].mean(1)[:, 0]; q = np.argsort(x, kind='stable')
        for i, g in enumerate(np.array_split(q, n)):
            T = d['T'][g]; us = np.unique(T); k = np.full(len(d['V']), -1); k[us] = np.arange(len(us)); nm = nombre + (f'_{i + 1}' if n > 1 else ''); o = bpy.data.objects.new(nm, malla(nm, mueve(dict(V=d['V'][us] - centro, N=d['N'][us], T=k[T], uv=d['uv'][us]), F), M[h])); bpy.context.collection.objects.link(o); o.parent = raiz; o.location = FRENTE @ Vector((centro - O) * .001); obs.append(o)
    lig = [eslabon_ligero(d) for d in D]
    for nodo, L in P.items():
        c = cen.get(nodo, O); H = {}
        for v, n, tt, u, h, e in L: H.setdefault((h, e is not None), []).append(dict(V=v, N=n, T=tt, uv=u) if e is None else mueve(lig[e[0]], e[1]))
        for (h, cad), l in H.items():
            d = pega(l); pon({'cuerpo': dict(A='costados', B='frente', C='techo_y_bajos').get(h, h)}.get(nodo, nodo) if not cad and nodo == 'cuerpo' else ('cadenas' if nodo == 'cadenas' else f'cadenas_{nodo}') if cad else nodo if h == 'vidrio' or nodo.startswith('rueda') else f'{nodo}_{h}', d if cad or h == 'vidrio' or len(d['T']) < tope else simplifica(d, tope - 200, .0028), h, c)
    a_fbx(os.path.join(carpeta, X.NOMBRE + '.fbx'), [raiz] + obs); return {o.name: len(o.data.polygons) for o in obs}
