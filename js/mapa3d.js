/* ==========================================================
   Mapa — por dónde se puede caminar en un escenario (lo usan js/paseo3d.js y js/juego/)
   mapaDePiso() dibuja el escenario visto desde arriba en cuadritos de 25 cm:
     libre  hay piso y nada estorba
     muro   algo tapa a la altura de los ojos (paredes, casilleros): no se ve ni pasa nada a través
     tapa   lo que se pone y se quita jugando (barricadas): el número dice cuál es; 0 = nada
   Todo en metros; el piso del lugar está a la altura y0.
   ========================================================== */
import * as THREE from "three";

export const CELDA = 0.25, LEJOS = 1e6;
const VECINOS = [[1, 0, 1], [-1, 0, 1], [0, 1, 1], [0, -1, 1], [1, 1, 1.42], [1, -1, 1.42], [-1, 1, 1.42], [-1, -1, 1.42]];

export function mapaDePiso(modelo, y0, seIgnora) {
  modelo.updateMatrixWorld(true);
  const mallas = [], caja = new THREE.Box3(), M = new THREE.Matrix4();
  modelo.traverse((x) => {
    if (!x.isMesh || !x.visible || x.name.startsWith("fx") || (seIgnora && seIgnora(x))) return;
    mallas.push(x);
    caja.expandByObject(x);
  });
  const x0 = caja.min.x - CELDA, z0 = caja.min.z - CELDA;
  const nx = Math.min(900, Math.ceil((caja.max.x - x0) / CELDA) + 2), nz = Math.min(900, Math.ceil((caja.max.z - z0) / CELDA) + 2);
  const piso = new Uint8Array(nx * nz), topa = new Uint8Array(nx * nz), muro = new Uint8Array(nx * nz);

  const pinta = (V, I) => {
    for (let t = 0; t < I.length; t += 3) {
      const a = I[t] * 3, b = I[t + 1] * 3, c = I[t + 2] * 3;
      const ay = V[a + 1], by = V[b + 1], cy = V[c + 1];
      if (Math.max(ay, by, cy) < y0 - 0.14 || Math.min(ay, by, cy) > y0 + 1.95) continue;
      const ux = V[b] - V[a], uy = by - ay, uz = V[b + 2] - V[a + 2], vx = V[c] - V[a], vy = cy - ay, vz = V[c + 2] - V[a + 2];
      const ny = uz * vx - ux * vz, l = Math.hypot(uy * vz - uz * vy, ny, ux * vy - uy * vx);
      const plano = l > 0 && Math.abs(ny) / l > 0.6;
      const largo = Math.max(Math.hypot(ux, uy, uz), Math.hypot(vx, vy, vz), Math.hypot(ux - vx, uy - vy, uz - vz));
      const n = Math.max(1, Math.min(400, Math.ceil(largo / (CELDA * 0.45))));
      for (let i = 0; i <= n; i++) {
        for (let j = 0; j <= n - i; j++) {
          const p = i / n, q = j / n, y = ay + uy * p + vy * q;
          const enPiso = plano && Math.abs(y - y0) < 0.13, estorba = y > y0 + 0.27 && y < y0 + 1.45, tapa = y > y0 + 1.3 && y < y0 + 1.95;
          if (!enPiso && !estorba && !tapa) continue;
          const cx = ((V[a] + ux * p + vx * q - x0) / CELDA) | 0, cz = ((V[a + 2] + uz * p + vz * q - z0) / CELDA) | 0;
          if (cx < 0 || cz < 0 || cx >= nx || cz >= nz) continue;
          const c = cz * nx + cx;
          if (tapa) muro[c] = 1;
          if (estorba) topa[c] = 1; else if (enPiso) piso[c] = 1;
        }
      }
    }
  };

  const p = new THREE.Vector3();
  for (const x of mallas) {
    const at = x.geometry.attributes.position, n = at.count, idx = x.geometry.index;
    const I = idx ? idx.array : Uint32Array.from({ length: n }, (_, i) => i);
    for (let k = 0; k < (x.isInstancedMesh ? x.count : 1); k++) {
      if (x.isInstancedMesh) { x.getMatrixAt(k, M); M.premultiply(x.matrixWorld); } else M.copy(x.matrixWorld);
      const V = new Float32Array(n * 3);
      for (let i = 0; i < n; i++) { p.fromBufferAttribute(at, i).applyMatrix4(M); V[i * 3] = p.x; V[i * 3 + 1] = p.y; V[i * 3 + 2] = p.z; }
      pinta(V, I);
    }
  }

  // se deja un cuadrito libre alrededor de cada estorbo para no atravesarlo con los hombros
  const libre = new Uint8Array(nx * nz);
  for (let z = 1; z < nz - 1; z++) {
    for (let x = 1; x < nx - 1; x++) {
      const c = z * nx + x;
      if (!piso[c]) continue;
      let ok = 1;
      for (let dz = -1; dz <= 1 && ok; dz++) for (let dx = -1; dx <= 1; dx++) if (topa[c + dz * nx + dx]) { ok = 0; break; }
      libre[c] = ok;
    }
  }
  return new Mapa({ libre, muro, tapa: new Uint8Array(nx * nz), nx, nz, x0, z0 });
}

export class Mapa {
  constructor(d) { Object.assign(this, d); this.lejos = new Float32Array(this.nx * this.nz).fill(LEJOS); }
  celda(x, z) {
    const cx = ((x - this.x0) / CELDA) | 0, cz = ((z - this.z0) / CELDA) | 0;
    return cx < 0 || cz < 0 || cx >= this.nx || cz >= this.nz ? -1 : cz * this.nx + cx;
  }
  centro(c) { return [this.x0 + ((c % this.nx) + 0.5) * CELDA, this.z0 + (((c / this.nx) | 0) + 0.5) * CELDA]; }
  pasa(x, z) { const c = this.celda(x, z); return c >= 0 && this.libre[c] === 1 && !this.tapa[c]; }
  /* desde a hacia b, cuántos metros se avanza antes de topar con un muro (o la distancia completa si no hay) */
  hastaMuro(ax, az, bx, bz) {
    const d = Math.hypot(bx - ax, bz - az), n = Math.ceil(d / (CELDA * 0.4));
    for (let i = 1; i <= n; i++) { const c = this.celda(ax + (bx - ax) * i / n, az + (bz - az) * i / n); if (c < 0 || this.muro[c]) return d * (i - 1) / n; }
    return d;
  }
  ve(ax, az, bx, bz) { return this.hastaMuro(ax, az, bx, bz) >= Math.hypot(bx - ax, bz - az) - 0.3; }
  /* algo fijo que no venía en el escenario (una máquina, unos casilleros): ya no se pasa por ahí, y si es alto tampoco se ve a través */
  ocupa(x, z, giro, ancho, fondo, alto) {
    const s = Math.sin(giro), k = Math.cos(giro), R = Math.hypot(ancho, fondo) / 2 + 2 * CELDA;
    for (let dz = -R; dz <= R; dz += CELDA / 2) for (let dx = -R; dx <= R; dx += CELDA / 2) {
      const a = Math.abs(dx * k - dz * s) - ancho / 2, b = Math.abs(dx * s + dz * k) - fondo / 2, c = this.celda(x + dx, z + dz);
      if (c < 0) continue;
      if (a < 0.16 && b < 0.16) this.libre[c] = 0;
      if (alto && a < -0.05 && b < -0.05) this.muro[c] = 1;
    }
  }
  /* pone (id > 0) o quita (id = 0) algo que tapa el paso: un rectángulo girado, de ancho x fondo metros */
  tapar(x, z, giro, ancho, fondo, id) {
    const s = Math.sin(giro), k = Math.cos(giro), R = Math.hypot(ancho, fondo) / 2 + CELDA, L = [];
    for (let dz = -R; dz <= R; dz += CELDA / 2) for (let dx = -R; dx <= R; dx += CELDA / 2) {
      if (Math.abs(dx * k - dz * s) > ancho / 2 || Math.abs(dx * s + dz * k) > fondo / 2) continue;
      const c = this.celda(x + dx, z + dz);
      if (c >= 0 && this.tapa[c] !== id) { this.tapa[c] = id; L.push(c); }
    }
    return L;
  }
  /* el cuadrito libre más cercano a un punto (si ya está libre, el mismo) */
  cerca(x, z, radio = 14, sirve = (c) => this.libre[c] && !this.tapa[c]) {
    const cx = ((x - this.x0) / CELDA) | 0, cz = ((z - this.z0) / CELDA) | 0;
    let mejor = -1, d0 = 1e9;
    for (let r = 0; r <= radio && mejor < 0; r++) {
      for (let dz = -r; dz <= r; dz++) {
        for (let dx = -r; dx <= r; dx++) {
          if (Math.max(Math.abs(dx), Math.abs(dz)) !== r) continue;
          const a = cx + dx, b = cz + dz;
          if (a < 0 || b < 0 || a >= this.nx || b >= this.nz) continue;
          const c = b * this.nx + a, d = dx * dx + dz * dz;
          if (sirve(c) && d < d0) { d0 = d; mejor = c; }
        }
      }
    }
    return mejor;
  }
  /* ¿se puede ir derecho de un punto a otro? */
  derecho(ax, az, bx, bz) {
    const n = Math.ceil(Math.hypot(bx - ax, bz - az) / (CELDA * 0.4));
    for (let i = 0; i <= n; i++) if (!this.pasa(ax + (bx - ax) * i / n, az + (bz - az) * i / n)) return false;
    return true;
  }
  /* cuántos cuadritos de camino hay de cada lugar al punto (x, z), hasta `tope` metros. Lo que tapa el paso (barricadas) no deja
     pasar; con `rompe`, sí, pero cuesta esos metros de más: así solo van a romperla si rodear sale más largo */
  mide(x, z, tope = 14, salida = this.lejos, rompe = 0) {
    salida.fill(LEJOS);
    const c0 = this.cerca(x, z);
    if (c0 < 0) return salida;
    // por anillos de costo: con pasos de 1 y 1.42 cuadritos basta con una cubeta por cada medio cuadrito
    const cubetas = [[c0]], fin = Math.ceil(tope / CELDA * 2);
    salida[c0] = 0;
    for (let b = 0; b <= fin; b++) {
      const L = cubetas[b];
      if (!L) continue;
      for (const c of L) {
        const d = salida[c];
        if (((d * 2) | 0) !== b) continue;
        for (const [dx, dz, k] of VECINOS) {
          const e = c + dz * this.nx + dx;
          if (!this.libre[e] || (k > 1 && (!this.libre[c + dx] || !this.libre[c + dz * this.nx]))) continue;
          if (this.tapa[e] && !rompe) continue;
          const v = d + k + (this.tapa[e] && !this.tapa[c] ? rompe / CELDA : 0);
          if (v < salida[e] - 1e-4) { salida[e] = v; const q = (v * 2) | 0; (cubetas[q] = cubetas[q] || []).push(e); }
        }
      }
    }
    return salida;
  }
  /* baja por la medida anterior: el siguiente cuadrito hacia el destino */
  sigue(c, medida = this.lejos) {
    let mejor = c, d = medida[c];
    for (const [dx, dz, k] of VECINOS) {
      const e = c + dz * this.nx + dx;
      if (!this.libre[e] || (k > 1 && (!this.libre[c + dx] || !this.libre[c + dz * this.nx]))) continue;
      if (medida[e] < d - 1e-4) { d = medida[e]; mejor = e; }
    }
    return mejor;
  }
  /* camino de un punto a otro, con las vueltas necesarias y nada más */
  camino(ax, az, bx, bz) {
    const medida = this.mide(bx, bz, 60, this.otra || (this.otra = new Float32Array(this.nx * this.nz)));
    let c = this.cerca(ax, az, 8, (k) => this.libre[k] && medida[k] < LEJOS);
    if (c < 0) return [];
    const L = [this.centro(c)];
    for (let i = 0; i < 4000 && medida[c] > 0; i++) { const s = this.sigue(c, medida); if (s === c) break; c = s; L.push(this.centro(c)); }
    const R = [];
    let x = ax, z = az, i = 0;
    while (i < L.length) {
      let j = L.length - 1;
      while (j > i && !this.derecho(x, z, L[j][0], L[j][1])) j--;
      R.push(L[j]); [x, z] = L[j]; i = j + 1;
    }
    return R;
  }
}
