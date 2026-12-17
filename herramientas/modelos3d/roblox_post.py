# Repara los archivos de Roblox ya exportados: máximo 4 huesos por vértice.
import bpy, sys, glob, os
for ruta in sorted(glob.glob("/home/claude/out/roblox/*.glb")):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=ruta)
    mallas = [o for o in bpy.data.objects if o.type == "MESH"]
    for o in mallas:
        bpy.ops.object.select_all(action="DESELECT"); o.select_set(True); bpy.context.view_layer.objects.active = o
        if o.vertex_groups:
            bpy.ops.object.vertex_group_limit_total(group_select_mode="ALL", limit=4)
            bpy.ops.object.vertex_group_normalize_all(group_select_mode="ALL", lock_active=False)
    bpy.ops.object.select_all(action="SELECT")
    bpy.ops.export_scene.gltf(filepath=ruta, export_format="GLB", use_selection=True, export_animations=True, export_animation_mode="ACTIONS", export_skins=True)
    bpy.ops.export_scene.fbx(filepath=ruta[:-4] + ".fbx", use_selection=True, add_leaf_bones=False, bake_anim=True, bake_anim_use_all_actions=True,
                             bake_anim_use_nla_strips=False, path_mode="COPY", embed_textures=True, object_types={"ARMATURE", "MESH"})
    print("ok", os.path.basename(ruta), flush=True)
