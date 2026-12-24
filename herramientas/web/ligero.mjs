// Versión para celular de un modelo detallado: node ligero.mjs entrada.glb salida.glb [px_color] [px_relieve] [proporción de triángulos] [error] [calidad]
// En lugar de la proporción se puede poner "persona": la cara y las manos quedan enteras, el cabello y los objetos casi, y la ropa se aligera
import { NodeIO } from "@gltf-transform/core"; import { ALL_EXTENSIONS } from "@gltf-transform/extensions"; import { dedup, prune, resample, simplify, simplifyPrimitive, textureCompress, weld, meshopt } from "@gltf-transform/functions"; import { MeshoptDecoder, MeshoptEncoder, MeshoptSimplifier } from "meshoptimizer"; import sharp from "sharp"; import fs from "node:fs";
const [ent, sal, c = 1024, n = 512, r = .5, e = .002, q = 76] = process.argv.slice(2); await MeshoptDecoder.ready; await MeshoptEncoder.ready; await MeshoptSimplifier.ready;
const io = new NodeIO().registerExtensions(ALL_EXTENSIONS).registerDependencies({ "meshopt.decoder": MeshoptDecoder, "meshopt.encoder": MeshoptEncoder }); const doc = await io.read(ent);
for (const x of [...doc.getRoot().listMeshes(), ...doc.getRoot().listNodes(), ...doc.getRoot().listMaterials()]) x.setExtras({});
for (const a of doc.getRoot().listAnimations()) if (a.getName() === "pose_imagen") a.dispose();
const pasos = [dedup(), prune({ keepLeaves: true }), resample()];
const PERSONA = [[/^cuerpo/, 1, 0], [/^pelo/, .72, .0005], [/^(objetos|vidrio)/, .62, .0007], [/^fx/, .45, .003], [/./, .5, .0014]];
const persona = (d) => { for (const m of d.getRoot().listMeshes()) { const [, p, er] = PERSONA.find(([x]) => x.test(m.getName())); if (p < 1) for (const q of m.listPrimitives()) simplifyPrimitive(q, { simplifier: MeshoptSimplifier, ratio: p, error: er, lockBorder: false }); } };
if (r === "persona") pasos.push(weld(), persona);
else if (+r < 1) pasos.push(weld(), simplify({ simplifier: MeshoptSimplifier, ratio: +r, error: +e, lockBorder: false }));
if (+c) pasos.push(textureCompress({ encoder: sharp, targetFormat: "webp", resize: [+n, +n], quality: +q, slots: /^(?!baseColorTexture).*$/ }), textureCompress({ encoder: sharp, targetFormat: "webp", resize: [+c, +c], quality: +q, slots: /^(baseColorTexture|emissiveTexture)$/ }));
pasos.push(prune({ keepLeaves: true }), meshopt({ encoder: MeshoptEncoder, level: "high" })); await doc.transform(...pasos); await io.write(sal, doc);
let t = 0; for (const x of doc.getRoot().listNodes()) if (x.getMesh()) for (const p of x.getMesh().listPrimitives()) t += p.getIndices().getCount() / 3; console.log(sal.split("/").slice(-2).join("/"), (fs.statSync(sal).size / 1048576).toFixed(2), "MB", t, "triángulos", doc.getRoot().listAnimations().map((a) => a.getName()).join(" "));
