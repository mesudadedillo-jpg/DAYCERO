/* ==========================================================
   Taller 3D — visor de modelos (three.js)
   montar(contenedor, op) -> { cargar(op), animar(nombre), poblar(lista), girar(si), limpiar() }
   El visor se crea una sola vez y se reutiliza: al elegir otro modelo solo cambia el modelo (no la página).
   Arrastra para girar · pellizca o rueda para acercar · dos dedos para mover
   ========================================================== */
import * as THREE from "three";
import { GLTFLoader } from "three/addons/loaders/GLTFLoader.js";
import { OrbitControls } from "three/addons/controls/OrbitControls.js";
import { RoomEnvironment } from "three/addons/environments/RoomEnvironment.js";
import { MeshoptDecoder } from "three/addons/libs/meshopt_decoder.module.js";
import * as SkeletonUtils from "three/addons/utils/SkeletonUtils.js";
import { descargarModelo, ponerVista } from "./rutas3d.js";

// la descompresión de las mallas va en hilos aparte: la página no se traba mientras carga un modelo
try { if (MeshoptDecoder.useWorkers) MeshoptDecoder.useWorkers(Math.min(4, Math.max(1, (navigator.hardwareConcurrency || 2) - 1))); } catch (e) { /* sin hilos */ }

const cache = new Map();            // modelos ya descargados: volver a uno es instantáneo
const MAX_CACHE = 6;

export function montar(cont, op) {
  const lienzo = cont.querySelector("canvas");
  const movil = Math.min(screen.width, screen.height) < 700;
  const r = new THREE.WebGLRenderer({ canvas: lienzo, antialias: !movil, alpha: true, powerPreference: "high-performance" });
  r.setPixelRatio(Math.min(devicePixelRatio, movil ? 1.25 : 2));
  r.toneMapping = THREE.ACESFilmicToneMapping;
  r.outputColorSpace = THREE.SRGBColorSpace;
  r.shadowMap.enabled = true;
  r.shadowMap.type = movil ? THREE.PCFShadowMap : THREE.PCFSoftShadowMap;   // la sombra suave cuesta mucho en celular

  const escena = new THREE.Scene();
  const pm = new THREE.PMREMGenerator(r);
  escena.environment = pm.fromScene(new RoomEnvironment(), 0.04).texture;
  const cam = new THREE.PerspectiveCamera(35, 1, 0.1, 300);
  const ctl = new OrbitControls(cam, lienzo);
  ctl.enableDamping = true;
  ctl.maxPolarAngle = Math.PI * 0.495; // no pasar debajo del piso
  ctl.autoRotate = true;
  ctl.autoRotateSpeed = 0.6;
  ctl.addEventListener("start", () => { ctl.autoRotate = false; });

  const sol = new THREE.DirectionalLight(0xffffff, 2.2);
  sol.position.set(6, 12, 5);
  sol.castShadow = true;
  sol.shadow.bias = -0.0004;
  sol.shadow.normalBias = 0.03;
  sol.shadow.mapSize.set(movil ? 1024 : 2048, movil ? 1024 : 2048);
  Object.assign(sol.shadow.camera, { left: -10, right: 10, top: 10, bottom: -10, far: 40 });
  const contra = new THREE.DirectionalLight(0x9fb8ff, 1.1);
  contra.position.set(-6, 4, -5);
  escena.add(sol, contra);
  const piso = new THREE.Mesh(new THREE.PlaneGeometry(200, 200), new THREE.ShadowMaterial({ opacity: 0.5 }));
  piso.rotation.x = -Math.PI / 2;
  piso.receiveShadow = true;
  const rejilla = new THREE.GridHelper(60, 60, 0x4a525c, 0x30363e);
  rejilla.material.transparent = true;
  rejilla.material.opacity = 0.7;
  escena.add(piso, rejilla);

  let mezclador = null, accion = null, velocidad = 0, vivo = true, celda = 1, eje = "z", grande = false, acumulado = 0;
  let modelo = null, clips = {}, turno = 0, opActual = op, pausa = 0;
  // estas se ven una sola vez: se quedan un momento en el último cuadro y luego vuelven a empezar
  const UNA_VEZ = /^(morir|contagio|despertar)$/;
  const reloj = new THREE.Clock();

  function ajustar() {
    const w = cont.clientWidth, h = cont.clientHeight;
    if (!w || !h) return;
    r.setSize(w, h, false);
    cam.aspect = w / h;
    cam.updateProjectionMatrix();
  }
  const obs = new ResizeObserver(ajustar);
  obs.observe(cont);
  ajustar();
  // si el visor no se ve (se bajó la página o cambió de pestaña) no se dibuja nada
  let enPantalla = true;
  const vista = new IntersectionObserver((e) => { enPantalla = e[0].isIntersecting; });
  vista.observe(cont);

  const cargador = new GLTFLoader();
  cargador.setMeshoptDecoder(MeshoptDecoder);

  function descargar(url, progreso) {
    if (cache.has(url)) return cache.get(url);
    // en celular baja la versión ligera; con mala señal se reintenta antes de dar error
    const p = descargarModelo(cargador, url, progreso);
    cache.set(url, p);
    p.catch(() => cache.delete(url));
    if (cache.size > MAX_CACHE) cache.delete(cache.keys().next().value);
    return p;
  }

  function quitarModelo() {
    clearTimeout(pausa);
    if (!modelo) return;
    if (mezclador) { mezclador.stopAllAction(); mezclador.uncacheRoot(modelo); }
    escena.remove(modelo);
    modelo = null; mezclador = null; accion = null; clips = {}; velocidad = 0;
  }

  /* gente dentro de un escenario. lista: [{ archivo, anim, en: [x, y, z], gira (grados), sombra }] */
  let gente = null, manchita = null;
  function quitarGente() {
    if (!gente) return;
    gente.mezcladores.forEach((m) => m.stopAllAction());
    escena.remove(gente.grupo);
    gente = null;
  }
  // en los escenarios no hay sombras en tiempo real: una mancha suave debajo de cada quien los asienta en el piso
  function sombraDePiso() {
    if (!manchita) {
      const c = document.createElement("canvas"); c.width = c.height = 64;
      const x = c.getContext("2d"), g = x.createRadialGradient(32, 32, 2, 32, 32, 31);
      g.addColorStop(0, "rgba(0,0,0,.62)"); g.addColorStop(0.55, "rgba(0,0,0,.30)"); g.addColorStop(1, "rgba(0,0,0,0)");
      x.fillStyle = g; x.fillRect(0, 0, 64, 64);
      manchita = new THREE.MeshBasicMaterial({ map: new THREE.CanvasTexture(c), transparent: true, depthWrite: false, polygonOffset: true, polygonOffsetFactor: -4, polygonOffsetUnits: -4 });
    }
    const m = new THREE.Mesh(new THREE.PlaneGeometry(1.25, 1.25), manchita);
    m.rotation.x = -Math.PI / 2; m.position.y = 0.012;
    return m;
  }
  function poblar(lista) {
    quitarGente();
    if (!lista || !lista.length) return Promise.resolve();
    const mio = turno, g = { grupo: new THREE.Group(), mezcladores: [] };
    gente = g; escena.add(g.grupo);
    return Promise.all([...new Set(lista.map((p) => p.archivo))].map((url) => descargar(url).then((gltf) => {
      if (!vivo || gente !== g || mio !== turno) return;
      lista.filter((p) => p.archivo === url).forEach((p, i) => {
        const cuerpo = SkeletonUtils.clone(gltf.scene), caja = new THREE.Group();
        cuerpo.traverse((x) => { if (x.isMesh) { x.castShadow = false; if (x.name.startsWith("fx") || x.isSkinnedMesh) x.frustumCulled = false; } });
        caja.position.fromArray(p.en); caja.rotation.y = THREE.MathUtils.degToRad(p.gira || 0);
        caja.add(cuerpo); if (p.sombra !== false) caja.add(sombraDePiso());
        g.grupo.add(caja);
        const clip = gltf.animations.find((a) => a.name === p.anim) || gltf.animations.find((a) => a.name === "reposo");
        if (!clip) return;
        const mz = new THREE.AnimationMixer(cuerpo);
        mz.clipAction(clip).play(); mz.setTime(clip.duration * ((i * 0.37 + p.en[0] * 0.13 + 7) % 1));     // que no se muevan todos igual
        g.mezcladores.push(mz);
      });
    })));
  }

  function cargar(o) {
    opActual = o;
    const mio = ++turno;
    eje = o.avance === "x" ? "x" : "z";
    cont.classList.remove("cargado", "error");
    ponerVista(cont, o.archivo);
    o.progreso && o.progreso(0);
    descargar(o.archivo, (f) => { if (mio === turno && o.progreso) o.progreso(f); }).then(async (gltf) => {
      if (!vivo || mio !== turno) return;
      // cada visita usa su propia copia (el modelo descargado se queda guardado para volver rápido)
      const m = SkeletonUtils.clone(gltf.scene);
      // los escenarios (salones, edificio, campus) miden decenas de metros: ahí las sombras en tiempo real
      // no se notan y duplican el trabajo de cada cuadro, así que se apagan y se dibuja a menor resolución
      const tamTotal = new THREE.Box3().setFromObject(m).getSize(new THREE.Vector3());
      grande = Math.max(tamTotal.x, tamTotal.z) > 12;
      // los escenarios chicos (escaleras, baño, cuarto de Zet) también traen su sombra dibujada: una segunda encima deja rayas en el piso
      const pintado = grande || !!o.escenario;
      sol.castShadow = !pintado;
      piso.visible = !pintado;
      // los escenarios llevan su luz de sábado nublado ya calculada: aquí solo se acompaña con luz pareja y sin tinte azul
      sol.intensity = pintado ? 2.0 : 2.2;
      contra.color.set(pintado ? 0xe6ebf0 : 0x9fb8ff);
      r.setPixelRatio(Math.min(devicePixelRatio, grande ? (movil ? 1 : 1.25) : (movil ? 1.25 : 2)));
      ajustar();
      m.traverse((x) => {
        if (!x.isMesh) return;
        if (x.name.startsWith("fx")) { x.frustumCulled = false; x.castShadow = false; return; }   // efectos de los ataques
        x.castShadow = !pintado; x.receiveShadow = !pintado;
      });
      if (grande && !gltf.animations.length) {
        // nada se mueve: las matrices se calculan una vez y no en cada cuadro
        m.updateMatrixWorld(true);
        m.traverse((x) => { x.matrixAutoUpdate = false; });
      }
      if (o.ocultar && o.ocultar.length) m.traverse((x) => { if (o.ocultar.some((p) => x.name.startsWith(p))) x.visible = false; });
      // sombreadores y texturas se preparan antes de mostrarlo: así no se congela el primer cuadro
      try { if (r.compileAsync) await r.compileAsync(m, cam, escena); } catch (e) { /* sigue normal */ }
      if (!vivo || mio !== turno) return;
      quitarModelo(); quitarGente();
      modelo = m;
      escena.add(m);
      encuadrar(m, o);
      mezclador = new THREE.AnimationMixer(m);
      mezclador.addEventListener("finished", (e) => {
        if (e.action !== accion) return;
        clearTimeout(pausa);
        pausa = setTimeout(() => { if (vivo && mio === turno && e.action === accion) accion.reset().play(); }, 1800);
      });
      clips = Object.fromEntries(gltf.animations.map((a) => [a.name, a]));
      o.listo && o.listo(gltf.animations.map((a) => a.name));
      if (o.inicial) api.animar(o.inicial);
      cont.classList.add("cargado");
    }).catch(() => { if (mio === turno) cont.classList.add("error"); });
  }

  function encuadrar(m, o) {
    // encuadre: sin los efectos (en la pose de reposo están en la cadera a tamaño completo)
    m.updateMatrixWorld(true);
    const caja = new THREE.Box3();
    m.traverse((x) => { if (x.isMesh && !x.name.startsWith("fx") && x.visible) caja.expandByObject(x); });
    if (caja.isEmpty()) caja.setFromObject(m);
    const tam = caja.getSize(new THREE.Vector3()), c = caja.getCenter(new THREE.Vector3());
    const d = Math.max(tam.x, tam.y * 0.9, tam.z) * (cont.clientWidth < 600 ? 1.9 : 1.35) * (o.zoom || 1);
    // en modelos grandes (camión, Arañoide) los bloques del piso son más grandes para que se vea cómo avanzan
    celda = Math.max(1, Math.round(Math.max(tam.x, tam.z) / 5));
    rejilla.scale.set(celda, 1, celda);
    rejilla.material.opacity = celda > 1 ? 0.95 : 0.7;
    // en un escenario la cuadrícula queda por debajo de todo: a ras del piso se veía como rayas negras cruzando los cuartos
    rejilla.position.set(0, o.escenario ? caja.min.y - 0.08 : 0, 0);
    cam.position.set(c.x + d * 0.75, c.y + d * (o.alto || 0.42), c.z + d * 0.8);
    ctl.target.copy(c);
    // escenarios grandes: el corte lejano alcanza a todo el campus y el cercano se aleja para que las manchas y rayas del piso no parpadeen
    cam.near = Math.max(0.1, Math.min(d * 0.008, 1.5));
    cam.far = Math.max(300, d * 4);
    cam.updateProjectionMatrix();
    ctl.minDistance = d * 0.25;
    ctl.maxDistance = d * 3;
    ctl.autoRotate = true;
    ctl.update();
  }

  r.setAnimationLoop(() => {
    const dt0 = reloj.getDelta();
    if (!enPantalla || document.hidden) return;
    // escenarios grandes (y todo en celular): 30 cuadros por segundo bastan y no calientan el teléfono
    if (grande || movil) { acumulado += dt0; if (acumulado < 1 / 30) return; }
    const dt = Math.min(grande || movil ? acumulado : dt0, 0.1);
    acumulado = 0;
    if (mezclador) mezclador.update(dt);
    if (gente) for (const m of gente.mezcladores) m.update(dt);
    // el piso corre como cinta hacia atrás del modelo: las personas miran hacia +Z; el Arañoide y el camión, hacia +X
    rejilla.position[eje] = (rejilla.position[eje] - velocidad * dt) % celda;
    ctl.update();
    r.render(escena, cam);
  });

  const api = {
    cargar,
    poblar,
    animar(nombre) {
      const clip = clips[nombre];
      if (!clip || !mezclador) return;
      clearTimeout(pausa);
      const nueva = mezclador.clipAction(clip), sola = UNA_VEZ.test(nombre);
      if (accion && accion !== nueva) accion.fadeOut(0.25);
      nueva.setLoop(sola ? THREE.LoopOnce : THREE.LoopRepeat, Infinity);
      nueva.clampWhenFinished = sola;
      accion = nueva.reset().fadeIn(0.25).play();
      velocidad = (opActual.velocidades && opActual.velocidades[nombre]) || 0;
    },
    girar(si) { ctl.autoRotate = si; },
    limpiar() {
      vivo = false;
      turno++;
      r.setAnimationLoop(null);
      obs.disconnect();
      vista.disconnect();
      ctl.dispose();
      quitarModelo(); quitarGente();
      pm.dispose();
      r.dispose();
    }
  };
  cargar(op);
  return api;
}
