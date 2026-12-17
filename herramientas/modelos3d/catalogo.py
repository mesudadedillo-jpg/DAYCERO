"""Actualiza datos/modelos3d.js con lo que salió del generador (velocidades y nombres de animaciones)."""
import json, sys
RUTA = "/home/claude/daycero/datos/modelos3d.js"
res = json.load(open("/home/claude/out/resumen.json"))
txt = open(RUTA).read()
cab = txt[:txt.index("[")]
datos = json.loads(txt[txt.index("["):txt.rindex("]") + 1])
NOMBRES = {
 "josh_1": ("Golpe con el tubo", "Revés", "Tocar el auricular"), "josh_2": ("Tubo y guillotina", "Tajo de revés", "Tocar el auricular"),
 "josh_3": ("Tubo y guillotina", "Tajo de revés", "Tocar el auricular"),
 "vale_1": ("Patada frontal", "Patada lateral", None), "vale_2": ("Disparar la ballesta", "Patada lateral", None),
 "elena_1": ("Chorro de extintor", "Golpe con el extintor", None), "elena_2": ("Chorro de extintor", "Golpe con el extintor", None),
 "elena_3": ("Machete", "Revés", None),
 "mateo_1": ("Jab, recto y gancho", "Embestida con el hombro", None), "mateo_2": ("Jab, recto y gancho", "Embestida con el hombro", None),
 "mateo_3": ("Barreta", "Embestida con el hombro", None),
 "sofia_1": ("Golpe con el botiquín", "Revés", "Mirar el reloj"), "sofia_2": ("Jeringa", "Golpe con el botiquín", "Mirar el reloj"),
 "ivan_1": ("Empujón", "Embestida", None), "ivan_2": ("Hachazo", "Revés con el hacha", None),
 "fernanda_1": ("Picar", "Empujón", None), "fernanda_2": ("Picar con el cuchillo", "Empujón", None),
 "zet": ("Trapeador", "Empujón", None), "estudiante": ("Golpe con el tubo", "Revés", None),
 "saul_1": ("Empujón", "Embestida", None), "saul_2": ("Zarpazo", "Mordida", None),
 "camila_1": ("Empujón", "Manotazo", None), "camila_2": ("Zarpazo", "Mordida", None),
 "ortega_1": ("Empujón", "Manotazo", None), "ortega_2": ("Zarpazo", "Mordida", None),
 "comun": ("Zarpazo", "Mordida", None), "corredor": ("Embestida", "Zarpazo", None), "bata": ("Desgarrar", "Embestida", None),
 "guardia": ("Zarpazo", "Mordida", None), "eco": ("Grito", "Mordida", "Llamar «¡ayuda!»"), "caminante": ("Soltar humo amarillo", "Mordida", "Nube amarilla"),
 "gancho": ("Lanzar la lengua", "Zarpazo", "Sacar la lengua"), "crisol": ("Escupir ácido", "Embestida", None), "alfa": ("Ordenar", "Contar hasta cinco", "Señalar"),
}
REPOSO = {"josh_1": "Reposo (BARK le habla)", "mateo_1": "Brazos cruzados", "mateo_2": "Brazos cruzados", "mateo_3": "Reposo con la barreta",
          "sofia_1": "Reposo (mira el reloj)", "sofia_2": "Reposo (mira el reloj)", "camila_1": "Al teléfono", "bata": "Golpear la puerta",
          "alfa": "Contar con los dedos", "ivan_1": "Muñecas amarradas"}
n = 0
for m in datos:
    if m["id"] not in res: continue
    r = res[m["id"]]
    a1, a2, esp = NOMBRES[m["id"]]
    nombres = {"reposo": REPOSO.get(m["id"], "Reposo"), "caminar": "Caminar" if m["id"] != "guardia" else "Caminar arrastrando la pierna",
               "correr": "Correr", "ataque": a1, "ataque_2": a2}
    if esp and "especial" in r["anims"]: nombres["especial"] = esp
    m["nombres"] = nombres
    m["velocidades"] = r["velocidades"]
    m["inicial"] = "caminar"
    n += 1
open(RUTA, "w").write(cab + json.dumps(datos, ensure_ascii=False, indent=0) + ";\n")
print("actualizados", n)
