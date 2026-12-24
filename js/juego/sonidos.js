/* ==========================================================
   Sonidos — hechos en el momento con WebAudio, sin archivos: pasos, golpes, gas, ácido, gritos…
   Cada uno suena más bajo mientras más lejos esté de quien escucha.
   ========================================================== */
let A = null, sal = null, sordo = null, ruidoB = null, sinSonido = false;

function abre() {
  if (A) return A;
  const C = window.AudioContext || window.webkitAudioContext;
  if (!C) return null;
  A = new C();
  sal = A.createGain(); sal.gain.value = 0.55;
  sordo = A.createBiquadFilter(); sordo.type = "lowpass"; sordo.frequency.value = 20000;
  const tope = A.createDynamicsCompressor();
  sal.connect(sordo).connect(tope).connect(A.destination);
  ruidoB = A.createBuffer(1, A.sampleRate * 2, A.sampleRate);
  const d = ruidoB.getChannelData(0); for (let i = 0; i < d.length; i++) d[i] = Math.random() * 2 - 1;
  return A;
}

/* una voz: ruido u oscilador -> filtro -> volumen con subida y caída */
function voz(o, vol) {
  const t = A.currentTime + (o.en || 0), g = A.createGain(), f = A.createBiquadFilter();
  const s = o.onda ? A.createOscillator() : A.createBufferSource();
  if (o.onda) { s.type = o.onda; s.frequency.setValueAtTime(o.f0, t); s.frequency.exponentialRampToValueAtTime(Math.max(20, o.f1 || o.f0), t + o.dura); }
  else { s.buffer = ruidoB; s.loop = true; }
  f.type = o.filtro || "bandpass"; f.Q.value = o.Q || 0.8;
  f.frequency.setValueAtTime(o.c0 || 1000, t); f.frequency.exponentialRampToValueAtTime(o.c1 || o.c0 || 1000, t + o.dura);
  g.gain.setValueAtTime(0.0001, t); g.gain.exponentialRampToValueAtTime(Math.max(0.0002, (o.v || 0.5) * vol), t + (o.sube || 0.008)); g.gain.exponentialRampToValueAtTime(0.0001, t + o.dura);
  if (o.tiembla) { const l = A.createOscillator(), k = A.createGain(); l.frequency.value = o.tiembla; k.gain.value = (o.v || 0.5) * vol * 0.5; l.connect(k).connect(g.gain); l.start(t); l.stop(t + o.dura); }
  s.connect(f).connect(g).connect(sal);
  if (o.onda) s.start(t); else s.start(t, Math.random());
  s.stop(t + o.dura + 0.05);
}

const R = () => 0.88 + Math.random() * 0.24;
const HECHOS = {
  paso: () => [{ dura: 0.07, c0: 420 * R(), c1: 180, v: 0.22, filtro: "lowpass" }, { dura: 0.03, c0: 2600 * R(), v: 0.05 }],
  carrera: () => [{ dura: 0.08, c0: 560 * R(), c1: 190, v: 0.36, filtro: "lowpass" }, { dura: 0.03, c0: 2400 * R(), v: 0.08 }],
  arrastre: () => [{ dura: 0.26, c0: 900 * R(), c1: 500, v: 0.10, sube: 0.08 }],
  aire: () => [{ dura: 0.2, c0: 700 * R(), c1: 2300, v: 0.32, Q: 1.4, sube: 0.05 }],
  aire_fuerte: () => [{ dura: 0.3, c0: 380 * R(), c1: 1700, v: 0.5, Q: 1.2, sube: 0.09 }],
  golpe: () => [{ onda: "sine", f0: 150 * R(), f1: 46, dura: 0.16, v: 0.9, filtro: "lowpass", c0: 900 }, { dura: 0.08, c0: 1500 * R(), c1: 500, v: 0.5 }],
  golpe_fuerte: () => [{ onda: "sine", f0: 120 * R(), f1: 34, dura: 0.3, v: 1.1, filtro: "lowpass", c0: 700 }, { dura: 0.14, c0: 1100 * R(), c1: 300, v: 0.75 }, { dura: 0.05, c0: 3200, v: 0.3 }],
  madera: () => [{ onda: "triangle", f0: 190 * R(), f1: 80, dura: 0.12, v: 0.7, filtro: "lowpass", c0: 1400 }, { dura: 0.09, c0: 900 * R(), c1: 400, v: 0.6 }],
  truena: () => [0, 0.05, 0.13, 0.22].map((en) => ({ en, dura: 0.14, c0: 1300 * R(), c1: 300, v: 0.7 })).concat([{ onda: "triangle", f0: 130, f1: 40, dura: 0.4, v: 0.9, filtro: "lowpass", c0: 800 }]),
  metal: () => [410, 623, 988, 1490].map((f, i) => ({ onda: "square", f0: f * R(), dura: 0.28 - i * 0.04, v: 0.10, filtro: "bandpass", c0: f * 1.5, Q: 3 })).concat([{ dura: 0.06, c0: 2600, v: 0.5 }]),
  gas: () => [{ dura: 0.9, c0: 5200, c1: 2600, v: 0.28, Q: 0.5, sube: 0.06 }],
  extintor: () => [{ dura: 0.24, c0: 3400 * R(), c1: 2600, v: 0.36, Q: 0.4, sube: 0.03 }],
  revienta: () => [{ onda: "sine", f0: 90, f1: 28, dura: 0.6, v: 1.2, filtro: "lowpass", c0: 400 }, { dura: 0.9, c0: 2400, c1: 300, v: 0.9, Q: 0.4 }],
  escupe: () => [{ dura: 0.2, c0: 900, c1: 2600, v: 0.5, Q: 2, sube: 0.03 }, { onda: "sawtooth", f0: 160, f1: 70, dura: 0.22, v: 0.3, filtro: "lowpass", c0: 700 }],
  acido: () => [{ dura: 0.8, c0: 6800, c1: 3600, v: 0.22, Q: 0.6, tiembla: 23 }],
  lengua: () => [{ dura: 0.26, c0: 500, c1: 3400, v: 0.6, Q: 2.2, sube: 0.03 }, { onda: "sawtooth", f0: 210, f1: 520, dura: 0.2, v: 0.18, filtro: "lowpass", c0: 1500 }],
  jala: () => [{ dura: 0.18, c0: 620 * R(), c1: 300, v: 0.35, Q: 3, tiembla: 17 }],
  gruñe: () => [{ onda: "sawtooth", f0: 92 * R(), f1: 64, dura: 0.75, v: 0.42, filtro: "bandpass", c0: 520, c1: 330, Q: 1.6, sube: 0.12, tiembla: 27 }, { dura: 0.7, c0: 900, c1: 500, v: 0.10, sube: 0.2 }],
  ataca: () => [{ onda: "sawtooth", f0: 150 * R(), f1: 84, dura: 0.5, v: 0.5, filtro: "bandpass", c0: 900, c1: 480, Q: 1.3, sube: 0.05, tiembla: 33 }, { dura: 0.4, c0: 1700, c1: 700, v: 0.18, sube: 0.06 }],
  grito: () => [{ onda: "sawtooth", f0: 330 * R(), f1: 190, dura: 1.2, v: 0.5, filtro: "bandpass", c0: 1250, c1: 800, Q: 1.8, sube: 0.12, tiembla: 41 }, { onda: "sawtooth", f0: 495, f1: 270, dura: 1.1, v: 0.26, filtro: "bandpass", c0: 2400, c1: 1500, Q: 2, sube: 0.15, tiembla: 37 }, { dura: 1.1, c0: 2800, c1: 1500, v: 0.3, sube: 0.15 }],
  chillido: () => [{ onda: "sawtooth", f0: 900, f1: 1900, dura: 1.3, v: 0.5, filtro: "bandpass", c0: 2600, c1: 4200, Q: 2.2, sube: 0.1, tiembla: 61 }, { onda: "square", f0: 1330, f1: 2700, dura: 1.3, v: 0.2, filtro: "bandpass", c0: 3800, Q: 1.5, sube: 0.1, tiembla: 47 }, { dura: 1.3, c0: 5000, v: 0.4, Q: 0.7, sube: 0.1 }],
  zumbido: () => [{ onda: "sine", f0: 5600, dura: 3.6, v: 0.16, filtro: "lowpass", c0: 9000, sube: 0.05 }],
  dolor: () => [{ onda: "sawtooth", f0: 230 * R(), f1: 130, dura: 0.24, v: 0.34, filtro: "bandpass", c0: 850, c1: 600, Q: 2, sube: 0.02 }],
  latido: () => [{ onda: "sine", f0: 62, f1: 40, dura: 0.14, v: 0.8, filtro: "lowpass", c0: 200 }, { en: 0.2, onda: "sine", f0: 54, f1: 36, dura: 0.16, v: 0.6, filtro: "lowpass", c0: 200 }],
  cura: () => [523, 659, 784].map((f, i) => ({ en: i * 0.09, onda: "sine", f0: f, dura: 0.34, v: 0.24, filtro: "lowpass", c0: 5000 })),
  bark: () => [880, 1320].map((f, i) => ({ en: i * 0.11, onda: "triangle", f0: f, dura: 0.16, v: 0.24, filtro: "lowpass", c0: 6000 })),
  no: () => [{ onda: "square", f0: 150, f1: 110, dura: 0.12, v: 0.14, filtro: "lowpass", c0: 900 }],
  trampa: () => [{ dura: 0.05, c0: 4200, v: 0.8 }, { onda: "square", f0: 700, f1: 420, dura: 0.2, v: 0.2, c0: 1500, Q: 4 }, { onda: "sine", f0: 140, f1: 50, dura: 0.14, v: 0.8, filtro: "lowpass", c0: 600 }],
  chispa: () => [{ dura: 0.12, c0: 5200, c1: 2400, v: 0.4, Q: 1.5, tiembla: 90 }],
  lumbre: () => [{ dura: 0.7, c0: 900, c1: 500, v: 0.3, Q: 0.5, tiembla: 13, sube: 0.1 }]
};

export const sonidos = {
  enciende() { const a = abre(); if (a && a.state === "suspended") a.resume().catch(() => {}); },
  calla(si) { sinSonido = si; if (sal) sal.gain.value = si ? 0 : 0.55; },
  get callado() { return sinSonido; },
  /* lejos = metros a quien escucha */
  suena(n, lejos = 0, v = 1) {
    if (!A || sinSonido || A.state !== "running" || !HECHOS[n]) return;
    const vol = v / (1 + (lejos / 5) * (lejos / 5));
    if (vol < 0.02) return;
    HECHOS[n]().forEach((o) => voz(o, vol));
  },
  /* se queda sordo: todo se oye tapado y con un zumbido */
  ensordece(s) {
    if (!A) return;
    const t = A.currentTime;
    sordo.frequency.cancelScheduledValues(t); sordo.frequency.setValueAtTime(320, t); sordo.frequency.setValueAtTime(320, t + s * 0.6); sordo.frequency.exponentialRampToValueAtTime(20000, t + s);
    HECHOS.zumbido().forEach((o) => { const g = A.createGain(), q = A.createOscillator(); q.frequency.value = o.f0; g.gain.setValueAtTime(0.05, t); g.gain.exponentialRampToValueAtTime(0.0005, t + s); q.connect(g).connect(A.destination); q.start(t); q.stop(t + s); });
  },
  /* el Eco: la voz de alguien que pide ayuda, dicha por el propio teléfono */
  dice(texto, lejos = 0, tono = 0.7) {
    if (sinSonido || !window.speechSynthesis) return;
    try { const u = new SpeechSynthesisUtterance(texto); u.lang = "es-MX"; u.pitch = tono; u.rate = 0.82; u.volume = Math.max(0.1, Math.min(1, 1 / (1 + lejos / 9))); speechSynthesis.speak(u); } catch (e) { /* sin voz */ }
  },
  para() { if (window.speechSynthesis) try { speechSynthesis.cancel(); } catch (e) { /* nada */ } if (A && A.state === "running") A.suspend().catch(() => {}); }
};
