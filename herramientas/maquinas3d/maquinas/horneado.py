"""Texturas del metal: despliega las piezas (xatlas), hornea sombras y orillas con Cycles y pinta el metal gastado con ruido 3D.
Todo se calcula en el espacio de la pieza, así que no hay costuras ni estirones."""
import bpy, numpy as np, cv2
from .piezas import normales


# ---------------------------------------------------------------- despliegue
def despliega(mallas, N=2048, pad=4, escalas=None):
    """mallas: lista de Malla. Regresa por malla dict(V, T, uv, mat, xref, NL): vértices ya partidos por costuras (mm), triángulos, uv 0..1"""
    import xatlas
    at = xatlas.Atlas(); datos = []
    for i, M in enumerate(mallas):
        V = M.verts(); Nl = normales(V, M.F); T, mat, NT = [], [], []; k = 0
        for f, m in zip(M.F, M.mat):
            for j in range(1, len(f) - 1): T.append((f[0], f[j], f[j + 1])); mat.append(m); NT.append((k, k + j, k + j + 1))
            k += len(f)
        T = np.array(T); NT = np.array(NT); e = (escalas or [1.] * len(mallas))[i]
        # parte los vértices donde la normal cambia, para que cada vértice tenga una sola
        cl = np.column_stack([T.ravel(), np.round(Nl[NT.ravel()] * 400).astype(int)]); _, uno, inv = np.unique(cl, axis=0, return_index=True, return_inverse=True); inv = inv.ravel(); P = V[T.ravel()[uno]]; Nv = Nl[NT.ravel()[uno]]; T2 = inv.reshape(-1, 3)
        A = np.linalg.norm(np.cross(P[T2[:, 1]] - P[T2[:, 0]], P[T2[:, 2]] - P[T2[:, 0]]), axis=1); ok = A > 1e-5; T2 = T2[ok]; mat = [m for m, s in zip(mat, ok) if s]
        at.add_mesh((P * e).astype(np.float32), T2.astype(np.uint32), Nv.astype(np.float32)); datos.append((P, Nv, mat))
    co = xatlas.ChartOptions(); co.max_iterations = 3; co.normal_deviation_weight = 1.2; co.max_cost = 4.; co.normal_seam_weight = .6; po = xatlas.PackOptions(); po.padding = pad; po.bilinear = True; po.rotate_charts = True; po.resolution = N; at.generate(co, po)
    # ajusta la escala hasta que todo entre en un cuadrado
    d = at.texels_per_unit
    for _ in range(8):
        k = max(at.width, at.height) / N
        if k <= 1 and at.atlas_count == 1: break
        d /= max(k, 1.004) * 1.004; po.texels_per_unit = d; po.resolution = 0; at.generate(co, po)
    W = max(at.width, at.height, N); out = []
    for i, (P, Nv, mat) in enumerate(datos): x, T, uv = at[i]; out.append(dict(V=P[x], N=Nv[x], T=T.astype(int), uv=uv * [at.width, at.height] / W, mat=mat))
    print('   atlas %d px, %.2f px/mm, uso %.0f%%, %d recortes' % (N, d * N / W, at.utilization * 100, at.chart_count)); return out, d * N / W

def cuadricula(D, N, mats):
    """pinta posición, normal y material en la textura"""
    pos = np.zeros((N, N, 3), np.float32); nor = np.zeros((N, N, 3), np.float32); ide = np.full((N, N), 255, np.uint8); pie = np.full((N, N), 255, np.uint8); idx = {m: i for i, m in enumerate(mats)}
    for ip, d in enumerate(D):
        U = d['uv'] * N - .5
        for t, m in zip(d['T'], d['mat']):
            a, b, c = U[t]; x0, y0 = np.floor(np.minimum(np.minimum(a, b), c)).astype(int); x1, y1 = np.ceil(np.maximum(np.maximum(a, b), c)).astype(int); x0, y0 = max(x0, 0), max(y0, 0); x1, y1 = min(x1, N - 1), min(y1, N - 1); den = (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])
            if abs(den) < 1e-9 or x1 < x0 or y1 < y0: continue
            X, Y = np.meshgrid(np.arange(x0, x1 + 1), np.arange(y0, y1 + 1)); w1 = ((X - a[0]) * (c[1] - a[1]) - (Y - a[1]) * (c[0] - a[0])) / den; w2 = ((b[0] - a[0]) * (Y - a[1]) - (b[1] - a[1]) * (X - a[0])) / den; w0 = 1 - w1 - w2; e = .75 / np.sqrt(abs(den)) if abs(den) > 1 else .75; s = (w0 > -e) & (w1 > -e) & (w2 > -e); dentro = (w0 >= 0) & (w1 >= 0) & (w2 >= 0); q = s & (dentro | (ide[y0:y1 + 1, x0:x1 + 1] == 255))
            if not q.any(): continue
            W = np.stack([w0[q], w1[q], w2[q]], 1); yy, xx = Y[q], X[q]; pos[yy, xx] = W @ d['V'][t]; nor[yy, xx] = W @ d['N'][t]; ide[yy, xx] = idx[m]; pie[yy, xx] = ip
    nor /= np.maximum(np.linalg.norm(nor, axis=2, keepdims=True), 1e-6); return pos, nor, ide, pie


# ---------------------------------------------------------------- horno
def malla_uv(nombre, D, matrices=None):
    """una sola malla de Blender (metros) con las piezas en su lugar, para hornear"""
    V, F, UV, NN = [], [], [], []; k = 0
    for i, d in enumerate(D):
        M = np.eye(4) if matrices is None else matrices[i]; V.append((d['V'] @ M[:3, :3].T + M[:3, 3]) * .001); NN.append(d['N'] @ M[:3, :3].T); F.append(d['T'] + k); UV.append(d['uv']); k += len(d['V'])
    V, F, UV, NN = map(np.vstack, (V, F, UV, NN)); me = bpy.data.meshes.new(nombre); me.from_pydata(V.tolist(), [], F.tolist()); u = me.uv_layers.new(name='UVMap'); u.data.foreach_set('uv', UV[F.ravel()].ravel().astype(np.float32)); me.polygons.foreach_set('use_smooth', [True] * len(F)); me.normals_split_custom_set(NN[F.ravel()].tolist()); o = bpy.data.objects.new(nombre, me); bpy.context.collection.objects.link(o); return o

def hornea_sombras(obj, N, muestras=16, dist=(.22, .018, .0075), extra=()):
    """R = sombra ancha, G = rincones, B = orillas (1 = nada)"""
    m = bpy.data.materials.new('horno'); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); out = nt.nodes.new('ShaderNodeOutputMaterial'); em = nt.nodes.new('ShaderNodeEmission'); co = nt.nodes.new('ShaderNodeCombineColor'); nt.links.new(co.outputs[0], em.inputs[0]); nt.links.new(em.outputs[0], out.inputs[0])
    for i, d in enumerate(dist): a = nt.nodes.new('ShaderNodeAmbientOcclusion'); a.samples = 8; a.inside = i == 2; a.inputs['Distance'].default_value = d; nt.links.new(a.outputs['AO'], co.inputs[i])
    im = bpy.data.images.new('horno', N, N, alpha=False, float_buffer=True); im.colorspace_settings.name = 'Non-Color'; ti = nt.nodes.new('ShaderNodeTexImage'); ti.image = im; nt.nodes.active = ti; obj.data.materials.clear(); obj.data.materials.append(m)
    s = bpy.context.scene; s.render.engine = 'CYCLES'; s.cycles.device = 'CPU'; s.cycles.samples = muestras; s.cycles.use_denoising = False; s.cycles.use_adaptive_sampling = False; s.render.bake.margin = 0; s.render.bake.use_clear = True
    bpy.context.view_layer.update()
    for o in bpy.context.scene.objects: o.select_set(False)
    obj.select_set(True); bpy.context.view_layer.objects.active = obj; bpy.ops.object.bake(type='EMIT', margin=0); a = np.empty(N * N * 4, np.float32); im.pixels.foreach_get(a); bpy.data.images.remove(im); return a.reshape(N, N, 4)[..., :3].copy()


# ---------------------------------------------------------------- ruido
def _h(i, j, k, s): 
    n = (i.astype(np.uint32) * np.uint32(374761393) + j.astype(np.uint32) * np.uint32(668265263) + k.astype(np.uint32) * np.uint32(2147483647) + np.uint32(s * 1274126177 & 0xffffffff)); n = (n ^ (n >> np.uint32(13))) * np.uint32(1274126177); return ((n ^ (n >> np.uint32(16))) & np.uint32(0xffffff)).astype(np.float32) / 16777215.

def ruido(P, tam, semilla=0):
    """ruido suave 0..1 con manchas de 'tam' milímetros (número o xyz)"""
    q = P / np.asarray(tam, np.float32); i = np.floor(q).astype(np.int32); f = (q - i).astype(np.float32); f = f * f * f * (f * (f * 6 - 15) + 10); x, y, z = i[..., 0], i[..., 1], i[..., 2]; fx, fy, fz = f[..., 0], f[..., 1], f[..., 2]; r = 0
    for a in (0, 1):
        for b in (0, 1):
            for c in (0, 1): r = r + _h(x + a, y + b, z + c, semilla) * (fx if a else 1 - fx) * (fy if b else 1 - fy) * (fz if c else 1 - fz)
    return r

def fbm(P, tam, oct=4, semilla=0, g=.5):
    r, a, t = 0, 1., 0.; tam = np.asarray(tam, np.float32)
    for o in range(oct): r = r + a * ruido(P + 17.3 * o, tam / 2 ** o, semilla + o * 7); t += a; a *= g
    return r / t

def paso(x, a, b): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)

def rayones(P, N, n=5, semilla=0, largo=70., sep=26., fino=.55):
    """rayas finas y sueltas en varias direcciones"""
    rng = np.random.default_rng(semilla); out = np.zeros(P.shape[:-1], np.float32)
    for i in range(n):
        d = rng.normal(size=3); d /= np.linalg.norm(d); u = np.cross(d, rng.normal(size=3)); u /= np.linalg.norm(u); w = np.cross(d, u); q = np.stack([P @ d / largo, P @ u / sep, P @ w / sep], -1).astype(np.float32); c = np.floor(q).astype(np.int32); f = q - c; cy = .2 + .6 * _h(c[..., 0], c[..., 1], c[..., 2], semilla + i * 11 + 1); cz = .2 + .6 * _h(c[..., 0], c[..., 1], c[..., 2], semilla + i * 11 + 2); si = _h(c[..., 0], c[..., 1], c[..., 2], semilla + i * 11 + 3)
        # una raya es un plano que corta la superficie: distancia a ese plano dentro de la celda
        g = np.abs((f[..., 1] - cy) + .35 * (f[..., 0] - .5) * (cz - .5)) * sep; lim = (np.abs(f[..., 0] - .5) < .15 + .33 * si) & (np.abs(f[..., 2] - cz) < .42) & (si > .55); out = np.maximum(out, np.where(lim, np.clip(1.4 - g / fino, 0, 1) * (.35 + .65 * si), 0))
    return out

def rellena(I, hay, vueltas=10):
    """estira los colores fuera de cada recorte para que no se vean costuras"""
    I = I.astype(np.float32); hay = hay.copy(); k = np.ones((3, 3), np.float32)
    for _ in range(vueltas):
        w = cv2.filter2D(hay.astype(np.float32), -1, k); s = cv2.filter2D(I * (hay[..., None] if I.ndim == 3 else hay), -1, k); n = (w > 0) & ~hay; I[n] = (s / np.maximum(w, 1)[..., None] if I.ndim == 3 else s / np.maximum(w, 1))[n]; hay |= n
    return I

def srgb(x): x = np.clip(x, 0, 1); return np.where(x <= .0031308, 12.92 * x, 1.055 * x ** (1 / 2.4) - .055)

def normal_de_altura(h, hay, pxmm, fuerza=1.):
    """mapa de normales (OpenGL: verde hacia arriba) a partir de una altura en milímetros"""
    H = rellena(h, hay, 3); dx = cv2.Sobel(H, cv2.CV_32F, 1, 0, ksize=3) / 8 * pxmm; dy = cv2.Sobel(H, cv2.CV_32F, 0, 1, ksize=3) / 8 * pxmm; borde = cv2.erode(hay.astype(np.uint8), np.ones((3, 3), np.uint8)) > 0; dx = np.where(borde, dx, 0); dy = np.where(borde, dy, 0); n = np.stack([-dx * fuerza, -dy * fuerza, np.ones_like(dx)], -1); n /= np.linalg.norm(n, axis=-1, keepdims=True); return n * .5 + .5
