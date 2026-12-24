// junta en pocos bloques los datos ya comprimidos con meshopt (el JSON pesa mucho menos y se comprime mejor). Uso: node juntar.mjs archivo.glb...
import fs from "node:fs"; import { MeshoptDecoder, MeshoptEncoder } from "meshoptimizer"; await MeshoptDecoder.ready; await MeshoptEncoder.ready;
export function juntar(ruta) {
  const b = fs.readFileSync(ruta), n = b.readUInt32LE(12), j = JSON.parse(b.subarray(20, 20 + n)), bin = b.subarray(28 + n), X = "EXT_meshopt_compression"; if (j.bufferViews.length < 24 + (j.images || []).length) return b.length;
  const G = new Map(), usado = new Set(j.accessors.map((a) => a.bufferView)), sale = [], pon = (d) => { const o = sale.reduce((s, x) => s + x.length, 0), r = (4 - d.length % 4) % 4; sale.push(d); if (r) sale.push(new Uint8Array(r)); return o; };
  const bv = [], mapa = {};
  j.bufferViews.forEach((v, i) => {
    const e = v.extensions?.[X]; if (!e) { mapa[i] = [bv.length, 0]; bv.push({ buffer: 0, byteOffset: pon(bin.subarray(v.byteOffset, v.byteOffset + v.byteLength)), byteLength: v.byteLength }); return; }
    const k = [e.mode, e.filter || "NONE", e.byteStride, v.target || 0, v.byteStride || 0].join("|"), d = new Uint8Array(e.count * e.byteStride); MeshoptDecoder.decodeGltfBuffer(d, e.count, e.byteStride, bin.subarray(e.byteOffset, e.byteOffset + e.byteLength), e.mode, "NONE");
    if (!G.has(k)) G.set(k, []); G.get(k).push([i, d, e, v]);
  });
  let falso = 0;
  for (const L of G.values()) {
    const { mode, filter, byteStride } = L[0][2], tot = L.reduce((s, x) => s + x[1].length, 0), D = new Uint8Array(tot); let o = 0; for (const [i, d] of L) { D.set(d, o); mapa[i] = [bv.length, o]; o += d.length; }
    const c = tot / byteStride, z = MeshoptEncoder.encodeGltfBuffer(D, c, byteStride, mode), ext = { buffer: 0, byteOffset: pon(z), byteLength: z.length, mode, byteStride, count: c }; if (filter && filter !== "NONE") ext.filter = filter;
    const v = { buffer: 1, byteOffset: falso, byteLength: tot, extensions: { [X]: ext } }; if (L[0][3].target) v.target = L[0][3].target; if (L[0][3].byteStride) v.byteStride = L[0][3].byteStride; falso += Math.ceil(tot / 4) * 4; bv.push(v);
  }
  for (const a of j.accessors) { const [k, o] = mapa[a.bufferView]; a.bufferView = k; if (o + (a.byteOffset || 0)) a.byteOffset = o + (a.byteOffset || 0); else delete a.byteOffset; if (!a.normalized) delete a.normalized; }
  for (const i of j.images || []) i.bufferView = mapa[i.bufferView][0];
  const corto = (x) => Array.isArray(x) ? x.map(corto) : x && typeof x === "object" ? Object.fromEntries(Object.entries(x).map(([k, v]) => [k, corto(v)])) : typeof x === "number" && !Number.isInteger(x) ? +x.toPrecision(7) : x;
  j.nodes = corto(j.nodes); j.materials = corto(j.materials); for (const m of j.meshes) for (const p of m.primitives) if (p.mode === 4) delete p.mode;
  const lar = sale.reduce((s, x) => s + x.length, 0); j.bufferViews = bv; j.buffers = [{ byteLength: lar }, { byteLength: falso, extensions: { [X]: { fallback: true } } }];
  let t = Buffer.from(JSON.stringify(j)); t = Buffer.concat([t, Buffer.alloc((4 - t.length % 4) % 4, 32)]); const c = Buffer.alloc(20); c.write("glTF"); c.writeUInt32LE(2, 4); c.writeUInt32LE(28 + t.length + lar, 8); c.writeUInt32LE(t.length, 12); c.write("JSON", 16); const q = Buffer.alloc(8); q.writeUInt32LE(lar); q.write("BIN\0", 4);
  const s = Buffer.concat([c, t, q, ...sale.map((x) => Buffer.from(x.buffer, x.byteOffset, x.byteLength))]); fs.writeFileSync(ruta, s); return s.length;
}
if (process.argv[1].endsWith("juntar.mjs")) for (const f of process.argv.slice(2)) { const a = fs.statSync(f).size; console.log(f.split("/").slice(-2).join("/"), (a / 1024).toFixed(0), "->", (juntar(f) / 1024).toFixed(0), "KB"); }
