/* ==========================================================
   Proponer — dónde poner barricadas, extintor, trampa, casilleros… en un escenario que todavía no tiene lista en juego/lugares.json
   Busca puertas y pasos angostos para las barricadas, paredes derechas para lo que va colgado o recargado, y piso libre para la trampa.
   Sirve de borrador: se revisa y se guarda en lugares.json.
   ========================================================== */
import * as THREE from "three";
import { CELDA, LEJOS } from "../mapa3d.js";
import { ESPALDA } from "./entorno.js";

export const EN_PARED = [["extintor", 0.95, 3, 16], ["capsula", 0, 6, 24], ["lockers", 0, 5, 24], ["expendedora", 0, 5, 26], ["camara", 2.35, 4, 24], ["quiste", 0, 9, 34]];

export function proponer(j) {
  const M = j.mapa, A = j.alcanza, L = [], U = [], nx = M.nx, rayo = new THREE.Raycaster(), o = new THREE.Vector3(), d = new THREE.Vector3();
  const lejos = (x, z, m) => U.every((u) => Math.hypot(u.x - x, u.z - z) > m), pon = (x, z) => U.push({ x, z });
  pon(j.punto[0], j.punto[2]);
  const bien = (c) => c >= 0 && M.libre[c] && A[c] < LEJOS;

  // pasos angostos entre dos muros
  const P = [];
  for (let c = 0; c < M.libre.length; c++) {
    if (!bien(c) || A[c] * CELDA < 3 || A[c] * CELDA > 26) continue;
    for (const [s, f, g] of [[1, nx, 0], [nx, 1, 90]]) {                 // s = a lo ancho, f = a lo largo
      let a = 0, b = 0; while (a < 9 && !M.muro[c - (a + 1) * s]) a++; while (b < 9 && !M.muro[c + (b + 1) * s]) b++;
      const w = (a + b + 1) * CELDA; if (a > 8 || b > 8 || w > 2.7 || w < 0.9 || Math.abs(a - b) > 1) continue;
      let k = 0; for (let i = 1; i <= 7; i++) k += (bien(c + i * f) ? 1 : 0) + (bien(c - i * f) ? 1 : 0); if (k < 13) continue;
      // es puerta si a los lados se abre
      let abre = 0; for (const q of [c + 5 * f, c - 5 * f]) { let w2 = 0; for (let i = -8; i <= 8; i++) if (!M.muro[q + i * s]) w2++; if (w2 * CELDA > w + 1) abre++; }
      const [x, z] = M.centro(c); P.push({ x: x + (b - a) * CELDA / 2 * (s === 1 ? 1 : 0), z: z + (b - a) * CELDA / 2 * (s === 1 ? 0 : 1), g, w, n: abre * 3 - w - Math.abs(A[c] * CELDA - 7) * 0.05 });
    }
  }
  P.sort((a, b) => b.n - a.n); let n = 0;
  for (const q of P) if (n < 3 && lejos(q.x, q.z, 3.5)) { n++; pon(q.x, q.z); L.push(["barricada", +q.x.toFixed(2), +q.z.toFixed(2), q.g, { puesta: n === 2 }]); }

  // paredes derechas con lugar enfrente
  const W = [];
  for (let c = 0; c < M.libre.length; c += 2) {
    if (!bien(c)) continue;
    for (const f of [1, -1, nx, -nx]) {
      const s = Math.abs(f) === 1 ? nx : 1; let k = 1; while (k < 5 && !M.muro[c + k * f]) k++; if (k > 3) continue;
      let ok = true; for (let i = -3; i <= 3 && ok; i++) { if (!M.muro[c + k * f + i * s] || M.muro[c + (k - 1) * f + i * s]) ok = false; } if (!ok) continue;
      for (let i = 0; i < 5 && ok; i++) for (let l = -1; l <= 1; l++) if (!M.libre[c - i * f + l * s]) ok = false; if (!ok) continue;
      const [x, z] = M.centro(c); W.push({ x, z, dx: f === 1 ? 1 : f === -1 ? -1 : 0, dz: f === nx ? 1 : f === -nx ? -1 : 0, m: A[c] * CELDA, r: Math.abs(Math.sin(c * 12.9898) * 43758.5) % 1 });
    }
  }
  for (const [t, y, min, max] of EN_PARED) {
    const g = j.objetos && j.objetos[j.R.entorno[t].modelo]; if (!g) continue;
    const medio = (min + max) / 2;
    for (const q of W.filter((w) => w.m > min && w.m < max && lejos(w.x, w.z, 2.6)).sort((a, b) => Math.abs(a.m - medio) * 0.12 + a.r - Math.abs(b.m - medio) * 0.12 - b.r).slice(0, 40)) {
      // la pared de verdad, con un rayo a cada lado: que esté plana
      d.set(q.dx, 0, q.dz); const R = [-0.45, 0, 0.45].map((l) => { o.set(q.x + q.dz * l, j.y0 + (y ? y + 0.3 : 1), q.z + q.dx * l); rayo.set(o, d); rayo.far = 1.4; const h = rayo.intersectObject(j.modelo, true).find((k) => k.object.visible); return h ? h.distance : 9; });
      if (Math.max(...R) > 1.3 || Math.max(...R) - Math.min(...R) > 0.04) continue;
      const x = q.x + q.dx * (R[1] - ESPALDA[t]), z = q.z + q.dz * (R[1] - ESPALDA[t]); L.push([t, +x.toFixed(3), +z.toFixed(3), Math.round(Math.atan2(-q.dx, -q.dz) * 180 / Math.PI), y ? { y } : {}]); pon(q.x, q.z); break;
    }
  }
  // la trampa, en piso libre y a la pasada
  for (let i = 0; i < 400; i++) { const q = j.lugarLibre({ x: j.punto[0], z: j.punto[2] }, 3.5, 9); if (!q || !lejos(q.x, q.z, 2)) continue; const c = M.celda(q.x, q.z); let ok = true; for (let a = -2; a <= 2 && ok; a++) for (let b = -2; b <= 2; b++) if (!M.libre[c + a * nx + b]) ok = false; if (ok) { const [x, z] = M.centro(c); L.push(["trampa", +x.toFixed(2), +z.toFixed(2), 0, {}]); break; } }
  return L;
}
