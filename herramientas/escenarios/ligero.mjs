// como comprimir.mjs, pero para celular: además quita triángulos que no se notan. node ligero.mjs entrada.glb salida.glb [proporción] [error en metros] [error de las piezas repetidas, como fracción de su tamaño]
import { NodeIO, Logger, getBounds } from "@gltf-transform/core"; import { ALL_EXTENSIONS } from "@gltf-transform/extensions"; import { weld, simplify, simplifyPrimitive, prune, meshopt } from "@gltf-transform/functions"; import { MeshoptDecoder, MeshoptEncoder, MeshoptSimplifier } from "meshoptimizer"; import fs from "node:fs";
await MeshoptDecoder.ready; await MeshoptEncoder.ready; await MeshoptSimplifier.ready; const io = new NodeIO().registerExtensions(ALL_EXTENSIONS).registerDependencies({ "meshopt.decoder": MeshoptDecoder, "meshopt.encoder": MeshoptEncoder });
const [ent, sal, r = .55, e = .009, ep = .006] = process.argv.slice(2); const d = await io.read(ent); d.setLogger(new Logger(Logger.Verbosity.ERROR));
const q = getBounds(d.getRoot().listScenes()[0]), M = Math.max(...[0, 1, 2].map((i) => q.max[i] - q.min[i]));
await d.transform(weld(), simplify({ simplifier: MeshoptSimplifier, ratio: +r, error: +e / M, lockBorder: false }));
// el margen de error es una fracción del tamaño de cada malla: las piezas repetidas (butacas, casilleros, autos) son chicas y se aligeran aparte, con su propia medida
const rep = new Map(); for (const n of d.getRoot().listNodes()) { const x = n.getExtension("EXT_mesh_gpu_instancing"); if (x && n.getMesh()) rep.set(n.getMesh(), x.listAttributes()[0].getCount()); }
for (const [m, c] of rep) { if (c < 4 || M <= 20) continue; for (const p of m.listPrimitives()) { const P = p.getAttribute("POSITION"), a = P.getMinNormalized([]), b = P.getMaxNormalized([]), L = Math.max(...[0, 1, 2].map((i) => b[i] - a[i]));
  simplifyPrimitive(p, { simplifier: MeshoptSimplifier, ratio: .3, error: Math.min(+ep, .02 / L), lockBorder: false }); } }
await d.transform( prune({ keepLeaves: true, keepAttributes: true }), meshopt({ encoder: MeshoptEncoder, level: "high", quantizePosition: M > 20 ? 16 : 14, quantizeNormal: 8, quantizeColor: 8, quantizeTexcoord: 16 })); await io.write(sal, d);
console.log(sal.split("/").slice(-1)[0], (fs.statSync(ent).size / 1024).toFixed(0), "->", (fs.statSync(sal).size / 1024).toFixed(0), "KB");
