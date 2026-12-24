/* ==========================================================
   Rutas de los modelos 3D
   - En celular (o con datos lentos o ahorro de datos) se baja la versión ligera de modelos/movil/:
     texturas chicas, menos polígonos y sin relieve en los escenarios. Si no existe, se usa la original.
   - Cada modelo tiene una imagen fija en img/vistas/ que se ve mientras el 3D descarga.
   Los modelos sellados (urlSellada) llegan como blob: y se dejan como están.
   ========================================================== */
const red = navigator.connection || {};
export const ligero = Math.min(screen.width, screen.height) < 700 || !!red.saveData || /2g|3g/.test(red.effectiveType || "");

/* Al cambiar modelos se sube este número: así cada navegador baja el nuevo y no el que tenía guardado (se guardan un día). */
const VERSION = "2026-12-23.14";
const nueva = (u) => `${u}?v=${VERSION}`;

const propio = (url) => typeof url === "string" && url.startsWith("modelos/") && !url.startsWith("modelos/sellado/") && !url.startsWith("modelos/movil/");

export function rutaLigera(url) {
  return ligero && propio(url) ? nueva("modelos/movil/" + url.slice(8)) : null;
}

/* la misma dirección con el número de versión, para otras cosas que cuelgan de modelos/ (texturas sueltas) */
export function conVersion(url) { return nueva(url); }

export function vistaPrevia(url) {
  return propio(url) ? nueva("img/vistas/" + url.slice(8).replace(/\.glb$/, ".webp")) : null;
}

/* pone la imagen fija detrás del aviso de carga (se esconde sola con la clase «cargado»).
   La dirección va completa: dentro de una variable de CSS, una relativa se buscaría en la carpeta css/. */
export function ponerVista(cont, url) {
  const v = vistaPrevia(url);
  if (v) { cont.style.setProperty("--vista", `url("${new URL(v, document.baseURI).href}")`); cont.classList.add("con-vista"); }
  else { cont.style.removeProperty("--vista"); cont.classList.remove("con-vista"); }
}

/* baja primero la ligera (si toca) y, si falla, la original; con mala señal se reintenta */
export function descargarModelo(cargador, url, progreso) {
  const prog = (ev) => { if (ev.total && progreso) progreso(ev.loaded / ev.total); };
  const bajar = (u) => new Promise((ok, mal) => cargador.load(u, ok, prog, mal));
  const conReintento = (u, quedan) => bajar(u)
    .catch((e) => quedan > 0 ? new Promise((r) => setTimeout(r, 1500)).then(() => conReintento(u, quedan - 1)) : Promise.reject(e));
  const ligera = rutaLigera(url), original = propio(url) ? nueva(url) : url;
  return ligera ? bajar(ligera).catch(() => conReintento(original, 2)) : conReintento(original, 2);
}

/* empieza a bajar el modelo mientras todavía carga el código 3D (el visor lo toma de la precarga) */
export function precargar(url) {
  if (!propio(url)) return;
  const href = rutaLigera(url) || nueva(url);
  if (document.querySelector(`link[rel="preload"][href="${href}"]`)) return;
  const l = document.createElement("link");
  l.rel = "preload"; l.as = "fetch"; l.crossOrigin = "anonymous"; l.href = href;
  document.head.appendChild(l);
  setTimeout(() => l.remove(), 60000);
}
