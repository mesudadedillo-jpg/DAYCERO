"""Hoja de contacto: varias poses de una acción en una imagen."""
import bpy, math, os
import numpy as np
from mathutils import Vector
from render import preparar_render, luz

def hoja(arm, accion, ruta, cuadros, angulo=90, dist=3.2, centro=(0, 0, 0.9), tam=(360, 480), muestras=10):
    preparar_render("/tmp/_c.png", tam[0], tam[1], muestras)
    cam = bpy.data.cameras.new("camh"); cam.lens = 50
    co = bpy.data.objects.new("camh", cam); bpy.context.scene.collection.objects.link(co)
    a = math.radians(angulo)
    co.location = Vector(centro) + Vector((math.sin(a)*dist, -math.cos(a)*dist, 0.12*dist))
    co.rotation_euler = (Vector(centro) - co.location).to_track_quat("-Z", "Y").to_euler()
    bpy.context.scene.camera = co
    if not bpy.data.objects.get("key"):
        luz("key", "AREA", (2.5, -3, 4), 700, tam=2); luz("fill", "AREA", (-3, -2, 2), 250, (0.8, 0.88, 1), tam=3); luz("rim", "AREA", (0, 3, 3), 400, tam=2)
    arm.animation_data.action = bpy.data.actions[accion]
    try:
        slot = bpy.data.actions[accion].slots[0]; arm.animation_data.action_slot = slot
    except Exception: pass
    imgs = []
    for f in cuadros:
        bpy.context.scene.frame_set(f)
        bpy.context.scene.render.filepath = f"/tmp/_c{os.getpid()}_{f}.png"
        bpy.ops.render.render(write_still=True)
        im = bpy.data.images.load(f"/tmp/_c{os.getpid()}_{f}.png")
        imgs.append(np.array(im.pixels[:]).reshape(tam[1], tam[0], 4)[::-1])
        bpy.data.images.remove(im)
    hojaimg = np.concatenate(imgs, 1)
    h, w = hojaimg.shape[:2]
    out = bpy.data.images.new("hoja", w, h); out.pixels = hojaimg[::-1].ravel()
    out.filepath_raw = ruta; out.file_format = "PNG"; out.save()
    bpy.data.objects.remove(co)
