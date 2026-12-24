# Escenarios (página y Roblox)

Los 19 escenarios de `modelos/mapa/` salen de aquí, del mismo código, para que la página, el celular y Roblox sean iguales.
Se rehicieron en diciembre de 2026: semi-realistas, con las medidas del brief, textura y desgaste en todo, bordes
biselados, muebles con detalle y luz de sábado nublado ya calculada dentro del modelo.

Requisitos: Python 3.13 con Blender como módulo (`pip install bpy numpy pillow`) y Node con
`npm i @gltf-transform/core@4 @gltf-transform/functions@4 @gltf-transform/extensions@4 meshoptimizer sharp three@0.170`.

## Archivos
- `texturas.py`: 28 texturas repetibles hechas por código (color, relieve y brillo). Las «neutras» son casi blancas y
  toman el color del material: así una sola imagen sirve para plásticos, metales pintados y telas de todos los colores.
- `base.py`: materiales (`MATS`) y el lápiz: `caja` (con bisel), `bloque_redondo`, `cilindro`, `torno`, `tubo`, `hoja`,
  `extrusion`, `rotulo`, `sombra`; `pieza` dibuja una vez lo que se repite (butacas, casilleros, coches) y `suelto` hace lo
  que se mueve. Todo en metros, Z hacia arriba, el frente mira a -Y.
  En los materiales, `brillo` es la luz propia tenue (plafón, vidrios de fachada, tragaluces) y `exterior` es el día nublado
  con árboles que se ve por las ventanas; ese fondo solo va en la página, el FBX no lo lleva.
- `rotulos.py`: letreros, hojas, pizarrones, pantallas, sangre (media, sin gore), mugre, grietas y hojarasca.
- `kit.py`: muebles y piezas sueltas. `lugares.py`: salones, pasillo del quinto, cuarto de Zet y baño. `interiores.py`:
  laboratorios, vestíbulo, escaleras, biblioteca y cafetería. `exteriores.py`: edificio, quinto piso, explanada,
  talleres, gimnasio, estacionamiento, entrada del estadio y campus.
- `catalogo_mapa.py`: qué función arma cada id. `vistas.py`: zoom, altura de cámara y grupos que se esconden en la página.
- `luz.py`: calcula con Cycles la luz de cada vértice y la sombra de contacto de los pisos.
- `glb.py`: escribe el GLB de la página, el de celular y el FBX (mallas de 18 000 triángulos como máximo).
- `LUGARES_DEL_LIBRO.md`: lo que dice el libro de cada lugar. El brief de diseño manda si algo se contradice.

## Construir
    SALIDA=/carpeta MUESTRAS=24 HILOS=2 python construir.py salon_503 web fbx movil
    node comprimir.mjs /carpeta/web/salon_503.glb modelos/mapa/salon_503.glb
    node ligero.mjs /carpeta/movil/salon_503.glb modelos/movil/mapa/salon_503.glb
    node juntar.mjs modelos/mapa/salon_503.glb modelos/movil/mapa/salon_503.glb      # 12 % menos de peso
    node validar.mjs modelos/mapa/salon_503.glb          # norma glTF y que three.js lo abra
    python foto.py modelo_sin_meshopt.glb foto.png techo,lamparas .85 1200 900 .62       # como lo ve el visor
    TRANSP=1 python foto.py … img.png techo,lamparas .85 840 680 .62     # imagen de 420 x 340 (se reduce a la mitad)

`desarmar.mjs entrada.glb salida.glb` quita meshopt y las copias de GPU para abrir el modelo en Blender.
Al terminar: pasar `vistas.py` a `datos/modelos3d.js` (`python catalogo.py`), volver a poner a los infectados y los puntos de entrada (`python gente.py` y `python dentro.py`), subir `VERSION` en `js/rutas3d.js` y correr
`herramientas/web/empaquetar_visores.sh`.

## Infectados adentro
`gente.py` dice quién está parado en cada lugar, con qué animación y hacia dónde voltea. En la página salen con el botón «Poner infectados»
(el visor baja sus modelos solo si lo tocan). Quien no se ha desbloqueado en la lectura no aparece.

## Entrar a pie
`dentro.py` dice desde qué puntos se puede entrar (x, altura de los ojos, z y hacia dónde se mira); se corre después de `gente.py`.
En la página salen con el botón «Entrar». Caminar, la linterna y que te sigan está en `js/paseo3d.js`: al entrar dibuja el lugar visto desde
arriba en cuadritos de 25 cm y con eso sabe por dónde se puede pasar, así que un escenario nuevo funciona sin preparar nada más.

## Reglas que la página necesita
- Las mallas se llaman `grupo_material`. El visor esconde por el principio del nombre: `techo…` y `lamparas…`.
- Animaciones: escaleras `abrir`, laboratorio `golpes`, salon_503 `abrir`, talleres `cortina`.
- Los muros de los cuartos solo tienen la cara de adentro, para que no tapen el interior al girar.
- En celular todo lo que no se esconde va en un solo grupo (`escena_…`) para dibujar menos veces.

## Roblox
Importa cada FBX con el 3D Importer dentro de `Workspace.Escenarios`. Las texturas van dentro del FBX. El ModuleScript
`roblox_ColoresEscenario.lua` pone el material de Roblox, y quita choque y sombra a los adornos según el nombre de la pieza;
`python colores_roblox.py` rehace su tabla. A los muros se les puede activar `DoubleSided` en Propiedades.
El `campus` es la vista completa por fuera; `edificio` es la fachada con la azotea y los interiores van en sus propios archivos.

`anterior/` guarda el generador que había antes de diciembre de 2026 (de ahí salió el campus por piezas de `roblox_ArmarCampus.lua`).
