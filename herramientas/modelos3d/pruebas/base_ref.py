# base_ref.py salida_dir : cuerpos base (mujer/hombre) igual que la referencia.
# Pose contrapposto, malla de cuadros grande y limpia que sigue la superficie, cámara en perspectiva.
# env: CUAL=f|m  QN=caras de la cuadrícula  EXPORT=1 guarda .blend/.glb/.fbx  POSE=json con ángulos extra
import sys, json, os, math; sys.path.insert(0, "/home/claude/gen"); sys.path.insert(0, "/home/claude/pruebas")
import numpy as np
import personaje
personaje.hornear = lambda a, b, tam=1024: None
from personaje import construir
import elenco, humano, bpy, bmesh
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree
from render import preparar_render, luz
out = sys.argv[1]; os.makedirs(out, exist_ok=True)
CUAL = os.environ.get("CUAL", "f")
P = {"f": {"fem": 1, "g": 0.92, "an": 0.96, "s": 0.95, "sin_rasgos": 1, "abrir_brazo": 13, "cab_ancho": 1.06, "abrir_pierna": 6, "cab_escala": 1.1}, "m": {"an": 1.0, "sin_rasgos": 1, "abrir_brazo": 17, "cab_ancho": 1.1, "abrir_pierna": 8, "cab_escala": 1.1}}[CUAL]
for k_, v_ in json.loads(os.environ.get("PX", "{}")).items(): P[k_] = v_
NOM = {"f": "mujer", "m": "hombre"}[CUAL]
GRIS = (0.36, 0.375, 0.41)

M = elenco.mats("media", False)
for k in list(M): M[k] = ("liso", GRIS, 0.55)
def vestir(E, J, P):
    humano.cuerpo(E, J, P); elenco.manos(E, J, P, L="relajada", R="relajada")
    for l in ("L", "R"): humano.pie_descalzo(E, J, l, P.get("s", 1))
rec = elenco.Receta("b" + CUAL, dict(P), M, vestir, lambda J: [], {}, {"reposo": ("reposo", None)}); rec._fx_huesos = []
r = construir("b" + CUAL, rec, "/tmp", caras_web=int(os.environ.get("CARAS", "45000")))
arm = r["arm"]; ob = bpy.data.objects["b" + CUAL]
for o in list(bpy.data.objects):
    if o.type == "MESH" and o is not ob: bpy.data.objects.remove(o)
if arm.animation_data: arm.animation_data_clear()

ISO = os.environ.get("REJ", "iso") == "iso"
if not ISO:
    # ---------- cuadrícula en reposo (simétrica) ----------
    QN = int(os.environ.get("QN", {"f": "1500", "m": "1700"}[CUAL]))
    dg0 = bpy.context.evaluated_depsgraph_get()
    rest_me = bpy.data.meshes.new_from_object(ob.evaluated_get(dg0))
    w = bpy.data.objects.new(NOM + "_cuadros", rest_me); bpy.context.scene.collection.objects.link(w); w.matrix_world = ob.matrix_world.copy()
    personaje.seleccionar(w)
    md = w.modifiers.new("pre", "DECIMATE"); md.ratio = min(1.0, 40000 / max(1, len(rest_me.polygons))); bpy.ops.object.modifier_apply(modifier="pre")
    bpy.ops.object.mode_set(mode="EDIT"); bpy.ops.mesh.select_all(action="SELECT"); bpy.ops.mesh.remove_doubles(threshold=1e-5); bpy.ops.mesh.normals_make_consistent(inside=False); bpy.ops.object.mode_set(mode="OBJECT")
    bvh_r = BVHTree.FromObject(ob, dg0)
    base_me = w.data.copy(); mejor = None
    for seed in [int(x) for x in os.environ.get("SEEDS", "3,7,11").split(",")]:
        w.data = base_me.copy()
        try: bpy.ops.object.quadriflow_remesh(target_faces=QN, use_mesh_symmetry=os.environ.get("SIM", "1") == "1", use_preserve_sharp=False, use_preserve_boundary=False, smooth_normals=True, seed=seed)
        except Exception as e: print("quadriflow", e); continue
        nq = sum(1 for p_ in w.data.polygons if len(p_.vertices) == 4) / max(1, len(w.data.polygons))
        lejos = sum(1 for v in w.data.vertices if (bvh_r.find_nearest(w.matrix_world @ v.co)[3] or 1) > 0.02) / max(1, len(w.data.vertices))
        sc = nq - 3 * lejos; print("  cuadricula", seed, len(w.data.polygons), round(nq, 3), round(lejos, 4), flush=True)
        if mejor is None or sc > mejor[0]: mejor = (sc, w.data.copy())
    w.data = mejor[1]
    sd = w.modifiers.new("seguir", "SURFACE_DEFORM"); sd.target = ob
    personaje.seleccionar(w); bpy.ops.object.surfacedeform_bind(modifier="seguir")


if os.environ.get("EXPORT") == "1":
    n0 = ob.name; ob.name = "cuerpo_" + NOM; arm.name = "esqueleto_R15"
    for x in bpy.context.selected_objects: x.select_set(False)
    ob.select_set(True); arm.select_set(True); bpy.context.view_layer.objects.active = arm
    bpy.ops.export_scene.gltf(filepath=f"{out}/{NOM}_rig_R15.glb", use_selection=True, export_animations=False)
    bpy.ops.export_scene.fbx(filepath=f"{out}/{NOM}_rig_R15.fbx", use_selection=True, add_leaf_bones=False, bake_anim=False, object_types={"ARMATURE", "MESH"})
    ob.name = n0

# ---------- pose ----------
def girar(hueso, ang, eje):
    pb = arm.pose.bones[hueso]; h = arm.matrix_world @ pb.head
    pb.matrix = (Matrix.Translation(h) @ Matrix.Rotation(math.radians(ang), 4, eje) @ Matrix.Translation(-h)) @ pb.matrix
    bpy.context.view_layer.update()
# peso en la pierna izquierda: cadera izquierda sube, la derecha baja; hombros al revés
POSE = {"f": dict(abr=2, codo=22, cad=3, tor=-3, cab=2, apoyo=1, libre=5, rodilla=6, muslo=-3, pie=0, mu=4),
        "m": dict(abr=3, codo=20, cad=4, tor=-3.5, cab=1.5, apoyo=-1, libre=7, rodilla=5, muslo=-2, pie=0, mu=6)}[CUAL]
POSE.update(json.loads(os.environ.get("POSE", "{}")))
q = POSE
girar("LowerTorso", -q["cad"], "Y")                       # inclina la cadera (sube la izquierda)
girar("UpperTorso", -q["tor"], "Y")                       # hombros en sentido contrario
girar("Head", -q["cab"], "Y")
girar("LeftUpperLeg", q["cad"] + q["apoyo"], "Y")         # pierna de apoyo casi vertical bajo la cadera
girar("RightUpperLeg", q["cad"] + q["libre"], "Y")        # pierna libre hacia afuera
girar("RightUpperLeg", q["muslo"], "X")                   # rodilla libre un poco al frente
girar("RightLowerLeg", q["rodilla"], "X")
girar("RightFoot", q["pie"], "X")
girar("LeftUpperArm", q["abr"] + q["mu"] * 0, "Y"); girar("RightUpperArm", -q["abr"], "Y")   # brazos cerca del torso
girar("LeftUpperArm", -q["mu"], "X"); girar("RightUpperArm", -q["mu"], "X")
girar("LeftLowerArm", -q["codo"], "X"); girar("RightLowerArm", -q["codo"], "X")             # codos flexionados
girar("LeftLowerArm", q["codo"] * 0.35, "Y"); girar("RightLowerArm", -q["codo"] * 0.35, "Y")
dg = bpy.context.evaluated_depsgraph_get()
me = bpy.data.meshes.new_from_object(ob.evaluated_get(dg))
pose = bpy.data.objects.new(NOM + "_posado", me); bpy.context.scene.collection.objects.link(pose); pose.matrix_world = ob.matrix_world.copy()
personaje.seleccionar(pose); bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
zs = [v.co.z for v in me.vertices]; zmin = min(zs)
for v in me.vertices: v.co.z -= zmin                       # los pies al piso
me.update()
for p_ in me.polygons: p_.use_smooth = True
# alisado extra de pelvis y muslos (sin tocar brazos ni manos): quita escalones y pellizcos del esculpido
if os.environ.get("ALISA", "1") == "1":
    gi_ = {g.index: g.name for g in ob.vertex_groups}
    Bz = {b.name: (ob.matrix_world @ b.head_local).z for b in arm.data.bones} if False else None
    Rz = np.array([(ob.matrix_world @ v.co).z for v in ob.data.vertices])
    hb = {b.name: (arm.matrix_world @ b.head_local) for b in arm.data.bones}
    zr = hb["LeftLowerLeg"].z + 0.06; zw = hb["UpperTorso"].z + 0.04
    vg = pose.vertex_groups.new(name="alisa")
    for v in ob.data.vertices:
        brazo = sum(g.weight for g in v.groups if any(k in gi_.get(g.group, "") for k in ("Arm", "Hand")))
        z = Rz[v.index]
        if brazo > 0.02 or z < zr - 0.08 or z > zw + 0.08: continue
        t = min(1.0, (z - (zr - 0.08)) / 0.08, ((zw + 0.08) - z) / 0.08)
        w = t * t * (3 - 2 * t) * (1 - min(1.0, brazo / 0.02))
        if w > 0: vg.add([v.index], w, "REPLACE")
    md = pose.modifiers.new("alisa", "LAPLACIANSMOOTH"); md.vertex_group = "alisa"
    md.iterations = int(os.environ.get("ALISA_IT", "24")); md.lambda_factor = float(os.environ.get("ALISA_L", "0.6")); md.lambda_border = 0; md.use_volume_preserve = True; md.use_normalized = True
    personaje.seleccionar(pose); bpy.ops.object.modifier_apply(modifier="alisa")
    me = pose.data

if ISO:
    import rejilla
    R = np.array([(ob.matrix_world @ v.co)[:] for v in ob.data.vertices]); lab, G = rejilla.etiquetas(ob)
    B = arm.data.bones; W = arm.matrix_world
    hd = lambda n: np.array((W @ B[n].head_local)[:]); tl = lambda n: np.array((W @ B[n].tail_local)[:])
    zc = hd("Head")[2]
    ejes = {"tronco": ([(0, 0.01, 0.3), (0, 0.01, zc)], (0, -1, 0)), "cabeza": ([(0, 0.0, zc - 0.05), (0, 0.0, zc + 0.4)], (0, -1, 0))}
    for L, n in (("L", "Left"), ("R", "Right")):
        ejes["brazo" + L] = ([hd(n + "UpperArm"), hd(n + "LowerArm"), hd(n + "Hand"), tl(n + "Hand")], (0, -1, 0))
        ejes["pierna" + L] = ([hd(n + "UpperLeg"), hd(n + "LowerLeg"), tl(n + "LowerLeg")], (0, -1, 0))
        ejes["pie" + L] = ([hd(n + "Foot"), tl(n + "Foot")], (0, 0, 1))
    # la pelvis entera es del tronco: la costura con el muslo baja hasta la ingle (sin "short" en la cintura)
    T0 = float(os.environ.get("T0", "0.085"))
    for L, n, sx_ in (("L", "Left", 1), ("R", "Right", -1)):
        h0 = hd(n + "UpperLeg"); dl = hd(n + "LowerLeg") - h0; dl /= np.linalg.norm(dl)
        sd = (R - h0) @ dl - T0
        lado = (R[:, 0] * np.sign(h0[0]) > -0.005) & (R[:, 2] < h0[2] + 0.12)
        m = lado & ((lab == "tronco") | (lab == "pierna" + L))
        gp = G["pierna" + L].copy(); gt = G["tronco"].copy()
        gp[m] = np.clip(sd[m] * 12, -1, 1); gt[m] = np.clip(-sd[m] * 12, -1, 1)
        G["pierna" + L] = gp; G["tronco"] = gt
        lab = np.where(m & (sd > 0), "pierna" + L, np.where(m & (sd <= 0), "tronco", lab))
    pasos = {"tronco": 0.045, "cabeza": 0.034, "brazoL": 0.04, "brazoR": 0.04, "piernaL": 0.048, "piernaR": 0.048, "pieL": 0.035, "pieR": 0.035}
    cols = {"tronco": 24, "cabeza": 14, "brazoL": 8, "brazoR": 8, "piernaL": 12, "piernaR": 12, "pieL": 8, "pieR": 8}
    for k, v in json.loads(os.environ.get("PASOS", "{}")).items(): pasos[k] = v
    for k, v in json.loads(os.environ.get("COLS", "{}")).items(): cols[k] = v
    if os.environ.get("DEPURA"):
        from collections import Counter
        z0 = hd("LeftUpperLeg")[2]; zw = hd("UpperTorso")[2]
        sel = [i for i, r_ in enumerate(R) if abs(r_[0]) < 0.1 and r_[1] < 0 and z0 - 0.1 < r_[2] < z0]
        print("DEP hip", round(z0, 3), "waist", round(zw, 3), Counter(lab[sel]).most_common(), flush=True)
        for p_ in G: print("DEP", p_, np.round(np.percentile(G[p_][sel], [5, 50, 95]), 3))
        gi = {g.index: g.name for g in ob.vertex_groups}
        v = ob.data.vertices[sel[len(sel)//2]]; print("DEP grupos", [(gi[g.group], round(g.weight, 3)) for g in v.groups])
        me.calc_loop_triangles(); tri = np.array([lt.vertices[:] for lt in me.loop_triangles])
        uu, aa = rejilla.campos(R, np.array(["tronco"] * len(R)), {"tronco": ejes["tronco"]})
        Pr = R.copy()
        segs = rejilla._iso(tri[(G["tronco"][tri] > -0.25).any(1)], uu, 0.045, Pr, desf=0.5, aux=G["tronco"])
        zs = np.array([ (a[2] + b[2]) / 2 for a, b in segs]); ys = np.array([ (a[1] + b[1]) / 2 for a, b in segs])
        print("DEP filas z", np.unique(np.round(zs[ys < -0.05], 2)))
        print("DEP tronco u rango", uu.min(), uu.max())
        sys.exit(0)
    lin = rejilla.rejilla(me, R, lab, ejes, pasos, cols, NOM + "_lineas", grosor=float(os.environ.get("GROSOR", "0.0011")), G=G)
    ob.hide_set(True); ob.hide_render = True
else:
    # ---------- cuadrícula posada ----------
    bvh_c = BVHTree.FromObject(pose, bpy.context.evaluated_depsgraph_get())
    dg = bpy.context.evaluated_depsgraph_get()
    qm = bpy.data.meshes.new_from_object(w.evaluated_get(dg)); qm.transform(w.matrix_world)
    for v in qm.vertices: v.co.z -= zmin
    w.modifiers.clear(); w.data = qm; w.matrix_world = Matrix.Identity(4)
    ob.hide_set(True); ob.hide_render = True
    b = bmesh.new(); b.from_mesh(w.data)
    malas = [f for f in b.faces if any((bvh_c.find_nearest(v.co)[3] or 1) > 0.025 for v in f.verts) or max(e.calc_length() for e in f.edges) > 0.12]
    bmesh.ops.delete(b, geom=malas, context="FACES")
    bmesh.ops.delete(b, geom=[v for v in b.verts if not v.link_faces], context="VERTS")
    for v in b.verts:                                          # pega los vértices a la piel
        loc = bvh_c.find_nearest(v.co)[0]
        if loc is not None: v.co = loc
    b.to_mesh(w.data); b.free()
    # líneas: solo aristas, subdivididas y pegadas a la superficie, luego tubos finos
    e_me = w.data.copy(); lin = bpy.data.objects.new(NOM + "_lineas", e_me); bpy.context.scene.collection.objects.link(lin)
    b = bmesh.new(); b.from_mesh(e_me)
    bmesh.ops.delete(b, geom=list(b.faces), context="FACES_ONLY")
    bmesh.ops.subdivide_edges(b, edges=list(b.edges), cuts=4, use_grid_fill=False)
    for v in b.verts:
        loc, nor, _, _ = bvh_c.find_nearest(v.co)
        if loc is not None: v.co = loc + nor * 0.0012
    b.to_mesh(e_me); b.free()
    personaje.seleccionar(lin); bpy.ops.object.convert(target="CURVE")
    lin.data.bevel_depth = float(os.environ.get("GROSOR", "0.0011")); lin.data.bevel_resolution = 1
    mw = bpy.data.materials.new("lineas"); mw.use_nodes = True; mw.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.07, 0.075, 0.085, 1)
    mw.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.8
    lin.data.materials.append(mw)
    w.hide_set(True); w.hide_render = True
    print("cuadros", len(w.data.polygons), flush=True)


# ---------- render ----------
if os.environ.get("DEPURA2"): sys.exit(0)
if os.environ.get("SOLO_LINEAS"):
    hm = bpy.data.materials.new("holdout"); hm.use_nodes = True; nt = hm.node_tree
    for n_ in list(nt.nodes): nt.nodes.remove(n_)
    ho = nt.nodes.new("ShaderNodeHoldout"); ou = nt.nodes.new("ShaderNodeOutputMaterial"); nt.links.new(ho.outputs[0], ou.inputs[0])
    pose.data.materials.clear(); pose.data.materials.append(hm)
    for p_ in pose.data.polygons: p_.material_index = 0
preparar_render("/tmp/_b.png", int(os.environ.get("ANCHO", "600")), 1440, int(os.environ.get("MUESTRAS", "24")))
sc_ = bpy.context.scene; sc_.render.film_transparent = True; sc_.render.image_settings.color_mode = "RGBA"
cam = bpy.data.cameras.new("c"); cam.lens = 85
co = bpy.data.objects.new("c", cam); sc_.collection.objects.link(co); sc_.camera = co
luz("key", "AREA", (2.5, -3, 4), 700, tam=2); luz("fill", "AREA", (-3, -2, 2), 300, tam=3); luz("rim", "AREA", (0, 3, 3), 500, tam=2); luz("rim2", "AREA", (-2.5, 3, 2.5), 300, tam=2)
ZC = float(os.environ.get("ZC", "0.9")); DIST = float(os.environ.get("DIST", "4.8"))
VISTAS = {"f": (("frente", 0), ("espalda", 200)), "m": (("espalda", 165), ("frente", 8))}[CUAL]
for lado, ang in VISTAS:
    a = math.radians(ang); c = Vector((0, 0, ZC)); d = DIST
    co.location = Vector((math.sin(a) * d, -math.cos(a) * d, float(os.environ.get('CAMZ', '1.3')))); co.rotation_euler = (c - co.location).to_track_quat("-Z", "Y").to_euler()
    sc_.render.filepath = f"{out}/{NOM}_{lado}.png"; bpy.ops.render.render(write_still=True)
if os.environ.get("EXPORT") == "1":
    lin.data.bevel_resolution = 0; bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get()
    lm = bpy.data.meshes.new_from_object(lin.evaluated_get(dg)); lo = bpy.data.objects.new(NOM + "_malla_cuadros", lm); sc_.collection.objects.link(lo)
    lm.materials.clear(); lm.materials.append(lin.data.materials[0])
    for x in bpy.context.selected_objects: x.select_set(False)
    pose.select_set(True); lo.select_set(True); bpy.context.view_layer.objects.active = pose
    bpy.ops.export_scene.gltf(filepath=f"{out}/{NOM}_posado_con_malla.glb", use_selection=True, export_animations=False)
    bpy.ops.wm.obj_export(filepath=f"{out}/{NOM}_posado_con_malla.obj", export_selected_objects=True, export_materials=True)
    bpy.data.objects.remove(lo)
    bpy.ops.wm.save_as_mainfile(filepath=f"{out}/{NOM}_base.blend", compress=True)
print("fin", NOM)
