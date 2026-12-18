"""Cuerpo continuo (metaballs -> malla) y esqueleto con nombres R15.
Blender: Z arriba, el personaje mira a -Y, su izquierda es +X."""
import bpy, bmesh, math
from mathutils import Vector, Matrix, Quaternion

def limpiar():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    for b in (bpy.data.meshes, bpy.data.materials, bpy.data.images, bpy.data.actions, bpy.data.armatures, bpy.data.metaballs):
        for x in list(b): b.remove(x)

def articulaciones(P):
    """Posiciones de reposo (pose A). P: s escala, an ancho de hombros, ll largo piernas, lb largo brazos, lt torso."""
    s, an, ll, lb, lt = P.get("s",1), P.get("an",1), P.get("ll",1)*1.06, P.get("lb",1), P.get("lt",1)*0.95   # piernas largas como en la referencia
    tob = 0.085; rod = tob + 0.42*ll; cad = rod + 0.43*ll
    pel = cad + 0.04; cin = cad + 0.13; pecho = cin + 0.2*lt; hom = cin + 0.35*lt
    cue = hom + 0.045; cab = cue + 0.15
    ang = math.radians(P.get("abrir_brazo", 38))     # pose A: brazo a 38° de la vertical
    d = Vector((math.sin(ang), 0, -math.cos(ang)))
    J = {}
    J["raiz"] = Vector((0, 0, pel))
    J["cadera"] = Vector((0, 0, pel)); J["cintura"] = Vector((0, 0, cin)); J["pecho"] = Vector((0, 0, pecho))
    J["cuello"] = Vector((0, 0, cue)); J["cabeza"] = Vector((0, 0, cab)); J["coronilla"] = Vector((0, 0, cab + 0.11))
    for lado, sx in (("L", 1), ("R", -1)):
        h = Vector((sx*(0.165 + 0.006*(1 - P.get('fem', 0)))*an, 0.01, hom))
        dd = Vector((sx*d.x, 0, d.z))
        J["hombro_"+lado] = h
        J["codo_"+lado] = h + dd*0.285*lb
        J["muneca_"+lado] = J["codo_"+lado] + dd*0.255*lb
        J["dedos_"+lado] = J["muneca_"+lado] + dd*0.17*lb
        J["clav_"+lado] = Vector((sx*0.03, 0, hom - 0.01))
        J["cad_"+lado] = Vector((sx*0.082*an, 0, cad))
        J["rod_"+lado] = Vector((sx*0.094*an, -0.005, rod))
        J["tob_"+lado] = Vector((sx*0.104*an, 0.01, tob))
        J["punta_"+lado] = Vector((sx*0.115*an, -0.15, 0.025))
        ap = math.radians(P.get("abrir_pierna", 0))      # piernas esculpidas ya abiertas (para la base posada)
        if ap:
            c0 = J["cad_"+lado]
            for k_ in ("rod_", "tob_", "punta_"):
                v = J[k_+lado] - c0
                J[k_+lado] = c0 + Vector((v.x*math.cos(ap) + sx*(-v.z)*math.sin(ap), v.y, v.z*math.cos(ap) + sx*v.x*math.sin(ap)))
            J["punta_"+lado].z = 0.025
    return {k: v*s for k, v in J.items()}

# R15: HumanoidRootPart > LowerTorso > UpperTorso > Head ; brazos y piernas
HUESOS = [
    ("HumanoidRootPart", None, "raiz", None),
    ("LowerTorso", "HumanoidRootPart", "cadera", "cintura"),
    ("UpperTorso", "LowerTorso", "cintura", "cuello"),
    ("Head", "UpperTorso", "cuello", "coronilla"),
    ("LeftUpperArm", "UpperTorso", "hombro_L", "codo_L"), ("LeftLowerArm", "LeftUpperArm", "codo_L", "muneca_L"),
    ("LeftHand", "LeftLowerArm", "muneca_L", "dedos_L"),
    ("RightUpperArm", "UpperTorso", "hombro_R", "codo_R"), ("RightLowerArm", "RightUpperArm", "codo_R", "muneca_R"),
    ("RightHand", "RightLowerArm", "muneca_R", "dedos_R"),
    ("LeftUpperLeg", "LowerTorso", "cad_L", "rod_L"), ("LeftLowerLeg", "LeftUpperLeg", "rod_L", "tob_L"),
    ("LeftFoot", "LeftLowerLeg", "tob_L", "punta_L"),
    ("RightUpperLeg", "LowerTorso", "cad_R", "rod_R"), ("RightLowerLeg", "RightUpperLeg", "rod_R", "tob_R"),
    ("RightFoot", "RightLowerLeg", "tob_R", "punta_R"),
]

def armar_esqueleto(J, extra=()):
    arm = bpy.data.armatures.new("Esqueleto")
    ob = bpy.data.objects.new("Esqueleto", arm)
    bpy.context.scene.collection.objects.link(ob)
    bpy.context.view_layer.objects.active = ob
    bpy.ops.object.mode_set(mode="EDIT")
    for nombre, padre, a, b in list(HUESOS) + list(extra):
        e = arm.edit_bones.new(nombre)
        e.head = J[a] if isinstance(a, str) else Vector(a)
        if b is None:
            e.tail = e.head + Vector((0, 0, 0.12))
        else:
            e.tail = J[b] if isinstance(b, str) else Vector(b)
        # rodillas al frente: el eje X local del hueso apunta a la izquierda del personaje
        e.align_roll(Vector((0, 0, 1)) if nombre.endswith("Foot") else Vector((0, -1, 0)) if "Arm" in nombre or "Hand" in nombre else Vector((0, -1, 0)))
        if padre:
            e.parent = arm.edit_bones[padre]
            e.use_connect = False
    bpy.ops.object.mode_set(mode="OBJECT")
    return ob

def metaball_cuerpo(nombre, elementos, res=0.012, umbral=0.6):
    mb = bpy.data.metaballs.new(nombre)
    mb.resolution = res; mb.render_resolution = res; mb.threshold = umbral
    ob = bpy.data.objects.new(nombre, mb)
    bpy.context.scene.collection.objects.link(ob)
    for el in elementos:
        tipo, co, radio = el[0], el[1], el[2]
        e = mb.elements.new(type=tipo)
        e.co = co; e.radius = radio
        e.stiffness = el[4] if len(el) > 4 and el[4] else 2.0
        if tipo in ("ELLIPSOID", "CAPSULE", "CUBE"):
            sx, sy, sz = el[3] if len(el) > 3 and el[3] else (1, 1, 1)
            e.size_x, e.size_y, e.size_z = sx, sy, sz
        if len(el) > 5 and el[5] is not None:
            e.rotation = el[5]
    return ob

def a_malla(ob):
    bpy.ops.object.select_all(action="DESELECT")
    ob.select_set(True); bpy.context.view_layer.objects.active = ob
    bpy.ops.object.convert(target="MESH")
    m = bpy.context.view_layer.objects.active
    return m

def capsula(a, b, r, rigidez=2.0):
    """Elemento CAPSULE entre dos puntos (radio r)."""
    a, b = Vector(a), Vector(b)
    d = b - a
    L = d.length
    q = Vector((1, 0, 0)).rotation_difference(d.normalized()) if L > 1e-6 else Quaternion()
    return ("CAPSULE", (a + b) / 2, r, (max(L / 2, 1e-4), 1, 1), rigidez, q)

def elipsoide(c, r, esc=(1, 1, 1), rigidez=2.0, rot=None):
    return ("ELLIPSOID", Vector(c), r, esc, rigidez, rot)
