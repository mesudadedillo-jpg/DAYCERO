/* ==========================================================
   Paseo — caminar por dentro de un escenario (lo usa js/taller3d.js)
   - Por dónde se puede pasar lo dice js/mapa3d.js.
   - Paseo: arrastrar voltea la cabeza, tocar el piso camina hasta ahí rodeando los muebles.
     Los infectados voltean a verte; en cuanto caminas, los que están cerca te siguen, y si te alcanzan, golpean.
     A la tercera, se va a negro y todo empieza otra vez desde donde entraste.
   Todo en metros; el piso del lugar está a la altura y0.
   ========================================================== */
import * as THREE from "three";
import { CELDA, LEJOS, mapaDePiso } from "./mapa3d.js";

const OJOS = 1.6, PASO = 2.3;        // PASO = metros por segundo de quien camina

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
