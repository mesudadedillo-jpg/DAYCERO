# Escenarios (página y Roblox)

Los escenarios del Taller 3D y del juego de Roblox salen de aquí, del mismo código, para que sean iguales en los dos.

Requisitos: Python 3.13 con Blender como módulo (`pip install bpy`) y, para comprimir, `npm i @gltf-transform/cli`.

- `base.py` — materiales (los mismos nombres que usan los mapas que ya estaban), cajas, cilindros, textos, cuartos
  con puertas y ventanas, piezas animadas (`suelto` + `animar_objeto`) y la exportación: GLB con animaciones para la
  página y FBX para Roblox. Las mallas se juntan por grupo y material y se llaman `grupo_material`; el grupo `techo`
  se puede esconder en el visor. Para Roblox, las mallas de más de 18 000 triángulos se parten en franjas.
- `escenarios.py` — los seis escenarios del capítulo 1, con las medidas y detalles del libro: laboratorio, talleres,
  cafetería, estacionamiento, escaleras y biblioteca.
- `construir_escenarios.py [ids]` — los arma y exporta a `/home/claude/out/escenarios/{web,roblox}` (cambia la carpeta
  con `SALIDA=`) y deja `fichas.json` con lo que va al catálogo.
- `glb_a_fbx.py entrada.glb salida.fbx` — pasa a FBX los mapas viejos (salón 503, pasillo, fuente, estadio). El GLB de
  la página viene con meshopt: primero hay que quitárselo (`gltf-transform` con el decodificador de meshopt).
- `previa.py entrada.glb salida.png [techo]` — foto de control.
- `catalogo.py` — agrega a `datos/modelos3d.js` los escenarios, las versiones humanas de los infectados («Antes de la
  infección», con su texto «así creemos que era») y el nombre de la animación `despertar`.

Comprimir para la página: `gltf-transform dedup` y luego `gltf-transform meshopt`.

En Roblox: importa cada FBX con el 3D Importer dentro de una carpeta `Workspace.Escenarios` y deja el ModuleScript
`ColoresEscenario` y el Script `Colorear_Escenarios` del paquete: le ponen a cada pieza el color y el material de la
página según el final de su nombre.

## Lugares del libro y campus (diciembre 2026)
- `texturas.py`: texturas repetibles hechas por código (loseta, concreto, ladrillo, madera, lámina, pasto…), con mapa
  de relieve. `base.py` las aplica con UV en caja (la textura mide lo mismo en metros en todas las piezas).
- `kit.py`: muebles y piezas (butaca, casillero, puerta de salón, ventanal, lámpara, extintor, árbol, auto…).
- `lugares.py`: el 503, el 407, el pasillo del quinto, el cuarto de Zet, el baño del tercero, el pasillo de
  laboratorios y el vestíbulo. `edificio.py`: el edificio de 5 plantas (escaleras de 21 escalones por piso, 8 salones
  por piso, elevador, fachada y azotea). `exterior.py`: explanada, talleres a −3 m, gimnasio y estacionamiento.
- `construir_lugares.py web|roblox [ids]`: GLB para la página (out/lugares/web + fichas_lugares.json) y FBX para
  Roblox (lugares sueltos y el campus por piezas, con campus.json para `roblox_ArmarCampus.lua`).
- Después: comprimir (dedup, resize 1024, webp 80, meshopt) a `modelos/mapa/` y correr `catalogo.py`.
- Los lugares que se pueden tocar al leer están en `datos/lugares.js` (patrón de texto -> id del Taller 3D).
