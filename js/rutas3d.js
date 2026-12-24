/* ==========================================================
   Rutas de los modelos 3D
   - En celular (o con datos lentos o ahorro de datos) se baja la versión ligera de modelos/movil/:
     texturas chicas, menos polígonos y sin relieve en los escenarios. Si no existe, se usa la original.
   - Cada modelo tiene una imagen fija en img/vistas/ que se ve mientras el 3D descarga.
   Los modelos sellados (urlSellada) llegan como blob: y se dejan como están.
   - nitidez(): con cuántos puntos se dibuja. Empieza alta y baja sola si el equipo no alcanza.
   ========================================================== */
const red = navigator.connection || {};
export const ligero = Math.min(screen.width, screen.height) < 700 || !!red.saveData || /2g|3g/.test(red.effectiveType || "");

/* Al cambiar modelos se sube este número: así cada navegador baja el nuevo y no el que tenía guardado (se guardan un día). */
const VERSION = "2026-12-24.4";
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

/* ---------- nitidez ----------
   Los visores empiezan dibujando a dos puntos por píxel. Si el equipo no alcanza a hacer los cuadros a tiempo, se baja un
   escalón (y así hasta que alcance); el escalón se recuerda mientras dure la visita. Antes en celular siempre se dibujaba
   a 1.25 y sin suavizar orillas, y las caras se veían borrosas. */
const ESCALONES = [2, 1.6, 1.25, 1], RITMO = 1 / 30 - 0.004;      // 30 cuadros por segundo; el margen evita saltarse un cuadro de más
let escalon = 0;
try { escalon = Math.min(ESCALONES.length - 1, Number(sessionStorage.getItem("nitidez3d")) || 0); } catch (e) { /* sin memoria */ }
export const suavizar = escalon < 2;
export function nitidez(r, movil, ajustar) {
  let grande = false, n = 0, suma = 0, junto = 0, gracia = performance.now() + 2500;
  const api = {
    /* grande = escenario de decenas de metros: ahí se dibuja con menos puntos */
    aplica(g) {
      grande = !!g;
      const q = ESCALONES[escalon];
      r.setPixelRatio(Math.min(devicePixelRatio, grande ? Math.max(1, q * (movil ? 0.75 : 0.65)) : q));
      ajustar();
    },
    /* al cargar algo nuevo no se mide: subir texturas siempre tarda */
    espera(ms) { gracia = performance.now() + ms; n = suma = 0; },
    /* dt = segundos desde la vuelta anterior; regresa cuánto avanzar, o 0 si a este cuadro no le toca dibujarse */
    toca(dt) {
      junto += dt;
      const lento = grande || movil;
      if (lento && junto < RITMO) return 0;
      const pasó = junto; junto = 0;
      if (performance.now() > gracia && pasó < 0.4) {
        suma += pasó;
        if (++n >= 45) {
          const prom = suma / n; n = suma = 0;
          if (prom > (lento ? 0.043 : 0.026) && escalon < ESCALONES.length - 1) {
            escalon++;
            try { sessionStorage.setItem("nitidez3d", String(escalon)); } catch (e) { /* sin memoria */ }
            api.aplica(grande); api.espera(900);
          }
        }
      }
      return Math.min(pasó, 0.1);
    }
  };
  return api;
}

/* suelta de la tarjeta de video lo de un modelo que ya salió de la memoria (si alguien lo sigue mostrando, se vuelve a subir solo) */
export function soltar(gltf) {
  gltf.scene.traverse((x) => {
    if (!x.isMesh) return;
    x.geometry.dispose();
    [].concat(x.material).forEach((m) => { Object.values(m).forEach((t) => { if (t && t.isTexture) t.dispose(); }); m.dispose(); });
  });
}
