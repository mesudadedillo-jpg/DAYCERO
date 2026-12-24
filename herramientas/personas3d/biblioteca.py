"""Biblioteca de peinados sueltos, para usarlos como base:  python biblioteca.py [Clase…]
   -> salida/peinados/peinados.blend   cada peinado en su colección, sobre un busto, marcado como recurso (Asset Browser)
      salida/peinados/glb/*.glb, fbx/*.fbx   nada más el cabello y su cuero cabelludo pintado
El origen de cada pieza es el centro del cráneo: en otra cabeza se pone ahí y se escala al tamaño de la cabeza."""
import json, os, sys, time, unicodedata
import numpy as np, bpy, cv2
from mathutils import Matrix
import mechones as ME, peinados as PN, persona as P, tela as T
from cabello import Craneo
from lienzo_pelo import LienzoPelo
from pintura import fbm, lin, srgb, rasteriza, rellena

SAL = os.path.join(P.SALIDA, "peinados"); TRI = 19900
HOMBRE = ["TaperOndas", "LadoMechon", "HighFade", "LowTaper", "SkinFadeRaya", "QuiffTexturizado", "FlecoLadeado", "LacioCorto", "Mullet", "Cortinas", "Militar", "Rizado", "TapaCara", "Herradura"]
MUJER = ["LargoOndulado", "LargoLacio", "BobOndulado", "MelenaOndulada", "MelenaLacia", "Semirrecogido", "BobFleco", "BobLado", "ColaLacia", "ColaChina"]

def limpio(s): return "".join(c for c in unicodedata.normalize("NFD", s) if not unicodedata.combining(c)).replace(" ", "_").lower()
def busto(Base):
    """cabeza, cuello y hombros sin cabello"""
    x = type("Busto", (Base,), dict(cid="busto", peinado=None, calvo=True))(); x.cuerpo(); x.cabeza(); r, c = x.K, x.ctx
    return dict(V=r["V"], F=T.tris([list(map(int, f)) for f in r["F"]]), c=np.asarray(r["centro_craneo"], float), k=r["k"], ez=float(r["ojos"]["l"][0][2]), oreja=r["mask"]["pabellon"], ojos=r["ojos"], B=c.B, BF=T.tris([list(map(int, f)) for f, q in zip(c.BF, x.cab4) if not q]))
def craneo(d, orejas):
    z = d["B"][d["BF"]][:, :, 2].mean(1); return Craneo(d["V"], d["F"], d["c"], d["k"], d["ez"], d["oreja"], [(d["B"], d["BF"][z > d["ez"] - .52])], con_orejas=orejas)

def material(nombre, tex, alfa=False, aspero=None):
    m = bpy.data.materials.new(nombre); m.use_nodes = True; nt = m.node_tree; b = nt.nodes["Principled BSDF"]
    def im(k, datos):
        n = nt.nodes.new("ShaderNodeTexImage"); n.image = bpy.data.images.load(f"{tex}_{k}.png"); n.image.name = f"{nombre}_{k}"; n.image.colorspace_settings.name = "Non-Color" if datos else "sRGB"; n.image.pack(); return n
    c = im("color", False); nt.links.new(c.outputs["Color"], b.inputs["Base Color"])
    if alfa: nt.links.new(c.outputs["Alpha"], b.inputs["Alpha"]); b.inputs["Roughness"].default_value = .8; m.surface_render_method = "BLENDED"; return m
    o = im("orm", True); s = nt.nodes.new("ShaderNodeSeparateColor"); nt.links.new(o.outputs["Color"], s.inputs["Color"]); nt.links.new(s.outputs["Green"], b.inputs["Roughness"]); nt.links.new(s.outputs["Blue"], b.inputs["Metallic"]); n = im("normal", True); q = nt.nodes.new("ShaderNodeNormalMap"); nt.links.new(n.outputs["Color"], q.inputs["Color"]); nt.links.new(q.outputs["Normal"], b.inputs["Normal"]); m.use_backface_culling = False; return m
def malla(nombre, V, F, uvc=None, mat=None, N=None):
    me = bpy.data.meshes.new(nombre); me.from_pydata(V.tolist(), [], F.tolist()); me.polygons.foreach_set("use_smooth", np.ones(len(F), bool))
    if uvc is not None: me.uv_layers.new(name="UV").data.foreach_set("uv", np.asarray(uvc, np.float32).ravel())
    if mat: me.materials.append(mat)
    me.update(); o = bpy.data.objects.new(nombre, me); return o

def cuero(d, cr, p, tex, N=512):
    """gorra pegada al cráneo con el degradado y la sombra del corte: color y transparencia"""
    V, F = d["V"], d["F"]; al = cr.al(V); f = (al[F].min(1) > -.075) & (d["oreja"][F].max(1) < .25); q = cr.loc(V); g = np.degrees(np.abs(cr.az(q))); f &= ~((g[F].max(1) < 62) & (al[F].max(1) < .035)); F = F[f]; u = np.unique(F); inv = np.zeros(len(V), int); inv[u] = np.arange(len(u)); X = V[u] + T.normales(V, d["F"])[u]*.0006; F = inv[F]; q = (V[u] - (cr.c + [0, .010, .0]))/cr.k
    r = np.arccos(np.clip(q[:, 2]/np.linalg.norm(q, axis=1), -1, 1)); an = np.arctan2(q[:, 0], -q[:, 1]); r = r/r.max()*.485; UV = np.stack([.5 + r*np.sin(an), .5 + r*np.cos(an)], 1); idx, a, b = rasteriza(UV[F].reshape(-1, 2)*N - .5, np.arange(len(F)*3).reshape(-1, 3), N, N); hay = idx >= 0; w = np.stack([1 - a - b, a, b], -1)[hay]; Q = (V[u][F[idx[hay]]]*w[..., None]).sum(1); ru = fbm(Q.astype(np.float32), .0011, 2, 5); qq = cr.loc(Q); az, alz = cr.az(qq), cr.al(Q); s = p.cuero(az, alz, (ru - .5)*.5, qq); A = (1 - (1 - np.clip(s + (ru - .5)*.5*s*(1 - s)*2.2, 0, 1))**2.2)*p.sombra
    if p.raya: A = np.where(p.rasura(qq, az, alz) > .5, 0, A)
    I = np.zeros((N, N, 4), np.float32); I[..., :3] = np.clip(np.asarray(p.color)*.42, 0, 1); I[hay, 3] = A; I[..., 3] = rellena(I[..., 3], hay, 3); cv2.imwrite(f"{tex}_color.png", (np.clip(I[::-1][..., [2, 1, 0, 3]], 0, 1)*255 + .5).astype(np.uint8)); return X, F, UV[F]

def uno(clase, d, N=1024):
    t = time.time(); p = getattr(PN, clase)(); cr = craneo(d, p.orejas); a = ME.arma(p, cr); V, F = a["V"], a["F"]; q = dict(n="cabello", V=V, F=F, P0=V, N=T.normales(V, F), mat="cabello", plano=False); tex = os.path.join(SAL, "texturas", limpio(p.nombre)); L = LienzoPelo(q, a, N, casco=p.detalle_casco); L.muestras = 4; L.tapan = [(cr.V, cr.F)]; L.sombras(dist=(.030, .007), N=768); L.pinta({"cabello": ME.Pintor(a, p, cr)}); L.guarda(tex); n = p.nombre
    pelo = malla(n, V - cr.c, F, q["uvc"], material(n, tex))
    if len(F) > TRI: m = pelo.modifiers.new("aligera", "DECIMATE"); m.ratio = TRI/len(F)*.995; m.use_collapse_triangulate = True
    X, G, U = cuero(d, cr, p, tex + "_piel"); piel = malla(n + " - piel", X - cr.c, G, U, material(n + " - piel", tex + "_piel", alfa=True)); print("LISTO", n, len(F), "tri", round(time.time() - t, 1), "s", flush=True); return pelo, piel, n

def main(cl):
    os.makedirs(os.path.join(SAL, "texturas"), exist_ok=True); [os.makedirs(os.path.join(SAL, k), exist_ok=True) for k in ("glb", "fbx")]; bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; B = {}; ficha = []
    gris = bpy.data.materials.new("busto"); gris.use_nodes = True; gris.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (*lin((.80, .79, .78)), 1); gris.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = .75
    for sexo, Base in (("hombre", P.Hombre), ("mujer", P.Mujer)):
        d = busto(Base); z = d["B"][d["BF"]][:, :, 2].mean(1); f = d["BF"][z > d["ez"] - (.36 if sexo == "hombre" else .262)]; K = [(d["V"], d["F"]), (d["B"], f)]
        for l in "lr":
            c, r = d["ojos"][l]; th, ph = np.meshgrid(np.linspace(0, np.pi, 13), np.linspace(0, 2*np.pi, 21), indexing="ij"); S = np.stack([np.sin(th)*np.cos(ph), np.sin(th)*np.sin(ph), np.cos(th)], -1).reshape(-1, 3); i = (np.arange(12)[:, None]*21 + np.arange(20)[None]).ravel(); K.append((c + S*r*1.02, np.vstack([np.stack([i, i + 21, i + 22], 1), np.stack([i, i + 22, i + 1], 1)])))
        V = np.vstack([a for a, _ in K]); o = np.cumsum([0] + [len(a) for a, _ in K]); F = np.vstack([b + j for (_, b), j in zip(K, o)]); u = np.unique(F); inv = np.zeros(len(V), int); inv[u] = np.arange(len(u)); m = malla(f"busto {sexo}", V[u] - d["c"], inv[F], None, gris); B[sexo] = (d, m.data)
    L = [(c, "hombre") for c in HOMBRE if c in cl] + [(c, "mujer") for c in MUJER if c in cl]; grupos = {}
    for s in ("hombre", "mujer"): grupos[s] = bpy.data.collections.new(f"Peinados de {s}"); sc.collection.children.link(grupos[s])
    cuenta = dict(hombre=0, mujer=0)
    for c, s in L:
        d, mb = B[s]; pelo, piel, n = uno(c, d); i = cuenta[s]; cuenta[s] += 1; co = bpy.data.collections.new(n); grupos[s].children.link(co); b = bpy.data.objects.new(f"{n} - busto", mb); sitio = Matrix.Translation((i % 5*.62, (i//5)*.62 + (0 if s == "hombre" else 2.1), 0))
        for o in (pelo, piel, b): co.objects.link(o); o.matrix_world = sitio
        b.hide_select = True; pelo["clase"] = c; bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get(); tri = len(pelo.evaluated_get(dg).data.loop_triangles) or len(pelo.evaluated_get(dg).data.polygons); ficha.append(dict(nombre=n, clase=c, de=s, triangulos=tri, archivo=limpio(n)))
        for o in (pelo, piel): o.matrix_world = Matrix()
        bpy.ops.object.select_all(action="DESELECT"); pelo.select_set(True); piel.select_set(True); bpy.context.view_layer.objects.active = pelo
        bpy.ops.export_scene.gltf(filepath=os.path.join(SAL, "glb", limpio(n) + ".glb"), use_selection=True, export_apply=True, export_animations=False, export_image_format="AUTO")
        bpy.ops.export_scene.fbx(filepath=os.path.join(SAL, "fbx", limpio(n) + ".fbx"), use_selection=True, use_mesh_modifiers=True, apply_scale_options="FBX_SCALE_UNITS", path_mode="COPY", embed_textures=True, bake_anim=False, axis_forward="-Z", axis_up="Y")
        for o in (pelo, piel): o.matrix_world = sitio
        pelo.asset_mark(); pelo.asset_data.description = f"{n} (clase {c} de peinados.py)"; pelo.asset_data.tags.new(s)
    json.dump(ficha, open(os.path.join(SAL, "peinados.json"), "w"), ensure_ascii=False, indent=1); bpy.ops.wm.save_as_mainfile(filepath=os.path.join(SAL, "peinados.blend"), compress=True); print("OK", len(ficha), "peinados")
if __name__ == "__main__": main(sys.argv[1:] or HOMBRE + MUJER)
