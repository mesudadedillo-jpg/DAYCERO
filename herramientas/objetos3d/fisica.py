"""python fisica.py carpeta_glb   →  fisica.json

Lo que se cae se calcula con la física de Blender: la barricada cuando la rompen y el dron derribado.
Guarda, por nodo y a 30 cuadros, cuánto se movió y giró respecto a su pose quieta (ejes de Blender)."""
import bpy, json, math, os, random, sys
from mathutils import Euler, Matrix, Quaternion, Vector
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, AQUI); GLB = os.path.abspath(sys.argv[1])


def escena(obj, piso=0.):
    bpy.ops.wm.read_factory_settings(use_empty=True); S = bpy.context.scene; S.render.fps = 30; bpy.ops.import_scene.gltf(filepath=os.path.join(GLB, obj+'.glb')); S.frame_set(1)
    bpy.ops.rigidbody.world_add(); W = S.rigidbody_world; W.substeps_per_frame = 40; W.solver_iterations = 60; W.point_cache.frame_start = 1; W.point_cache.frame_end = 200
    bpy.ops.mesh.primitive_cube_add(size=1, location=(0, 0, piso-.5)); p = bpy.context.object; p.scale = (20, 20, 1); p.name = 'PISO'; bpy.ops.object.transform_apply(location=False, rotation=False); pon(p, 'PASSIVE', 0, .9, .1, 'BOX'); return S


def pon(o, tipo, masa, fr, re, forma='CONVEX_HULL'):
    bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active = o; bpy.ops.rigidbody.object_add(type=tipo); r = o.rigid_body
    r.collision_shape = forma; r.friction = fr; r.restitution = re; r.mass = masa or 1; r.use_margin = True; r.collision_margin = .002; r.linear_damping = .10; r.angular_damping = .25; return r


def lanza(o, v, w):
    """velocidad inicial: dos cuadros llevado de la mano y luego se suelta"""
    r = o.rigid_body; r.kinematic = True; r.keyframe_insert('kinematic', frame=1); o.rotation_mode = 'QUATERNION'; p = o.location.copy(); q = o.rotation_quaternion.copy()
    for f in (1, 3): k = (f-1)/30; o.location = p+Vector(v)*k; o.rotation_quaternion = Euler([a*k for a in w]).to_quaternion() @ q; o.keyframe_insert('location', frame=f); o.keyframe_insert('rotation_quaternion', frame=f)
    r.kinematic = True; r.keyframe_insert('kinematic', frame=3); r.kinematic = False; r.keyframe_insert('kinematic', frame=4)
    for c in curvas(o): 
        for k in c.keyframe_points: k.interpolation = 'LINEAR'


def curvas(o):
    a = o.animation_data.action
    try: return a.fcurves
    except AttributeError: return a.layers[0].strips[0].channelbag(o.animation_data.action_slot).fcurves


def corre(S, obs, n):
    ini = {k: (Vector(p), Quaternion(q)) for k, (o, p, q) in obs.items()}; sal = {k: [] for k in obs}
    for f in range(1, n+2):
        S.frame_set(f); dg = bpy.context.evaluated_depsgraph_get()
        for k, (o, p, q) in obs.items():
            m = o.evaluated_get(dg).matrix_world; R = m.to_quaternion() @ ini[k][1].inverted(); T = m.translation-ini[k][0]
            if sal[k] and R.dot(Quaternion(sal[k][-1][3:])) < 0: R.negate()
            sal[k].append([round(x, 5) for x in (*T, *R)])
    return sal


def cajas(S, nombre, marco, piv, lista, masa, giradas=()):
    """cuerpo hecho de varias cajas (tamaño, centro), para que una silla se atore en otra y no ruede como pelota"""
    me = bpy.data.meshes.new(nombre); me.from_pydata([(0, 0, 0), (.01, 0, 0), (0, .01, 0), (0, 0, .01)], [], [(0, 1, 2), (0, 1, 3), (1, 2, 3), (0, 2, 3)]); p = bpy.data.objects.new('C_'+nombre, me); S.collection.objects.link(p); p.location = piv; p.rotation_mode = 'QUATERNION'; bpy.context.view_layer.update()
    r = pon(p, 'ACTIVE', masa, .6, .08); r.collision_shape = 'COMPOUND'
    for tam, c in [(t, Matrix.Translation(c)) for t, c in lista]+list(giradas):
        bpy.ops.mesh.primitive_cube_add(size=1); o = bpy.context.object; o.scale = tam; bpy.ops.object.transform_apply(location=False, rotation=False); o.matrix_world = marco @ c; bpy.context.view_layer.update(); w = o.matrix_world.copy(); o.parent = p; o.matrix_world = w; pon(o, 'ACTIVE', 1, .6, .08, 'BOX')
    return p


def barricada():
    from escuela import Barricada
    from geometria import M
    B = Barricada(); C = {n: Matrix.Translation(B.nodos[n]) @ x for m, n, x in B.inst if m == 'butaca'}; piv = {k: v.copy() for k, v in B.nodos.items()}; MESA = M((0, .020, .420), (0, -5, 1.5))
    SILLA = [((.40, .40, .03), (.01, 0, .45)), ((.05, .38, .30), (-.235, 0, .69)), ((.50, .19, .02), (.17, -.26, .672))]+[((.03, .03, .42), (x, y*.197, .215)) for x in (-.21, .215) for y in (-1, 1)]
    TABLE = [((.034, 1.56, .78), (0, 0, 0))]+[((.69, .036, .036), (-.37, y, z)) for y in (-.70, .70) for z in (-.33, .33)]
    S = escena('barricada'); obs = {}
    imp = dict(cuerpo=((-1.3, .2, .8), (.7, -1.9, 1.1)), tabla_a=((.35, -.2, .4), (.5, .8, .3)), tabla_b=((.5, .2, .7), (-.7, 1.0, -.4)), tabla_c=((.35, -.1, .9), (.9, 1.2, .5)), tabla_d=((.4, -.2, .2), (.3, .6, .3)),
               butaca_a=((.7, -.7, .9), (1.6, 1.9, -.8)), butaca_b=((.2, .3, .2), (.2, .1, .4)), butaca_c=((.9, -.5, .9), (.5, 1.5, .5)), butaca_d=((-1.2, .6, 1.0), (-.5, -1.4, -.6)), cadena=((.45, .1, .3), (.4, .6, .2)), candado=((.8, .2, .5), (2, 2, 0)), bote=((.4, -.2, .1), (0, 0, .5)))
    P = {'cuerpo': cajas(S, 'cuerpo', MESA, piv['cuerpo'], TABLE, 26), **{n: cajas(S, n, x, piv[n], SILLA, 6) for n, x in C.items()}}
    for o in [o for o in S.objects if o.type == 'MESH' and o.name.startswith(('tabla', 'cadena', 'candado', 'bote'))]:
        o.rotation_mode = 'QUATERNION'; P[o.name] = o; pon(o, 'ACTIVE', dict(tabla=2.2, cadena=1.4, candado=.5, bote=1.5)[o.name.split('_')[0]], .6, .12)
    # quién choca con quién: las sillas de arriba nacen enganchadas en la mesa y las tablas, así que esas solo chocan con el piso, la silla caída y el bote
    capa = lambda *c: [k in c for k in range(20)]
    CAPA = dict(butaca_a=(3,), butaca_c=(4,), butaca_d=(5,), cadena=(2,), candado=(2,), butaca_b=(0, 3, 4, 5), bote=(0, 3, 4, 5))
    for n, o in P.items(): o.rigid_body.collision_collections = capa(*CAPA.get(n, (0,)))
    bpy.data.objects['PISO'].rigid_body.collision_collections = capa(0, 1, 2, 3, 4, 5)
    for n, o in P.items(): obs[n] = (o, o.matrix_world.translation.copy(), o.matrix_world.to_quaternion()); lanza(o, *imp[n])
    return corre(S, obs, 112)


def dron():
    S = escena('dron_mensajero'); D = [((.42, .22, .12), (0, 0, .58)), ((.33, .27, .33), (0, 0, .24))]+[((.42, .025, .025), (0, y*.232, .014)) for y in (-1, 1)]+[((.025, .025, .5), (x, y*.17, .27)) for x in (-.12, .12) for y in (-1, 1)]
    L = [((.44, .03, .03), M_(g, .21, .565)) for g in (45, 135, 225, 315)]+[((.06, .06, .09), M_(g, .424, .59)) for g in (45, 135, 225, 315)]+[((.30, .02, .02), M_(g, .424, .645)) for g in (45, 135, 225, 315)]; Z = Vector((0, 0, .40))
    p = cajas(S, 'dron', Matrix.Translation((0, 0, .42)), Vector((0, 0, .82)), D, 9, L); lanza(p, (-.35, .30, .35), (2.6, -1.9, 1.7)); s = corre(S, {'x': (p, Z, (1, 0, 0, 0))}, 159)['x']; sal = []
    for f in s: T, R = Vector(f[:3]), Quaternion(f[3:]); d = Vector((0, 0, .16)); sal.append([round(x, 5) for x in (*(T+R @ d-d), *R)])           # el grupo «vuelo» gira alrededor de z = .56
    return {'vuelo': sal}


def M_(g, r, z): a = math.radians(g); return Matrix.Translation((r*math.cos(a), r*math.sin(a), z)) @ Matrix.Rotation(a, 4, 'Z')


if __name__ == '__main__':
    p = os.path.join(AQUI, 'fisica.json'); d = {'barricada': barricada(), 'dron_mensajero': dron()}
    with open(p, 'w') as f: json.dump(d, f, separators=(',', ':'))
    for o, x in d.items(): print(o, {k: ([round(a, 2) for a in v[-1][:3]], 'más alto', round(max(f[2] for f in v), 2)) for k, v in x.items()}, 'quieto al final:', max(sum(abs(a-b) for a, b in zip(v[-1], v[-8])) for v in x.values()))
