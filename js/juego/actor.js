/* ==========================================================
   Actor — lo que tienen en común personas e infectados: vida, estamina, moverse sin atravesar nada y hacer una cosa a la vez
     Actor -> Humano (humano.js)        -> cada héroe solo cambia sus habilidades
     Actor -> Infectado (infectado.js)  -> cada cepa y especial cambia sus números y sus habilidades
   Quien lo maneja (el jugador o su instinto) solo escribe en `quiere` hacia dónde ir y llama a sus acciones.
   Los números salen de juego/reglas.json.
   ========================================================== */
import { CELDA } from "../mapa3d.js";

export const PI2 = Math.PI * 2;
const MARCHAS = ["caminar", "trotar", "correr"], VELOCIDADES = { caminar: 1.3, trotar: 2.6, correr: 3.3 };
export const entre = (v, a, b) => Math.min(b, Math.max(a, v));
export function dif(a, b) { let f = (a - b) % PI2; if (f > Math.PI) f -= PI2; else if (f < -Math.PI) f += PI2; return f; }

export class Actor {
  constructor(j, id, reglas, cuerpo) {
    this.j = j; this.id = id; this.R = reglas; this.cuerpo = cuerpo; this.p = cuerpo.caja.position;
    this.nombre = reglas.nombre; this.vida = this.vidaMax = reglas.vida; this.estamina = this.estaminaMax = reglas.estamina;
    this.giro = 0; this.vx = this.vz = 0; this.ex = this.ez = 0;            // v = velocidad propia; e = empujones
    this.estado = "libre"; this.reloj = 0; this.haciendo = null; this.quiere = { x: 0, z: 0, correr: false };
    this.enfria = { golpe: 0, z: 0, x: 0, c: 0 }; this.efectos = {};         // efectos: nombre -> segundos que le quedan
    this.escudo = 0; this.cansancio = 0; this.descanso = 0; this.pisada = -1; this.marcha = null; this.despacio = 0.05; this.alto = 0; this.radio = reglas.tamano || 0.42; this.vivo = true;
    this.maneja = null; this.v = { x: 0, z: 0 };
  }
  get y0() { return this.j.y0; }
  coloca(x, z, giro = 0) { this.p.set(x, this.y0, z); this.giro = giro; this.cuerpo.caja.rotation.y = giro; this.vx = this.vz = this.ex = this.ez = 0; }
  lejosDe(o) { return Math.hypot(o.p.x - this.p.x, o.p.z - this.p.z); }
  hacia(o) { return Math.atan2(o.p.x - this.p.x, o.p.z - this.p.z); }
  /* ¿está frente a mí, dentro de ese ángulo (grados en total)? */
  enfrente(o, ang) { return Math.abs(dif(this.hacia(o), this.giro)) <= ang * Math.PI / 360; }
  ve(o) { return this.j.mapa.ve(this.p.x, this.p.z, o.p.x, o.p.z); }
  tiene(e) { return (this.efectos[e] || 0) > 0; }
  pon(e, s) { this.efectos[e] = Math.max(this.efectos[e] || 0, s); }
  suena(n, v) { this.j.suena(n, this.p.x, this.p.z, v); }
  get libre() { return this.vivo && this.estado === "libre"; }

  /* ---------- hacer algo que toma tiempo ----------
     o = { clip, dura, desde, repite, pasos: [[segundo, fn]…], cuadro(dt, t), gira (rad/s), a (hacia quién voltea), hasta (segundo en que deja de voltear), avanza (m/s), fin(cortado), firme } */
  hace(o) {
    if (this.haciendo) this.deja(true);
    this.estado = "ocupado"; this.haciendo = { ...o, t: 0, k: 0 };
    if (o.clip) this.cuerpo.vez(o.clip, { dura: o.repite ? undefined : o.durAnim || o.dura, desde: o.desde, repite: o.repite, ritmo: o.ritmo, fundido: o.fundido, queda: true });
    return this.haciendo;
  }
  deja(cortado) {
    const h = this.haciendo; if (!h) return;
    this.haciendo = null; if (this.estado === "ocupado") this.estado = "libre";
    this.alto = 0;
    if (h.clip) this.cuerpo.corta(h.sale || 0.18);
    if (h.fin) h.fin(cortado);
  }
  /* se queda sin poder hacer nada un rato: aturdido, derribado, atrapado… */
  cae(estado, s, clip, o = {}) {
    if (!this.vivo) return;
    if (this.haciendo) this.deja(true);
    this.estado = estado; this.reloj = s; this.alSalir = o.alSalir || null;
    if (clip) this.cuerpo.vez(clip, { repite: o.repite !== false, dura: o.dura, queda: true, fundido: 0.1 });
  }
  suelta() {
    const f = this.alSalir; this.alSalir = null; this.estado = "libre"; this.cuerpo.corta(0.2);
    if (f) f();
  }
  aturde(s) { if (this.estado === "derribado" || this.estado === "muerto") return; this.cae("aturdido", s, "aturdido"); }
  derriba(s = 1) {
    if (this.estado === "muerto" || this.estado === "derribado") return;
    this.cae("derribado", s + 0.7, "derribado", { repite: false, dura: 0.7, alSalir: () => { if (this.vivo) this.hace({ clip: "pararse", dura: 0.8 }); } });
  }
  empuja(dx, dz, metros) { const l = Math.hypot(dx, dz) || 1, v = metros * 6; this.ex = dx / l * v; this.ez = dz / l * v; }

  /* ---------- moverse ---------- */
  /* se mueve hasta donde deje el lugar, resbalando por las paredes; regresa false si topó de frente */
  avanza(dx, dz) {
    const M = this.j.mapa, p = this.p, n = Math.max(1, Math.ceil(Math.hypot(dx, dz) / (CELDA * 0.5))); let bien = true;
    if (!M.pasa(p.x, p.z)) {                     // quedó sobre algo que apareció ahí: sale al lugar libre más cercano
      const c = M.cerca(p.x, p.z, 10); if (c >= 0) { const [x, z] = M.centro(c); p.x += (x - p.x) * 0.25; p.z += (z - p.z) * 0.25; } return false;
    }
    for (let i = 0; i < n; i++) {
      const x = dx / n, z = dz / n;
      if (M.pasa(p.x + x, p.z + z)) { p.x += x; p.z += z; }
      else if (Math.abs(x) > 1e-5 && M.pasa(p.x + x, p.z)) { p.x += x; bien = false; }
      else if (Math.abs(z) > 1e-5 && M.pasa(p.x, p.z + z)) { p.z += z; bien = false; }
      else return false;
    }
    return bien;
  }
  voltea(a, dt, r) { const f = dif(a, this.giro); this.giro += Math.sign(f) * Math.min(Math.abs(f), dt * r); return Math.abs(f); }
  /* cuánto lo frenan (0 = nada, 1 = no se puede mover) */
  freno() { return this.tiene("lento") ? this.lento || 0 : 0; }
  rapidez() { return 1; }
  velocidad(m) {                              // m = qué tanto se empuja la palanca, 0..1
    const R = this.R, K = this.j.ritmo, corre = this.quiere.correr && m > 0.5 && this.cansancio <= 0 && (this.estamina > 0 || this.tiene("sinfin"));
    this.corre = corre;
    return (corre ? R.correr : R.caminar * entre(m * 1.12, 0.32, 1)) * K * (1 - this.freno()) * this.rapidez();
  }
  gasta(dt, andando) {
    const H = this.j.R.humano;
    if (this.cansancio > 0) this.cansancio -= dt;
    if (this.corre && andando) { if (!this.tiene("sinfin")) { this.estamina -= (this.R.gasta || H.gasta_correr) * dt; this.descanso = H.espera_recarga; if (this.estamina <= 0) { this.estamina = 0; this.cansancio = H.agotado; } } }
    else if ((this.descanso -= dt) <= 0) this.estamina = Math.min(this.estaminaMax, this.estamina + (andando ? H.recarga_caminando : H.recarga_quieto) * dt);
  }
  camina(dt) {
    const q = this.quiere, m = Math.min(1, Math.hypot(q.x, q.z)), puede = this.libre && m > 0.06, v = puede ? this.velocidad(m) : 0;
    if (!puede) this.corre = false;
    const tx = puede ? q.x / Math.hypot(q.x, q.z) * v : 0, tz = puede ? q.z / Math.hypot(q.x, q.z) * v : 0, k = Math.min(1, dt * (puede ? 9 : 12));
    this.vx += (tx - this.vx) * k; this.vz += (tz - this.vz) * k;
    const rap = Math.hypot(this.vx, this.vz);
    if (rap > 0.02 || this.ex || this.ez) {
      const x = this.p.x, z = this.p.z;
      this.avanza((this.vx + this.ex) * dt, (this.vz + this.ez) * dt);
      const d = Math.hypot(this.p.x - x, this.p.z - z);
      this.real = d / Math.max(dt, 1e-3);
      const f = Math.exp(-6 * dt); this.ex *= f; this.ez *= f; if (Math.hypot(this.ex, this.ez) < 0.05) this.ex = this.ez = 0;
    } else this.real = 0;
    if (puede && rap > 0.1) this.voltea(this.mira === undefined || this.mira === null ? Math.atan2(this.vx, this.vz) : this.mira, dt, this.R.vuelta || 9);
    else if (this.libre && this.mira !== undefined && this.mira !== null) this.voltea(this.mira, dt, 5);
    this.gasta(dt, rap > 0.2);
    this.anda(rap, dt);
  }
  /* la animación de caminar, trotar o correr: la que quede más cerca del paso que lleva, y a su ritmo, para que los pies no resbalen */
  anda(v, dt) {
    const V = this.V || VELOCIDADES, c = this.cuerpo;
    if (v < 0.16) { c.tuerce *= Math.exp(-10 * dt); this.marcha = null; this.pisada = -1; c.ciclo(this.quieto || "reposo", 1); return; }
    // si va hacia un lado de donde mira, las piernas voltean hacia allá; si va para atrás, camina en reversa
    let lado = dif(Math.atan2(this.vx, this.vz), this.giro), atras = false; const apunta = this.mira !== undefined && this.mira !== null;
    if (apunta && Math.abs(lado) > (this.reversa ? 1.5 : 1.9)) { atras = true; lado -= Math.sign(lado) * Math.PI; }
    this.reversa = atras; lado = apunta ? entre(lado, -1.25, 1.25) : entre(lado, -0.5, 0.5); c.tuerce += (lado - c.tuerce) * Math.min(1, dt * 9);
    const hay = MARCHAS.filter((n) => V[n] && c.tiene(n)), cerca = (n) => Math.abs(Math.log(v / V[n])) - (n === this.marcha ? 0.09 : 0) - (n === "caminar" ? this.despacio : 0);
    const n = this.marcha = hay.reduce((a, b) => (cerca(b) < cerca(a) ? b : a), hay[0]), r = entre(v / V[n], n === "caminar" ? 0.45 : 0.62, 2.1);
    c.ciclo(n, atras ? -r : r);
    const p = Math.floor(c.fase * 2 - 0.08);                                  // suena cuando de verdad pisa
    if (p !== this.pisada) { if (this.pisada !== -1 && !c.sola) this.suena(n === "caminar" ? "paso" : "carrera", this.maneja && this.maneja.persona ? 0.55 : 0.4); this.pisada = p; }
  }

  /* ---------- recibir daño: regresa cuánto le quitó ----------
     o = { empuja (m), aturde (s), derriba (s), carga (%), clase: "golpe" | "gas" | "acido" | "lumbre" | "sangrado", x, z (de dónde viene) } */
  recibe(d, de, o = {}) {
    if (!this.vivo) return 0;
    if (this.escudo > 0) { const q = Math.min(this.escudo, d); this.escudo -= q; d -= q; }
    this.vida -= d;
    if (d > 0 && o.clase !== "gas") this.cuerpo.flash(1, 0.25, 0.2, o.suave ? 0.2 : 0.42);
    if (this.vida <= 0) { this.vida = 0; this.muere(de, o); }
    return d;
  }
  cura(n) { if (this.vivo) this.vida = Math.min(this.vidaMax, this.vida + n); }
  muere() { this.vivo = false; if (this.haciendo) this.deja(true); this.estado = "muerto"; }

  cuadro(dt) {
    for (const k in this.enfria) if (this.enfria[k] > 0) this.enfria[k] -= dt;
    for (const k in this.efectos) if (this.efectos[k] > 0) { this.efectos[k] -= dt; if (this.efectos[k] <= 0) this.acaba(k); }
    if (this.vivo && this.maneja) this.maneja.piensa(dt);
    const h = this.haciendo;
    if (h) {
      h.t += dt;
      if (h.gira && h.a && h.a.vivo !== false && (h.hasta === undefined || h.t < h.hasta)) this.voltea(this.hacia(h.a), dt, h.gira);
      if (h.avanza) this.avanza(Math.sin(this.giro) * h.avanza * dt, Math.cos(this.giro) * h.avanza * dt);
      while (this.haciendo === h && h.pasos && h.k < h.pasos.length && h.t >= h.pasos[h.k][0]) h.pasos[h.k++][1]();
      if (this.haciendo === h && h.cuadro) h.cuadro(dt, h.t);
      if (this.haciendo === h && h.t >= h.dura) this.deja(false);
    } else if (this.estado !== "libre" && this.estado !== "muerto" && this.reloj > 0 && (this.reloj -= dt) <= 0) this.suelta();
    if (this.estado !== "muerto") this.camina(dt); else if (this.ex || this.ez) { this.avanza(this.ex * dt, this.ez * dt); this.ex *= 0.9; this.ez *= 0.9; }
    this.cuerpo.caja.rotation.y = this.giro;
    this.p.y = this.y0 + this.alto;
    if (this.cuerpo.sombra) this.cuerpo.sombra.position.y = 0.012 - this.alto;
    this.cuerpo.cuadro(dt);
  }
  acaba() { /* un efecto terminó: lo usa quien lo necesite */ }
  quita() { this.cuerpo.quita(); }
}
