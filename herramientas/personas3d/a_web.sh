#!/bin/bash
# Lleva modelos ya generados a la página: bash a_web.sh josh_1 eco_antes…   (antes: npm install en ../objetos3d o donde estén las librerías de ../web/ligero.mjs)
# Escritorio: color de 2048 y relieve de 1024. Celular: color de 2048 y relieve de 512; la cara y las manos quedan enteras (si se simplifican se ven
# facetadas y raras), el cabello y los objetos casi, y la ropa a la mitad de triángulos.
AQUI=$(cd "$(dirname "$0")" && pwd); RAIZ=$(cd "$AQUI/../.." && pwd); S=${SALIDA_PJ:-$AQUI/salida}
for c in "$@"; do
  python3 "$AQUI/comprueba.py" "$S/web/$c.glb" || exit 1
  node "$AQUI/../web/ligero.mjs" "$S/web/$c.glb" "$RAIZ/modelos/personajes/$c.glb" 2048 1024 1 .001 86
  node "$AQUI/../web/ligero.mjs" "$S/web/$c.glb" "$RAIZ/modelos/movil/personajes/$c.glb" 2048 512 persona 0 80
done
[ -d "$S/contagio" ] && mkdir -p "$RAIZ/modelos/contagio" && cp "$S"/contagio/*.webp "$RAIZ/modelos/contagio/"
echo "Falta: imagen fija (../web/vista.py) y subir VERSION en js/rutas3d.js"
