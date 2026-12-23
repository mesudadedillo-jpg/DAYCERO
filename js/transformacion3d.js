/* ==========================================================
   Transformaciones — la persona se contagia y se levanta infectada (three.js)
   montar(contenedor, op) -> { cargar(op), repetir(), limpiar() }
   op = { humano: "modelos/…_antes.glb", infectado: "modelos/….glb", progreso(f), fase(texto), fin() }
   Se cargan los dos modelos en la misma escena: la persona hace «contagio» (termina agachada), un destello,
   y en su lugar el infectado hace «despertar» (empieza agachado) y se queda en «reposo».
   ========================================================== */
import * as THREE from "three";
import { GLTFLoader } from "three/addons/loaders/GLTFLoader.js";
import { descargarModelo, ponerVista } from "./rutas3d.js";
import { OrbitControls } from "three/addons/controls/OrbitControls.js";
import { RoomEnvironment } from "three/addons/environments/RoomEnvironment.js";
import { MeshoptDecoder } from "three/addons/libs/meshopt_decoder.module.js";
import * as SkeletonUtils from "three/addons/utils/SkeletonUtils.js";

const cache = new Map();

// momentos de la animación «contagio» (4 s) y de «despertar» (3 s), en segundos
const FASES_CONTAGIO = [[0, "Sano"], [0.3, "La mordida"], [0.9, "Mareo"], [1.45, "Fiebre"], [2.45, "Convulsiones"], [3.5, "Muerte clínica"]];
const FASES_DESPERTAR = [[0, "Muerte clínica"], [0.5, "Algo se mueve"], [1.6, "Se levanta"], [2.1, "Despierta"]];

function ultima(fases, t) {
  let txt = fases[0][1];
  for (const [s, x] of fases) if (t >= s) txt = x;
  return txt;
}

export function montar(cont, op) {
  const lienzo = cont.querySelector("canvas");
  const movil = Math.min(screen.width, screen.height) < 700;
  const r = new THREE.WebGLRenderer({ canvas: lienzo, antialias: !movil, alpha: true, powerPreference: "high-performance" });
  r.setPixelRatio(Math.min(devicePixelRatio, movil ? 1.25 : 2));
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
  let enPantalla = true, acumulado = 0;
  const vista = new IntersectionObserver((e) => { enPantalla = e[0].isIntersecting; });
  vista.observe(cont);
  const obs = new ResizeObserver(ajustar);
  obs.observe(cont);
  ajustar();

  const cargador = new GLTFLoader();
  cargador.setMeshoptDecoder(MeshoptDecoder);
  function descargar(url, prog) {
    if (cache.has(url)) return cache.get(url);
    const p = descargarModelo(cargador, url, prog);
    cache.set(url, p);
    p.catch(() => cache.delete(url));
    if (cache.size > 6) cache.delete(cache.keys().next().value);
    return p;
  }

  let vivo = true, turno = 0, opActual = op;
  let H = null, I = null;          // { m: modelo, mix: mezclador, clips }
  let etapa = "", t = 0, faseDicha = "", destello = 0;
  const reloj = new THREE.Clock();

  function preparar(gltf) {
    const m = SkeletonUtils.clone(gltf.scene);
    m.traverse((x) => {
      if (!x.isMesh) return;
      if (x.name.startsWith("fx")) { x.visible = false; return; }   // los efectos de los ataques no van aquí
      x.castShadow = true; x.receiveShadow = true;
    });
    const mix = new THREE.AnimationMixer(m);
    return { m, mix, clips: Object.fromEntries(gltf.animations.map((a) => [a.name, a])) };
  }

  function quitar() {
    for (const X of [H, I]) if (X) { X.mix.stopAllAction(); X.mix.uncacheRoot(X.m); escena.remove(X.m); }
    H = I = null;
  }

  function fase(texto) {
    if (texto === faseDicha) return;
    faseDicha = texto;
    opActual.fase && opActual.fase(texto);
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
    etapa = "contagio"; t = 0; faseDicha = "";
    fase("Sano");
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
    fase("Infectado");
    ctl.autoRotate = true;
    opActual.fin && opActual.fin();
  }

  function encuadrar(m) {
    m.updateMatrixWorld(true);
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
    const mio = ++turno;
    cont.classList.remove("cargado", "error", "destello");
    ponerVista(cont, o.humano);
    const pr = [0, 0];
    const avisar = () => o.progreso && o.progreso((pr[0] + pr[1]) / 2);
    avisar();
    Promise.all([
      descargar(o.humano, (f) => { pr[0] = f; if (mio === turno) avisar(); }),
      descargar(o.infectado, (f) => { pr[1] = f; if (mio === turno) avisar(); })
    ]).then(async ([gh, gi]) => {
      if (!vivo || mio !== turno) return;
      const nh = preparar(gh), ni = preparar(gi);
      try { if (r.compileAsync) { await r.compileAsync(nh.m, cam, escena); await r.compileAsync(ni.m, cam, escena); } } catch (e) { /* sigue */ }
      if (!vivo || mio !== turno) return;
      quitar();
      H = nh; I = ni;
      escena.add(H.m, I.m);
      encuadrar(H.m);
      cont.classList.add("cargado");
      empezar();
    }).catch(() => { if (mio === turno) cont.classList.add("error"); });
  }

  r.setAnimationLoop(() => {
    const dt0 = reloj.getDelta();
    if (!enPantalla || document.hidden) return;
    // en celular, 30 cuadros por segundo
    if (movil) { acumulado += dt0; if (acumulado < 1 / 30) return; }
    const dt = Math.min(movil ? acumulado : dt0, 0.1);
    acumulado = 0;
    if (H) H.mix.update(dt);
    if (I) I.mix.update(dt);
    t += dt;
    if (etapa === "contagio") {
      fase(ultima(FASES_CONTAGIO, t));
      const dur = (H.clips.contagio || { duration: 0 }).duration;
      if (t >= dur + 0.35) cambiar();
    } else if (etapa === "despertar") {
      fase(ultima(FASES_DESPERTAR, t));
      const dur = (I.clips.despertar || { duration: 0 }).duration;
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
