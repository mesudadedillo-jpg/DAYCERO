"""Construye los escenarios: GLB para la página y FBX para Roblox (una malla por material).
uso: python construir_escenarios.py [ids...]      (Blender como módulo: pip install bpy)
Salida en /home/claude/out/escenarios/{web,roblox,prev}; ficha.json con lo que va al catálogo."""
import sys, os, json
sys.path.insert(0, os.path.dirname(__file__))
import bpy
import base
import escenarios as ES

OUT = os.environ.get("SALIDA", "/home/claude/out/escenarios")
for d in ("web", "roblox"): os.makedirs(f"{OUT}/{d}", exist_ok=True)

def uno(fn):
    base.limpiar()
    obs, ficha = fn()
    base.exportar_glb(f"{OUT}/web/{ficha['id']}.glb", obs)
    base.exportar_fbx(f"{OUT}/roblox/{ficha['id']}.fbx", obs)
    ficha["caras"] = base.contar_caras(obs)
    print("OK", ficha["id"], ficha["caras"], "caras", flush=True)
    return ficha

if __name__ == "__main__":
    ids = sys.argv[1:]
    fichas = {}
    ruta = f"{OUT}/fichas.json"
    if os.path.exists(ruta): fichas = json.load(open(ruta))
    for fn in ES.TODOS:
        if ids and fn.__name__ not in ids: continue
        fichas[fn.__name__] = uno(fn)
        json.dump(fichas, open(ruta, "w"), indent=1, ensure_ascii=False)
