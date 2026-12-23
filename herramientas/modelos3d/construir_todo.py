"""Construye, anima y exporta el elenco.
uso: python construir_todo.py [ids...] [--hojas]
     python construir_todo.py --usa Bata        (solo los que llevan esa prenda o heredan de esa clase, p. ej. Mateo1)"""
import sys, os, time, math, json, traceback
sys.path.insert(0, os.path.dirname(__file__))
import bpy
import numpy as np
from personaje import construir, seleccionar, diezmar
from anim import Rig
import movimientos as mv
import fx
from mathutils import Vector
from elenco import construir_elenco
import antes  # versiones humanas de los infectados y la transformación
from render import foto
from hoja import hoja

OUT = "/home/claude/out"
for d in ("web", "roblox", "tex", "prev"): os.makedirs(f"{OUT}/{d}", exist_ok=True)

def puntas(rig, accesorios):
    """Punta de lo que lleva cada mano (el vértice más lejano de la muñeca)."""
    out = {}
    for ob in accesorios:
        h = {"PropArma": "RightHand"}.get(ob.get("hueso"), ob.get("hueso"))     # el arma de Elena cuelga de un hueso hijo de la mano
        if h not in ("RightHand", "LeftHand") or ob.get("hueso") in ("PropPluma", "PropLista"): continue
        c = rig.cab[h]
        for v in ob.data.vertices:
            p = ob.matrix_world @ v.co
            if (p - c).length > (out.get(h, rig.cola[h]) - c).length: out[h] = p.copy()
    return out

def animar(rec, arm, accesorios=(), efectos=None):
    rig = Rig(arm); E = mv.Estilo(**rec.estilo)
    rig.puntas = puntas(rig, accesorios)
    efectos = efectos or {}
    info = {}
    for nombre, spec in rec.anims.items():
        k = spec[0]; g = spec[1] if len(spec) > 1 else None
        if k == "reposo": fn, n = mv.reposo(E, rig, gesto=g)
        elif k == "caminar": fn, n = mv.caminar(E, rig, g)
        elif k == "correr": fn, n = mv.correr(E, rig, g)
        elif k == "gesto": fn, n = mv.reposo(E, rig, gesto=g, dur=spec[2])
        else: fn, n = mv.ataque(E, rig, k)
        rig.grabar(nombre, fn, n, efectos=efectos.get(nombre))
        info[nombre] = n
    return info, E, rig

def mallas_fx(rig, arm, efectos):
    obs = []
    for efs in efectos.values():
        for e in efs:
            H = rig.cab[e.huesos[0]]
            for hueso, pz in e.mallas(H):
                ob = pz.objeto()
                vg = ob.vertex_groups.new(name=hueso); vg.add(list(range(len(ob.data.vertices))), 1.0, "REPLACE")
                ob.parent = arm; md = ob.modifiers.new("Esqueleto", "ARMATURE"); md.object = arm
                obs.append(ob)
    return obs

def guardar_texturas(cid):
    for clave in ("color", "rug", "normal"):
        im = bpy.data.images[clave]
        ruta = f"{OUT}/tex/{cid}_{clave}.png"
        im.filepath_raw = ruta; im.file_format = "PNG"; im.save()
        im.filepath = ruta; im.source = "FILE"

def exportar(ruta, objetos, fbx=False):
    seleccionar(*objetos)
    if fbx:
        bpy.ops.export_scene.fbx(filepath=ruta, use_selection=True, add_leaf_bones=False, bake_anim=True, bake_anim_use_all_actions=True,
                                 bake_anim_use_nla_strips=False, path_mode="COPY", embed_textures=True, object_types={"ARMATURE", "MESH"},
                                 primary_bone_axis="Y", secondary_bone_axis="X")
    else:
        bpy.ops.export_scene.gltf(filepath=ruta, export_format="GLB", use_selection=True, export_animations=True,
                                  export_animation_mode="ACTIONS", export_force_sampling=True, export_skins=True,
                                  export_all_influences=False, export_yup=True)

def uno(cid, rec, hojas=False):
    t0 = time.time()
    efectos, rec._fx_huesos = fx.plan(rec)
    r = construir(cid, rec, OUT)
    guardar_texturas(cid)
    info, E, rig = animar(rec, r["arm"], r["accesorios"], efectos)
    arm = r["arm"]
    fx_obs = mallas_fx(rig, arm, efectos)
    objs = [arm, r["baja"]] + r["accesorios"] + fx_obs
    exportar(f"{OUT}/web/{cid}.glb", objs)
    # foto de control (sin los efectos, que en reposo están en la cadera)
    J = r["J"]
    for o in fx_obs: o.hide_render = True
    foto(f"{OUT}/prev/{cid}.png", (0, 0, 0.92*rec.P.get("s", 1)), 3.0*rec.P.get("s", 1), muestras=16, ancho=480, altoimg=640)
    for o in fx_obs: o.hide_render = False
    if hojas:
        for nombre, n in info.items():
            fr = [1 + round(i*n/5) for i in range(5)]
            hoja(arm, nombre, f"{OUT}/prev/{cid}_{nombre}.png", fr, angulo=60, tam=(300, 400), muestras=8)
    # Roblox: malla más ligera (conserva UV y pesos) y FBX + GLB
    rb = r["baja"].copy(); rb.data = r["baja"].data.copy(); rb.name = cid + "_roblox"
    bpy.context.scene.collection.objects.link(rb)
    for md in list(rb.modifiers): rb.modifiers.remove(md)
    diezmar(rb, 9000)
    seleccionar(rb); bpy.ops.object.vertex_group_limit_total(group_select_mode="ALL", limit=4)
    bpy.ops.object.vertex_group_normalize_all(group_select_mode="ALL", lock_active=False)
    md = rb.modifiers.new("Esqueleto", "ARMATURE"); md.object = arm; rb.parent = arm
    ob_rb = [arm, rb] + r["accesorios"]
    exportar(f"{OUT}/roblox/{cid}.fbx", ob_rb, fbx=True)
    exportar(f"{OUT}/roblox/{cid}.glb", ob_rb)
    tri = sum(len(o.data.polygons) for o in [r["baja"]] + r["accesorios"])
    print(f"OK {cid} {round(time.time() - t0)}s caras_web={tri} anims={info}", flush=True)
    return dict(anims=info, velocidades=dict(caminar=round(E.v_caminar, 2), correr=round(E.v_correr, 2)), caras=tri)

if __name__ == "__main__":
    argv = sys.argv[1:]
    usa = None
    if "--usa" in argv:
        i = argv.index("--usa"); usa = argv[i + 1]; del argv[i:i + 2]
    args = [a for a in argv if not a.startswith("--")]
    hojas = "--hojas" in argv
    R = construir_elenco()
    ids = args or sorted(R)
    if usa:
        import personajes, prendas
        clase = getattr(prendas, usa, None) or getattr(personajes, usa)
        ids = personajes.quienes_usan(clase)
        print("Solo los que usan", usa, ":", ids, flush=True)
    resumen = {}
    ruta_res = os.environ.get("RESUMEN", f"{OUT}/resumen.json")
    if os.path.exists(ruta_res): resumen = json.load(open(ruta_res))
    for cid in ids:
        try:
            resumen[cid] = uno(cid, R[cid], hojas)
            json.dump(resumen, open(ruta_res, "w"), indent=1)
        except Exception:
            print("FALLO", cid); traceback.print_exc()
