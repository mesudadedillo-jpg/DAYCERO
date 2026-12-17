# prueba rápida de efectos sin hornear: solo_fx.py cid clip angulo [cuadros...]
import sys; sys.path.insert(0, "/home/claude/gen")
import personaje
personaje.hornear = lambda a, b, tam=1024: None
from personaje import construir
from elenco import construir_elenco
import construir_todo as ct, fx
from hoja import hoja
R = construir_elenco(); cid, clip = sys.argv[1], sys.argv[2]
ang = float(sys.argv[3]) if len(sys.argv) > 3 else 30
rec = R[cid]
efectos, rec._fx_huesos = fx.plan(rec)
r = construir(cid, rec, "/tmp")
info, E, rig = ct.animar(rec, r["arm"], r["accesorios"], efectos)
ct.mallas_fx(rig, r["arm"], efectos)
n = info[clip]
fr = [int(x) for x in sys.argv[4:]] or [1 + round(i*n/5) for i in range(5)]
hoja(r["arm"], clip, f"/home/claude/out/prev/t_{cid}_{clip}.png", fr, angulo=ang, tam=(420, 360), dist=float(__import__("os").environ.get("DIST", 5.0)), muestras=int(__import__("os").environ.get("MU", 6)), centro=(float(__import__("os").environ.get("CX", 0)), 0, float(__import__("os").environ.get("CZ", 0.9))))
print("CUADROS", n, fr)
