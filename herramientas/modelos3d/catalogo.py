"""Actualiza datos/modelos3d.js con lo que salió del generador (velocidades y nombres de animaciones)."""
import json, sys
RUTA = "/home/claude/daycero/datos/modelos3d.js"
res = json.load(open("/home/claude/out/resumen.json"))
txt = open(RUTA).read()
cab = txt[:txt.index("[")]
datos = json.loads(txt[txt.index("["):txt.rindex("]") + 1])
NOMBRES = {
 "josh_1": ("Golpe con el tubo", "Revés", "Tocar el auricular"), "josh_2": ("Tajo de guillotina", "Empujón y remate", "Tocar el auricular"),
 "josh_3": ("Tajo de guillotina", "Empujón y remate", "Tocar el auricular"),
 "vale_1": ("Patada frontal", "Patada lateral", None), "vale_2": ("Disparar la ballesta", "Patada lateral", None),
 "elena_1": ("Chorro de extintor", "Golpe con el extintor", None), "elena_2": ("Chorro de extintor", "Golpe con el extintor", None),
 "elena_3": ("Tajo de machete", "Revés con el machete", None),
 "mateo_1": ("Jab, recto y gancho", "Embestida con el hombro", None), "mateo_2": ("Jab, recto y gancho", "Embestida con el hombro", None),
 "mateo_3": ("Barretazo a dos manos", "Embestida con el hombro", None),
 "sofia_1": ("Golpe con el botiquín", "Revés", "Mirar el reloj"), "sofia_2": ("Jeringa", "Golpe con el botiquín", "Mirar el reloj"),
 "ivan_1": ("Empujón", "Embestida", None), "ivan_2": ("Hachazo", "Revés con el hacha", None),
 "fernanda_1": ("Picar", "Empujón", None), "fernanda_2": ("Estocada con el cuchillo", "Empujón", None),
 "zet": ("Trapeador", "Empujón", None), "estudiante": ("Golpe con el tubo", "Revés", None),
 "saul_1": ("Empujón", "Embestida", None), "saul_2": ("Zarpazo", "Mordida", None),
 "camila_1": ("Empujón", "Manotazo", None), "camila_2": ("Zarpazo", "Mordida", None),
 "ortega_1": ("Empujón", "Manotazo", None), "ortega_2": ("Zarpazo", "Mordida", None),
 "comun": ("Zarpazo", "Mordida", None), "corredor": ("Embestida", "Zarpazo", None), "bata": ("Desgarrar", "Embestida", None),
 "guardia": ("Embestida con el hombro", "Mordida", None), "eco": ("Grito", "Mordida", "Llamar «¡ayuda!»"), "caminante": ("Soltar humo amarillo", "Mordida", "Nube amarilla"),
 "gancho": ("Lanzar la lengua", "Zarpazo", "Sacar la lengua"), "crisol": ("Escupir ácido", "Embestida", None), "alfa": ("Ordenar", "Contar hasta cinco", "Señalar"),
}
# habilidad que tendría cada uno en el videojuego, sacada de lo que hace en el libro
HABILIDAD = {
 "josh": "BARK le avisa por el auricular de dónde viene el siguiente infectado",
 "vale": "La más rápida del grupo; con la ballesta tira lápices a distancia",
 "elena": "Sus llaves maestras abren puertas cerradas; el extintor ciega a los infectados",
 "mateo": "El muro: aguanta golpes y tumba infectados con el hombro",
 "sofia": "Cura al grupo con el botiquín y anota la hora de todo",
 "ivan": "Callado: se acerca sin que lo oigan",
 "fernanda": "Ataca rápido con el cuchillo, aunque no sabe usarlo",
 "zet": "Conoce cada cuarto de limpieza; el trapeador mantiene lejos a los infectados",
 "comun": "Su mordida contagia", "corredor": "Rápido y contagioso: embiste a toda velocidad",
 "bata": "Rompe puertas a golpes", "guardia": "No se cae: sigue subiendo con los huesos rotos",
 "eco": "Copia voces para atraer a los humanos", "caminante": "Su nube amarilla contagia a quien la respira",
 "gancho": "Lanza la lengua desde el techo y arrastra a su presa", "crisol": "Escupe ácido desde la sombra",
 "alfa": "Manda a los demás y rompe las cámaras que lo miran",
}
REPOSO = {"josh_1": "Reposo (BARK le habla)", "mateo_1": "Brazos cruzados", "mateo_2": "Brazos cruzados", "mateo_3": "Reposo con la barreta",
          "sofia_1": "Reposo (mira el reloj)", "sofia_2": "Reposo (mira el reloj)", "camila_1": "Al teléfono", "bata": "Golpear la puerta",
          "alfa": "Contar con los dedos", "ivan_1": "Muñecas amarradas",
          "elena_1": "Tachar nombres de la lista", "elena_2": "Tachar nombres de la lista", "elena_3": "Tachar nombres de la lista"}
# edad y estatura del brief del diseñador 3D (decisiones del autor, 17 y 18 de diciembre de 2026)
BRIEF = {"josh": ("20 años", "1.78 m"), "vale": ("19 años", "1.72 m"), "elena": ("20 años", "1.68 m"), "mateo": ("21 años", "1.96 m"),
         "sofia": ("19 años", "1.66 m"), "ivan": ("19 años", "1.76 m"), "fernanda": ("18 años", "1.65 m"), "saul": ("20 años", "1.77 m"),
         "camila": ("19 años", "1.67 m"), "ortega": ("56 años", None), "alfa": ("Veintitantos", "Más bajo que su horda")}
n = 0
for m in datos:
    if m.get("familia") in BRIEF:
        edad, alto = BRIEF[m["familia"]]
        f = [x for x in m.get("ficha", []) if x[0] not in ("Edad", "Estatura")]
        extra = [["Edad", edad]] + ([["Estatura", alto]] if alto else [])
        m["ficha"] = f[:1] + extra + f[1:]
    if m["id"] == "vale_1" and "trenza" in m.get("texto", ""):
        m["texto"] = m["texto"].replace("la trenza larga", "la coleta larga")
for m in datos:
    if m["id"] not in res: continue
    r = res[m["id"]]
    a1, a2, esp = NOMBRES[m["id"]]
    nombres = {"reposo": REPOSO.get(m["id"], "Reposo"), "caminar": "Caminar" if m["id"] != "guardia" else "Caminar arrastrando la pierna, con el brazo roto",
               "correr": "Correr" if m["id"] != "guardia" else "Correr cojeando", "ataque": a1, "ataque_2": a2}
    if esp and "especial" in r["anims"]: nombres["especial"] = esp
    m["nombres"] = nombres
    hab = HABILIDAD.get(m["familia"])
    m["ficha"] = [f for f in m.get("ficha", []) if f[0] != "Habilidad en el juego"] + ([["Habilidad en el juego", hab]] if hab else [])
    m["velocidades"] = r["velocidades"]
    m["inicial"] = "reposo"   # cada personaje aparece quieto al abrirlo
    n += 1
open(RUTA, "w").write(cab + json.dumps(datos, ensure_ascii=False, indent=0) + ";\n")
print("actualizados", n)
