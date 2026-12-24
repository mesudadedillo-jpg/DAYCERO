# Objetos del juego en 3D

Los objetos de `modelos/objetos/` (menos la armadura) se modelan y se pintan con código: cada uno es una clase de Python.

| Archivo | Qué trae |
|---|---|
| `bark.py` | maletín de BARK, dron de carga, cápsula médica |
| `dosis.py` | `Jeringa` y sus hijas `Milagrosa` e `Infectada`; los frascos de dosis |
| `escuela.py` | cámara, casilleros, máquina de botanas, extintor, barricada, trampa de piso |
| `colmena.py` | el quiste |
| `materiales.py` | pintura que se pela en los filos, rayones, mugre, óxido, polvo; vidrios y luces |
| `geometria.py`, `letreros.py`, `taller.py` | formas, letreros y la clase `Objeto` (despliega, hornea y exporta) |
| `animaciones.json` | las animaciones: mismos nombres y movimientos de antes, más las nuevas |

```
pip install bpy numpy pillow
npm install @gltf-transform/core @gltf-transform/extensions @gltf-transform/functions meshoptimizer sharp
python construir_objetos.py salida maletin_bark          # sin nombres: todos. --rapido para probar
node a_web.mjs salida/glb/maletin_bark.glb ../../modelos/objetos/maletin_bark.glb ../../modelos/movil/objetos/maletin_bark.glb
python ../web/vista.py salida/glb/maletin_bark.glb vista.png     # imagen fija (luego a webp en img/vistas/objetos)
python unir_roblox.py salida DiaCero_Objetos_v2.fbx               # todos en un FBX, una malla por objeto, para ObjetosDiaCero del juego
```

- Medidas en metros, el frente mira a +X. El dron mide 1.20 m de aspa a aspa, en diagonal.
- Todo lo sólido de un objeto comparte una textura de 2048 (color y relieve; 1024 para oclusión/rugosidad/metal); vidrio, líquidos y luces van aparte. El celular usa 1024 y 512; Roblox, 1024.
- `calca()` con una imagen de fondo transparente la imprime sobre la pieza de abajo; con fondo opaco pone una etiqueta pegada.
- Los nodos conservan su nombre porque las animaciones los usan (`anillo`, `helice_0`…, `puerta`, `faro`, `puerta_102`, `cabeza`, `quijada_a`, `quijada_b`, `saco`, `brillo`). Los que empiezan con `fx` son brillo y no salen en Roblox.
- `salida/fbx` es para Roblox: una malla por parte y material, ninguna pasa de 20 000 triángulos (si una parte pasa, se reparte en `_2`, `_3`…), con las texturas adentro.
- Al publicar modelos nuevos sube `VERSION` en `js/rutas3d.js`.
