"""Texturas de los personajes: un solo atlas por persona. Todo se pinta por punto, con la posición de cada texel en el patrón (P0), en el
cuerpo (P) y su normal, así no hay costuras de textura. Unidades: metros (los relieves, en milímetros)."""
import nativo
import ctypes, math, os
import numpy as np, bpy, cv2
from scipy.spatial import cKDTree

def lin(c): c = np.asarray(c, float); return np.where(c <= .04045, c/12.92, ((c + .055)/1.055)**2.4)
def srgb(x): x = np.clip(x, 0, 1); return np.where(x <= .0031308, 12.92*x, 1.055*x**(1/2.4) - .055)
def paso(x, a, b): t = np.clip((x - a)/(b - a), 0, 1); return t*t*(3 - 2*t)
def mez(a, b, t): return a + (np.asarray(b) - a)*np.asarray(t)[..., None]

_C = nativo.carga("rapido"); _f = np.ctypeslib.ndpointer(np.float32, flags="C"); _d = np.ctypeslib.ndpointer(np.float64, flags="C"); _i = np.ctypeslib.ndpointer(np.int32, flags="C"); F, L, U, I = ctypes.c_float, ctypes.c_long, ctypes.c_uint32, ctypes.c_int
_C.fbm.argtypes = [_f, L, F, F, F, I, U, F, _f]; _C.celdas.argtypes = [_f, L, F, U, _f, _f]; _C.rasteriza.argtypes = [_d, L, I, I, ctypes.c_double, _i, _f, _f, _f]

def fbm(P, tam, octavas=3, semilla=0, g=.5):
    """ruido suave 0..1 por punto; tam = tamaño de la mancha en metros (uno o tres números)"""
    P = np.ascontiguousarray(P, np.float32); t = np.broadcast_to(np.asarray(tam, float), 3); o = np.empty(len(P), np.float32); _C.fbm(P, len(P), *map(float, t), octavas, semilla, g, o); return o
def ruido(P, tam, semilla=0): return fbm(P, tam, 1, semilla)
def celdas(P, tam, semilla=0):
    """distancia (en celdas) a la semilla más cercana y a la segunda"""
    P = np.ascontiguousarray(P, np.float32); a, b = np.empty(len(P), np.float32), np.empty(len(P), np.float32); _C.celdas(P, len(P), float(tam), semilla, a, b); return a, b
def venas(P, tam, semilla=0, grueso=.06, tuerce=.5):
    """red de líneas delgadas y torcidas (0..1): venas, cuarteaduras"""
    Q = np.asarray(P, np.float32) + tuerce*tam*(np.stack([fbm(P, tam*.8, 2, semilla + k) for k in (31, 32, 33)], 1) - .5)*2; a, b = celdas(Q, tam, semilla); return 1 - paso(b - a, 0, grueso*2)


def rasteriza(P, T, W, H, holgura=.8):
    idx = np.full((H, W), -1, np.int32); wa = np.zeros((H, W), np.float32); wb = np.zeros((H, W), np.float32); mej = np.full((H, W), -1e30, np.float32); A = np.ascontiguousarray(P[T], np.float64).reshape(len(T), 6); _C.rasteriza(A, len(T), W, H, holgura, idx, wa, wb, mej); return idx, wa, wb

def rellena(I, hay, vueltas=8):
    I = I.astype(np.float32).copy(); hay = hay.copy(); k = np.ones((3, 3), np.float32)
    for _ in range(vueltas):
        w = cv2.filter2D(hay.astype(np.float32), -1, k); s = cv2.filter2D(I*(hay[..., None] if I.ndim == 3 else hay), -1, k); n = (w > 0) & ~hay; I[n] = (s/np.maximum(w, 1)[..., None] if I.ndim == 3 else s/np.maximum(w, 1))[n]; hay |= n
    return I


def sin_recorte(uvc, V, F, N):
    """los triángulos que el desplegador dejó sin lugar (se verían de otro color) toman el pedazo de textura del vecino"""
    e1, e2 = uvc[:, 1] - uvc[:, 0], uvc[:, 2] - uvc[:, 0]; ar = np.abs(e1[:, 0]*e2[:, 1] - e1[:, 1]*e2[:, 0])*N*N; a3 = np.linalg.norm(np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]]), axis=1); malo = ((ar < 1e-2) & (a3 > 2e-8)) | (np.abs(uvc).sum(-1) < 1e-9).any(1)
    if not malo.any(): return uvc
    uvc = uvc.copy()
    for _ in range(12):
        ed = {}
        for j in np.nonzero(~malo)[0]:
            for k in range(3): ed[(int(F[j, k]), int(F[j, (k + 1) % 3]))] = (j, k)
        nuevos = []
        for j in np.nonzero(malo)[0]:
            for k in range(3):
                q = ed.get((int(F[j, (k + 1) % 3]), int(F[j, k])))
                if q: w, m = q; a, b, c = uvc[w, (m + 1) % 3], uvc[w, m], uvc[w, (m + 2) % 3]; uvc[j, k], uvc[j, (k + 1) % 3], uvc[j, (k + 2) % 3] = a, b, (a + b)/2 + (c - (a + b)/2)*.35; nuevos.append(j); break
        if not nuevos: break
        malo[nuevos] = False
        if not malo.any(): break
    return uvc

class Lienzo:
    """despliega todas las partes en una textura y sabe, para cada texel, a qué punto de qué parte corresponde"""
    def __init__(self, partes, N=2048, pad=5, corta=None):
        import xatlas
        self.p, self.N = partes, N; at = xatlas.Atlas(); ini = []
        for p in partes: X = p["P0"] if p.get("plano", True) and p["P0"].shape == p["V"].shape else p["V"]; at.add_mesh((X*1000*p.get("esc", 1.)).astype(np.float32), p["F"].astype(np.uint32))
        co = xatlas.ChartOptions(); co.max_iterations = 4; co.normal_deviation_weight = .8; co.max_cost = 9.; co.straightness_weight = 3.; co.roundness_weight = .05; [setattr(co, a, b) for a, b in (corta or {}).items()]; po = xatlas.PackOptions(); po.padding = pad; po.bilinear = True; po.rotate_charts = True; po.resolution = N; at.generate(co, po); d = at.texels_per_unit
        for _ in range(9):
            k = max(at.width, at.height)/N
            if k <= 1 and at.atlas_count == 1: break
            d /= max(k, 1.003)*1.003; po.texels_per_unit = d; po.resolution = 0; at.generate(co, po)
        W = max(at.width, at.height, N); self.pxmm = d*N/W; U, T_, pie, k = [], [], [], 0
        for i, p in enumerate(partes): x, t, uv = at[i]; uv = uv*[at.width, at.height]/W; p["uvc"] = sin_recorte(uv[t.astype(int)], p["V"], p["F"], N); U.append(p["uvc"].reshape(-1, 2)); pie.append(np.full(len(t), i))
        self.UV = np.vstack(U); nt = len(self.UV)//3; idx, a, b = rasteriza(self.UV*N - .5, np.arange(nt*3).reshape(-1, 3), N, N); self.hay = idx >= 0; self.t = idx[self.hay]; self.w = np.stack([1 - a - b, a, b], -1)[self.hay].astype(np.float32); self.pie = np.concatenate(pie)[self.t]; self.t0 = np.cumsum([0] + [len(p["F"]) for p in partes]); self.uso = self.hay.mean(); self.res = {}
        print("   atlas %d px, %.2f px/mm, uso %.0f%%, %d recortes" % (N, self.pxmm, 100*self.uso, at.chart_count), flush=True)

    def de(self, i):
        """texeles de la parte i: máscara global, y función que interpola cualquier dato por vértice"""
        m = np.nonzero(self.pie == i)[0]; p = self.p[i]; f = p["F"][self.t[m] - self.t0[i]]; w = self.w[m]
        def g(a): a = np.asarray(a, np.float32); v = a[f]; return (v*w[..., None]).sum(1) if a.ndim > 1 else (v*w).sum(1)
        return m, g

    def sombras(self, muestras=10, dist=(.13, .016), N=1024):
        muestras = getattr(self, 'muestras', muestras)
        """sombra ancha y de rincones, con Cycles"""
        V = np.vstack([p["V"] + (50. if p.get("transparente") else 25. if p.get("aparte") else 0.) for p in self.p]); k = np.cumsum([0] + [len(p["V"]) for p in self.p]); F = np.vstack([p["F"] + a for p, a in zip(self.p, k)]); UV = self.UV
        for v, f in getattr(self, "tapan", ()): F = np.vstack([F, f + len(V)]); V = np.vstack([V, v]); UV = np.vstack([UV, np.full((len(f)*3, 2), -3.)])      # lo que hace sombra pero se pinta aparte (el cabello)
        me = bpy.data.meshes.new("h"); me.from_pydata(V.tolist(), [], F.tolist()); me.uv_layers.new(name="u").data.foreach_set("uv", UV.astype(np.float32).ravel()); me.polygons.foreach_set("use_smooth", [True]*len(F)); o = bpy.data.objects.new("h", me); sc = bpy.context.scene; sc.collection.objects.link(o)
        m = bpy.data.materials.new("h"); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); out = nt.nodes.new("ShaderNodeOutputMaterial"); em = nt.nodes.new("ShaderNodeEmission"); co = nt.nodes.new("ShaderNodeCombineColor"); nt.links.new(co.outputs[0], em.inputs[0]); nt.links.new(em.outputs[0], out.inputs[0])
        for i, d in enumerate(dist): a = nt.nodes.new("ShaderNodeAmbientOcclusion"); a.samples = 6; a.inputs["Distance"].default_value = d; nt.links.new(a.outputs["AO"], co.inputs[i])
        im = bpy.data.images.new("h", N, N, alpha=False, float_buffer=True); im.colorspace_settings.name = "Non-Color"; ti = nt.nodes.new("ShaderNodeTexImage"); ti.image = im; nt.nodes.active = ti; me.materials.append(m); sc.render.engine = "CYCLES"; sc.cycles.device = "CPU"; sc.cycles.samples = muestras; sc.cycles.use_denoising = False; sc.cycles.use_adaptive_sampling = False; bpy.context.view_layer.update()
        for x in sc.objects: x.select_set(False)
        o.select_set(True); bpy.context.view_layer.objects.active = o; bpy.ops.object.bake(type="EMIT", margin=4); a = np.empty(N*N*4, np.float32); im.pixels.foreach_get(a); bpy.data.images.remove(im); bpy.data.objects.remove(o); bpy.data.meshes.remove(me); a = a.reshape(N, N, 4)[..., :2].copy(); a = cv2.GaussianBlur(a, (3, 3), .7); a = cv2.resize(a, (self.N, self.N), interpolation=cv2.INTER_LINEAR); self.ao = a[self.hay]; return self.ao

    def pinta(self, pintores):
        """pintores[mat](lienzo, parte, m, g) -> dict(c=color lineal, r=aspereza, m=metal, h=relieve en mm, e=luz propia, ao=cuánto le hace la sombra)"""
        n = len(self.t); C = np.full((n, 3), .2, np.float32); R = np.full(n, .8, np.float32); M = np.zeros(n, np.float32); H = np.zeros(n, np.float32); E = np.zeros((n, 3), np.float32); K = np.ones(n, np.float32); Tn = np.zeros(n, np.float32)
        for i, p in enumerate(self.p):
            m, g = self.de(i)
            if not len(m): continue
            d = pintores[p["mat"]](self, p, m, g); C[m] = d["c"]; R[m] = d.get("r", .8); M[m] = d.get("m", 0.); H[m] = d.get("h", 0.); E[m] = d.get("e", 0.); K[m] = d.get("ao", 1.); Tn[m] = d.get("tinte", 0.)
        ao = self.ao; k = np.clip(.22 + .78*ao[:, 0], 0, 1)*np.clip(.30 + .70*ao[:, 1], 0, 1); k = 1 - K*(1 - k); s = .36 + .64*k; ex = 1 + Tn[:, None]*np.array([-.26, .05, .10], np.float32)      # la sombra en la piel es rojiza
        C = C*s[:, None]**ex; self.C, self.R, self.M, self.H, self.E, self.O, self.luz = C, R, M, H, E, k, E.max() > 0

    def guarda(self, ruta, fuerza=1.):
        N, hay = self.N, self.hay; esc = np.array([p.get("esc", 1.) for p in self.p], np.float32)[self.pie]
        def lleno(x, v=8): a = np.zeros((N, N) + x.shape[1:], np.float32); a[hay] = x; return rellena(a, hay, v)
        col = lleno(srgb(self.C)); media = self.C.mean(0); col[~rellena(hay.astype(np.float32), hay, 8).astype(bool)] = srgb(media)
        H = lleno(self.H, 3); px = np.zeros((N, N, 2), np.float32); px[hay] = self.px2 if hasattr(self, 'px2') else np.repeat((self.pxmm*esc)[:, None], 2, 1); dx = cv2.Sobel(H, cv2.CV_32F, 1, 0, ksize=3)/8*px[..., 0]; dy = cv2.Sobel(H, cv2.CV_32F, 0, 1, ksize=3)/8*px[..., 1]; b = cv2.erode(hay.astype(np.uint8), np.ones((3, 3), np.uint8)) > 0; dx = np.where(b, dx, 0); dy = np.where(b, dy, 0); n = np.stack([-dx*fuerza, -dy*fuerza, np.ones_like(dx)], -1); n /= np.linalg.norm(n, axis=-1, keepdims=True); n = n*.5 + .5
        orm = lleno(np.stack([self.O, np.clip(self.R, .05, 1), self.M], 1))
        def esc_(nom, I): I = (np.clip(I[::-1], 0, 1)*255 + .5).astype(np.uint8); cv2.imwrite(f"{ruta}_{nom}.png", I[..., [2, 1, 0, 3]] if I.shape[2] == 4 else I[..., ::-1])
        esc_("color", col); esc_("orm", orm); esc_("normal", n)
        if self.luz: esc_("luz", lleno(srgb(self.E)))
        return dict(luz=self.luz)
