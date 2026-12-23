# Arañoide y autobús blindado

Los dos modelos están hechos en Blender a partir de las imágenes de Josh (`imagenes/`), como clases de Python:

- `Aranoide` → `AranoideGuadanas` (las dos guadañas encadenadas, su guardia y sus tres ataques)
- `CamionBlindado` → `CamionAtacado` (puertas arrancadas, una colgando, cadenas rotas, quemaduras y parabrisas estrellado)

Cada versión hereda de la anterior y solo escribe lo que cambia.

```
pip install bpy xatlas opencv-python scipy meshoptimizer
npm install
python construir_maquinas.py [aranoide | guadanas | camion | atacado | todo] carpeta_de_salida
```

Salen tres carpetas: `web` (los `.glb` de la página), `blender` (con las texturas adentro y la cámara de la imagen) y `roblox` (`.fbx`).
`guadanas` usa las texturas de `aranoide`, así que ese va primero. Para la versión de celular: `node ../web/ligero.mjs entrada.glb salida.glb 1024 512 .5 .002`.
