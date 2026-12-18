"""Dibuja solo las armas en la mano (pose de reposo del esqueleto) para revisar la hoja."""
import sys, math; sys.path.insert(0, "/home/claude/gen")
import bpy, numpy as np, elenco, cuerpo, armas
from render import preparar_render, luz
from mathutils import Vector
from PIL import Image
casos = [("elena_3", lambda J: armas.machete(J, "R")), ("ivan_2", lambda J: armas.hacha(J, "R")), ("josh_2", lambda J: armas.guillotina(J, "R"))]
R = elenco.construir_elenco()
W, H = 360, 360
fila = []
for cid, f in casos:
    for o in list(bpy.data.objects): bpy.data.objects.remove(o)
    J = cuerpo.articulaciones(R[cid].P)
    f(J).objeto()
    for k in ("muneca_R", "codo_R", "hombro_R"):
        bpy.ops.mesh.primitive_uv_sphere_add(radius=0.025, location=J[k])
    bpy.ops.mesh.primitive_cylinder_add(radius=0.02, depth=0.01, location=Vector(J["muneca_R"]) + Vector((0, 0, 0)))
    preparar_render("/tmp/_av.png", W, H, 12)
    luz("key", "AREA", (2, -3, 3), 500, tam=3); luz("fill", "AREA", (-3, -1, 2), 200, tam=3)
    cam = bpy.data.cameras.new("c"); cam.lens = 50; co = bpy.data.objects.new("c", cam); bpy.context.scene.collection.objects.link(co); bpy.context.scene.camera = co
    c = Vector(J["muneca_R"]) + Vector((0, -0.15, 0.05))
    for az in (0, -90):     # de frente y desde su derecha
        a = math.radians(az); co.location = c + Vector((math.sin(a)*1.4, -math.cos(a)*1.4, 0.15))
        co.rotation_euler = (c - co.location).to_track_quat("-Z", "Y").to_euler()
        fn = f"/tmp/_av_{cid}_{az}.png"; bpy.context.scene.render.filepath = fn; bpy.ops.render.render(write_still=True); fila.append(Image.open(fn).copy())
h = Image.new("RGB", (W*len(fila), H))
for i, im in enumerate(fila): h.paste(im, (i*W, 0))
h.save(sys.argv[1]); print("FIN")
