"""Foto de control de un escenario: python previa.py entrada.glb salida.png [ocultar_techo]"""
import sys, math, bpy
from mathutils import Vector
src, dst = sys.argv[1], sys.argv[2]
ocultar = len(sys.argv) > 3
dentro = len(sys.argv) > 4
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=src)
obs = [o for o in bpy.context.scene.objects if o.type == "MESH"]
for o in obs:
    if ocultar and o.name.startswith(("techo", "lamparas")): o.hide_render = True
mn = Vector((1e9,)*3); mx = Vector((-1e9,)*3)
for o in obs:
    if o.hide_render: continue
    for c in o.bound_box:
        p = o.matrix_world @ Vector(c); mn = Vector(map(min, mn, p)); mx = Vector(map(max, mx, p))
c = (mn + mx)/2; d = (mx - mn).length
cam = bpy.data.cameras.new("c"); co = bpy.data.objects.new("c", cam); bpy.context.scene.collection.objects.link(co)
co.location = c + Vector((d*0.55, -d*0.75, d*0.6))
if dentro:
    co.location = Vector((mn.x + (mx.x - mn.x)*0.92, mn.y + (mx.y - mn.y)*0.12, 1.7))
    c = Vector((c.x - (mx.x - mn.x)*0.1, c.y, 1.2))
co.rotation_euler = (c - co.location).to_track_quat("-Z", "Y").to_euler()
cam.lens = 18 if dentro else 30
bpy.context.scene.camera = co
sol = bpy.data.lights.new("s", "SUN"); sol.energy = 3; so = bpy.data.objects.new("s", sol); bpy.context.scene.collection.objects.link(so)
so.rotation_euler = (math.radians(50), math.radians(10), math.radians(30))
w = bpy.data.worlds.new("w"); bpy.context.scene.world = w; w.use_nodes = True
w.node_tree.nodes["Background"].inputs[0].default_value = (0.4, 0.42, 0.45, 1); w.node_tree.nodes["Background"].inputs[1].default_value = 0.8
S = bpy.context.scene; S.render.engine = "CYCLES"; S.cycles.samples = 24 if dentro else 16; S.cycles.device = "CPU"
S.render.resolution_x, S.render.resolution_y = 640, 420; S.render.filepath = dst
bpy.ops.render.render(write_still=True)
