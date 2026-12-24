/* ==========================================================
   Habilidades — Z, X y C de cada quien. Cada una es una clase; todas heredan de Habilidad:
     puede()             si se puede usar ahorita (además del enfriamiento)
     conviene(presa, d)  si a un infectado que se maneja solo le sirve usarla (d = metros a la presa)
     hace(presa)         lo que pasa. presa puede ser null si el jugador la usa sin nadie enfrente
   Números, nombres y textos: juego/reglas.json, en «habilidades».
   ========================================================== */
import * as THREE from "three";
import { dif, entre } from "./actor.js";

const azar = (a, b) => a + Math.random() * (b - a);
const GAS = [0.78, 0.72, 0.18], ACIDO = [0.42, 0.95, 0.12], ROJO = 0xff3b30, AMARILLO = 0xe0b81f, VERDE = 0x6fe03a, AZUL = 0x58b7ff;
const v1 = new THREE.Vector3(), v2 = new THREE.Vector3();

export class Habilidad {
  constructor(yo, letra, clave) { this.yo = yo; this.j = yo.j; this.letra = letra; this.clave = clave; this.H = yo.j.R.habilidades[clave]; }
  get falta() { return Math.max(0, this.yo.enfria[this.letra]); }
  puede() { return true; }
  lista() { return this.yo.libre && this.falta <= 0 && this.puede(); }
  conviene() { return false; }
  usa(presa) {
    if (!this.lista()) return false;
    this.yo.enfria[this.letra] = this.H.enfria;
    this.j.avisa(this);
    this.hace(presa);
    return true;
  }
  /* hacia dónde: a la presa si hay, si no hacia donde mira */
  rumbo(presa) { return presa ? this.yo.hacia(presa) : this.yo.giro; }
  boca(v = v1) { const y = this.yo; y.cuerpo.hueso("Head", v); v.x += Math.sin(y.giro) * 0.16; v.z += Math.cos(y.giro) * 0.16; return v; }
  get de() { const y = this.yo; return () => ({ x: y.p.x, z: y.p.z, giro: y.giro }); }
}

/* =========================================================== las tres cepas comunes */
class Embestida extends Habilidad {
  conviene(p, d) { return d > this.H.minimo && d < this.H.alcance * 0.95 && this.yo.enfrente(p, 50) && this.yo.ve(p) && !p.tiene("invulnerable"); }
  hace(presa) {
    const y = this.yo, H = this.H, clip = y.id === "guardia" ? "embestir" : "abalanzarse";
    const av = this.j.fx.aviso("franja", { ...this.de(), largo: H.alcance, ancho: 0.95, dura: 0.42, color: ROJO, sigue: this.de });
    y.suena("ataca");
    y.hace({ clip: "tomar_vuelo", dura: 0.42, durAnim: 0.42, a: presa, gira: 7, hasta: 0.30, fin: (cortado) => {
      this.j.fx.corta(av);
      if (cortado) return;
      const T = H.alcance / H.velocidad;
      y.suena("aire_fuerte");
      y.hace({ clip, repite: true, ritmo: clip === "embestir" ? 1.5 : 1, dura: T, fundido: 0.06, cuadro: (dt, t) => {
        y.alto = clip === "embestir" ? 0 : Math.sin(Math.PI * Math.min(1, t / T)) * 0.34;
        const bien = y.avanza(Math.sin(y.giro) * H.velocidad * dt, Math.cos(y.giro) * H.velocidad * dt);
        for (const o of this.j.rivales(y)) if (y.lejosDe(o) < 0.85 && !o.tiene("invulnerable")) { y.deja(true); this.contacto(o); return; }
        if (!bien && t > 0.05) { const id = this.j.tapaEnfrente(y); y.deja(true); if (id) this.j.danaTapa(id, 30, y); y.aturde(0.9); y.suena("golpe"); }
      }, fin: (c) => { if (!c) y.cae("aturdido", 0.65, "aturdido"); } });
    } });
  }
  contacto(o) {
    const y = this.yo;
    if (o.esquivaSolo && o.esquivaSolo(y)) return;
    if (y.R.agarra && o.agarrable) { if (o.recibe(5, y, { carga: 4, empuja: 0 }) !== null) y.agarra(o); }
    else { o.recibe(y.R.golpe.dano, y, { carga: y.R.golpe.carga_fija || 4, empuja: 1.6, derriba: y.id === "guardia" ? 0.5 : 0 }); y.hace({ clip: "ataque", dura: 0.7, desde: 0.35 }); }
  }
}
class GritoDeColmena extends Habilidad {
  conviene(p, d) { return d > 3 && d < 12 && this.j.infectados.some((o) => o !== this.yo && o.vivo && !o.cazando && this.yo.lejosDe(o) < this.H.radio); }
  hace(presa) {
    const y = this.yo, H = this.H;
    y.hace({ clip: "gritar", dura: 1.4, a: presa, gira: 4, pasos: [[0.46, () => {
      y.suena("grito", 1); this.j.fx.anillo(y.p.x, y.p.z, H.radio, ROJO, 0.9);
      for (const o of this.j.infectados) if (o !== y && o.vivo && y.lejosDe(o) < H.radio) o.avisale(presa || this.j.masCerca(o, this.j.humanos));
    }]] });
  }
}
class Frenesi extends Habilidad {
  conviene(p, d) { return d < 3.5 && this.yo.vida < this.yo.vidaMax * 0.6; }
  hace() { const y = this.yo; y.pon("frenesi", this.H.dura); y.suena("ataca"); y.cuerpo.flash(1, 0.1, 0.05, 0.8); y.cuerpo.hueso("UpperTorso", v1); this.j.fx.chispas(v1, [1, 0.2, 0.1], 14, 2.5); }
}

/* =========================================================== Cazador de Gancho */
class LenguaDeAnzuelo extends Habilidad {
  get alcance() { return this.H.alcance * (this.yo.colgado ? this.j.R.habilidades.anclaje_de_techo.alcance_lengua : 1); }
  puede() { return !this.yo.presa; }
  conviene(p, d) { return d > this.H.minimo && d < this.alcance * 0.92 && this.yo.ve(p) && p.agarrable; }
  hace(presa) {
    const y = this.yo, H = this.H, L = this.alcance, D = y.cuerpo.dura("ataque");
    const av = this.j.fx.aviso("franja", { ...this.de(), largo: Math.min(L, presa ? y.lejosDe(presa) + 2.5 : L), ancho: 0.55, dura: H.avisa, color: ROJO, sigue: this.de });
    y.suena("gruñe");
    y.hace({ clip: y.colgado ? null : "ataque", dura: 6, ritmo: D * 0.28 / H.avisa, a: presa, gira: 6, hasta: H.avisa * 0.62, pasos: [[H.avisa, () => this.dispara(L)]], fin: () => { this.j.fx.corta(av); this.recoge(); } });
  }
  dispara(L) {
    const y = this.yo, a = y.giro, G = { x: Math.sin(a), z: Math.cos(a) };
    this.t = this.j.fx.lengua(); this.va = 0; this.punta = this.punta || new THREE.Vector3(); this.boca(this.punta); this.inicio = this.punta.clone(); this.modo = "sale";
    const muro = this.j.mapa.hastaMuro(y.p.x, y.p.z, y.p.x + G.x * L, y.p.z + G.z * L);
    y.suena("lengua", 1);
    y.haciendo.cuadro = (dt) => {
      const b = this.boca(v1);
      if (this.modo === "sale") {
        this.va += 24 * dt; const baja = this.y0 === undefined ? 1.15 : this.y0;
        this.punta.set(b.x + G.x * this.va, b.y + (y.y0 + baja - b.y) * Math.min(1, this.va / Math.max(2, L * 0.5)), b.z + G.z * this.va);
        this.t.pon(b, this.punta, 0.7, dt);
        for (const o of this.j.rivales(y)) {
          if (Math.hypot(o.p.x - this.punta.x, o.p.z - this.punta.z) > 0.55) continue;
          if (o.tiene("invulnerable")) continue;
          if (o.esquivaSolo && o.esquivaSolo(y)) { this.modo = "vuelve"; return; }
          if (o.cubierto && o.cubierto(y)) { this.modo = "vuelve"; this.j.fx.chispas(this.punta, [1, 0.8, 0.5], 12); o.suena("metal"); return; }
          this.engancha(o); return;
        }
        if (this.va >= Math.min(L, muro)) { this.modo = "vuelve"; if (muro < L) this.j.fx.chispas(this.punta, [0.9, 0.85, 0.7], 6, 1.5); }
      } else if (this.modo === "vuelve") {
        this.va -= 20 * dt; this.punta.set(b.x + G.x * this.va, b.y, b.z + G.z * this.va); this.t.pon(b, this.punta, 0.2, dt);
        if (this.va <= 0.3) { this.recoge(); y.deja(false); y.falloLengua && y.falloLengua(); }
      } else this.jala(dt, b);
    };
  }
  engancha(o) {
    const y = this.yo, D = y.cuerpo.dura("ataque");
    this.modo = "jala"; this.o = o; this.corte = this.H.corta; this.s = 0; y.presa = o; y.haciendo.t = 0; y.haciendo.k = 9; y.haciendo.dura = 7;
    if (!y.colgado) y.cuerpo.congela(D * 0.5);
    o.recibe(this.H.dano, y, { carga: 0 }); if (!o.vivo) { this.suelta(); return; }
    o.arrastra(this); o.suena("golpe"); this.j.fx.salpica(o.cuerpo.hueso("UpperTorso", v2), [0.35, 0.02, 0.03], 8); this.j.siente(o, 0.35);
  }
  jala(dt, b) {
    const y = this.yo, o = this.o;
    if (!o.vivo || o.estado !== "arrastrado") { this.recoge(); y.deja(false); return; }
    o.cuerpo.hueso("UpperTorso", v2); this.punta.copy(v2); this.t.pon(b, this.punta, 1, dt);
    const d = y.lejosDe(o), a = o.hacia(y);
    o.giro += dif(a, o.giro) * Math.min(1, dt * 8);
    if (d > 1.45) o.avanza(Math.sin(a) * this.H.jala * this.j.ritmo * dt, Math.cos(a) * this.H.jala * this.j.ritmo * dt);
    if ((this.s -= dt) <= 0) { this.s = 0.32; y.suena("jala"); }
    y.voltea(y.hacia(o), dt, 8);
    if (d <= 1.5 || y.haciendo.t > 5) this.llego(o);
  }
  /* ya lo tiene enfrente: si la X está lista arranca el gancho; si no, un zarpazo y lo suelta */
  llego(o) {
    const y = this.yo, X = y.X;
    this.recoge(); y.deja(true); if (o.estado === "arrastrado") o.suelta();
    if (y.colgado) y.bajaDelTecho();
    if (X && X.falta <= 0) { y.enfria.x = X.H.enfria; this.j.avisa(X); X.hace(o); }
    else y.pega(y.R.golpe, o);
  }
  /* le pegan a la lengua */
  corta(d) {
    this.corte -= d; this.j.fx.salpica(this.punta, [0.4, 0.03, 0.05], 7); this.yo.suena("golpe");
    if (this.corte > 0) return false;
    const y = this.yo, o = this.o; this.recoge(); y.deja(true); y.suena("dolor"); y.recibe(this.H.corta, o, { clase: "golpe" });
    if (y.colgado) y.bajaDelTecho();
    if (y.vivo) y.aturde(1.8);
    return true;
  }
  suelta() { const y = this.yo; this.recoge(); if (y.haciendo) y.deja(true); }
  recoge() { if (this.t) { this.t.quita(); this.t.suelta(); this.t = null; } const o = this.o; this.o = null; this.yo.presa = null; if (o && o.estado === "arrastrado") o.suelta(); }
}
class DesgarroDeTendon extends Habilidad {
  puede() { return !!this.cercana(); }
  cercana() { return this.j.rivales(this.yo).find((o) => this.yo.lejosDe(o) < 2); }
  conviene(p, d) { return d < 1.7; }
  hace(presa) {
    const y = this.yo, H = this.H, o = presa || this.cercana();
    y.hace({ clip: "ataque_2", dura: 0.9, a: o, gira: 10, pasos: [[0.34, () => {
      if (!o || y.lejosDe(o) > 2.1 || o.tiene("invulnerable")) return;
      if (o.recibe(H.dano, y, { carga: 4, empuja: 1.2 }) === null) return;
      o.lento = H.frena; o.pon("lento", H.dura); o.sangra = H.sangra; o.pon("sangrado", H.dura); this.j.fx.salpica(o.cuerpo.hueso("LeftLowerLeg", v1), [0.35, 0.02, 0.03], 14); o.suena("golpe_fuerte"); this.j.siente(o, 0.5);
    }]] });
  }
}
class AnclajeDeTecho extends Habilidad {
  puede() { return !!this.j.techo && !this.yo.colgado; }
  conviene(p, d) { return d > 4.5 && d < 14 && this.yo.vida > this.yo.vidaMax * 0.25; }
  hace() { this.yo.subeAlTecho(); }
}

/* =========================================================== Caminante Lacrimógeno */
class TosToxica extends Habilidad {
  conviene(p, d) { return d < this.H.alcance * 0.85 && this.yo.enfrente(p, 60); }
  hace(presa) {
    const y = this.yo, H = this.H, av = 0.5;
    const m = this.j.fx.aviso("sector", { ...this.de(), radio: H.alcance, angulo: H.angulo, dura: av, color: AMARILLO, sigue: this.de });
    y.hace({ clip: "toser_gas", dura: 1.15, a: presa, gira: 5, hasta: 0.34, fin: () => this.j.fx.corta(m), pasos: [[av, () => {
      const b = this.boca(v1).clone(); y.suena("gas"); this.j.fx.soplo(b, Math.sin(y.giro), Math.cos(y.giro), { n: 20, ang: H.angulo, v: 6.5, c: GAS, a: 0.5, t: 1.3 });
      for (const o of this.j.rivales(y)) if (y.lejosDe(o) < H.alcance && y.enfrente(o, H.angulo + 14) && y.ve(o) && !o.tiene("invulnerable")) { if (o.recibe(H.dano, y, { carga: H.carga, clase: "gas" }) !== null) { o.pon("nublado", H.nubla); o.tose && o.tose(); } }
    }]] });
  }
}
class NubeDeGas extends Habilidad {
  conviene(p, d) { return d > 2.5 && d < this.H.alcance && this.yo.ve(p); }
  hace(presa) {
    const y = this.yo, H = this.H, D = y.cuerpo.dura("especial") || 3, t = 1.0;
    y.hace({ clip: "especial", dura: 2.0, durAnim: D * 0.9, a: presa, gira: 4, hasta: 0.7, pasos: [[0.35, () => y.suena("gruñe")], [t, () => {
      const d = presa ? entre(y.lejosDe(presa), 1.5, H.alcance) : 4, a = y.giro, L = Math.max(1, Math.min(d, this.j.mapa.hastaMuro(y.p.x, y.p.z, y.p.x + Math.sin(a) * d, y.p.z + Math.cos(a) * d) - 0.4)), x = y.p.x + Math.sin(a) * L, z = y.p.z + Math.cos(a) * L;
      this.j.fx.soplo(this.boca(v1).clone(), Math.sin(a), Math.cos(a), { n: 16, ang: 24, v: 8, c: GAS, a: 0.5, t: 1.4 }); y.suena("gas");
      this.j.zona({ tipo: "gas", x, z, radio: H.radio, dura: H.dura, de: y });
    }]] });
  }
}
class EstallidoPulmonar extends Habilidad {
  conviene(p, d) { return d < this.H.radio * 0.6 && this.yo.vida < this.yo.vidaMax * 0.7; }
  hace(presa) {
    const y = this.yo, H = this.H, D = y.cuerpo.dura("inflarse"), T = D * H.avisa / 1.44;
    const m = this.j.fx.aviso("circulo", { x: y.p.x, z: y.p.z, radio: H.radio, dura: H.avisa, color: AMARILLO, sigue: this.de });
    y.suena("gruñe");
    y.hace({ clip: "inflarse", dura: T, a: presa, gira: 1, fin: (c) => { this.j.fx.corta(m); if (!c) y.cae("aturdido", 2.4, "aturdido"); }, pasos: [[H.avisa, () => {
      y.suena("revienta", 1.2); this.j.tiembla(0.09, 0.5); this.j.fx.anillo(y.p.x, y.p.z, H.radio, AMARILLO, 0.6); const c = y.cuerpo.hueso("UpperTorso", v1);
      for (let i = 0; i < 56; i++) { const a = azar(0, 6.28), v = azar(2, 9); this.j.fx.humo.echa({ x: c.x, y: c.y + azar(-0.3, 0.3), z: c.z, vx: Math.sin(a) * v, vy: azar(-0.4, 1.2), vz: Math.cos(a) * v, vida: azar(1.6, 3), t0: 0.3, t1: azar(1.1, 1.9), c: GAS, a: 0.42, freno: 1.9 }); }
      for (const o of this.j.rivales(y)) if (y.lejosDe(o) < H.radio && y.ve(o)) { if (o.recibe(H.dano, y, { carga: H.carga, empuja: 1.5, clase: "gas" }) !== null) { o.pon("nublado", 3); o.pon("sin_linterna", H.apaga_linternas); } }
    }]] });
  }
}

/* =========================================================== Crisol */
class EscupitajoAcido extends Habilidad {
  conviene(p, d) { return d > this.H.minimo && d < this.H.alcance && this.yo.ve(p); }
  hace(presa) {
    const y = this.yo, H = this.H, D = y.cuerpo.dura("ataque"), t = 0.76, blanco = { x: 0, z: 0 };
    const apunta = () => { const d = presa ? entre(y.lejosDe(presa), 1.5, H.alcance) : 5; blanco.x = y.p.x + Math.sin(y.giro) * d; blanco.z = y.p.z + Math.cos(y.giro) * d; };
    apunta(); y.suena("gruñe");
    const m = this.j.fx.aviso("circulo", { x: blanco.x, z: blanco.z, radio: H.charco.radio, dura: t + 0.5, color: VERDE, sigue: () => { if (y.haciendo && y.haciendo.t < 0.5) apunta(); return blanco; } });
    y.hace({ clip: "ataque", dura: D, a: presa, gira: 5, hasta: 0.5, fin: (c) => { if (c && y.haciendo === null && !this.salio) this.j.fx.corta(m); this.salio = false; }, pasos: [[t, () => {
      this.salio = true; y.suena("escupe", 1);
      const b = this.boca(v1), T = Math.max(0.3, Math.hypot(blanco.x - b.x, blanco.z - b.z) / H.velocidad);
      this.j.proyectil({ x: b.x, y: b.y, z: b.z, vx: (blanco.x - b.x) / T, vz: (blanco.z - b.z) / T, vy: (this.j.y0 - b.y) / T + 0.5 * 9 * T, cae: 9, radio: 0.4, forma: "acido", de: y,
        toca: (o) => o.recibe(H.dano, y, { carga: 0, clase: "acido" }), tapa: (id) => this.j.danaTapa(id, H.derrite, y, "acido"),
        acaba: (x, z) => { y.j.suena("acido", x, z, 1); this.j.zona({ tipo: "acido", x, z, radio: H.charco.radio, dura: H.charco.dura, vida: H.charco.dano_por_segundo, de: y }); } });
    }]] });
  }
}
class AbrazoDeCarne extends Habilidad {
  conviene(p, d) { return d < this.H.alcance && p.agarrable && this.yo.enfrente(p, 80); }
  hace(presa) {
    const y = this.yo, H = this.H, o = presa || this.j.rivales(y).find((q) => y.lejosDe(q) < H.alcance + 0.4 && y.enfrente(q, 120));
    y.suena("ataca");
    y.hace({ clip: "ataque_2", dura: 0.55, durAnim: 1.0, a: o, gira: 7, fin: (c) => {
      if (c) return;
      if (!o || !o.vivo || y.lejosDe(o) > H.alcance + 0.35 || o.tiene("invulnerable") || !o.agarrable || (o.esquivaSolo && o.esquivaSolo(y))) { y.cae("aturdido", 0.6, "aturdido"); return; }
      y.agarra(o, { fuerte: true, dura: H.dura, vida: H.vida_por_segundo, toques: 10 });
    } });
  }
}
class CargaDeMasa extends Habilidad {
  conviene(p, d) { return d > 3.5 && d < this.H.alcance * 0.85 && this.yo.ve(p); }
  hace(presa) {
    const y = this.yo, H = this.H;
    const m = this.j.fx.aviso("franja", { ...this.de(), largo: H.alcance, ancho: 1.7, dura: H.avisa, color: ROJO, sigue: this.de });
    y.suena("grito", 0.8);
    y.hace({ clip: "tomar_vuelo", dura: H.avisa, a: presa, gira: 3.2, hasta: H.avisa * 0.7, firme: true, fin: (c) => {
      this.j.fx.corta(m); if (c) return;
      const dado = new Set(); let paso = 0;
      y.hace({ clip: "embestir", repite: true, ritmo: 1.25, dura: H.alcance / H.velocidad, firme: true, cuadro: (dt) => {
        const id = this.j.tapaEnfrente(y); if (id) this.j.danaTapa(id, H.rompe, y);
        const bien = y.avanza(Math.sin(y.giro) * H.velocidad * dt, Math.cos(y.giro) * H.velocidad * dt);
        if ((paso -= dt) <= 0) { paso = 0.16; y.suena("golpe", 0.8); this.j.tiembla(0.03, 0.15); this.j.fx.humo.echa({ x: y.p.x, y: this.j.y0 + 0.15, z: y.p.z, vy: 0.4, vida: 0.7, t0: 0.2, t1: 0.7, c: [0.5, 0.48, 0.45], a: 0.3 }); }
        for (const o of this.j.todos()) if (o !== y && o.vivo && !dado.has(o) && y.lejosDe(o) < 1.05 && !o.tiene("invulnerable")) {
          dado.add(o); const k = { x: Math.sin(y.giro) + (o.p.x - y.p.x), z: Math.cos(y.giro) + (o.p.z - y.p.z) };
          if (o.bando === y.bando) o.empuja(k.x, k.z, 1.4);
          else if (o.recibe(H.dano, y, { empuja: 2.4, derriba: H.derriba, carga: 0, rompe_guardia: true }) !== null) { o.suena("golpe_fuerte"); this.j.siente(o, 0.8); }
        }
        if (!bien && !id && this.j.mapa.hastaMuro(y.p.x, y.p.z, y.p.x + Math.sin(y.giro) * 0.8, y.p.z + Math.cos(y.giro) * 0.8) < 0.7) { y.deja(true); y.suena("golpe_fuerte", 1.4); this.j.tiembla(0.12, 0.5); y.cae("aturdido", 2.4, "aturdido"); y.abierto = 2.4; this.j.letrero(y, "¡Chocó!"); }
      } });
    } });
  }
}

/* =========================================================== Eco */
class SenueloAcustico extends Habilidad {
  conviene(p, d) { return d > 5 && !this.j.senuelos.length; }
  hace(presa) {
    const y = this.yo, H = this.H;
    y.hace({ clip: "especial", dura: 1.6, pasos: [[0.5, () => {
      const o = presa || this.j.masCerca(y, this.j.rivales(y)), q = this.j.lugarLibre(o ? o.p : y.p, 5, 10, o ? { x: y.p.x, z: y.p.z, lejos: 4 } : null);
      if (q) this.j.senuelo(q.x, q.z, H.dura, y);
    }]] });
  }
}
class SaltoDePared extends Habilidad {
  conviene(p, d) { return d > 2.2 && d < this.H.alcance && this.yo.ve(p) && !!this.ruta(p); }
  puede() { return true; }
  /* una pared cercana desde la que se vea la espalda de la presa, y el lugar donde cae */
  ruta(p) {
    const y = this.yo, M = this.j.mapa; let mejor = null, m = 99;
    const a0 = p ? p.giro + Math.PI : y.giro, cx = p ? p.p.x : y.p.x + Math.sin(y.giro) * 4, cz = p ? p.p.z : y.p.z + Math.cos(y.giro) * 4;
    for (const f of [0, 0.7, -0.7, 1.4, -1.4]) {
      const fx = cx + Math.sin(a0 + f) * 1.25, fz = cz + Math.cos(a0 + f) * 1.25;
      if (!M.pasa(fx, fz)) continue;
      for (let i = 0; i < 12; i++) {
        const a = i / 12 * 6.283, l = M.hastaMuro(y.p.x, y.p.z, y.p.x + Math.sin(a) * 6, y.p.z + Math.cos(a) * 6);
        if (l > 5.8 || l < 0.9) continue;
        const wx = y.p.x + Math.sin(a) * (l - 0.35), wz = y.p.z + Math.cos(a) * (l - 0.35);
        if (!M.ve(wx, wz, fx, fz)) continue;
        const c = l + Math.hypot(fx - wx, fz - wz) + Math.abs(f) * 1.2;
        if (c < m) { m = c; mejor = { wx, wz, fx, fz, a }; }
      }
      if (mejor) break;
    }
    return mejor;
  }
  hace(presa) {
    const y = this.yo, q = this.ruta(presa), V = this.H.velocidad;
    if (!q) { y.enfria[this.letra] = 0.6; return; }
    const vuela = (x, z, alto0, alto1, sube, fin) => {
      const x0 = y.p.x, z0 = y.p.z, T = Math.max(0.24, Math.hypot(x - x0, z - z0) / V); y.giro = Math.atan2(x - x0, z - z0); y.suena("aire");
      y.hace({ clip: "abalanzarse", repite: true, dura: T, fundido: 0.05, cuadro: (dt, t) => { const u = Math.min(1, t / T); y.p.x = x0 + (x - x0) * u; y.p.z = z0 + (z - z0) * u; y.alto = alto0 + (alto1 - alto0) * u + Math.sin(Math.PI * u) * sube; }, fin });
    };
    y.pon("invulnerable", 0.2);
    y.hace({ clip: "tomar_vuelo", dura: 0.26, fin: (c) => { if (c) return; vuela(q.wx, q.wz, 0, 1.5, 0.2, (c2) => {
      if (c2) return; y.suena("golpe"); this.j.fx.chispas({ x: q.wx, y: this.j.y0 + 1.6, z: q.wz }, [0.8, 0.78, 0.7], 9, 1.8);
      vuela(q.fx, q.fz, 1.5, 0, 0.35, (c3) => { if (c3) return; y.suena("golpe"); const o = presa || this.j.masCerca(y, this.j.rivales(y)); if (o && y.lejosDe(o) < 2.4) { y.giro = y.hacia(o); y.pega(y.R.golpe, o, 1.35); } });
    }); } });
  }
}
class ChillidoNeuronal extends Habilidad {
  conviene(p, d) { return d < this.H.radio * 0.7 && d > 1.5; }
  hace(presa) {
    const y = this.yo, H = this.H, D = y.cuerpo.dura("ataque"), T = H.avisa / 0.3;
    const m = this.j.fx.aviso("circulo", { x: y.p.x, z: y.p.z, radio: H.radio, dura: H.avisa, color: AZUL, sigue: this.de });
    y.hace({ clip: "ataque", dura: H.avisa + 1.2, ritmo: D / T, a: presa, gira: 2, fin: () => this.j.fx.corta(m), pasos: [[H.avisa, () => {
      y.suena("chillido", 1.3); this.j.tiembla(0.06, 0.9); for (let i = 0; i < 3; i++) setTimeout(() => this.j.fx.anillo(y.p.x, y.p.z, H.radio, AZUL, 0.7), i * 160);
      for (const o of this.j.rivales(y)) if (y.lejosDe(o) < H.radio) { o.pon("sordo", H.ensordece); o.pon("revelado", 7); this.j.ensordece(o, H.ensordece); }
      for (const o of this.j.infectados) if (o !== y && o.vivo) o.avisale(presa || this.j.masCerca(o, this.j.humanos));
    }]] });
  }
}

/* =========================================================== el Alfa */
class MarcarPresa extends Habilidad {
  conviene(p, d) { return d < this.H.alcance && !p.tiene("marcado") && this.j.infectados.some((o) => o !== this.yo && o.vivo); }
  hace(presa) {
    const y = this.yo, H = this.H, o = presa || this.j.masCerca(y, this.j.rivales(y).filter((q) => y.enfrente(q, 90)));
    y.hace({ clip: "especial", dura: 1.8, a: o, gira: 6, pasos: [[H.avisa, () => {
      if (!o || !o.vivo) return; o.pon("marcado", H.dura); this.j.fx.anillo(o.p.x, o.p.z, 1.6, ROJO, 0.8); y.suena("gruñe", 1.2); this.j.letrero(o, "Te marcó");
      this.j.infectados.filter((q) => q !== y && q.vivo && !q.R.especial).sort((a, b) => a.lejosDe(o) - b.lejosDe(o)).slice(0, H.cuantos).forEach((q) => { q.avisale(o); q.pon("ordenado", H.dura); q.orden = Math.max(q.orden || 0, 0.12); });
    }]] });
  }
}
class OrdenDeHorda extends Habilidad {
  conviene(p, d) { return d < 14 && this.j.infectados.filter((o) => o !== this.yo && o.vivo && this.yo.lejosDe(o) < this.H.radio).length > 0; }
  hace(presa) {
    const y = this.yo, H = this.H;
    y.hace({ clip: "ataque", dura: 1.6, pasos: [[H.avisa, () => {
      y.suena("gruñe", 1.4); this.j.fx.anillo(y.p.x, y.p.z, H.radio, ROJO, 0.9);
      for (const o of this.j.infectados) if (o !== y && o.vivo && y.lejosDe(o) < H.radio) { o.orden = H.rapidez; o.pon("ordenado", H.dura); o.escudo = H.escudo; o.pon("escudado", H.dura); o.avisale(presa || this.j.masCerca(o, this.j.humanos)); o.cuerpo.flash(1, 0.1, 0.05, 0.6); }
    }]] });
  }
}
class EclosionAgonica extends Habilidad {
  puede() { return this.j.caidos(this.yo.p, this.H.radio).length > 0; }
  conviene() { return this.j.caidos(this.yo.p, this.H.radio).length > 0; }
  hace() {
    const y = this.yo, H = this.H, m = this.j.fx.aviso("circulo", { x: y.p.x, z: y.p.z, radio: H.radio, dura: H.avisa, color: ROJO });
    y.suena("gruñe", 1.3);
    y.hace({ clip: "ataque_2", dura: H.avisa + 0.6, durAnim: H.avisa, fin: () => this.j.fx.corta(m), pasos: [[H.avisa, () => {
      y.suena("grito", 0.6); this.j.fx.anillo(y.p.x, y.p.z, H.radio, ROJO, 0.7); this.j.caidos(y.p, H.radio).forEach((o) => o.revive(0.6));
    }]] });
  }
}

/* =========================================================== personas */
const ELECTRICO = [0.45, 0.8, 1];
class PingDeBark extends Habilidad {
  hace() {
    const y = this.yo, H = this.H; y.suena("bark", 1); y.cuerpo.tiene("especial") && y.hace({ clip: "especial", dura: 0.7, durAnim: 1.4, desde: 0.35 });
    this.j.fx.anillo(y.p.x, y.p.z, H.radio * 0.4, AZUL, 0.9); this.j.revela(H.dura, (o) => y.lejosDe(o) < H.radio ? (o.R.especial ? 0xff4038 : 0xffb347) : null);
  }
}
class ReflejosDiaCero extends Habilidad {
  hace() { const y = this.yo; y.pon("reflejos", this.H.dura); y.suena("bark", 0.7); y.cuerpo.flash(0.3, 0.7, 1, 0.55); }
}
class KatanaSobrecargada extends Habilidad {
  hace() { const y = this.yo; y.suena("chispa", 1.2); for (const o of this.j.aliados(y)) if (y.lejosDe(o) < 10) o.pon("armadura", this.H.dura); y.pon("armadura", this.H.dura); y.pon("electrico", this.H.dura); y.cuerpo.flash(0.4, 0.8, 1, 0.8); y.cuerpo.hueso("RightHand", v1); this.j.fx.chispas(v1, ELECTRICO, 20, 3); }
}
class Avance extends Habilidad {                 // estocada, casillero, hombro: avanzar pegándole a los que estén en línea
  hace(presa) {
    const y = this.yo, H = this.H, T = H.alcance / H.velocidad, dado = new Set(), [clip, desde, ritmo, repite] = this.clip; y.giro = this.rumbo(presa); y.suena("aire_fuerte");
    y.hace({ clip, desde, ritmo, repite, dura: T + (this.cola || 0.25), firme: true, cuadro: (dt, t) => {
      if (t > T) return;
      y.avanza(Math.sin(y.giro) * H.velocidad * dt, Math.cos(y.giro) * H.velocidad * dt);
      for (const o of this.j.rivales(y)) if (!dado.has(o) && y.lejosDe(o) < 1.15 + (this.largo || 0) && y.enfrente(o, 130)) { dado.add(o); this.dale(o); }
    } });
  }
  dale(o) { const H = this.H, y = this.yo; o.recibe(H.dano * y.fuerza(), y, { empuja: H.empuja || 0.6, aturde: H.aturde, derriba: o.R.especial ? 0 : H.derriba }); o.suena("golpe_fuerte"); this.j.pausa(0.06); }
}
class EstocadaAtletica extends Avance { get clip() { return ["estocar", 0.16, 1.15]; } get largo() { return 0.5; } get cola() { return 0.34; } }
class EmbestidaDeCasillero extends Avance { get clip() { return ["embestir", 0, 1.2, true]; } }
class CargaDeHombro extends Avance { get clip() { return ["embestir", 0, 1.2, true]; } }
class JabalinaPerforante extends Habilidad {
  hace(presa) {
    const y = this.yo, H = this.H; y.giro = this.rumbo(presa);
    y.hace({ clip: "lanzar", dura: 0.85, a: presa, gira: 8, hasta: 0.3, pasos: [[0.36, () => {
      const b = y.cuerpo.hueso("RightHand", v1), a = y.giro; y.suena("aire_fuerte", 1);
      this.j.proyectil({ x: b.x, y: b.y - 0.15, z: b.z, vx: Math.sin(a) * H.velocidad, vz: Math.cos(a) * H.velocidad, vy: 0.4, cae: 1.6, radio: 0.55, forma: "jabalina", atraviesa: true, alcance: H.alcance, de: y,
        toca: (o) => { o.recibe(H.dano * y.fuerza(), y, { empuja: 1.8 }); o.suena("golpe_fuerte"); if (o.vivo && o.colgado) o.bajaDelTecho(); else if (o.vivo && (!o.R.especial || o.vida < o.vidaMax * 0.5)) o.cae("clavado", H.clava, "agarrado"); this.j.pausa(0.05); } });
    }]] });
  }
}
class SprintDeEscuadron extends Habilidad {
  hace() { const y = this.yo; y.suena("cura"); this.j.fx.anillo(y.p.x, y.p.z, 8, 0xffd34d, 0.8); for (const o of [y, ...this.j.aliados(y)]) { o.pon("sinfin", this.H.dura); o.pon("veloz", this.H.dura); o.cansancio = 0; o.estamina = o.estaminaMax; } }
}
class VisionDeResonancia extends Habilidad {
  hace() {
    const y = this.yo, H = this.H; y.suena("bark"); this.j.fx.anillo(y.p.x, y.p.z, 10, 0x9d7bff, 1); this.j.borraSenuelos(true);
    this.j.revela(H.dura, (o) => y.lejosDe(o) < H.radio ? (o.id === "alfa" ? 0xb06bff : o.R.especial ? 0xff4038 : 0xffb347) : null);
  }
}
class PuntoDebil extends Habilidad {
  objetivo(p) { return p || this.j.masCerca(this.yo, this.j.rivales(this.yo).filter((o) => this.yo.lejosDe(o) < this.H.alcance)); }
  hace(presa) { const o = this.objetivo(presa), y = this.yo; if (!o) { y.enfria[this.letra] = 0.5; return; } y.suena("bark"); o.pon("debil", this.H.dura); o.cuerpo.silueta(0xffe14d); o.pon("silueta", this.H.dura); this.j.letrero(o, "Punto débil"); }
}
class BengalaIncendiaria extends Habilidad {
  hace(presa) {
    const y = this.yo, H = this.H; y.giro = this.rumbo(presa);
    const d = presa ? entre(y.lejosDe(presa), 2, H.alcance) : 5;
    y.hace({ clip: "lanzar", dura: 0.85, pasos: [[0.36, () => {
      const b = y.cuerpo.hueso("RightHand", v1), a = y.giro, L = Math.min(d, this.j.mapa.hastaMuro(y.p.x, y.p.z, y.p.x + Math.sin(a) * d, y.p.z + Math.cos(a) * d) - 0.3), T = Math.max(0.35, L / 9); y.suena("aire");
      this.j.proyectil({ x: b.x, y: b.y, z: b.z, vx: Math.sin(a) * L / T, vz: Math.cos(a) * L / T, vy: (this.j.y0 - b.y) / T + 4.5 * T, cae: 9, radio: 0.3, forma: "bengala", de: y, toca: () => {}, pasa: true, acaba: (x, z) => { this.j.suena("lumbre", x, z, 1); this.j.zona({ tipo: "lumbre", x, z, radio: H.radio, dura: H.dura, vida: H.dano_por_segundo, de: y }); } });
    }]] });
  }
}
class AuraCurativa extends Habilidad {
  hace() { const y = this.yo; y.suena("cura"); y.pon("aura", this.H.dura); this.j.fx.anillo(y.p.x, y.p.z, this.H.radio, 0x57e08a, 1); y.hace({ clip: "usar", repite: true, dura: 0.7 }); }
}
class PurgaV5 extends Habilidad {
  hace() { const y = this.yo; y.hace({ clip: "inyectarse", dura: 1.1, pasos: [[0.45, () => { y.suena("cura", 1); y.purga(this.H.quita); y.cuerpo.flash(0.3, 1, 0.6, 0.5); }]] }); }
}
class MaletinDeTrauma extends Habilidad {
  hace() { const y = this.yo; y.hace({ clip: "usar", repite: true, dura: 0.9, pasos: [[0.6, () => { y.suena("cura", 1.2); this.j.fx.anillo(y.p.x, y.p.z, 5, 0x57e08a, 0.9); for (const o of [y, ...this.j.aliados(y)]) if (y.lejosDe(o) < 6 || o === y) { if (!o.vivo) o.revive(0.5); else { o.cura(this.H.vida); o.escudo = this.H.escudo; } } }]] }); }
}
class GuardiaDeAcero extends Habilidad {
  hace(presa) { const y = this.yo; y.giro = this.rumbo(presa); y.pon("guardia", this.H.dura); y.suena("metal", 0.7); y.hace({ clip: "cubrirse", repite: true, dura: this.H.dura, a: presa, gira: 5, firme: true, soltable: true, fin: () => { y.efectos.guardia = 0; } }); }
}
class Barrera extends Habilidad {                // deja un estorbo enfrente: casilleros o un pupitre
  hace(presa) {
    const y = this.yo; y.giro = this.rumbo(presa);
    y.hace({ clip: "empujon" in y.cuerpo.clips ? "empujon" : "armar", dura: 0.7, pasos: [[0.35, () => this.j.barrera(this.que, y.p.x + Math.sin(y.giro) * 1.25, y.p.z + Math.cos(y.giro) * 1.25, y.giro, this.H)]] });
  }
}
class MuroDeCasilleros extends Barrera { get que() { return "lockers"; } }
class VoltearPupitre extends Barrera { get que() { return "barricada"; } }
class GolpeAturdidor extends Habilidad {
  hace(presa) { this.yo.pega({ ...this.j.R.humano.golpe_fuerte, dano: this.H.dano, aturde: this.H.aturde }, presa, 1.15, this.yo.golpeFuerte); }
}

export const HABILIDADES = {
  embestida: Embestida, grito_de_colmena: GritoDeColmena, frenesi: Frenesi,
  lengua_de_anzuelo: LenguaDeAnzuelo, desgarro_de_tendon: DesgarroDeTendon, anclaje_de_techo: AnclajeDeTecho,
  tos_toxica: TosToxica, nube_de_gas: NubeDeGas, estallido_pulmonar: EstallidoPulmonar,
  escupitajo_acido: EscupitajoAcido, abrazo_de_carne: AbrazoDeCarne, carga_de_masa: CargaDeMasa,
  senuelo_acustico: SenueloAcustico, salto_de_pared: SaltoDePared, chillido_neuronal: ChillidoNeuronal,
  marcar_presa: MarcarPresa, orden_de_horda: OrdenDeHorda, eclosion_agonica: EclosionAgonica,
  ping_de_bark: PingDeBark, reflejos_dia_cero: ReflejosDiaCero, katana_sobrecargada: KatanaSobrecargada,
  estocada_atletica: EstocadaAtletica, jabalina_perforante: JabalinaPerforante, sprint_de_escuadron: SprintDeEscuadron,
  vision_de_resonancia: VisionDeResonancia, punto_debil: PuntoDebil, bengala_incendiaria: BengalaIncendiaria,
  aura_curativa: AuraCurativa, purga_v5: PurgaV5, maletin_de_trauma: MaletinDeTrauma,
  guardia_de_acero: GuardiaDeAcero, embestida_de_casillero: EmbestidaDeCasillero, muro_de_casilleros: MuroDeCasilleros,
  golpe_aturdidor: GolpeAturdidor, voltear_pupitre: VoltearPupitre, carga_de_hombro: CargaDeHombro
};
