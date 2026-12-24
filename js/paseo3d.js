/* ==========================================================
   Paseo — caminar por dentro de un escenario (lo usa js/taller3d.js)
   - mapaDePiso(): dibuja el escenario visto desde arriba en cuadritos de 25 cm y marca por dónde se puede caminar.
   - Paseo: arrastrar voltea la cabeza, tocar el piso camina hasta ahí rodeando los muebles.
     Los infectados voltean a verte; en cuanto caminas, los que están cerca te siguen, y si te alcanzan, golpean.
     A la tercera, se va a negro y todo empieza otra vez desde donde entraste.
   Todo en metros; el piso del lugar está a la altura y0.
   ========================================================== */
import * as THREE from "three";

const CELDA = 0.25, OJOS = 1.6, PASO = 2.3;        // PASO = metros por segundo de quien camina
const VECINOS = [[1, 0, 1], [-1, 0, 1], [0, 1, 1], [0, -1, 1], [1, 1, 1.42], [1, -1, 1.42], [-1, 1, 1.42], [-1, -1, 1.42]];
const LEJOS = 1e6;

/* ---------- el mapa ---------- */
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
  const piso = new Uint8Array(nx * nz), topa = new Uint8Array(nx * nz);

  const pinta = (V, I) => {
    for (let t = 0; t < I.length; t += 3) {
      const a = I[t] * 3, b = I[t + 1] * 3, c = I[t + 2] * 3;
      const ay = V[a + 1], by = V[b + 1], cy = V[c + 1];
      if (Math.max(ay, by, cy) < y0 - 0.14 || Math.min(ay, by, cy) > y0 + 1.45) continue;
      const ux = V[b] - V[a], uy = by - ay, uz = V[b + 2] - V[a + 2], vx = V[c] - V[a], vy = cy - ay, vz = V[c + 2] - V[a + 2];
      const ny = uz * vx - ux * vz, l = Math.hypot(uy * vz - uz * vy, ny, ux * vy - uy * vx);
      const plano = l > 0 && Math.abs(ny) / l > 0.6;
      const largo = Math.max(Math.hypot(ux, uy, uz), Math.hypot(vx, vy, vz), Math.hypot(ux - vx, uy - vy, uz - vz));
      const n = Math.max(1, Math.min(400, Math.ceil(largo / (CELDA * 0.45))));
      for (let i = 0; i <= n; i++) {
        for (let j = 0; j <= n - i; j++) {
          const p = i / n, q = j / n, y = ay + uy * p + vy * q;
          const enPiso = plano && Math.abs(y - y0) < 0.13, estorba = y > y0 + 0.27 && y < y0 + 1.45;
          if (!enPiso && !estorba) continue;
          const cx = ((V[a] + ux * p + vx * q - x0) / CELDA) | 0, cz = ((V[a + 2] + uz * p + vz * q - z0) / CELDA) | 0;
          if (cx < 0 || cz < 0 || cx >= nx || cz >= nz) continue;
          if (estorba) topa[cz * nx + cx] = 1; else piso[cz * nx + cx] = 1;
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
  return new Mapa({ libre, nx, nz, x0, z0 });
}

class Mapa {
  constructor(d) { Object.assign(this, d); this.lejos = new Float32Array(this.nx * this.nz).fill(LEJOS); }
  celda(x, z) {
    const cx = ((x - this.x0) / CELDA) | 0, cz = ((z - this.z0) / CELDA) | 0;
    return cx < 0 || cz < 0 || cx >= this.nx || cz >= this.nz ? -1 : cz * this.nx + cx;
  }
  centro(c) { return [this.x0 + ((c % this.nx) + 0.5) * CELDA, this.z0 + (((c / this.nx) | 0) + 0.5) * CELDA]; }
  pasa(x, z) { const c = this.celda(x, z); return c >= 0 && this.libre[c] === 1; }
  /* el cuadrito libre más cercano a un punto (si ya está libre, el mismo) */
  cerca(x, z, radio = 14, sirve = (c) => this.libre[c]) {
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
  /* cuántos metros de camino hay de cada cuadrito al punto (x, z), hasta `tope` metros */
  mide(x, z, tope = 14, salida = this.lejos) {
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
          const v = d + k;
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
    const medida = this.mide(bx, bz, 60, new Float32Array(this.nx * this.nz));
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

/* ---------- caminar y que te sigan ---------- */
export class Paseo {
  /* o = { modelo, camara, control, lienzo, ignora(malla), gente() -> lista, golpe(cuantos), negro() } */
  constructor(o) {
    Object.assign(this, o);
    this.ruta = []; this.anda = 0; this.ruido = false; this.golpes = 0; this.suelta = 0; this.v = new THREE.Vector3(); this.rayo = new THREE.Raycaster();
    let abajo = null;
    this.alBajar = (e) => { abajo = e.isPrimary ? { x: e.clientX, y: e.clientY, t: performance.now() } : null; };
    this.alSubir = (e) => {
      const a = abajo; abajo = null;
      if (a && e.isPrimary && performance.now() - a.t < 400 && Math.hypot(e.clientX - a.x, e.clientY - a.y) < 9) this.toca(e.clientX, e.clientY);
    };
    this.lienzo.addEventListener("pointerdown", this.alBajar);
    this.lienzo.addEventListener("pointerup", this.alSubir);
  }
  termina() {
    this.lienzo.removeEventListener("pointerdown", this.alBajar);
    this.lienzo.removeEventListener("pointerup", this.alSubir);
    this.gente().forEach((g) => this.calma(g));
  }
  /* pararse en un punto: x, y de los ojos, z */
  entra(p) {
    this.inicio = p; this.ruta = []; this.bamboleo = 0; this.golpes = 0; this.ruido = false;
    const y0 = p[1] - OJOS;
    if (this.y0 === undefined || Math.abs(this.y0 - y0) > 0.2) { this.y0 = y0; this.mapa = mapaDePiso(this.modelo, y0, this.ignora); }
    this.mapa.lejos.fill(LEJOS); this.aqui = -2;
    this.gente().forEach((g) => this.calma(g));
  }
  mueve(dx, dy, dz) { this.camara.position.x += dx; this.camara.position.y += dy; this.camara.position.z += dz; this.control.target.x += dx; this.control.target.y += dy; this.control.target.z += dz; }

  toca(x, y) {
    const r = this.lienzo.getBoundingClientRect(), c = this.camara.position;
    this.rayo.setFromCamera({ x: (x - r.left) / r.width * 2 - 1, y: 1 - (y - r.top) / r.height * 2 }, this.camara);
    const d = this.rayo.ray.direction, plano = Math.hypot(d.x, d.z) || 1;
    // el dedo señala un punto del piso; si apunta a la pared o arriba, se camina hacia allá unos pasos
    const hasta = d.y < -0.06 ? Math.min((c.y - this.y0) / -d.y * plano, 12) : 4;
    let bx = c.x, bz = c.z;
    for (let s = CELDA; s <= hasta; s += CELDA / 2) {
      const px = c.x + d.x / plano * s, pz = c.z + d.z / plano * s;
      if (this.mapa.celda(px, pz) < 0) break;
      if (this.mapa.pasa(px, pz)) { bx = px; bz = pz; }
    }
    if (Math.hypot(bx - c.x, bz - c.z) < 0.2) return;
    this.ruta = this.mapa.camino(c.x, c.z, bx, bz);
    if (this.ruta.length) this.ruido = true;        // los pasos se oyen
  }

  cuadro(dt) {
    const c = this.camara.position;
    // caminar
    if (this.ruta.length) {
      this.anda = Math.min(1, this.anda + dt * 4);
      let falta = PASO * this.anda * dt;
      while (falta > 0 && this.ruta.length) {
        const [x, z] = this.ruta[0], d = Math.hypot(x - c.x, z - c.z);
        if (d <= falta) { this.mueve(x - c.x, 0, z - c.z); falta -= d; this.ruta.shift(); }
        else { this.mueve((x - c.x) / d * falta, 0, (z - c.z) / d * falta); falta = 0; }
      }
      this.bamboleo += dt * 8.6;
    } else this.anda = 0;
    const alto = this.y0 + OJOS + Math.sin(this.bamboleo) * 0.022 * this.anda;
    this.mueve(0, (alto - c.y) * Math.min(1, dt * 14), 0);

    const G = this.gente();
    if (!G.length || this.suelta) return;
    if (this.ruido) { const k = this.mapa.celda(c.x, c.z); if (k !== this.aqui) { this.aqui = k; this.mapa.mide(c.x, c.z); } }
    for (const g of G) this.vive(g, dt, G);
  }

  /* ---------- lo que hace cada infectado ---------- */
  pon(g, nombre, fundido = 0.35, sola = false) {
    const clip = g.clips[nombre];
    if (!clip) return null;
    const a = g.mz.clipAction(clip);
    if (g.accion === a && !sola) return a;
    if (g.accion && g.accion !== a) g.accion.fadeOut(fundido);
    a.reset(); a.setLoop(sola ? THREE.LoopOnce : THREE.LoopRepeat, Infinity); a.clampWhenFinished = sola;
    a.fadeIn(fundido).play();
    g.accion = a;
    return a;
  }
  calma(g) {
    if (!g.estado || g.estado === "quieto") { g.estado = "quieto"; return; }
    g.estado = "quieto"; g.caja.position.fromArray(g.en); g.caja.rotation.y = g.giro; this.pon(g, g.anim, 0.2);
  }
  voltea(g, hacia, dt, rapidez) {
    let f = (hacia - g.caja.rotation.y) % (Math.PI * 2);
    if (f > Math.PI) f -= Math.PI * 2; else if (f < -Math.PI) f += Math.PI * 2;
    g.caja.rotation.y += Math.sign(f) * Math.min(Math.abs(f), dt * rapidez);
    return Math.abs(f);
  }
  vive(g, dt, G) {
    const c = this.camara.position, p = g.caja.position, dx = c.x - p.x, dz = c.z - p.z, d = Math.hypot(dx, dz), frente = Math.atan2(dx, dz);
    g.estado = g.estado || "quieto";
    if (g.fijo || Math.abs(p.y - this.y0) > 0.3) {          // colgado del techo, en la escalera o trepando: a lo suyo
      return;
    }
    const camino = this.ruido ? this.mapa.lejos[this.mapa.cerca(p.x, p.z, 4)] * CELDA : Infinity;

    if (g.estado === "quieto") {
      if (g.mira && d < 10.5) this.voltea(g, frente, dt, 0.55);
      if (camino < 8.5) { g.estado = "alerta"; g.reloj = 0.25 + (g.n % 5) * 0.33; }
      return;
    }
    if (g.estado === "alerta") {                            // deja lo que hacía, se endereza y voltea
      this.pon(g, "reposo", 0.7);
      this.voltea(g, frente, dt, 1.6);
      if ((g.reloj -= dt) <= 0) g.estado = "sigue";
      return;
    }
    if (g.estado === "sigue") {
      if (d < 1.35) { g.estado = "golpea"; const a = this.pon(g, "ataque", 0.15, true); g.dura = a ? a.getClip().duration : 1; g.reloj = 0; g.dado = false; return; }
      const k = this.mapa.cerca(p.x, p.z, 6);
      if (k < 0 || this.mapa.lejos[k] >= LEJOS) { this.pon(g, "reposo"); this.voltea(g, frente, dt, 1); return; }
      // hacia dónde: derecho si no hay nada en medio; si no, unos cuadritos más adelante en el camino
      let hx = c.x, hz = c.z;
      if (!this.mapa.derecho(p.x, p.z, c.x, c.z)) { let q = k; for (let i = 0; i < 4; i++) q = this.mapa.sigue(q); [hx, hz] = this.mapa.centro(q); }
      const f = this.voltea(g, Math.atan2(hx - p.x, hz - p.z), dt, 2.8);
      this.pon(g, "caminar", 0.4);
      const v = g.rapidez * Math.max(0, Math.cos(f)) * dt, a = g.caja.rotation.y;
      let mx = Math.sin(a) * v, mz = Math.cos(a) * v;
      for (const o of G) {                                  // que no se encimen entre ellos
        if (o === g) continue;
        const ex = p.x - o.caja.position.x, ez = p.z - o.caja.position.z, e = Math.hypot(ex, ez);
        if (e < 0.75 && e > 0.001) { mx += ex / e * dt * 0.5; mz += ez / e * dt * 0.5; }
      }
      if (this.mapa.pasa(p.x + mx, p.z + mz)) { p.x += mx; p.z += mz; }
      else if (this.mapa.pasa(p.x + mx, p.z)) p.x += mx;
      else if (this.mapa.pasa(p.x, p.z + mz)) p.z += mz;
      else { const [qx, qz] = this.mapa.centro(k); p.x += (qx - p.x) * Math.min(1, dt * 4); p.z += (qz - p.z) * Math.min(1, dt * 4); }
      return;
    }
    // golpea: a media animación llega el golpe, si sigues ahí
    g.reloj += dt;
    if (g.reloj < g.dura * 0.4) this.voltea(g, frente, dt, 2.2);
    if (!g.dado && g.reloj > g.dura * 0.45) { g.dado = true; if (d < 1.75) this.alcanza(); }
    if (g.reloj > g.dura + 0.05) { g.estado = "alerta"; g.reloj = 0.5; }
  }
  alcanza() {
    this.golpes++;
    this.golpe(this.golpes);
    if (this.golpes < 3) return;
    this.ruta = [];
    this.negro();
    this.suelta = setTimeout(() => { this.suelta = 0; if (this.vuelve) this.vuelve(this.inicio); }, 1400);
  }
}
