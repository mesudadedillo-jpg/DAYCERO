import bpy, math
from mathutils import Vector

def preparar_render(ruta, ancho=640, alto=800, muestras=24):
    sc = bpy.context.scene
    sc.render.engine = "CYCLES"
    sc.cycles.device = "CPU"
    sc.cycles.samples = muestras
    sc.cycles.use_denoising = True
    sc.render.resolution_x, sc.render.resolution_y = ancho, alto
    sc.render.film_transparent = False
    sc.render.use_motion_blur = False
    sc.render.filepath = ruta
    sc.render.image_settings.file_format = "PNG"
    w = bpy.data.worlds.new("mundo"); sc.world = w
    w.use_nodes = True
    w.node_tree.nodes["Background"].inputs[0].default_value = (0.55, 0.57, 0.6, 1)
    w.node_tree.nodes["Background"].inputs[1].default_value = 0.6

def luz(nombre, tipo, pos, energia, color=(1, 1, 1), tam=1.0):
    l = bpy.data.lights.new(nombre, tipo); l.energy = energia; l.color = color
    if tipo == "AREA": l.size = tam
    o = bpy.data.objects.new(nombre, l); o.location = pos
    d = Vector((0, 0, 1)) - Vector(pos)
    o.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()
    bpy.context.scene.collection.objects.link(o)

def foto(ruta, centro, dist, angulo=35, alto=0.15, lente=50, muestras=24, ancho=640, altoimg=800):
    preparar_render(ruta, ancho, altoimg, muestras)
    cam = bpy.data.cameras.new("cam"); cam.lens = lente
    co = bpy.data.objects.new("cam", cam); bpy.context.scene.collection.objects.link(co)
    a = math.radians(angulo)
    co.location = Vector(centro) + Vector((math.sin(a) * dist, -math.cos(a) * dist, alto * dist))
    co.rotation_euler = (Vector(centro) - co.location).to_track_quat("-Z", "Y").to_euler()
    bpy.context.scene.camera = co
    luz("key", "AREA", (2.5, -3, 4), 700, tam=2)
    luz("fill", "AREA", (-3, -2, 2), 250, (0.8, 0.88, 1), tam=3)
    luz("rim", "AREA", (0, 3, 3), 400, tam=2)
    # piso
    bpy.ops.mesh.primitive_plane_add(size=20)
    p = bpy.context.active_object
    m = bpy.data.materials.new("piso"); m.use_nodes = True
    m.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.5, 0.5, 0.52, 1)
    p.data.materials.append(m)
    bpy.ops.render.render(write_still=True)
    for o in (co, p): bpy.data.objects.remove(o)
