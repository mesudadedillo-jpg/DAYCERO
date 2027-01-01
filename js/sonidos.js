/* Efectos de sonido del lector: el fondo del lugar en bucle y los golpes, pasos y gritos en su renglón.
   Qué suena y dónde está en datos/sonidos.js. Nada se descarga hasta que hace falta. */
window.DC_EFECTOS = (function () {
  "use strict";
  const DATOS = window.DC_SONIDOS || {};
  const AC = window.AudioContext || window.webkitAudioContext;
  const CRUCE = 1.6;                 // segundos que se enciman las dos vueltas del fondo, para que no se note el corte
  let ctx = null, salida = null, volumen = 0.8, parte = null, fondo = null, pedidoFondo = 0, avisar = null;
  const memoria = new Map();         // archivo -> promesa del sonido ya abierto
  let sonando = [], cola = [], siguienteLibre = 0;

  function preparar() {
    if (ctx || !AC) return ctx;
    try {
      ctx = new AC();
      salida = ctx.createGain(); salida.gain.value = volumen;
      const tope = ctx.createDynamicsCompressor();          // que dos golpes juntos no saturen la bocina del celular
      tope.threshold.value = -10; tope.ratio.value = 8; tope.release.value = 0.2;
      salida.connect(tope); tope.connect(ctx.destination);
    } catch (e) { ctx = null; }
    return ctx;
  }
  function cargar(nombre) {
    if (memoria.has(nombre)) { const p = memoria.get(nombre); memoria.delete(nombre); memoria.set(nombre, p); return p; }
    const p = fetch("sonidos/" + nombre + ".mp3").then((r) => { if (!r.ok) throw new Error("sonido"); return r.arrayBuffer(); })
      .then((b) => new Promise((ok, mal) => ctx.decodeAudioData(b, ok, mal)));
    memoria.set(nombre, p);
    p.catch(() => memoria.delete(nombre));
    while (memoria.size > 18) memoria.delete(memoria.keys().next().value);      // no llenar la memoria del celular
    return p;
  }

  /* ---- fondo en bucle, con cruce suave ---- */
  function callarFondo(seg = 1.5) {
    pedidoFondo++;
    if (!fondo) return;
    const f = fondo; fondo = null;
    clearTimeout(f.reloj);
    const t = ctx.currentTime;
    f.nodo.gain.cancelScheduledValues(t); f.nodo.gain.setValueAtTime(f.nodo.gain.value, t); f.nodo.gain.linearRampToValueAtTime(0, t + seg);
    setTimeout(() => { f.vueltas.forEach((v) => { try { v.stop(); } catch (e) {} }); f.nodo.disconnect(); }, seg * 1000 + 100);
  }
  function ponerFondo(nombre, vol) {
    if (!ctx) return;
    if (fondo && fondo.nombre === nombre) {
      const t = ctx.currentTime; fondo.nodo.gain.cancelScheduledValues(t);
      fondo.nodo.gain.setValueAtTime(fondo.nodo.gain.value, t); fondo.nodo.gain.linearRampToValueAtTime(vol, t + 1.5); return;
    }
    callarFondo(1.5);
    if (!nombre) return;
    const pedido = pedidoFondo;
    cargar(nombre).then((buf) => {
      if (pedido !== pedidoFondo || !parte) return;
      const nodo = ctx.createGain(), t0 = ctx.currentTime;
      nodo.gain.setValueAtTime(0, t0); nodo.gain.linearRampToValueAtTime(vol, t0 + 2); nodo.connect(salida);
      const f = { nombre, nodo, vueltas: [], reloj: 0 };
      fondo = f;
      const largo = buf.duration - 0.1, paso = largo - CRUCE;
      const vuelta = (t) => {
        if (fondo !== f) return;
        const s = ctx.createBufferSource(), g = ctx.createGain();
        s.buffer = buf; s.connect(g); g.connect(nodo);
        g.gain.setValueAtTime(0, t); g.gain.linearRampToValueAtTime(1, t + CRUCE);
        g.gain.setValueAtTime(1, t + paso); g.gain.linearRampToValueAtTime(0, t + largo);
        s.start(t, 0.05, largo);
        f.vueltas.push(s); f.vueltas = f.vueltas.slice(-3);
        programar(t + paso);
      };
      // la siguiente vuelta se programa un poco antes; si la pestaña estuvo en pausa, el reloj del audio también
      const programar = (t) => { f.reloj = setTimeout(() => { if (fondo !== f) return; if (ctx.currentTime > t - 1.2) vuelta(Math.max(t, ctx.currentTime + 0.02)); else programar(t); }, Math.max(200, (t - ctx.currentTime - 1) * 1000)); };
      vuelta(t0 + 0.02);
    }).catch(() => {});
  }

  /* ---- un sonido suelto ---- */
  function tocar(nombre, vol) {
    if (!ctx || ctx.state !== "running") return;
    const de = parte;
    cargar(nombre).then((buf) => {
      if (parte !== de || !ctx) return;
      if (siguienteLibre > ctx.currentTime + 1.7) return;       // quien pasa muy rápido no junta una fila de ruidos atrasados
      if (sonando.length >= 4) { const v = sonando.shift(); try { v.stop(ctx.currentTime + 0.1); } catch (e) {} }
      const s = ctx.createBufferSource(), g = ctx.createGain();
      s.buffer = buf; g.gain.value = vol; s.connect(g); g.connect(salida);
      const t = Math.max(ctx.currentTime, siguienteLibre); siguienteLibre = t + 0.55;       // en orden, no todos a la vez
      s.start(t); sonando.push(s);
      s.onended = () => { sonando = sonando.filter((x) => x !== s); g.disconnect(); };
    }).catch(() => {});
  }

  /* ---- la parte que se está leyendo ---- */
  function abrir(id, bloques) {
    cerrar();
    const d = DATOS[id];
    if (!d || !AC) return;
    const buscar = (texto) => {
      if (!texto) return { el: null, f: 0 };
      const el = bloques.find((b) => b.textContent.includes(texto));
      return el ? { el, f: el.textContent.indexOf(texto) / Math.max(1, el.textContent.length) } : null;
    };
    const armar = (lista) => lista.map(([texto, archivo, vol]) => { const m = buscar(texto); return m && { ...m, archivo, vol }; }).filter(Boolean);
    parte = { id, fondos: armar(d.fondo), efectos: armar(d.efectos), ultimoY: null, fondoActual: null };
  }
  function cerrar() {
    if (!parte) return;
    parte = null;
    if (!ctx) return;
    callarFondo(0.8);
    sonando.forEach((s) => { try { s.stop(ctx.currentTime + 0.15); } catch (e) {} }); sonando = [];
    setTimeout(() => { if (!parte && ctx && ctx.state === "running") ctx.suspend().catch(() => {}); }, 1200);
  }
  // guarda a qué altura de la página queda cada texto (se llama solo cuando cambia el tamaño de la página)
  function medidas() {
    if (!parte) return;
    const sy = window.scrollY;
    [...parte.fondos, ...parte.efectos].forEach((m) => {
      if (!m.el) { m.y = -1; return; }
      const r = m.el.getBoundingClientRect(); m.y = r.top + sy + r.height * m.f;
    });
  }
  // linea: altura de la página por donde van los ojos. Solo cuenta lo que se pasa leyendo, no los saltos.
  function avanzar(linea, alto) {
    if (!parte) return;
    const antes = parte.ultimoY; parte.ultimoY = linea;
    let f = null;
    for (const m of parte.fondos) if (m.y < linea) f = m;
    if (f && f !== parte.fondoActual) { parte.fondoActual = f; if (activo()) ponerFondo(f.archivo, f.vol); }
    // Al empezar desde arriba, lo que ya está en la primera pantalla también suena, uno por uno
    if (antes === null && linea <= alto * 0.65) parte.primeros = parte.efectos.filter((m) => m.y < linea).slice(0, 3);
    if (!activo()) return;
    soltarPrimeros();
    if (antes !== null && linea > antes && linea - antes < alto * 1.2) {
      const nuevos = parte.efectos.filter((m) => m.y >= antes && m.y < linea);
      nuevos.slice(-3).forEach((m) => tocar(m.archivo, m.vol));
    }
    // deja listos los que vienen en la siguiente pantalla y media
    parte.efectos.forEach((m) => { if (m.y >= linea && m.y < linea + alto * 1.5) cargar(m.archivo); });
    parte.fondos.forEach((m) => { if (m.archivo && m.y >= linea && m.y < linea + alto * 1.5) cargar(m.archivo); });
  }
  function soltarPrimeros() {
    const de = parte, lista = (de && de.primeros) || [];
    if (!lista.length) return;
    de.primeros = null;
    lista.forEach((m, i) => setTimeout(() => { if (parte === de && activo()) tocar(m.archivo, m.vol); }, 700 + i * 1600));
  }
  const activo = () => !!(ctx && ctx.state === "running" && volumen > 0);

  // Hay que llamarla desde un toque del lector: los navegadores no dejan sonar nada antes.
  function despertar() {
    if (!parte || !preparar()) return Promise.resolve(false);
    const listo = () => {
      const ok = ctx.state === "running";
      if (ok && parte && parte.fondoActual && !fondo) ponerFondo(parte.fondoActual.archivo, parte.fondoActual.vol);
      if (ok) soltarPrimeros();
      if (avisar) avisar(ok);
      return ok;
    };
    if (ctx.state === "running") return Promise.resolve(listo());
    return Promise.race([ctx.resume().catch(() => {}), new Promise((r) => setTimeout(r, 500))]).then(listo);
  }
  function ponerVolumen(v) {
    volumen = v;
    if (ctx) { const t = ctx.currentTime; salida.gain.cancelScheduledValues(t); salida.gain.setValueAtTime(salida.gain.value, t); salida.gain.linearRampToValueAtTime(v, t + 0.15); }
    if (v > 0 && activo() && parte && parte.fondoActual && !fondo) ponerFondo(parte.fondoActual.archivo, parte.fondoActual.vol);
  }
  document.addEventListener("visibilitychange", () => {
    if (!ctx) return;
    if (document.hidden) ctx.suspend().catch(() => {}); else if (parte) ctx.resume().catch(() => {});
  });
  return { abrir, cerrar, medidas, avanzar, despertar, ponerVolumen, activo, hay: (id) => !!(AC && DATOS[id]), alCambiar: (fn) => { avisar = fn; } };
})();
