#!/bin/bash
# Lleva modelos ya generados a la página: bash a_web.sh josh_1 eco_antes…   (antes: npm install en ../objetos3d o donde estén las librerías de ../web/ligero.mjs)
# Escritorio: textura de 2048 y relieve de 1024. Celular: 1024 y 512, con 45 % de los triángulos.
AQUI=$(cd "$(dirname "$0")" && pwd); RAIZ=$(cd "$AQUI/../.." && pwd); S=${SALIDA_PJ:-$AQUI/salida}
for c in "$@"; do
  python3 "$AQUI/comprueba.py" "$S/web/$c.glb" || exit 1
  node "$AQUI/../web/ligero.mjs" "$S/web/$c.glb" "$RAIZ/modelos/personajes/$c.glb" 2048 1024 1 .001 86
  node "$AQUI/../web/ligero.mjs" "$S/web/$c.glb" "$RAIZ/modelos/movil/personajes/$c.glb" 1024 512 .45 .003
done
[ -d "$S/contagio" ] && mkdir -p "$RAIZ/modelos/contagio" && cp "$S"/contagio/*.webp "$RAIZ/modelos/contagio/"
echo "Falta: imagen fija (../web/vista.py) y subir VERSION en js/rutas3d.js"
