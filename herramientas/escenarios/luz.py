"""Luz horneada con Cycles: cada vértice guarda cuánta luz le llega (cielo nublado, ventanas, lámparas y rebotes) y los
pisos llevan una calca con las sombras de contacto. El visor la multiplica por el color, así hay volumen y ambiente sin
calcular sombras en el celular. Se arma una escena de Blender con los mismos triángulos y se mide con «sondas»."""
import math, os
import numpy as np
import base, texturas
from base import MATS, unir, transformar, norm

MUEST = int(os.environ.get("MUESTRAS", 40))


def _malla(bpy, nombre, V, F, mats=None, idx=None):
    me = bpy.data.meshes.new(nombre); n, m = len(V), len(F)
    me.vertices.add(n); me.vertices.foreach_set("co", V.astype(np.float32).ravel())
    me.loops.add(m*3); me.loops.foreach_set("vertex_index", F.astype(np.int32).ravel())
    me.polygons.add(m); me.polygons.foreach_set("loop_start", np.arange(0, m*3, 3, dtype=np.int32))
    if idx is not None: me.polygons.foreach_set("material_index", idx.astype(np.int32))
    for x in mats or []: me.materials.append(x)
    me.update(); return me


def _material(bpy, nombre, E, cache):
    if nombre in cache: return cache[nombre]
    m = MATS[nombre]; b = bpy.data.materials.new(nombre); b.use_nodes = True; nt = b.node_tree; nt.nodes.clear(); o = nt.nodes.new("ShaderNodeOutputMaterial")
    c = np.array(texturas.a_lineal(m.color))
    if m.tex in texturas.TABLA or m.tex == "hojas": c = c*np.array(texturas.obtener(m.tex)["medio"]) if not m.tex.startswith("neutro") else c*.92
    d = nt.nodes.new("ShaderNodeBsdfDiffuse"); d.inputs[0].default_value = (*np.clip(c, .02, .85), 1); sal = d
    if nombre.startswith("luz") and nombre != "luz_apagada" or nombre in ("verde_salida", "rojo_luz", "azul_luz", "pantallas"):
        e = nt.nodes.new("ShaderNodeEmission"); e.inputs[0].default_value = (*c, 1); e.inputs[1].default_value = {"luz": E.luz["lamparas"], "luz_verde": E.luz.get("verde", 4.0)}.get(nombre, 1.0); sal = e
    elif m.alfa < .95 or m.mascara:
        t = nt.nodes.new("ShaderNodeBsdfTransparent"); mx = nt.nodes.new("ShaderNodeMixShader"); mx.inputs[0].default_value = .5 if m.mascara else (.12 if m.alfa < .5 else .45)
        nt.links.new(t.outputs[0], mx.inputs[1]); nt.links.new(d.outputs[0], mx.inputs[2]); sal = mx
    nt.links.new(sal.outputs[0], o.inputs[0]); cache[nombre] = b; return b


def _deja_pasar(bpy, m, f, cache):
    n = m.name + "|pasa"
    if n in cache: return cache[n]
    c = m.copy(); nt = c.node_tree; o = next(x for x in nt.nodes if x.type == "OUTPUT_MATERIAL"); s = o.inputs[0].links[0].from_socket
    t = nt.nodes.new("ShaderNodeBsdfTransparent"); x = nt.nodes.new("ShaderNodeMixShader"); x.inputs[0].default_value = 1 - f; nt.links.new(t.outputs[0], x.inputs[1]); nt.links.new(s, x.inputs[2]); nt.links.new(x.outputs[0], o.inputs[0]); cache[n] = c; return c


def _multi(bpy, nombre, D, E, cache):
    """una malla de Blender con varios materiales"""
    V, F, I, ms, k = [], [], [], [], 0
    for (g, m), A in D.items():
        if MATS[m].alfa == .99 or m == "exterior": continue            # calcas, sombras y el fondo de las ventanas no tapan luz
        pasa = E.luz.get("techo_pasa", 0) if g.startswith("techo") else 0          # láminas translúcidas: dejan pasar parte del cielo
        V.append(A[0]); F.append(A[4] + k); I.append(np.full(len(A[4]), len(ms))); ms.append(_deja_pasar(bpy, _material(bpy, m, E, cache), pasa, cache) if pasa else _material(bpy, m, E, cache)); k += len(A[0])
    if not V: return None
    return _malla(bpy, nombre, np.concatenate(V), np.concatenate(F), ms, np.concatenate(I))


class Sondas:
    def __init__(s): s.p, s.n, s.k = [], [], 0
    def mas(s, V, Nn, F=None, meter=.03):
        P = V.copy()
        if F is not None and len(F):          # se mide un poco hacia adentro de la cara para no caer en la esquina
            cen = V[F].mean(1); S = np.zeros_like(V); c = np.zeros(len(V))
            for j in range(3): np.add.at(S, F[:, j], cen); np.add.at(c, F[:, j], 1)
            d = S/np.maximum(c, 1)[:, None] - V; L = np.linalg.norm(d, axis=1, keepdims=True); P = V + d*np.minimum(.35, meter/np.maximum(L, 1e-6))
        s.p.append(P + Nn*.004); s.n.append(Nn); i = (s.k, s.k + len(V)); s.k += len(V); return i


def _escena(bpy):
    bpy.ops.wm.read_factory_settings(use_empty=True); S = bpy.context.scene; S.render.engine = "CYCLES"; y = S.cycles
    y.device = "CPU"; y.samples = MUEST; y.max_bounces = 5; y.diffuse_bounces = 4; y.transparent_max_bounces = 12; y.use_denoising = False; y.sample_clamp_indirect = 6
    S.render.threads_mode = "FIXED"; S.render.threads = int(os.environ.get("HILOS", 4)); return S


def _cielo(bpy, S, E):
    w = bpy.data.worlds.new("w"); S.world = w; w.use_nodes = True; nt = w.node_tree; bg = nt.nodes["Background"]; k = E.luz["cielo"]
    if E.luz.get("parejo"): bg.inputs[0].default_value = (1, 1, 1, 1); bg.inputs[1].default_value = k; return
    tc = nt.nodes.new("ShaderNodeTexCoord"); sp = nt.nodes.new("ShaderNodeSeparateXYZ"); ra = nt.nodes.new("ShaderNodeValToRGB")
    nt.links.new(tc.outputs["Generated"], sp.inputs[0]); nt.links.new(sp.outputs[2], ra.inputs[0]); nt.links.new(ra.outputs[0], bg.inputs[0]); bg.inputs[1].default_value = k
    e = ra.color_ramp.elements; e[0].position = 0.0; e[0].color = (.26, .27, .27, 1); e[1].position = 1; e[1].color = (.93, .98, 1.08, 1); x = e.new(.03); x.color = (.62, .68, .76, 1)
    if E.luz["sol"]:
        l = bpy.data.lights.new("s", "SUN"); l.energy = E.luz["sol"]*math.pi; l.angle = math.radians(E.luz.get("difuso", 14)); l.color = (1, .93, .80); o = bpy.data.objects.new("s", l); S.collection.objects.link(o)
        from mathutils import Vector
        o.rotation_euler = Vector(E.luz.get("dir", (.5, -.45, .8))).to_track_quat("Z", "Y").to_euler()


def _invisible(o):
    for k in ("diffuse", "glossy", "shadow", "transmission", "volume_scatter"): setattr(o, "visible_" + k, False)


def _medir(bpy, S, so):
    P, Nn = np.concatenate(so.p), np.concatenate(so.n)
    # sondas casi iguales (mismo lugar y misma dirección) se miden una sola vez
    cl = np.c_[np.round(P/.045), np.round(Nn*2.2)].astype(np.int32); _, uno, inv = np.unique(cl, axis=0, return_index=True, return_inverse=True); inv = inv.ravel(); print("sondas", len(P), "->", len(uno), flush=True); P, Nn = P[uno], Nn[uno]; ref = np.where(np.abs(Nn[:, 2:3]) < .9, (0., 0, 1), (1., 0, 0)); a = norm(np.cross(Nn, ref)); b = np.cross(Nn, a); e = .0015
    V = np.stack([P + a*e, P - a*e*.5 + b*e*.87, P - a*e*.5 - b*e*.87], 1).reshape(-1, 3); F = np.arange(len(V)).reshape(-1, 3)
    m = bpy.data.materials.new("sonda"); m.use_nodes = True; m.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (.8, .8, .8, 1)
    me = _malla(bpy, "sondas", V, F, [m]); at = me.color_attributes.new("luz", "FLOAT_COLOR", "CORNER"); me.color_attributes.active_color = at
    o = bpy.data.objects.new("sondas", me); S.collection.objects.link(o); _invisible(o)
    bpy.ops.object.select_all(action="DESELECT"); o.select_set(True); bpy.context.view_layer.objects.active = o
    bpy.ops.object.bake(type="DIFFUSE", pass_filter={"DIRECT", "INDIRECT"}, target="VERTEX_COLORS")
    c = np.empty(len(F)*12, np.float32); me.color_attributes["luz"].data.foreach_get("color", c); bpy.data.objects.remove(o)
    return c.reshape(-1, 3, 4)[..., :3].mean(1).astype(float)[inv]


def _tono(L, ref, g=.60, minimo=.2, tinte=.6, V=None):
    """de luz medida a multiplicador de color 0..1; el tinte se promedia por zonas para que no salgan manchas de color"""
    lum = np.maximum(L @ np.array((.2126, .7152, .0722)), 1e-5); f = np.clip((lum/ref)**g, minimo, 1.0); t = L/lum[:, None]
    if V is not None and len(V):
        T = L.copy(); acc = np.zeros_like(L); dl = (0, 1.3)
        for d in dl:
            _, inv = np.unique(np.floor(V/2.6 + d/2.6).astype(int), axis=0, return_inverse=True); inv = inv.ravel(); S = np.zeros((inv.max() + 1, 3)); np.add.at(S, inv, L); acc += norm(S)[inv]
        t = acc/np.maximum(acc @ np.array((.2126, .7152, .0722)), 1e-5)[:, None]
    t = np.clip(t, .5, 1.8)
    return np.clip(f[:, None]*(1 + (t - 1)*tinte), 0.04, 1)


def hornear(E):
    """devuelve (fijas, piezas, sueltas, sombras): los arreglos con el color de luz ya puesto."""
    import bpy
    fijas = unir(E); protos = {k: unir(p) for k, p in E.protos.items()}; sueltos = {n: unir(e) for n, e, _, _ in E.sueltos}
    copias = {k: list(v) for k, v in E.copias.items()}
    # ---- 1) sombra propia de cada pieza repetida o suelta, sola sobre un piso claro
    propios = {("p", k): d for k, d in protos.items()} | {("s", k): d for k, d in sueltos.items()}; AO = {}
    if propios:
        S = _escena(bpy); S.cycles.samples = max(24, MUEST//2); cache = {}; so = Sondas(); reg = []; x = 0
        falso = type("X", (), {"luz": dict(cielo=1.0, lamparas=0.0, sol=0, parejo=True)}); _cielo(bpy, S, falso)
        for key, D in propios.items():
            V = np.concatenate([a[0] for a in D.values()]); an = max(np.ptp(V[:, 0]), .3); x += an + 2.5; M = base.tras(x - V[:, 0].min(), 0, 0); x += an
            me = _multi(bpy, "p", D, falso, cache)
            if me: o = bpy.data.objects.new("p", me); o.matrix_world = __import__("mathutils").Matrix(M.tolist()); S.collection.objects.link(o)
            for gm, A in D.items(): reg.append((key, gm, so.mas(A[0] + M[:3, 3], A[1], A[4], .012)))
        pi = _malla(bpy, "piso", np.array([(-20, -30, -.002), (x + 20, -30, -.002), (x + 20, 30, -.002), (-20, 30, -.002)], float), np.array([(0, 1, 2), (0, 2, 3)]), [_material(bpy, "concreto", falso, cache)])
        S.collection.objects.link(bpy.data.objects.new("piso", pi)); L = _medir(bpy, S, so).mean(1)
        for key, gm, (a, b) in reg: AO[(key, gm)] = L[a:b]
    # ---- 2) el escenario completo
    S = _escena(bpy); cache = {}; _cielo(bpy, S, E); so = Sondas(); me = _multi(bpy, "fijas", fijas, E, cache); Mx = __import__("mathutils").Matrix
    if me: S.collection.objects.link(bpy.data.objects.new("fijas", me))
    rf = {gm: so.mas(A[0], A[1], A[4]) for gm, A in fijas.items()}; rc = {}; rng = np.random.default_rng(1)
    def muestras(key, D):
        VV = np.concatenate([a[0] for a in D.values()]); NN = np.concatenate([a[1] for a in D.values()]); ao = np.concatenate([AO[(key, gm)] for gm in D]); q = np.argsort(-ao)[:max(12, len(ao)//4)]
        q = rng.choice(q, min(14, len(q)), replace=False); return VV[q], NN[q], np.maximum(ao[q], .15)
    for k, D in protos.items():
        me = _multi(bpy, k, D, E, cache); mu = muestras(("p", k), D)
        for i, (M, t) in enumerate(copias[k]):
            if me: o = bpy.data.objects.new(k, me); S.collection.objects.link(o); o.matrix_world = Mx(M.tolist())
            rc[(k, i)] = (so.mas(mu[0] @ M[:3, :3].T + M[:3, 3], norm(mu[1] @ np.linalg.inv(M[:3, :3]))), mu[2])
    rs = {}
    for n, e, org, _ in E.sueltos:
        D = sueltos[n]; me = _multi(bpy, n, D, E, cache); mu = muestras(("s", n), D)
        if me: o = bpy.data.objects.new(n, me); o.location = org; S.collection.objects.link(o)
        rs[n] = (so.mas(mu[0] + np.array(org), mu[1]), mu[2])
    # calcas de sombra de los pisos
    imgs = []
    for x0, y0, x1, y1, z, px in E.sombras:
        w, h = (px, max(64, round(px*(y1 - y0)/(x1 - x0)/4)*4)) if x1 - x0 >= y1 - y0 else (max(64, round(px*(x1 - x0)/(y1 - y0)/4)*4), px)
        me = _malla(bpy, "calca", np.array([(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)], float), np.array([(0, 1, 2), (0, 2, 3)])); uv = me.uv_layers.new(name="u")
        for i, c in enumerate(((0, 0), (1, 0), (1, 1), (0, 0), (1, 1), (0, 1))): uv.data[i].uv = c
        im = bpy.data.images.new("calca", w, h, float_buffer=True); m = bpy.data.materials.new("calca"); m.use_nodes = True; nt = m.node_tree
        t = nt.nodes.new("ShaderNodeTexImage"); t.image = im; nt.nodes.active = t; me.materials.append(m); o = bpy.data.objects.new("calca", me); S.collection.objects.link(o); _invisible(o)
        bpy.ops.object.select_all(action="DESELECT"); o.select_set(True); bpy.context.view_layer.objects.active = o
        mp = (x1 - x0)/w; S.cycles.samples = int(max(MUEST*1.2, min(320, MUEST*1.2*max(1, (mp/.03)**2), 2.0e7/(w*h))));     # píxeles grandes: más muestras o el piso sale manchado
        bpy.ops.object.bake(type="DIFFUSE", pass_filter={"DIRECT", "INDIRECT"}, target="IMAGE_TEXTURES", margin=2)
        a = np.empty(w*h*4, np.float32); im.pixels.foreach_get(a); a = a.reshape(h, w, 4)[::-1, :, :3].mean(-1); imgs.append(limpia(a)); bpy.data.objects.remove(o)
    S.cycles.samples = MUEST; L = _medir(bpy, S, so); lum = L @ np.array((.2126, .7152, .0722))
    if imgs: ref = np.percentile(np.concatenate([i.ravel()[::7] for i in imgs]), E.luz.get("pct", 88))
    else:
        up = np.concatenate([lum[a:b][fijas[gm][1][:, 2] > .8] for gm, (a, b) in rf.items()] or [lum]); ref = np.percentile(up, E.luz.get("pct", 85))
    ref = max(ref, 1e-4); mn = E.luz.get("minimo", .22)
    for gm, (a, b) in rf.items():
        V, Nn, UV, C, F = fijas[gm]; m = MATS[gm[1]]
        if gm[0] in base.MUNDO: L[a:b] = parejo(L[a:b], V, Nn)
        f = np.ones((b - a, 3)) if m.emi or m.alfa < .5 or gm[1] == "sombra" else _tono(L[a:b], ref, g=E.luz.get("gama", .60), minimo=mn, V=V)
        fijas[gm] = (V, Nn, UV, np.clip(C*f, 0, 1), F)
    def propio(D, key):
        for gm, A in list(D.items()):
            m = MATS[gm[1]]; ao = np.clip(AO[(key, gm)], 0, 1)**.55; ao = np.clip(ao*1.06, .22, 1)
            if m.emi or m.alfa < .5: ao = np.ones_like(ao)
            D[gm] = (A[0], A[1], A[2], np.clip(A[3]*ao[:, None], 0, 1), A[4])
    for k, D in protos.items(): propio(D, ("p", k))
    for n, D in sueltos.items(): propio(D, ("s", n))
    def tinte(r): (a, b), ao = r; q = np.median(L[a:b]/ao[:, None]*.92, axis=0)[None]; return _tono(q, ref, g=E.luz.get("gama", .60), minimo=max(mn, .26), tinte=.25)[0]
    piezas = {k: (D, [(M, np.clip(tinte(rc[(k, i)])*(1 if t is None else np.asarray(t)), 0, 1)) for i, (M, t) in enumerate(copias[k])]) for k, D in protos.items()}
    sueltas = {n: (D, tinte(rs[n])) for n, D in sueltos.items()}
    som = [(E.sombras[i], np.clip((np.maximum(im, 1e-5)/ref)**.82, .12, 1)) for i, im in enumerate(imgs)]
    return fijas, piezas, sueltas, som


def limpia(a, R=6, sd=3.2):
    """quita el moteado del cálculo sin borrar el filo de las sombras (filtro bilateral guiado por la imagen ya suavizada)"""
    g = suave(a, 2.0); s2 = 2*(.09*max(float(np.median(g)), 1e-4))**2; S = np.zeros_like(a, dtype=np.float32); W = np.zeros_like(S); p = np.pad(a, R, mode="edge").astype(np.float32); q = np.pad(g, R, mode="edge").astype(np.float32); h, w = a.shape
    for dy in range(-R, R + 1):
        for dx in range(-R, R + 1):
            v = (slice(R + dy, R + dy + h), slice(R + dx, R + dx + w)); k = np.exp(-(dx*dx + dy*dy)/(2*sd*sd) - (q[v] - g)**2/s2); S += k*p[v]; W += k
    return S/W


def parejo(L, V, Nn):
    """dos pasadas: la chica quita el grano y la grande deja el muro parejo, sin manchones"""
    return _parejo(_parejo(L, V, Nn, .95), V, Nn, 2.4)


def _parejo(L, V, Nn, r):
    """promedia la luz de muros y techos con sus vecinos del mismo plano (quita el grano del cálculo)"""
    S = np.zeros_like(L); q = np.round(Nn*2).astype(int)
    for d in ((0, 0, 0), (.33, .5, .67), (.67, .25, .33), (.5, .75, .1)):
        _, inv = np.unique(np.c_[np.floor(V/r + np.array(d)).astype(int), q], axis=0, return_inverse=True); inv = inv.ravel(); n = np.bincount(inv)[:, None]; T = np.zeros((len(n), 3)); np.add.at(T, inv, L); S += (T/n)[inv]
    return S/4*.8 + L*.2


def suave(a, s):
    r = int(3*s) + 1; k = np.exp(-(np.arange(-r, r + 1)**2)/(2*s*s)); k /= k.sum()
    for ax in (0, 1): a = np.apply_along_axis(lambda v: np.convolve(np.pad(v, r, mode="edge"), k, "valid"), ax, a)
    return a
