// node a_web.mjs entrada.glb salida.glb salida_movil.glb : agrega las animaciones, pasa las texturas a webp y comprime las mallas
// Las animaciones viven en animaciones.json (lo escribe movimiento.py). Necesita @gltf-transform, meshoptimizer y sharp.
import fs from "node:fs"; import path from "node:path"; import { fileURLToPath } from "node:url";
import { NodeIO } from "@gltf-transform/core"; import { ALL_EXTENSIONS } from "@gltf-transform/extensions";
import { dedup, prune, weld, simplify, textureCompress, meshopt, cloneDocument } from "@gltf-transform/functions";
import { MeshoptEncoder, MeshoptDecoder, MeshoptSimplifier } from "meshoptimizer"; import sharp from "sharp";
const [ent, sal, movil] = process.argv.slice(2), id = path.basename(ent, ".glb"), AQUI = path.dirname(fileURLToPath(import.meta.url));
await MeshoptEncoder.ready; await MeshoptDecoder.ready; await MeshoptSimplifier.ready;
const io = new NodeIO().registerExtensions(ALL_EXTENSIONS).registerDependencies({ "meshopt.encoder": MeshoptEncoder, "meshopt.decoder": MeshoptDecoder });
const doc = await io.read(ent), r = doc.getRoot(), buf = r.listBuffers()[0], nodo = Object.fromEntries(r.listNodes().map((n) => [n.getName(), n]));
for (const x of [...r.listMeshes(), ...r.listNodes(), ...r.listMaterials()]) x.setExtras({});
for (const m of r.listMaterials()) {
  const n = m.getName(); m.setDoubleSided(false);
  if (n === id) m.setOcclusionTexture(m.getMetallicRoughnessTexture());
  if (n.startsWith("calcomania")) m.setAlphaMode("MASK").setAlphaCutoff(0.45);
}
// animaciones.json sale de movimiento.py: grupos vacíos, de quién cuelga cada nodo, efectos escondidos y los clips
const mov = JSON.parse(fs.readFileSync(path.join(AQUI, "animaciones.json")))[id] || { grupos: {}, padres: {}, ocultos: [], clips: {} }, faltan = [], escena = r.listScenes()[0];
for (const [n, p] of Object.entries(mov.grupos)) escena.addChild(nodo[n] = doc.createNode(n).setTranslation(p));
const lugar = Object.fromEntries(Object.entries(nodo).map(([n, x]) => [n, x.getTranslation()]));
for (const [n, p] of Object.entries(mov.padres)) {
  if (!nodo[n] || !nodo[p]) { faltan.push(n); continue; }
  escena.removeChild(nodo[n]); nodo[p].addChild(nodo[n]); nodo[n].setTranslation(lugar[n].map((v, i) => v - lugar[p][i]));
}
for (const n of mov.ocultos) nodo[n] ? nodo[n].setScale([1e-4, 1e-4, 1e-4]) : faltan.push(n);
for (const [clip, { canales }] of Object.entries(mov.clips)) {
  const a = doc.createAnimation(clip);
  for (const c of canales) {
    if (!nodo[c.nodo]) { faltan.push(c.nodo); continue; }
    let v = c.v; if (c.ruta === "translation") { const t = nodo[c.nodo].getTranslation(); v = v.map((x, i) => x + t[i % 3]); }
    const s = doc.createAnimationSampler().setInterpolation("LINEAR")
      .setInput(doc.createAccessor().setType("SCALAR").setArray(new Float32Array(c.t)).setBuffer(buf)).setOutput(doc.createAccessor().setType(c.ruta === "rotation" ? "VEC4" : "VEC3").setArray(new Float32Array(v)).setBuffer(buf));
    a.addSampler(s).addChannel(doc.createAnimationChannel().setTargetNode(nodo[c.nodo]).setTargetPath(c.ruta).setSampler(s));
  }
}
if (faltan.length) throw new Error(`${id}: la animación pide nodos que no existen: ${faltan}`);
const tex = (slots, n, q) => textureCompress({ encoder: sharp, targetFormat: "webp", slots, resize: [n, n], quality: q, effort: 80 });
const cuenta = (d) => { let t = 0, p = 0; for (const n of d.getRoot().listNodes()) if (n.getMesh()) for (const x of n.getMesh().listPrimitives()) { t += x.getIndices().getCount() / 3; p++; } return `${t} triángulos, ${p} piezas de dibujo`; };
async function guarda(d, ruta, C, N, O, qc, qn, menos) {
  const pasos = [dedup(), prune({ keepLeaves: true }), weld()];
  if (menos) pasos.push(simplify({ simplifier: MeshoptSimplifier, ratio: menos, error: 0.006, lockBorder: false }));
  pasos.push(tex(/^baseColorTexture$/, C, qc), tex(/^normalTexture$/, N, qn), tex(/^(metallicRoughness|occlusion)Texture$/, O, 74), tex(/^emissiveTexture$/, 256, 82), prune({ keepLeaves: true }), meshopt({ encoder: MeshoptEncoder, level: "high", quantizePosition: menos ? 13 : 14, quantizeNormal: 8, quantizeTexcoord: menos ? 11 : 12 }));
  await d.transform(...pasos); fs.mkdirSync(path.dirname(ruta), { recursive: true }); await io.write(ruta, d); const nv = d.getRoot().listMeshes().flatMap((m) => m.listPrimitives()).reduce((a, p) => a + p.getAttribute("POSITION").getCount(), 0);
  console.log(path.basename(ruta), (fs.statSync(ruta).size / 1024).toFixed(0) + " KB", cuenta(d), nv + " vértices", d.getRoot().listTextures().map((x) => (x.getImage().byteLength / 1024 | 0) + "K").join("+"), d.getRoot().listAnimations().map((a) => a.getName()).join(","));
}
const chico = cloneDocument(doc);
await guarda(doc, sal, 2048, 2048, 1024, 80, 76, 0);
await guarda(chico, movil, 1024, 1024, 512, 72, 64, 0.45);
