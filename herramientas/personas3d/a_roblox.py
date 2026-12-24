"""Pasa modelos ya hechos (.glb) a FBX para Roblox Studio:  python a_roblox.py salida/web/josh_1.glb …
   -> salida/roblox/<id>/<id>.fbx            el modelo en pose A, con esqueleto y texturas adentro (color, normales, aspereza y metal, cada una aparte, a 1024)
      salida/roblox/<id>/anim_<nombre>.fbx   una animación por archivo (nada más el esqueleto)
Revisa lo que pide Roblox: máximo 20 000 triángulos por malla, un material por malla y hasta 4 huesos por vértice."""
import json, os, sys, shutil
import numpy as np, bpy
AQUI = os.path.dirname(os.path.abspath(__file__)); SAL = os.path.join(os.environ.get("SALIDA_PJ", os.path.join(AQUI, "salida")), "roblox"); TOPE, TEX = 20000, 1024
FBX = dict(use_selection=True, apply_scale_options="FBX_SCALE_UNITS", add_leaf_bones=False, primary_bone_axis="Y", secondary_bone_axis="X", mesh_smooth_type="FACE", use_tspace=False, axis_forward="Z", axis_up="Y")   # el frente a -z, como los personajes de Roblox
JUNTA = os.environ.get("JUNTA") == "1"   # para jugar: una malla por textura y sin archivos de animación (los movimientos van en AnimacionesPersonajes)

def mapas(T):
    """Roblox quiere cada mapa en su archivo: del ORM salen aspereza y metal en gris, y todo baja a 1024"""
    os.makedirs(T, exist_ok=True); H = {}
    def saca(im, canal=None):
        k = (im.name, canal)
        if k in H: return H[k]
        n = im.name.rsplit("_orm", 1)[0] + dict([(1, "_aspereza"), (2, "_metal")])[canal] if canal else im.name; w, h = im.size; a = np.empty(w*h*4, np.float32); im.pixels.foreach_get(a); a = a.reshape(h, w, 4)
        while a.shape[0] > TEX: a = (a[::2, ::2] + a[1::2, ::2] + a[::2, 1::2] + a[1::2, 1::2])/4
        if canal: a = np.dstack([a[..., canal]]*3 + [np.ones(a.shape[:2], np.float32)])
        q = bpy.data.images.new("r_" + n, a.shape[1], a.shape[0]); q.colorspace_settings.name = im.colorspace_settings.name; q.pixels.foreach_set(a.astype(np.float32).ravel()); q.filepath_raw = f"{T}/{n}.jpg"; q.file_format = "JPEG"; q.save(quality=92); z = bpy.data.images.load(f"{T}/{n}.jpg"); z.colorspace_settings.name = im.colorspace_settings.name; bpy.data.images.remove(q); H[k] = z; return z
    for m in bpy.data.materials:
        if not m.use_nodes or m.users == 0: continue
        nt = m.node_tree; b = next((n for n in nt.nodes if n.type == "BSDF_PRINCIPLED"), None)
        if not b: continue
        for nombre, canal in (("Roughness", 1), ("Metallic", 2)):
            e = b.inputs[nombre]
            if e.is_linked and e.links[0].from_node.type == "SEPARATE_COLOR": t = e.links[0].from_node.inputs[0].links[0].from_node; q = nt.nodes.new("ShaderNodeTexImage"); q.image = saca(t.image, canal); nt.links.new(q.outputs["Color"], e)
        if m.name.endswith("_vidrio"):                    # vidrio: sin texturas; en Studio se le pone Transparency
            for n in ("Base Color", "Roughness", "Metallic", "Normal", "Alpha", "Emission Color"): [nt.links.remove(l) for l in list(b.inputs[n].links)]
            b.inputs["Base Color"].default_value = (.72, .84, .90, 1); b.inputs["Roughness"].default_value = .12; b.inputs["Metallic"].default_value = 0; b.inputs["Alpha"].default_value = .28; b.inputs["Emission Strength"].default_value = 0; [nt.nodes.remove(n) for n in list(nt.nodes) if n.type not in ("BSDF_PRINCIPLED", "OUTPUT_MATERIAL")]; continue
        [nt.nodes.remove(n) for n in list(nt.nodes) if n.type == "SEPARATE_COLOR"]; [nt.nodes.remove(n) for n in list(nt.nodes) if n.type == "TEX_IMAGE" and not any(o.is_linked for o in n.outputs)]
        if "_pelo" in m.name:                             # en la página el pelo usa el metal para teñir su brillo; en Roblox se vería de lámina
            [nt.links.remove(l) for l in list(b.inputs["Metallic"].links)]; b.inputs["Metallic"].default_value = 0; [nt.links.remove(l) for l in list(b.inputs["Roughness"].links)]; b.inputs["Roughness"].default_value = .62; [nt.nodes.remove(n) for n in list(nt.nodes) if n.type == "TEX_IMAGE" and not any(o.is_linked for o in n.outputs)]
        for n in nt.nodes:
            if n.type == "TEX_IMAGE" and n.image and not n.image.filepath.startswith(T): n.image = saca(n.image)

def uno(glb, cid=None):
    cid = cid or os.path.basename(glb)[:-4]; D = os.path.join(SAL, cid); os.makedirs(D, exist_ok=True); bpy.ops.wm.read_factory_settings(use_empty=True); bpy.context.scene.render.fps = 30
    bpy.ops.import_scene.gltf(filepath=glb, disable_bone_shape=True); arm = next(o for o in bpy.data.objects if o.type == "ARMATURE"); arm.name = cid; av = []
    for o in [o for o in bpy.data.objects if o.type == "MESH" and (o.name.startswith("fx") or o.parent is None)]: bpy.data.objects.remove(o)      # los efectos de los ataques no van
    bpy.data.orphans_purge(do_recursive=True); mapas(os.path.join(D, "texturas")); F = [b.name for b in arm.data.bones if b.name.startswith("FX_")]
    M = [o for o in bpy.data.objects if o.type == "MESH"]
    if JUNTA:
        G = {}; M, aparte = [o for o in M if not o.name.startswith("mano")], [o for o in M if o.name.startswith("mano")]; [G.setdefault(o.data.materials[0].name, []).append(o) for o in M]; M = aparte
        for m, L in G.items():
            L.sort(key=lambda o: not o.name.startswith("cuerpo")); bpy.ops.object.select_all(action="DESELECT"); [o.select_set(True) for o in L]; bpy.context.view_layer.objects.active = L[0]
            if len(L) > 1: bpy.ops.object.join()
            L[0].name = L[0].data.name = "vidrio" if m.endswith("_vidrio") else "pelo" if "_pelo" in m else "cuerpo"; M.append(L[0])
    for o in M:
        n = sum(len(p.vertices) - 2 for p in o.data.polygons)
        if n > TOPE: m = o.modifiers.new("aligera", "DECIMATE"); m.ratio = TOPE/n*.985; bpy.context.view_layer.objects.active = o; bpy.ops.object.modifier_move_to_index(modifier=m.name, index=0); bpy.ops.object.modifier_apply(modifier=m.name); av.append(f"{o.name}: {n} -> {sum(len(p.vertices) - 2 for p in o.data.polygons)} triángulos")
        if len(o.data.materials) > 1: av.append(f"{o.name}: {len(o.data.materials)} materiales")
        k = max((sum(g.weight > 1e-4 for g in v.groups) for v in o.data.vertices), default=0)
        if k > 4: av.append(f"{o.name}: {k} huesos en un vértice")
    if F:
        bpy.context.view_layer.objects.active = arm; bpy.ops.object.mode_set(mode="EDIT"); [arm.data.edit_bones.remove(arm.data.edit_bones[n]) for n in F]; bpy.ops.object.mode_set(mode="OBJECT")
    ad = arm.animation_data; acc = {}
    for t in list(ad.nla_tracks) if ad else []: acc[t.strips[0].action.name if t.name == "" else t.name] = t.strips[0].action; ad.nla_tracks.remove(t)
    if ad: ad.action = None
    for b in arm.pose.bones: b.matrix_basis.identity()
    bpy.ops.object.select_all(action="DESELECT"); [o.select_set(True) for o in M + [arm]]; bpy.context.view_layer.objects.active = arm
    bpy.ops.export_scene.fbx(filepath=f"{D}/{cid}.fbx", object_types={"ARMATURE", "MESH"}, bake_anim=False, path_mode="COPY", embed_textures=True, **FBX); [o.select_set(False) for o in M]
    for n, a in ({} if JUNTA else acc).items():
        ad.action = a
        if a.slots: ad.action_slot = a.slots[0]
        s = bpy.context.scene; s.frame_start, s.frame_end = (int(round(x)) for x in a.frame_range); bpy.ops.export_scene.fbx(filepath=f"{D}/anim_{n}.fbx", object_types={"ARMATURE"}, bake_anim=True, bake_anim_use_nla_strips=False, bake_anim_use_all_actions=False, bake_anim_force_startend_keying=True, bake_anim_simplify_factor=0., path_mode="STRIP", **FBX)
    ficha = dict(mallas={o.name: sum(len(p.vertices) - 2 for p in o.data.polygons) for o in M}, huesos=[b.name for b in arm.data.bones], animaciones=sorted(acc), alto=round(max((o.matrix_world @ v.co).z for o in M for v in o.data.vertices), 3), avisos=av); json.dump(ficha, open(f"{D}/{cid}.json", "w"), ensure_ascii=False, indent=1); print("ROBLOX", cid, ficha["mallas"], len(acc), "animaciones", av, flush=True)
if __name__ == "__main__":
    for g in sys.argv[1:]: uno(*g.split("="))   # ruta.glb o ruta.glb=nombre
