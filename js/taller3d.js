/* ==========================================================
   Taller 3D — visor de modelos (three.js)
   montar(contenedor, op) -> { cargar(op), animar(nombre), poblar(lista), entrar(punto), practicar(o), girar(si), limpiar() }
   El visor se crea una sola vez y se reutiliza: al elegir otro modelo solo cambia el modelo (no la página).
   Arrastra para girar · pellizca o rueda para acercar · dos dedos para mover
   ========================================================== */
import * as THREE from "three";
import { GLTFLoader } from "three/addons/loaders/GLTFLoader.js";
import { OrbitControls } from "three/addons/controls/OrbitControls.js";
import { RoomEnvironment } from "three/addons/environments/RoomEnvironment.js";
import { MeshoptDecoder } from "three/addons/libs/meshopt_decoder.module.js";
import * as SkeletonUtils from "three/addons/utils/SkeletonUtils.js";
import { Paseo } from "./paseo3d.js";
import { descargarModelo, ligero, nitidez, ponerVista, soltar, suavizar } from "./rutas3d.js";

// la descompresión de las mallas va en hilos aparte: la página no se traba mientras carga un modelo
try { if (MeshoptDecoder.useWorkers) MeshoptDecoder.useWorkers(Math.min(4, Math.max(1, (navigator.hardwareConcurrency || 2) - 1))); } catch (e) { /* sin hilos */ }

const cache = new Map();            // modelos ya descargados: volver a uno es instantáneo
const MAX_CACHE = 6;
let tope = MAX_CACHE;               // jugando se guardan más: varios personajes y las cosas del lugar a la vez

export function montar(cont, op) {
  const lienzo = cont.querySelector("canvas");
  const movil = Math.min(screen.width, screen.height) < 700;
  const r = new THREE.WebGLRenderer({ canvas: lienzo, antialias: suavizar, alpha: true, powerPreference: "high-performance" });
  r.setPixelRatio(Math.min(devicePixelRatio, 2));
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

  let mezclador = null, accion = null, velocidad = 0, vivo = true, celda = 1, eje = "z", grande = false;
  let adentro = null, paseo = null, juego = null, oscuro = false, linterna = null;        // ver «por dentro», más abajo
  let modelo = null, clips = {}, turno = 0, opActual = op, pausa = 0;
  // estas se ven una sola vez: se quedan un momento en el último cuadro y luego vuelven a empezar
  const UNA_VEZ = /^(morir|contagio|despertar)$/;
  const reloj = new THREE.Clock();

  function ajustar() {
    const w = cont.clientWidth, h = cont.clientHeight;
    if (!w || !h) return;
    r.setSize(w, h, false);
    cam.aspect = w / h;
    cam.fov = !adentro ? 35 : juego ? (w < h ? 72 : 56) : w < h ? 74 : 58;
    cam.updateProjectionMatrix();
  }
  const obs = new ResizeObserver(ajustar);
  obs.observe(cont);
  const nitido = nitidez(r, movil, ajustar);
  nitido.aplica(false);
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
    if (cache.size > tope) { const [vieja, q] = cache.entries().next().value; cache.delete(vieja); q.then(soltar).catch(() => {}); }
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
  const chicos = new Map();        // material original -> su copia con el color a 1024
  function quitarGente() {
    if (!gente) return;
    gente.mezcladores.forEach((m) => m.stopAllAction());
    escena.remove(gente.grupo);
    gente = null;
    soltarChicos();
  }
  function soltarChicos() {
    chicos.forEach((p, original) => p.then((m) => { if (m !== original) { m.map.dispose(); m.dispose(); } }));
    chicos.clear();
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
  // en el teléfono, a la gente de un escenario (se ve chica) se le baja el color a 1024 para no llenar la memoria
  function achicar(cuerpo) {
    if (!ligero || !window.createImageBitmap) return Promise.resolve();
    const tareas = [];
    cuerpo.traverse((x) => {
      const t = x.isMesh && x.material.map;
      if (!t || !t.image || t.image.width <= 1024) return;
      if (!chicos.has(x.material)) chicos.set(x.material, createImageBitmap(t.image, { resizeWidth: 1024, resizeHeight: 1024, resizeQuality: "medium" }).then((im) => {
        const m = x.material.clone(), q = t.clone();
        q.source = new THREE.Source(im); q.needsUpdate = true; m.map = q;
        return m;
      }).catch(() => x.material));
      tareas.push(chicos.get(x.material).then((m) => { x.material = m; }));
    });
    return Promise.all(tareas);
  }
  function poblar(lista) {
    quitarGente();
    if (!lista || !lista.length) return Promise.resolve();
    const mio = turno, g = { grupo: new THREE.Group(), mezcladores: [], vivos: [] };
    gente = g; escena.add(g.grupo);
    return Promise.all([...new Set(lista.map((p) => p.archivo))].map((url) => descargar(url).then(async (gltf) => {
      if (!vivo || gente !== g || mio !== turno) return;
      const molde = SkeletonUtils.clone(gltf.scene);
      await achicar(molde);
      if (!vivo || gente !== g || mio !== turno) return;
      nitido.espera(2000);
      lista.filter((p) => p.archivo === url).forEach((p, i) => {
        const cuerpo = SkeletonUtils.clone(molde), caja = new THREE.Group();
        cuerpo.traverse((x) => { if (x.isMesh) { x.castShadow = false; if (x.name.startsWith("fx") || x.isSkinnedMesh) x.frustumCulled = false; } });
        caja.position.fromArray(p.en); caja.rotation.y = THREE.MathUtils.degToRad(p.gira || 0);
        caja.add(cuerpo); if (p.sombra !== false) caja.add(sombraDePiso());
        g.grupo.add(caja);
        const clip = gltf.animations.find((a) => a.name === p.anim) || gltf.animations.find((a) => a.name === "reposo");
        if (!clip) return;
        const mz = new THREE.AnimationMixer(cuerpo);
        const accion = mz.clipAction(clip).play(); mz.setTime(clip.duration * ((i * 0.37 + p.en[0] * 0.13 + 7) % 1));     // que no se muevan todos igual
        g.mezcladores.push(mz);
        // lo que necesita paseo3d.js para que te vean y te sigan
        g.vivos.push({
          caja, mz, accion, anim: p.anim, en: p.en, giro: caja.rotation.y, n: g.vivos.length, estado: "quieto",
          mira: p.anim === "reposo" || p.anim === "desorientado", fijo: /^(colgado|trepar|escalones)$/.test(p.anim), rapidez: p.rapidez || 0.7,
          clips: Object.fromEntries(gltf.animations.map((c) => [c.name, c]))
        });
      });
    })));
  }

  /* ---------- por dentro ----------
     La cámara se para en un punto a la altura de los ojos y se pone el techo que afuera se esconde. Arrastrar voltea la cabeza;
     caminar y lo que hacen los infectados está en paseo3d.js. */
  const ESCONDE = (x) => (opActual.ocultar || []).some((p) => x.name.startsWith(p));
  // el cielo nublado que se ve desde adentro (en los patios, por las puertas y por los huecos)
  let cielo = null;
  function ponerCielo() {
    if (!cielo) {
      const c = document.createElement("canvas"); c.width = 4; c.height = 256;
      const x = c.getContext("2d"), g = x.createLinearGradient(0, 0, 0, 256);
      [[0, "#8f9aa3"], [0.34, "#b4bdc4"], [0.49, "#d3d8db"], [0.51, "#8d9296"], [1, "#5c6063"]].forEach(([t, k]) => g.addColorStop(t, k));
      x.fillStyle = g; x.fillRect(0, 0, 4, 256);
      cielo = new THREE.CanvasTexture(c);
      cielo.mapping = THREE.EquirectangularReflectionMapping; cielo.colorSpace = THREE.SRGBColorSpace;
    }
    escena.background = cielo; escena.backgroundIntensity = 1;
  }
  /* lo que tienen en común pasear y practicar: el techo puesto, el cielo y la cámara lista para interiores */
  function asomarse() {
    if (!adentro) {
      ponerCielo();
      adentro = { pos: cam.position.clone(), ojo: ctl.target.clone(), near: cam.near, min: ctl.minDistance, max: ctl.maxDistance, pan: ctl.enablePan };
      modelo.traverse((x) => { if (x.isMesh && ESCONDE(x)) x.visible = true; });
      rejilla.visible = false;
      ctl.enableZoom = ctl.enablePan = false;
      ctl.minPolarAngle = 0.6; ctl.maxPolarAngle = 2.4;
      ctl.minDistance = ctl.maxDistance = 0.01;
      ctl.rotateSpeed = movil ? -0.42 : -0.3;      // al revés: se arrastra el cuarto, no la cámara
      ctl.autoRotate = false;
      cam.near = 0.05;
    }
  }
  function entrar(p) {
    if (!modelo) return;
    asomarse();
    const a = THREE.MathUtils.degToRad(p[3] || 0);
    cam.position.set(p[0], p[1], p[2]);
    ctl.target.set(p[0] + Math.sin(a) * 0.01, p[1] - 0.0006, p[2] - Math.cos(a) * 0.01);
    ajustar(); ctl.update();
    if (!paseo) paseo = new Paseo({
      modelo, camara: cam, control: ctl, lienzo, ignora: ESCONDE,
      gente: () => (gente ? gente.vivos : []),
      golpe() {
        cont.classList.add("golpe"); setTimeout(() => cont.classList.remove("golpe"), 120);
        try { navigator.vibrate && navigator.vibrate(90); } catch (e) { /* sin vibrador */ }
      },
      negro() { cont.classList.add("negro"); },
      vuelve(q) { cont.classList.remove("negro"); if (adentro) entrar(q); }
    });
    paseo.entra(p);
  }
  /* ---------- practicar ----------
     El juego vive en js/juego/ y se baja solo cuando se toca «Practicar». o = { punto, lugar, nombreLugar, modelos, abiertos(id), verTodos(), pedido, alSalir() } */
  async function practicar(o) {
    if (!modelo || juego) return;
    const mio = turno;
    quitarGente();
    const { Juego } = await import("./juego/juego.js");
    if (!vivo || mio !== turno || juego) return;
    if (paseo) { paseo.termina(); paseo = null; }
    asomarse();
    ctl.enabled = false; tope = 26;
    juego = new Juego({
      ...o, inicio: o.punto, cont, lienzo, escena, camara: cam, movil, modelo, ignora: ESCONDE, descargar, achicar, nitido, apagar,
      copia: SkeletonUtils.clone, sombra: sombraDePiso, estaOscuro: () => oscuro,
      compila: () => (r.compileAsync ? r.compileAsync(escena, cam).catch(() => {}) : Promise.resolve()),
      alSalir() { salir(); if (o.alSalir) o.alSalir(); }
    });
    ajustar();
    juego.menu();
  }
  function salir() {
    if (!adentro) return;
    const d = adentro; adentro = null;
    if (juego) { juego.termina(); juego = null; ctl.enabled = true; tope = MAX_CACHE; soltarChicos(); }
    if (paseo) { paseo.termina(); paseo = null; }
    cont.classList.remove("golpe", "negro");
    escena.background = null;
    apagar(false);
    if (modelo) modelo.traverse((x) => { if (x.isMesh && ESCONDE(x)) x.visible = false; });
    rejilla.visible = true;
    ctl.enableZoom = true; ctl.enablePan = d.pan;
    ctl.minPolarAngle = 0; ctl.maxPolarAngle = Math.PI * 0.495;
    ctl.minDistance = d.min; ctl.maxDistance = d.max; ctl.rotateSpeed = 1;
    cam.near = d.near; cam.position.copy(d.pos); ctl.target.copy(d.ojo);
    ajustar(); ctl.update();
  }
  /* se va la luz: todo queda casi a oscuras y se prende una linterna que sigue la mirada */
  const LUCES = { sol: 0, contra: 0, ambiente: 1 };
  let quiereOscuro = false, falla = [];
  /* la luz no se va de golpe: titila tres veces */
  function titila() {
    falla.forEach(clearTimeout);
    falla = [[0, true], [70, false], [190, true], [240, false], [520, true]].map(([ms, si]) => setTimeout(() => { if (adentro && quiereOscuro) oscurecer(si); }, ms));
  }
  function apagar(si) {
    quiereOscuro = si;
    if (si && !linterna) {
      // la linterna es una luz más y obliga a rehacer los sombreadores: se preparan aparte y, mientras, se sigue viendo con la luz prendida
      linterna = new THREE.SpotLight(0xfff1d6, 46, 26, 0.50, 0.75, 1.5);
      escena.add(linterna, linterna.target);
      const listo = r.compileAsync ? r.compileAsync(escena, cam) : Promise.resolve();
      linterna.visible = false;
      return listo.catch(() => {}).then(() => { if (adentro && quiereOscuro) titila(); });
    }
    if (si) titila(); else { falla.forEach(clearTimeout); oscurecer(false); }
    return Promise.resolve();
  }
  function oscurecer(si) {
    if (si === oscuro) return;
    oscuro = si;
    linterna.visible = si;
    escena.backgroundIntensity = si ? 0.02 : 1;
    if (si) {
      LUCES.sol = sol.intensity; LUCES.contra = contra.intensity; LUCES.ambiente = escena.environmentIntensity;
      sol.intensity = 0.02; contra.intensity = 0.05; escena.environmentIntensity = 0.035;
    } else {
      sol.intensity = LUCES.sol; contra.intensity = LUCES.contra; escena.environmentIntensity = LUCES.ambiente;
    }
    // lo que brilla solo (lámparas, vidrios, pantallas) también se apaga; los ojos de los infectados no
    if (modelo) modelo.traverse((x) => {
      if (!x.isMesh) return;
      [].concat(x.material).forEach((m) => {
        if (m.emissiveIntensity === undefined) return;
        if (m.userData.luz === undefined) m.userData.luz = m.emissiveIntensity;
        m.emissiveIntensity = si ? m.userData.luz * 0.03 : m.userData.luz;
      });
    });
  }
  const mira = new THREE.Vector3();
  function porDentro(dt) {
    if (juego) juego.cuadro(dt); else if (paseo) paseo.cuadro(dt);
    if (oscuro && linterna && juego) juego.linternaEn(linterna, 46);
    else if (oscuro && linterna) {
      cam.getWorldDirection(mira);
      linterna.position.copy(cam.position).addScaledVector(mira, 0.1); linterna.position.y -= 0.18; linterna.position.x += 0.08;
      linterna.target.position.copy(cam.position).addScaledVector(mira, 6);
      linterna.target.updateMatrixWorld();
    }
  }

  function cargar(o) {
    const mio = ++turno;
    salir();
    opActual = o;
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
      nitido.aplica(grande);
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
      nitido.espera(1500);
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
    // las personas empiezan casi de frente y a la altura del pecho, para que se les vea la cara; lo demás, de tres cuartos y desde arriba
    if (o.persona) cam.position.set(c.x + d * 0.41, c.y + d * 0.18, c.z + d * 0.98);
    else cam.position.set(c.x + d * 0.75, c.y + d * (o.alto || 0.42), c.z + d * 0.8);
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

  function avanza(dt) {
    if (mezclador) mezclador.update(dt);
    if (gente) for (const m of gente.mezcladores) m.update(dt);
    if (adentro) porDentro(dt);
    // el piso corre como cinta hacia atrás del modelo: las personas miran hacia +Z; el Arañoide y el camión, hacia +X
    rejilla.position[eje] = (rejilla.position[eje] - velocidad * dt) % celda;
    if (!juego) ctl.update();
  }
  let aMano = false;               // para probar: el reloj lo lleva quien prueba
  r.setAnimationLoop(() => {
    const dt0 = reloj.getDelta();
    if (!enPantalla || document.hidden || aMano) return;
    // escenarios grandes (y todo en celular): 30 cuadros por segundo bastan y no calientan el teléfono
    const dt = nitido.toca(dt0);
    if (!dt) return;
    avanza(dt);
    r.render(escena, cam);
  });

  const api = {
    cargar,
    poblar,
    entrar,
    practicar,
    get juego() { return juego; },
    prueba: { aMano(si) { aMano = si; }, avanza, pinta() { r.render(escena, cam); } },
    salir,
    apagar(si) { if (adentro) apagar(si); },
    estado() {
      return { nitidez: r.getPixelRatio(), camara: cam.position.toArray(), ruta: paseo ? paseo.ruta : null, golpes: paseo ? paseo.golpes : 0,
        gente: gente ? gente.vivos.map((g) => ({ anim: g.anim, estado: g.estado, en: g.caja.position.toArray() })) : [] };
    },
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
      salir();
      vivo = false;
      turno++;
      r.setAnimationLoop(null);
      obs.disconnect();
      vista.disconnect();
      ctl.dispose();
      quitarModelo(); quitarGente();
      if (cielo) cielo.dispose();
      pm.dispose();
      r.dispose();
    }
  };
  cont.visor3d = api;        // para probar desde la consola: document.querySelector("#visor3d").visor3d.estado()
  cargar(op);
  return api;
}
