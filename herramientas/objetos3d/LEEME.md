# Objetos del juego en 3D

Los objetos de `modelos/objetos/` (menos la armadura, que sale de `herramientas/personas3d/armadura.py`) se modelan y se pintan con código: cada uno es una clase de Python.

| Archivo | Qué trae |
|---|---|
| `bark.py` | maletín de BARK, dron de carga, cápsula médica |
| `dosis.py` | `Jeringa` y sus hijas `Milagrosa` e `Infectada`; los frascos de dosis |
| `escuela.py` | cámara, casilleros, máquina de botanas, extintor, barricada, trampa de piso |
| `colmena.py` | el quiste |
| `materiales.py` | pintura que se pela en los filos, rayones, mugre, óxido, polvo; vidrios y luces |
| `geometria.py`, `letreros.py`, `taller.py` | formas, letreros y la clase `Objeto` (despliega, hornea y exporta) |
| `movimiento.py` | las animaciones, una función por clip; escribe `animaciones.json` |
| `fisica.py` | simula lo que cae y choca (barricada que se rompe, dron derribado); escribe `fisica.json` |
| `a_web.mjs` | comprime el GLB y le pone grupos y animaciones de `animaciones.json` |
| `unir_roblox.py`, `roblox/` | el paquete de Roblox: un FBX y un `.rbxmx` con las animaciones y sus scripts |

```
pip install bpy numpy pillow
npm install @gltf-transform/core @gltf-transform/extensions @gltf-transform/functions meshoptimizer sharp
python construir_objetos.py salida maletin_bark          # sin nombres: todos. --rapido para probar
node a_web.mjs salida/glb/maletin_bark.glb ../../modelos/objetos/maletin_bark.glb ../../modelos/movil/objetos/maletin_bark.glb
python ../web/vista.py salida/glb/maletin_bark.glb vista.png     # imagen fija (luego a webp en img/vistas/objetos)
python movimiento.py                                              # si cambiaste una animación; luego a_web.mjs
python unir_roblox.py salida DiaCero_Objetos_v2.fbx DiaCero_Animaciones.rbxmx
```

- Medidas en metros, el frente mira a +X. El dron mide 1.20 m de aspa a aspa, en diagonal.
- Todo lo sólido de un objeto comparte una textura de 2048 (color y relieve; 1024 para oclusión/rugosidad/metal); vidrio, líquidos y luces van aparte. El celular usa 1024 y 512; Roblox, 1024.
- `calca()` con una imagen de fondo transparente la imprime sobre la pieza de abajo; con fondo opaco pone una etiqueta pegada.
- Los nodos conservan su nombre porque las animaciones los usan (`anillo`, `helice_0`…, `puerta`, `faro`, `puerta_102`, `cabeza`, `quijada_a`, `quijada_b`, `saco`, `brillo`). `parte(nombre, eje)` abre una pieza que se mueve por su cuenta, con su punto de giro. Los que empiezan con `fx` son brillo o humo y no salen en Roblox.
- Un clip nuevo se escribe en `movimiento.py` y su letrero va en `nombres` de `datos/modelos3d.js`; la página lo repite sola.
- En Roblox cada objeto va dos veces en el mismo FBX: entero (`lockers`, una malla, la que busca el juego) y en piezas (`lockers__puerta_102`, `…__vidrio`). El FBX no puede guardar scripts ni animaciones de piezas sueltas; por eso van en el `.rbxmx`. Ninguna malla pasa de 20 000 triángulos.
- Al publicar modelos nuevos sube `VERSION` en `js/rutas3d.js`.
