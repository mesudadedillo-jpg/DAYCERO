/* ==========================================================
   Transformaciones — la persona se contagia y se levanta infectada (three.js)
   montar(contenedor, op) -> { cargar(op), repetir(), limpiar() }
   op = { humano: "modelos/…_antes.glb", infectado: "modelos/….glb", piel: "modelos/contagio/….webp", progreso(f), fase(texto, grave), fin(),
          fases: { contagio: [[parte, texto, grave]…], despertar: […], avance: [[parte, cuánto]…] } }   (fases es opcional: quien tiene su propia historia)
   Se cargan los dos modelos en la misma escena: la persona hace «contagio» (termina tirada en el piso), un destello,
   y en su lugar el infectado hace «despertar» (empieza en la misma postura) y se queda en «reposo».
   Mientras dura el contagio, las venas negras y la piel pálida avanzan desde la mordida hacia todo el cuerpo: eso lo trae
   modelos/contagio/<infectado>.webp (color = piel ya infectada; transparencia = en qué momento le llega a cada punto).
   ========================================================== */
import * as THREE from "three";
import { GLTFLoader } from "three/addons/loaders/GLTFLoader.js";
import { conVersion, descargarModelo, nitidez, ponerVista, soltar, suavizar } from "./rutas3d.js";
import { OrbitControls } from "three/addons/controls/OrbitControls.js";
import { RoomEnvironment } from "three/addons/environments/RoomEnvironment.js";
import { MeshoptDecoder } from "three/addons/libs/meshopt_decoder.module.js";
import * as SkeletonUtils from "three/addons/utils/SkeletonUtils.js";

const cache = new Map();

// momentos de «contagio» y de «despertar», como parte de lo que dura cada animación (0 = empieza, 1 = acaba)
const FASES_CONTAGIO = [[0, "Sano"], [0.13, "La mordida"], [0.41, "Mareo"], [0.54, "Fiebre"], [0.76, "Convulsiones"], [0.925, "Muerte clínica"]];
const FASES_DESPERTAR = [[0, "Muerte clínica"], [0.13, "Algo se mueve"], [0.34, "Se levanta"], [0.76, "Despierta"]];
// hasta dónde ha llegado la infección en cada momento: 0 = la herida, 1 = todo el cuerpo
const AVANCE = [[0.135, -0.06], [0.90, 1.12]];
function tramo(puntos, u) {
  if (u <= puntos[0][0]) return puntos[0][1];
  for (let i = 1; i < puntos.length; i++) {
    const [a, x] = puntos[i - 1], [b, y] = puntos[i];
    if (u <= b) return x + (y - x) * (u - a) / (b - a);
  }
  return puntos[puntos.length - 1][1];
}

function ultima(fases, t) {
  let i = 0;
  fases.forEach(([s], k) => { if (t >= s) i = k; });
  return i;
}

export function montar(cont, op) {
  const lienzo = cont.querySelector("canvas");
  const movil = Math.min(screen.width, screen.height) < 700;
  const r = new THREE.WebGLRenderer({ canvas: lienzo, antialias: suavizar, alpha: true, powerPreference: "high-performance" });
  r.setPixelRatio(Math.min(devicePixelRatio, 2));
  r.toneMapping = THREE.ACESFilmicToneMapping;
  r.outputColorSpace = THREE.SRGBColorSpace;
  r.shadowMap.enabled = true;
  r.shadowMap.type = movil ? THREE.PCFShadowMap : THREE.PCFSoftShadowMap;

  const escena = new THREE.Scene();
  const pm = new THREE.PMREMGenerator(r);
  escena.environment = pm.fromScene(new RoomEnvironment(), 0.04).texture;
  const cam = new THREE.PerspectiveCamera(35, 1, 0.1, 100);
  const ctl = new OrbitControls(cam, lienzo);
  ctl.enableDamping = true;
  ctl.maxPolarAngle = Math.PI * 0.495;
  ctl.autoRotateSpeed = 0.5;

  const sol = new THREE.DirectionalLight(0xffffff, 2.2);
  sol.position.set(4, 9, 6);
  sol.castShadow = true;
  sol.shadow.bias = -0.0004;
  sol.shadow.normalBias = 0.03;
  sol.shadow.mapSize.set(1024, 1024);
  Object.assign(sol.shadow.camera, { left: -3, right: 3, top: 3, bottom: -3, far: 30 });
  const contra = new THREE.DirectionalLight(0x9fb8ff, 1.1);
  contra.position.set(-5, 4, -5);
  // luz roja que se enciende con el destello
  const roja = new THREE.PointLight(0xff2030, 0, 6);
  roja.position.set(0, 1.2, 1.2);
  escena.add(sol, contra, roja);
  const piso = new THREE.Mesh(new THREE.PlaneGeometry(60, 60), new THREE.ShadowMaterial({ opacity: 0.5 }));
  piso.rotation.x = -Math.PI / 2;
  piso.receiveShadow = true;
  const rejilla = new THREE.GridHelper(20, 20, 0x4a525c, 0x30363e);
  rejilla.material.transparent = true;
  rejilla.material.opacity = 0.7;
  escena.add(piso, rejilla);

  function ajustar() {
    const w = cont.clientWidth, h = cont.clientHeight;
    if (!w || !h) return;
    r.setSize(w, h, false);
    cam.aspect = w / h;
    cam.updateProjectionMatrix();
  }
  let enPantalla = true;
  const vista = new IntersectionObserver((e) => { enPantalla = e[0].isIntersecting; });
  vista.observe(cont);
  const obs = new ResizeObserver(ajustar);
  obs.observe(cont);
  const nitido = nitidez(r, movil, ajustar);
  nitido.aplica(false);

  const cargador = new GLTFLoader();
  cargador.setMeshoptDecoder(MeshoptDecoder);
  function descargar(url, prog) {
    if (cache.has(url)) return cache.get(url);
    const p = descargarModelo(cargador, url, prog);
    cache.set(url, p);
    p.catch(() => cache.delete(url));
    if (cache.size > 6) { const [vieja, q] = cache.entries().next().value; cache.delete(vieja); q.then(soltar).catch(() => {}); }
    return p;
  }

  let vivo = true, turno = 0, opActual = op;
  let H = null, I = null;          // { m: modelo, mix: mezclador, clips }
  let etapa = "", t = 0, faseDicha = "", destello = 0;
  let FC = FASES_CONTAGIO, FD = FASES_DESPERTAR, puntos = AVANCE;     // los momentos de la pareja que se está viendo
  const reloj = new THREE.Clock();

  // la imagen de la piel infectada; si no está, el contagio se ve igual pero sin venas
  const cargadorT = new THREE.TextureLoader();
  function descargarPiel(url) {
    if (!url) return Promise.resolve(null);
    return cargadorT.loadAsync(conVersion(url)).then((x) => { x.flipY = false; x.colorSpace = THREE.SRGBColorSpace; x.anisotropy = 4; return x; }).catch(() => null);
  }
  const avance = { value: -0.2 };            // por dónde va la infección: 0 = la mordida, 1 = todo el cuerpo
  function infectable(mat, piel) {
    const m = mat.clone();
    m.onBeforeCompile = (sh) => {
      sh.uniforms.pielInfectada = { value: piel }; sh.uniforms.avance = avance;
      sh.fragmentShader = "uniform sampler2D pielInfectada;\nuniform float avance;\n" + sh.fragmentShader.replace("#include <map_fragment>", `#include <map_fragment>
        vec4 pI = texture2D( pielInfectada, vMapUv );
        float llega = ( pI.a - 0.35 ) / 0.65;
        float yaPaso = smoothstep( llega - 0.02, llega + 0.10, avance );
        float orilla = smoothstep( llega - 0.05, llega + 0.01, avance ) * ( 1.0 - smoothstep( llega + 0.03, llega + 0.16, avance ) );
        diffuseColor.rgb = mix( diffuseColor.rgb, pI.rgb, yaPaso );
        diffuseColor.rgb *= mix( vec3( 1.0 ), vec3( 0.80, 0.52, 0.55 ), orilla * 0.55 );`);
    };
    m.customProgramCacheKey = () => "infectable";
    return m;
  }

  function preparar(gltf, piel) {
    const m = SkeletonUtils.clone(gltf.scene);
    m.traverse((x) => {
      if (!x.isMesh) return;
      if (x.name.startsWith("fx")) { x.visible = false; return; }   // los efectos de los ataques no van aquí
      x.castShadow = true; x.receiveShadow = true;
      if (piel && x.material.map && !/pelo|vidrio/.test(x.material.name + x.name)) x.material = infectable(x.material, piel);
    });
    const mix = new THREE.AnimationMixer(m);
    return { m, mix, clips: Object.fromEntries(gltf.animations.map((a) => [a.name, a])), pecho: m.getObjectByName("UpperTorso") };
  }

  function quitar() {
    for (const X of [H, I]) if (X) { X.mix.stopAllAction(); X.mix.uncacheRoot(X.m); escena.remove(X.m); }
    H = I = null;
  }

  function decir(texto, grave) {
    if (texto === faseDicha) return;
    faseDicha = texto;
    opActual.fase && opActual.fase(texto, !!grave);
  }
  // el letrero se pone rojo a partir del momento número `desde`, o donde la propia lista lo diga
  function fase(lista, i, desde) {
    const [, texto, grave] = lista[i];
    decir(texto, grave === undefined ? i >= desde : grave);
  }

  function tocar(X, nombre, unaVez) {
    const clip = X.clips[nombre] || X.clips.reposo;
    if (!clip) return null;
    X.mix.stopAllAction();
    const a = X.mix.clipAction(clip).reset();
    if (unaVez) { a.setLoop(THREE.LoopOnce, 1); a.clampWhenFinished = true; }
    a.play();
    return a;
  }

  function empezar() {
    if (!H || !I) return;
    H.m.visible = true; I.m.visible = false;
    tocar(H, "contagio", true);
    etapa = "contagio"; t = 0; faseDicha = ""; avance.value = tramo(puntos, 0);
    fase(FC, 0, 3);
  }

  function cambiar() {
    // destello: la persona desaparece y en su lugar queda el infectado, agachado en la misma pose
    destello = 1;
    cont.classList.remove("destello"); void cont.offsetWidth; cont.classList.add("destello");
    H.m.visible = false; I.m.visible = true;
    tocar(I, "despertar", true);
    etapa = "despertar"; t = 0;
  }

  function quedarse() {
    const a = tocar(I, "reposo", false);
    if (a) a.fadeIn(0.4);
    etapa = "reposo";
    decir("Infectado", true);
    ctl.autoRotate = true;
    opActual.fin && opActual.fin();
  }

  // la cámara baja y se corre con el cuerpo cuando cae, sin quitarle el giro a quien la esté moviendo
  const dePie = new THREE.Vector3(), corrido = new THREE.Vector3(), donde = new THREE.Vector3();
  function seguir(dt) {
    const X = H && H.m.visible ? H : I;
    if (!X || !X.pecho) return;
    X.pecho.getWorldPosition(donde).sub(dePie);
    donde.set(donde.x * 0.7, donde.y * 0.78, donde.z * 0.7).sub(corrido).multiplyScalar(1 - Math.exp(-3 * dt));
    corrido.add(donde); ctl.target.add(donde); cam.position.add(donde);
  }

  function encuadrar(m) {
    m.updateMatrixWorld(true);
    const p = m.getObjectByName("UpperTorso");
    corrido.set(0, 0, 0);
    if (p) p.getWorldPosition(dePie);
    const caja = new THREE.Box3();
    m.traverse((x) => { if (x.isMesh && x.visible) caja.expandByObject(x); });
    const tam = caja.getSize(new THREE.Vector3()), c = caja.getCenter(new THREE.Vector3());
    const d = Math.max(tam.y * 0.9, tam.x, tam.z) * (cont.clientWidth < 600 ? 2.1 : 1.6);
    // de frente y un poco de lado: las personas miran hacia +Z
    cam.position.set(c.x + d * 0.5, c.y + d * 0.18, c.z + d * 0.95);
    ctl.target.copy(c);
    ctl.minDistance = d * 0.3;
    ctl.maxDistance = d * 3;
    ctl.autoRotate = false;
    ctl.update();
  }

  function cargar(o) {
    opActual = o;
    const f0 = o.fases || {};
    FC = f0.contagio || FASES_CONTAGIO; FD = f0.despertar || FASES_DESPERTAR; puntos = f0.avance || AVANCE;
    const mio = ++turno;
    cont.classList.remove("cargado", "error", "destello");
    ponerVista(cont, o.humano);
    const pr = [0, 0];
    const avisar = () => o.progreso && o.progreso((pr[0] + pr[1]) / 2);
    avisar();
    Promise.all([
      descargar(o.humano, (f) => { pr[0] = f; if (mio === turno) avisar(); }),
      descargar(o.infectado, (f) => { pr[1] = f; if (mio === turno) avisar(); }),
      descargarPiel(o.piel)
    ]).then(async ([gh, gi, piel]) => {
      if (!vivo || mio !== turno) return;
      const nh = preparar(gh, piel), ni = preparar(gi);
      try { if (r.compileAsync) { await r.compileAsync(nh.m, cam, escena); await r.compileAsync(ni.m, cam, escena); } } catch (e) { /* sigue */ }
      if (!vivo || mio !== turno) return;
      quitar();
      H = nh; I = ni;
      escena.add(H.m, I.m);
      encuadrar(H.m);
      cont.classList.add("cargado");
      nitido.espera(1500);
      empezar();
    }).catch(() => { if (mio === turno) cont.classList.add("error"); });
  }

  r.setAnimationLoop(() => {
    const dt0 = reloj.getDelta();
    if (!enPantalla || document.hidden) return;
    // en celular, 30 cuadros por segundo
    const dt = nitido.toca(dt0);
    if (!dt) return;
    if (H) H.mix.update(dt);
    if (I) I.mix.update(dt);
    seguir(dt);
    t += dt;
    if (etapa === "contagio") {
      const dur = (H.clips.contagio || { duration: 0 }).duration, u = t / (dur || 1);
      fase(FC, ultima(FC, u), 3);
      avance.value = tramo(puntos, u);
      if (t >= dur + 0.35) cambiar();
    } else if (etapa === "despertar") {
      const dur = (I.clips.despertar || { duration: 0 }).duration;
      fase(FD, ultima(FD, t / (dur || 1)), 0);
      if (t >= dur) quedarse();
    }
    // la luz roja del destello se apaga sola
    destello = Math.max(0, destello - dt * 0.9);
    roja.intensity = destello * 25;
    ctl.update();
    r.render(escena, cam);
  });

  const api = {
    cargar,
    repetir() { if (H && I) { encuadrar(H.m); empezar(); } },
    limpiar() {
      vivo = false; turno++;
      r.setAnimationLoop(null);
      obs.disconnect();
      vista.disconnect();
      ctl.dispose();
      quitar();
      pm.dispose();
      r.dispose();
    }
  };
  cargar(op);
  return api;
}
