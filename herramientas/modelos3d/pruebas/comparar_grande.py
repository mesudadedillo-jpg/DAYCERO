# comparar.py salida.png : cuerpo base femenino y masculino al estilo de la referencia (frente/espalda, gris, ortográfica)
import sys, json, os; sys.path.insert(0, "/home/claude/gen")
import personaje
personaje.hornear = lambda a, b, tam=1024: None
from personaje import construir
import elenco, humano, bpy, math
from mathutils import Vector
from render import preparar_render, luz
out = sys.argv[1]
PS = [("f", {"fem": 1, "g": 0.86, "an": 0.9, "s": 0.95}), ("m", {})]
imgs = {}
for nombre, P in PS:
    M = elenco.mats("media", False)
    for k in list(M): M[k] = ("liso", (0.42, 0.43, 0.46), 0.6)
    def vestir(E, J, P): humano.cuerpo(E, J, P); elenco.manos(E, J, P); [humano.pie_descalzo(E, J, l, P.get("s", 1)) for l in ("L", "R")]
    rec = elenco.Receta("b" + nombre, dict(P), M, vestir, lambda J: [], {}, {"reposo": ("reposo", None)}); rec._fx_huesos = []; rec.alisar = os.environ.get("ALISAR", "1") == "1"
    r = construir("b" + nombre, rec, "/tmp", caras_web=int(os.environ.get("CARAS", "45000")))
    for o in bpy.data.objects:
        if o.type == "MESH" and o.name != "b" + nombre: o.hide_render = True
    from mathutils import Matrix
    arm = r["arm"]
    import os
    ABR = float(os.environ.get("ABR", "26")); PIER = float(os.environ.get("PIER", "0"))
    for hueso, ang in (("LeftUpperArm", ABR), ("RightUpperArm", -ABR), ("LeftUpperLeg", -PIER), ("RightUpperLeg", PIER)):
        pb = arm.pose.bones[hueso]; h = arm.matrix_world @ pb.head
        pb.matrix = (Matrix.Translation(h) @ Matrix.Rotation(math.radians(ang), 4, "Y") @ Matrix.Translation(-h)) @ pb.matrix
        bpy.context.view_layer.update()
    if os.environ.get("CONTRA") == "1":   # contrapposto: peso en una pierna, codos un poco abiertos
        for hueso, ang, eje in (("LeftLowerArm", -12, "X"), ("RightLowerArm", -12, "X"), ("RightUpperLeg", 4, "Y"), ("RightUpperLeg", -4, "X"), ("RightLowerLeg", 10, "X"), ("LeftUpperLeg", 2, "Y"), ("UpperTorso", 2, "Y"), ("Head", -2, "Y")):
            pb = arm.pose.bones[hueso]; h = arm.matrix_world @ pb.head
            pb.matrix = (Matrix.Translation(h) @ Matrix.Rotation(math.radians(ang), 4, eje) @ Matrix.Translation(-h)) @ pb.matrix
            bpy.context.view_layer.update()
    if os.environ.get("MALLA") == "1":    # cuadrícula de la malla encima, como en la referencia
        ob = bpy.data.objects["b" + nombre]
        w = ob.copy(); bpy.context.scene.collection.objects.link(w); w.hide_render = False
        md = w.modifiers.new("alambre", "WIREFRAME"); md.thickness = 0.0016; md.offset = 1.0; md.use_even_offset = True; md.use_replace = True
        bpy.context.view_layer.update(); ev = w.evaluated_get(bpy.context.evaluated_depsgraph_get()); xs = [v_.co.x for v_ in ev.data.vertices]; print("  alambre eval x", round(min(xs), 3), round(max(xs), 3), flush=True)
        mw = bpy.data.materials.new("alambre"); mw.use_nodes = True; mw.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.08, 0.08, 0.09, 1)
        w.data = w.data.copy(); w.data.materials.clear(); w.data.materials.append(mw)
    if os.environ.get("MALLA") == "2":    # cuadrícula de cuadros (solo para mostrar) sobre la pose
        ob = bpy.data.objects["b" + nombre]
        dg = bpy.context.evaluated_depsgraph_get()
        me = bpy.data.meshes.new_from_object(ob.evaluated_get(dg))
        w = bpy.data.objects.new("alambre", me); bpy.context.scene.collection.objects.link(w)
        personaje.seleccionar(w)
        md = w.modifiers.new("pre", "DECIMATE"); md.ratio = min(1.0, 40000 / max(1, len(me.polygons))); bpy.ops.object.modifier_apply(modifier="pre")
        bpy.ops.object.mode_set(mode="EDIT"); bpy.ops.mesh.select_all(action="SELECT"); bpy.ops.mesh.remove_doubles(threshold=1e-5); bpy.ops.mesh.normals_make_consistent(inside=False); bpy.ops.object.mode_set(mode="OBJECT")
        from mathutils.bvhtree import BVHTree
        import numpy as np_
        base_me = w.data.copy()
        ref_pts = [ob.matrix_world @ v.co for v in me.vertices][::25]
        mejor = None
        for cuad in (int(os.environ.get("CUAD", "1100")), 1300, 900, 1500):
            for seed in (3, 7, 11):
                w.data = base_me.copy()
                try:
                    bpy.ops.object.quadriflow_remesh(target_faces=cuad, use_mesh_symmetry=False, use_preserve_sharp=False, use_preserve_boundary=False, smooth_normals=True, seed=seed)
                except Exception: continue
                bvh = BVHTree.FromPolygons([v.co.copy() for v in w.data.vertices], [list(p_.vertices) for p_ in w.data.polygons])
                ds = np_.array([ (bvh.find_nearest(p_)[3] or 1) for p_ in ref_pts])
                cob = float((ds < 0.012).mean()); print("  cuadricula", cuad, seed, round(cob, 4), flush=True)
                if mejor is None or cob > mejor[0]: mejor = (cob, w.data.copy())
                if cob > 0.998: break
            if mejor and mejor[0] > 0.998: break
        w.data = mejor[1]
        import bmesh as bm_
        b_ = bm_.new(); b_.from_mesh(w.data)
        bvo = BVHTree.FromObject(ob, bpy.context.evaluated_depsgraph_get())
        lejos = {v_ for v_ in b_.verts if (bvo.find_nearest(v_.co)[3] or 1) > 0.03}
        malas = [f_ for f_ in b_.faces if max(e_.calc_length() for e_ in f_.edges) > 0.15 or any(v_ in lejos for v_ in f_.verts)]
        bm_.ops.delete(b_, geom=malas, context="FACES")
        bm_.ops.delete(b_, geom=[v_ for v_ in b_.verts if not v_.link_faces], context="VERTS")
        b_.to_mesh(w.data); b_.free()
        xs = [v_.co.x for v_ in w.data.vertices]; print("  alambre x", round(min(xs), 3), round(max(xs), 3), flush=True)
        ss = w.modifiers.new("sub", "SUBSURF"); ss.levels = ss.render_levels = 1
        sw = w.modifiers.new("pegar", "SHRINKWRAP"); sw.target = ob; sw.wrap_method = "NEAREST_SURFACEPOINT"; sw.offset = 0.0025; sw.wrap_mode = "OUTSIDE_SURFACE"
        personaje.seleccionar(w); bpy.ops.object.modifier_apply(modifier="sub"); bpy.ops.object.modifier_apply(modifier="pegar")
        b_ = bm_.new(); b_.from_mesh(w.data)
        fuera = [v_ for v_ in b_.verts if (bvo.find_nearest(v_.co)[3] or 1) > 0.01]
        bm_.ops.delete(b_, geom=fuera, context="VERTS"); b_.to_mesh(w.data); b_.free()
        md = w.modifiers.new("alambre", "WIREFRAME"); md.thickness = 0.0032; md.offset = 0.0; md.use_even_offset = False; md.use_replace = True
        bpy.context.view_layer.update(); ev = w.evaluated_get(bpy.context.evaluated_depsgraph_get()); xs = [v_.co.x for v_ in ev.data.vertices]; print("  alambre eval x", round(min(xs), 3), round(max(xs), 3), flush=True)
        mw = bpy.data.materials.new("alambre"); mw.use_nodes = True; mw.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.05, 0.05, 0.06, 1)
        w.data.materials.clear(); w.data.materials.append(mw)
    preparar_render("/tmp/_cmp.png", 480, 720, 24); bpy.context.scene.render.film_transparent = True; bpy.context.scene.render.image_settings.color_mode = "RGBA"
    cam = bpy.data.cameras.new("c"); cam.type = "ORTHO"; cam.ortho_scale = 1.95
    co = bpy.data.objects.new("c", cam); bpy.context.scene.collection.objects.link(co); bpy.context.scene.camera = co
    if not bpy.data.objects.get("key"):
        luz("key", "AREA", (2.5, -3, 4), 700, tam=2); luz("fill", "AREA", (-3, -2, 2), 300, tam=3); luz("rim", "AREA", (0, 3, 3), 500, tam=2)
    for lado, ang in (("frente", 0), ("espalda", 180)):
        a = math.radians(ang); c = Vector((0, 0, 0.9))
        co.location = c + Vector((math.sin(a)*6, -math.cos(a)*6, 0)); co.rotation_euler = (c - co.location).to_track_quat("-Z", "Y").to_euler()
        bpy.context.scene.render.filepath = f"/tmp/_cmp_{nombre}_{lado}.png"; bpy.ops.render.render(write_still=True)
        imgs[(nombre, lado)] = f"/tmp/_cmp_{nombre}_{lado}.png"
from PIL import Image
ref = Image.open("/mnt/user-data/uploads/e019ab97-image.webp").convert("RGB").resize((1920, 1440))
orden = [("f", "frente"), ("f", "espalda"), ("m", "espalda"), ("m", "frente")]
c = Image.new("RGB", (1920, 2160), "white"); c.paste(ref, (0, 0))
for i, k in enumerate(orden): c.paste(Image.open(imgs[k]).convert("RGB"), (480*i, 1440))
c.save(out); print("ok")
