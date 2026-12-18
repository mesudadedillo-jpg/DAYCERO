"""Prueba de animaciones con ropa y pelo: construye, anima y graba videos cortos.
uso: python prueba_anim.py cid [anims...]   (cid: josh_3, vale_2, sofia_2, mf, mm)"""
import sys, os, math, time, subprocess; sys.path.insert(0, "/home/claude/gen"); sys.path.insert(0, "/home/claude/pruebas")
import bpy, numpy as np
import construir_todo as ct, elenco, humano, fx
from personaje import construir
from render import preparar_render, luz
from mathutils import Vector
cid = sys.argv[1]; pedir = sys.argv[2:]
OUT = os.environ.get("ANIM_DIR", "/tmp/anim") + f"/{cid}"; os.makedirs(OUT, exist_ok=True)
ct.OUT = OUT
for d in ("web", "roblox", "tex", "prev"): os.makedirs(f"{OUT}/{d}", exist_ok=True)
if cid in ("mf", "mm"):
    P = {"mf": {"fem": 1, "g": 0.92, "an": 0.96, "s": 0.95, "sin_rasgos": 1, "cab_ancho": 1.06, "cab_escala": 1.1},
         "mm": {"an": 1.0, "sin_rasgos": 1, "cab_ancho": 1.1, "cab_escala": 1.1}}[cid]
    M = elenco.mats("media", False)
    for k in list(M): M[k] = ("liso", (0.36, 0.375, 0.41), 0.55)
    def vestir(E, J, P):
        humano.cuerpo(E, J, P); elenco.manos(E, J, P, L="relajada", R="relajada")
        for l in ("L", "R"): humano.pie_descalzo(E, J, l, P.get("s", 1))
    A = {"reposo": ("reposo", None), "caminar": ("caminar",), "correr": ("correr",),
         "ataque": ("patada_frontal",) if cid == "mf" else ("punos",)}
    rec = elenco.Receta(cid, P, M, vestir, lambda J: [], {}, A)
else:
    rec = elenco.construir_elenco()[cid]
if pedir: rec.anims = {k: v for k, v in rec.anims.items() if k in pedir}
t0 = time.time()
efectos, rec._fx_huesos = fx.plan(rec)
r = construir(cid, rec, OUT)
info, E, rig = ct.animar(rec, r["arm"], r["accesorios"], efectos)
arm = r["arm"]
print("ANIMS", info, round(time.time() - t0), flush=True)
s = rec.P.get("s", 1)
W, H = 360, 480
preparar_render("/tmp/_a.png", W, H, int(os.environ.get("MUESTRAS", "6")))
luz("key", "AREA", (2.5, -3, 4), 700, tam=2); luz("fill", "AREA", (-3, -2, 2), 250, (0.8, 0.88, 1), tam=3); luz("rim", "AREA", (0, 3, 3), 400, tam=2)
cam = bpy.data.cameras.new("cam"); cam.lens = 50
co = bpy.data.objects.new("cam", cam); bpy.context.scene.collection.objects.link(co); bpy.context.scene.camera = co
VISTAS = [float(a) for a in os.environ.get("VISTAS", "25,95").split(",")]
paso = int(os.environ.get("PASO", "2"))
sc = bpy.context.scene
for nombre, n in info.items():
    act = bpy.data.actions[nombre]; arm.animation_data.action = act
    try: arm.animation_data.action_slot = act.slots[0]
    except Exception: pass
    d = f"{OUT}/fr_{nombre}"; os.makedirs(d, exist_ok=True)
    k = 0
    pp = paso * 2 if nombre in ("reposo", "especial") else paso
    for f in range(1, n + 1, pp):
        sc.frame_set(f)
        root = arm.matrix_world @ arm.pose.bones[0].head
        c = Vector((root.x, root.y, 0.9 * s))
        for vi, ang in enumerate(VISTAS):
            a = math.radians(ang); dist = 3.4 * s
            co.location = c + Vector((math.sin(a) * dist, -math.cos(a) * dist, 0.15 * dist))
            co.rotation_euler = (c - co.location).to_track_quat("-Z", "Y").to_euler()
            sc.render.filepath = f"{d}/v{vi}_{k:03d}.png"; bpy.ops.render.render(write_still=True)
        k += 1
    fps = max(4, round(30 / pp))
    ins = []
    for vi in range(len(VISTAS)): ins += ["-framerate", str(fps), "-i", f"{d}/v{vi}_%03d.png"]
    filt = "".join(f"[{i}:v]" for i in range(len(VISTAS))) + f"hstack=inputs={len(VISTAS)}[v]" if len(VISTAS) > 1 else "[0:v]null[v]"
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-stream_loop", "2"] + ins[:0] + ins + ["-filter_complex", filt, "-map", "[v]",
                    "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "23", f"{OUT}/{cid}_{nombre}.mp4"], check=False)
    print("VIDEO", nombre, k, "cuadros", round(time.time() - t0), flush=True)
bpy.ops.wm.save_as_mainfile(filepath=f"{OUT}/{cid}_anim.blend", compress=True)
print("FIN", cid, round(time.time() - t0), flush=True)
