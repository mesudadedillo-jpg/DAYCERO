// Hace la versión ligera para celular de cada modelo 3D de la página: modelos/<ruta>.glb -> modelos/movil/<ruta>.glb
// - texturas a 512 px (personajes y objetos) o 256 px (escenarios), webp calidad 72
// - en escenarios y vehículos se quita el mapa de relieve (normal map): en pantalla chica no se nota y pesa la mitad
// - geometría simplificada (escenarios y vehículos más que personajes) y comprimida con meshopt
// - se borran los «extras» que deja Blender en mallas y nodos (en los autobuses eran 3 MB de texto que nadie usa)
// uso: node aligerar_modelos.mjs <raíz de la página> [archivo.glb...]
//      node aligerar_modelos.mjs --limpiar <raíz> : solo borra los extras de los originales, sin tocar nada más   (necesita @gltf-transform, meshoptimizer y sharp)
import fs from "node:fs";
import path from "node:path";
import { NodeIO } from "@gltf-transform/core";
import { ALL_EXTENSIONS } from "@gltf-transform/extensions";
import { dedup, prune, resample, simplify, textureCompress, weld, meshopt } from "@gltf-transform/functions";
import { MeshoptDecoder, MeshoptEncoder, MeshoptSimplifier } from "meshoptimizer";
import sharp from "sharp";

const limpiar = process.argv[2] === "--limpiar";
const args = process.argv.slice(limpiar ? 3 : 2);
const raiz = args[0];
const solo = args.slice(1);
await MeshoptDecoder.ready; await MeshoptEncoder.ready; await MeshoptSimplifier.ready;
const io = new NodeIO().registerExtensions(ALL_EXTENSIONS).registerDependencies({
  "meshopt.decoder": MeshoptDecoder, "meshopt.encoder": MeshoptEncoder,
});

function archivos(dir) {
  const out = [];
  for (const n of fs.readdirSync(dir, { withFileTypes: true })) {
    const p = path.join(dir, n.name);
    if (n.isDirectory()) { if (n.name !== "movil" && n.name !== "sellado") out.push(...archivos(p)); }
    else if (n.name.endsWith(".glb")) out.push(p);
  }
  return out;
}

const base = path.join(raiz, "modelos");
const lista = solo.length ? solo.map((f) => path.resolve(f)) : archivos(base);
let antes = 0, despues = 0;
for (const f of lista) {
  const rel = path.relative(base, f);
  const destino = limpiar ? f : path.join(base, "movil", rel);
  const escenario = rel.startsWith("mapa/") || rel.startsWith("autobus");
  const doc = await io.read(f);
  const r = doc.getRoot();
  const tieneSkin = r.listSkins().length > 0;
  const antesBytes = fs.statSync(f).size;
  for (const x of [...r.listMeshes(), ...r.listNodes(), ...r.listMaterials()]) x.setExtras({});
  if (limpiar) {
    await io.write(destino, doc);
    const b = fs.statSync(destino).size; antes += antesBytes; despues += b;
    console.log(`${rel}\t${(antesBytes / 1024).toFixed(0)} KB -> ${(b / 1024).toFixed(0)} KB`);
    continue;
  }
  if (escenario) {
    for (const m of doc.getRoot().listMaterials()) {
      const t = m.getNormalTexture();
      if (t) m.setNormalTexture(null);
    }
  }
  const pasos = [dedup(), prune(), resample()];
  pasos.push(weld());
  // los personajes con huesos se simplifican poco (las deformaciones se notan); los escenarios bastante
  pasos.push(simplify({ simplifier: MeshoptSimplifier, ratio: escenario ? 0.3 : (tieneSkin ? 0.4 : 0.5), error: escenario ? 0.006 : 0.004, lockBorder: !escenario }));
  pasos.push(textureCompress({ encoder: sharp, targetFormat: "webp", resize: escenario ? [256, 256] : [512, 512], quality: 72 }));
  pasos.push(prune());
  pasos.push(meshopt({ encoder: MeshoptEncoder, level: "high" }));
  await doc.transform(...pasos);
  fs.mkdirSync(path.dirname(destino), { recursive: true });
  await io.write(destino, doc);
  const a = antesBytes, b = fs.statSync(destino).size;
  antes += a; despues += b;
  console.log(`${rel}\t${(a / 1024).toFixed(0)} KB -> ${(b / 1024).toFixed(0)} KB`);
}
console.log(`TOTAL\t${(antes / 1048576).toFixed(1)} MB -> ${(despues / 1048576).toFixed(1)} MB`);
