#!/bin/bash
# uso: comprimir.sh entrada.glb salida.glb [tam]
set -e
GT=/home/claude/tools/node_modules/.bin/gltf-transform
tmp=$(mktemp -d)
tam=${3:-1024}
$GT resize "$1" "$tmp/a.glb" --width $tam --height $tam >/dev/null
$GT webp "$tmp/a.glb" "$tmp/b.glb" --quality 88 >/dev/null
$GT meshopt "$tmp/b.glb" "$2" >/dev/null
rm -rf "$tmp"
