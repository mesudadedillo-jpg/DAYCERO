"""Construye un personaje y saca vistas de frente, 3/4, lado y espalda. uso: python prev_brief.py cid salida_dir"""
import sys, os, math; sys.path.insert(0, "/home/claude/gen")
import bpy, numpy as np, elenco, fx
from personaje import construir
from render import preparar_render, luz
from mathutils import Vector
cid, out = sys.argv[1], sys.argv[2]; os.makedirs(out, exist_ok=True)
rec = elenco.construir_elenco()[cid]
efectos, rec._fx_huesos = fx.plan(rec)
r = construir(cid, rec, "/tmp/_prev_" + cid)
s = rec.P.get("s", 1)
W, H = 420, 640
preparar_render("/tmp/_p.png", W, H, 20)
luz("key", "AREA", (2.5, -3, 4), 700, tam=2); luz("fill", "AREA", (-3, -2, 2), 250, (0.8, 0.88, 1), tam=3); luz("rim", "AREA", (0, 3, 3), 400, tam=2)
cam = bpy.data.cameras.new("cam"); cam.lens = 60
co = bpy.data.objects.new("cam", cam); bpy.context.scene.collection.objects.link(co); bpy.context.scene.camera = co
imgs = []
for i, ang in enumerate((0, 35, 90, 180)):
    a = math.radians(ang); c = Vector((0, 0, 0.9 * s)); d = 3.6 * s
    co.location = c + Vector((math.sin(a) * d, -math.cos(a) * d, 0.1 * d))
    co.rotation_euler = (c - co.location).to_track_quat("-Z", "Y").to_euler()
    f = f"{out}/_{cid}_{i}.png"; bpy.context.scene.render.filepath = f; bpy.ops.render.render(write_still=True); imgs.append(f)
from PIL import Image
ims = [Image.open(f) for f in imgs]; hoja = Image.new("RGB", (W * 4, H))
for i, im in enumerate(ims): hoja.paste(im, (i * W, 0))
hoja.save(f"{out}/{cid}.png")
for f in imgs: os.remove(f)
print("FIN", cid, flush=True)
