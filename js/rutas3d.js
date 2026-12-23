/* ==========================================================
   Rutas de los modelos 3D
   - En celular (o con datos lentos o ahorro de datos) se baja la versión ligera de modelos/movil/:
     texturas chicas, menos polígonos y sin relieve en los escenarios. Si no existe, se usa la original.
   - Cada modelo tiene una imagen fija en img/vistas/ que se ve mientras el 3D descarga.
   Los modelos sellados (urlSellada) llegan como blob: y se dejan como están.
   ========================================================== */
const red = navigator.connection || {};
export const ligero = Math.min(screen.width, screen.height) < 700 || !!red.saveData || /2g|3g/.test(red.effectiveType || "");

const propio = (url) => typeof url === "string" && url.startsWith("modelos/") && !url.startsWith("modelos/sellado/") && !url.startsWith("modelos/movil/");

export function rutaLigera(url) {
  return ligero && propio(url) ? "modelos/movil/" + url.slice(8) : null;
}

export function vistaPrevia(url) {
  return propio(url) ? "img/vistas/" + url.slice(8).replace(/\.glb$/, ".webp") : null;
}

/* pone la imagen fija detrás del aviso de carga (se esconde sola con la clase «cargado») */
export function ponerVista(cont, url) {
  const v = vistaPrevia(url);
  if (v) { cont.style.setProperty("--vista", `url("${v}")`); cont.classList.add("con-vista"); }
  else { cont.style.removeProperty("--vista"); cont.classList.remove("con-vista"); }
}

/* baja primero la ligera (si toca) y, si falla, la original; con mala señal se reintenta */
export function descargarModelo(cargador, url, progreso) {
  const prog = (ev) => { if (ev.total && progreso) progreso(ev.loaded / ev.total); };
  const bajar = (u) => new Promise((ok, mal) => cargador.load(u, ok, prog, mal));
  const conReintento = (u, quedan) => bajar(u)
    .catch((e) => quedan > 0 ? new Promise((r) => setTimeout(r, 1500)).then(() => conReintento(u, quedan - 1)) : Promise.reject(e));
  const ligera = rutaLigera(url);
  return ligera ? bajar(ligera).catch(() => conReintento(url, 2)) : conReintento(url, 2);
}

/* empieza a bajar el modelo mientras todavía carga el código 3D (el visor lo toma de la precarga) */
export function precargar(url) {
  if (!propio(url)) return;
  const href = rutaLigera(url) || url;
  if (document.querySelector(`link[rel="preload"][href="${href}"]`)) return;
  const l = document.createElement("link");
  l.rel = "preload"; l.as = "fetch"; l.crossOrigin = "anonymous"; l.href = href;
  document.head.appendChild(l);
  setTimeout(() => l.remove(), 60000);
}
