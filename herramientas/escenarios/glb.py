"""Escribe el escenario ya iluminado: GLB para la página (con copias de GPU) y FBX para Roblox (mallas de menos de 20 000 triángulos)."""
import io, json, math, os, struct
import numpy as np
from PIL import Image
import texturas, base
from base import MATS, transformar

MIN_COPIAS = 4


# ------------------------------------------------------------------ atlas de letreros, calcas y sombras
def atlas(imgs, ancho=1024, margen=2):
    """acomoda imágenes en repisas; devuelve (imagen, [(u0, v0, u1, v1)])"""
    if not imgs: return None, []
    esc = 1.0
    while True:
        orden = sorted(range(len(imgs)), key=lambda i: -imgs[i].height); x = y = h = 0; pos = {}
        for i in orden:
            w, a = [max(4, round(k*esc)) for k in imgs[i].size]; w = min(w, ancho - 2*margen)
            if x + w + 2*margen > ancho: x, y, h = 0, y + h, 0
            pos[i] = (x + margen, y + margen, w, a); x += w + 2*margen; h = max(h, a + 2*margen)
        alto = y + h
        if alto <= ancho: break
        esc *= .93
    A = next(p for p in (64, 128, 256, 512, 1024, 2048) if p >= alto); modo = "RGBA" if any(i.mode == "RGBA" for i in imgs) else "RGB"
    S = Image.new(modo, (ancho, A), (0, 0, 0, 0) if modo == "RGBA" else (128, 128, 128)); uv = []
    for i, im in enumerate(imgs):
        x, y, w, a = pos[i]; q = im.convert(modo).resize((w, a), Image.LANCZOS)
        if modo == "RGB": S.paste(q.resize((w + 2*margen, a + 2*margen)), (x - margen, y - margen))
        S.paste(q, (x, y)); uv.append((x/ancho, 1 - (y + a)/A, (x + w)/ancho, 1 - y/A))
    return S, uv


def reubicar(UV, rects):
    if not rects: return UV
    k = np.floor(UV[:, 0]/10 + 1e-6).astype(int); u = UV[:, 0] - 10*k; R = np.array(rects)[k]
    return np.stack([R[:, 0] + u*(R[:, 2] - R[:, 0]), R[:, 1] + UV[:, 1]*(R[:, 3] - R[:, 1])], 1)


def preparar(E, luz, sangrado=True):
    """junta todo: {(grupo, mat): arreglos} fijas (incluye piezas con pocas copias), piezas, sueltas y las imágenes"""
    fijas, piezas, sueltas, som = luz; fijas = {k: [v] for k, v in fijas.items()}; rep = {}
    for k, (D, cs) in piezas.items():
        if len(cs) >= MIN_COPIAS or k in E.marcas: rep[k] = (D, cs); continue
        for M, t in cs:
            for gm, A in D.items(): fijas.setdefault(gm, []).append(transformar(A, M, t if not MATS[gm[1]].emi else None))
    im = {}
    im["@rotulos"], ru = atlas([i for _, i in sorted(E.rot.values(), key=lambda t: t[0])], E.luz.get("atlas", 1024))
    ca = [i.convert("RGBA") for _, i in sorted(E.cal.values(), key=lambda t: t[0])]
    im["@calcas"], cu = atlas(ca, 1024 if len(ca) > 3 else 512)
    if ca: im["@calcas"] = sangrar(im["@calcas"])
    ss = []
    for q, f in som:
        a = 1 - f**(1/2.2); ss.append(Image.merge("RGBA", [Image.new("L", f.shape[::-1], 0)]*3 + [Image.fromarray((a*255 + .5).astype(np.uint8))]))
    if len(ss) == 1: im["@sombra"], su = ss[0], [(0, 0, 1, 1)]
    else: im["@sombra"], su = atlas(ss, max([1024] + [i.width + 4 for i in ss]))
    for i, ((x0, y0, x1, y1, z, px), f) in enumerate(som):
        V = np.array([(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)], float); r = su[i]
        fijas.setdefault(("piso", "sombra"), []).append((V, np.tile((0., 0, 1), (4, 1)), np.array([(r[0], r[1]), (r[2], r[1]), (r[2], r[3]), (r[0], r[3])]), np.ones((4, 3)), np.array([(0, 1, 2), (0, 2, 3)])))
    def arregla(D):
        o = {}
        for gm, A in D.items():
            t = MATS[gm[1]].tex
            if t in ("@rotulos", "@calcas"): A = (A[0], A[1], reubicar(A[2], ru if t == "@rotulos" else cu), A[3], A[4])
            o[gm] = A
        return o
    fijas = arregla({k: juntar(v) for k, v in fijas.items()})
    return fijas, {k: (arregla(D), cs) for k, (D, cs) in rep.items()}, {n: (arregla({g: (a[0], a[1], a[2], np.clip(a[3]*t, 0, 1), a[4]) for g, a in D.items()})) for n, (D, t) in sueltas.items()}, im


def sangrar(im):
    """el color de las calcas se extiende bajo la parte transparente para que no salga orilla clara"""
    a = np.asarray(im, float); c = a[..., :3].copy(); w = a[..., 3:]/255; cw = c*w
    for _ in range(24):
        for ax in (0, 1):
            cw = (cw + np.roll(cw, 1, ax) + np.roll(cw, -1, ax))/3; w = (w + np.roll(w, 1, ax) + np.roll(w, -1, ax))/3
    q = np.where(w > 1e-4, cw/np.maximum(w, 1e-4), 60); m = a[..., 3:] > 20
    return Image.fromarray(np.concatenate([np.where(m, c, q), a[..., 3:]], -1).clip(0, 255).astype(np.uint8), "RGBA")


def juntar(L):
    k = 0; o = [[], [], [], [], []]
    for A in L:
        for i in range(4): o[i].append(A[i])
        o[4].append(A[4] + k); k += len(A[0])
    return tuple(np.concatenate(x) for x in o)


# ------------------------------------------------------------------ GLB
def yup(V): return np.stack([V[:, 0], V[:, 2], -V[:, 1]], 1)
def cuat(R):
    """matriz de giro -> cuaternión xyzw"""
    t = np.trace(R)
    if t > 0: s = math.sqrt(t + 1)*2; q = ((R[2, 1] - R[1, 2])/s, (R[0, 2] - R[2, 0])/s, (R[1, 0] - R[0, 1])/s, s/4)
    else:
        i = int(np.argmax(np.diag(R))); j, k = (i + 1) % 3, (i + 2) % 3; s = math.sqrt(max(R[i, i] - R[j, j] - R[k, k] + 1, 1e-12))*2; q = [0]*4; q[i] = s/4; q[j] = (R[j, i] + R[i, j])/s; q[k] = (R[k, i] + R[i, k])/s; q[3] = (R[k, j] - R[j, k])/s
    return np.array(q)
CONV = np.array([[1, 0, 0], [0, 0, 1], [0, -1, 0]], float)


CHICAS = ("corcho", "neutro_tela", "neutro_metal", "corteza", "neutro_plastico", "madera_clara", "melamina")
RANGO = 128.0
def tt(d):
    d["extensions"] = dict(KHR_texture_transform=dict(scale=[RANGO, RANGO])); return d


class Glb:
    def __init__(s, E, im, px=512, movil=False):
        s.j = dict(asset=dict(version="2.0", generator="escenarios de Dia Cero"), scene=0, scenes=[dict(name=E.nombre, nodes=[])], nodes=[], meshes=[], materials=[], accessors=[], bufferViews=[], buffers=[], images=[], textures=[], samplers=[dict(wrapS=10497, wrapT=10497, magFilter=9729, minFilter=9987)])
        s.b = bytearray(); s.im, s.px, s.movil = im, px, movil; s.mat, s.te = {}, {}; s.ext = {"EXT_texture_webp"}
    def vista(s, datos, target=None):
        while len(s.b) % 4: s.b.append(0)
        v = dict(buffer=0, byteOffset=len(s.b), byteLength=len(datos))
        if target: v["target"] = target
        s.b += datos; s.j["bufferViews"].append(v); return len(s.j["bufferViews"]) - 1
    def acc(s, a, tipo, comp=5126, target=None, mm=False, norma=False):
        a = np.asarray(a, {5126: np.float32, 5125: np.uint32, 5123: np.uint16, 5121: np.uint8}[comp]); d = dict(bufferView=s.vista(a.tobytes(), target), componentType=comp, count=len(a), type=tipo)
        if mm: d["min"] = np.atleast_1d(a.min(0)).tolist(); d["max"] = np.atleast_1d(a.max(0)).tolist()
        if norma: d["normalized"] = True
        s.j["accessors"].append(d); return len(s.j["accessors"]) - 1
    def textura(s, clave, img, q=82):
        if clave in s.te: return s.te[clave]
        b = io.BytesIO(); img.save(b, "WEBP", quality=q, method=6, alpha_quality=45 if clave == "@sombra" else 60)
        s.j["images"].append(dict(name=clave.strip("@"), mimeType="image/webp", bufferView=s.vista(b.getvalue()))); s.j["textures"].append(dict(sampler=0, extensions=dict(EXT_texture_webp=dict(source=len(s.j["images"]) - 1))))
        s.te[clave] = len(s.j["textures"]) - 1; return s.te[clave]
    def material(s, n):
        if n in s.mat: return s.mat[n]
        m = MATS[n]; c = texturas.a_lineal(m.color); d = dict(name=n, pbrMetallicRoughness=dict(metallicFactor=float(m.metal))); p = d["pbrMetallicRoughness"]; k = 1.0; rug = m.rug or .6
        if m.tex and m.tex.startswith("@"):
            im = s.im[m.tex]
            if s.movil: im = im.resize((max(32, im.width//2), max(32, im.height//2)), Image.LANCZOS)
            p["baseColorTexture"] = dict(index=s.textura(m.tex, im, {"@sombra": 40, "@calcas": 62}.get(m.tex, 80)))
            if m.emi: d["emissiveTexture"] = dict(index=s.textura(m.tex, im)); d["emissiveFactor"] = [m.emi]*3
        elif m.tex:
            t = texturas.obtener(m.tex); px = s.px if m.tex not in ("hojas", "malla") else (256 if s.movil else 384)
            if m.tex in CHICAS: px = px//2
            s.ext.add("KHR_texture_transform"); p["baseColorTexture"] = dict(index=s.textura(m.tex + "_color", t["c"].resize((px, px), Image.LANCZOS) if px != 512 else t["c"], 84 if not s.movil else 74))
            if m.tex.startswith("neutro") and m.color != (1, 1, 1): k = 1/np.mean(t["medio"])
            if t["r"] is not None:
                r = np.asarray(t["r"], float)/255; med = r.mean(); rug = m.rug or med
                if not s.movil:
                    q = 256; r8 = Image.fromarray(np.clip(r*.7/med*255, 0, 255).astype(np.uint8)).resize((q, q), Image.LANCZOS); un = Image.new("L", (q, q), 255)
                    p["metallicRoughnessTexture"] = dict(index=s.textura(m.tex + "_brillo", Image.merge("RGB", (un, r8, un)), 60)); rug = min(1, rug/.7)
                    nz = 512 if m.tex in ("paneles", "ladrillo", "adoquin", "block_rojo", "lamina", "loseta", "azulejo") else 128 if m.tex in CHICAS else 256
                    d["normalTexture"] = dict(index=s.textura(m.tex + "_relieve", t["n"].resize((nz, nz), Image.LANCZOS), 68))
            if m.emi or m.brillo: d["emissiveTexture"] = dict(index=s.textura(m.tex + "_color", None)); d["emissiveFactor"] = [m.emi or m.brillo]*3
        elif m.emi: d["emissiveFactor"] = [min(1, float(x)*m.emi) for x in c]
        p["roughnessFactor"] = float(min(1, rug)); p["baseColorFactor"] = [0.0 if m.emi and m.tex and not m.tex.startswith("@") else float(min(1, x*k)) for x in c] + [1.0 if m.alfa == .99 else float(m.alfa)]
        if m.mascara: d["alphaMode"] = "MASK"; d["alphaCutoff"] = .45
        elif m.alfa < 1: d["alphaMode"] = "BLEND"
        if m.doble: d["doubleSided"] = True
        s.j["materials"].append(d)
        if m.tex and not m.tex.startswith("@"): [tt(x) for x in (p.get("baseColorTexture"), p.get("metallicRoughnessTexture"), d.get("normalTexture"), d.get("emissiveTexture")) if x]
        s.mat[n] = len(s.j["materials"]) - 1; return s.mat[n]
    def prim(s, mat, A):
        V, Nn, UV, C, F = A; m = MATS[mat]; at = dict(POSITION=s.acc(yup(V), "VEC3", target=34962, mm=True), NORMAL=s.acc(yup(Nn), "VEC3", target=34962))
        if m.tex:
            u = np.stack([UV[:, 0], 1 - UV[:, 1]], 1)
            if not m.tex.startswith("@"):              # 16 bits: la textura se repite, así que cada malla se recorre a enteros y se guarda /RANGO
                u = u - np.floor(u.min(0)); u = u/RANGO
                if u.max() > 1: u = np.mod(u, 1)       # (solo pasaría en pisos enormes)
            at["TEXCOORD_0"] = s.acc(np.clip(u, 0, 1)*65535 + .5, "VEC2", 5123, 34962, norma=True)
        if not (m.emi or mat == "sombra"): at["COLOR_0"] = s.acc(np.c_[np.clip(C, 0, 1), np.ones(len(C))]*65535 + .5, "VEC4", 5123, 34962, norma=True)
        return dict(attributes=at, indices=s.acc(F.ravel(), "SCALAR", 5125 if len(V) > 65535 else 5123, 34963), material=s.material(mat))
    def malla(s, nombre, ps): s.j["meshes"].append(dict(name=nombre, primitives=ps)); return len(s.j["meshes"]) - 1
    def nodo(s, d, raiz=True):
        s.j["nodes"].append(d); i = len(s.j["nodes"]) - 1
        if raiz: s.j["scenes"][0]["nodes"].append(i)
        return i
    def escribir(s, ruta):
        s.j["extensionsUsed"] = sorted(s.ext); s.j["extensionsRequired"] = sorted(s.ext); s.j["buffers"] = [dict(byteLength=len(s.b))]
        for k in [k for k, v in s.j.items() if v == []]: del s.j[k]
        t = json.dumps(s.j, separators=(",", ":"), ensure_ascii=False).encode(); t += b" "*(-len(t) % 4); b = bytes(s.b) + b"\0"*(-len(s.b) % 4)
        open(ruta, "wb").write(struct.pack("<4sII", b"glTF", 2, 28 + len(t) + len(b)) + struct.pack("<I4s", len(t), b"JSON") + t + struct.pack("<I4s", len(b), b"BIN\0") + b)


FUSION = {}


def fusionar(D):
    """en la página, los materiales que comparten textura neutra se vuelven uno solo y su color va en los vértices:
    menos llamadas de dibujo y menos peso. Queda «grupo_plastico», «grupo_metal»…"""
    o = {}
    for (g, m), A in D.items():
        q = MATS[m]
        if q.tex and q.tex.startswith("neutro") and q.alfa == 1 and not q.emi:
            r = q.rug or .5; cl = "brillo" if r < .3 else "mate" if r > .75 else "satin"; n = f"{q.tex[7:]}_{cl}" if q.tex != "neutro_tela" else "tela"
            if n not in MATS: MATS[n] = base.Mat("ffffff", {"brillo": .2, "mate": .9, "satin": .45}[cl], q.metal, tex=q.tex)
            c = np.clip(texturas.a_lineal(q.color)/np.mean(texturas.obtener(q.tex)["medio"]), 0, 1); A = (A[0], A[1], A[2], A[3]*c, A[4]); m = n
        o.setdefault((g, m), []).append(A)
    return {k: juntar(v) if len(v) > 1 else v[0] for k, v in o.items()}


def agrupar(D):
    """en celular todo lo que no se esconde (techo, lámparas) va en un solo grupo: muchas menos llamadas de dibujo"""
    o = {}
    for (g, m), A in D.items(): o.setdefault((g if g.startswith(("techo", "lamparas")) else "escena", m), []).append(A)
    return {k: juntar(v) if len(v) > 1 else v[0] for k, v in o.items()}


def orden(gm):            # lo transparente al final; las sombras de piso antes que manchas
    m = MATS[gm[1]]; return (m.alfa < 1, gm[1] != "sombra", gm)


def web(E, prep, ruta, movil=False):
    fijas, piezas, sueltas, im = prep; fijas = fusionar(fijas); piezas = {k: (fusionar(D), cs) for k, (D, cs) in piezas.items()}; sueltas = {n: fusionar(D) for n, D in sueltas.items()}
    if movil or getattr(E, "junta", False): fijas, piezas = agrupar(fijas), {k: (agrupar(D), cs) for k, (D, cs) in piezas.items()}
    G = Glb(E, im, 256 if movil else 512, movil)
    for gm in sorted(fijas, key=orden): n = f"{gm[0]}_{gm[1]}"; G.nodo(dict(name=n, mesh=G.malla(n, [G.prim(gm[1], fijas[gm])])))
    for k, (D, cs) in piezas.items():
        G.ext.add("EXT_mesh_gpu_instancing"); g0 = max(D, key=lambda g: len(D[g][4]))[0]; por = {}
        for gm, A in D.items(): por.setdefault((gm[0], bool(MATS[gm[1]].emi)), []).append(G.prim(gm[1], A))
        t, r, e = [], [], []
        for M, _ in cs:
            R = CONV @ M[:3, :3] @ CONV.T; sc = np.linalg.norm(R, axis=0)
            if np.linalg.det(R) < 0: raise ValueError(f"copia en espejo: {k}")
            t.append(CONV @ M[:3, 3]); r.append(cuat(R/sc)); e.append(sc)
        for (g, emi), ps in por.items():
            n = f"{g}_{k.split('|')[0]}"; at = dict(TRANSLATION=G.acc(np.array(t), "VEC3"), ROTATION=G.acc(np.array(r), "VEC4"))
            if np.abs(np.array(e) - 1).max() > 1e-4: at["SCALE"] = G.acc(np.array(e), "VEC3")
            if not emi: at["_COLOR_0"] = G.acc(np.array([c for _, c in cs]), "VEC3")
            G.nodo(dict(name=n, mesh=G.malla(n, ps), extensions=dict(EXT_mesh_gpu_instancing=dict(attributes=at))))
    an = []
    for n, e, org, anim in E.sueltos:
        hijos = [G.nodo(dict(name=f"{n}_{g}_{m}", mesh=G.malla(f"{n}_{g}_{m}", [G.prim(m, A)])), False) for (g, m), A in sorted(sueltas[n].items(), key=lambda x: orden(x[0]))]
        i = G.nodo(dict(name=n, translation=(CONV @ np.array(org, float)).tolist(), children=hijos))
        for nombre, tipo, claves in anim:
            T_ = np.array([c[0] for c in claves], float); 
            if tipo == "rot": v = np.array([cuat(CONV @ base.giro(*[math.degrees(q) for q in x])[:3, :3] @ CONV.T) for _, x in claves])
            else: v = np.array([CONV @ np.array(x, float) for _, x in claves])
            if tipo == "rot":
                for q in range(1, len(v)):
                    if v[q] @ v[q - 1] < 0: v[q] *= -1
            a = next((a for a in an if a["name"] == nombre), None)
            if not a: a = dict(name=nombre, samplers=[], channels=[]); an.append(a)
            a["samplers"].append(dict(input=G.acc(T_, "SCALAR", mm=True), output=G.acc(v, "VEC4" if tipo == "rot" else "VEC3"), interpolation="LINEAR"))
            a["channels"].append(dict(sampler=len(a["samplers"]) - 1, target=dict(node=i, path="rotation" if tipo == "rot" else "translation")))
    if an: G.j["animations"] = an
    G.escribir(ruta)


# ------------------------------------------------------------------ FBX para Roblox
LIMITE = 18000


def partir(A, lim=LIMITE):
    V, Nn, UV, C, F = A
    if len(F) <= lim: return [A]
    c = V[F].mean(1); ej = int(np.ptp(c, axis=0).argmax()); q = np.argsort(c[:, ej], kind="stable"); m = len(F)//2; o = []
    for t in (q[:m], q[m:]):
        f = F[t]; u, inv = np.unique(f, return_inverse=True); o += partir((V[u], Nn[u], UV[u], C[u], inv.reshape(-1, 3)), lim)
    return o


def fbx(E, prep, ruta, carpeta_tex):
    import bpy, luz
    fijas, piezas, sueltas, im = prep; T_ = {gm: [A] for gm, A in fijas.items() if gm[1] != "exterior"}       # en el juego por las ventanas se ve el mapa de verdad
    for k, (D, cs) in piezas.items():
        for i, (M, t) in enumerate(cs):
            for gm, A in D.items():
                q = t
                if gm[1] == "pintura_auto": c = E.marcas[k][i]; gm = (gm[0], c); q = np.clip(np.asarray(t)/np.maximum(texturas.a_lineal(MATS[c].color), 1e-3), 0, 1)
                T_.setdefault(gm, []).append(transformar(A, M, None if MATS[gm[1]].emi else q))
    org = {n: o for n, _, o, _ in E.sueltos}; piez = [(f"{g}_{m}", m, juntar(L), (0, 0, 0)) for (g, m), L in T_.items()]
    for n, D in sueltas.items(): piez += [(f"{n}_{g}_{m}", m, A, org[n]) for (g, m), A in D.items()]
    bpy.ops.wm.read_factory_settings(use_empty=True); os.makedirs(carpeta_tex, exist_ok=True); cache = {}
    def tex(clave, img):
        png = img.mode == "RGBA"; r = f"{carpeta_tex}/{clave.strip('@')}.{'png' if png else 'jpg'}"
        if clave.startswith("@"): r = f"{carpeta_tex}/{E.nombre}_{clave.strip('@')}.{'png' if png else 'jpg'}"
        if not os.path.exists(r) or clave.startswith("@"): img.save(r) if png else img.convert("RGB").save(r, quality=86)
        return bpy.data.images.load(r, check_existing=True)
    def mat(n):
        if n in cache: return cache[n]
        m = MATS[n]; b = bpy.data.materials.new(n); b.use_nodes = True; nt = b.node_tree; p = nt.nodes["Principled BSDF"]; c = texturas.a_lineal(m.color)
        p.inputs["Base Color"].default_value = (*c, 1); p.inputs["Roughness"].default_value = m.rug or .7; p.inputs["Metallic"].default_value = m.metal; p.inputs["Alpha"].default_value = 1 if m.alfa == .99 else m.alfa
        if m.tex:
            if m.tex.startswith("@"): i = tex(m.tex, im[m.tex])
            else:
                t = texturas.obtener(m.tex); img = t["c"]; cl = m.tex
                if m.tex.startswith("neutro") or m.color != (1, 1, 1):      # en Roblox el color va en la textura
                    a = np.asarray(img.convert("RGB"), float)/255; f = np.array(m.color)/(np.mean(a) if m.tex.startswith("neutro") else 1); img = Image.fromarray((np.clip(a*f, 0, 1)*255).astype(np.uint8)); cl = n
                i = tex(cl, img if img.mode == "RGBA" else img.resize((512, 512)))
                if t["n"] is not None and not m.tex.startswith("neutro"):
                    q = nt.nodes.new("ShaderNodeTexImage"); q.image = tex(m.tex + "_relieve", t["n"]); q.image.colorspace_settings.name = "Non-Color"; nm = nt.nodes.new("ShaderNodeNormalMap"); nt.links.new(q.outputs[0], nm.inputs["Color"]); nt.links.new(nm.outputs[0], p.inputs["Normal"])
            q = nt.nodes.new("ShaderNodeTexImage"); q.image = i; nt.links.new(q.outputs[0], p.inputs["Base Color"])
            if i.filepath.endswith("png"): nt.links.new(q.outputs[1], p.inputs["Alpha"])
        cache[n] = b; return b
    mayor = 0; cuenta = 0
    for n, m, A, o in piez:
        ps = partir(A)
        for i, (V, Nn, UV, C, F) in enumerate(ps):
            me = luz._malla(bpy, n, V, F, [mat(m)]); u = me.uv_layers.new(name="UVMap"); u.data.foreach_set("uv", UV[F.ravel()].astype(np.float32).ravel())
            c = me.color_attributes.new("luz", "BYTE_COLOR", "CORNER"); K = np.c_[.35 + .65*np.clip(C, 0, 1), np.ones(len(C))]; c.data.foreach_set("color", K[F.ravel()].astype(np.float32).ravel())
            me.polygons.foreach_set("use_smooth", np.ones(len(F), bool)); me.normals_split_custom_set_from_vertices(Nn.tolist())
            ob = bpy.data.objects.new(n if len(ps) == 1 else f"{n}_{i + 1}", me); ob.location = o; bpy.context.scene.collection.objects.link(ob); mayor = max(mayor, len(F)); cuenta += 1
    bpy.ops.export_scene.fbx(filepath=ruta, use_selection=False, object_types={"MESH"}, bake_anim=False, apply_scale_options="FBX_SCALE_ALL", axis_forward="-Z", axis_up="Y", path_mode="COPY", embed_textures=True, mesh_smooth_type="OFF", colors_type="SRGB")
    return cuenta, mayor
