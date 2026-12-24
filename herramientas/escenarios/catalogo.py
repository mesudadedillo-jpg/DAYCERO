"""Pasa al catálogo de la página (datos/modelos3d.js) el encuadre, los grupos que se esconden y los textos de los escenarios:
python catalogo.py [ruta de datos/modelos3d.js]. Solo toca las fichas del grupo «mapa»."""
import json, os, sys
import vistas
R = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../datos/modelos3d.js")
s = open(R).read(); a, b = s.index("["), s.rindex("]") + 1; d = json.loads(s[a:b]); n = 0
for m in d:
    if m.get("grupo") != "mapa" or m["id"] not in vistas.V: continue
    m.update(vistas.V[m["id"]]); m["ocultar"] = vistas.OCULTAR.get(m["id"], m["ocultar"]); m["texto"] = vistas.TEXTOS.get(m["id"], m["texto"]); n += 1
open(R, "w").write(s[:a] + json.dumps(d, ensure_ascii=False, indent=0) + s[b:]); print(n, "escenarios")
