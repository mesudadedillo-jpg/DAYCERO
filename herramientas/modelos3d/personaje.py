"""Arma un personaje: escultura alta -> malla baja con texturas horneadas, esqueleto R15, pesos y accesorios."""
import sys, os, time, math
sys.path.insert(0, os.path.dirname(__file__))
import bpy, bmesh
import numpy as np
from mathutils import Vector, Matrix
from cuerpo import limpiar, articulaciones, armar_esqueleto, HUESOS
from sdf import Escultura
from material import material, simple
from rig import pesos
import props

def malla_de(nombre, v, f):
    me = bpy.data.meshes.new(nombre); me.from_pydata(v.tolist(), [], f.tolist()); me.update()
    ob = bpy.data.objects.new(nombre, me); bpy.context.scene.collection.objects.link(ob)
    return ob

def seleccionar(*obs, activo=None):
    bpy.ops.object.select_all(action="DESELECT")
    for o in obs: o.select_set(True)
    bpy.context.view_layer.objects.active = activo or obs[0]

def diezmar(ob, caras):
    actual = len(ob.data.polygons)
    if actual <= caras: return
    seleccionar(ob)
    md = ob.modifiers.new("dec", "DECIMATE"); md.ratio = caras / actual; md.use_collapse_triangulate = True
    bpy.ops.object.modifier_apply(modifier=md.name)

def imagen(nombre, tam, datos_no_color=False, fondo=(0.5, 0.5, 1.0, 1.0)):
    im = bpy.data.images.new(nombre, tam, tam, alpha=False, float_buffer=False)
    im.generated_color = fondo
    if datos_no_color: im.colorspace_settings.name = "Non-Color"
    return im

def hornear(alta, baja, tam=1024, muestras=8):
    sc = bpy.context.scene
    sc.render.engine = "CYCLES"; sc.cycles.device = "CPU"; sc.cycles.samples = muestras
    sc.render.bake.use_selected_to_active = True
    sc.render.bake.cage_extrusion = 0.02
    sc.render.bake.max_ray_distance = 0.06
    sc.render.bake.margin = 6
    mt = bpy.data.materials.new("cuerpo_" + baja.name); mt.use_nodes = True
    baja.data.materials.clear(); baja.data.materials.append(mt)
    nt = mt.node_tree
    nodo = nt.nodes.new("ShaderNodeTexImage")
    imgs = {"color": imagen("color", tam, fondo=(0.5, 0.5, 0.5, 1)), "rug": imagen("rug", tam, True, (0.7, 0.7, 0.7, 1)),
            "normal": imagen("normal", tam, True, (0.5, 0.5, 1.0, 1))}
    baja.visible_camera = baja.visible_diffuse = baja.visible_glossy = baja.visible_shadow = False
    seleccionar(alta, baja, activo=baja)
    nt.nodes.active = nodo
    sc.render.bake.use_pass_direct = False; sc.render.bake.use_pass_indirect = False; sc.render.bake.use_pass_color = True
    for clave, tipo in (("color", "DIFFUSE"), ("rug", "ROUGHNESS"), ("normal", "NORMAL")):
        nodo.image = imgs[clave]
        t = time.time()
        bpy.ops.object.bake(type=tipo, pass_filter={"COLOR"} if tipo == "DIFFUSE" else set(), normal_space="TANGENT")
        print("  horneado", clave, round(time.time() - t, 1), "s", flush=True)
    baja.visible_camera = baja.visible_diffuse = baja.visible_glossy = baja.visible_shadow = True
    # material final
    nt.nodes.remove(nodo)
    b = nt.nodes["Principled BSDF"]; L = nt.links
    tc = nt.nodes.new("ShaderNodeTexImage"); tc.image = imgs["color"]; L.new(tc.outputs["Color"], b.inputs["Base Color"])
    tr = nt.nodes.new("ShaderNodeTexImage"); tr.image = imgs["rug"]
    sep = nt.nodes.new("ShaderNodeSeparateColor"); L.new(tr.outputs["Color"], sep.inputs["Color"]); L.new(sep.outputs["Green"], b.inputs["Roughness"])
    b.inputs["Metallic"].default_value = 0.0
    tn = nt.nodes.new("ShaderNodeTexImage"); tn.image = imgs["normal"]
    nm = nt.nodes.new("ShaderNodeNormalMap"); L.new(tn.outputs["Color"], nm.inputs["Color"]); L.new(nm.outputs["Normal"], b.inputs["Normal"])
    b.inputs["Specular IOR Level"].default_value = 0.4
    return imgs

def construir(cid, receta, salida, tam=1024, caras_web=45000, caras_roblox=11000, paso=0.0038, foto=None, roblox=None):
    """receta(E, J, P) -> lista de (Pieza) accesorios; P en receta.P ; materiales en receta.MATS"""
    t0 = time.time()
    limpiar(); props.M_cache()
    P = receta.P
    Jv = articulaciones(P)
    J = {k: np.array(v) for k, v in Jv.items()}
    E = Escultura()
    piezas = receta.esculpir(E, J, P)
    for k, v_ in J.items():
        if k not in Jv: Jv[k] = Vector(v_)
    v, f = E.malla(paso)
    tags, lista, idx = E.etiquetas(v[f].mean(1))
    print(cid, "alta:", len(f), "caras", round(time.time() - t0, 1), "s", flush=True)
    alta = malla_de("alta", v, f)
    for t_ in lista:
        spec = receta.MATS.get(t_, ("liso", (0.5, 0.5, 0.5), 0.7))
        tipo, col, rug = spec[:3]; extra = spec[3] if len(spec) > 3 else {}
        alta.data.materials.append(material(t_, col, tipo, rug, **extra))
    alta.data.polygons.foreach_set("material_index", idx)
    alta.data.polygons.foreach_set("use_smooth", [True] * len(f))
    # baja (web)
    baja = alta.copy(); baja.data = alta.data.copy(); baja.name = cid; baja.data.name = cid
    bpy.context.scene.collection.objects.link(baja)
    diezmar(baja, caras_web)
    seleccionar(baja); bpy.ops.object.mode_set(mode="EDIT"); bpy.ops.mesh.select_all(action="SELECT")
    bpy.ops.uv.smart_project(angle_limit=math.radians(60), island_margin=0.004, area_weight=0.6)
    bpy.ops.object.mode_set(mode="OBJECT")
    print("  baja", len(baja.data.polygons), "caras", round(time.time() - t0, 1), "s", flush=True)
    hornear(alta, baja, tam)
    # esqueleto y pesos
    arm = armar_esqueleto(Jv, extra=tuple(getattr(receta, "HUESOS_EXTRA", ())) + tuple(getattr(receta, "_fx_huesos", ())))
    huesos = {b.name: (tuple(b.head_local), tuple(b.tail_local)) for b in arm.data.bones}
    def pesar(ob):
        P_ = np.array([vv.co[:] for vv in ob.data.vertices])
        reg = E.regiones(P_)
        W = pesos(P_, reg, {h: huesos[h] for h in huesos if not h.startswith(("Lengua", "FX_"))})
        for h, w in W.items():
            vg = ob.vertex_groups.new(name=h)
            nz = np.nonzero(w)[0]
            for i in nz: vg.add([int(i)], float(w[i]), "REPLACE")
        ob.parent = arm
        md = ob.modifiers.new("Esqueleto", "ARMATURE"); md.object = arm
    pesar(baja)
    accesorios = []
    for pz in piezas:
        ob = pz.objeto()
        vg = ob.vertex_groups.new(name=pz.hueso); vg.add(list(range(len(ob.data.vertices))), 1.0, "REPLACE")
        ob.parent = arm; md = ob.modifiers.new("Esqueleto", "ARMATURE"); md.object = arm
        accesorios.append(ob)
    bpy.data.objects.remove(alta)
    print("  listo en", round(time.time() - t0, 1), "s", flush=True)
    return dict(arm=arm, baja=baja, accesorios=accesorios, J=Jv, E=E)
