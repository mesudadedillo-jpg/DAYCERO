#!/bin/bash
# Empaqueta los visores 3D (js/taller3d.js con js/paseo3d.js, la práctica de js/juego/ y js/transformacion3d.js) con three.js en js/dist,
# minificados y con partes comunes (las comun-*.js; la de la práctica se baja solo al jugar). La página carga js/dist/*.js. Correr después de cambiar cualquiera de los dos visores.
# Necesita: npm install esbuild@0.24.0 three@0.170.0 (la misma versión de three que js/vendor) en DIR.
set -e
DIR=${DIR:-/home/claude/min}
RAIZ=$(cd "$(dirname "$0")/../.." && pwd)
mkdir -p "$DIR/pagina/js/juego" "$DIR/pagina/juego"
cp "$RAIZ"/js/*3d.js "$DIR/pagina/js/"; cp "$RAIZ"/js/juego/*.js "$DIR/pagina/js/juego/"; cp "$RAIZ"/juego/*.json "$DIR/pagina/juego/"
rm -f "$RAIZ"/js/dist/comun-*.js
# el descompresor de mallas va aparte y sin minificar: crea sus hilos con su propio texto, y si se le cambian los nombres
# falla con «workerProcess is not defined» y ningún modelo termina de cargar
cp "$DIR/node_modules/three/examples/jsm/libs/meshopt_decoder.module.js" "$RAIZ/js/dist/"
sed -i 's#three/addons/libs/meshopt_decoder.module.js#./meshopt_decoder.module.js#' "$DIR"/pagina/js/*.js
"$DIR/node_modules/.bin/esbuild" "$DIR/pagina/js/taller3d.js" "$DIR/pagina/js/transformacion3d.js" --bundle --splitting --format=esm \
  --external:./meshopt_decoder.module.js --minify --target=es2020 --outdir="$RAIZ/js/dist" --chunk-names=comun-[hash] --legal-comments=eof
