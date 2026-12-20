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

def diezmar(ob, caras, cuadros=None):
    actual = len(ob.data.polygons)
    if actual <= caras: return
    seleccionar(ob)
    if cuadros is None: cuadros = os.environ.get("CUADROS", "0") == "1"
    if cuadros:   # malla de cuadros (quads) que sigue la forma, como un base mesh hecho a mano
        respaldo = ob.data.copy()
        try:
            pre = max(60000, caras * 2)
            if actual > pre:
                md = ob.modifiers.new("pre", "DECIMATE"); md.ratio = pre / actual
                bpy.ops.object.modifier_apply(modifier=md.name)
            bpy.ops.object.mode_set(mode="EDIT"); bpy.ops.mesh.select_all(action="SELECT")
            bpy.ops.mesh.remove_doubles(threshold=1e-5); bpy.ops.mesh.normals_make_consistent(inside=False)
            bpy.ops.object.mode_set(mode="OBJECT")
            r = bpy.ops.object.quadriflow_remesh(target_faces=int(caras // 2), use_mesh_symmetry=os.environ.get("SIMETRIA") == "1", use_preserve_sharp=False,
                                                 use_preserve_boundary=False, smooth_normals=True, seed=0)
            if "FINISHED" in r and len(ob.data.polygons) > 100:
                bpy.data.meshes.remove(respaldo); return
        except Exception as e:
            print("  quadriflow falló:", e, flush=True)
        if bpy.context.object and bpy.context.object.mode != "OBJECT": bpy.ops.object.mode_set(mode="OBJECT")
        viejo = ob.data; ob.data = respaldo; bpy.data.meshes.remove(viejo)
        actual = len(ob.data.polygons)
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
    # rayos cortos: donde una tela delgada (la bata abierta) queda cerca de otra prenda, el rayo ya no alcanza a la de
    # abajo y no se pintan manchas del pantalón o la playera sobre la bata
    sc.render.bake.cage_extrusion = 0.009
    sc.render.bake.max_ray_distance = 0.025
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


def limpiar_tela_suelta(baja, img, lista, sueltas=("bata",), mat_baja=None):
    """Después de hornear: en la tela suelta (la bata abierta) borra las manchas que el horneado tomó de la ropa
    de abajo (azul de la playera, gris del pantalón, negro) y deja la suciedad propia de la bata."""
    from PIL import Image, ImageDraw, ImageFilter
    ids = {i for i, t_ in enumerate(lista) if t_ in sueltas}
    if not ids or not baja.data.uv_layers: return
    W, H = img.size
    uv = baja.data.uv_layers.active.data
    lienzo = Image.new("L", (W, H), 0); d = ImageDraw.Draw(lienzo)
    for pol in baja.data.polygons:
        if (mat_baja[pol.index] if mat_baja is not None else pol.material_index) not in ids: continue
        d.polygon([(uv[li].uv[0]*W, uv[li].uv[1]*H) for li in pol.loop_indices], fill=255)
    mask = np.asarray(lienzo.filter(ImageFilter.MaxFilter(5))) > 0
    if mask.sum() < 50:
        print("  bata: sin pixeles", flush=True); return
    px = np.array(img.pixels[:], dtype=np.float32).reshape(H, W, 4)
    rgb = px[..., :3]; m = rgb[mask]
    ref = np.median(m, 0); lum_ref = ref.mean()
    r, g, b = rgb[..., 0], rgb[..., 1], rgb[..., 2]; lum = rgb.mean(-1)
    neutro = (np.abs(r - g) < 0.035) & (np.abs(g - b) < 0.035)
    malo = mask & ((b - r > 0.05) | (lum < 0.5*lum_ref) | (neutro & (lum < 0.78*lum_ref)))
    if malo.any():
        rgb[malo] = ref
        img.pixels.foreach_set(px.ravel()); img.update()
    print("  bata limpia:", int(malo.sum()), "pixeles", flush=True)

LISAS = ("torso", "pelvis", "cuello", "brazo_", "antebrazo_", "muslo_", "pierna_")

def alisar_piel(E, v, f, idx, lista, iters=60, lam=0.5, mu=-0.53):
    """Alisado Taubin (sin encoger) solo de la piel del cuerpo base: quita los bultos de las piezas
    sin tocar ropa, cara, manos ni mutaciones."""
    import scipy.sparse as sp
    if "piel" not in lista: return v
    ip = lista.index("piel"); n = len(v)
    no_piel = np.zeros(n, bool); no_piel[f[idx != ip].ravel()] = True
    d_lisa = np.full(n, 1e9); d_otra = np.full(n, 1e9)
    for p in E.prims:
        if p.op != "union": continue
        lisa = bool(p.region) and p.region.startswith(LISAS) and p.tag == "piel"
        lo, hi = p.aabb[0] - 0.05, p.aabb[1] + 0.05
        m = np.all((v >= lo) & (v <= hi), 1)
        if not m.any(): continue
        d = p.dist(v[m]); sel = np.where(m)[0]
        tgt = d_lisa if lisa else d_otra
        tgt[sel] = np.minimum(tgt[sel], d)
    mover = (~no_piel) & (d_lisa < d_otra - 0.003)
    # peso suave: 1 lejos de lo que no se alisa, 0 cerca
    w = np.clip((d_otra - d_lisa - 0.003) / 0.02, 0, 1) * mover
    e = np.concatenate([f[:, [0, 1]], f[:, [1, 2]], f[:, [2, 0]]])
    A = sp.coo_matrix((np.ones(len(e)), (e[:, 0], e[:, 1])), shape=(n, n)).tocsr()
    A = ((A + A.T) > 0).astype(float)
    deg = np.asarray(A.sum(1)).ravel(); deg[deg == 0] = 1
    v = v.copy()
    for _ in range(iters):
        for k in (lam, mu):
            L = (A @ v) / deg[:, None] - v
            v += (k * w)[:, None] * L
    print("  piel alisada:", int(mover.sum()), "vértices", flush=True)
    return v

def alisar_pesos(ob, W, reg, iters=None, maximo=4):
    """Difunde los pesos por la malla en las uniones grandes (cadera, hombro, rodilla, codo) para que
    no salgan pliegues duros donde cambia la región. Manos, dedos y cara quedan como están."""
    import os
    iters = int(os.environ.get("ALISA_PESOS", "10")) if iters is None else iters
    if iters <= 0: return W
    nombres = list(W); M = np.stack([W[h] for h in nombres], 1)
    fijo = np.array([str(r).startswith(("dedo_", "mano_", "cara", "craneo", "lengua", "pie_")) for r in reg])
    ed = np.array([e.vertices[:] for e in ob.data.edges])
    for _ in range(iters):
        acc = np.zeros_like(M); cnt = np.zeros(len(M))
        np.add.at(acc, ed[:, 0], M[ed[:, 1]]); np.add.at(acc, ed[:, 1], M[ed[:, 0]])
        np.add.at(cnt, ed[:, 0], 1); np.add.at(cnt, ed[:, 1], 1)
        N = 0.5 * M + 0.5 * acc / np.maximum(cnt, 1)[:, None]
        M = np.where(fijo[:, None], M, N)
    orden = np.argsort(-M, 1); keep = np.zeros_like(M, bool)
    np.put_along_axis(keep, orden[:, :maximo], True, 1)
    M = np.where(keep, M, 0); M /= M.sum(1, keepdims=True)
    M[M < 0.01] = 0; M /= M.sum(1, keepdims=True)
    return {h: M[:, i] for i, h in enumerate(nombres)}

SIN_COSTURA = {"armadura", "rayon", "acolchado", "guante", "bata", "franja", "cordon", "agujeta", "vendas", "correa", "velcro", "antibalas", "sombra", "rapado", "cinturon", "suela", "suela_esp", "zapato"}

def limpiar_motas(f, idx, lista, MATS, iters=3):
    """Quita las motas de una prenda que se cuelan en otra donde las dos telas casi se tocan (por ejemplo la
    playera azul que asomaba en puntitos por dentro de la bata): una cara de tela sin ninguna vecina de su misma
    tela toma la tela de sus vecinas."""
    tela = np.array([t not in (SIN_COSTURA - {"bata"}) and MATS.get(t, ("",))[0] in ("tela", "punto", "mezclilla") for t in lista])
    nf = len(f)
    e = np.concatenate([f[:, [0, 1]], f[:, [1, 2]], f[:, [2, 0]]]); fi = np.tile(np.arange(nf), 3)
    e = np.sort(e, 1); key = e[:, 0].astype(np.int64)*(int(f.max()) + 1) + e[:, 1]
    o = np.argsort(key, kind="stable"); key, fi = key[o], fi[o]
    par = key[1:] == key[:-1]; a, b = fi[:-1][par], fi[1:][par]
    nb = np.full((nf, 3), -1, np.int64); k = np.zeros(nf, np.int64)
    for x, y in ((a, b), (b, a)):
        for xi, yi in zip(x, y):
            if k[xi] < 3: nb[xi, k[xi]] = yi; k[xi] += 1
    idx = np.asarray(idx).copy()
    for _ in range(iters):
        tv = np.where(nb >= 0, idx[np.maximum(nb, 0)], -1)
        mismo = (tv == idx[:, None]).sum(1)
        cand = tela[idx] & (mismo <= 1) & (tv >= 0).all(1)
        if not cand.any(): break
        tvc = tv[cand]
        # las dos vecinas que coinciden (si hay) mandan; una mota suelta o una tira de dos caras desaparece
        elige = np.where(tvc[:, 1] == tvc[:, 2], tvc[:, 1], np.where(tvc[:, 0] == tvc[:, 2], tvc[:, 0], np.where(tvc[:, 0] == tvc[:, 1], tvc[:, 0], -1)))
        ok = (elige >= 0) & (elige != idx[cand]) & tela[np.maximum(elige, 0)]
        sel = np.nonzero(cand)[0][ok]
        idx[sel] = elige[ok]
    return idx

def costuras(v, f, idx, lista, MATS):
    """Línea oscura donde se juntan dos prendas distintas (playera y pantalón, chamarra y camisa...),
    para que se note dónde termina cada una. Se pinta del lado de abajo de la junta, una cara de ancho."""
    def es_tela(t):
        return t not in SIN_COSTURA and MATS.get(t, ("",))[0] in ("tela", "punto", "mezclilla")
    tela = np.array([es_tela(t) for t in lista])
    if tela.sum() < 2: return idx, lista
    e = np.concatenate([f[:, [0, 1]], f[:, [1, 2]], f[:, [2, 0]]]); fi = np.tile(np.arange(len(f)), 3)
    e = np.sort(e, 1); key = e[:, 0].astype(np.int64)*len(v) + e[:, 1]
    o = np.argsort(key, kind="stable"); key, fi = key[o], fi[o]
    par = key[1:] == key[:-1]; a, b = fi[:-1][par], fi[1:][par]
    ta, tb = idx[a], idx[b]
    m = (ta != tb) & tela[ta] & tela[tb]
    if not m.any(): return idx, lista
    zc = v[f].mean(1)[:, 2]
    baja = np.where(zc[a] < zc[b], a, b)[m]
    lista = lista + ["costura"]; idx = idx.copy(); idx[baja] = len(lista) - 1
    return idx, lista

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
    if getattr(receta, "alisar", True): v = alisar_piel(E, v, f, np.asarray(idx), lista)
    idx = limpiar_motas(f, np.asarray(idx), list(lista), receta.MATS)
    idx, lista = costuras(v, f, np.asarray(idx), list(lista), receta.MATS)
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
    mat_baja = np.zeros(len(baja.data.polygons), np.int64); baja.data.polygons.foreach_get("material_index", mat_baja)   # (hornear los borra)
    imgs = hornear(alta, baja, tam)
    limpiar_tela_suelta(baja, imgs["color"], lista, tuple(getattr(receta, "TELAS_SUELTAS", ("bata",))), mat_baja)
    # esqueleto y pesos
    arm = armar_esqueleto(Jv, extra=tuple(getattr(receta, "HUESOS_EXTRA", ())) + tuple(getattr(receta, "_fx_huesos", ())))
    huesos = {b.name: (tuple(b.head_local), tuple(b.tail_local)) for b in arm.data.bones}
    def pesar(ob):
        P_ = np.array([vv.co[:] for vv in ob.data.vertices])
        reg = E.regiones(P_)
        sueltas = tuple(getattr(receta, "TELAS_SUELTAS", ("bata",)))
        try: suelto = np.isin(np.asarray(E.etiquetas(P_)[0], dtype=object), sueltas)
        except Exception: suelto = None
        W = pesos(P_, reg, {h: huesos[h] for h in huesos if not h.startswith(("Lengua", "FX_"))}, suelto=suelto)
        W = alisar_pesos(ob, W, reg)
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
        mz = getattr(pz, "mezcla", None)
        if mz:      # pieza flexible pesada entre dos huesos (la manguera de Elena)
            wb = mz[1]; va = ob.vertex_groups.new(name=pz.hueso); vb = ob.vertex_groups.new(name=mz[0])
            for i, w in enumerate(wb):
                if w < 1: va.add([i], 1.0 - float(w), "REPLACE")
                if w > 0: vb.add([i], float(w), "REPLACE")
        else:
            vg = ob.vertex_groups.new(name=pz.hueso); vg.add(list(range(len(ob.data.vertices))), 1.0, "REPLACE")
        ob.parent = arm; md = ob.modifiers.new("Esqueleto", "ARMATURE"); md.object = arm
        accesorios.append(ob)
    bpy.data.objects.remove(alta)
    print("  listo en", round(time.time() - t0, 1), "s", flush=True)
    return dict(arm=arm, baja=baja, accesorios=accesorios, J=Jv, E=E)
