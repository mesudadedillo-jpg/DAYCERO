#!/bin/bash
# Empaqueta los visores 3D (js/taller3d.js con js/paseo3d.js, js/transformacion3d.js y js/rutas3d.js) con three.js en js/dist, minificados y
# con una parte común. La página carga js/dist/*.js. Correr después de cambiar cualquiera de los dos visores.
# Necesita: npm install esbuild@0.24.0 three@0.170.0 (la misma versión de three que js/vendor) en DIR.
set -e
DIR=${DIR:-/home/claude/min}
RAIZ=$(cd "$(dirname "$0")/../.." && pwd)
mkdir -p "$DIR/src"
cp "$RAIZ/js/taller3d.js" "$RAIZ/js/paseo3d.js" "$RAIZ/js/transformacion3d.js" "$RAIZ/js/rutas3d.js" "$DIR/src/"
rm -f "$RAIZ"/js/dist/comun-*.js
# el descompresor de mallas va aparte y sin minificar: crea sus hilos con su propio texto, y si se le cambian los nombres
# falla con «workerProcess is not defined» y ningún modelo termina de cargar
cp "$DIR/node_modules/three/examples/jsm/libs/meshopt_decoder.module.js" "$RAIZ/js/dist/"
sed -i 's#three/addons/libs/meshopt_decoder.module.js#./meshopt_decoder.module.js#' "$DIR"/src/*.js
"$DIR/node_modules/.bin/esbuild" "$DIR/src/taller3d.js" "$DIR/src/transformacion3d.js" --bundle --splitting --format=esm \
  --external:./meshopt_decoder.module.js --minify --target=es2020 --outdir="$RAIZ/js/dist" --chunk-names=comun-[hash] --legal-comments=eof
