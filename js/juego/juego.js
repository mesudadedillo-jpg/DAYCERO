/* ==========================================================
   Juego — la práctica dentro de un escenario (la abre js/taller3d.js con «Practicar»)
   Junta todo: a quién manejas, quién va contra ti, las cosas del lugar, la cámara y el reloj.
   Qué hace cada quien está en humano.js, infectado.js, habilidades.js y entorno.js; los números, en juego/reglas.json.
   ========================================================== */
import * as THREE from "three";
import REGLAS from "../../juego/reglas.json";
import LUGARES from "../../juego/lugares.json";
import { CELDA, LEJOS, mapaDePiso } from "../mapa3d.js";
import { conVersion } from "../rutas3d.js";
import { dif, entre } from "./actor.js";
import { Cuerpo, animaciones } from "./cuerpo.js";
import { Efectos } from "./efectos.js";
import { COSAS, Proyectil, Zona } from "./entorno.js";
import { Companero, Humano } from "./humano.js";
import { Infectado, Instinto } from "./infectado.js";
import { Mando } from "./mando.js";
import { Menu } from "./menu.js";
import { proponer } from "./proponer.js";
import { sonidos } from "./sonidos.js";

const v1 = new THREE.Vector3(), azar = (a, b) => a + Math.random() * (b - a);
const HORDA = ["comun", "corredor", "bata", "guardia"];

/* tú: lo que diga el mando, visto desde la cámara */
class Persona {
  constructor(yo) { this.yo = yo; this.persona = true; }
  piensa() {
    const y = this.yo, J = y.j, p = J.mando.palanca(), q = y.quiere, a = J.yaw; y.mira = null;
    const x = p.x * p.m / (Math.hypot(p.x, p.z) || 1), z = p.z * p.m / (Math.hypot(p.x, p.z) || 1);
    q.x = -Math.cos(a) * x - Math.sin(a) * z; q.z = Math.sin(a) * x - Math.cos(a) * z; q.correr = p.c;
    if (y.rociando) y.mira = a;
  }
}

export class Juego {
  constructor(ctx) {
    Object.assign(this, ctx); this.R = REGLAS; this.ritmo = REGLAS.ritmo_practica; this.sonidos = sonidos; this.t = 0; this.moldes = new Map(); this.tam = { w: 1, h: 1 };
    this.humanos = []; this.infectados = []; this.cosas = []; this.tapas = []; this.zonas = []; this.vuelan = []; this.senuelos = []; this.campos = new Map(); this.faltan = []; this.yaw = 0; this.pitch = 0.16; this.dist = 2.8; this.tP = this.tL = 0; this.kL = 1; this.tem = 0; this.fTem = 0; this.piv = new THREE.Vector3(); this.cada = {}; this.sostiene = {}; this.listo = false;
    this.cont.classList.add("jugando"); document.body.classList.add("jugando");
    if (!document.querySelector("link[data-juego]")) { const l = document.createElement("link"); l.rel = "stylesheet"; l.href = conVersion("css/juego.css"); l.dataset.juego = "1"; document.head.appendChild(l); }
    const lug = LUGARES[this.lugar]; this.y0 = this.inicio[1] - 1.6; if (lug) this.inicio = [lug.inicio[0], this.inicio[1], lug.inicio[1], lug.inicio[2]]; this.punto = this.inicio; this.mapa = mapaDePiso(this.modelo, this.y0, this.ignora);
    this.techo = this.altoDelTecho(); this.alcanza = this.mapa.mide(this.punto[0], this.punto[2], 60, new Float32Array(this.mapa.nx * this.mapa.nz));
    this.fx = new Efectos(this.escena, this.y0, this.movil);
    this.mira();
  }
  altoDelTecho() { const B = new THREE.Box3(); let y = Infinity; this.modelo.traverse((x) => { if (x.isMesh && this.ignora(x) && x.name.startsWith("techo")) { B.setFromObject(x); y = Math.min(y, B.min.y); } }); return y === Infinity ? null : y; }

  /* ---------- elegir ---------- */
  menu() { this.parado = true; this.elige = new Menu(this, (op) => { this.elige = null; this.empieza(op); }, () => { if (this.jugador) { this.elige = null; this.parado = false; } else this.alSalir(); }); }

  /* ---------- bajar modelos ---------- */
  async carga(id, entero) {
    if (this.moldes.has(id)) return this.moldes.get(id);
    const M = this.modelos[id], p = Promise.all([this.descargar(M.archivo), this.comun || (this.comun = this.descargar("modelos/animaciones/cuerpo.glb"))]).then(async ([g, c]) => {
      const molde = this.copia(g.scene); if (!entero) await this.achicar(molde);
      return { molde, clips: animaciones(M.archivo, g, c), V: M.velocidades };
    });
    this.moldes.set(id, p); p.catch(() => this.moldes.delete(id));
    const r = await p; this.moldes.set(id, r); return r;
  }
  async cargaCosas() {
    const L = (LUGARES[this.lugar] || {}).cosas, T = new Set((L ? L.map((d) => d[0]) : Object.keys(COSAS)).map((t) => REGLAS.entorno[t].modelo)); T.add("lockers"); T.add("barricada");
    const G = {}; await Promise.all([...T].map(async (n) => { try { G[n] = await this.descargar(`modelos/objetos/${n}.glb`); } catch (e) { /* sin esa cosa se juega igual */ } }));
    this.objetos = G; this.lugares = L || proponer(this);
  }
  ponCosas() {
    this.cosas.slice().forEach((c) => this.quitaCosa(c)); this.tapas = [];
    for (const [tipo, x, z, gira, o] of this.lugares) { const g = this.objetos[REGLAS.entorno[tipo].modelo]; if (g) this.cosas.push(new COSAS[tipo](this, tipo, { x, z, giro: THREE.MathUtils.degToRad(gira || 0), ...(o || {}) }, g)); }
    this.mapa.mide(this.punto[0], this.punto[2], 60, this.alcanza, 1);
  }
  quitaCosa(c) { const i = this.cosas.indexOf(c); if (i >= 0) this.cosas.splice(i, 1); c.quita(); }

  /* ---------- empezar ---------- */
  /* op = { bando: "humano" | "infectado", yo: id, contra: [ids], cuantos } */
  async empieza(op) {
    this.op = op; const mio = this.turnoCarga = (this.turnoCarga || 0) + 1; this.parado = true; this.cargando(true, "Preparando el lugar…");
    try {
      const mi = op.bando === "humano" ? REGLAS.humanos[op.yo] : REGLAS.infectados[op.yo], otros = op.bando === "humano" ? op.contra.map((i) => REGLAS.infectados[i]) : op.contra.map((i) => REGLAS.humanos[i]);
      const ids = new Set(otros.map((x) => x.modelo)); if (op.bando === "infectado" || op.contra.includes("alfa")) ids.add("comun"); if (op.bando === "infectado" && op.yo === "alfa") ids.add("corredor");
      const T = [this.carga(mi.modelo, true), this.cargaCosas(), ...[...ids].map((i) => this.carga(i))]; let n = 0; T.forEach((p) => p.then(() => this.cargando(true, `Preparando el lugar… ${Math.round(++n / T.length * 100)} %`)).catch(() => {})); await Promise.all(T);
    } catch (e) { if (mio === this.turnoCarga) { this.cargando(true, "No se pudo bajar. Revisa tu conexión."); setTimeout(() => { if (!this.fin) { this.cargando(false); this.menu(); } }, 1800); } return; }
    if (this.fin || mio !== this.turnoCarga) return;
    this.reinicia(); this.nitido.espera(2500); await this.compila(); if (this.fin) return;
    this.cargando(false); this.parado = false; this.listo = true; sonidos.enciende();
    const C = op.bando === "humano"; this.mando.mensaje(this.jugador.nombre, this.mando.tactil ? (C ? "Pulgar izquierdo camina (hasta el tope, corre) y el derecho gira la cámara." : "Encuéntralos. Z, X y C son tus ataques.") : "WASD, ratón, J golpe, espacio rodar, Z X C, E usar.", 5);
  }
  cargando(si, t) { if (!this.nCarga) { this.nCarga = document.createElement("div"); this.nCarga.className = "jg-negro on"; this.nCarga.style.zIndex = 4; this.nCarga.innerHTML = "<b></b>"; this.nCarga.style.position = "absolute"; } if (si) { this.nCarga.firstChild.textContent = t; if (!this.nCarga.parentNode) this.cont.appendChild(this.nCarga); } else this.nCarga.remove(); }
  /* todos a su lugar, con la vida completa */
  reinicia() {
    const op = this.op; [...this.humanos, ...this.infectados].forEach((a) => { if (a.haciendo) a.deja(true); this.escena.remove(a.cuerpo.caja); a.quita(); }); this.humanos = []; this.infectados = []; this.zonas.forEach((z) => z.quita()); this.zonas = []; this.vuelan.forEach((p) => p.quita()); this.vuelan = []; this.senuelos = []; this.campos.clear(); this.faltan = []; this.fx.vivos.slice().forEach((e) => this.fx.corta(e)); this.ponCosas(); this.cayoTodo = false; this.conteo = this.conteo || 0;
    const [x, , z, g] = this.punto, c = this.mapa.cerca(x, z, 12), [cx, cz] = c >= 0 ? this.mapa.centro(c) : [x, z];
    this.jugador = this.nuevo(op.yo, op.bando, cx, cz, Math.PI - THREE.MathUtils.degToRad(g || 0)); this.jugador.maneja = new Persona(this.jugador); for (const l of ["z", "x", "c"]) this.jugador.enfria[l] = 0; this.jugador.linterna = true; this.jugador.pon("invulnerable", 1.5); this.yaw = this.jugador.giro; this.pitch = 0.16; this.piv.copy(this.jugador.p).setY(this.y0 + 1.5);
    if (!this.mando) this.mando = new Mando(this); this.mando.jugador(this.jugador); this.mando.negro(null);
    if (op.bando === "humano") { const L = []; for (let i = 0; i < op.cuantos; i++) L.push(op.contra[i % op.contra.length]); if (op.contra.length === 1 && op.contra[0] === "alfa") { L.length = 1; L.push("comun", "comun", "comun"); } L.forEach((id, i) => this.aparece(id, "infectado", i === 0 ? "quieto" : null)); }
    else { const A = op.yo === "alfa" ? ["comun", "corredor", "comun", "comun"] : REGLAS.infectados[op.yo].especial ? ["comun"] : ["comun", "comun"]; A.forEach((id) => this.aparece(id, "infectado", "quieto", 2, 4.5)); for (let i = 0; i < op.cuantos; i++) this.aparece(op.contra[i % op.contra.length], "humano"); }
    this.tam = { w: this.cont.clientWidth, h: this.cont.clientHeight };
  }
  nuevo(id, bando, x, z, giro) {
    const R = (bando === "humano" ? REGLAS.humanos : REGLAS.infectados)[id], M = this.moldes.get(R.modelo), c = new Cuerpo(M.molde, M.clips, this.sombra()), a = bando === "humano" ? new Humano(this, id, R, c) : new Infectado(this, id, R, c);
    a.V = M.V; a.coloca(x, z, giro); this.escena.add(c.caja); (bando === "humano" ? this.humanos : this.infectados).push(a); return a;
  }
  aparece(id, bando, modo, min = 6.5, max = 14) {
    const p = this.jugador.p, L = this.lugarLibre(p, min, max, null, true) || this.lugarLibre(p, 3, max) || { x: p.x, z: p.z }, a = this.nuevo(id, bando, L.x, L.z, azar(0, 6.28));
    if (bando === "humano") a.maneja = new Companero(a); else { a.maneja = new Instinto(a, "quieto"); if (Math.random() < 0.4 && id === "comun") a.quieto = "agazapado"; if (id === "gancho" && this.techo && Math.random() < 0.6) { a.colgado = true; a.quieto = "colgado"; a.sube = a.techoA(this.techo - this.y0); a.alto = a.sube; a.enTecho = 40; } }
    a.cuerpo.va(1); return a;
  }

  /* ---------- quién es quién ---------- */
  todos() { return this.humanos.concat(this.infectados); }
  rivales(y) { return (y.bando === "humano" ? this.infectados : this.humanos).filter((o) => o.vivo && !o.escondido); }
  aliados(y) { return (y.bando === "humano" ? this.humanos : this.infectados).filter((o) => o !== y); }
  masCerca(y, L) { let m = null, d = 1e9; for (const o of L) { const q = y.lejosDe(o); if (q < d) { d = q; m = o; } } return m; }
  caidos(p, r) { return this.infectados.filter((o) => !o.vivo && o.tMuerto > 0.6 && o.tMuerto < 7 && Math.hypot(o.p.x - p.x, o.p.z - p.z) < r); }
  /* de los comunes solo atacan dos a la vez; los demás rodean */
  turno(y, o) { if (y.R.especial) return true; let n = 0; for (const q of this.infectados) if (q !== y && q.vivo && !q.R.especial && ((q.agarre && q.agarre.o === o) || (q.haciendo && q.haciendo.a === o && q.lejosDe(o) < 2.6))) n++; return n < (o.agarres && o.agarres.length ? 3 : 2); }
  /* cuántos pasos hay de cada lugar hasta él; lo comparten todos los que lo siguen */
  campo(o) {
    let c = this.campos.get(o); if (!c) this.campos.set(o, c = { a: new Float32Array(this.mapa.nx * this.mapa.nz), k: -2, t: -9 });
    const k = this.mapa.celda(o.p.x, o.p.z); if ((k !== c.k && this.t - c.t > 0.14) || this.t - c.t > 1) { c.k = k; c.t = this.t; this.mapa.mide(o.p.x, o.p.z, 34, c.a, 7); } return c.a;
  }
  /* un lugar libre entre min y max metros de p, al que sí se pueda llegar; oculto = de preferencia donde no se vea */
  lugarLibre(p, min, max, evita, oculto) {
    let otro = null;
    for (let i = 0; i < 70; i++) { const a = azar(0, 6.28), r = azar(min, max), x = p.x + Math.sin(a) * r, z = p.z + Math.cos(a) * r, c = this.mapa.celda(x, z); if (c < 0 || !this.mapa.libre[c] || this.mapa.tapa[c] || this.alcanza[c] >= LEJOS) continue; if (evita && Math.hypot(evita.x - x, evita.z - z) < evita.lejos) continue; const q = { x, z }; if (oculto && i < 45 && this.mapa.ve(p.x, p.z, x, z)) { otro = otro || q; continue; } return q; }
    return otro;
  }
  enGas(p) { return this.zonas.some((z) => z.tipo === "gas" && z.dentro(p)); }

  /* ---------- lo que pasa ---------- */
  golpea(y, G) {
    let dio = 0; const fuerte = G.dano >= 24, d = G.dano * y.fuerza();
    for (const o of this.rivales(y)) {
      if (o.colgado || y.lejosDe(o) > G.alcance + (o.radio - 0.42) || !y.enfrente(o, G.angulo || 90) || !y.ve(o)) continue;
      if (o.recibe(d, y, { empuja: G.empuja, aturde: G.aturde, carga: G.carga }) === null) continue; dio++;
      if (y.tiene("electrico")) { const q = this.masCerca(o, this.rivales(y).filter((w) => w !== o && w.lejosDe(o) < 3)); o.cuerpo.hueso("UpperTorso", v1); this.fx.chispas(v1, [0.45, 0.8, 1], 14, 3); o.suena("chispa", 0.8); if (q) q.recibe(d * 0.5, y, { clase: "golpe" }); }
    }
    if (dio) { y.suena(fuerte ? "golpe_fuerte" : "golpe"); if (y === this.jugador || y.bando === "infectado") this.pausa(fuerte ? 0.085 : 0.045); if (y === this.jugador) this.tiembla(fuerte ? 0.045 : 0.02, 0.18); }
    else if (y.bando === "infectado") { const id = this.tapaEnfrente(y); if (id) this.danaTapa(id, 14 * (y.R.puertas || 1), y); }
    if (y.bando === "humano" && G.ruido) this.ruido(y.p.x, y.p.z, dio ? G.ruido : G.ruido * 0.6);
    return dio;
  }
  tapaEnfrente(y) { const M = this.mapa, s = Math.sin(y.giro), c = Math.cos(y.giro); for (const d of [0.4, 0.65, 0.9, 1.15]) { const k = M.celda(y.p.x + s * d, y.p.z + c * d); if (k >= 0 && M.tapa[k]) return M.tapa[k]; } return 0; }
  danaTapa(id, d, de, clase) { const c = this.tapas[id - 1]; if (c) c.dana(d, de, clase); }
  /* un estorbo que alguien pone peleando */
  barrera(que, x, z, giro, H) { const g = this.objetos[que]; if (!g) return; const c = new COSAS.barricada(this, "barricada", { x, z, giro, puesta: true, temporal: true, vida: H.vida, dura: H.dura }, g); c.tipo = que; this.cosas.push(c); this.suena(que === "lockers" ? "metal" : "madera", x, z, 1.3); this.suena("golpe_fuerte", x, z, 1); this.alejaDe(c); }
  /* que nadie se quede adentro de algo que acaba de aparecer */
  alejaDe(c) { for (const o of this.todos()) if (o.vivo && !this.mapa.pasa(o.p.x, o.p.z)) { const s = Math.sin(c.giro), k = Math.cos(c.giro), l = (o.p.x - c.x) * s + (o.p.z - c.z) * k >= 0 ? 1 : -1; for (let i = 0; i < 12 && !this.mapa.pasa(o.p.x, o.p.z); i++) { o.p.x += s * l * 0.12; o.p.z += k * l * 0.12; } } this.campos.forEach((q) => { q.t = -9; }); }
  zona(o) { this.zonas.push(new Zona(this, o)); }
  proyectil(o) { this.vuelan.push(new Proyectil(this, o)); }
  senuelo(x, z, dura, de) { const s = { x, z, t: dura, de }; this.senuelos.push(s); sonidos.dice(["¡Ayuda!", "¡Ayúdenme, por favor!", "¡Por aquí! ¡Ayuda!"][Math.floor(Math.random() * 3)], Math.hypot(x - this.jugador.p.x, z - this.jugador.p.z)); }
  borraSenuelos() { this.senuelos.length = 0; }
  ruido(x, z, r) { for (const o of this.infectados) if (o.vivo && o.maneja && o.maneja.oye && Math.hypot(o.p.x - x, o.p.z - z) < r) o.maneja.oye(x, z); }
  revela(dura, fn) { for (const o of this.infectados) if (o.vivo) { const c = fn(o); if (c) { o.cuerpo.silueta(c); o.pon("silueta", dura); } } }
  cayo(a, de) {
    if (a === this.jugador) { this.perdio(de); return; }
    if (a.bando === "infectado") { if (this.op.bando === "humano") { this.conteo++; this.mando.flota(a.p.x, a.p.y + 1.5, a.p.z, a.nombre + " cayó", "txt", 1.4); } this.faltan.push({ t: a.R.especial ? 6.5 : 5, id: a.id, bando: "infectado" }); }
    else { this.mando.mensaje(a.nombre + " cayó", this.op.bando === "infectado" ? "Llega otro en unos segundos." : "", 3); if (!a.R.heroe) a.seConvierte = 2.6; this.faltan.push({ t: 6.5, id: a.id, bando: "humano" }); }
  }
  perdio(de) { if (this.cayoTodo) return; this.cayoTodo = true; this.lentitud(0.35, 0.9); setTimeout(() => { if (this.fin) return; this.mando.negro(this.op.bando === "humano" ? "Te alcanzaron" : "Te tumbaron", de && de.nombre ? de.nombre : ""); }, 1500); setTimeout(() => { if (!this.fin && this.cayoTodo) this.reinicia(); }, 3300); }
  /* al 100 % de carga viral, un humano básico se vuelve infectado; si eres tú, sigues jugando del otro lado */
  convierte(h, ventaja) {
    if (h.conv) return; h.conv = true;
    if (h !== this.jugador) { h.vivo = false; h.seConvierte = 0.1; return; }
    this.parado = true; this.mando.negro("Te infectaste", "Ahora eres de la Colmena"); sonidos.suena("latido"); const x = h.p.x, z = h.p.z, g = h.giro;
    Promise.all([this.carga("comun"), this.carga("estudiante"), new Promise((r) => setTimeout(r, 1700))]).then(() => {
      if (this.fin) return; this.op = { bando: "infectado", yo: "comun", contra: ["estudiante"], cuantos: 2 }; this.punto = [x, this.punto[1], z, 180 - g * 180 / Math.PI]; this.reinicia(); this.punto = this.inicio; if (ventaja) { const V = REGLAS.jeringa_infectada, a = this.jugador; a.vidaMax = a.vida = Math.round(a.vidaMax * V.vida); a.pon("ventaja", 999); } this.parado = false;
    }).catch(() => { this.parado = false; this.reinicia(); });
  }

  /* ---------- lo que se siente ---------- */
  suena(n, x, z, v) { const p = this.jugador ? this.jugador.p : this.camara.position; sonidos.suena(n, Math.hypot(p.x - x, p.z - z), v); }
  suenaCada(n, s, x, z) { const k = n + ((x * 7 + z * 13) | 0); if ((this.cada[k] || 0) > this.t) return false; this.cada[k] = this.t + s; this.suena(n, x, z, 0.8); return true; }
  pausa(s) { this.tP = Math.max(this.tP, s); }
  lentitud(k, s) { this.kL = k; this.tL = s; }
  tiembla(f, s) { if (f > this.fTem * (this.tem > 0 ? 1 : 0)) this.fTem = f; this.tem = Math.max(this.tem, s); }
  siente(o, f) { if (o !== this.jugador) return; this.tiembla(f * 0.09, 0.25); try { if (navigator.vibrate) navigator.vibrate(Math.round(20 + f * 90)); } catch (e) { /* sin vibrador */ } }
  meDuele(o, d, q) { if (o !== this.jugador) return; if (!q.suave && q.clase !== "gas") { this.mando.duele(entre(d / 26, 0.2, 0.9)); this.siente(o, entre(d / 40, 0.15, 0.8)); } else if (q.suave) this.mando.duele(0.03); }
  ensordece(o, s) { if (o === this.jugador) sonidos.ensordece(s); }
  numero(o, d, punto) { if (d < 0.8 || (this.op.bando === "infectado")) return; this.mando.flota(o.p.x + azar(-0.15, 0.15), o.p.y + (o.id === "gancho" ? 1.1 : 1.6), o.p.z, Math.round(d), "num" + (punto ? " punto" : "")); }
  letrero(o, t) { this.mando && this.mando.flota(o.p.x, o.p.y + 2.05, o.p.z, t, "txt", 1.1); }
  mensaje(a, b, s) { this.mando.mensaje(a, b, s); }
  nada(o) { if (o === this.jugador && !((this.cada.nada || 0) > this.t)) { this.cada.nada = this.t + 0.25; sonidos.suena("no"); } }
  /* la primera vez que alguien usa un ataque contra ti se dice cómo se contesta; después, solo el nombre */
  avisa(h) {
    const y = h.yo, H = h.H; if (y === this.jugador) { this.mando.flota(y.p.x, y.p.y + 2.1, y.p.z, H.nombre, "txt", 1); return; }
    if (y.bando === this.jugador.bando || (y.colgado && this.oscuro)) return; const n = (this.veces || (this.veces = {}))[h.clave] = ((this.veces || {})[h.clave] || 0) + 1; this.mando.aviso(H.nombre, n <= 3 ? H.contra || "" : "", n <= 3 ? 4.2 : 1.6);
  }

  /* ---------- lo que tocas ---------- */
  accion(k, si) {
    const a = this.jugador; if (!a || this.parado) return; this.sostiene[k] = si;
    if (k === "usar") { if (si) { if (this.cercana && a.libre) this.cercana.cosa.usa(a); else if (a.estado === "escondido") a.escondido.usa(a); else if (a.extintor > 0) a.rocia(true); } else { if (a.haciendo && a.haciendo.usando) a.deja(true); if (a.rociando) a.rocia(false); } return; }
    if (!si) return;
    if (a.estado === "escondido") { a.escondido.usa(a); return; }
    if (k === "golpe" || k === "fuerte" || k === "rodar") { if (k !== "rodar" && a.rociando) return; a[k](); } else if (a.haciendo && a.haciendo.soltable && k === "Z") a.deja(false); else a.habilidad(k);
  }
  boton(q, b) {
    if (q === "sale") this.alSalir(); else if (q === "menu") this.menu(); else if (q === "son") { sonidos.calla(!sonidos.callado); if (b) b.classList.toggle("on", sonidos.callado); }
    else if (q === "luz") { this.quiereOscuro = !this.quiereOscuro; this.apagar(this.quiereOscuro); const l = this.mando.q('[data-q="luz"]'); l.classList.toggle("on", this.quiereOscuro); }
  }
  get oscuro() { return this.estaOscuro(); }
  buscaCosa() {
    const a = this.jugador; let m = null, d0 = 9; if (a.estado === "escondido") { this.cercana = { cosa: a.escondido, txt: null }; this.mando.usar("Salir"); return; }
    if (a.vivo && !a.rociando) for (const c of this.cosas) { const d = c.lejosDe(a.p); if (d > c.cerca || d > d0) continue; const t = c.etiqueta(a); if (t && this.mapa.hastaMuro(a.p.x, a.p.z, c.x, c.z) > d - 0.9) { m = { cosa: c, txt: t }; d0 = d; } }
    this.cercana = m; this.mando.usar(a.haciendo && a.haciendo.usando ? "Mantén…" : m ? m.txt : a.extintor > 0 ? "Rociar" : null);
  }

  /* ---------- cámara ---------- */
  giraCamara(a, b) { this.yaw += a; this.pitch = entre(this.pitch - b, -0.5, 1.05); }
  mira() { const c = this.camara, [x, y, z, g] = this.punto, a = THREE.MathUtils.degToRad(g || 0); c.position.set(x, y, z); c.lookAt(x + Math.sin(a), y, z - Math.cos(a)); }
  ojo(dt) {
    // adentro de los casilleros se ve por las rendijas, y solo se puede voltear un poco
    if (this.jugador.estado === "escondido") {
      const e = this.jugador.escondido, g = e.giro, f = entre(dif(this.yaw, g), -0.85, 0.85), c = this.camara; this.yaw = g + f; this.pitch = entre(this.pitch, -0.4, 0.5);
      c.position.set(e.x + Math.sin(g) * 0.1, this.y0 + 1.52, e.z + Math.cos(g) * 0.1); c.lookAt(c.position.x + Math.sin(this.yaw) * 5, c.position.y - Math.sin(this.pitch) * 5, c.position.z + Math.cos(this.yaw) * 5); c.updateMatrixWorld(); this.piv.copy(this.jugador.p).setY(this.y0 + 1.5); this.dist = 0.4; return;
    }
    const a = this.jugador, M = this.mapa, c = this.camara, alta = this.tam.h > this.tam.w, dentro = false, q = a.quiere, m = Math.hypot(q.x, q.z);
    // sin el dedo en la cámara, ella sola acompaña: hacia quien viene por ti y, si no hay nadie, hacia donde caminas
    if (!dentro && a.vivo && !a.rociando && this.mando.quieta > 0.55) {
      let o = a.haciendo && a.haciendo.a && a.haciendo.a.vivo ? a.haciendo.a : a.estado === "arrastrado" ? a.lengua.yo : null;
      if (!o) o = this.masCerca(a, this.rivales(a).filter((r) => !r.colgado && a.lejosDe(r) < 7.5 && (r.cazando || a.bando === "infectado") && a.ve(r)));
      const huye = o && a.corre && Math.abs(dif(Math.atan2(q.x, q.z), a.hacia(o))) > 1.5;
      if (o && !huye) { const f = dif(Math.atan2(o.p.x - c.position.x, o.p.z - c.position.z), this.yaw); if (Math.abs(f) > 0.12) this.yaw += f * Math.min(1, dt * 1.7); }
      else if (m > 0.3 && a.real > 0.4 && this.mando.quieta > 0.9) { const f = dif(Math.atan2(q.x, q.z), this.yaw); if (Math.abs(f) < 2.3) this.yaw += f * Math.min(1, dt * 1.15 * m); }
    }
    const alto = dentro ? 1.52 : a.id === "gancho" ? 1.15 : a.vivo ? 1.5 : 1.0, k = Math.min(1, dt * 14); v1.set(a.p.x, this.y0 + alto + a.alto * 0.75, a.p.z); this.piv.lerp(v1, this.piv.distanceTo(v1) > 3 ? 1 : k);
    const cy = Math.cos(this.pitch), dx = Math.sin(this.yaw) * cy, dy = -Math.sin(this.pitch), dz = Math.cos(this.yaw) * cy, rx = -Math.cos(this.yaw), rz = Math.sin(this.yaw);
    let h = dentro ? 0 : (alta ? 0.52 : 0.62) * entre((this.dist - 0.5) / 2, 0.15, 1); h = Math.min(h, Math.max(0, M.hastaMuro(this.piv.x, this.piv.z, this.piv.x + rx * (h + 0.3), this.piv.z + rz * (h + 0.3)) - 0.25));
    const sx = this.piv.x + rx * h, sz = this.piv.z + rz * h, quiere = dentro ? 0.02 : (alta ? 3.7 : 3.1) + (a.colgado ? 0.8 : 0) + (a.agarres && a.agarres.length ? 0.4 : 0), libre = Math.max(0.35, (M.hastaMuro(sx, sz, sx - dx * (quiere + 0.3), sz - dz * (quiere + 0.3)) - 0.24) / Math.max(0.2, cy));
    const D = Math.min(quiere, libre); this.dist = D < this.dist ? D : this.dist + (D - this.dist) * Math.min(1, dt * 3.5);
    // si una pared la pega a la espalda, sube y mira desde arriba: así en un pasillo angosto se sigue viendo quién viene y a ti
    const pegada = entre((quiere - this.dist) / (quiere - 0.4) * 1.15 - 0.15, 0, 1), cabe = (this.techo ? this.techo - 0.16 : this.y0 + 4) - this.piv.y;
    let y = this.piv.y - dy * this.dist + pegada * entre(cabe, 0.3, 1.3); y = Math.max(this.y0 + 0.22, y); if (this.techo) y = Math.min(this.techo - 0.14, y);
    c.position.set(sx - dx * this.dist, y, sz - dz * this.dist);
    const L = 6 - pegada * 4.7; v1.set(sx + dx * L, this.piv.y + dy * L - pegada * 0.75, sz + dz * L);
    if (this.tem > 0) { this.tem -= dt; const f = this.fTem * Math.min(1, this.tem * 5); c.position.x += azar(-f, f); c.position.y += azar(-f, f); v1.x += azar(-f, f) * 2; v1.y += azar(-f, f) * 2; if (this.tem <= 0) this.fTem = 0; }
    c.lookAt(v1); c.updateMatrixWorld(); a.cuerpo.caja.visible = !dentro; if (a.vivo) a.cuerpo.u.uVa.value = entre((this.dist - 0.3) / 0.8, 0.45, 1);
  }
  /* la linterna va en la mano del jugador y apunta a donde mira la cámara; un infectado ve en la oscuridad */
  linternaEn(l, l0) {
    const a = this.jugador; if (!a) return; const H = a.bando === "humano", on = !a.tiene("sin_linterna") && a.vivo; l.intensity = on ? (H ? l0 : l0 * 0.5) : 0; l.color.setHex(H ? 0xfff1d6 : 0xb7e08a); l.angle = H ? 0.5 : 0.95;
    const dx = Math.sin(this.yaw), dz = Math.cos(this.yaw), b = H ? 0.34 : 0.1; l.position.set(a.p.x + dx * b, a.p.y + 1.32, a.p.z + dz * b); l.target.position.set(a.p.x + dx * 7, a.p.y + 1.25 - Math.sin(this.pitch) * 5, a.p.z + dz * 7); l.target.updateMatrixWorld();
  }

  /* ---------- cada cuadro ---------- */
  cuadro(dt0) {
    this.tam.w = this.cont.clientWidth; this.tam.h = this.cont.clientHeight;
    if (!this.jugador || this.parado) return;
    let k = 1; if (this.tP > 0) { this.tP -= dt0; k = 0.05; } else if (this.tL > 0) { this.tL -= dt0; k = this.kL; }
    const dt = Math.min(dt0, 0.05) * k, a = this.jugador, n = dt0 > 0.05 && k === 1 ? Math.min(3, Math.ceil(dt0 / 0.05)) : 1;
    for (let i = 0; i < n; i++) this.paso(dt);
    this.fx.luz(this.oscuro ? 0.18 : 1); this.ojo(dt0); this.buscaCosa(); this.mando.cuadro(dt0);
    if (this.sostiene.golpe && a.libre && a.ultimo > 0.12 && !a.agarres?.length) a.golpe();
    if (a.vivo && a.vida / a.vidaMax < 0.3 && this.suenaCada("latido", 0.95, a.p.x, a.p.z)) { /* late */ }
  }
  paso(dt) {
    this.t += dt; const a = this.jugador, S = REGLAS.humano;
    for (const o of this.todos()) o.cuadro(dt);
    // que no se encimen
    const V = this.todos().filter((o) => o.vivo && !o.escondido && !o.colgado && o.alto < 0.4);
    for (let i = 0; i < V.length; i++) for (let j = i + 1; j < V.length; j++) { const p = V[i], q = V[j]; if ((p.agarre && p.agarre.o === q) || (q.agarre && q.agarre.o === p) || p.presa === q || q.presa === p || p.estado === "derribado" || q.estado === "derribado") continue; let x = q.p.x - p.p.x, z = q.p.z - p.p.z; const d = Math.hypot(x, z), r = (p.radio + q.radio) * 0.82; if (d >= r) continue; if (d < 1e-3) { x = 1; z = 0; } const e = (r - d) * Math.min(1, dt * 12) / (d || 1); p.avanza(-x * e * 0.5, -z * e * 0.5); q.avanza(x * e * 0.5, z * e * 0.5); }
    // el ruido de caminar
    if ((this.tR = (this.tR || 0) - dt) <= 0) { this.tR = 0.35; for (const h of this.humanos) if (h.vivo && h.real > 0.3 && !h.escondido) this.ruido(h.p.x, h.p.z, h.corre ? S.ruido_correr : h.real > 1.5 ? S.ruido_caminar : S.ruido_caminar * 0.35); }
    for (const c of this.cosas.slice()) c.cuadro(dt);
    this.zonas = this.zonas.filter((z) => z.cuadro(dt) || (z.quita(), false)); this.vuelan = this.vuelan.filter((p) => p.cuadro(dt) || (p.quita(), false)); this.senuelos = this.senuelos.filter((s) => (s.t -= dt) > 0);
    this.fx.cuadro(dt);
    // los caídos se deshacen, los humanos básicos se levantan del otro lado y llegan los que faltan
    for (const o of this.infectados.slice()) if (!o.vivo && o.tMuerto > 7) { o.cuerpo.va(1 - (o.tMuerto - 7) / 1.2); if (o.tMuerto > 8.2) { this.infectados.splice(this.infectados.indexOf(o), 1); this.campos.delete(o); this.escena.remove(o.cuerpo.caja); o.quita(); } }
    for (const o of this.humanos.slice()) if (!o.vivo && o !== a) { o.tM = (o.tM || 0) + dt; if (o.seConvierte && o.tM > o.seConvierte && this.moldes.get("comun")) { this.humanos.splice(this.humanos.indexOf(o), 1); this.escena.remove(o.cuerpo.caja); o.quita(); const z = this.nuevo("comun", "infectado", o.p.x, o.p.z, o.giro); z.maneja = new Instinto(z, "caza"); z.vivo = false; z.revive(1); } else if (o.tM > 6) { this.humanos.splice(this.humanos.indexOf(o), 1); this.campos.delete(o); this.escena.remove(o.cuerpo.caja); o.quita(); } }
    for (const f of this.faltan.slice()) if ((f.t -= dt) <= 0) { this.faltan.splice(this.faltan.indexOf(f), 1); const vivos = (f.bando === "humano" ? this.humanos : this.infectados).filter((o) => o.vivo).length; if (vivos < 6) this.aparece(f.id, f.bando); }
  }
  estado() { const f = (o) => ({ id: o.id, estado: o.estado, vida: Math.round(o.vida), en: [+o.p.x.toFixed(2), +o.p.z.toFixed(2)], alto: +o.alto.toFixed(2), modo: o.maneja && o.maneja.modo, hace: o.haciendo && o.haciendo.clip, anim: o.cuerpo.nombreSola || o.cuerpo.nombre, carga: o.carga && Math.round(o.carga) }); return { t: +this.t.toFixed(2), parado: this.parado, humanos: this.humanos.map(f), infectados: this.infectados.map(f), cosas: this.cosas.map((c) => c.tipo), zonas: this.zonas.map((z) => z.tipo), techo: this.techo, conteo: this.conteo }; }
  termina() {
    this.fin = true; sonidos.para(); if (this.elige) this.elige.quita(); if (this.mando) this.mando.quita(); this.cargando(false);
    [...this.humanos, ...this.infectados].forEach((a) => { this.escena.remove(a.cuerpo.caja); a.quita(); }); this.cosas.slice().forEach((c) => this.quitaCosa(c)); this.vuelan.forEach((p) => p.quita()); this.fx.quita();
    this.cont.classList.remove("jugando"); document.body.classList.remove("jugando");
  }
}
export { HORDA };
