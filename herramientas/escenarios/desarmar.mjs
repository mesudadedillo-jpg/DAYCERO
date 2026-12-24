// quita meshopt y separa las copias de GPU en nodos sueltos (con su tono en extras) para poder fotografiar el GLB en Blender
import { NodeIO } from "@gltf-transform/core"; import { ALL_EXTENSIONS } from "@gltf-transform/extensions"; import { MeshoptDecoder } from "meshoptimizer";
await MeshoptDecoder.ready; const io = new NodeIO().registerExtensions(ALL_EXTENSIONS).registerDependencies({ "meshopt.decoder": MeshoptDecoder });
const d = await io.read(process.argv[2]); const r = d.getRoot(); const S = r.listScenes()[0];
for (const n of r.listNodes()) { const x = n.getExtension("EXT_mesh_gpu_instancing"); if (!x) continue; const g = (k) => x.getAttribute(k); const T = g("TRANSLATION"), R = g("ROTATION"), E = g("SCALE"), C = g("_COLOR_0"), c = (T || R).getCount(); const el = (a, i, d) => a ? a.getElement(i, []) : d;
  for (let i = 0; i < c; i++) { const h = d.createNode(n.getName() + "." + i).setMesh(n.getMesh()).setTranslation(el(T, i, [0, 0, 0])).setRotation(el(R, i, [0, 0, 0, 1])).setScale(el(E, i, [1, 1, 1])); if (C) h.setExtras({ tinte: el(C, i) }); n.addChild(h); } n.setMesh(null); n.setExtension("EXT_mesh_gpu_instancing", null); }
for (const e of r.listExtensionsUsed()) if (["EXT_meshopt_compression", "EXT_mesh_gpu_instancing"].includes(e.extensionName)) e.dispose();
await io.write(process.argv[3], d);
