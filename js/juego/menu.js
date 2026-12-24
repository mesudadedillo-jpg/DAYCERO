/* ==========================================================
   Menú de la práctica: de qué lado, con quién y contra quién
   ========================================================== */
import { vistaPrevia } from "../rutas3d.js";
import { esc } from "./mando.js";

export class Menu {
  constructor(j, listo, cierra) {
    this.j = j; this.listo = listo; const g = this.lee(); this.bando = g.bando || "humano"; this.yo = { humano: "josh", infectado: "comun", ...(g.yo || {}) }; this.contra = { humano: ["comun"], infectado: ["estudiante"], ...(g.contra || {}) }; this.cuantos = g.cuantos || 1;
    if (j.pedido) { Object.assign(this.contra, j.pedido.contra ? { humano: j.pedido.contra } : {}); if (j.pedido.bando) this.bando = j.pedido.bando; if (j.pedido.yo) this.yo[this.bando] = j.pedido.yo; j.pedido = null; }
    for (const b of ["humano", "infectado"]) { if (!this.abierto(this.yo[b], b)) this.yo[b] = this.primero(b); this.contra[b] = this.contra[b].filter((i) => this.abierto(i, b === "humano" ? "infectado" : "humano")); if (!this.contra[b].length) this.contra[b] = [this.primero(b === "humano" ? "infectado" : "humano")]; }
    this.n = document.createElement("div"); this.n.className = "jg-menu"; j.cont.appendChild(this.n);
    this.n.addEventListener("click", (e) => {
      const b = e.target.closest("button"); if (!b) return;
      if (b.dataset.bando) this.bando = b.dataset.bando;
      else if (b.dataset.yo) { if (this.cerrado(b)) return; this.yo[this.bando] = b.dataset.yo; }
      else if (b.dataset.contra) { if (this.cerrado(b)) return; const L = this.contra[this.bando], i = L.indexOf(b.dataset.contra); if (i >= 0) { if (L.length > 1) L.splice(i, 1); } else { L.push(b.dataset.contra); if (L.length > 4) L.shift(); } }
      else if (b.dataset.n) this.cuantos = +b.dataset.n;
      else if (b.dataset.todos !== undefined) { this.j.verTodos(); }
      else if (b.classList.contains("cierra")) { this.quita(); cierra(); return; }
      else if (b.classList.contains("jg-ya")) { this.guarda(); this.quita(); j.sonidos.enciende(); listo({ bando: this.bando, yo: this.yo[this.bando], contra: this.contra[this.bando].slice(), cuantos: Math.max(this.cuantos, this.contra[this.bando].length) }); return; }
      const y = this.n.scrollTop; this.pinta(); this.n.scrollTop = y;
    });
    this.pinta();
  }
  lee() { try { return JSON.parse(localStorage.getItem("daycero.practica")) || {}; } catch (e) { return {}; } }
  guarda() { try { localStorage.setItem("daycero.practica", JSON.stringify({ bando: this.bando, yo: this.yo, contra: this.contra, cuantos: this.cuantos })); } catch (e) { /* sin memoria */ } }
  abierto(id, bando) { const R = this.j.R[bando === "humano" ? "humanos" : "infectados"][id]; return !!R && this.j.abiertos(R.modelo); }
  /* con quién empezar: Josh o Diego si ya salieron en lo que se ha leído; si no, el Estudiante o el infectado común */
  primero(b) { const T = this.j.R[b === "humano" ? "humanos" : "infectados"]; return Object.keys(T).find((i) => T[i].modelo && this.abierto(i, b)) || (b === "humano" ? "estudiante" : "comun"); }
  cerrado(b) { return b.classList.contains("cerrado"); }
  fichas(bando, que, si) {
    const T = this.j.R[bando === "humano" ? "humanos" : "infectados"];
    return Object.keys(T).filter((i) => T[i].modelo).map((i) => { const R = T[i], ok = this.j.abiertos(R.modelo), v = vistaPrevia(this.j.modelos[R.modelo].archivo); return `<button type="button" data-${que}="${i}" class="${si(i) ? "si " : ""}${ok ? "" : "cerrado"}"><span class="foto">${v ? `<img src="${v}" alt="" loading="lazy">` : ""}</span>${ok ? esc(R.nombre) : "🔒 Bloqueado"}<small>${ok ? esc(R.titulo || (R.especial ? "Especial" : "Cepa común")) : "Sigue leyendo"}</small></button>`; }).join("");
  }
  habilidades(R) { return `<ul class="jg-hab">${["z", "x", "c"].map((l) => { const H = this.j.R.habilidades[R[l]]; return `<li><kbd>${l.toUpperCase()}</kbd><span><b>${esc(H.nombre)}</b> · ${H.enfria} s<br>${esc(H.que_hace)}</span></li>`; }).join("")}</ul>`; }
  pinta() {
    const H = this.bando === "humano", R = this.j.R[H ? "humanos" : "infectados"][this.yo[this.bando]], cerrados = [...Object.values(this.j.R.infectados), ...Object.values(this.j.R.humanos)].some((x) => x.modelo && !this.j.abiertos(x.modelo));
    this.n.classList.toggle("inf", !H);
    this.n.innerHTML = `<div><button type="button" class="cierra" aria-label="Cerrar">✕</button><h2>Practicar aquí</h2><p>${esc(this.j.nombreLugar)}. Elige de qué lado juegas, con quién y contra quién.</p>
      <div class="jg-bandos"><button type="button" data-bando="humano" class="${H ? "si" : ""}">Humano</button><button type="button" data-bando="infectado" class="${H ? "" : "si"}">Infectado</button></div>
      ${cerrados ? `<p class="spoiler">Los que siguen bloqueados salen más adelante en el libro. <button type="button" data-todos>Ver todos (spoiler)</button></p>` : ""}
      <h3>Eres</h3><div class="jg-fichas">${this.fichas(this.bando, "yo", (i) => i === this.yo[this.bando])}</div>
      <h3>${esc(R.nombre)}: ${R.vida} de vida</h3>${R.pasiva ? `<p>${esc(R.pasiva[0].toUpperCase() + R.pasiva.slice(1))}.</p>` : ""}${this.habilidades(R)}
      <h3>Contra</h3><div class="jg-fichas">${this.fichas(H ? "infectado" : "humano", "contra", (i) => this.contra[this.bando].includes(i))}</div>
      <h3>Cuántos a la vez</h3><div class="jg-cuantos">${[1, 2, 3, 5].map((n) => `<button type="button" data-n="${n}" class="${this.cuantos === n ? "si" : ""}">${n}</button>`).join("")}</div>
      <button type="button" class="jg-ya">Empezar</button></div>`;
  }
  quita() { this.n.remove(); }
}
