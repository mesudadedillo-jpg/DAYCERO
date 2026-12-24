/* ==========================================================
   Entorno — las cosas del lugar que se usan, se rompen o hacen daño
     Cosa -> Barricada, Extintor, Trampa, Capsula, Quiste, Casilleros, Expendedora, Camara
     Zona: lo que se queda en el piso o en el aire (gas, ácido, lumbre, charco tóxico)
     Proyectil: lo que vuela (ácido, jabalina, bengala)
   Dónde va cada cosa en cada escenario: juego/lugares.json.
   ========================================================== */
import * as THREE from "three";
import * as SkeletonUtils from "three/addons/utils/SkeletonUtils.js";

const azar = (a, b) => a + Math.random() * (b - a);
const v1 = new THREE.Vector3();

/* metros del centro de cada cosa a su espalda: así queda pegada a la pared */
export const ESPALDA = { extintor: 0.12, lockers: 0.23, expendedora: 0.5, camara: 0.01, capsula: 0.58, quiste: 0.62 };
/* lo que estorba el paso: ancho, fondo y si además tapa la vista */
const BULTO = { lockers: [1.16, 0.5, 1], expendedora: [1, 0.95, 1], capsula: [0.95, 0.95, 1], quiste: [0.8, 0.8, 0] };

export class Cosa {
  constructor(j, tipo, d, gltf) {
    this.j = j; this.tipo = tipo; this.E = j.R.entorno[tipo]; this.x = d.x; this.z = d.z; this.giro = d.giro || 0; this.d = d; this.cerca = 1.55; this.enfria = 0;
    this.caja = new THREE.Group(); this.m = SkeletonUtils.clone(gltf.scene); this.H = {}; this.mallas = [];
    this.m.rotation.y = -Math.PI / 2;                 // los objetos están hechos con el frente hacia +X; aquí todo mira hacia +Z
    this.m.traverse((x) => { this.H[x.name] = x; if (x.isMesh) { x.castShadow = x.receiveShadow = false; this.mallas.push(x); } });
    this.medida = new THREE.Vector3(1.6, 1.4, 0.9); const B = BULTO[tipo]; if (B) { j.mapa.ocupa(d.x, d.z, this.giro, B[0], B[1], B[2]); this.medida.set(B[0], 1.9, B[1]); }
    this.caja.add(this.m); this.caja.position.set(d.x, j.y0 + (d.y || 0), d.z); this.caja.rotation.y = this.giro; j.escena.add(this.caja);
    this.mz = new THREE.AnimationMixer(this.m); this.C = Object.fromEntries(gltf.animations.map((a) => [a.name, a])); this.nace && this.nace();
  }
  anima(n, o = {}) {
    const c = this.C[n]; if (!c) return 0;
    const a = this.mz.clipAction(c); if (this.a && this.a !== a) this.a.fadeOut(0.1);
    a.reset(); a.setLoop(o.repite ? THREE.LoopRepeat : THREE.LoopOnce, Infinity); a.clampWhenFinished = true; a.timeScale = o.ritmo || 1; if (o.hasta) a.time = o.hasta; a.play(); if (o.quieta) { this.mz.update(0); a.paused = true; } this.a = a; return c.duration / (o.ritmo || 1);
  }
  lejosDe(p) { return Math.hypot(p.x - this.x, p.z - this.z); }
  etiqueta() { return null; }
  /* mantener `s` segundos para usarlo; se corta si le pegan o si se suelta el botón */
  mantiene(q, s, clip, listo) { q.giro = Math.atan2(this.x - q.p.x, this.z - q.p.z); q.hace({ clip, repite: true, dura: s, usando: this, fin: (c) => { this.j.mando.progreso(null); if (!c) listo(); }, cuadro: (dt, t) => { if (q === this.j.jugador) this.j.mando.progreso(t / s); } }); }
  usa() { /* cada cosa hace lo suyo */ }
  cuadro(dt) { if (this.enfria > 0) this.enfria -= dt; this.mz.update(dt); }
  quita() { this.mz.stopAllAction(); this.j.escena.remove(this.caja); }
}

export class Barricada extends Cosa {
  nace() {
    this.cerca = 1.9; this.vida = 0; this.sola = this.mallas.map((x) => x.material); this.fantasma = new THREE.MeshBasicMaterial({ color: 0x58b7ff, transparent: true, opacity: 0.16, depthWrite: false });
    this.id = this.j.tapas.length + 1; this.j.tapas.push(this); this.d.puesta ? this.pon() : this.apaga();
  }
  apaga() { this.vida = 0; this.puesta = false; this.mz.stopAllAction(); this.mallas.forEach((x) => { x.material = this.fantasma; }); this.caja.visible = !this.d.temporal; this.destapa(); }
  pon() { this.puesta = true; this.vida = this.vidaMax = this.d.vida || this.E.vida; this.caja.visible = true; this.mz.stopAllAction(); this.mallas.forEach((x, i) => { x.material = this.sola[i]; }); const L = this.tipo === "lockers"; this.celdas = this.j.mapa.tapar(this.x, this.z, this.giro, L ? 1.5 : this.d.ancho || 2, 0.75, this.id); }
  destapa() { if (this.celdas) { for (const c of this.celdas) if (this.j.mapa.tapa[c] === this.id) this.j.mapa.tapa[c] = 0; this.celdas = null; } }
  etiqueta(q) { return q.bando === "humano" && !this.puesta && !this.d.temporal ? "Armar barricada" : null; }
  usa(q) { q.suena("madera"); this.mantiene(q, this.E.armar, "armar", () => { q.suena("golpe_fuerte"); this.pon(); this.j.alejaDe(this); }); }
  dana(d, de, clase) {
    if (!this.puesta) return;
    this.vida -= d; this.j.suena(clase === "acido" ? "acido" : this.tipo === "lockers" ? "metal" : "madera", this.x, this.z, 1); this.anima("golpes", { ritmo: 1.6 }); this.j.ruido(this.x, this.z, 10);
    this.j.fx.chispas({ x: this.x, y: this.j.y0 + 0.9, z: this.z }, clase === "acido" ? [0.5, 1, 0.2] : [0.8, 0.6, 0.35], 6, 1.8);
    if (this.vida <= 0) this.rompe();
  }
  rompe() { this.puesta = false; this.vida = 0; this.destapa(); this.j.suena("truena", this.x, this.z, 1.2); const t = this.anima("romper", { ritmo: 1.2 }); this.seVa = Math.max(1.6, t + 1.2); }
  cuadro(dt) {
    super.cuadro(dt);
    if (this.seVa > 0 && (this.seVa -= dt) <= 0) { if (this.d.temporal) this.j.quitaCosa(this); else this.apaga(); }
    if (this.puesta && this.d.dura && (this.d.dura -= dt) <= 0) this.rompe();
  }
  quita() { this.destapa(); super.quita(); }
}

export class Extintor extends Cosa {
  nace() { this.hay = true; this.nodo = this.H.extintor; }
  etiqueta(q) { return q.bando === "humano" && this.hay && !(q.extintor > 0) ? "Tomar extintor" : null; }
  usa(q) {
    this.mantiene(q, 0.55, "usar", () => {
      this.hay = false; this.anima("abrir", { ritmo: 2 }); q.suena("metal", 0.6); q.extintor = this.E.carga; const n = this.nodo; if (n) { n.visible = false; q.lleva(n.clone(true)); }
      this.j.mensaje("Extintor", "Mantén «Rociar»: los empuja y limpia el gas. Al Guardia no lo mueve.", 4);
    });
  }
}

export class Trampa extends Cosa {
  nace() { this.lista = true; }
  etiqueta(q) { return q.bando === "humano" && !this.lista && !this.con ? "Rearmar trampa" : null; }
  usa(q) { this.mantiene(q, this.E.rearmar, "armar", () => { this.lista = true; this.mz.stopAllAction(); q.suena("metal", 0.5); this.gracia = 1.5; }); }
  cuadro(dt) {
    super.cuadro(dt); if (this.gracia > 0) { this.gracia -= dt; return; }
    if (this.con) { const o = this.con; if (!o.vivo || o.estado !== "atrapado") { this.con = null; this.a && this.a.fadeOut(0.2); } else { o.p.x += (this.x - o.p.x) * 0.2; o.p.z += (this.z - o.p.z) * 0.2; } return; }
    if (!this.lista) return;
    for (const o of this.j.todos()) {
      if (!o.vivo || o.alto > 0.2 || o.colgado || o.tiene("invulnerable") || this.lejosDe(o.p) > this.E.radio) continue;
      this.lista = false; this.anima("cerrar", { ritmo: 1.6 }); this.j.suena("trampa", this.x, this.z, 1.2); this.j.ruido(this.x, this.z, 12);
      if (o.haciendo) o.deja(true); if (o.agarre) o.soltar();
      o.recibe(this.E.dano, null, { clase: "trampa" }); if (o.vivo) { this.con = o; o.cae("atrapado", this.E.atrapa * (o.R.especial ? 0.6 : 1), "atrapado"); setTimeout(() => { if (this.con === o) this.anima("forcejeo", { repite: true }); }, 260); }
      if (o.bando === "infectado") this.j.letrero(o, "¡Atrapado!"); break;
    }
  }
}

export class Capsula extends Cosa {
  nace() { this.usos = this.E.usos; this.anima("activa", { repite: true }); this.cerca = 1.7; }
  etiqueta(q) { return q.bando === "humano" && this.usos > 0 ? "Jeringa Milagrosa" : null; }
  usa(q) {
    this.anima("abrir", { ritmo: 1.4 }); this.mantiene(q, this.E.usar, "usar", () => {
      this.usos--; this.anima("dispensar", { ritmo: 1.5 }); q.hace({ clip: "inyectarse", dura: 1.2, ritmo: 1.5, pasos: [[0.45, () => { q.suena("cura", 1.2); q.purga(100); q.pon("milagrosa", this.j.R.jeringa_milagrosa.dura); q.cuerpo.flash(0.4, 0.8, 1, 0.7); this.j.mensaje("Jeringa Milagrosa", "Carga viral a 0, 20 % más daño y 10 % más velocidad por 20 segundos.", 4); }]] });
    });
  }
}

export class Quiste extends Cosa {
  nace() { this.usos = this.E.usos; this.anima("latir", { repite: true }); this.cerca = 1.6; }
  etiqueta(q) { return this.usos > 0 && !q.tiene("ventaja") ? (q.bando === "humano" ? "Jeringa Infectada (te conviertes)" : "Jeringa Infectada") : null; }
  usa(q) {
    this.anima("alterado", { repite: true }); this.mantiene(q, this.E.usar, "usar", () => {
      this.usos--; this.anima("latir", { repite: true }); q.suena("gruñe", 1.2); const V = this.j.R.jeringa_infectada;
      if (q.bando === "humano") this.j.convierte(q, true); else { q.vidaMax = Math.round(q.vidaMax * V.vida); q.vida = q.vidaMax; q.pon("ventaja", 999); q.cuerpo.flash(0.6, 1, 0.1, 0.8); }
    });
  }
}

export class Casilleros extends Cosa {
  etiqueta(q) { return q.bando === "humano" ? (this.dentro === q ? "Salir" : this.dentro ? null : "Esconderte") : null; }
  usa(q) {
    if (this.dentro === q) { this.sal(q); return; }
    const visto = this.j.infectados.some((o) => o.vivo && o.maneja && o.maneja.vio === q && o.lejosDe(q) < this.E.radio_descubre);
    this.anima("abrir", { ritmo: 2.2 }); q.suena("metal", 0.4);
    q.hace({ clip: "usar", dura: this.E.esconder, fin: (c) => { if (c) return; this.dentro = q; q.escondido = this; q.cuerpo.caja.visible = false; q.vx = q.vz = 0; q.cae("escondido", 0, null); q.p.x = this.x; q.p.z = this.z; if (q === this.j.jugador) { this.j.yaw = this.giro; this.j.pitch = 0; this.caja.visible = false; } this.visto = visto; this.t = visto ? 1.6 : 0; this.j.infectados.forEach((o) => { if (o.maneja && !visto) o.maneja.vio = null; }); } });
  }
  sal(q, golpe) { this.dentro = null; q.escondido = null; this.caja.visible = true; q.cuerpo.caja.visible = true; q.p.x = this.x + Math.sin(this.giro) * 0.95; q.p.z = this.z + Math.cos(this.giro) * 0.95; q.suelta(); q.giro = this.giro; this.anima("abrir", { ritmo: 2.4 }); q.suena("metal", 0.5); q.pon("invulnerable", golpe ? 0 : 0.6); if (golpe) { q.recibe(this.E.dano, golpe, { derriba: 0.8 }); } }
  cuadro(dt) {
    super.cuadro(dt); const q = this.dentro; if (!q) return; if (!q.vivo) { this.sal(q); return; }
    // el que lo vio entrar llega, golpea la puerta y lo saca
    if (this.visto) for (const o of this.j.infectados) if (o.vivo && this.lejosDe(o.p) < 1.9 && !o.colgado) { if (!this.golpeando) { this.golpeando = true; this.anima("golpes", { repite: true }); } this.j.suenaCada("metal", 0.35, this.x, this.z); this.j.siente(q, 0.12); if ((this.t -= dt) <= 0) { this.visto = false; this.golpeando = false; this.sal(q, o); } break; }
  }
}

export class Expendedora extends Cosa {
  nace() { this.anima("parpadear", { repite: true }); }
  etiqueta(q) { return q.bando === "humano" && this.enfria <= 0 ? "Hacer ruido" : null; }
  usa(q) { this.enfria = this.E.enfria; q.giro = Math.atan2(this.x - q.p.x, this.z - q.p.z); q.hace({ clip: "zafarse", dura: 0.5, ritmo: 1.5, pasos: [[0.2, () => { this.suena = this.E.dura; this.anima("vender"); }]] }); }
  cuadro(dt) { super.cuadro(dt); if (this.suena > 0) { this.suena -= dt; if (this.j.suenaCada("metal", 0.55, this.x, this.z)) this.j.ruido(this.x, this.z, this.E.ruido); if (this.suena <= 0) this.anima("parpadear", { repite: true }); } }
}

export class Camara extends Cosa {
  nace() { this.anima("vigilar", { repite: true }); this.cerca = 2.4; }
  etiqueta(q) { return q.bando === "humano" && this.enfria <= 0 ? "Que BARK la hackee" : null; }
  usa(q) { this.mantiene(q, this.E.hackear, "especial" in q.cuerpo.clips && q.id === "josh" ? "especial" : "usar", () => { this.enfria = this.E.dura + 12; this.anima("hackeada", { repite: true }); q.suena("bark", 1.2); this.j.mensaje("Cámara hackeada", "Ves dónde están todos durante 12 segundos.", 3); this.j.revela(this.E.dura, (o) => (o.R.especial ? 0xff4038 : 0xffb347)); }); }
}

export const COSAS = { barricada: Barricada, extintor: Extintor, trampa: Trampa, capsula: Capsula, quiste: Quiste, lockers: Casilleros, expendedora: Expendedora, camara: Camara };

/* ---------- zonas ---------- */
const TIPOS = {
  gas: { c: [0.78, 0.72, 0.18], n: 15 }, acido: { c: [0.42, 0.95, 0.12], n: 7, mancha: 0x3c9a10 }, toxico: { c: [0.35, 0.5, 0.12], n: 5, mancha: 0x3c5a12 }, lumbre: { c: [1, 0.45, 0.1], n: 34, mancha: 0x401505 }
};
export class Zona {
  constructor(j, o) { this.j = j; Object.assign(this, o); this.t = 0; this.T = TIPOS[o.tipo]; this.e = 0; this.fuerza = 1; if (this.T.mancha) this.mancha = j.fx.charco(o.x, o.z, o.radio, this.T.mancha, o.dura + 0.6, o.tipo === "lumbre" ? 1.4 : 0.35); if (o.tipo === "gas") for (let i = 0; i < 26; i++) this.bocanada(true); }
  dentro(p) { return Math.hypot(p.x - this.x, p.z - this.z) < this.radio; }
  bocanada(nace) {
    const a = azar(0, 6.28), r = this.radio * Math.sqrt(Math.random()) * 0.92, x = this.x + Math.cos(a) * r, z = this.z + Math.sin(a) * r, y = this.j.y0, c = this.T.c, F = this.j.fx;
    if (!this.j.mapa.ve(this.x, this.z, x, z)) return;
    if (this.tipo === "gas") F.humo.echa({ x: nace ? this.x : x, y: y + azar(0.2, 1.6), z: nace ? this.z : z, vx: nace ? (x - this.x) * 1.6 : azar(-0.15, 0.15), vy: azar(0, 0.12), vz: nace ? (z - this.z) * 1.6 : azar(-0.15, 0.15), vida: azar(1.8, 3), t0: 0.5, t1: azar(1, 1.5), c, a: 0.34 * this.fuerza, freno: nace ? 1.6 : 0.3, entra: 0.25 });
    else if (this.tipo === "lumbre") { F.chispa.echa({ x, y: y + 0.05, z, vy: azar(0.9, 1.9), vida: azar(0.35, 0.7), t0: azar(0.12, 0.26), t1: 0.03, c: [1, azar(0.3, 0.6), 0.08], a: 0.55, cae: -0.6 }); if (Math.random() < 0.12) F.humo.echa({ x, y: y + 0.8, z, vy: 0.8, vida: 1.4, t0: 0.2, t1: 0.8, c: [0.08, 0.08, 0.08], a: 0.35 }); }
    else { F.gota.echa({ x, y: y + 0.03, z, vy: azar(0.25, 0.6), vida: azar(0.3, 0.7), t0: azar(0.015, 0.04), t1: 0.01, c, a: 0.9 }); if (Math.random() < 0.3) F.humo.echa({ x, y: y + 0.1, z, vy: 0.45, vida: 1.1, t0: 0.12, t1: 0.42, c, a: 0.2 }); }
  }
  cuadro(dt) {
    this.t += dt; if (this.t > this.dura || this.fuerza <= 0.15) return false;
    this.e += dt * this.T.n * (this.tipo === "gas" ? this.radio / 2.4 : 1); while (this.e > 1) { this.e--; this.bocanada(false); }
    const J = this.j;
    for (const o of J.todos()) {
      if (!o.vivo || o.colgado || !this.dentro(o.p)) continue;
      if (this.tipo === "gas" || this.tipo === "toxico") { if (o.bando === "humano" && !o.escondido) { o.sumaCarga(J.R.carga_viral.gas_por_segundo * this.fuerza * dt); o.pon(this.tipo === "gas" ? "gaseado" : "intoxicado", 0.25); if (this.tipo === "gas" && Math.random() < dt * 0.5) o.tose(); } }
      else if (this.tipo === "acido") { if (o.bando === "humano") { o.recibe(this.vida * dt, null, { clase: "acido", suave: true }); if (Math.random() < dt * 4) o.suena("acido", 0.5); } }
      else if (o.bando === "infectado") { o.recibe(this.vida * dt, null, { clase: "lumbre", suave: true }); if (!o.R.especial && !(o.haciendo && o.haciendo.firme)) o.empuja(o.p.x - this.x, o.p.z - this.z, 0.55); }
      else o.recibe(this.vida * 0.35 * dt, null, { clase: "lumbre", suave: true });
    }
    return true;
  }
  quita() { if (this.mancha) this.mancha.t = Math.max(this.mancha.t, this.mancha.s - 0.8); }
}

/* ---------- proyectiles ---------- */
const FORMAS = {
  acido: () => new THREE.Mesh(new THREE.IcosahedronGeometry(0.11, 1), new THREE.MeshStandardMaterial({ color: 0x7bea2a, emissive: 0x4fc010, emissiveIntensity: 1.6, roughness: 0.15 })),
  jabalina: () => { const g = new THREE.Group(), m = new THREE.MeshStandardMaterial({ color: 0xc9d2da, metalness: 0.85, roughness: 0.3 }), a = new THREE.Mesh(new THREE.CylinderGeometry(0.014, 0.014, 2, 7), m), p = new THREE.Mesh(new THREE.ConeGeometry(0.024, 0.2, 7), m); a.rotation.x = p.rotation.x = Math.PI / 2; p.position.z = 1.1; g.add(a, p); return g; },
  bengala: () => new THREE.Mesh(new THREE.CylinderGeometry(0.02, 0.02, 0.24, 8), new THREE.MeshStandardMaterial({ color: 0xc02318, emissive: 0xff5a1a, emissiveIntensity: 2 }))
};
export class Proyectil {
  constructor(j, o) { this.j = j; Object.assign(this, o); this.m = FORMAS[o.forma](); this.dio = new Set(); this.va = 0; j.escena.add(this.m); this.pone(); }
  pone() { this.m.position.set(this.x, this.y, this.z); if (this.forma === "jabalina") this.m.lookAt(this.x + this.vx, this.y + this.vy, this.z + this.vz); }
  cuadro(dt) {
    const J = this.j, M = J.mapa, n = 3;
    for (let i = 0; i < n; i++) {
      const h = dt / n; this.x += this.vx * h; this.y += this.vy * h; this.z += this.vz * h; this.vy -= (this.cae || 0) * h; this.va += Math.hypot(this.vx, this.vz) * h;
      if (!this.pasa) for (const o of J.rivales(this.de)) { if (this.dio.has(o) || Math.hypot(o.p.x - this.x, o.p.z - this.z) > this.radio + 0.12 || (!o.colgado && this.y > J.y0 + 2)) continue; this.dio.add(o); if (this.toca(o) === null) continue; if (!this.atraviesa) return this.acabo(); }
      const c = M.celda(this.x, this.z); if (c < 0) return this.acabo();
      if (M.tapa[c] && this.y < J.y0 + 1.3 && this.tapa) { this.tapa(M.tapa[c]); return this.acabo(); }
      if (M.muro[c] && this.y > J.y0 + 0.9 && this.va > 0.5) { J.fx.chispas({ x: this.x, y: this.y, z: this.z }, [0.9, 0.85, 0.7], 6, 1.5); return this.acabo(true); }
      if (this.y <= J.y0 + 0.05 || (this.alcance && this.va > this.alcance)) return this.acabo();
    }
    if (this.forma !== "jabalina") { const c = this.forma === "acido" ? [0.45, 1, 0.15] : [1, 0.5, 0.15]; (this.forma === "acido" ? J.fx.gota : J.fx.chispa).echa({ x: this.x, y: this.y, z: this.z, vx: azar(-0.3, 0.3), vy: azar(-0.2, 0.4), vz: azar(-0.3, 0.3), vida: 0.4, t0: 0.05, t1: 0.01, c, a: 0.9, cae: 3 }); this.m.rotation.x += dt * 9; }
    this.pone(); return true;
  }
  acabo() { if (this.acaba && !this.fin) { this.fin = true; const M = this.j.mapa; let x = this.x, z = this.z; const c = M.libre[M.celda(x, z)] ? -1 : M.cerca(x, z, 5); if (c >= 0) [x, z] = M.centro(c); this.acaba(x, z); } return false; }
  quita() { this.j.escena.remove(this.m); this.m.traverse((x) => { if (x.isMesh) { x.geometry.dispose(); x.material.dispose(); } }); }
}
