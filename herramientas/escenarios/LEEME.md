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
