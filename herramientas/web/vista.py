"""Imagen fija de un modelo para mostrar mientras carga el 3D: python vista.py entrada.glb salida.png [prefijos,a,ocultar]
Misma vista que el visor de la página (de frente y un poco arriba), fondo transparente, sin efectos fx_."""
import sys, math, bpy
from mathutils import Vector
src, dst = sys.argv[1], sys.argv[2]
ocultar = tuple(p for p in (sys.argv[3] if len(sys.argv) > 3 else "").split(",") if p and p != "-")
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=src)
S = bpy.context.scene
# pose de reposo si la hay (la primera animación que se llame «reposo»)
for o in S.objects:
    if o.type == "ARMATURE" and o.animation_data:
        acc = bpy.data.actions.get("reposo") or next((a for a in bpy.data.actions if a.name.startswith("reposo")), None)
        if acc:
            o.animation_data.action = acc
S.frame_set(1)
obs = [o for o in S.objects if o.type == "MESH"]
for o in obs:
    if o.name.startswith("fx") or (ocultar and o.name.startswith(ocultar)):
        o.hide_render = True
# en personajes el encuadre sale del cuerpo con huesos (hay ayudantes invisibles que lo descuadran)
conHuesos = [o for o in obs if not o.hide_render and any(m.type == "ARMATURE" for m in o.modifiers)]
medir = conHuesos or [o for o in obs if not o.hide_render]
mn = Vector((1e9,) * 3); mx = Vector((-1e9,) * 3)
dg = bpy.context.evaluated_depsgraph_get()
for o in medir:
    ev = o.evaluated_get(dg)
    me = ev.to_mesh()
    M = ev.matrix_world
    vs = me.vertices
    for i in range(0, len(vs), max(1, len(vs) // 4000)):
        p = M @ vs[i].co; mn = Vector(map(min, mn, p)); mx = Vector(map(max, mx, p))
    ev.to_mesh_clear()
c = (mn + mx) / 2; t = mx - mn
d = max(t.z * 2.0, max(t.x, t.y) * 1.35)
cam = bpy.data.cameras.new("c"); co = bpy.data.objects.new("c", cam); S.collection.objects.link(co)
# con el techo oculto se ve desde más arriba, para mirar adentro por encima de los muros
co.location = c + (Vector((d * 0.5, -d * 0.6, d * 0.95)) if ocultar else Vector((d * 0.75, -d * 0.8, d * 0.42)))
co.rotation_euler = (c - co.location).to_track_quat("-Z", "Y").to_euler()
cam.lens = 50
cam.sensor_fit = 'VERTICAL'; cam.sensor_height = 24
S.camera = co
sol = bpy.data.lights.new("s", "SUN"); sol.energy = 3.2; so = bpy.data.objects.new("s", sol); S.collection.objects.link(so)
so.rotation_euler = (math.radians(45), math.radians(15), math.radians(35))
w = bpy.data.worlds.new("w"); S.world = w; w.use_nodes = True
w.node_tree.nodes["Background"].inputs[0].default_value = (0.55, 0.58, 0.62, 1); w.node_tree.nodes["Background"].inputs[1].default_value = 0.9
S.render.film_transparent = True
S.render.engine = "CYCLES"; S.cycles.samples = 12; S.cycles.device = "CPU"; S.cycles.use_denoising = True
S.render.resolution_x, S.render.resolution_y = 420, 340
S.render.image_settings.file_format = "PNG"; S.render.image_settings.color_mode = "RGBA"
S.render.filepath = dst
bpy.ops.render.render(write_still=True)
