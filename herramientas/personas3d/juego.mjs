// Versión para jugar en Roblox de un personaje: node juego.mjs entrada.glb salida.glb [normal|ligero]
// La cara y las manos se quedan con más triángulos que la ropa; al simplificar se cuidan la forma, las normales y las costuras de la textura.
// Todo lo que comparte textura cabe después en una sola malla de menos de 20 000 triángulos (a_roblox.py las junta), más el cabello aparte.
import { NodeIO } from "@gltf-transform/core"; import { ALL_EXTENSIONS } from "@gltf-transform/extensions"; import { weld, prune, dedup } from "@gltf-transform/functions"; import { MeshoptDecoder, MeshoptSimplifier as S } from "meshoptimizer";
const [ent, sal, clase = "normal"] = process.argv.slice(2); await MeshoptDecoder.ready; await S.ready; S.useExperimentalFeatures = true;
const TOPES = { normal: { cuerpo: 7800, ropa: 9200, objetos: 2700, pelo: 4600, vidrio: 300, mano: 1100, mano_izq: 700 }, ligero: { cuerpo: 4000, ropa: 4200, objetos: 1000, pelo: 1800, vidrio: 120, mano: 400, mano_izq: 300 } }[clase];
const io = new NodeIO().registerExtensions(ALL_EXTENSIONS).registerDependencies({ "meshopt.decoder": MeshoptDecoder }); const doc = await io.read(ent), R = doc.getRoot();
for (const n of R.listNodes()) if (n.getMesh() && /^fx/i.test(n.getName() + n.getMesh().getName())) { const m = n.getMesh(); n.setMesh(null); m.dispose(); }
for (const a of R.listAnimations()) a.dispose();
await doc.transform(prune({ keepLeaves: true }), dedup(), weld());
const clasede = (n) => /^cuerpo/.test(n) ? "cuerpo" : /^pelo/.test(n) ? "pelo" : /^objetos/.test(n) ? "objetos" : /^vidrio/.test(n) ? "vidrio" : /^mano/.test(n) ? n : "ropa";
// donde la tela es doble (capuchas, solapas, correas) al simplificar el forro se asoma: las dos capas se apartan un poco entre sí
function separa(P, N, gordo = .0012, lejos = .016, cuanto = .0024) {
  const n = P.getCount(), a = P.getArray().slice(), b = N.getArray(), G = new Map(), K = (x, y, z) => Math.floor(x / lejos) * 73856093 ^ Math.floor(y / lejos) * 19349663 ^ Math.floor(z / lejos) * 83492791, v = [];
  for (let i = 0; i < n; i++) { const k = K(a[i * 3], a[i * 3 + 1], a[i * 3 + 2]); (G.get(k) || G.set(k, []).get(k)).push(i); }
  for (let i = 0; i < n; i++) {
    const [x, y, z] = [a[i * 3], a[i * 3 + 1], a[i * 3 + 2]], [p, q, r] = [b[i * 3], b[i * 3 + 1], b[i * 3 + 2]]; let si = false;
    for (let u = -1; u < 2 && !si; u++) for (let w = -1; w < 2 && !si; w++) for (let o = -1; o < 2 && !si; o++) for (const e of G.get(K(x + u * lejos, y + w * lejos, z + o * lejos)) || []) {
      const dx = a[e * 3] - x, dy = a[e * 3 + 1] - y, dz = a[e * 3 + 2] - z, d = dx * p + dy * q + dz * r, t = dx * dx + dy * dy + dz * dz;
      if (t < lejos * lejos && d < -gordo && d * d > t * .55 && b[e * 3] * p + b[e * 3 + 1] * q + b[e * 3 + 2] * r < -.45) { si = true; break; }
    }
    if (si) P.setElement(i, [x + p * cuanto, y + q * cuanto, z + r * cuanto]);
  }
}
const M = R.listMeshes(), suma = {}; for (const m of M) for (const p of m.listPrimitives()) suma[clasede(m.getName())] = (suma[clasede(m.getName())] || 0) + p.getIndices().getCount() / 3;
const huesos = R.listSkins()[0].listJoints().map((j) => j.getName()); let total = 0;
for (const m of M) for (const p of m.listPrimitives()) {
  const c = clasede(m.getName()), k = Math.min(1, TOPES[c] / suma[c]), I = new Uint32Array(p.getIndices().getArray()), P = p.getAttribute("POSITION"), N = p.getAttribute("NORMAL"), U = p.getAttribute("TEXCOORD_0"), J = p.getAttribute("JOINTS_0"), W = p.getAttribute("WEIGHTS_0"), n = P.getCount();
  if (k < 1) {
    const pos = new Float32Array(n * 3), at = new Float32Array(n * 5), v = [];
    // la cara pesa el triple y las manos el doble: ahí se nota más si se pierde redondez
    for (let i = 0; i < n; i++) { P.getElement(i, v); pos.set(v.slice(0, 3), i * 3); N.getElement(i, v); let f = 1; if (c === "cuerpo") { const j = J.getElement(i, []), w = W.getElement(i, []); let b = 0; for (let q = 1; q < 4; q++) if (w[q] > w[b]) b = q; const h = huesos[j[b]]; f = /Head|Mandibula|Lengua/.test(h) ? 3 : /Hand/.test(h) ? 1.8 : 1; } at.set([v[0] * f, v[1] * f, v[2] * f], i * 5); if (U) { U.getElement(i, v); at[i * 5 + 3] = v[0]; at[i * 5 + 4] = v[1]; } }
    const [nuevo] = S.simplifyWithAttributes(I, pos, 3, at, 5, [.35, .35, .35, .6, .6], null, Math.floor(I.length / 3 * k) * 3, 1, ["Prune"]);
    p.getIndices().setArray(nuevo);
  }
  if (k < .9 && c === "ropa") separa(P, N); else if (k < .9 && c === "objetos") separa(P, N, .0045, .018, .002);   // los lentes y el gafete son delgados: esos no
  total += p.getIndices().getCount() / 3;
}
await doc.transform(prune({ keepLeaves: true })); await io.write(sal, doc);
console.log(sal.split("/").pop(), clase, Object.entries(suma).map(([k, v]) => k + " " + v).join(", "), "->", total, "triángulos");
