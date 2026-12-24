"""Agrega al catálogo del Taller (datos/modelos3d.js) los escenarios nuevos, las versiones humanas de los
infectados («Antes de la infección») y el nombre de la animación «despertar». Se puede correr varias veces."""
import json, os, sys
RAIZ = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
RUTA = os.path.join(RAIZ, "datos", "modelos3d.js")
FICHAS = os.environ.get("FICHAS", "/home/claude/out/escenarios/fichas.json")

texto = open(RUTA, encoding="utf-8").read()
datos = json.loads(texto[texto.index("["):texto.rindex("]") + 1])
por_id = {m["id"]: m for m in datos}

# ---- escenarios nuevos (grupo mapa) ----
fichas = json.load(open(FICHAS, encoding="utf-8"))
FICHAS_LUGARES = os.environ.get("FICHAS_LUGARES", "/home/claude/out/lugares/fichas_lugares.json")
if os.path.exists(FICHAS_LUGARES):
    fichas.update(json.load(open(FICHAS_LUGARES, encoding="utf-8")))     # los lugares nuevos (y talleres/estacionamiento nuevos)
MAPA = ["campus", "edificio", "fuente_asta", "vestibulo", "escaleras", "pasillo_labs", "laboratorio", "bano_tercero", "salon_407",
        "quinto_piso", "pasillo", "salon_503", "cuarto_zet", "cafeteria", "biblioteca", "gimnasio", "talleres", "estacionamiento"]
for nombre in [k for k in MAPA if k in fichas]:
    f = fichas[nombre]
    e = {"id": f["id"], "familia": f["id"], "grupo": "mapa", "nombre": f["nombre"], "version": "", "aparece": f["aparece"],
         "archivo": f"modelos/mapa/{f['id']}.glb", "inicial": f.get("inicial", ""), "zoom": 0.75, "alto": f["alto"],
         "ocultar": f["ocultar"], "velocidades": {}, "nombres": f.get("nombres", {}),
         "ficha": [["Tipo", "Pieza del mapa"], ["En Roblox", "Viene en el paquete de escenarios"]], "texto": f["texto"]}
    por_id[e["id"]] = e

# ---- antes de la infección ----
ANTES = {
    "comun": ("Diego", "Diego, antes", "Iba en el salón 503 de los sábados, con la credencial colgada del cordón y la mochila gris al hombro. Ortega le abrió la puerta cuando tocó. Creemos que fue de los primeros en llegar tarde ese día, y el primero en cambiar."),
    "corredor": ("Daniela", "Daniela, antes", "Entrenaba con Vale en las mañanas y siempre le ganaba en los cien metros. Ese sábado traía la trenza y el número de competidor prendido en el pecho para la inauguración de los Juegos Interuniversitarios."),
    "bata": ("La doctora Paredes", "La asesora de Sofía", "Investigadora del segundo piso y asesora de Sofía. Probaba con ratones un antiviral experimental en el 203. Bata limpia, chongo, guantes de nitrilo y lentes de seguridad: la que te mira como miran los profesores cuando llegas tarde."),
    "guardia": ("Don Ramiro", "Caseta uno", "El guardia de la caseta uno. Todos los sábados saludaba a Josh con la radio en la mano y le preguntaba si ya había arreglado el mundo con sus computadoras. Nunca firmaba la lista. Su taza de café se quedó en el mostrador."),
    "eco": ("Antes del Eco", "La voz de muchacho", "Nadie lo reconoció. Por la voz que repite, creemos que era un muchacho bajito, de mochila negra, de los que andaban por los talleres ese sábado. Lo que copia ahora quizá fue lo último que oyó."),
    "caminante": ("Antes del Caminante", "Uno más de mantenimiento", "Creemos que trabajaba en mantenimiento: camina lento, como quien cargó cosas pesadas toda la vida. No traía nada encima cuando BARK lo vio por primera vez, ni siquiera las bolsas de gas que le salieron después."),
    "gancho": ("Antes del Cazador", "El alto de la cafetería", "Alto y flaco ya desde antes, de brazos largos. Creemos que se escondió en el techo de la cafetería cuando empezó todo, y que de ahí ya no bajó."),
    "crisol": ("Antes del Crisol", "El de los talleres", "Creemos que era de los talleres: camisa de manga corta, panza de señor y las manos de quien arregla cosas. Se metió a la sombra a esconderse y fue ahí donde empezó a cambiar."),
    "alfa": ("Antes del Alfa", "El que contaba", "Veintitantos, más bajo y flaco que los demás, sudadera y lentes. Creemos que era de los que llevan la cuenta de todo: por eso todavía mueve los dedos uno por uno, como si contara, y por eso los demás lo siguen."),
}
for inf, (nombre, version, txt) in ANTES.items():
    i = por_id[inf]
    if not os.path.exists(os.path.join(RAIZ, "modelos", "personajes", f"{inf}_antes.glb")):
        por_id.pop(f"{inf}_antes", None)      # todavía no se genera: no se anuncia
        continue
    e = {"id": f"{inf}_antes", "familia": f"{inf}_antes", "grupo": "antes", "nombre": nombre, "version": version,
         "aparece": i["aparece"], "archivo": f"modelos/personajes/{inf}_antes.glb", "inicial": "reposo",
         "zoom": i.get("zoom", 1.55), "velocidades": {"caminar": 1.0, "correr": 3.3},
         "nombres": {"reposo": "Reposo", "caminar": "Caminar", "correr": "Correr", "contagio": "Contagio"},
         "ficha": [["Antes de ser", i["nombre"]], ["Fuente", "Reconstrucción de BARK"]], "texto": txt, "infectado": inf}
    if inf == "corredor": e["velocidades"] = {"caminar": 1.4, "correr": 4.2}
    por_id[e["id"]] = e
    i.setdefault("nombres", {})["despertar"] = "Despertar"

# conserva el orden: los existentes primero, luego los nuevos (antes junto a los infectados)
viejos = [m["id"] for m in datos if not m["id"].endswith("_antes")]
nuevos_antes = [f"{k}_antes" for k in ANTES if f"{k}_antes" in por_id]
viejos = [k for k in viejos if k in por_id]
en_mapa = [k for k in MAPA if k in por_id] + ["entrada_estadio"]
viejos = [k for k in viejos if k not in en_mapa]          # el mapa va al final, en el orden del recorrido
nuevos_mapa = [k for k in en_mapa if k in por_id]
orden = []
for mid in viejos:
    orden.append(mid)
    if mid == "alfa": orden += nuevos_antes
orden += [k for k in nuevos_antes if k not in orden] + nuevos_mapa
salida = "// Catálogo del Taller 3D (generado)\nwindow.DC_MODELOS3D = " + json.dumps([por_id[k] for k in orden], ensure_ascii=False, indent=0) + ";\n"
open(RUTA, "w", encoding="utf-8").write(salida)
print("modelos:", len(orden))
