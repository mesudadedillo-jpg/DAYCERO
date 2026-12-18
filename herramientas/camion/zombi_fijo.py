"""Zombi fijo (sin huesos) en pose de caminar, para que el camión lo arrolle."""
import bpy, sys
src, dst, frame = sys.argv[-3], sys.argv[-2], int(sys.argv[-1])
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=src)
arm = [o for o in bpy.data.objects if o.type == "ARMATURE"][0]
act = [a for a in bpy.data.actions if "caminar" in a.name][0]
arm.animation_data.action = act
bpy.context.scene.frame_set(frame)
dg = bpy.context.evaluated_depsgraph_get()
nuevos = []
for o in [o for o in bpy.data.objects if o.type == "MESH" and not o.name.startswith("fx") and (o.parent is not None or any(m.type == "ARMATURE" for m in o.modifiers)) and not o.name.lower().startswith(("ico", "esfera", "sphere"))]:
    me = bpy.data.meshes.new_from_object(o.evaluated_get(dg), depsgraph=dg)
    n = bpy.data.objects.new("zombi_" + o.name, me); n.matrix_world = o.matrix_world.copy()
    bpy.context.scene.collection.objects.link(n); nuevos.append(n)
for o in [o for o in bpy.data.objects if o not in nuevos]: bpy.data.objects.remove(o)
bpy.ops.object.select_all(action="DESELECT")
for n in nuevos: n.select_set(True)
bpy.context.view_layer.objects.active = nuevos[0]
bpy.ops.object.join()
z = bpy.context.view_layer.objects.active; z.name = "zombi"
bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
dec = z.modifiers.new("d", "DECIMATE"); dec.ratio = 0.3
bpy.ops.object.modifier_apply(modifier="d")
print("caras", len(z.data.polygons))
bpy.ops.export_scene.gltf(filepath=dst, export_format="GLB", use_selection=False, export_animations=False, export_skins=False)
