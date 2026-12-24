"""Foto como la ve el visor de la página: python foto.py entrada.glb salida.png [ocultar,|-] [alto] [ancho_px] [alto_px] [zoom] [az]
Mismo encuadre (fov 35), luces sin sombra (el visor las apaga en escenarios grandes) y tono ACES del visor."""
import sys, math, bpy, numpy as np, os
from mathutils import Vector
a = sys.argv[1:]
src, dst = a[0], a[1]
ocultar = tuple(p for p in (a[2] if len(a) > 2 else "-").split(",") if p and p != "-")
alto = float(a[3]) if len(a) > 3 else 0.42
W, H = (int(a[4]), int(a[5])) if len(a) > 5 else (900, 680)
zoom = float(a[6]) if len(a) > 6 else 0.75
transp = os.environ.get("TRANSP"); spp = int(os.environ.get("SPP", 10))
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=src)
# colores de luz horneada, tono de cada copia y transparencia de las sombras como las pinta el visor
for m in bpy.data.materials:
    if not m.node_tree: continue
    nt = m.node_tree; p = next((n for n in nt.nodes if n.type == "BSDF_PRINCIPLED"), None)
    if not p: continue
    usa = [o for o in bpy.data.objects if o.type == "MESH" and m.name in o.data.materials]
    if usa and usa[0].data.color_attributes:
        def por(a, b):
            x = nt.nodes.new("ShaderNodeMix"); x.data_type = "RGBA"; x.blend_type = "MULTIPLY"; x.inputs[0].default_value = 1; nt.links.new(a, x.inputs[6]); nt.links.new(b, x.inputs[7]); return x.outputs[2]
        i = p.inputs["Base Color"]
        if i.is_linked: f = i.links[0].from_socket
        else: k = nt.nodes.new("ShaderNodeRGB"); k.outputs[0].default_value = i.default_value; f = k.outputs[0]
        if not any(n.type in ("VERTEX_COLOR", "ATTRIBUTE") for n in nt.nodes): c = nt.nodes.new("ShaderNodeVertexColor"); c.layer_name = usa[0].data.color_attributes[0].name; f = por(f, c.outputs[0])
        oi = nt.nodes.new("ShaderNodeObjectInfo"); nt.links.new(por(f, oi.outputs["Color"]), i)
    if m.name.startswith("sombra") and p.inputs["Alpha"].is_linked:
        a = p.inputs["Alpha"].links[0].from_socket; u = nt.nodes.new("ShaderNodeMath"); u.operation = "SUBTRACT"; u.inputs[0].default_value = 1; nt.links.new(a, u.inputs[1]); w_ = nt.nodes.new("ShaderNodeMath"); w_.operation = "POWER"; nt.links.new(u.outputs[0], w_.inputs[0]); w_.inputs[1].default_value = 2.2; z = nt.nodes.new("ShaderNodeMath"); z.operation = "SUBTRACT"; z.inputs[0].default_value = 1; nt.links.new(w_.outputs[0], z.inputs[1]); nt.links.new(z.outputs[0], p.inputs["Alpha"])
import json as _j, struct as _s
_f = open(src, "rb"); _f.seek(12); _n, _ = _s.unpack("<II", _f.read(8)); DOBLE = {m.get("name") for m in _j.loads(_f.read(_n)).get("materials", []) if m.get("doubleSided")}
for m in bpy.data.materials:                      # el visor no pinta las caras de atrás
    if not m.node_tree or m.name in DOBLE: continue
    nt = m.node_tree; o = next((n for n in nt.nodes if n.type == "OUTPUT_MATERIAL"), None)
    if not o or not o.inputs[0].is_linked: continue
    g = nt.nodes.new("ShaderNodeNewGeometry"); t = nt.nodes.new("ShaderNodeBsdfTransparent"); x = nt.nodes.new("ShaderNodeMixShader"); f = o.inputs[0].links[0].from_socket; nt.links.new(g.outputs["Backfacing"], x.inputs[0]); nt.links.new(f, x.inputs[1]); nt.links.new(t.outputs[0], x.inputs[2]); nt.links.new(x.outputs[0], o.inputs[0])
for o in bpy.data.objects:
    if "tinte" in o: o.color = (*o["tinte"], 1)
S = bpy.context.scene; S.frame_set(int(os.environ.get("CUADRO", 1)))
def oculto(o):
    while o:
        if ocultar and (o.name.startswith(ocultar) or (o.data and getattr(o.data, "name", "").startswith(ocultar))): return True
        o = o.parent
    return False
mn = Vector((1e9,)*3); mx = Vector((-1e9,)*3)
for o in list(S.objects):
    if o.type != "MESH": continue
    if oculto(o): o.hide_render = True; continue
    for c in o.bound_box:
        p = o.matrix_world @ Vector(c); mn = Vector(map(min, mn, p)); mx = Vector(map(max, mx, p))
c = (mn + mx)/2; t = mx - mn
d = max(t.x, t.z*0.9, t.y)*1.35*zoom
if os.environ.get("OJO"):      # OJO="x,y,z,tx,ty,tz" en metros de Blender
    v = [float(q) for q in os.environ["OJO"].split(",")]; pos, mira = Vector(v[:3]), Vector(v[3:])
else: pos, mira = c + Vector((d*0.75, -d*0.8, d*alto)), c
cam = bpy.data.cameras.new("c"); co = bpy.data.objects.new("c", cam); S.collection.objects.link(co)
co.location = pos; co.rotation_euler = (mira - pos).to_track_quat("-Z", "Y").to_euler()
cam.sensor_fit = "VERTICAL"; cam.angle = math.radians(float(os.environ.get("FOV", 35))); cam.clip_end = 2000; S.camera = co
def sol(dir_, e, col=(1, 1, 1)):
    l = bpy.data.lights.new("s", "SUN"); l.energy = e; l.color = col; l.use_shadow = False
    o = bpy.data.objects.new("s", l); S.collection.objects.link(o)
    o.rotation_euler = Vector(dir_).to_track_quat("Z", "Y").to_euler()
SOL = float(os.environ.get("SOL", 2.0)); CONTRA = float(os.environ.get("CONTRA", 1.1))
sol((6, -5, 12), SOL); sol((-6, 5, 4), CONTRA, (.79, .83, .87))
for v, e in (((0, 0, 1), 1.1), ((1, 0, .2), .45), ((-1, 0, .2), .45), ((0, 1, .2), .45), ((0, -1, .2), .45), ((0, 0, -1), .35)): sol(v, e*1.5)
w = bpy.data.worlds.new("w"); S.world = w; w.use_nodes = True
bg = w.node_tree.nodes["Background"]; bg.inputs[0].default_value = (.6, .62, .65, 1); bg.inputs[1].default_value = .8
for k in ("diffuse", "camera", "transmission", "scatter"):
    try: setattr(w.cycles_visibility, k, k == "transmission")
    except Exception: pass
S.render.film_transparent = True
S.render.engine = "CYCLES"; y = S.cycles; y.samples = spp; y.device = "CPU"; y.use_denoising = not os.environ.get("GRANO"); y.max_bounces = 2; y.diffuse_bounces = 0; y.transparent_max_bounces = 40
S.render.threads_mode = "FIXED"; S.render.threads = int(os.environ.get("HILOS", 4))
S.render.resolution_x, S.render.resolution_y = W, H; S.render.resolution_percentage = 100
S.render.image_settings.file_format = "OPEN_EXR"; S.render.image_settings.color_depth = "16"; S.render.image_settings.color_mode = "RGBA"
S.view_settings.view_transform = "Raw" if False else S.view_settings.view_transform
S.render.filepath = dst + ".exr"; bpy.ops.render.render(write_still=True)
im = bpy.data.images.load(dst + ".exr"); px = np.array(im.pixels[:], dtype=np.float32).reshape(H, W, 4)[::-1]; os.remove(dst + ".exr")
al = np.clip(px[..., 3:], 0, 1); rgb = px[..., :3]/np.maximum(al, 1e-4)
A = np.array([[.59719, .35458, .04823], [.076, .90834, .01566], [.0284, .13383, .83777]]); B = np.array([[1.60475, -.53108, -.07367], [-.10208, 1.10813, -.00605], [-.00327, -.07276, 1.07602]])
v = (rgb/0.6) @ A.T; v = (v*(v + .0245786) - .000090537)/(v*(.983729*v + .4329510) + .238081); v = np.clip(v @ B.T, 0, 1)
s = np.where(v <= .0031308, v*12.92, 1.055*np.power(np.maximum(v, 1e-6), 1/2.4) - .055)
from PIL import Image
if transp: Image.fromarray((np.concatenate([s, al], -1)*255 + .5).astype(np.uint8)).save(dst)
else:
    f = np.array([.075, .085, .1]); Image.fromarray(((s*al + f*(1 - al))*255 + .5).astype(np.uint8)).save(dst)
