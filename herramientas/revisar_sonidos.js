// Revisa que cada texto de datos/sonidos.js exista en el libro y que cada archivo esté en /sonidos.
// Uso (desde la carpeta del repositorio):  node herramientas/revisar_sonidos.js
const fs = require("fs"), path = require("path"), R = path.join(__dirname, "..");
global.window = {};
require(path.join(R, "datos/historia.js")); require(path.join(R, "datos/sonidos.js"));
const plano = (h) => h.replace(/<[^>]+>/g, "").replace(/&lt;/g, "<").replace(/&gt;/g, ">").replace(/&amp;/g, "&");
let mal = 0;
const usados = new Set();
for (const cap of window.DC_HISTORIA.capitulos) for (const p of cap.partes) {
  const bloques = p.html.split(/\n(?=<(?:p|h3|figure)\b)/).map(plano), S = window.DC_SONIDOS[p.id];
  if (!S) { console.log("SIN SONIDOS", p.id); mal++; continue; }
  for (const tipo of ["fondo", "efectos"]) {
    let antes = -1;
    for (const [texto, archivo] of S[tipo]) {
      if (archivo) { usados.add(archivo); if (!fs.existsSync(path.join(R, "sonidos", archivo + ".mp3"))) { console.log("FALTA ARCHIVO", p.id, archivo); mal++; } }
      if (!texto) continue;
      const i = bloques.findIndex((b) => b.includes(texto));
      if (i < 0) { console.log("NO ESTÁ EN EL TEXTO", p.id, texto); mal++; }
      else if (i < antes) { console.log("FUERA DE ORDEN", p.id, texto); mal++; }
      antes = Math.max(antes, i);
    }
  }
  console.log(p.id, S.fondo.length, "fondos,", S.efectos.length, "efectos,", bloques.length, "párrafos");
}
const sobran = fs.readdirSync(path.join(R, "sonidos")).filter((f) => f.endsWith(".mp3") && !usados.has(f.slice(0, -4)));
if (sobran.length) console.log("Sin usar:", sobran.join(", "));
console.log(mal ? mal + " por arreglar" : "Todo en orden");
process.exit(mal ? 1 : 0);
