"""python hacer.py cid [cid…]  -> modelo con texturas y animaciones en SALIDA_PJ/web/cid.glb (y .blend y FBX con --todo)"""
import sys, os, time, json, traceback; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
import elenco, persona, pintura, moderado      # moderado: con MODERADO=1 salen los de Roblox (13+)
pintura.Lienzo.muestras = int(os.environ.get("MUESTRAS", 4))      # rayos de sombra por punto (la imagen se suaviza después)
def uno(cid, todo=False):
    t = time.time(); q = elenco.ELENCO[cid](); q.ensamblar(); q.animar(); os.makedirs(persona.SALIDA + "/web", exist_ok=True); r = f"{persona.SALIDA}/web/{cid}.glb"; q.glb(r)
    json.dump(dict(velocidades=q.velocidades, anims=q.info, tri=sum(len(o.data.polygons) for o in q.obs)), open(f"{persona.SALIDA}/web/{cid}.json", "w"))
    print(f"OK {cid} {time.time() - t:.0f} s {os.path.getsize(r)/1e6:.1f} MB", q.info, flush=True); return q
if __name__ == "__main__":
    for c in [a for a in sys.argv[1:] if not a.startswith("--")]:
        try: uno(c, "--todo" in sys.argv)
        except Exception: print("FALLO", c); traceback.print_exc()
