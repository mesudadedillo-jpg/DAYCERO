/* ==========================================================
   Infectado — sus golpes, agarrar entre varios (hacer bolita), caer y levantarse; y su instinto cuando nadie lo maneja
   Las cepas y los especiales solo cambian números, animaciones y habilidades: todo está en juego/reglas.json.
   ========================================================== */
import * as THREE from "three";
import { CELDA, LEJOS } from "../mapa3d.js";
import { Actor, dif, entre } from "./actor.js";
import { HABILIDADES } from "./habilidades.js";

const v1 = new THREE.Vector3();
const ARANAZO = { aranazo: "aranazo", mordida: "mordida" };

export class Infectado extends Actor {
  constructor(j, id, R, cuerpo) {
    super(j, id, R, cuerpo);
    this.bando = "infectado"; this.golpes = 0; this.abierto = 0; this.orden = 0; this.agarre = null; this.presa = null; this.colgado = false; this.tMuerto = 0; this.quieto = "reposo"; this.despacio = 0.2;
    for (const l of ["z", "x", "c"]) { this[l.toUpperCase()] = new HABILIDADES[R[l]](this, l, R[l]); this.enfria[l] = { z: 1.2, x: 4, c: 9 }[l] * (0.7 + Math.random() * 0.6); }
  }
  get agarrable() { return false; }
  get cazando() { return !!(this.maneja && this.maneja.modo === "caza"); }
  fuerza() { return 1; }
  rapidez() { return (1 + (this.tiene("ordenado") ? this.orden : 0)) * (this.tiene("ventaja") ? 1 + this.j.R.jeringa_infectada.rapidez : 1); }
  freno() { return Math.max(super.freno(), this.tiene("rociado") ? (this.R.no_se_empuja ? 0.15 : 0.85) : 0); }
  avisale(o) { if (o && this.maneja && this.maneja.avisale) this.maneja.avisale(o); }

  /* ---------- atacar ---------- */
  golpe() { if (!this.libre || this.enfria.golpe > 0 || !this.R.golpe) return false; this.pega(this.R.golpe, this.blanco()); return true; }
  fuerte() {
    if (this.agarre) return this.soltar(), true;
    if (!this.libre || this.enfria.golpe > 0) return false;
    const o = this.blanco();
    if (this.R.agarra && o && o.agarrable && this.lejosDe(o) < 1.5) { this.agarra(o); return true; }
    if (!this.R.mordida) return this.golpe(); this.pega(this.R.mordida, o); return true;
  }
  rodar() { return this.agarre ? (this.soltar(), true) : this.colgado ? (this.bajaDelTecho(), true) : false; }
  habilidad(l) { const h = this[l]; if (this.agarre || !h.lista()) { this.j.nada(this); return false; } return h.usa(this.blanco(h.H.alcance || h.H.radio || 8)); }
  blanco(lejos = 3) { let m = null, c = 99; for (const o of this.j.rivales(this)) { const d = this.lejosDe(o); if (d > lejos * 1.3 || o.escondido || !this.ve(o)) continue; const k = d + Math.abs(dif(this.hacia(o), this.giro)) * 0.8; if (k < c) { c = k; m = o; } } return m; }
  pega(G, presa, ritmo = 1) {
    if (!G || !this.vivo) return;
    const D = this.cuerpo.dura(G.clip), r = ritmo * (this.tiene("frenesi") ? 1.25 : 1), th = D * G.momento / r; this.enfria.golpe = G.enfria / r; this.suena("ataca", 0.8);
    this.hace({ clip: G.clip, dura: Math.min(D, D * G.momento + 0.55) / r, ritmo: r, a: presa, gira: 5.5, hasta: th * 0.8,
      cuadro: (dt, t) => { if (t > th * 0.45 && t < th) this.avanza(Math.sin(this.giro) * 0.9 * dt, Math.cos(this.giro) * 0.9 * dt); },
      pasos: [[th, () => { this.suena("aire", 0.6); this.j.golpea(this, { ...G, angulo: G.angulo || 95, carga: G.carga_fija || (G.carga ? this.j.R.carga_viral[G.carga] : 0) }); }]] });
  }
  /* golpea lo que le tapa el paso */
  pegaTapa(id) {
    const c = this.cuerpo.tiene("golpear_puerta") ? "ataque" : this.R.golpe ? this.R.golpe.clip : "ataque", D = Math.min(1.2, this.cuerpo.dura(c));
    this.hace({ clip: c, dura: D, pasos: [[D * 0.42, () => this.j.danaTapa(id, 14 * (this.R.puertas || 1), this)]] });
  }

  /* ---------- agarrar ---------- */
  agarra(o, q = {}) {
    if (!this.vivo || !o.agarrable) return false;
    if (this.haciendo) this.deja(true);
    this.agarre = { o, q, t: 0 }; this.estado = "agarrando"; this.reloj = 0; this.cuerpo.vez("agarrar", { repite: true }); this.suena("ataca"); o.agarradoPor(this, q); return true;
  }
  soltar() { const a = this.agarre; if (!a) return; this.agarre = null; a.o.sinAgarre(this); if (this.estado === "agarrando") { this.estado = "libre"; this.cuerpo.corta(0.2); } }
  sueltaPresa(s) { this.soltar(); this.aturde(s); this.enfria.golpe = Math.max(this.enfria.golpe, 1.2); }
  cuadroAgarre(dt) {
    const a = this.agarre, o = a.o; a.t += dt;
    if (!o.vivo || !o.agarres.includes(this) || this.lejosDe(o) > 1.6) { this.soltar(); return; }
    if (a.q.dura && a.t > a.q.dura) { this.soltar(); o.empuja(o.p.x - this.p.x, o.p.z - this.p.z, 1); this.enfria.golpe = 1.5; return; }
    // cada quien por su lado alrededor de la presa
    const n = o.agarres.length, i = o.agarres.indexOf(this), a0 = a.a0 === undefined ? (a.a0 = Math.atan2(this.p.x - o.p.x, this.p.z - o.p.z)) : a.a0, L = 0.60 + (this.radio - 0.42);
    if (n > 1) { const b = o.agarres[(i + 1) % n]; if (b !== this && b.agarre) { const f = dif(a0, b.agarre.a0 || 0); if (Math.abs(f) < 1.7) a.a0 += Math.sign(f || 1) * dt * 1.6; } }
    const x = o.p.x + Math.sin(a.a0) * L, z = o.p.z + Math.cos(a.a0) * L, k = Math.min(1, dt * 9); this.avanza((x - this.p.x) * k, (z - this.p.z) * k); this.voltea(this.hacia(o), dt, 9);
    if ((a.s = (a.s || 0) - dt) <= 0) { a.s = 0.65; this.suena("golpe", 0.5); o.cuerpo.flash(1, 0.2, 0.15, 0.35); }
  }

  /* ---------- el Cazador en el techo ---------- */
  subeAlTecho() {
    const y1 = this.j.techo - this.j.y0; this.pon("invulnerable", 0.5);
    this.hace({ clip: "tomar_vuelo" in this.cuerpo.clips ? "tomar_vuelo" : null, dura: 0.3, fin: (c) => { if (c) return; this.suena("aire_fuerte");
      this.hace({ dura: 0.45, firme: true, cuadro: (dt, t) => { this.alto = Math.min(1, t / 0.45) * (y1 - 1.7); }, fin: () => { this.colgado = true; this.quieto = "colgado"; this.sube = this.techoA(y1); this.alto = this.sube; this.cuerpo.ciclo("colgado", 1, 0.1); this.suena("golpe", 0.5); this.enTecho = 14; } }); } });
  }
  /* cuánto se sube para que sus manos y pies toquen el techo: la animación de colgado está hecha para uno a 2.8 m del piso */
  techoA(y1) { return y1 - 2.78 + 1.12; }
  bajaDelTecho() {
    if (!this.colgado) return;
    const de = this.sube; this.colgado = false; this.quieto = "reposo"; this.enfria.c = this.C.H.enfria; if (this.haciendo) this.deja(true); this.alto = de;
    this.hace({ clip: "golpe", dura: 0.5, firme: true, cuadro: (dt, t) => { this.alto = Math.max(0, de * (1 - (t / 0.36) * (t / 0.36))); }, fin: () => { this.suena("golpe_fuerte"); this.j.fx.humo.echa({ x: this.p.x, y: this.j.y0 + 0.2, z: this.p.z, vida: 0.7, t0: 0.4, t1: 1.1, c: [0.55, 0.53, 0.5], a: 0.35 }); if (this.vivo) this.aturde(0.9); } });
  }

  /* ---------- lo que le pasa ---------- */
  recibe(d, de, o = {}) {
    if (!this.vivo) return 0;
    if (this.tiene("invulnerable") && o.clase !== "lumbre") return 0;
    const golpe = !o.clase || o.clase === "golpe"; let punto = false;
    if (golpe && de) { const atras = Math.abs(dif(this.hacia(de), this.giro)) > 1.95; if (atras || this.estado === "aturdido" || this.abierto > 0) { d *= this.j.R.humano.punto_debil; punto = true; } }
    if (this.tiene("debil")) { d *= 1 + this.j.R.habilidades.punto_debil.dano; punto = true; }
    if (this.agarre && this.agarre.q.fuerte && golpe) d *= 0.5;                 // el Crisol usa a la persona de escudo
    const q = super.recibe(d, de, o); this.j.numero(this, d, punto);
    if (!this.vivo) return q;
    if (de) this.avisale(de);
    if (golpe) { this.cuerpo.hueso("UpperTorso", v1); this.j.fx.salpica(v1, [0.16, 0.03, 0.05], 7, 1.8); }
    if (this.colgado) { this.bajaDelTecho(); return q; }
    if (this.agarre && golpe && !this.agarre.q.fuerte) this.sueltaPresa(0.5);
    if (o.empuja && de && !(this.R.no_se_empuja && o.clase === "extintor")) this.empuja(this.p.x - de.p.x, this.p.z - de.p.z, o.empuja * (this.R.especial ? 0.45 : 1));
    if (o.derriba && !this.R.especial) this.derriba(o.derriba);
    else if (o.aturde) this.aturde(o.aturde * (this.R.especial ? 0.6 : 1));
    else if (golpe && this.estado !== "aturdido" && this.estado !== "derribado" && this.estado !== "clavado" && !(this.haciendo && this.haciendo.firme)) {
      this.golpes += d;
      if (this.golpes >= (this.R.especial ? 48 : 12)) { this.golpes = 0; this.cae("tocado", this.R.especial ? 0.45 : 0.55, "golpe", { repite: false, dura: 0.75 }); }
    }
    return q;
  }
  muere(de, o) {
    if (this.agarre) this.soltar();
    const h = this.haciendo; super.muere(de, o); if (this.colgado) { this.colgado = false; this.alto = 0; }
    this.tMuerto = 0; this.cuerpo.silueta(null); this.cuerpo.vez("morir", { queda: true, fundido: 0.08, ritmo: 1.25 }); this.suena("gruñe", 0.9);
    if (this.R.al_morir === "charco_toxico") setTimeout(() => this.j.zona({ tipo: "toxico", x: this.p.x, z: this.p.z, radio: 1.3, dura: 3, de: this }), 700);
    this.j.cayo(this, de);
  }
  revive(f) {
    this.vivo = true; this.vida = this.vidaMax * f; this.estado = "libre"; this.golpes = 0; this.cuerpo.va(1); this.cuerpo.corta(0.3);
    this.hace({ clip: "despertar", desde: this.cuerpo.dura("despertar") * 0.34, dura: 1.7, fundido: 0.35, firme: true }); this.suena("gruñe"); if (this.maneja && this.maneja.avisale) this.maneja.modo = "caza";
  }
  cuadro(dt) {
    if (this.abierto > 0) this.abierto -= dt;
    if (!this.vivo) this.tMuerto += dt;
    else {
      if (this.agarre) this.cuadroAgarre(dt);
      if (this.colgado) { this.alto = this.sube; if ((this.enTecho -= dt) <= 0 && this.libre) this.bajaDelTecho(); }
      if (this.tiene("frenesi") && Math.random() < dt * 10) { this.cuerpo.hueso("Head", v1); this.j.fx.chispas(v1, [1, 0.15, 0.1], 1, 0.8); }
      if (this.tiene("rociado") && this.libre && !this.R.no_se_empuja) this.cuerpo.ciclo("empujado", 1.2);
    }
    const s = this.alto; super.cuadro(dt); if (this.colgado) this.alto = s;
  }
  acaba(e) { if (e === "silueta" || e === "debil") this.cuerpo.silueta(null); if (e === "escudado") this.escudo = 0; }
  camina(dt) { if (this.colgado) { this.vx = this.vz = this.real = 0; const q = this.quiere; if (this.libre && Math.hypot(q.x, q.z) > 0.1) { this.avanza(q.x * 1.1 * dt, q.z * 1.1 * dt); this.voltea(Math.atan2(q.x, q.z), dt, 3); } else if (this.mira != null) this.voltea(this.mira, dt, 2.5); this.cuerpo.ciclo("colgado"); return; } super.camina(dt); }
}

/* ==========================================================
   Instinto: lo que hace un infectado cuando nadie lo maneja
     quieto    como estaba en el lugar; voltea si algo se mueve cerca
     alerta    vio u oyó algo: se endereza y lo busca con la cabeza (es el tiempo que tienes para reaccionar)
     caza      va por ti, rodea los muebles, rompe lo que le tape el paso y usa sus habilidades cuando le sirven
     busca     te perdió: va al último lugar donde te vio u oyó
   Responden a ruido y movimiento. El Alfa no: ese mira y manda.
   ========================================================== */
export class Instinto {
  constructor(yo, modo = "quieto") { this.yo = yo; this.modo = modo; this.presa = null; this.sabe = null; this.olvido = 0; this.reloj = 0; this.ojos = Math.random() * 0.2; this.piensaEn = 0; this.lado = Math.random() < 0.5 ? 1 : -1; this.casa = null; }
  avisale(o) { if (!o || !o.vivo) return; this.presa = o; this.sabe = { x: o.p.x, z: o.p.z }; this.olvido = 0; if (this.modo === "quieto" || this.modo === "busca") this.despierta(0.15); }
  oye(x, z) {
    if (this.yo.R.no_persigue_ruido || this.modo === "caza") return;
    this.sabe = { x, z }; this.olvido = 0; if (this.modo === "quieto") this.despierta(0.35 + Math.random() * 0.6); else if (this.modo !== "alerta") this.modo = "busca";
  }
  despierta(t) { this.modo = "alerta"; this.reloj = t; this.yo.quieto = "reposo"; if (Math.random() < 0.5) this.yo.suena("gruñe", 0.8); }
  /* ¿lo ve? Depende de la luz, de hacia dónde mira y de si hay algo en medio */
  veA(o) {
    const y = this.yo, J = y.j, S = J.R.sentidos, d = y.lejosDe(o);
    if (!o.vivo || o.escondido) return false;
    if (o.tiene("revelado") || o.tiene("marcado")) return true;
    const L = J.oscuro ? (o.linterna ? S.vista_con_linterna : S.vista_a_oscuras) : S.vista;
    if (d > L || (d > 2.2 && this.modo !== "caza" && !y.enfrente(o, S.angulo))) return false;
    return y.ve(o) && !(d > 3 && J.enGas(o.p));
  }
  piensa(dt) {
    const y = this.yo, J = y.j, q = y.quiere; q.x = q.z = 0; q.correr = false; y.mira = null;
    if (!this.casa) this.casa = { x: y.p.x, z: y.p.z };
    if ((this.ojos -= dt) <= 0) {
      this.ojos = 0.18; let m = null, d0 = 99;
      for (const o of J.rivales(y)) { const d = y.lejosDe(o) - (o.tiene("marcado") ? 6 : 0); if (d < d0 && this.veA(o)) { d0 = d; m = o; } }
      this.vio = m; if (m) { this.presa = m; this.sabe = { x: m.p.x, z: m.p.z }; this.olvido = 0; if (this.modo === "quieto") { const A = J.R.sentidos.alerta; this.despierta(A[0] + Math.random() * (A[1] - A[0])); } else if (this.modo === "busca") this.modo = "caza"; }
    }
    if (!y.libre) return;
    if (this.modo === "quieto") return;
    if (this.modo === "alerta") { if (this.sabe) y.mira = Math.atan2(this.sabe.x - y.p.x, this.sabe.z - y.p.z); if ((this.reloj -= dt) <= 0) this.modo = this.vio ? "caza" : "busca"; return; }
    if (this.modo === "busca") {
      if (!this.sabe) { this.modo = "quieto"; return; }
      const d = Math.hypot(this.sabe.x - y.p.x, this.sabe.z - y.p.z);
      if (d > 1) { if (!this.irA(this.sabe.x, this.sabe.z, 0.85)) this.reloj -= dt * 2; this.reloj = Math.max(this.reloj, 0); return; }
      y.mira = y.giro + Math.sin(J.t * 1.6) * 0.8; if ((this.olvido += dt) > 3.5) { this.sabe = null; this.modo = "quieto"; this.olvido = 0; }
      return;
    }
    this.caza(dt);
  }
  caza(dt) {
    const y = this.yo, J = y.j, o = this.presa;
    if (!o || !o.vivo || (o.escondido && !this.vio)) { this.modo = "busca"; this.presa = null; this.olvido = 0; return; }
    if (!this.vio) { if ((this.olvido += dt) > J.R.sentidos.olvida && !y.R.nunca_olvida) { this.modo = "busca"; return; } } else this.sabe = { x: o.p.x, z: o.p.z };
    const d = y.lejosDe(o), q = y.quiere; this.piensaEn -= dt;
    if (y.id === "alfa") { this.manda(o, d, dt); return; }
    if (this.piensaEn <= 0) {
      this.piensaEn = 0.22 + Math.random() * 0.2;
      for (const l of ["C", "X", "Z"]) { const h = y[l]; if (h.lista() && h.conviene(o, d) && Math.random() < (l === "Z" ? 0.75 : 0.6)) { h.usa(o); return; } }
    }
    if (y.colgado) { y.mira = y.hacia(o); return; }
    const G = y.R.golpe, cerca = d < (G ? G.alcance * 0.92 : 1.4);
    if (cerca) {
      y.mira = y.hacia(o);
      if (y.enfria.golpe <= 0 && y.enfrente(o, 60) && J.turno(y, o)) {
        const R = y.R; if (R.agarra && o.agarrable && Math.random() < (o.agarres && o.agarres.length ? 0.75 : 0.22)) y.agarra(o); else y.pega(R.mordida && Math.random() < 0.3 ? R.mordida : G, o);
      } else if (d < 1.0) { const a = o.hacia(y); q.x = Math.sin(a) * 0.5; q.z = Math.cos(a) * 0.5; }
      return;
    }
    if (!J.turno(y, o) && d < 3.2) { const a = o.hacia(y) + this.lado * 0.5, k = d < 2.3 ? 1 : 0.2; q.x = (Math.sin(a) * 2.6 + o.p.x - y.p.x) * k; q.z = (Math.cos(a) * 2.6 + o.p.z - y.p.z) * k; const l = Math.hypot(q.x, q.z) || 1; q.x = q.x / l * 0.5; q.z = q.z / l * 0.5; y.mira = y.hacia(o); return; }
    q.correr = d > 2.4 && !(y.id === "caminante" && d < 6);
    this.sigueA(o, 1);
  }
  /* el Alfa: a media distancia, detrás de los suyos */
  manda(o, d, dt) {
    const y = this.yo, J = y.j; y.mira = y.hacia(o);
    if (this.piensaEn <= 0) { this.piensaEn = 0.5; for (const l of ["C", "Z", "X"]) { const h = y[l]; if (h.lista() && h.conviene(o, d)) { h.usa(o); return; } } }
    if (d < 5) { if (!this.sitio || this.sitio.t < J.t) { const l = J.lugarLibre(y.p, 3, 8, { x: o.p.x, z: o.p.z, lejos: d + 1.5 }); this.sitio = l ? { ...l, t: J.t + 2.5 } : null; } if (this.sitio) { this.irA(this.sitio.x, this.sitio.z, 1); y.mira = null; } }
    else if (d > 10) { this.sigueA(o, 0.9); y.mira = null; }
  }
  /* va hacia la presa por el campo de distancias que comparten todos los que la siguen */
  sigueA(o, m) {
    const y = this.yo, J = y.j, M = J.mapa, p = y.p, q = y.quiere, C = J.campo(o);
    if (M.derecho(p.x, p.z, o.p.x, o.p.z)) { const l = Math.hypot(o.p.x - p.x, o.p.z - p.z) || 1; q.x = (o.p.x - p.x) / l * m; q.z = (o.p.z - p.z) / l * m; return true; }
    let k = M.cerca(p.x, p.z, 6); if (k < 0 || C[k] >= LEJOS) { y.mira = y.hacia(o); return false; }
    for (let i = 0; i < 4; i++) { const s = M.sigue(k, C); if (M.tapa[s]) { const [x, z] = M.centro(s); if (Math.hypot(x - p.x, z - p.z) < 1.0) { y.mira = Math.atan2(x - p.x, z - p.z); if (Math.abs(dif(y.mira, y.giro)) < 0.6 && y.enfria.golpe <= 0) { y.enfria.golpe = 1.3; y.pegaTapa(M.tapa[s]); } return true; } } k = s; }
    const [x, z] = M.centro(k), l = Math.hypot(x - p.x, z - p.z) || 1; q.x = (x - p.x) / l * m; q.z = (z - p.z) / l * m; return true;
  }
  irA(x, z, m) {
    const y = this.yo, M = y.j.mapa, p = y.p, q = y.quiere; let hx = x, hz = z;
    if (!M.derecho(p.x, p.z, x, z)) { if (!this.c || this.c.t < y.j.t || this.c.x !== x || this.c.z !== z) this.c = { x, z, t: y.j.t + 1.5, L: M.camino(p.x, p.z, x, z) }; while (this.c.L.length && Math.hypot(this.c.L[0][0] - p.x, this.c.L[0][1] - p.z) < 0.35) this.c.L.shift(); if (!this.c.L.length) return false; [hx, hz] = this.c.L[0]; }
    const l = Math.hypot(hx - p.x, hz - p.z) || 1; q.x = (hx - p.x) / l * m; q.z = (hz - p.z) / l * m; return true;
  }
}
