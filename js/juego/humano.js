/* ==========================================================
   Humano — golpear, rodar, zafarse, usar cosas; vida, estamina y Carga Viral
   Los héroes (Josh, Vale, Elena, Sofía, Mateo) solo se distinguen por sus números y sus habilidades, en juego/reglas.json.
   ========================================================== */
import * as THREE from "three";
import { Actor, dif, entre } from "./actor.js";
import { HABILIDADES } from "./habilidades.js";

const v1 = new THREE.Vector3();

export class Humano extends Actor {
  constructor(j, id, R, cuerpo) {
    super(j, id, R, cuerpo);
    this.bando = "humano"; this.carga = 0; this.cargaSeg = 0; this.agarres = []; this.forcejeo = 0; this.turno = 0; this.quieto = cuerpo.tiene("alerta") ? "alerta" : "reposo";
    this.enfria.rodar = 0; this.ultimo = 9; this.golpeFuerte = R.golpe_fuerte; this.linterna = false; this.pendiente = null;
    for (const l of ["z", "x", "c"]) this[l.toUpperCase()] = new HABILIDADES[R[l]](this, l, R[l]);
  }
  get agarrable() { return this.vivo && !this.escondido && !this.tiene("invulnerable") && !this.tiene("guardia") && this.estado !== "derribado"; }
  get H() { return this.j.R.humano; }
  fuerza() { return 1 + (this.tiene("electrico") ? this.j.R.habilidades.katana_sobrecargada.dano : 0) + (this.tiene("milagrosa") ? this.j.R.jeringa_milagrosa.dano : 0); }
  rapidez() { return 1 + (this.tiene("veloz") ? this.j.R.habilidades.sprint_de_escuadron.rapidez : 0) + (this.tiene("milagrosa") ? this.j.R.jeringa_milagrosa.rapidez : 0); }
  freno() { const B = this.j.R.bolita; return entre(Math.max(super.freno(), B.frena[Math.min(3, this.agarres.length)], this.rociando ? 0.45 : 0), 0, 1); }

  /* ---------- lo que puede hacer ---------- */
  /* a quién le va a pegar: el más cercano que tenga más o menos enfrente */
  blanco(lejos = 3) {
    let m = null, c = 99;
    for (const o of this.j.rivales(this)) { const d = this.lejosDe(o); if (d > lejos || o.colgado || !this.ve(o)) continue; const a = Math.abs(dif(this.hacia(o), this.giro)), k = d + a * 0.8; if (k < c) { c = k; m = o; } }
    return m;
  }
  golpe() {
    if (this.estado === "arrastrado") { this.lengua.corta(this.H.golpe.dano * this.fuerza()); return true; }
    if (this.agarrado) return this.forcejea();
    if (!this.libre) { this.pendiente = { que: "golpe", t: 0.28 }; return false; }
    if (this.agarres.length) this.forcejea();
    const L = this.R.golpes; if (this.ultimo > 0.7) this.turno = 0;
    this.pega(this.H.golpe, this.blanco(), 1, L[this.turno++ % L.length]); return true;
  }
  fuerte() {
    if (this.estado === "arrastrado" || this.agarrado) return this.golpe();
    if (!this.libre) { this.pendiente = { que: "fuerte", t: 0.28 }; return false; }
    this.pega(this.H.golpe_fuerte, this.blanco(3.4), 1, this.golpeFuerte); return true;
  }
  /* def = [animación, desde, hasta, momento]; en fracción de la animación */
  pega(G, presa, ritmo, def) {
    const [clip, a, b, m] = def, D = this.cuerpo.dura(clip), T = G.dura / (ritmo || 1), th = (m - a) / (b - a) * T, y = this;
    const va = presa ? entre(this.lejosDe(presa) - 1.0, 0, 1.1) / th : 0.35 / th; this.ultimo = 0;
    this.hace({ clip, desde: a * D, ritmo: (b - a) * D / T, dura: T, a: presa, gira: 16, hasta: th, fundido: 0.07, sale: 0.2,
      cuadro: (dt, t) => { if (t < th) this.avanza(Math.sin(y.giro) * va * dt, Math.cos(y.giro) * va * dt); },
      pasos: [[Math.max(0, th - 0.14), () => this.suena(G === this.H.golpe ? "aire" : "aire_fuerte", 0.8)], [th, () => this.j.golpea(this, G)]] });
  }
  rodar() {
    const E = this.H.esquivar;
    if (this.agarrado) return this.forcejea();
    const h = this.haciendo, corta = h && !h.firme && h.pasos && h.k >= h.pasos.length;       // después de pegar se puede salir rodando
    if (!(this.libre || corta || (h && h.soltable)) || this.enfria.rodar > 0) { if (this.vivo) this.pendiente = { que: "rodar", t: 0.22 }; return false; }
    if (this.estamina < E.gasta * 0.6 && !this.tiene("sinfin")) { this.j.nada(this); return false; }
    const q = this.quiere, m = Math.hypot(q.x, q.z), cerca = this.j.masCerca(this, this.j.rivales(this));
    if (m > 0.15) this.giro = Math.atan2(q.x, q.z); else if (cerca && this.lejosDe(cerca) < 4) this.giro = this.hacia(cerca) + (Math.random() < 0.5 ? 1.9 : -1.9);
    if (!this.tiene("sinfin")) { this.estamina = Math.max(0, this.estamina - E.gasta); this.descanso = this.H.espera_recarga; }
    this.enfria.rodar = E.enfria; this.pon("invulnerable", E.invulnerable); this.suena("aire", 0.7);
    this.agarres.slice().forEach((o) => o.sueltaPresa(0.6));
    const V = E.distancia / E.dura;
    this.hace({ clip: "rodar", dura: E.dura, durAnim: E.dura * 1.04, firme: true, fundido: 0.05, sale: 0.12, cuadro: (dt, t) => { const k = V * (t < E.dura * 0.75 ? 1.12 : 0.6); this.avanza(Math.sin(this.giro) * k * dt, Math.cos(this.giro) * k * dt); } });
    return true;
  }
  habilidad(l) {
    const h = this[l];
    if (this.agarrado || this.estado === "arrastrado") { this.j.nada(this); return false; }
    if (!h.lista()) { if (h.falta <= 0 && this.vivo) this.pendiente = { que: l, t: 0.3 }; else this.j.nada(this); return false; }
    return h.usa(this.blanco(h.H.alcance ? Math.max(4, h.H.alcance) : 6));
  }

  /* ---------- lo que le pasa ---------- */
  cubierto(de) { return this.tiene("guardia") && de && Math.abs(dif(this.hacia(de), this.giro)) < 1.25; }
  /* Reflejos Día Cero: se quita solo y contraataca */
  esquivaSolo(de) {
    if (!this.tiene("reflejos") || !this.vivo) return false;
    const H = this.j.R.habilidades.reflejos_dia_cero; this.efectos.reflejos = 0; this.pon("invulnerable", 0.7); this.j.lentitud(0.35, 0.55); this.suena("bark", 1); this.j.letrero(this, "Reflejo");
    if (this.haciendo) this.deja(true); if (this.estado !== "libre") this.suelta();
    this.giro = this.hacia(de); const [clip, a, , m] = this.golpeFuerte, D = this.cuerpo.dura(clip);
    this.hace({ clip, desde: (a + (m - a) * 0.45) * D, dura: 0.5, ritmo: 1.6, firme: true, pasos: [[0.14, () => { if (de.vivo && this.lejosDe(de) < 3.4) { de.recibe(H.dano * this.fuerza(), this, { aturde: H.aturde, empuja: 1 }); this.suena("golpe_fuerte"); } }]] });
    return true;
  }
  recibe(d, de, o = {}) {
    if (!this.vivo || this.escondido) return null;
    const fisico = !o.clase || o.clase === "golpe";
    if (fisico && this.tiene("invulnerable")) { if (this.estado === "ocupado") this.j.letrero(this, "¡Esquivado!"); return null; }
    if (fisico && de && this.esquivaSolo(de)) return null;
    if (fisico && this.cubierto(de) && !o.rompe_guardia) { this.suena("metal"); this.cuerpo.hueso("LeftHand", v1); this.j.fx.chispas(v1, [1, 0.8, 0.5], 9); this.avanza(-Math.sin(this.giro) * 0.12, -Math.cos(this.giro) * 0.12); return null; }
    if (this.tiene("armadura")) d *= 1 - this.j.R.habilidades.katana_sobrecargada.armadura;
    const q = super.recibe(d, de, o);
    if (o.carga) this.sumaCarga(o.carga);
    this.j.meDuele(this, d, o);
    if (!this.vivo) return q;
    if (o.empuja && de) this.empuja(this.p.x - de.p.x, this.p.z - de.p.z, o.empuja);
    if (o.derriba) { this.derriba(o.derriba); this.pon("invulnerable", o.derriba + 1.2); }
    else if (o.aturde) this.aturde(o.aturde);
    else if (fisico && d >= 6 && !this.agarrado && this.estado !== "arrastrado" && !(this.haciendo && this.haciendo.firme)) { this.cae("tocado", 0.32, "tocado", { repite: false, dura: 0.5 }); }
    if (fisico) this.suena("dolor", 0.7);
    return q;
  }
  sumaCarga(n) {
    const C = this.j.R.carga_viral, q = Math.min(n, C.tope_por_segundo - this.cargaSeg); if (q <= 0 || this.tiene("milagrosa")) return;
    this.cargaSeg += q; this.carga = Math.min(100, this.carga + q);
    if (this.carga >= 100 && !this.shock) { if (this.R.heroe) { this.shock = true; this.j.letrero(this, "Shock Séptico"); this.j.mensaje("Shock Séptico", "Pierdes 5 de vida por segundo hasta que te purguen."); } else this.j.convierte(this); }
  }
  purga(n) { if (this.shock) this.shock = false; this.carga = Math.max(0, this.carga - n); }

  /* un infectado lo agarró (hacer bolita). fuerte = el abrazo del Crisol: no se puede mover */
  agarradoPor(o, q) { if (!this.agarres.includes(o)) this.agarres.push(o); if (q.fuerte) this.fuerteDe = o; this.forcejeo = 0; if (this.haciendo && !this.haciendo.firme) this.deja(true); this.revisaAgarre(); }
  sinAgarre(o) { const i = this.agarres.indexOf(o); if (i >= 0) this.agarres.splice(i, 1); if (this.fuerteDe === o) this.fuerteDe = null; this.revisaAgarre(); }
  get agarrado() { return this.estado === "agarrado"; }
  revisaAgarre() {
    const inmovil = this.vivo && (this.agarres.length >= 3 || this.fuerteDe);
    if (inmovil && this.estado !== "agarrado" && this.estado !== "derribado") { this.cae("agarrado", 0, "agarrado"); }
    else if (!inmovil && this.estado === "agarrado") this.suelta();
  }
  forcejea() {
    this.forcejeo++; this.j.siente(this, 0.12);
    const pide = this.fuerteDe ? 10 : this.j.R.bolita.soltarse;
    if (this.forcejeo < pide) return true;
    this.forcejeo = 0; const L = this.agarres.slice(); this.agarres = []; this.fuerteDe = null; if (this.estado === "agarrado") this.suelta();
    this.pon("invulnerable", 0.8); this.suena("aire_fuerte"); L.forEach((o) => { o.sueltaPresa(1.1); o.empuja(o.p.x - this.p.x, o.p.z - this.p.z, 1.7); });
    this.hace({ clip: "zafarse", dura: 0.6 }); return true;
  }
  arrastra(h) { if (this.haciendo) this.deja(true); this.agarres.slice().forEach((o) => o.sueltaPresa(0.4)); this.lengua = h; this.cae("arrastrado", 0, "arrastrado"); }
  tose() { if (this.libre && !(this.maneja && this.maneja.persona)) this.hace({ clip: "toser", dura: 0.8, ritmo: 1.2 }); }
  revive(f) { this.vivo = true; this.vida = this.vidaMax * f; this.carga = Math.min(this.carga, 50); this.shock = false; this.estado = "libre"; this.cuerpo.corta(0.1); this.pon("invulnerable", 1.5); this.hace({ clip: "pararse", dura: 0.9 }); }
  /* ---------- el extintor ---------- */
  /* lo carga a la altura de la cadera */
  lleva(n) {
    this.dejaCosa(); const g = new THREE.Group(), C = new THREE.Box3().setFromObject(n), c = C.getCenter(new THREE.Vector3()); n.visible = true; n.traverse((x) => { x.visible = true; }); n.position.sub(c); g.add(n); this.cosa = g;
    const k = this.cuerpo.caja; k.updateMatrixWorld(true); k.add(g); g.position.set(-0.13, 0.98, 0.23); g.rotation.y = 0.3; const h = this.cuerpo.H.LowerTorso; if (h) h.attach(g);
  }
  dejaCosa() { if (this.cosa) { this.cosa.parent && this.cosa.parent.remove(this.cosa); this.cosa = null; } }
  rocia(si) { this.rociando = si && this.vivo && this.extintor > 0; if (!this.rociando) this.cuerpo.arriba(null); }
  cuadroRociar(dt) {
    const J = this.j, E = J.R.entorno.extintor; if (!this.libre) { this.cuerpo.arriba(null); return; }
    this.cuerpo.arriba("rociar"); this.extintor -= dt; if (this.maneja && this.maneja.persona) this.mira = J.yaw;
    const b = v1.set(this.p.x + Math.sin(this.giro) * 0.55, this.y0 + 1.1, this.p.z + Math.cos(this.giro) * 0.55); J.suenaCada("extintor", 0.17, this.p.x, this.p.z);
    if ((this.boc = (this.boc || 0) - dt) <= 0) { this.boc = 0.035; J.fx.soplo(b, Math.sin(this.giro), Math.cos(this.giro), { n: 2, ang: E.angulo * 0.6, v: 9, c: [0.92, 0.95, 0.98], a: 0.42, t: 1.1, vida: 0.75 }); }
    for (const o of J.rivales(this)) if (this.lejosDe(o) < E.alcance && this.enfrente(o, E.angulo + 12) && this.ve(o)) { o.pon("rociado", 0.3); o.avisale && o.avisale(this); if (o.agarre) o.sueltaPresa(0.3); if (!o.R.no_se_empuja) { const k = E.empuja * (o.R.especial ? E.empuja_especiales : 1) * dt; o.avanza(Math.sin(this.giro) * k, Math.cos(this.giro) * k); if (o.haciendo && !o.haciendo.firme) o.deja(true); } }
    for (const z of J.zonas) if ((z.tipo === "gas" || z.tipo === "lumbre") && Math.hypot(z.x - this.p.x, z.z - this.p.z) < E.alcance + z.radio * 0.6 && Math.abs(dif(Math.atan2(z.x - this.p.x, z.z - this.p.z), this.giro)) < 0.7) z.fuerza -= dt * 0.75;
    if (this.extintor <= 0) { this.extintor = 0; this.rocia(false); this.dejaCosa(); J.mensaje("Extintor vacío", "", 2); }
  }
  muere(de, o) {
    this.rocia(false); this.dejaCosa(); this.agarres.slice().forEach((q) => q.sueltaPresa(0.2)); this.agarres = []; this.fuerteDe = null;
    super.muere(de, o); this.cuerpo.vez("derribado", { dura: 0.8, queda: true }); this.j.cayo(this, de);
  }
  cuadro(dt) {
    const J = this.j, R = J.R;
    this.ultimo += dt; this.cargaSeg = Math.max(0, this.cargaSeg - R.carga_viral.tope_por_segundo * dt);
    if (this.vivo) {
      if (this.pendiente) { const q = this.pendiente; if ((q.t -= dt) <= 0) this.pendiente = null; else if (this.libre) { this.pendiente = null; q.que.length > 1 ? this[q.que]() : this.habilidad(q.que); } }
      const n = this.agarres.length;
      if (n) {
        const B = R.bolita; let v = 0; for (const o of this.agarres) v += o.agarre && o.agarre.q.vida || B.vida_por_segundo;
        this.sumaCarga(R.carga_viral.bolita_por_segundo * n * dt); super.recibe(v * dt, null, { clase: "gas" }); if (Math.random() < dt * 2) J.siente(this, 0.15);
      }
      if (this.tiene("sangrado")) { super.recibe((this.sangra || 3) * dt, null, { clase: "gas" }); if (Math.random() < dt * 5) { this.cuerpo.hueso("LeftLowerLeg", v1); J.fx.salpica(v1, [0.35, 0.02, 0.03], 1, 0.6); } }
      if (this.shock) super.recibe(R.shock_septico.vida_por_segundo * dt, null, { clase: "gas" });
      if (this.tiene("aura")) { const A = R.habilidades.aura_curativa; for (const o of [this, ...J.aliados(this)]) if (o.vivo && this.lejosDe(o) < A.radio) o.cura(A.vida_por_segundo * dt); if (Math.random() < dt * 12) J.fx.chispa.echa({ x: this.p.x + (Math.random() - 0.5) * 1.4, y: this.y0 + 0.2, z: this.p.z + (Math.random() - 0.5) * 1.4, vy: 1.1, vida: 0.9, t0: 0.035, t1: 0.01, c: [0.3, 1, 0.55], a: 0.9 }); }
      if (this.tiene("electrico") && Math.random() < dt * 14) { this.cuerpo.hueso("RightHand", v1); J.fx.chispas(v1, [0.45, 0.8, 1], 1, 1.4); }
    }
    if (this.rociando) this.cuadroRociar(dt);
    super.cuadro(dt);
  }
}

/* ---------- quien se maneja solo del lado humano: pega, esquiva y huye cuando va mal ---------- */
export class Companero {
  constructor(yo) { this.yo = yo; this.t = 0; this.r = Math.random(); this.rumbo = null; }
  piensa(dt) {
    const y = this.yo, J = y.j, q = y.quiere; q.x = q.z = 0; q.correr = false; y.mira = null; this.t -= dt;
    if (y.agarrado || y.agarres.length || y.estado === "arrastrado") { if (this.t <= 0) { this.t = 0.2 + Math.random() * 0.15; y.golpe(); } return; }
    if (!y.libre) return;
    const V = J.rivales(y).filter((o) => y.lejosDe(o) < 11 && !o.colgado && y.ve(o)), o = J.masCerca(y, V), S = J.senuelos[0];
    if (S && (!o || y.lejosDe(o) > 5)) { this.va(S.x, S.z, false); return; }
    if (!o) { if (!this.rumbo || Math.hypot(this.rumbo.x - y.p.x, this.rumbo.z - y.p.z) < 0.7 || this.t < -6) { this.rumbo = J.lugarLibre(y.p, 3, 8); this.t = 0; } if (this.rumbo) this.va(this.rumbo.x, this.rumbo.z, false, 0.6); return; }
    const d = y.lejosDe(o), mal = y.vida < y.vidaMax * 0.35, h = o.haciendo;
    if (d < 2.6 && h && h.pasos && h.k < h.pasos.length && this.t <= 0) { this.t = 0.5; if (Math.random() < 0.5) { const a = o.hacia(y) + (Math.random() < 0.5 ? 1.3 : -1.3); q.x = Math.sin(a); q.z = Math.cos(a); y.rodar(); return; } }
    if (mal && d < 6) { const l = J.lugarLibre(y.p, 5, 11, { x: o.p.x, z: o.p.z, lejos: d + 2 }); if (!this.huye || this.huye.t < J.t) this.huye = l ? { ...l, t: J.t + 2 } : null; if (this.huye) { this.va(this.huye.x, this.huye.z, true); return; } }
    if (d > 1.9) this.va(o.p.x, o.p.z, d > 5); else { y.mira = y.hacia(o); if (this.t <= 0) { this.t = 0.75 + Math.random() * 0.7; Math.random() < 0.28 ? y.fuerte() : y.golpe(); } }
    if (d < 5 && Math.random() < dt * 0.12) y.habilidad(["Z", "X"][Math.random() < 0.6 ? 0 : 1]);
  }
  va(x, z, corre, m = 1) {
    const y = this.yo, M = y.j.mapa; let hx = x, hz = z;
    if (!M.derecho(y.p.x, y.p.z, x, z)) { if (!this.c || this.c.t < y.j.t || Math.hypot(this.c.x - x, this.c.z - z) > 1) this.c = { x, z, t: y.j.t + 1, L: M.camino(y.p.x, y.p.z, x, z) }; while (this.c.L.length && Math.hypot(this.c.L[0][0] - y.p.x, this.c.L[0][1] - y.p.z) < 0.35) this.c.L.shift(); if (!this.c.L.length) return; [hx, hz] = this.c.L[0]; }
    const l = Math.hypot(hx - y.p.x, hz - y.p.z) || 1; y.quiere.x = (hx - y.p.x) / l * m; y.quiere.z = (hz - y.p.z) / l * m; y.quiere.correr = corre;
  }
}
