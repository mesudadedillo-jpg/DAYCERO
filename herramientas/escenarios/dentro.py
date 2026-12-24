"""pone «dentro» en los escenarios de datos/modelos3d.js: desde dónde se ve cada lugar por dentro (botón «Entrar» de la página).
Cada punto: x, altura de los ojos, z (metros de la página: x a la derecha, y hacia arriba, z hacia afuera) y hacia dónde se voltea: 0 = -Z (al fondo), 90 = derecha, 180 = +Z, -90 = izquierda.
Están escogidos para que se vean los infectados de gente.py sin quedar encima de un mueble."""
import json, os
D = dict(
 vestibulo=[(.9, 1.6, 5.9, -9), (4.2, 1.6, -1.2, -125)],
 escaleras=[(2.35, 1.6, 2.4, -48)],
 pasillo_labs=[(-3.2, 1.6, .35, 90), (11.6, 1.6, .1, -90)],
 laboratorio=[(6.2, 1.6, -4.5, -106), (-6.2, 1.6, .9, 170), (.2, 1.6, 0, 90)],
 bano_tercero=[(1.0, 1.6, 1.95, -56), (.9, 1.6, -2.2, -143)],
 salon_407=[(5.6, 1.6, 3.6, -55), (-6.4, 1.6, 3.2, 59)],
 quinto_piso=[(2.0, 1.6, -12.0, 90), (16.4, 1.6, -1.6, -52)],
 pasillo=[(2.4, 1.6, 0, -90), (2.4, 1.6, 0, 90)],
 salon_503=[(4.9, 1.6, 4.0, -53), (-4.3, 1.6, 3.4, -15)],
 cuarto_zet=[(-1.2, 1.6, .95, 52)],
 cafeteria=[(2.6, 1.6, 5.2, -27), (3.0, 1.6, -3.2, -135)],
 biblioteca=[(1.6, 1.6, 5.2, -13), (-.9, 1.6, -4.9, 166)],
 gimnasio=[(1.5, 1.67, 9.4, -17), (6.5, 1.67, -4.5, -118)],
 talleres=[(-.2, -1.34, -1.6, -166), (.4, -1.4, 16.8, 0)],
 fuente_asta=[(1.2, 1.62, 24.4, -165), (-5.8, 1.62, 68.6, -153)],
 entrada_estadio=[(2.2, 1.6, 13.2, -14), (1.4, 1.6, 2.6, 190)],
 estacionamiento=[(-9.4, 1.6, 10.7, -81), (5.2, 1.6, -7.8, -128)],
 edificio=[(5.0, 1.6, 7.0, -25)],
)
# se puede entrar a verlos, pero no hay espacio para pelear: sin botón «Practicar»
CHICOS = ("escaleras", "bano_tercero", "cuarto_zet")
f = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'datos', 'modelos3d.js'); s = open(f).read(); i, j = s.index('['), s.rindex(']'); L = json.loads(s[i:j + 1])
for m in L:
    m.pop("dentro", None); m.pop("practica", None)
    if m["id"] in D: m["dentro"] = [list(p) for p in D[m["id"]]]
    if m["id"] in CHICOS: m["practica"] = False
open(f, 'w').write(s[:i] + json.dumps(L, ensure_ascii=False, indent=0) + s[j + 1:]); print(sum("dentro" in m for m in L), "escenarios con puntos de vista")
