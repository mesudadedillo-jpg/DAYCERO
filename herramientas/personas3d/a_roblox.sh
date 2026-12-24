#!/bin/bash
# Pasa modelos ya generados a su versión para jugar en Roblox: bash a_roblox.sh josh_1=josh comun=comun…   (id=nombre con que queda en Roblox)
#   visibles.py quita lo que nunca se ve, juego.mjs los deja en unos 24 000 triángulos y a_roblox.py los escribe en FBX: una malla de cuerpo y ropa, una de
#   cabello, los lentes o la baba aparte y lo que llevan en la mano aparte. Antes: npm install @gltf-transform/core @gltf-transform/extensions @gltf-transform/functions meshoptimizer
AQUI=$(cd "$(dirname "$0")" && pwd); S=${SALIDA_PJ:-$AQUI/salida}; T=$(mktemp -d); mkdir -p "$S/juego"
for x in "$@"; do i=${x%%=*}; n=${x##*=}
  python3 "$AQUI/visibles.py" "$S/web/$i.glb" "$T/$i.glb" && node "$AQUI/juego.mjs" "$T/$i.glb" "$S/juego/$i.glb" normal && JUNTA=1 python3 "$AQUI/a_roblox.py" "$S/juego/$i.glb=$n" || echo "FALLO $i"
done
