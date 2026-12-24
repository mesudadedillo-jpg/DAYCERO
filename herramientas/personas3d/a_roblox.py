"""Pasa modelos ya hechos (.glb) a FBX para Roblox Studio:  python a_roblox.py salida/web/josh_1.glb …
   -> salida/roblox/<id>/<id>.fbx            el modelo en pose A, con esqueleto y texturas adentro
      salida/roblox/<id>/anim_<nombre>.fbx   una animación por archivo (nada más el esqueleto)
Revisa lo que pide Roblox: máximo 20 000 triángulos por malla, un material por malla y hasta 4 huesos por vértice."""
import json, os, sys
import bpy
AQUI = os.path.dirname(os.path.abspath(__file__)); SAL = os.path.join(os.environ.get("SALIDA_PJ", os.path.join(AQUI, "salida")), "roblox"); TOPE = 20000
FBX = dict(use_selection=True, apply_scale_options="FBX_SCALE_UNITS", add_leaf_bones=False, primary_bone_axis="Y", secondary_bone_axis="X", mesh_smooth_type="FACE", use_tspace=False, axis_forward="-Z", axis_up="Y")

def uno(glb):
    cid = os.path.basename(glb)[:-4]; D = os.path.join(SAL, cid); os.makedirs(D, exist_ok=True); bpy.ops.wm.read_factory_settings(use_empty=True); bpy.context.scene.render.fps = 30
    bpy.ops.import_scene.gltf(filepath=glb, disable_bone_shape=True); arm = next(o for o in bpy.data.objects if o.type == "ARMATURE"); arm.name = cid; av = []
    for o in [o for o in bpy.data.objects if o.type == "MESH" and (o.name.startswith("fx") or o.parent is None)]: bpy.data.objects.remove(o)      # los efectos de los ataques no van
    F = [b.name for b in arm.data.bones if b.name.startswith("FX_")]
    M = [o for o in bpy.data.objects if o.type == "MESH"]
    for o in M:
        n = sum(len(p.vertices) - 2 for p in o.data.polygons)
        if n > TOPE: m = o.modifiers.new("aligera", "DECIMATE"); m.ratio = TOPE/n*.985; bpy.context.view_layer.objects.active = o; bpy.ops.object.modifier_move_to_index(modifier=m.name, index=0); bpy.ops.object.modifier_apply(modifier=m.name); av.append(f"{o.name}: {n} -> {sum(len(p.vertices) - 2 for p in o.data.polygons)} triángulos")
        if len(o.data.materials) > 1: av.append(f"{o.name}: {len(o.data.materials)} materiales")
        k = max((sum(g.weight > 1e-4 for g in v.groups) for v in o.data.vertices), default=0)
        if k > 4: av.append(f"{o.name}: {k} huesos en un vértice")
    if F:
        bpy.context.view_layer.objects.active = arm; bpy.ops.object.mode_set(mode="EDIT"); [arm.data.edit_bones.remove(arm.data.edit_bones[n]) for n in F]; bpy.ops.object.mode_set(mode="OBJECT")
    ad = arm.animation_data; acc = {}
    for t in list(ad.nla_tracks): acc[t.strips[0].action.name if t.name == "" else t.name] = t.strips[0].action; ad.nla_tracks.remove(t)
    ad.action = None
    for b in arm.pose.bones: b.matrix_basis.identity()
    bpy.ops.object.select_all(action="DESELECT"); [o.select_set(True) for o in M + [arm]]; bpy.context.view_layer.objects.active = arm
    bpy.ops.export_scene.fbx(filepath=f"{D}/{cid}.fbx", object_types={"ARMATURE", "MESH"}, bake_anim=False, path_mode="COPY", embed_textures=True, **FBX); [o.select_set(False) for o in M]
    for n, a in acc.items():
        ad.action = a
        if a.slots: ad.action_slot = a.slots[0]
        s = bpy.context.scene; s.frame_start, s.frame_end = (int(round(x)) for x in a.frame_range); bpy.ops.export_scene.fbx(filepath=f"{D}/anim_{n}.fbx", object_types={"ARMATURE"}, bake_anim=True, bake_anim_use_nla_strips=False, bake_anim_use_all_actions=False, bake_anim_force_startend_keying=True, bake_anim_simplify_factor=0., path_mode="STRIP", **FBX)
    ficha = dict(mallas={o.name: sum(len(p.vertices) - 2 for p in o.data.polygons) for o in M}, huesos=[b.name for b in arm.data.bones], animaciones=sorted(acc), alto=round(max((o.matrix_world @ v.co).z for o in M for v in o.data.vertices), 3), avisos=av); json.dump(ficha, open(f"{D}/{cid}.json", "w"), ensure_ascii=False, indent=1); print("ROBLOX", cid, ficha["mallas"], len(acc), "animaciones", av, flush=True)
if __name__ == "__main__":
    for g in sys.argv[1:]: uno(g)
