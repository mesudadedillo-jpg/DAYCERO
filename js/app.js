/* ==========================================================
   Día Cero: Carne y Acero — app del lector
   Rutas:  #/  #/capitulos  #/leer/1.3  #/personajes  #/personajes/josh  #/taller/aranoide  #/musica  #/apoyar  #/creditos  #/archivo
   ========================================================== */
(function () {
  "use strict";

  const CFG = window.DC_CONFIG || {};
  const HIST = window.DC_HISTORIA || { capitulos: [] };
  const PERS = window.DC_PERSONAJES || [];
  const EXPED = window.DC_EXPEDIENTES || {};
  const MUSICA = window.DC_MUSICA || [];
  const ESCENAS = window.DC_ESCENAS || {};

  const $ = (s, el = document) => el.querySelector(s);
  const $$ = (s, el = document) => Array.from(el.querySelectorAll(s));
  const app = $("#app");
  const esc = (t) => String(t ?? "").replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));

  /* ---------- Almacenamiento (puede fallar en modo privado) ---------- */
  const guardado = {
    leer(clave, defecto) {
      try { const v = localStorage.getItem("dc_" + clave); return v ? JSON.parse(v) : defecto; } catch (e) { return defecto; }
    },
    escribir(clave, valor) {
      try { localStorage.setItem("dc_" + clave, JSON.stringify(valor)); } catch (e) { /* sin almacenamiento */ }
    }
  };
  const estado = {
    leidos: new Set(guardado.leer("leidos", [])),
    posiciones: guardado.leer("posiciones", {}),
    ultima: guardado.leer("ultima", null),
    lejos: guardado.leer("lejos", null) || guardado.leer("ultima", null), // la parte más adelantada que ha abierto: releer no cierra expedientes
    ajustes: Object.assign({ tam: 1, tema: "noche", musicaAuto: false, spoilers: false, sinVoz: false, ambienteLector: true, volLector: 0.3, volEfectos: 0.8, silencio: false }, guardado.leer("ajustes", {}))
  };
  // Qué suena al leer: "efectos" (lo normal), "musica" o "nada". Quien ya había apagado el ambiente se queda sin sonido.
  if (!["efectos", "musica", "nada"].includes(estado.ajustes.sonidoLector)) estado.ajustes.sonidoLector = estado.ajustes.ambienteLector === false ? "nada" : "efectos";
  estado.ajustes.ambienteLector = estado.ajustes.sonidoLector === "musica";
  const EFECTOS = window.DC_EFECTOS || null;
  const guardarTodo = () => {
    guardado.escribir("leidos", Array.from(estado.leidos));
    guardado.escribir("posiciones", estado.posiciones);
    guardado.escribir("ultima", estado.ultima);
    guardado.escribir("lejos", estado.lejos);
    guardado.escribir("ajustes", estado.ajustes);
  };

  /* ---------- Índice plano de partes ---------- */
  const partes = [];
  HIST.capitulos.forEach((cap) => cap.partes.forEach((p) => partes.push(Object.assign({ capitulo: cap }, p))));
  const buscarParte = (id) => partes.find((p) => p.id === id);
  const indiceParte = (id) => partes.findIndex((p) => p.id === id);
  const totalMinutos = partes.reduce((s, p) => s + p.minutos, 0);
  const nombreParte = (p) => (p.id === "prologo" ? "Prólogo" : p.numero);
  const leido = (id) => estado.leidos.has(id);
  /* ---------- Archivo 12:58 (sellado con la llave en Morse) ---------- */
  const SELLO = { abierto: false, llave: null, datos: null, urls: {} };
  const MORSE = { ".-": "A", "-...": "B", "-.-.": "C", "-..": "D", ".": "E", "..-.": "F", "--.": "G", "....": "H", "..": "I", ".---": "J", "-.-": "K",
    ".-..": "L", "--": "M", "-.": "N", "---": "O", ".--.": "P", "--.-": "Q", ".-.": "R", "...": "S", "-": "T", "..-": "U", "...-": "V", ".--": "W",
    "-..-": "X", "-.--": "Y", "--..": "Z", "-----": "0", ".----": "1", "..---": "2", "...--": "3", "....-": "4", ".....": "5", "-....": "6",
    "--...": "7", "---..": "8", "----.": "9" };
  const esMorse = (t) => /^[\s.\-·•—–_\/|]+$/.test(t) && /[.\-·•—–_]/.test(t);
  function leerLlave(t) {
    t = String(t || "");
    if (esMorse(t)) {
      return t.replace(/[·•]/g, ".").replace(/[—–_]/g, "-").split(/[\s\/|]+/).filter(Boolean).map((c) => MORSE[c] || "?").join("");
    }
    return t.toUpperCase().normalize("NFD").replace(/[^A-Z0-9]/g, "");
  }
  const b64 = (t) => Uint8Array.from(atob(t), (c) => c.charCodeAt(0));
  async function abrirSello(texto) {
    const S = window.DC_SELLADO;
    if (!S || !window.crypto || !crypto.subtle) throw new Error("sin-archivo");
    const codigo = leerLlave(texto);
    if (codigo.length < 6 || codigo.includes("?")) throw new Error("llave");
    const base = await crypto.subtle.importKey("raw", new TextEncoder().encode(codigo), "PBKDF2", false, ["deriveKey"]);
    const llave = await crypto.subtle.deriveKey({ name: "PBKDF2", salt: b64(S.sal), iterations: S.iter, hash: "SHA-256" }, base, { name: "AES-GCM", length: 256 }, false, ["decrypt"]);
    const abrir = (bytes) => crypto.subtle.decrypt({ name: "AES-GCM", iv: bytes.slice(0, 12) }, llave, bytes.slice(12));
    try { await abrir(b64(S.prueba)); } catch (e) { throw new Error("llave"); }
    const datos = JSON.parse(new TextDecoder().decode(await abrir(b64(S.datos))));
    Object.assign(SELLO, { abierto: true, llave, datos, abrir });
    (datos.modelos || []).forEach((m) => { MODELOS[m.id] = Object.assign({ ficha: [], nombres: {} }, m); });
    guardado.escribir("llave", codigo);
    return datos;
  }
  // Si el archivo se volvió a sellar después de abrir la página (modelos nuevos), la página trae la lista vieja:
  // se vuelve a pedir datos/sellado.js al servidor y se abre otra vez con la llave guardada.
  // descarga con dos reintentos (mala señal)
  async function traer(url, intentos = 3) {
    for (let i = 0; ; i++) {
      try {
        const r = await fetch(url, { cache: "no-cache" });
        if (r.ok) return r;
        if (r.status === 404) throw Object.assign(new Error("no-esta"), { final: true });
        throw new Error("red");
      } catch (e) {
        if (e.final || i >= intentos - 1) throw e;
        await new Promise((ok) => setTimeout(ok, 1200 * (i + 1)));
      }
    }
  }
  async function refrescarSello() {
    const r = await traer("datos/sellado.js?t=" + Date.now());
    const txt = await r.text();
    window.DC_SELLADO = JSON.parse(txt.slice(txt.indexOf("{"), txt.lastIndexOf("}") + 1));
    Object.values(SELLO.urls).forEach((u) => URL.revokeObjectURL(u));
    SELLO.urls = {};
    const llave = guardado.leer("llave", null);
    if (!llave) throw new Error("llave");
    await abrirSello(llave);
  }
  async function urlSellada(id, otraVez = true) {
    if (SELLO.urls[id]) return SELLO.urls[id];
    try {
      const r = await traer(MODELOS[id].archivo);
      const plano = await SELLO.abrir(new Uint8Array(await r.arrayBuffer()));
      return (SELLO.urls[id] = URL.createObjectURL(new Blob([plano], { type: "model/gltf-binary" })));
    } catch (e) {
      if (!otraVez) throw e;
      await refrescarSello();
      return urlSellada(id, false);
    }
  }

  // Una tarjeta se desbloquea al haber llegado a esa parte (leída o empezada).
  const desbloqueado = (id) => id === "extra" ? SELLO.abierto : estado.ajustes.spoilers || !id || id === "prologo" || leido(id) ||
    (estado.lejos && indiceParte(estado.lejos) >= indiceParte(id));

  // Una hoja de expediente se abre al TERMINAR la parte donde pasa (o al ir ya más adelante).
  const hojaAbierta = (desde) => !desde || estado.ajustes.spoilers || leido(desde) ||
    !!(estado.lejos && indiceParte(estado.lejos) > indiceParte(desde));
  const nombrePj = (p) => (p.oculto && !hojaAbierta(p.hasta) ? p.oculto : p.nombre);

  /* ---------- Aviso ---------- */
  let avisoTimer;
  function aviso(html, ms = 3500) {
    const el = $("#aviso");
    el.innerHTML = html;
    el.classList.add("visible");
    clearTimeout(avisoTimer);
    avisoTimer = setTimeout(() => el.classList.remove("visible"), ms);
    return el;
  }

  /* ---------- Ambiente ---------- */
  let capaActiva = "a";
  let ambienteActual = "";
  function ambiente(nombre, imagen) {
    const clave = nombre + "|" + (imagen || "");
    if (clave === ambienteActual) return;
    ambienteActual = clave;
    const sig = capaActiva === "a" ? "b" : "a";
    const nueva = $(".amb-" + sig);
    const vieja = $(".amb-" + capaActiva);
    nueva.dataset.amb = nombre;
    if (imagen) {
      nueva.classList.add("con-imagen");
      nueva.style.backgroundImage = `url("${imagen}")`;
    } else {
      nueva.classList.remove("con-imagen");
      nueva.style.backgroundImage = "";
    }
    nueva.classList.add("activa");
    vieja.classList.remove("activa");
    capaActiva = sig;
  }

  /* ---------- Música ---------- */
  const audio = $("#audio");
  const rep = $("#reproductor");
  let cancionActual = null;
  const buscarCancion = (id) => MUSICA.find((c) => c.id === id);

  /* Modo ambiente: en el lector suena la versión sin voz de la canción del capítulo,
     bajito y en bucle. Fuera del lector la música suena normal. */
  const VOL_NORMAL = 0.8;
  let modoAmbiente = false;
  const volumenObjetivo = () => (modoAmbiente ? (estado.ajustes.silencio ? 0 : estado.ajustes.volLector) : VOL_NORMAL);
  let fundido = null;
  // Baja el volumen poco a poco y luego hace «accion» (para cambiar de canción sin golpe)
  function fundirYHacer(accion, ms = 450) {
    clearInterval(fundido);
    if (audio.paused || !audio.src) { accion(); return; }
    const v0 = audio.volume, pasos = Math.max(1, Math.round(ms / 40));
    let n = 0;
    fundido = setInterval(() => {
      n++; audio.volume = Math.max(0, v0 * (1 - n / pasos));
      if (n >= pasos) { clearInterval(fundido); fundido = null; accion(); }
    }, 40);
  }
  // Sube el volumen poco a poco hasta el objetivo
  function subirVolumen(ms = 700) {
    clearInterval(fundido);
    const meta = volumenObjetivo(), pasos = Math.max(1, Math.round(ms / 40));
    audio.volume = 0;
    let n = 0;
    fundido = setInterval(() => {
      n++; audio.volume = Math.min(meta, meta * (n / pasos));
      if (n >= pasos) { clearInterval(fundido); fundido = null; audio.volume = volumenObjetivo(); }
    }, 40);
  }
  const aplicarVolumen = () => { if (!fundido) audio.volume = volumenObjetivo(); };

  function tocar(id, { silencioso = false, ambiente = false } = {}) {
    const c = buscarCancion(id);
    if (!c) return;
    if (!c.archivo) { aviso(`«${esc(c.titulo)}» llegará pronto.`); return; }
    if (cancionActual && cancionActual.id === id && modoAmbiente === ambiente) {
      if (audio.paused) audio.play().catch(() => {});
      return;
    }
    const empezar = () => {
      modoAmbiente = ambiente;
      cancionActual = c;
      audio.loop = ambiente;
      audio.src = ambiente ? (c.sinVoz || c.archivo) : fuente(c);
      if (ambiente) subirVolumen(); else audio.volume = VOL_NORMAL;
      audio.play().catch(() => {
        if (ambiente) aviso("Toca ♪ arriba para escuchar el ambiente del capítulo.", 4500);
        else if (!silencioso) aviso("Toca ▶ para empezar la música.");
      });
      pintarReproductor();
    };
    if (ambiente && !audio.paused) fundirYHacer(empezar); else { clearInterval(fundido); fundido = null; empezar(); }
  }
  // Sale del modo ambiente (al cerrar el lector o apagarlo): se apaga suave y se esconde
  function apagarAmbiente() {
    if (!modoAmbiente) return;
    fundirYHacer(() => {
      audio.pause(); audio.loop = false; modoAmbiente = false;
      cancionActual = null; audio.removeAttribute("src"); audio.load();
      pintarReproductor();
    });
  }
  /* Versión sin voz (solo ambiente): la voz se separó de cada canción con herramientas gratuitas */
  const fuente = (c) => (estado.ajustes.sinVoz && c.sinVoz ? c.sinVoz : c.archivo);
  function cambiarSinVoz(valor) {
    estado.ajustes.sinVoz = !!valor; guardarTodo();
    $$("[data-sin-voz]").forEach((x) => { x.checked = estado.ajustes.sinVoz; });
    if (!cancionActual || modoAmbiente) { pintarReproductor(); return; }
    const seguia = !audio.paused, t = audio.currentTime;
    audio.src = fuente(cancionActual);
    audio.addEventListener("loadedmetadata", () => { try { audio.currentTime = Math.min(t, audio.duration || t); } catch (e) {} }, { once: true });
    if (seguia) audio.play().catch(() => {});
    pintarReproductor();
  }
  document.addEventListener("change", (ev) => { if (ev.target.matches("[data-sin-voz]")) cambiarSinVoz(ev.target.checked); });
  const interruptorSinVoz = () => `<label class="interruptor"><span>Canciones sin voz (solo ambiente)</span><input type="checkbox" data-sin-voz ${estado.ajustes.sinVoz ? "checked" : ""}></label>`;

  function alternar() {
    if (!cancionActual) return;
    if (audio.paused) audio.play().catch(() => {}); else audio.pause();
  }
  function siguienteCancion() {
    const disponibles = MUSICA.filter((c) => c.archivo);
    if (!disponibles.length) return;
    const i = cancionActual ? disponibles.findIndex((c) => c.id === cancionActual.id) : -1;
    tocar(disponibles[(i + 1) % disponibles.length].id, { ambiente: modoAmbiente });
  }
  const mmss = (t) => { t = Math.max(0, Math.floor(t || 0)); return Math.floor(t / 60) + ":" + String(t % 60).padStart(2, "0"); };
  function pintarReproductor() {
    if (!cancionActual) { rep.hidden = true; return; }
    rep.hidden = false;
    $("#rep-titulo").textContent = cancionActual.titulo;
    $("#rep-sub").textContent = modoAmbiente
      ? "Ambiente del capítulo · sin voz" + (estado.ajustes.silencio ? " · silenciado" : "")
      : cancionActual.subtitulo + " · " + (estado.ajustes.sinVoz && cancionActual.sinVoz ? "sin voz" : (CFG.autor || ""));
    $("#rep-color").style.background = cancionActual.color;
    $("#rep-color").style.color = cancionActual.color;
    $("#rep-avance").style.background = cancionActual.color;
    $("#rep-play").textContent = audio.paused ? "▶" : "❚❚";
    $("#rep-play").setAttribute("aria-label", audio.paused ? "Reproducir" : "Pausar");
    $$(".cancion").forEach((el) => {
      const suya = el.dataset.id === cancionActual.id && !modoAmbiente;
      el.classList.toggle("sonando", suya && !audio.paused);
      const b = $(".play", el);
      if (b && b.dataset.archivo === "1") b.textContent = suya && !audio.paused ? "❚❚" : "▶";
    });
    const bm = $("#btn-musica");
    if (bm) bm.classList.toggle("encendido", modoAmbiente && !audio.paused && !estado.ajustes.silencio);
  }
  audio.addEventListener("play", pintarReproductor);
  audio.addEventListener("pause", pintarReproductor);
  audio.addEventListener("ended", siguienteCancion);

  /* Barra de la canción: se arrastra o se toca para ir a otra parte */
  const barraRep = $("#rep-barra");
  let arrastrando = false;
  function pintarTiempo(r) {
    const d = audio.duration;
    if (!d || !isFinite(d)) return;
    const rr = r == null ? audio.currentTime / d : r;
    $("#rep-avance").style.width = rr * 100 + "%";
    $("#rep-actual").textContent = mmss(rr * d);
    $("#rep-total").textContent = mmss(d);
    barraRep.setAttribute("aria-valuenow", Math.round(rr * 100));
    barraRep.setAttribute("aria-valuetext", `${mmss(rr * d)} de ${mmss(d)}`);
  }
  const fraccion = (ev) => { const r = barraRep.getBoundingClientRect(); return Math.min(1, Math.max(0, (ev.clientX - r.left) / r.width)); };
  barraRep.addEventListener("pointerdown", (ev) => {
    if (!audio.duration) return;
    arrastrando = true; barraRep.classList.add("arrastrando");
    barraRep.setPointerCapture(ev.pointerId);
    pintarTiempo(fraccion(ev));
  });
  barraRep.addEventListener("pointermove", (ev) => { if (arrastrando) pintarTiempo(fraccion(ev)); });
  const soltar = (ev) => {
    if (!arrastrando) return;
    arrastrando = false; barraRep.classList.remove("arrastrando");
    if (audio.duration) audio.currentTime = fraccion(ev) * audio.duration;
  };
  barraRep.addEventListener("pointerup", soltar);
  barraRep.addEventListener("pointercancel", () => { arrastrando = false; barraRep.classList.remove("arrastrando"); pintarTiempo(); });
  barraRep.addEventListener("keydown", (ev) => {
    if (!audio.duration) return;
    const paso = { ArrowRight: 5, ArrowLeft: -5, PageUp: 15, PageDown: -15 }[ev.key];
    if (paso) { ev.preventDefault(); audio.currentTime = Math.min(audio.duration, Math.max(0, audio.currentTime + paso)); pintarTiempo(); }
    if (ev.key === "Home") { ev.preventDefault(); audio.currentTime = 0; }
  });
  audio.addEventListener("timeupdate", () => { if (!arrastrando) pintarTiempo(); });
  audio.addEventListener("loadedmetadata", () => pintarTiempo());
  audio.addEventListener("emptied", () => { $("#rep-avance").style.width = "0"; $("#rep-actual").textContent = "0:00"; $("#rep-total").textContent = "0:00"; });
  audio.addEventListener("error", () => { if (cancionActual) aviso(`No se pudo cargar «${esc(cancionActual.titulo)}».`); });
  $("#rep-play").addEventListener("click", alternar);
  $("#rep-sig").addEventListener("click", siguienteCancion);
  $("#rep-cerrar").addEventListener("click", () => { clearInterval(fundido); fundido = null; audio.pause(); audio.loop = false; modoAmbiente = false; cancionActual = null; rep.hidden = true; pintarReproductor(); });

  /* ---------- Piezas comunes ---------- */
  function botonEnlace(texto, url, clase = "boton") {
    if (url) return `<a class="${clase}" href="${esc(url)}" target="_blank" rel="noopener">${esc(texto)}</a>`;
    return `<span class="${clase}" aria-disabled="true">${esc(texto)} · Próximamente</span>`;
  }
  const ICONOS = {
    tiktok: '<path d="M14 3h3a4 4 0 0 0 4 4v3a7 7 0 0 1-4-1.3V15a6 6 0 1 1-6-6h1v3.2A3 3 0 1 0 14 15z"/>',
    instagram: '<rect x="3" y="3" width="18" height="18" rx="5" fill="none" stroke="currentColor" stroke-width="2"/><circle cx="12" cy="12" r="4" fill="none" stroke="currentColor" stroke-width="2"/><circle cx="17.3" cy="6.7" r="1.2"/>',
    youtube: '<path d="M21.6 7.2a2.8 2.8 0 0 0-2-2C17.9 4.8 12 4.8 12 4.8s-5.9 0-7.6.4a2.8 2.8 0 0 0-2 2A29 29 0 0 0 2 12a29 29 0 0 0 .4 4.8 2.8 2.8 0 0 0 2 2c1.7.4 7.6.4 7.6.4s5.9 0 7.6-.4a2.8 2.8 0 0 0 2-2A29 29 0 0 0 22 12a29 29 0 0 0-.4-4.8zM10 15.2V8.8l5.2 3.2z"/>',
    discord: '<path d="M19 5.5A16 16 0 0 0 15 4.3l-.5 1a14.6 14.6 0 0 0-5 0l-.5-1A16 16 0 0 0 5 5.5C2.4 9.4 1.7 13.2 2 17a16 16 0 0 0 4.9 2.5l1-1.6a10 10 0 0 1-1.6-.8l.4-.3a11.5 11.5 0 0 0 10.6 0l.4.3a10 10 0 0 1-1.6.8l1 1.6A16 16 0 0 0 22 17c.4-4.4-.7-8.2-3-11.5zM9 14.7c-1 0-1.8-.9-1.8-2s.8-2 1.8-2 1.8.9 1.8 2-.8 2-1.8 2zm6 0c-1 0-1.8-.9-1.8-2s.8-2 1.8-2 1.8.9 1.8 2-.8 2-1.8 2z"/>'
  };
  const icono = (n) => ICONOS[n] ? `<svg class="ico" viewBox="0 0 24 24" aria-hidden="true" fill="currentColor">${ICONOS[n]}</svg>` : "";
  // soloActivas: muestra solo las redes que ya tienen enlace (para inicio y pie de página)
  function redesHTML(soloActivas = false) {
    const lista = (CFG.redes || []).filter((r) => !soloActivas || r.url);
    if (!lista.length) return "";
    return `<div class="redes">${lista.map((r) => {
      const t = `${icono(r.icono)}<span>${esc(r.nombre)}${r.usuario ? ` <small>${esc(r.usuario)}</small>` : ""}</span>`;
      return r.url
        ? `<a class="boton fantasma red red-${esc(r.icono)}" href="${esc(r.url)}" target="_blank" rel="noopener">${t}</a>`
        : `<span class="boton fantasma red" aria-disabled="true">${t}<small>· Próximamente</small></span>`;
    }).join("")}</div>`;
  }
  const donacionesActivas = () => (CFG.donaciones || []).filter((d) => d.url);
  const transferenciaActiva = () => !!(CFG.transferencia && String(CFG.transferencia.clabe || "").trim());
  const hayDonaciones = () => donacionesActivas().length > 0 || transferenciaActiva();
  function pie() {
    return `<footer class="pie">
      <div class="marca" style="align-items:center"><span class="marca-dia">DÍA CERO</span><span class="marca-sub"><b>CARNE</b> Y ACERO</span></div>
      ${redesHTML(true)}
      <p>© ${esc(CFG.anio)} ${esc(CFG.autor)}. Todos los derechos reservados. Obra de ficción.</p>
      <p><a href="#/creditos">Créditos</a> · <a href="#/apoyar">Apoya la historia</a> · <a href="#/archivo" class="enlace-archivo">${SELLO.abierto ? "Archivo 12:58" : "🔒 Archivo 12:58"}</a></p>
    </footer>`;
  }
  function tarjetaParte(p) {
    const actual = estado.ultima === p.id && !leido(p.id);
    const marca = leido(p.id) ? `<span class="estado">Leído</span>` : actual ? `<span class="estado actual">Leyendo</span>` : "";
    return `<a class="parte" href="#/leer/${esc(p.id)}">
      ${marca}
      <span class="num">${esc(nombreParte(p))}</span>
      <span class="nom">${esc(p.titulo)}</span>
      <span class="min">${p.minutos} min de lectura</span>
    </a>`;
  }
  function capitulosHTML() {
    const caps = HIST.capitulos.map((cap) => {
      const hechos = cap.partes.filter((p) => leido(p.id)).length;
      return `<div class="capitulo">
        <div class="capitulo-cabecera">
          <div>
            <span class="etiqueta">Capítulo ${esc(cap.numero)} · ${cap.estado === "completo" ? "Completo" : "En curso"}</span>
            <h3>${esc(cap.titulo)}</h3>
            <p>${esc(cap.sinopsis)}</p>
          </div>
          <span class="min" style="color:var(--suave);font-size:.85rem">${hechos} de ${cap.partes.length} leídas</span>
        </div>
        <div class="barra-capitulo"><span style="width:${(hechos / cap.partes.length) * 100}%"></span></div>
        <div class="partes">${cap.partes.map((p) => tarjetaParte(Object.assign({ capitulo: cap }, p))).join("")}</div>
      </div>`;
    }).join("");
    // Espacio para los capítulos que vienen
    const sig = HIST.capitulos.length + 1;
    return caps + `<div class="capitulo bloqueado">
      <div class="capitulo-cabecera"><div>
        <span class="etiqueta">Capítulo ${sig} · En escritura</span>
        <h3>Próximamente</h3>
        <p>El camión sigue en camino. Sigue las redes para enterarte cuando salga.</p>
      </div></div>
    </div>`;
  }

  /* ---------- Consola de BARK (inicio) ---------- */
  function consolaBark() {
    const ultima = estado.ultima && buscarParte(estado.ultima);
    const sig = ultima && estado.leidos.has(ultima.id) ? partes[indiceParte(ultima.id) + 1] : ultima;
    const lineas = [
      "11:07:02  Actualización interrumpida por el sistema.",
      "11:07:03  Agresiones reportadas: 19 colonias. Hospitales: sin respuesta.",
      "11:07:04  Transmisión del estadio: cortada."
    ];
    let accion;
    if (!ultima) {
      lineas.push("11:07:05  Usuario nuevo detectado. Recomendación: empezar por el prólogo.");
      accion = `<a class="boton primario" href="#/leer/${esc(partes[0] ? partes[0].id : "")}">Abrir el archivo</a>`;
    } else if (sig) {
      lineas.push(`11:07:05  Último registro del usuario: ${nombreParte(ultima)} «${ultima.titulo}».`);
      lineas.push(`11:07:06  Recomendación: continuar con ${nombreParte(sig)}. Ahora.`);
      accion = `<a class="boton primario" href="#/leer/${esc(sig.id)}">Continuar · ${esc(nombreParte(sig))}</a>`;
    } else {
      lineas.push("11:07:05  Archivo completo. Esperando el siguiente capítulo.");
      accion = `<a class="boton" href="#/taller">Ver el Taller 3D</a>`;
    }
    return `<div class="consola-bark">
      <div class="consola-cab"><span class="led"></span><span class="etiqueta">BARK 4.0 · en línea</span></div>
      <pre>${lineas.map(esc).join("\n")}</pre>
      <div class="consola-accion">${accion}</div>
    </div>`;
  }

  /* ---------- Taller 3D ---------- */
  const MODELOS = {};
  (window.DC_MODELOS3D || []).forEach((m) => {
    const p = PERS.find((x) => x.id === m.familia);
    MODELOS[m.id] = Object.assign({}, m, {
      texto: m.texto || (p ? p.descripcion : ""),
      ficha: (m.ficha || []).concat(p && p.edad && m.grupo !== "objetos" && !(m.ficha || []).some(([clave]) => clave === "Edad") ? [["Perfil", p.edad]] : [])
    });
  });
  const FAMILIAS = {};
  Object.values(MODELOS).forEach((m) => { (FAMILIAS[m.familia] = FAMILIAS[m.familia] || []).push(m.id); });
  function resolverModelo(id) {
    if (MODELOS[id]) return id;
    if (FAMILIAS[id]) return FAMILIAS[id][0];
    return "aranoide";
  }

  let verClasificado = {};
  let limpiarTaller = null;

  function vistaTaller(id) {
    ambiente("acero", "");
    id = resolverModelo(id);
    const m = MODELOS[id];
    const abierto = m.secreto ? SELLO.abierto : (desbloqueado(m.aparece) || verClasificado[id]);
    const parte = buscarParte(m.aparece);
    return `<section class="seccion entrada taller">
      <span class="etiqueta">Archivo BARK · Modelos 3D</span>
      <h1 class="seccion-titulo">Taller de BARK</h1>
      <p class="taller-intro">${Object.keys(MODELOS).length} modelos: personajes en cada momento de la historia, máquinas, objetos del juego y piezas de la universidad.</p>
      ${[["maquinas", "Máquinas"], ["humanos", "Humanos"], ["infectados", "Infectados"], ["antes", "Antes de la infección"], ["objetos", "Objetos"], ["mapa", "Mapa"]].map(([gr, titulo]) => `
      <div class="filtros taller-grupo"><span class="etiqueta">${titulo}</span>
        ${Object.entries(FAMILIAS).filter(([, ids]) => MODELOS[ids[0]].grupo === gr).map(([fam, ids]) => {
          const v = MODELOS[ids[0]], act = m.familia === fam, abiertoF = ids.some((i) => desbloqueado(MODELOS[i].aparece));
          return `<a class="chip ${act ? "activo" : ""} ${abiertoF ? "" : "cerrado"}" href="#/taller/${ids[0]}">${abiertoF ? "" : "🔒 "}${esc(v.nombre)}${ids.length > 1 ? ` <small>×${ids.length}</small>` : ""}</a>`;
        }).join("")}
      </div>`).join("")}
      ${FAMILIAS[m.familia].length > 1 ? `<div class="filtros taller-grupo taller-versiones"><span class="etiqueta">Versiones</span>
        ${FAMILIAS[m.familia].map((i) => { const v = MODELOS[i], ok = desbloqueado(v.aparece); return `<a class="chip ${i === id ? "activo" : ""} ${ok ? "" : "cerrado"}" href="#/taller/${i}">${ok ? "" : "🔒 "}${esc(v.version)}</a>`; }).join("")}
      </div>` : ""}
      ${abierto ? `
      <div class="visor3d" id="visor3d">
        <canvas aria-label="Modelo 3D de ${esc(m.nombre)}"></canvas>
        <div class="visor-carga"><span class="led"></span> BARK está cargando el modelo… <b id="visor-pct"></b></div>
        <div class="visor-error"><div>No pude abrir el modelo. Revisa tu conexión.<br><button class="boton" id="visor-reintentar" style="margin-top:.8rem">Reintentar</button></div></div>
        <span class="visor-ayuda">Arrastra para girar · pellizca para acercar</span>
        <button class="icono-btn visor-completo" id="visor-completo" aria-label="Pantalla completa">⤢</button>
      </div>
      <div class="visor-anims" id="visor-anims"></div>
      <div class="taller-info">
        ${m.grupo === "antes" ? `<div class="creemos"><span class="etiqueta">Así creemos que era</span><p>${esc(m.texto)}</p><small>Reconstrucción de BARK: el libro no lo cuenta. <a href="#/transformaciones/${esc(m.infectado)}">Ver cómo se transforma →</a></small></div>` : `<p>${esc(m.texto)}</p>${MODELOS[m.infectado] && desbloqueado(MODELOS[m.infectado].aparece) ? `<p><a href="#/transformaciones/${esc(m.infectado)}">Ver cómo se infecta →</a></p>` : ""}`}
        <dl>${m.version ? `<dt>Versión</dt><dd>${esc(m.version)}</dd>` : ""}${m.ficha.filter(([a]) => !(a === "Momento" && m.version)).map(([a, b]) => `<dt>${esc(a)}</dt><dd>${esc(b)}</dd>`).join("")}</dl>
        ${m.grupo === "infectados" || m.grupo === "humanos" ? `<div id="como-ataca" hidden></div>` : ""}
      </div>` : `
      ${m.secreto ? `<div class="visor3d clasificado sellado">
        <div class="candado"><div><span>🔒</span>Archivo sellado.<br>Esta versión solo se ve con la llave del <b>Archivo 12:58</b>.
        <br><a class="boton primario" href="#/archivo" style="margin-top:1rem">Buscar la llave</a></div></div>
      </div>` : `<div class="visor3d clasificado">
        <div class="candado"><div><span>🔒</span>Expediente clasificado.<br>Se desbloquea al leer <b>${esc(parte ? nombreParte(parte) + " " + parte.titulo : m.aparece)}</b>.
        <br><button class="boton" data-clasificado="${esc(id)}" style="margin-top:1rem">Verlo de todos modos (spoiler)</button></div></div>
      </div>`}`}
    </section>${pie()}`;
  }

  let visorTaller = null;           // el visor 3D se crea una vez y se reutiliza al cambiar de modelo
  function montarTaller(id) {
    id = resolverModelo(id);
    const m = MODELOS[id];
    const cont = $("#visor3d");
    if (!cont) return;
    const pedido = (montarTaller.n = (montarTaller.n || 0) + 1);
    comoAtaca(id);
    const re = $("#visor-reintentar");
    if (re) re.onclick = () => { cont.classList.remove("error"); montarTaller(id); };
    // imagen fija y descarga del modelo desde ya, sin esperar al código 3D
    if (!m.secreto) import("./rutas3d.js").then((r) => { if (pedido !== montarTaller.n) return; r.ponerVista(cont, m.archivo); r.precargar(m.archivo); }).catch(() => {});
    Promise.all([import("./dist/taller3d.js"), m.secreto ? urlSellada(id) : m.archivo]).then(([mod, archivo]) => {
      if (!document.body.contains(cont) || pedido !== montarTaller.n) return;
      // al abrir un modelo empieza quieto (reposo o motor apagado); desde ahí se eligen sus animaciones
      const inicial = m.nombres && m.nombres.reposo ? "reposo" : m.nombres && m.nombres.motor_apagado ? "motor_apagado" : m.inicial;
      const op = {
        archivo, inicial, velocidades: m.velocidades, zoom: m.zoom, ocultar: m.ocultar, alto: m.alto,
        avance: m.avance || (m.grupo === "maquinas" ? "x" : "z"), escenario: m.grupo === "mapa",
        persona: ["humanos", "infectados", "antes"].includes(m.grupo) && !m.alto && m.id !== "gancho",      // Tomás anda en cuatro patas: de lado se entiende mejor
        progreso: (f) => { const el = $("#visor-pct"); if (el) el.textContent = Math.round(f * 100) + " %"; },
        listo: (anims) => {
          const caja = $("#visor-anims");
          if (!caja) return;
          // los botones salen en el orden en que están escritos los nombres
          const orden = Object.keys(m.nombres), lugar = (a) => (orden.includes(a) ? orden.indexOf(a) : 99);
          anims = anims.slice().sort((a, b) => lugar(a) - lugar(b));
          caja.innerHTML = anims.map((a) => `<button class="chip ${a === inicial ? "activo" : ""}" data-anim="${esc(a)}">${esc(m.nombres[a] || a)}</button>`).join("");
          // en los escenarios con «gente» se pueden poner infectados adentro (solo los que ya se leyeron, o todos si se pidió ver el spoiler)
          if (pedidoPractica && (m.dentro || []).length) { const p = pedidoPractica; pedidoPractica = null; practicar(id, m.dentro[0], p); }
          const quienes = (m.gente || []).filter(([q]) => MODELOS[q] && (verClasificado[id] || desbloqueado(MODELOS[q].aparece)));
          if (quienes.length) caja.insertAdjacentHTML("beforeend", `<button class="chip" data-gente>Poner infectados</button>`);
          // y en casi todos se puede entrar: la cámara se para adentro, cambia de punto y se puede ir la luz
          const puntos = m.dentro || [], pista = $(".visor-ayuda", cont) || {}, pistaDeAfuera = pista.textContent;
          let punto = -1;
          if (puntos.length) caja.insertAdjacentHTML("afterbegin", `<button class="chip entrar" data-entrar>Entrar</button>${m.practica === false ? "" : '<button class="chip entrar" data-practicar>Practicar</button>'}<button class="chip" data-punto hidden>Otro lugar</button><button class="chip" data-luz hidden>Apagar la luz</button>`);
          caja.onclick = (ev) => {
            const e = ev.target.closest("[data-entrar], [data-punto], [data-luz]");
            if (e && visorTaller) {
              const luz = $("[data-luz]", caja), otro = $("[data-punto]", caja), puerta = $("[data-entrar]", caja);
              if (e === luz) {
                const oscuro = luz.classList.toggle("activo");
                luz.textContent = oscuro ? "Prender la luz" : "Apagar la luz";
                visorTaller.apagar(oscuro);
                return;
              }
              punto = e === otro ? (punto + 1) % puntos.length : punto < 0 ? 0 : -1;
              const adentro = punto >= 0;
              if (adentro) visorTaller.entrar(puntos[punto]); else visorTaller.salir();
              puerta.textContent = adentro ? "Salir" : "Entrar";
              puerta.classList.toggle("activo", adentro);
              luz.hidden = !adentro; otro.hidden = !adentro || puntos.length < 2;
              if (!adentro) { luz.classList.remove("activo"); luz.textContent = "Apagar la luz"; }
              pista.textContent = adentro ? "Arrastra para voltear · toca el piso para caminar" : pistaDeAfuera;
              return;
            }
            if (ev.target.closest("[data-practicar]") && visorTaller) {
              if (punto >= 0) $("[data-entrar]", caja).click();
              const g = $("[data-gente]", caja); if (g) { g.classList.remove("activo"); g.textContent = "Poner infectados"; }
              practicar(id, puntos[0]);
              return;
            }
            const g = ev.target.closest("[data-gente]");
            if (g && visorTaller) {
              const poner = !g.classList.contains("activo");
              g.classList.toggle("activo", poner);
              g.textContent = poner ? "Llegando…" : "Poner infectados";
              visorTaller.poblar(poner ? quienes.map(([q, anim, x, y, z, gira, sombra]) => ({ archivo: MODELOS[q].archivo, anim, en: [x, y, z], gira, sombra: sombra !== 0, rapidez: (MODELOS[q].velocidades || {}).caminar })) : [])
                .then(() => { if (g.classList.contains("activo")) g.textContent = "Quitar infectados"; })
                .catch(() => { g.classList.remove("activo"); g.textContent = "Poner infectados"; });
              return;
            }
            const b = ev.target.closest("[data-anim]");
            if (!b) return;
            visorTaller && visorTaller.animar(b.dataset.anim);
            $$("[data-anim]", caja).forEach((x) => x.classList.toggle("activo", x === b));
          };
        }
      };
      if (visorTaller && visorTaller.cont === cont) visorTaller.cargar(op);
      else { visorTaller = mod.montar(cont, op); visorTaller.cont = cont; }
      $("#visor-completo").onclick = () => {
        if (document.fullscreenElement) document.exitFullscreen();
        else if (cont.requestFullscreen) cont.requestFullscreen().catch(() => {});
      };
      limpiarTaller = () => { if (visorTaller) visorTaller.limpiar(); visorTaller = null; };
    }).catch(() => cont.classList.add("error"));
  }

  /* Cómo ataca cada quien en el juego: Z, X y C con sus números, y dónde practicarlo. Todo sale de juego/reglas.json */
  const DONDE = { comun: "vestibulo", corredor: "gimnasio", bata: "laboratorio", guardia: "vestibulo", gancho: "pasillo_labs", caminante: "cafeteria", crisol: "talleres", eco: "biblioteca", alfa: "fuente_asta" };
  let reglas = null, pedidoPractica = null;
  function comoAtaca(id) {
    const caja = $("#como-ataca"), m = MODELOS[id];
    if (!caja) return;
    (reglas || (reglas = fetch("juego/reglas.json").then((r) => r.json()))).then((R) => {
      const inf = m.grupo === "infectados", T = inf ? R.infectados : R.humanos, k = Object.keys(T).find((i) => T[i].modelo && (T[i].modelo === id || (!inf && MODELOS[T[i].modelo] && MODELOS[T[i].modelo].familia === m.familia)));
      if (!k || !document.body.contains(caja)) return;
      const q = T[k];
      caja.innerHTML = `<h2>${inf ? "Cómo ataca" : "En el juego"}</h2>
        <p class="ataca-datos"><b>${q.vida}</b> de vida${inf ? "" : ` · ${esc(q.titulo)}`}${q.pasiva ? `. ${esc(q.pasiva[0].toUpperCase() + q.pasiva.slice(1))}` : ""}.</p>
        <ul class="ataca">${["z", "x", "c"].map((l) => { const h = R.habilidades[q[l]]; return `<li><kbd>${l.toUpperCase()}</kbd><div><b>${esc(h.nombre)}</b> <small>cada ${h.enfria} s</small><span>${esc(h.que_hace)}</span>${h.contra ? `<em>Cómo se contesta: ${esc(h.contra)}</em>` : ""}</div></li>`; }).join("")}</ul>
        <button type="button" class="boton primario">Practicar ${inf ? "contra" : "con"} ${esc(q.nombre.replace(/^El /, "el "))}</button>`;
      caja.hidden = false;
      caja.querySelector("button").onclick = () => {
        const l = inf ? DONDE[k] : "vestibulo";
        pedidoPractica = inf ? { bando: "humano", contra: [k] } : { bando: "humano", yo: k };
        if (!desbloqueado(m.aparece)) practicar.todos = true;           // ya pidió verlo aunque fuera spoiler
        verClasificado[l] = true;
        location.hash = "#/taller/" + l;
      };
    }).catch(() => { reglas = null; });
  }

  /* Practicar: el juego dentro del escenario (js/juego/). Solo salen los personajes que ya se leyeron, o todos si se pide ver el spoiler */
  function practicar(id, punto, pedido) {
    const m = MODELOS[id];
    visorTaller.practicar({
      punto, pedido, lugar: id, nombreLugar: m.nombre, modelos: MODELOS,
      abiertos: (i) => MODELOS[i] && (practicar.todos || desbloqueado(MODELOS[i].aparece)),
      verTodos: () => { practicar.todos = true; }
    });
  }

  /* Cambiar de modelo dentro del Taller sin recargar la página: se cambia el contenido alrededor del visor,
     el visor (y su lienzo 3D) se queda donde está y la página no regresa hasta arriba. */
  function cambiarModeloTaller(arg) {
    const viejo = $("#visor3d");
    const tmp = document.createElement("div");
    tmp.innerHTML = vistaTaller(arg);
    const nuevo = tmp.querySelector("#visor3d");
    const y = scrollY;
    if (viejo && nuevo && visorTaller && visorTaller.cont === viejo) {
      viejo.className = nuevo.className;
      viejo.querySelector("canvas").setAttribute("aria-label", nuevo.querySelector("canvas").getAttribute("aria-label"));
      nuevo.replaceWith(viejo);
      app.replaceChildren(...tmp.childNodes);
      scrollTo({ top: y, behavior: "instant" });
      montarTaller(arg);
      return true;
    }
    if (limpiarTaller) { limpiarTaller(); limpiarTaller = null; }
    app.replaceChildren(...tmp.childNodes);
    scrollTo({ top: y, behavior: "instant" });
    montarTaller(arg);
    return true;
  }

  /* ---------- Transformaciones ---------- */
  // pares persona → infectado: cada versión humana apunta a su infectado (los del grupo «antes» son reconstrucción; Saúl, Camila y Ortega sí salen en el libro)
  const ORDEN_IDS = Object.keys(MODELOS);
  const PARES = Object.values(MODELOS).filter((m) => MODELOS[m.infectado])
    .sort((a, b) => ORDEN_IDS.indexOf(a.infectado) - ORDEN_IDS.indexOf(b.infectado));
  let limpiarTransf = null, visorTransf = null;

  function vistaTransformaciones(id) {
    ambiente("acero", "");
    const par = PARES.find((p) => p.infectado === id || p.id === id) || PARES[0];
    if (!par) return `<section class="seccion entrada"><h1 class="seccion-titulo">Transformaciones</h1><p>Todavía no hay ninguna.</p></section>${pie()}`;
    const inf = MODELOS[par.infectado];
    const abierto = desbloqueado(inf.aparece) || verClasificado["t_" + par.id];
    const parte = buscarParte(inf.aparece);
    return `<section class="seccion entrada taller transformaciones">
      <span class="etiqueta">Archivo BARK · Contagio</span>
      <h1 class="seccion-titulo">Transformaciones</h1>
      <p class="taller-intro">Cómo creemos que era cada infectado y lo que le pasó: la mordida, la fiebre, las convulsiones y el momento en que se levanta.</p>
      <div class="filtros taller-grupo"><span class="etiqueta">Infectados</span>
        ${PARES.map((p) => { const i = MODELOS[p.infectado], ok = desbloqueado(i.aparece); return `<a class="chip ${p === par ? "activo" : ""} ${ok ? "" : "cerrado"}" href="#/transformaciones/${esc(i.id)}">${ok ? "" : "🔒 "}${esc(i.nombre)}</a>`; }).join("")}
      </div>
      ${abierto ? `
      <div class="visor3d visor-transf" id="visor-transf">
        <canvas aria-label="Transformación de ${esc(par.nombre)} en ${esc(inf.nombre)}"></canvas>
        <div class="visor-carga"><span class="led"></span> BARK está cargando los dos modelos… <b id="transf-pct"></b></div>
        <div class="visor-error"><div>No pude abrir los modelos. Revisa tu conexión.<br><button class="boton" id="transf-reintentar" style="margin-top:.8rem">Reintentar</button></div></div>
        <div class="transf-fase"><span class="led"></span><b id="transf-fase">${esc(par.fases ? par.fases.contagio[0][1] : "Sano")}</b></div>
        <span class="visor-ayuda">Arrastra para girar · pellizca para acercar</span>
      </div>
      <div class="visor-anims"><button class="chip" id="transf-repetir">↻ Repetir la transformación</button>
        <a class="chip" href="#/taller/${esc(par.id)}">Ver a la persona en el Taller</a><a class="chip" href="#/taller/${esc(inf.id)}">Ver al infectado en el Taller</a></div>
      <div class="transf-fichas">
        <div class="creemos"><span class="etiqueta">${par.grupo === "antes" ? "Antes · Así creemos que era" : "Antes · " + esc(par.version || "")}</span><h3>${esc(par.nombre)}</h3><p>${esc(par.contagio || par.texto)}</p>${par.grupo === "antes" ? "<small>Reconstrucción de BARK: el libro no lo cuenta.</small>" : ""}</div>
        <div><span class="etiqueta">Después · ${esc(inf.version || "Infectado")}</span><h3>${esc(inf.nombre)}</h3><p>${esc(inf.texto)}</p></div>
      </div>` : `
      <div class="visor3d clasificado">
        <div class="candado"><div><span>🔒</span>Expediente clasificado.<br>Se desbloquea al leer <b>${esc(parte ? nombreParte(parte) + " " + parte.titulo : inf.aparece)}</b>.
        <br><button class="boton" data-transf-spoiler="${esc(par.id)}" style="margin-top:1rem">Verlo de todos modos (spoiler)</button></div></div>
      </div>`}
    </section>${pie()}`;
  }

  function montarTransformaciones(id) {
    const cont = $("#visor-transf");
    if (!cont) return;
    const par = PARES.find((p) => p.infectado === id || p.id === id) || PARES[0];
    const inf = MODELOS[par.infectado];
    const re = $("#transf-reintentar");
    if (re) re.onclick = () => { cont.classList.remove("error"); visorTransf && visorTransf.cargar(op); };
    const op = {
      humano: par.archivo, infectado: inf.archivo, piel: `modelos/contagio/${inf.id}.webp`, fases: par.fases,
      progreso: (f) => { const el = $("#transf-pct"); if (el) el.textContent = Math.round(f * 100) + " %"; },
      fase: (txt, grave) => { const el = $("#transf-fase"); if (el) { el.textContent = txt; el.parentNode.classList.toggle("roja", grave); } }
    };
    import("./rutas3d.js").then((r) => { r.ponerVista(cont, op.humano); r.precargar(op.humano); r.precargar(op.infectado); }).catch(() => {});
    import("./dist/transformacion3d.js").then((mod) => {
      if (!document.body.contains(cont)) return;
      visorTransf = mod.montar(cont, op);
      $("#transf-repetir").onclick = () => visorTransf && visorTransf.repetir();
      limpiarTransf = () => { if (visorTransf) visorTransf.limpiar(); visorTransf = null; };
    }).catch(() => cont.classList.add("error"));
  }

  /* ---------- Vistas ---------- */
  function vistaInicio() {
    ambiente("inicio", "img/portada.jpg");
    const ultima = estado.ultima && buscarParte(estado.ultima);
    const primera = partes[0];
    const boton = ultima && !(leido(ultima.id) && indiceParte(ultima.id) === partes.length - 1)
      ? `<a class="boton primario" href="#/leer/${esc(ultima.id)}">Continuar · ${esc(nombreParte(ultima))} ${esc(ultima.titulo)}</a>
         <a class="boton fantasma" href="#/capitulos">Ver capítulos</a>`
      : `<a class="boton primario" href="#/leer/${esc(primera ? primera.id : "")}">Empezar a leer</a>
         <a class="boton fantasma" href="#/capitulos">Ver capítulos</a>`;
    const muestra = ["josh", "bark", "ivan", "elena"].map((x) => PERS.find((p) => p.id === x)).filter(Boolean);
    return `
    <section class="portada entrada">
      <div class="portada-texto">
        <span class="lema">ARCHIVO BARK · ${esc(CFG.lema || "")}</span>
        <h1 class="titulo-grande"><span class="l1">DÍA CERO</span><span class="l2"><b>CARNE</b> Y ACERO</span></h1>
        <p class="gancho">Era sábado. En sábado nunca pasa nada.</p>
        <p class="desc">Josh tenía un curso de Ecuaciones Diferenciales, una ballesta que nunca había disparado y una IA llamada BARK actualizándose en su casa. A las 11:07, BARK interrumpió la actualización.</p>
        <div class="acciones">${boton}</div>
        <div class="datos-libro">
          <span><strong>${HIST.capitulos.length}</strong>capítulo publicado</span>
          <span><strong>${partes.length}</strong>partes</span>
          <span><strong>~${Math.round(totalMinutos / 60 * 10) / 10} h</strong>de lectura</span>
          <span><strong>Gratis</strong>en esta página</span>
        </div>
      </div>
      <div class="portada-imagen"><img src="img/portada.jpg" alt="Portada de Día Cero: Carne y Acero: un robot de tentáculos de acero junto a un camión blindado frente a una universidad en llamas." width="768" height="1152"></div>
    </section>

    <nav class="accesos entrada" aria-label="Qué hay en la página">
      <a class="acceso" href="${ultima ? `#/leer/${esc(ultima.id)}` : "#/capitulos"}" style="--c:var(--carne)"><svg class="mi" viewBox="0 0 24 24" aria-hidden="true"><path d="M4 5a2 2 0 0 1 2-2h13v16H6a2 2 0 0 0-2 2V5z"/><path d="M4 19a2 2 0 0 1 2-2h13"/></svg><b>Leer</b><small>${ultima ? `Sigue en ${esc(nombreParte(ultima))}` : "Empieza por el prólogo"}</small></a>
      <a class="acceso" href="#/musica" style="--c:var(--bark)"><svg class="mi" viewBox="0 0 24 24" aria-hidden="true"><path d="M9 18V5l11-2v13"/><circle cx="6" cy="18" r="3"/><circle cx="17" cy="16" r="3"/></svg><b>Música</b><small>Las canciones de cada personaje</small></a>
      <a class="acceso" href="#/personajes" style="--c:#f5a623"><svg class="mi" viewBox="0 0 24 24" aria-hidden="true"><circle cx="9" cy="8" r="3.5"/><path d="M2.5 20c.8-3.5 3.4-5.5 6.5-5.5s5.7 2 6.5 5.5"/><circle cx="17.5" cy="9" r="2.5"/><path d="M16.5 14.6c2.6.2 4.4 2 5 5.4"/></svg><b>Personajes</b><small>Se desbloquean al leer</small></a>
      <a class="acceso" href="#/taller" style="--c:var(--ok)"><svg class="mi" viewBox="0 0 24 24" aria-hidden="true"><path d="M12 2l9 5v10l-9 5-9-5V7z"/><path d="M3 7l9 5 9-5M12 12v10"/></svg><b>Taller 3D</b><small>Modelos para girar y ver</small></a>
    </nav>

    <section class="seccion">
      ${consolaBark()}
    </section>

    ${redesHTML(true) ? `<section class="seccion seccion-redes">
      <span class="etiqueta">Transmisión abierta</span>
      <h2 class="seccion-titulo">Síguela en redes</h2>
      <p class="seccion-intro">Los capítulos narrados salen en video, con la voz de Josh, la de BARK y las canciones de cada personaje.</p>
      <div class="rejilla">${(CFG.redes || []).filter((r) => r.url).map((r) => `<a class="tarjeta tarjeta-red red-${esc(r.icono)}" href="${esc(r.url)}" target="_blank" rel="noopener">
        ${icono(r.icono)}<div><h3>${esc(r.nombre)}</h3><span class="usuario">${esc(r.usuario || "")}</span><p>${esc(r.nota || "")}</p></div></a>`).join("")}</div>
    </section>` : ""}

    <section class="seccion" id="leer">
      <span class="etiqueta">Archivo BARK · Registros</span>
      <h2 class="seccion-titulo">La historia</h2>
      <p class="seccion-intro">Se publica por capítulos y aquí la lees completa y gratis. Tu avance se guarda en este navegador.</p>
      ${capitulosHTML()}
    </section>

    <section class="seccion">
      <h2 class="seccion-titulo">Personajes</h2>
      <p class="seccion-intro">Las tarjetas se desbloquean conforme avanzas en la lectura.</p>
      <div class="personajes">${muestra.map(fichaPersonaje).join("")}</div>
      <p style="margin-top:1.2rem"><a class="boton" href="#/personajes">Ver todos los personajes</a></p>
    </section>

    <section class="seccion">
      <h2 class="seccion-titulo">Banda sonora</h2>
      <p class="seccion-intro">Cada personaje tiene su canción. Ponla mientras lees.</p>
      <div class="lista-canciones">${MUSICA.slice(0, 3).map(filaCancion).join("")}</div>
      <p style="margin-top:1.2rem"><a class="boton" href="#/musica">Escuchar todo</a></p>
    </section>

    <section class="seccion">
      <h2 class="seccion-titulo">Lo que viene</h2>
      <div class="rejilla">
        <div class="tarjeta"><span class="pronto">EN ESCRITURA</span><h3>Capítulo 2</h3><p>Lo que pasó en el camión, lo que vio Zet y lo que BARK todavía no decide.</p></div>
        <div class="tarjeta"><span class="pronto">YA DISPONIBLE</span><h3>Personajes en 3D</h3><p>Modelos de Josh, Vale, el Arañoide y los infectados para ver desde cualquier ángulo, en el Taller de BARK.</p><a class="boton" href="#/taller">Entrar al Taller</a></div>
        <div class="tarjeta"><span class="pronto">EN DESARROLLO</span><h3>El videojuego</h3><p>Humanos contra infectados en Roblox, con el Arañoide, las jeringas y el camión.</p>${CFG.enlaces && CFG.enlaces.roblox ? botonEnlace("Jugar", CFG.enlaces.roblox) : ""}</div>
        <div class="tarjeta"><span class="pronto">PRÓXIMAMENTE</span><h3>Comunidad</h3><p>Un Discord para teorías, adelantos y votar qué pasa después.</p></div>
      </div>
    </section>

    <section class="seccion">
      <div class="tarjeta" style="display:flex;flex-wrap:wrap;gap:1rem;align-items:center;justify-content:space-between">
        <div><h3 style="font-family:var(--f-titulo);font-weight:400;font-size:1.8rem;margin:0">¿Te gustó?</h3>
        <p style="margin:.3rem 0 0">La historia es gratis. Si quieres que salga más rápido, puedes apoyarla.</p></div>
        ${hayDonaciones() ? `<a class="boton primario" href="#/apoyar">Apoyar la historia</a>` : `<button class="boton primario" data-compartir>Compartir la historia</button>`}
      </div>
    </section>
    ${pie()}`;
  }

  function vistaCapitulos() {
    ambiente("inicio", "img/portada.jpg");
    return `<section class="seccion entrada">
      <h1 class="seccion-titulo">Capítulos</h1>
      <p class="seccion-intro">${partes.length} partes publicadas · unos ${totalMinutos} minutos de lectura.</p>
      ${capitulosHTML()}
    </section>${pie()}`;
  }

  const GRUPOS_PJ = { grupo: "El grupo", secundario: "Secundario", lista: "La lista", maquina: "Máquina", infectado: "Infectado" };
  const artePersonaje = (p) => p.imagen ? `<img src="${esc(p.imagen)}" alt="${esc(nombrePj(p))}" loading="lazy">` : `<span class="inicial">${esc(p.cuantos || nombrePj(p).replace(/^(El|La|Los) /, "").charAt(0).toUpperCase())}</span>`;
  // el enlace al modelo 3D solo sale si ese modelo ya se puede ver
  function modeloPj(p) {
    if (!p.modelo3d) return "";
    const m = MODELOS[resolverModelo(p.modelo3d.split("/").pop())];
    return m && desbloqueado(m.aparece) ? p.modelo3d : "";
  }
  function fichaPersonaje(p) {
    const abierto = desbloqueado(p.aparece);
    const parte = buscarParte(p.aparece);
    if (!abierto) return `<article class="ficha bloqueada" style="--c:${esc(p.color)}">
      <div class="ficha-arte"><div class="candado"><div><span>🔒</span>Se desbloquea al leer<br><b>${esc(parte ? nombreParte(parte) + " " + parte.titulo : p.aparece)}</b></div></div></div>
      <div class="ficha-cuerpo"><span class="rol">Expediente cerrado</span></div>
    </article>`;
    const m3d = modeloPj(p);
    return `<article class="ficha" style="--c:${esc(p.color)}">
      <a class="ficha-arte" href="#/personajes/${esc(p.id)}" aria-label="Abrir el expediente de ${esc(nombrePj(p))}">
        ${artePersonaje(p)}
        <span class="grupo">${esc(GRUPOS_PJ[p.grupo] || p.grupo)}</span>
      </a>
      <div class="ficha-cuerpo">
        <h3>${esc(nombrePj(p))}</h3>
        <span class="edad">${esc(p.edad)}</span>
        <p class="vineta">«${esc(p.rol)}»</p>
        <p>${esc(p.descripcion)}</p>
        <div class="ficha-pie"><a class="boton fantasma" href="#/personajes/${esc(p.id)}">Abrir expediente</a>${m3d ? `<a class="chip" href="${esc(m3d)}">Ver en 3D</a>` : ""}</div>
      </div>
    </article>`;
  }

  let filtroPersonajes = "todos";
  function vistaPersonajes() {
    ambiente("inicio", "");
    const filtros = [["todos", "Todos"], ["grupo", "El grupo"], ["secundario", "Secundarios"], ["lista", "La lista de Elena"], ["infectado", "Infectados"], ["maquina", "Máquinas"]];
    const lista = PERS.filter((p) => filtroPersonajes === "todos" || p.grupo === filtroPersonajes);
    const abiertos = PERS.filter((p) => desbloqueado(p.aparece)).length;
    return `<section class="seccion entrada">
      <span class="etiqueta">Archivo BARK · Expedientes</span>
      <h1 class="seccion-titulo">Personajes</h1>
      <p class="seccion-intro">Llevas ${abiertos} de ${PERS.length} expedientes. Cada uno se abre al llegar a la parte donde aparece, y se le agregan hojas conforme avanzas.</p>
      <div class="filtros">
        ${filtros.map(([id, t]) => `<button class="chip ${filtroPersonajes === id ? "activo" : ""}" data-filtro="${id}">${t}</button>`).join("")}
        <label class="interruptor"><span>Mostrar todo (spoilers)</span><input type="checkbox" id="spoilers" ${estado.ajustes.spoilers ? "checked" : ""}></label>
      </div>
      <div class="personajes">${lista.map(fichaPersonaje).join("")}</div>
    </section>${pie()}`;
  }

  /* Expediente completo: #/personajes/<id>. Los textos están en datos/expedientes.js */
  const parrafos = (lista) => (lista || []).map((t) => `<p>${esc(t)}</p>`).join("");
  function datosExpediente(x, hojas) {
    const datos = new Map(x.datos || []);
    hojas.forEach((h) => (h.datos || []).forEach(([k, v]) => datos.set(k, v)));
    return datos.size ? `<dl class="exp-datos">${[...datos].map(([k, v]) => `<div><dt>${esc(k)}</dt><dd>${esc(v)}</dd></div>`).join("")}</dl>` : "";
  }
  function hojasExpediente(x) {
    const abiertas = (x.hojas || []).filter((h) => hojaAbierta(h.desde));
    return { abiertas, sig: (x.hojas || []).find((h) => !hojaAbierta(h.desde)) };
  }
  const cualParte = (id) => { const q = buscarParte(id); return q ? nombreParte(q) + " " + q.titulo : id; };
  function vistaExpediente(id) {
    const p = PERS.find((q) => q.id === id), x = EXPED[id];
    if (!p || !x) { location.hash = "#/personajes"; return ""; }
    ambiente("inicio", "");
    const volver = `<a class="boton fantasma exp-volver" href="#/personajes">← Todos los expedientes</a>`;
    if (!desbloqueado(p.aparece)) return `<section class="seccion entrada expediente">${volver}
      <div class="visor3d clasificado"><div class="candado"><div><span>🔒</span>Expediente cerrado.<br>Se abre al leer <b>${esc(cualParte(p.aparece))}</b>.
      <br><a class="boton primario" href="#/leer/${esc(p.aparece)}" style="margin-top:1rem">Ir a esa parte</a></div></div></div></section>${pie()}`;
    const completo = !p.oculto || hojaAbierta(p.hasta);
    const { abiertas, sig } = hojasExpediente(x);
    const ultima = abiertas[abiertas.length - 1];
    const varios = (x.varios || []).map((v) => ({ v, h: hojasExpediente(v).abiertas })).filter((y) => y.h.length);
    const lista = PERS.filter((q) => desbloqueado(q.aparece)), i = lista.indexOf(p);
    const ant = lista[i - 1], sigu = lista[i + 1], m3d = modeloPj(p);
    const relacionados = (x.ver || []).filter(([q, desde]) => { const r = PERS.find((z) => z.id === q); return r && desbloqueado(r.aparece) && hojaAbierta(desde); })
      .map(([q]) => PERS.find((z) => z.id === q));
    return `<section class="seccion entrada expediente" style="--c:${esc(p.color)}">
      ${volver}
      <header class="exp-cab">
        <div class="exp-foto">${artePersonaje(p)}</div>
        <div class="exp-titulo">
          <span class="etiqueta">Expediente ${String(PERS.indexOf(p) + 1).padStart(2, "0")} · ${esc(GRUPOS_PJ[p.grupo] || p.grupo)}</span>
          <h1 class="seccion-titulo">${esc(nombrePj(p))}</h1>
          <p class="vineta">«${esc(p.rol)}»</p>
          <dl class="exp-linea">
            ${completo ? `<div><dt>Nombre completo</dt><dd>${esc(x.nombre)}</dd></div><div><dt>Ocupación</dt><dd>${esc(x.ocupacion)}</dd></div>` : `<div><dt>Nombre completo</dt><dd>Sin dato todavía</dd></div>`}
            ${completo && ultima ? `<div class="exp-estado"><dt>Estado actual</dt><dd>${esc(ultima.estado)}</dd></div>` : ""}
          </dl>
          ${m3d ? `<a class="chip" href="${esc(m3d)}">Ver en 3D</a>` : ""}
        </div>
      </header>
      ${completo ? `
      <div class="exp-hoja"><h2>${esc(x.titulo || (p.grupo === "infectado" || (p.grupo === "lista" && !sig) ? "Quién era" : "Quién es"))}</h2>${parrafos(x.quien)}</div>
      ${datosExpediente(x, abiertas) ? `<div class="exp-hoja"><h2>${p.grupo === "maquina" ? "Datos técnicos" : "Datos clínicos"}</h2>${datosExpediente(x, abiertas)}</div>` : ""}
      ${abiertas.length ? `<div class="exp-hoja"><h2>Cómo llegó hasta aquí</h2><ol class="exp-linea-tiempo">${abiertas.map((h) => `<li><span class="exp-cuando">${esc(h.desde ? "Después de " + cualParte(h.desde) : "Cuando lo conocimos")}</span><strong>${esc(h.estado)}</strong>${parrafos(h.texto)}</li>`).join("")}
        ${sig ? `<li class="cerrada"><span class="exp-cuando">🔒 Hoja cerrada</span><p>Se abre al terminar ${esc(cualParte(sig.desde))}.</p></li>` : ""}</ol></div>` : ""}
      ${varios.map(({ v, h }) => `<div class="exp-hoja exp-chico"><h2>${esc(v.apodo || v.nombre)}</h2>
        <dl class="exp-linea">${v.apodo ? `<div><dt>Nombre completo</dt><dd>${esc(v.nombre)}</dd></div>` : ""}<div><dt>Ocupación</dt><dd>${esc(v.ocupacion)}</dd></div><div class="exp-estado"><dt>Estado actual</dt><dd>${esc(h[h.length - 1].estado)}</dd></div></dl>
        ${parrafos(v.quien)}${h.map((y) => parrafos(y.texto)).join("")}${datosExpediente(v, h)}</div>`).join("")}
      ${varios.length < (x.varios || []).length ? `<p class="exp-cerradas">🔒 Aquí faltan ${(x.varios || []).length - varios.length} expedientes. Se abren conforme lees.</p>` : ""}
      ${x.nota && !sig && varios.length === (x.varios || []).length ? `<p class="exp-nota"><b>Nota de BARK:</b> ${esc(x.nota)}</p>` : ""}`
      : `<div class="exp-hoja"><p>${esc(p.descripcion)}</p><p class="exp-cerradas">🔒 El resto de este expediente se abre al terminar ${esc(cualParte(p.hasta))}.</p></div>`}
      ${relacionados.length && completo ? `<div class="filtros exp-ver"><span class="etiqueta">Ver también</span>${relacionados.map((r) => `<a class="chip" href="#/personajes/${esc(r.id)}">${esc(nombrePj(r))}</a>`).join("")}</div>` : ""}
      <p class="exp-origen">Lo que el libro no cuenta es reconstrucción de BARK, con notas de Josh.</p>
      <div class="navegacion-partes">${ant ? `<a class="boton fantasma" href="#/personajes/${esc(ant.id)}">← ${esc(nombrePj(ant))}</a>` : "<span></span>"}${sigu ? `<a class="boton fantasma" href="#/personajes/${esc(sigu.id)}">${esc(nombrePj(sigu))} →</a>` : "<span></span>"}</div>
    </section>${pie()}`;
  }

  function filaCancion(c) {
    const disp = !!c.archivo;
    return `<div class="cancion" data-id="${esc(c.id)}" style="--c:${esc(c.color)}">
      <button class="play" data-tocar="${esc(c.id)}" data-archivo="${disp ? 1 : 0}" ${disp ? "" : "disabled"} aria-label="Reproducir ${esc(c.titulo)}">${disp ? "▶" : "…"}</button>
      <div><strong>${esc(c.titulo)}</strong><span class="sub">${esc(c.subtitulo)}</span><p>${esc(c.descripcion)}</p></div>
      <span class="dur">${disp ? esc(c.duracion) : "Pronto"}</span>
    </div>`;
  }
  function vistaMusica() {
    ambiente("bark", "");
    return `<section class="seccion entrada">
      <h1 class="seccion-titulo">Banda sonora</h1>
      <p class="seccion-intro">Canciones originales de ${esc(CFG.autor)} para cada personaje. La música sigue sonando mientras lees, y en el lector puedes activar «Música automática» para que cambie según la escena.</p>
      <div class="filtros">${interruptorSinVoz()}</div>
      <div class="lista-canciones">${MUSICA.map(filaCancion).join("")}</div>
      ${CFG.enlaces && CFG.enlaces.canciones ? `<p style="margin-top:1.5rem">${botonEnlace("Ver los videos de las canciones", CFG.enlaces.canciones)}</p>` : ""}
    </section>${pie()}`;
  }

  function vistaApoyar() {
    ambiente("sangre", "");
    const activas = donacionesActivas();
    const dons = activas.map((d, i) => `<div class="tarjeta donacion ${i === 0 ? "destacada" : ""}">
      <span class="etiqueta">${esc(d.nombre)}${i === 0 && activas.length > 1 ? " · Recomendada" : ""}</span><h3>${esc(d.detalle)}</h3>
      <p>${esc(d.texto || "Cada aportación ayuda a pagar música, voces, ilustraciones y los modelos 3D.")}</p>
      ${botonEnlace("Apoyar con " + d.nombre, d.url, "boton primario")}
    </div>`).join("");
    const t = CFG.transferencia || {};
    const transf = transferenciaActiva() ? `<div class="tarjeta donacion">
      <span class="etiqueta">Transferencia SPEI</span><h3>Desde la app de tu banco</h3>
      <dl class="datos-banco">
        ${t.banco ? `<dt>Banco</dt><dd>${esc(t.banco)}</dd>` : ""}
        ${t.titular ? `<dt>Titular</dt><dd>${esc(t.titular)}</dd>` : ""}
        <dt>CLABE</dt><dd class="clabe">${esc(t.clabe)}</dd>
      </dl>
      <button class="boton" data-copiar="${esc(t.clabe)}">Copiar CLABE</button>
    </div>` : "";
    const sinOpciones = !hayDonaciones()
      ? `<div class="tarjeta aviso-apoyo"><h3>Las donaciones se abren muy pronto</h3><p>Mientras tanto, la mejor ayuda es compartir la historia y seguirla en redes.</p></div>` : "";
    return `<section class="seccion entrada">
      <h1 class="seccion-titulo">Apoya la historia</h1>
      <p class="seccion-intro">Leer aquí es y seguirá siendo gratis. Si quieres que los capítulos salgan más rápido, con mejores videos y el juego terminado, esta es la forma de ayudar. El pago lo procesa la plataforma que elijas; esta página nunca te pide datos de tu tarjeta.</p>
      <div class="rejilla">${dons}${transf}${sinOpciones}</div>
    </section>
    <section class="seccion">
      <h2 class="seccion-titulo">Otras formas de ayudar</h2>
      <div class="rejilla">
        <div class="tarjeta"><h3>Compártela</h3><p>Manda el enlace a alguien que le gusten las historias de terror y supervivencia.</p><button class="boton" data-compartir>Compartir</button></div>
        <div class="tarjeta"><h3>Síguela</h3><p>Los videos narrados salen en redes, con las canciones de cada personaje.</p>${redesHTML(true)}</div>
        ${CFG.enlaces && CFG.enlaces.playLibros ? `<div class="tarjeta"><h3>Léela en Play Libros</h3><p>Una reseña ahí ayuda a que más gente la encuentre.</p>${botonEnlace("Abrir en Play Libros", CFG.enlaces.playLibros)}</div>` : ""}
      </div>
    </section>${pie()}`;
  }

  function vistaCreditos() {
    ambiente("rutina", "");
    const gracias = (CFG.agradecimientos || []);
    return `<section class="seccion entrada creditos">
      <h1 class="seccion-titulo">Créditos</h1>
      <p class="seccion-intro">${esc(CFG.lema || "")}</p>
      <div class="tarjeta">
        <dl>
          <dt>Historia y personajes</dt><dd>${esc(CFG.autor)}</dd>
          <dt>Efectos de sonido</dt><dd>Creados para esta página con ElevenLabs y por código</dd>
          <dt>Música original</dt><dd>${esc(CFG.autor)}</dd>
          <dt>Portada</dt><dd>${esc(CFG.autor)}</dd>
          <dt>Narración de los videos</dt><dd>${esc(CFG.autor)}</dd>
          <dt>Videojuego</dt><dd>${esc(CFG.autor)} · en desarrollo para Roblox</dd>
        </dl>
      </div>
    </section>
    <section class="seccion">
      <h2 class="seccion-titulo">Agradecimientos</h2>
      ${gracias.length
        ? `<div class="rejilla">${gracias.map((g) => `<div class="tarjeta"><h3>${esc(g.nombre)}</h3><p>${esc(g.nota || "")}</p></div>`).join("")}</div>`
        : `<p class="seccion-intro">Aquí aparecerán las personas que apoyen la historia. <a href="#/apoyar">¿Quieres ser la primera?</a></p>`}
    </section>
    <section class="seccion">
      <h2 class="seccion-titulo">Redes</h2>
      ${redesHTML()}
      <p class="seccion-intro" style="margin-top:2rem">© ${esc(CFG.anio)} ${esc(CFG.autor)}. Todos los derechos reservados. Esta es una obra de ficción: cualquier parecido con personas o hechos reales es coincidencia.</p>
    </section>${pie()}`;
  }

  /* ---------- Lector ---------- */
  let limpiarLector = null;

  /* Al final de cada parte, a veces (al azar) se muestra lo que el lector desbloqueó en el Taller 3D
     en lugar de la invitación a apoyar. */
  const GRUPOS_DESBLOQUEO = { humanos: "Humano", infectados: "Infectado", maquinas: "Máquina" };
  function desbloqueosDeParte(p) {
    const esta = (m) => p.id === "prologo" ? (!m.aparece || m.aparece === "prologo") : m.aparece === p.id;
    return Object.values(MODELOS).filter((m) => GRUPOS_DESBLOQUEO[m.grupo] && !m.secreto && m.archivo && esta(m));
  }
  function finDeParte(p) {
    const nuevos = desbloqueosDeParte(p);
    const apoyo = `<div class="mini-apoyo"><span>¿Te está gustando? La historia es gratis gracias a quienes la apoyan.</span>
          <span style="display:flex;gap:.5rem"><button class="boton" data-compartir>Compartir</button>${hayDonaciones() ? `<a class="boton primario" href="#/apoyar">Apoyar</a>` : ""}</span></div>`;
    if (!nuevos.length) return apoyo;
    const total = Object.values(MODELOS).filter((m) => GRUPOS_DESBLOQUEO[m.grupo] && !m.secreto && m.archivo);
    const llevas = total.filter((m) => desbloqueado(m.aparece) || esta_hasta(m, p)).length;
    return `<div class="desbloqueos">
          <span class="etiqueta">Archivo BARK · Desbloqueado</span>
          <strong>${nuevos.length === 1 ? "Desbloqueaste un modelo 3D" : `Desbloqueaste ${nuevos.length} modelos 3D`}</strong>
          <div class="desbloqueos-lista">${nuevos.map((m) => `<a class="desbloqueo" href="#/taller/${esc(m.id)}"><b>${esc(m.nombre)}</b><span>${esc(GRUPOS_DESBLOQUEO[m.grupo])}${m.version ? " · " + esc(m.version) : ""}</span></a>`).join("")}</div>
          <span class="desbloqueos-pie">Llevas ${llevas} de ${total.length} personajes y máquinas del Taller 3D. <a href="#/taller/${esc(nuevos[0].id)}">Verlos en 3D →</a></span>
        </div>`;
  }
  function esta_hasta(m, p) {
    if (!m.aparece || m.aparece === "prologo") return true;
    const i = indiceParte(m.aparece);
    return i >= 0 && i <= indiceParte(p.id);
  }

  function vistaLeer(id) {
    const p = buscarParte(id);
    if (!p) { location.hash = "#/capitulos"; return ""; }
    const i = indiceParte(id);
    const ant = partes[i - 1];
    const sig = partes[i + 1];
    const conf = ESCENAS[id] || {};
    const cancion = buscarCancion(conf.cancion);
    const etiqueta = p.id === "prologo" ? `Capítulo ${p.capitulo.numero} · Antes del Día Cero` : `Capítulo ${p.capitulo.numero} · ${esc(p.capitulo.titulo)}`;
    return `
    <div class="progreso"><span id="barra-progreso"></span></div>
    <div class="lector-barra">
      <a class="icono-btn" href="#/capitulos" aria-label="Volver a los capítulos">←</a>
      <div class="titulo-parte"><b>${esc(nombreParte(p))}</b> · ${esc(p.titulo)}</div>
      <button class="icono-btn" id="btn-mudo" aria-label="Silenciar"></button>
      <button class="icono-btn" id="btn-musica" aria-label="Sonido del capítulo" aria-expanded="false" aria-controls="panel-sonido">♪</button>
      <button class="icono-btn" id="btn-ajustes" aria-label="Ajustes de lectura">Aa</button>
    </div>
    <div class="ajustes" id="panel-ajustes" hidden>
      <h4>Tamaño de letra</h4>
      <div class="fila">
        <button data-tam="-1" aria-label="Letra más chica">A−</button>
        <button data-tam="0" aria-label="Tamaño normal">A</button>
        <button data-tam="1" aria-label="Letra más grande">A+</button>
      </div>
      <h4>Fondo</h4>
      <div class="fila">
        <button data-tema="noche" class="${estado.ajustes.tema === "noche" ? "activo" : ""}">Noche</button>
        <button data-tema="sepia" class="${estado.ajustes.tema === "sepia" ? "activo" : ""}">Sepia</button>
        <button data-tema="claro" class="${estado.ajustes.tema === "claro" ? "activo" : ""}">Claro</button>
      </div>
    </div>
    <div class="ajustes" id="panel-sonido" hidden>
      <h4>Sonido del capítulo</h4>
      <div class="fila modos-sonido" role="group" aria-label="Qué suena mientras lees">
        ${[["efectos", "Efectos"], ["musica", "Música"], ["nada", "Nada"]].map(([m, t]) => `<button type="button" data-modo-sonido="${m}" class="${estado.ajustes.sonidoLector === m ? "activo" : ""}" aria-pressed="${estado.ajustes.sonidoLector === m}">${t}</button>`).join("")}
      </div>
      <p class="sonido-nota" id="modo-nota"></p>
      <div class="vol-fila">
        <button type="button" class="btn-silencio" id="btn-silencio" aria-label="Silenciar"></button>
        <input type="range" id="vol-lector" min="0" max="100" step="1" value="0" aria-label="Volumen">
        <output id="vol-valor"></output>
      </div>
      <div id="solo-nada">
        <h4>Canciones con voz</h4>
        <label class="interruptor"><span>Música automática según la escena</span><input type="checkbox" id="musica-auto" ${estado.ajustes.musicaAuto ? "checked" : ""}></label>
      </div>
    </div>

    <article class="texto" id="texto">
      <header class="parte-cabecera">
        <span class="etiqueta">${etiqueta}</span>
        <h1>${p.id === "prologo" ? "" : `<span class="num-grande">${esc(p.numero)}</span>`}${esc(p.id === "prologo" ? "Prólogo" : p.titulo)}</h1>
        <div class="meta">${p.id === "prologo" ? esc(p.titulo) + " · " : ""}${p.minutos} min de lectura · ${esc(CFG.autor)}</div>
        ${cancion ? `<button class="btn-cancion" data-tocar="${esc(cancion.id)}" style="--c:${esc(cancion.color)}"><span class="pt"></span>Banda sonora: ${esc(cancion.titulo)}</button>` : ""}
      </header>

      <div id="cuerpo">${p.html}</div>

      <footer class="parte-fin">
        <div class="fin-registro">FIN DEL REGISTRO ${esc(p.id === "prologo" ? "0" : p.numero)}</div>
        ${sig
          ? `<a class="siguiente" href="#/leer/${esc(sig.id)}"><span class="etiqueta">Sigue leyendo</span><strong>${esc(nombreParte(sig))} · ${esc(sig.titulo)}</strong><span style="color:var(--suave);font-size:.85rem">${sig.minutos} min</span></a>`
          : `<div class="siguiente"><span class="etiqueta">Fin de lo publicado</span><strong>El Capítulo ${HIST.capitulos.length + 1} viene en camino</strong><span style="color:var(--suave);font-size:.85rem">Sigue las redes para enterarte primero.</span></div>`}
        ${p.id === "1.9" ? `<a class="siguiente archivo-gancho" href="#/archivo"><span class="etiqueta">Registro interno · 12:58:31</span><strong>${SELLO.abierto ? "Archivo 12:58 · Extra" : "🔒 Hay un archivo que BARK no le enseñó a Josh"}</strong><span style="color:var(--suave);font-size:.85rem">${SELLO.abierto ? "Ya tienes la llave." : "La llave está en Morse, en los comentarios de los videos."}</span></a>` : ""}
        ${finDeParte(p)}
        <div class="navegacion-partes">
          ${ant ? `<a class="boton fantasma" href="#/leer/${esc(ant.id)}">← ${esc(nombreParte(ant))}</a>` : "<span></span>"}
          <a class="boton fantasma" href="#/capitulos">Índice</a>
        </div>
      </footer>
    </article>`;
  }

  function montarLector(id) {
    const p = buscarParte(id);
    if (!p) return;
    estado.ultima = id;
    if (!estado.lejos || indiceParte(id) > indiceParte(estado.lejos)) estado.lejos = id;
    guardarTodo();
    aplicarAjustes();

    // Marcar escenas en el texto
    const conf = ESCENAS[id] || { escenas: [] };
    const bloques = $$("#cuerpo > *");
    const marcas = [];
    (conf.escenas || []).forEach((e, n) => {
      if (!e.desde) { marcas.push({ el: null, e }); return; }
      const el = bloques.find((b) => b.textContent.includes(e.desde));
      if (el) marcas.push({ el, e });
    });
    const inicial = marcas.find((m) => !m.el);
    if (EFECTOS) EFECTOS.abrir(id, bloques);       // antes de marcar nombres y lugares: el texto sigue entero
    const quitarNombres = marcarPersonajes(id);
    const quitarLugares = marcarLugares();
    let escenaActiva = null;
    const activar = (m) => {
      if (!m || m === escenaActiva) return;
      escenaActiva = m;
      ambiente(m.e.ambiente || "rutina", m.e.imagen || "");
      if (estado.ajustes.sonidoLector === "musica") {
        const c = m.e.cancion || conf.cancion;
        // Si el lector pausó el ambiente a mano, no lo volvemos a prender al cambiar de escena
        const pausadoAMano = modoAmbiente && audio.paused && audio.currentTime > 0;
        if (c && !pausadoAMano) tocar(c, { silencioso: true, ambiente: true });
      }
      else if (estado.ajustes.sonidoLector === "nada" && m.e.cancion && estado.ajustes.musicaAuto) tocar(m.e.cancion, { silencioso: true });
    };
    activar(inicial || { e: { ambiente: "rutina" } });

    // Progreso, escena y posición
    const barra = $("#barra-progreso");
    const texto = $("#texto");
    let pendiente = false;
    // las medidas del texto se guardan y solo se vuelven a tomar cuando cambia de tamaño: así el
    // desplazamiento no obliga al navegador a recalcular la página en cada cuadro
    let geo = null;
    const remedir = () => { geo = null; };
    const geometria = () => {
      if (!geo) {
        const sy = scrollY;
        geo = { top: texto.offsetTop, total: Math.max(1, texto.offsetHeight - innerHeight),
          tops: marcas.map((m) => (m.el ? m.el.getBoundingClientRect().top + sy : null)) };
        if (EFECTOS) EFECTOS.medidas();
      }
      return geo;
    };
    const medir = () => {
      pendiente = false;
      const g = geometria();
      const r = Math.min(1, Math.max(0, (scrollY - g.top) / g.total));
      barra.style.transform = `scaleX(${r})`;
      estado.posiciones[id] = Math.round(r * 1000) / 1000;
      if (r > 0.94 && !estado.leidos.has(id)) { estado.leidos.add(id); }
      let actual = inicial || null;
      const linea = scrollY + innerHeight * 0.55;
      for (let k = 0; k < marcas.length; k++) if (g.tops[k] !== null && g.tops[k] < linea) actual = marcas[k];
      if (actual) activar(actual);
      if (EFECTOS && estado.ajustes.sonidoLector === "efectos") EFECTOS.avanzar(scrollY + innerHeight * 0.6, innerHeight);
    };
    const vigiaTexto = new ResizeObserver(remedir);
    vigiaTexto.observe(texto);
    addEventListener("resize", remedir);
    const alDesplazar = () => { if (!pendiente) { pendiente = true; requestAnimationFrame(medir); } };
    const alGuardar = () => guardarTodo();
    addEventListener("scroll", alDesplazar, { passive: true });
    addEventListener("pagehide", alGuardar);
    const guardarCada = setInterval(guardarTodo, 4000);

    // Teclado: ← → para cambiar de parte
    const i = indiceParte(id);
    const alTeclado = (ev) => {
      if (ev.target.closest("input, textarea")) return;
      if (ev.key === "ArrowRight" && partes[i + 1] && innerHeight + scrollY >= document.body.scrollHeight - 40) location.hash = "#/leer/" + partes[i + 1].id;
      if (ev.key === "Escape") { $("#panel-ajustes").hidden = true; $("#panel-sonido").hidden = true; }
    };
    addEventListener("keydown", alTeclado);

    // Ajustes
    // Solo un panel abierto a la vez
    const abrirPanel = (cual) => {
      const pa = $("#panel-ajustes"), ps = $("#panel-sonido");
      pa.hidden = cual === "ajustes" ? !pa.hidden : true;
      ps.hidden = cual === "sonido" ? !ps.hidden : true;
      $("#btn-musica").setAttribute("aria-expanded", String(!ps.hidden));
    };
    $("#btn-ajustes").addEventListener("click", () => abrirPanel("ajustes"));
    const cancionEscena = () => (escenaActiva && escenaActiva.e.cancion) || conf.cancion;
    const cancionParte = buscarCancion(conf.cancion);
    const modo = () => estado.ajustes.sonidoLector;
    const claveVol = () => (modo() === "efectos" ? "volEfectos" : "volLector");
    const mudo = () => estado.ajustes.silencio || estado.ajustes[claveVol()] === 0;
    // mientras suena una canción normal (la banda sonora), los efectos se callan
    const volumenEfectos = () => (EFECTOS && modo() === "efectos" && !mudo() && (audio.paused || modoAmbiente) ? estado.ajustes.volEfectos : 0);
    const despertar = () => { if (EFECTOS && modo() === "efectos" && !EFECTOS.activo()) EFECTOS.despertar().then(() => pintarSonido()); };
    const BOCINA = '<svg class="mi" viewBox="0 0 24 24" aria-hidden="true"><path d="M4 9h4l5-4v14l-5-4H4z"/><path d="M16.5 8.5a5 5 0 0 1 0 7M19 6a8.5 8.5 0 0 1 0 12"/></svg>';
    const BOCINA_NO = '<svg class="mi" viewBox="0 0 24 24" aria-hidden="true"><path d="M4 9h4l5-4v14l-5-4H4z"/><path d="M17 9l5 6M22 9l-5 6"/></svg>';
    function pintarSonido() {
      const bs = $("#btn-silencio"), bm = $("#btn-mudo");
      if (!bs || !bm) return;
      const sil = mudo(), v = Math.round(estado.ajustes[claveVol()] * 100);
      [bs, bm].forEach((b) => { b.innerHTML = sil ? BOCINA_NO : BOCINA; b.setAttribute("aria-label", sil ? "Quitar silencio" : "Silenciar"); });
      bs.classList.toggle("silenciado", sil);
      bm.hidden = modo() === "nada";
      bm.classList.toggle("encendido", modo() === "efectos" && !sil && !!(EFECTOS && EFECTOS.activo()));
      $("#vol-lector").value = v; $("#vol-valor").textContent = v + "%";
      $(".vol-fila").hidden = modo() === "nada"; $("#solo-nada").hidden = modo() !== "nada";
      $$("[data-modo-sonido]").forEach((b) => { const s = b.dataset.modoSonido === modo(); b.classList.toggle("activo", s); b.setAttribute("aria-pressed", String(s)); });
      $("#modo-nota").innerHTML = modo() === "efectos" ? "Lo que se oye en cada escena: el salón, los golpes, los pasos. Con audífonos se siente más."
        : modo() === "musica" ? (cancionParte ? `La canción del capítulo, sin voz y bajito: <b style="color:${esc(cancionParte.color)}">${esc(cancionParte.titulo)}</b>.` : "Esta parte no tiene canción.")
        : "Lees en silencio.";
      if (EFECTOS) EFECTOS.ponerVolumen(volumenEfectos());
      pintarReproductor();
    }
    function cambiarModo(m) {
      estado.ajustes.sonidoLector = m; estado.ajustes.ambienteLector = m === "musica"; estado.ajustes.silencio = false; guardarTodo();
      if (m === "musica") { if (cancionEscena()) tocar(cancionEscena(), { ambiente: true }); } else apagarAmbiente();
      if (m === "efectos") { medir(); despertar(); }
      pintarSonido();
    }
    $$("[data-modo-sonido]").forEach((b) => b.addEventListener("click", () => cambiarModo(b.dataset.modoSonido)));
    $("#btn-musica").addEventListener("click", () => {
      abrirPanel("sonido");
      // Si la música está elegida pero el navegador no la dejó sonar, este toque la arranca
      if (modo() === "musica" && cancionEscena() && (!modoAmbiente || audio.paused)) {
        if (modoAmbiente) audio.play().catch(() => {}); else tocar(cancionEscena(), { ambiente: true });
      }
    });
    const alternarMudo = () => {
      const k = claveVol();
      if (estado.ajustes[k] === 0) { estado.ajustes[k] = k === "volEfectos" ? 0.8 : 0.3; estado.ajustes.silencio = false; }
      else estado.ajustes.silencio = !estado.ajustes.silencio;
      aplicarVolumen(); pintarSonido(); guardarTodo();
    };
    $("#btn-silencio").addEventListener("click", alternarMudo);
    $("#btn-mudo").addEventListener("click", alternarMudo);
    $("#vol-lector").addEventListener("input", (ev) => {
      estado.ajustes[claveVol()] = Number(ev.target.value) / 100; estado.ajustes.silencio = false;
      aplicarVolumen(); pintarSonido();
    });
    $("#vol-lector").addEventListener("change", guardarTodo);
    // El primer toque en cualquier parte de la lectura enciende los efectos (antes el navegador no deja)
    const alPrimerToque = () => despertar();
    const alCambiarMusica = () => { if (EFECTOS) EFECTOS.ponerVolumen(volumenEfectos()); };
    ["pointerup", "touchend", "keydown"].forEach((e) => addEventListener(e, alPrimerToque, { passive: true }));
    audio.addEventListener("play", alCambiarMusica); audio.addEventListener("pause", alCambiarMusica);
    $$("[data-tam]").forEach((b) => b.addEventListener("click", () => {
      const d = Number(b.dataset.tam);
      estado.ajustes.tam = d === 0 ? 1 : Math.min(1.5, Math.max(0.8, Math.round((estado.ajustes.tam + d * 0.08) * 100) / 100));
      aplicarAjustes(); guardarTodo();
    }));
    $$("[data-tema]").forEach((b) => b.addEventListener("click", () => {
      estado.ajustes.tema = b.dataset.tema;
      $$("[data-tema]").forEach((x) => x.classList.toggle("activo", x === b));
      aplicarAjustes(); guardarTodo();
    }));
    $("#musica-auto").addEventListener("change", (ev) => {
      estado.ajustes.musicaAuto = ev.target.checked; guardarTodo();
      if (ev.target.checked && escenaActiva && modo() === "nada") tocar((escenaActiva.e.cancion) || conf.cancion);
    });

    // Volver a donde se quedó
    const pos = estado.posiciones[id];
    if (pos && pos > 0.03 && pos < 0.95) {
      requestAnimationFrame(() => {
        const total = texto.offsetHeight - innerHeight;
        scrollTo({ top: texto.offsetTop + total * pos, behavior: "instant" });
        const el = aviso(`Seguiste donde te quedaste. <button type="button">Ir al inicio</button>`, 5000);
        const b = $("button", el);
        if (b) b.onclick = () => { scrollTo({ top: 0, behavior: "smooth" }); el.classList.remove("visible"); };
      });
    } else {
      scrollTo({ top: 0, behavior: "instant" });
    }
    medir();
    pintarSonido();
    // Si llegó tocando un enlace de la página, ya se puede sonar; si entró directo, se le avisa
    if (EFECTOS && modo() === "efectos" && !mudo() && EFECTOS.hay(id)) {
      EFECTOS.despertar().then((ok) => {
        pintarSonido();
        if (!ok && document.body.classList.contains("modo-lector") && !$("#aviso").classList.contains("visible")) aviso("Esta historia suena. Toca la pantalla para oírla.", 5000);
      });
    }

    limpiarLector = () => {
      ["pointerup", "touchend", "keydown"].forEach((e) => removeEventListener(e, alPrimerToque));
      audio.removeEventListener("play", alCambiarMusica); audio.removeEventListener("pause", alCambiarMusica);
      if (EFECTOS) EFECTOS.cerrar();
      removeEventListener("scroll", alDesplazar);
      removeEventListener("resize", remedir);
      vigiaTexto.disconnect();
      removeEventListener("pagehide", alGuardar);
      removeEventListener("keydown", alTeclado);
      clearInterval(guardarCada);
      quitarNombres();
      quitarLugares();
      guardarTodo();
      // Si la siguiente ruta es otra parte, el ambiente sigue (la nueva parte lo cambia); si no, se apaga
      if (!/^#\/leer\//.test(location.hash)) apagarAmbiente();
      document.body.classList.remove("modo-lector", "tema-sepia", "tema-claro");
    };
  }

  /* Lugares del libro: la primera vez que aparece un lugar en la parte, se puede tocar para verlo en 3D en una hoja
     pequeña (abajo en el celular, a un lado en la compu) sin dejar de leer. */
  function marcarLugares() {
    const escapar = (x) => x.replace(/[.*+?^${}()|[\]\\]/g, "\\$&");
    const lista = (window.DC_LUGARES || []).filter((l) => MODELOS[l.modelo] && MODELOS[l.modelo].archivo)
      .map((l) => ({ l, re: new RegExp("(^|[^\\p{L}\\d])(" + l.patrones.map(escapar).join("|") + ")(?![\\p{L}\\d])", "iu") }));
    const vistos = new Set();
    const recorrer = document.createTreeWalker($("#cuerpo"), NodeFilter.SHOW_TEXT);
    const nodos = []; while (recorrer.nextNode()) nodos.push(recorrer.currentNode);
    for (const nodo of nodos) {
      if (nodo.parentElement.closest("button, a, pre, code, .nombre-pj, .lugar")) continue;
      let actual = nodo;
      for (const { l, re } of lista) {
        if (vistos.has(l.modelo) || !actual) continue;
        const m = re.exec(actual.nodeValue);
        if (!m) continue;
        const ini = m.index + m[1].length, fin = ini + m[2].length;
        const despues = actual.splitText(ini); const resto = despues.splitText(fin - ini);
        const b = document.createElement("button");
        b.className = "lugar"; b.type = "button"; b.dataset.lugar = l.modelo;
        b.title = "Ver " + MODELOS[l.modelo].nombre + " en 3D";
        b.textContent = despues.nodeValue; despues.replaceWith(b);
        vistos.add(l.modelo);
        actual = resto;          // puede venir otro lugar en el mismo párrafo
      }
    }
    let hoja = null, visor = null;
    const cerrar = () => {
      if (visor) { visor.limpiar(); visor = null; }
      if (hoja) { hoja.remove(); hoja = null; }
      $$(".lugar.activo").forEach((x) => x.classList.remove("activo"));
    };
    const abrir = (id, boton) => {
      const m = MODELOS[id];
      if (!m) return;
      if (hoja && hoja.dataset.id === id) { cerrar(); return; }
      cerrar();
      boton.classList.add("activo");
      hoja = document.createElement("aside");
      hoja.className = "lugar-hoja"; hoja.dataset.id = id;
      hoja.setAttribute("aria-label", "Lugar en 3D: " + m.nombre);
      hoja.innerHTML = `<div class="lugar-cab"><span class="etiqueta">Lugar del libro</span><strong>${esc(m.nombre)}</strong>
          <a class="chip" href="#/taller/${esc(id)}">Abrir en el Taller</a><button class="icono-btn" type="button" data-cerrar-lugar aria-label="Cerrar">✕</button></div>
        <div class="visor3d lugar-visor"><canvas aria-label="Modelo 3D de ${esc(m.nombre)}"></canvas>
          <div class="visor-carga"><span class="led"></span> Cargando… <b class="lugar-pct"></b></div>
          <div class="visor-error"><div>No pude abrir el modelo.</div></div></div>
        <p class="lugar-texto">${esc(m.texto || "")}</p>`;
      document.body.appendChild(hoja);
      const cont = hoja.querySelector(".lugar-visor");
      import("./rutas3d.js").then((r) => { r.ponerVista(cont, m.archivo); r.precargar(m.archivo); }).catch(() => {});
      import("./dist/taller3d.js").then((mod) => {
        if (!hoja || hoja.dataset.id !== id) return;
        visor = mod.montar(cont, {
          archivo: m.archivo, inicial: m.inicial, velocidades: m.velocidades, zoom: m.zoom, ocultar: m.ocultar, alto: m.alto,
          progreso: (f) => { const el = hoja && hoja.querySelector(".lugar-pct"); if (el) el.textContent = Math.round(f * 100) + " %"; }
        });
      }).catch(() => cont.classList.add("error"));
    };
    const alTocar = (ev) => {
      if (ev.target.closest("[data-cerrar-lugar]")) { cerrar(); return; }
      const b = ev.target.closest(".lugar");
      if (b) abrir(b.dataset.lugar, b);
    };
    const alTecla = (ev) => { if (ev.key === "Escape") cerrar(); };
    document.addEventListener("click", alTocar);
    addEventListener("keydown", alTecla);
    return () => { cerrar(); document.removeEventListener("click", alTocar); removeEventListener("keydown", alTecla); };
  }

  /* Lectura interactiva: la primera vez que aparece un personaje en la parte, su nombre se puede tocar
     para ver su expediente (solo si ya lo desbloqueaste, para no adelantar nada). */
  function marcarPersonajes(id) {
    const parte = indiceParte(id);
    const alias = (p) => {
      const base = p.nombre.replace(/«.*?»/g, "").replace(/^(El|La)\s+/, "").trim();
      // en estas tarjetas el nombre no se busca tal cual en el texto
      const fijos = { camion: [], quince: [], telefono: [], sin_nombre: [], comun: [], dron: ["dron"], ortega: ["Ortega"], ramiro: ["don Ramiro", "Don Ramiro"],
        paredes: ["doctora Paredes"], chica_lentes: ["chica de lentes"], camila: ["Camila"] }[p.id];
      if (fijos) return fijos;
      const extra = { vale: ["Vale"], aranoide: ["Arañoide"], alfa: ["Alfa"] }[p.id] || [];
      const primero = p.grupo === "infectado" && p.id !== "alfa" ? base : base.split(" ")[0];   // «Bata Rota», no «Bata»
      return [...new Set([primero, ...extra])].filter((x) => x.length > 2);
    };
    const lista = PERS.filter((p) => { const i = indiceParte(p.aparece); return p.aparece === "prologo" || (i >= 0 && i <= parte); })
      .map((p) => ({ p, re: new RegExp(`(^|[^\\p{L}])(${alias(p).join("|")})(?![\\p{L}])`, "u") }))
      .filter((x) => x.re.source.indexOf("()") < 0);
    const vistos = new Set();
    const recorrer = document.createTreeWalker($("#cuerpo"), NodeFilter.SHOW_TEXT);
    const nodos = []; while (recorrer.nextNode()) nodos.push(recorrer.currentNode);
    for (let n = 0; n < nodos.length; n++) {
      const nodo = nodos[n];
      if (nodo.parentElement.closest("button, a, pre, .nombre-pj")) continue;
      for (const { p, re } of lista) {
        if (vistos.has(p.id)) continue;
        const m = re.exec(nodo.nodeValue);
        if (!m) continue;
        const ini = m.index + m[1].length, fin = ini + m[2].length;
        const despues = nodo.splitText(ini), resto = despues.splitText(fin - ini);
        nodos.splice(n + 1, 0, nodo, resto);       // en el mismo párrafo puede haber otros nombres, antes o después
        const b = document.createElement("button");
        b.className = "nombre-pj"; b.type = "button"; b.dataset.pj = p.id; b.style.setProperty("--c", p.color);
        b.textContent = despues.nodeValue; despues.replaceWith(b);
        vistos.add(p.id);
        break;
      }
    }
    const tarjeta = document.createElement("div");
    tarjeta.className = "pj-flotante"; tarjeta.hidden = true; document.body.appendChild(tarjeta);
    const cerrar = () => { tarjeta.hidden = true; };
    const alTocar = (ev) => {
      const b = ev.target.closest(".nombre-pj");
      if (!b) { if (!ev.target.closest(".pj-flotante")) cerrar(); return; }
      const p = PERS.find((x) => x.id === b.dataset.pj); if (!p) return;
      tarjeta.style.setProperty("--c", p.color);
      tarjeta.innerHTML = `${p.imagen ? `<img src="${esc(p.imagen)}" alt="">` : ""}<div><strong>${esc(p.nombre)}</strong><span class="edad">${esc(p.edad)}</span>
        <em>«${esc(p.rol)}»</em>
        <a href="#/personajes/${esc(p.id)}">Abrir expediente →</a></div>`;
      tarjeta.hidden = false;
      const r = b.getBoundingClientRect(), w = Math.min(320, innerWidth - 24);
      tarjeta.style.width = w + "px";
      tarjeta.style.left = Math.max(12, Math.min(innerWidth - w - 12, r.left + r.width / 2 - w / 2)) + "px";
      const abajo = r.bottom + 10 + tarjeta.offsetHeight < innerHeight;
      tarjeta.style.top = (abajo ? r.bottom + 10 : Math.max(12, r.top - tarjeta.offsetHeight - 10)) + scrollY + "px";
    };
    document.addEventListener("click", alTocar);
    addEventListener("scroll", cerrar, { passive: true });
    return () => { document.removeEventListener("click", alTocar); removeEventListener("scroll", cerrar); tarjeta.remove(); };
  }

  function aplicarAjustes() {
    document.documentElement.style.setProperty("--tam", estado.ajustes.tam);
    document.body.classList.toggle("tema-sepia", estado.ajustes.tema === "sepia");
    document.body.classList.toggle("tema-claro", estado.ajustes.tema === "claro");
  }

  /* ---------- Compartir ---------- */
  async function compartir() {
    const url = location.protocol.startsWith("http") ? location.href : (CFG.sitio || location.href);
    const datos = { title: CFG.titulo, text: "Era sábado. En sábado nunca pasa nada. Lee Día Cero: Carne y Acero.", url };
    try {
      if (navigator.share) { await navigator.share(datos); return; }
      await navigator.clipboard.writeText(url);
      aviso("Enlace copiado. ¡Gracias por compartir!");
    } catch (e) { /* cancelado */ }
  }

  /* ---------- Archivo 12:58 ---------- */
  const TABLA_MORSE = Object.entries(MORSE).map(([k, v]) => `<span><b>${v}</b> ${k.replace(/\./g, "·").replace(/-/g, "—")}</span>`).join("");
  function vistaArchivo() {
    ambiente("acero", "");
    if (SELLO.abierto) {
      const d = SELLO.datos;
      return `<section class="seccion entrada archivo abierto">
        <article class="texto archivo-texto">
          <header class="parte-cabecera">
            <span class="etiqueta">Extra · Archivo 12:58 · desbloqueado</span>
            <h1>${esc(d.titulo.replace(/^Extra\s*·\s*/, ""))}</h1>
            <div class="meta">${d.minutos} min de lectura · ${esc(CFG.autor)}</div>
          </header>
          <div id="cuerpo">${d.html}</div>
          <footer class="parte-fin">
            <div class="fin-registro">FIN DEL ARCHIVO 12:58</div>
            <div class="archivo-modelos">
              ${(d.modelos || []).map((m) => `<a class="siguiente" href="#/taller/${esc(m.id)}"><span class="etiqueta">Taller 3D · desbloqueado</span><strong>${esc(m.nombre)} · ${esc(m.version)}</strong><span style="color:var(--suave);font-size:.85rem">${esc(m.texto)}</span></a>`).join("")}
            </div>
            <p class="archivo-nota">Guarda el secreto: que cada quien encuentre su llave.</p>
            <button class="boton fantasma" data-cerrar-archivo>Cerrar el archivo en este dispositivo</button>
          </footer>
        </article>
      </section>${pie()}`;
    }
    const hay = !!window.DC_SELLADO;
    return `<section class="seccion entrada archivo">
      <span class="etiqueta">Registro interno · BARK · no visible para el usuario</span>
      <h1 class="seccion-titulo">Archivo 12:58</h1>
      <pre class="archivo-log">12:58:31  [3.9] Cámara lateral: 2 firmas térmicas en techo de talleres.
12:58:34  [4.0] No se lo digas todavía.
12:58:35  <span>████ ARCHIVO SELLADO ████</span></pre>
      <p class="seccion-intro">Hay algo que BARK no le quiso enseñar a Josh: lo que pasó con Sofía y Mateo después de entrar al taller.</p>
      <p class="seccion-intro">La llave está repartida en <b>código Morse</b> en los comentarios de los videos de la historia. Cada fragmento trae su número: júntalos en orden y escríbelos aquí, en letras o en Morse.</p>
      ${hay ? `<form class="llave-form" id="form-llave" autocomplete="off">
        <label class="etiqueta" for="llave">Llave</label>
        <input id="llave" class="llave-input" inputmode="text" spellcheck="false" placeholder="-.. . ... / ...  o  letras">
        <div class="morse-teclas">
          <button type="button" class="chip" data-m=".">·</button><button type="button" class="chip" data-m="-">—</button>
          <button type="button" class="chip" data-m=" ">espacio</button><button type="button" class="chip" data-m=" / ">/ palabra</button>
          <button type="button" class="chip" data-m="borrar">⌫</button>
        </div>
        <div class="llave-lectura" id="llave-lectura">Se lee: —</div>
        <button class="boton primario" type="submit" id="btn-llave">Abrir el archivo</button>
        <p class="llave-estado" id="llave-estado" aria-live="polite"></p>
      </form>
      <details class="tabla-morse"><summary>Tabla Morse</summary><div>${TABLA_MORSE}</div></details>`
      : `<p class="llave-estado">El archivo todavía no se ha subido. Vuelve pronto.</p>`}
    </section>${pie()}`;
  }

  function montarArchivo() {
    const f = $("#form-llave");
    if (!f) return;
    const inp = $("#llave"), lect = $("#llave-lectura"), est = $("#llave-estado");
    const pintar = () => { const t = leerLlave(inp.value); lect.textContent = "Se lee: " + (t || "—"); };
    inp.addEventListener("input", pintar);
    $(".morse-teclas").onclick = (ev) => {
      const b = ev.target.closest("[data-m]");
      if (!b) return;
      inp.value = b.dataset.m === "borrar" ? inp.value.replace(/(\s\/\s|.)$/, "") : inp.value + b.dataset.m;
      pintar();
    };
    f.onsubmit = async (ev) => {
      ev.preventDefault();
      const btn = $("#btn-llave");
      btn.disabled = true;
      est.textContent = "BARK está probando la llave…";
      try {
        await abrirSello(inp.value);
        aviso("Archivo 12:58 desbloqueado.");
        ruta();
      } catch (e) {
        est.textContent = e.message === "sin-archivo" ? "Este navegador no puede abrir el archivo. Prueba con otro." : "Llave incorrecta. BARK registró el intento.";
        f.classList.remove("temblor"); void f.offsetWidth; f.classList.add("temblor");
        btn.disabled = false;
      }
    };
  }

  /* ---------- Enrutador ---------- */
  let seccionAnterior = null;
  function ruta() {
    if (limpiarLector) { limpiarLector(); limpiarLector = null; }
    const h = decodeURIComponent(location.hash.replace(/^#\/?/, ""));
    const [seccion, arg] = h.split("/");
    // dentro del Taller, elegir otro modelo no recarga la página ni la sube hasta arriba
    if (seccion === "taller" && seccionAnterior === "taller" && app.querySelector(".taller")) {
      cambiarModeloTaller(arg);
      pintarReproductor();
      return;
    }
    seccionAnterior = seccion;
    if (limpiarTaller) { limpiarTaller(); limpiarTaller = null; }
    if (limpiarTransf) { limpiarTransf(); limpiarTransf = null; }
    let html;
    document.body.classList.remove("modo-lector");
    switch (seccion) {
      case "": html = vistaInicio(); break;
      case "capitulos": html = vistaCapitulos(); break;
      case "leer": document.body.classList.add("modo-lector"); html = vistaLeer(arg); break;
      case "personajes": html = arg ? vistaExpediente(arg) : vistaPersonajes(); break;
      case "taller": html = vistaTaller(arg); break;
      case "transformaciones": html = vistaTransformaciones(arg); break;
      case "musica": html = vistaMusica(); break;
      case "apoyar": html = vistaApoyar(); break;
      case "creditos": html = vistaCreditos(); break;
      case "archivo": html = vistaArchivo(); break;
      default: location.hash = "#/"; return;
    }
    if (!html) return;
    app.innerHTML = html;
    $$(".menu a, .tabbar a, .hoja-mas a").forEach((a) => a.classList.toggle("activa", a.dataset.ruta === seccion || (seccion === "leer" && a.dataset.ruta === "capitulos")));
    $("#tab-mas").classList.toggle("activa", ["taller", "transformaciones", "apoyar", "creditos", "archivo"].includes(seccion));
    cerrarHojaMas();
    if (seccion === "taller") montarTaller(arg);
    if (seccion === "transformaciones") montarTransformaciones(arg);
    if (seccion === "archivo") { montarArchivo(); document.title = "Archivo 12:58 · Día Cero: Carne y Acero"; }
    if (seccion === "leer") {
      montarLector(arg);
      const p = buscarParte(arg);
      document.title = `${nombreParte(p)} ${p.titulo} · Día Cero: Carne y Acero`;
    } else {
      scrollTo({ top: 0, behavior: "instant" });
      const pj = seccion === "personajes" && arg && PERS.find((q) => q.id === arg);
      if (seccion !== "archivo") document.title = (pj && desbloqueado(pj.aparece) ? "Expediente: " + nombrePj(pj) + " · " : "") + "Día Cero: Carne y Acero";
    }
    pintarReproductor();
  }

  /* ---------- Hoja «Más» (celular) ---------- */
  const hojaMas = $("#hoja-mas"), hojaFondo = $("#hoja-fondo"), tabMas = $("#tab-mas");
  function cerrarHojaMas() { hojaMas.hidden = true; hojaFondo.hidden = true; tabMas.setAttribute("aria-expanded", "false"); }
  tabMas.addEventListener("click", () => {
    const abrir = hojaMas.hidden;
    hojaMas.hidden = !abrir; hojaFondo.hidden = !abrir;
    tabMas.setAttribute("aria-expanded", String(abrir));
  });
  hojaFondo.addEventListener("click", cerrarHojaMas);
  hojaMas.addEventListener("click", (ev) => { if (ev.target.closest("a")) cerrarHojaMas(); });
  addEventListener("keydown", (ev) => { if (ev.key === "Escape" && !hojaMas.hidden) cerrarHojaMas(); });

  /* ---------- Clics globales ---------- */
  document.addEventListener("click", (ev) => {
    const t = ev.target.closest("[data-tocar]");
    if (t) {
      const id = t.dataset.tocar;
      if (cancionActual && cancionActual.id === id) alternar(); else tocar(id);
      return;
    }
    const f = ev.target.closest("[data-filtro]");
    if (f) { filtroPersonajes = f.dataset.filtro; app.innerHTML = vistaPersonajes(); return; }
    if (ev.target.closest("[data-compartir]")) { compartir(); return; }
    const cp = ev.target.closest("[data-copiar]");
    if (cp) {
      const txt = cp.dataset.copiar;
      (navigator.clipboard ? navigator.clipboard.writeText(txt) : Promise.reject())
        .then(() => aviso("Copiado. ¡Gracias por apoyar!"))
        .catch(() => aviso("No se pudo copiar. Mantén presionado el número para copiarlo."));
      return;
    }
    if (ev.target.closest("[data-cerrar-archivo]")) {
      guardado.escribir("llave", null);
      Object.values(SELLO.urls).forEach((u) => URL.revokeObjectURL(u));
      Object.assign(SELLO, { abierto: false, llave: null, datos: null, urls: {} });
      location.reload();
      return;
    }
    const ts = ev.target.closest("[data-transf-spoiler]");
    if (ts) { verClasificado["t_" + ts.dataset.transfSpoiler] = true; ruta(); return; }
    const cl = ev.target.closest("[data-clasificado]");
    if (cl) { verClasificado[cl.dataset.clasificado] = true; if (app.querySelector(".taller")) cambiarModeloTaller(cl.dataset.clasificado); else ruta(); return; }
    const pa = $("#panel-ajustes");
    if (pa && !pa.hidden && !ev.target.closest("#panel-ajustes, #btn-ajustes")) pa.hidden = true;
  });
  document.addEventListener("change", (ev) => {
    if (ev.target.id === "spoilers") {
      estado.ajustes.spoilers = ev.target.checked; guardarTodo(); app.innerHTML = vistaPersonajes();
    }
  });

  addEventListener("hashchange", ruta);
  const llaveGuardada = guardado.leer("llave", null);
  if (llaveGuardada && window.DC_SELLADO) abrirSello(llaveGuardada).catch(() => guardado.escribir("llave", null)).finally(ruta);
  else ruta();
})();
