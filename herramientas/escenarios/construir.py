"""Construye un escenario: python construir.py <id> [web] [movil] [fbx]   (SALIDA=carpeta, MUESTRAS=24, HILOS=2)
web/<id>.glb y movil/<id>.glb sin comprimir (luego comprimir.mjs) y roblox/<id>.fbx. web y fbx comparten la misma luz."""
import sys, os, time, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import base, luz, glb, catalogo_mapa as CM
OUT = os.environ.get("SALIDA", "/home/claude/out/v2")
def armar(id_, movil=False):
    E = base.Escenario(id_, movil); CM.LUGARES[id_]["fn"](E); return E
if __name__ == "__main__":
    id_ = sys.argv[1]; que = sys.argv[2:] or ["web"]; hecho = {}
    for d in ("web", "movil", "roblox", "texturas"): os.makedirs(f"{OUT}/{d}", exist_ok=True)
    for q in que:
        t = time.time(); m = q == "movil"
        if m not in hecho: E = armar(id_, m); t1 = time.time(); hecho[m] = (E, glb.preparar(E, luz.hornear(E))); print(id_, "luz", f"{time.time() - t1:.0f}s", flush=True)
        E, prep = hecho[m]; t2 = time.time(); extra = ""
        if q == "fbx": n, may = glb.fbx(E, prep, f"{OUT}/roblox/{id_}.fbx", f"{OUT}/texturas"); extra = f"{n} mallas, la mayor {may}"
        else: glb.web(E, prep, f"{OUT}/{q}/{id_}.glb", m)
        print(id_, q, E.triangulos(), "tris", f"escribir {time.time() - t2:.0f}s", extra, flush=True)
