/* ==========================================================
   Mando — lo que se ve y se toca encima del juego
   Teléfono: palanca con el pulgar izquierdo, la cámara arrastrando con el derecho y botones abajo a la derecha.
   Computadora: WASD, ratón para la cámara, clic o J golpe, K golpe fuerte, espacio rodar, Z X C habilidades, E usar, F linterna, Mayús correr.
   ========================================================== */
import * as THREE from "three";
import { entre } from "./actor.js";

const v = new THREE.Vector3();
const crea = (h) => { const t = document.createElement("template"); t.innerHTML = h.trim(); return t.content.firstChild; };
export const esc = (s) => String(s).replace(/[&<>"]/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]));

export class Mando {
  constructor(j) {
    this.j = j; this.x = 0; this.z = 0; this.fuerza = 0; this.correr = false; this.teclas = new Set(); this.quieta = 9; this.etis = new Map(); this.numeros = []; this.dicho = new Set();
    this.tactil = matchMedia("(pointer: coarse)").matches;
    this.n = crea(`<div class="jg${this.tactil ? " tactil" : ""}">
      <div class="jg-rendijas"></div><div class="jg-capa sangre"></div><div class="jg-capa gas"></div><div class="jg-capa sordo"></div><div class="jg-capa shock"></div>
      <div class="jg-etis"></div>
      <div class="jg-barras"><b></b>
        <div class="b vida"><u></u><s></s><em></em></div><div class="b est"><u></u></div><div class="b carga"><u></u><em></em></div><div class="jg-efectos"></div></div>
      <div class="jg-arriba"><button type="button" data-q="luz" aria-label="Apagar o prender la luz">☾</button><button type="button" data-q="son" aria-label="Sonido">♪</button><button type="button" data-q="menu" aria-label="Cambiar">⇄</button><button type="button" data-q="sale" aria-label="Salir">✕</button></div>
      <div class="jg-aviso" hidden><b></b><span></span></div><div class="jg-msj" hidden><b></b><span></span></div>
      <div class="jg-pal"><i></i></div>
      <div class="jg-prog" hidden><u></u></div>
      <div class="jg-botones">
        <button type="button" class="usar" data-b="usar" hidden></button>
        <button type="button" class="h" data-b="Z"><i></i><b>Z</b><small></small></button><button type="button" class="h" data-b="X"><i></i><b>X</b><small></small></button><button type="button" class="h" data-b="C"><i></i><b>C</b><small></small></button>
        <button type="button" class="fuerte" data-b="fuerte"><small></small></button><button type="button" class="rodar" data-b="rodar"><i></i><small></small></button><button type="button" class="golpe" data-b="golpe"><small></small></button>
      </div>
      <div class="jg-negro"><b></b><span></span></div></div>`);
    j.cont.appendChild(this.n);
    const q = (s) => this.n.querySelector(s); this.q = q;
    this.E = { vida: q(".vida u"), escudo: q(".vida s"), nvida: q(".vida em"), est: q(".est u"), best: q(".est"), carga: q(".carga u"), ncarga: q(".carga em"), bcarga: q(".carga"), nom: q(".jg-barras b"), ef: q(".jg-efectos"), etis: q(".jg-etis"), pal: q(".jg-pal"), stick: q(".jg-pal i"), usar: q(".usar"), prog: q(".jg-prog"), uprog: q(".jg-prog u"), aviso: q(".jg-aviso"), msj: q(".jg-msj"), negro: q(".jg-negro") };
    this.B = Object.fromEntries([...this.n.querySelectorAll("[data-b]")].map((b) => [b.dataset.b, b]));
    this.capas = Object.fromEntries(["sangre", "gas", "sordo", "shock"].map((k) => [k, { el: q(".jg-capa." + k), v: 0, antes: -1 }]));
    this.oye = [];
    const on = (el, e, f, o) => { el.addEventListener(e, f, o); this.oye.push([el, e, f, o]); };
    const L = j.lienzo; let pal = null, cam = null;
    // la palanca aparece donde se ponga el pulgar, en la parte de abajo a la izquierda
    const baja = (e) => {
      j.sonidos.enciende();
      const r = L.getBoundingClientRect(), x = e.clientX - r.left, y = e.clientY - r.top;
      if (e.pointerType !== "mouse" && !pal && x < r.width * 0.46 && y > r.height * 0.3) { pal = { id: e.pointerId, x, y }; this.E.pal.style.transform = `translate(${x}px,${y}px)`; this.E.pal.classList.add("on"); }
      else if (!cam) cam = { id: e.pointerId, x: e.clientX, y: e.clientY, t: performance.now(), m: 0, raton: e.pointerType === "mouse" };
      try { L.setPointerCapture(e.pointerId); } catch (_) { /* nada */ }
    };
    const mueve = (e) => {
      if (pal && e.pointerId === pal.id) {
        const r = L.getBoundingClientRect(); let dx = e.clientX - r.left - pal.x, dy = e.clientY - r.top - pal.y; const d = Math.hypot(dx, dy), m = 46;
        if (d > m) { pal.x += dx / d * (d - m) * 0.6; pal.y += dy / d * (d - m) * 0.6; this.E.pal.style.transform = `translate(${pal.x}px,${pal.y}px)`; dx *= m / d; dy *= m / d; }
        this.x = dx / m; this.z = dy / m; this.fuerza = Math.min(1, d / m); this.correr = d > m * 0.94; this.E.stick.style.transform = `translate(${dx}px,${dy}px)`; this.E.pal.classList.toggle("corre", this.correr);
      } else if (cam && e.pointerId === cam.id) { const dx = e.clientX - cam.x, dy = e.clientY - cam.y; cam.x = e.clientX; cam.y = e.clientY; cam.m += Math.abs(dx) + Math.abs(dy); j.giraCamara(-dx * (this.tactil ? 0.0062 : 0.005), -dy * 0.0042); this.quieta = 0; }
    };
    const sube = (e) => {
      if (pal && e.pointerId === pal.id) { pal = null; this.x = this.z = this.fuerza = 0; this.correr = false; this.E.pal.classList.remove("on", "corre"); this.E.stick.style.transform = ""; }
      if (cam && e.pointerId === cam.id) { if (cam.raton && cam.m < 6 && performance.now() - cam.t < 260) this.toca(e.button === 2 ? "fuerte" : "golpe"); cam = null; }
    };
    on(L, "pointerdown", baja); on(L, "pointermove", mueve); on(L, "pointerup", sube); on(L, "pointercancel", sube); on(L, "contextmenu", (e) => e.preventDefault());
    for (const k in this.B) {
      const b = this.B[k];
      on(b, "pointerdown", (e) => { e.preventDefault(); e.stopPropagation(); j.sonidos.enciende(); b.classList.add("p"); try { b.setPointerCapture(e.pointerId); } catch (_) { /* nada */ } this.toca(k); });
      const fin = (e) => { e.preventDefault(); b.classList.remove("p"); this.deja(k); }; on(b, "pointerup", fin); on(b, "pointercancel", fin); on(b, "contextmenu", (e) => e.preventDefault());
    }
    on(q(".jg-arriba"), "click", (e) => { const b = e.target.closest("[data-q]"); if (b) j.boton(b.dataset.q, b); });
    const T = { j: "golpe", k: "fuerte", " ": "rodar", z: "Z", x: "X", c: "C", e: "usar", q: "Z", r: "X", v: "C" };
    on(window, "keydown", (e) => { if (e.repeat || e.ctrlKey || e.metaKey) return; const k = e.key.toLowerCase(); if (T[k]) { e.preventDefault(); this.toca(T[k]); } if (k === "f") j.boton("luz"); if (k === "escape") j.boton("sale"); if (/^(w|a|s|d|arrow.*|shift)$/.test(k)) e.preventDefault(); this.teclas.add(k); });
    on(window, "keyup", (e) => { const k = e.key.toLowerCase(); this.teclas.delete(k); if (T[k]) this.deja(T[k]); }); on(window, "blur", () => this.teclas.clear());
  }
  toca(k) { this.j.accion(k, true); }
  deja(k) { this.j.accion(k, false); }
  /* hacia dónde quiere caminar, vista desde la cámara: x a la derecha, z hacia acá */
  palanca() {
    const T = this.teclas; let x = this.x, z = this.z, m = this.fuerza, c = this.correr;
    const kx = (T.has("d") || T.has("arrowright") ? 1 : 0) - (T.has("a") || T.has("arrowleft") ? 1 : 0), kz = (T.has("s") || T.has("arrowdown") ? 1 : 0) - (T.has("w") || T.has("arrowup") ? 1 : 0);
    if (kx || kz) { const l = Math.hypot(kx, kz); x = kx / l; z = kz / l; m = 0.85; c = T.has("shift"); }
    return { x, z, m, c };
  }

  /* ---------- lo que se ve ---------- */
  jugador(a) {
    const H = a.bando === "humano"; this.E.nom.textContent = a.nombre; this.n.classList.toggle("inf", !H); this.E.bcarga.hidden = !H;
    for (const l of ["Z", "X", "C"]) this.B[l].querySelector("small").textContent = a[l].H.nombre;
    this.B.golpe.querySelector("small").textContent = H ? "Golpe" : a.R.golpe ? "Zarpazo" : "—"; this.B.fuerte.querySelector("small").textContent = H ? "Fuerte" : a.R.agarra ? "Agarrar" : a.R.mordida ? "Morder" : ""; this.B.fuerte.hidden = !H && !a.R.agarra && !a.R.mordida; this.B.golpe.hidden = !H && !a.R.golpe;
    this.B.rodar.querySelector("small").textContent = "Rodar"; this.B.rodar.hidden = !H;
  }
  cuadro(dt) {
    const a = this.j.jugador, E = this.E, p = (el, f) => { const s = `scaleX(${entre(f, 0, 1).toFixed(3)})`; if (el._s !== s) { el._s = s; el.style.transform = s; } }, t = (el, s) => { if (el._t !== s) { el._t = s; el.textContent = s; } };
    this.quieta += dt;
    p(E.vida, a.vida / a.vidaMax); p(E.escudo, a.escudo / a.vidaMax); t(E.nvida, Math.ceil(a.vida) + (a.escudo > 0 ? " +" + Math.ceil(a.escudo) : "")); p(E.est, a.estamina / a.estaminaMax); E.best.classList.toggle("cansado", a.cansancio > 0);
    if (a.bando === "humano") { p(E.carga, a.carga / 100); t(E.ncarga, "Carga viral " + Math.round(a.carga) + " %"); E.bcarga.classList.toggle("alta", a.carga > 60); }
    for (const l of ["Z", "X", "C"]) { const h = a[l], f = entre(h.falta / h.H.enfria, 0, 1), b = this.B[l], g = Math.round(f * 100); if (b._g !== g) { b._g = g; b.style.setProperty("--g", g); b.classList.toggle("no", f > 0); b.querySelector("b").textContent = f > 0 ? Math.ceil(h.falta) : l; } }
    if (a.bando === "humano") { const f = Math.round(entre(a.enfria.rodar / a.H.esquivar.enfria, 0, 1) * 100); if (this.B.rodar._g !== f) { this.B.rodar._g = f; this.B.rodar.style.setProperty("--g", f); } }
    const es = a.estado === "escondido"; if (this._es !== es) { this._es = es; this.n.classList.toggle("escondido", es); }
    const ayuda = a.agarrado || a.estado === "arrastrado" || (a.agarres && a.agarres.length); if (this._ay !== !!ayuda) { this._ay = !!ayuda; this.n.classList.toggle("zafa", !!ayuda); this.B.golpe.querySelector("small").textContent = ayuda ? (a.estado === "arrastrado" ? "¡Corta!" : "¡Zafarte!") : a.bando === "humano" ? "Golpe" : "Zarpazo"; }
    // efectos activos
    const N = { milagrosa: "Milagrosa", electrico: "Electrificado", sinfin: "Sin cansancio", reflejos: "Reflejos", aura: "Curando", sangrado: "Sangrando", lento: "Lento", marcado: "Marcado", sin_linterna: "Sin linterna", frenesi: "Frenesí", ordenado: "Orden del Alfa", ventaja: "Con ventaja" };
    let s = Object.keys(N).filter((k) => a.tiene(k)).map((k) => N[k] + (a.efectos[k] < 100 ? " " + Math.ceil(a.efectos[k]) : "")); if (a.extintor > 0) s.unshift("Extintor " + Math.ceil(a.extintor / this.j.R.entorno.extintor.carga * 100) + " %"); if (a.shock) s.unshift("Shock Séptico"); t(E.ef, s.join(" · "));
    // capas: rojo al recibir, amarillo en el gas, tapado cuando quedas sordo
    const C = this.capas; this.meta = this.meta || {}; const M = { sangre: Math.max(0, (this.meta.sangre || 0) - dt * 1.8, a.vida / a.vidaMax < 0.3 && a.vivo ? 0.28 + 0.12 * Math.sin(this.j.t * 5) : 0), gas: a.tiene("gaseado") ? 0.85 : a.tiene("nublado") ? 0.9 : a.tiene("intoxicado") ? 0.4 : 0, sordo: a.tiene("sordo") ? 0.8 : 0, shock: a.shock ? 0.8 : 0 }; this.meta.sangre = Math.max(0, (this.meta.sangre || 0) - dt * 1.8);
    for (const k in C) { const c = C[k]; c.v += (M[k] - c.v) * Math.min(1, dt * (k === "sangre" ? 20 : 5)); const o = c.v < 0.01 ? 0 : Math.round(c.v * 50) / 50; if (o !== c.antes) { c.antes = o; c.el.style.opacity = o; } }
    if (this.tAviso > 0 && (this.tAviso -= dt) <= 0) E.aviso.hidden = true; if (this.tMsj > 0 && (this.tMsj -= dt) <= 0) E.msj.hidden = true;
    this.etiquetas(dt);
  }
  duele(f) { this.meta = this.meta || {}; this.meta.sangre = Math.min(1, (this.meta.sangre || 0) + f); }
  progreso(f) { this.E.prog.hidden = f === null; if (f !== null) this.E.uprog.style.transform = `scaleX(${entre(f, 0, 1)})`; }
  usar(t) { if (this._us === t) return; this._us = t; this.E.usar.hidden = !t; if (t) this.E.usar.textContent = t; }
  aviso(tit, txt, s = 4) { this.E.msj.hidden = true; this.tMsj = 0; this.E.aviso.hidden = false; this.E.aviso.firstChild.textContent = tit; this.E.aviso.lastChild.textContent = txt || ""; this.tAviso = s; }
  mensaje(tit, txt, s = 4) { this.E.aviso.hidden = true; this.tAviso = 0; this.E.msj.hidden = false; this.E.msj.firstChild.textContent = tit; this.E.msj.lastChild.textContent = txt || ""; this.tMsj = s; }
  negro(tit, txt) { this.E.negro.classList.toggle("on", !!tit); if (tit) { this.E.negro.firstChild.textContent = tit; this.E.negro.lastChild.textContent = txt || ""; } }

  /* ---------- letreros que siguen a algo del lugar ---------- */
  eti(k, clase) { let e = this.etis.get(k); if (!e) { e = { el: crea(`<div class="jg-eti ${clase}"></div>`), visto: 0 }; this.E.etis.appendChild(e.el); this.etis.set(k, e); } e.visto = this.j.t; return e; }
  lugar(e, x, y, z, orilla) {
    const r = this.j.tam, c = this.j.camara; v.set(x, y, z).project(c); let px = (v.x * 0.5 + 0.5) * r.w, py = (-v.y * 0.5 + 0.5) * r.h; const fuera = v.z > 1 || px < 0 || px > r.w || py < 0 || py > r.h;
    if (fuera && !orilla) { e.el.style.display = "none"; return false; }
    if (fuera) { if (v.z > 1) { px = r.w - px; py = r.h * 0.4; } px = entre(px, 40, r.w - 40); py = entre(py, 110, r.h - 260); }
    e.el.style.display = ""; e.el.style.transform = `translate(${px.toFixed(1)}px,${py.toFixed(1)}px)`; return true;
  }
  etiquetas(dt) {
    const J = this.j, a = J.jugador;
    for (const o of J.rivales(a)) {
      const d = a.lejosDe(o); if (d > 13 || o.escondido || (o.colgado && !o.tiene("silueta")) || (!a.ve(o) && !o.tiene("silueta")) || (J.oscuro && d > 6 && !o.tiene("silueta"))) continue;
      const e = this.eti(o, "vida"); if (!e.b) { e.el.innerHTML = `<span>${esc(o.nombre)}</span><u><i></i></u>`; e.b = e.el.querySelector("i"); }
      e.b.style.transform = `scaleX(${entre(o.vida / o.vidaMax, 0, 1)})`; e.el.classList.toggle("debil", o.tiene("debil") || o.abierto > 0 || o.estado === "aturdido"); e.el.style.opacity = d > 9 ? 0.55 : 1;
      this.lugar(e, o.p.x, o.p.y + (o.colgado ? 1.2 : o.id === "gancho" ? 1.35 : 1.98), o.p.z);
    }
    for (const s of J.senuelos) { const e = this.eti(s, "auxilio"); if (!e.b) { e.b = 1; e.el.innerHTML = "<b>!</b><span>Piden ayuda</span>"; } e.el.style.opacity = a.bando === "infectado" ? 0.8 : Math.sin(J.t * 31) > 0.93 || Math.sin(J.t * 7.3) > 0.985 ? 0.15 : 1; this.lugar(e, s.x, J.y0 + 1.5, s.z, true); }
    for (const c of J.tapas) if (c.puesta && c.vida < c.vidaMax && a.p.distanceTo(c.caja.position) < 9) { const e = this.eti(c, "cosa"); if (!e.b) { e.el.innerHTML = "<u><i></i></u>"; e.b = e.el.querySelector("i"); } e.b.style.transform = `scaleX(${c.vida / c.vidaMax})`; this.lugar(e, c.x, J.y0 + 1.35, c.z); }
    if (J.cercana && J.cercana.txt) { const c = J.cercana.cosa, e = this.eti("usar", "usa"); if (e.txt !== J.cercana.txt) { e.txt = J.cercana.txt; e.el.innerHTML = `<span>${this.tactil ? "" : "<kbd>E</kbd> "}${esc(e.txt)}</span>`; } this.lugar(e, c.x, J.y0 + (c.d.y || 0) + Math.min(1.5, c.medida.y * 0.7 + 0.15), c.z); }
    for (const n of this.numeros.slice()) { n.t += dt; if (n.t > n.s) { this.numeros.splice(this.numeros.indexOf(n), 1); n.e.el.remove(); continue; } this.lugar(n.e, n.x, n.y + n.t * 0.7, n.z); n.e.el.style.opacity = Math.min(1, (n.s - n.t) * 3); }
    for (const [k, e] of this.etis) if (e.visto < J.t - 0.05) { e.el.remove(); this.etis.delete(k); }
  }
  flota(x, y, z, txt, clase, s = 0.9) { if (this.numeros.length > 14) { this.numeros.shift().e.el.remove(); } const e = { el: crea(`<div class="jg-eti ${clase}">${esc(txt)}</div>`) }; this.E.etis.appendChild(e.el); this.numeros.push({ e, x, y, z, t: 0, s }); this.lugar(e, x, y, z); }
  quita() { this.oye.forEach(([el, e, f, o]) => el.removeEventListener(e, f, o)); this.n.remove(); }
}
