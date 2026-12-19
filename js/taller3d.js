/* ==========================================================
   Taller 3D — visor de modelos (three.js)
   montar(contenedor, { archivo, animaciones, alAnimar }) -> función para limpiar
   Arrastra para girar · pellizca o rueda para acercar · dos dedos para mover
   ========================================================== */
import * as THREE from "three";
import { GLTFLoader } from "three/addons/loaders/GLTFLoader.js";
import { OrbitControls } from "three/addons/controls/OrbitControls.js";
import { RoomEnvironment } from "three/addons/environments/RoomEnvironment.js";
import { MeshoptDecoder } from "three/addons/libs/meshopt_decoder.module.js";

export function montar(cont, op) {
  const lienzo = cont.querySelector("canvas");
  const r = new THREE.WebGLRenderer({ canvas: lienzo, antialias: true, alpha: true });
  r.setPixelRatio(Math.min(devicePixelRatio, 2));
  r.toneMapping = THREE.ACESFilmicToneMapping;
  r.outputColorSpace = THREE.SRGBColorSpace;
  r.shadowMap.enabled = true;
  r.shadowMap.type = THREE.PCFSoftShadowMap;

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
  sol.shadow.mapSize.set(2048, 2048);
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

  let mezclador = null, accion = null, velocidad = 0, vivo = true, celda = 1;
  const eje = op.avance === "x" ? "x" : "z";
  const reloj = new THREE.Clock();

  function ajustar() {
    const w = cont.clientWidth, h = cont.clientHeight;
    r.setSize(w, h, false);
    cam.aspect = w / h;
    cam.updateProjectionMatrix();
  }
  const obs = new ResizeObserver(ajustar);
  obs.observe(cont);
  ajustar();

  const cargador = new GLTFLoader();
  cargador.setMeshoptDecoder(MeshoptDecoder);
  cargador.load(op.archivo, (gltf) => {
    if (!vivo) return;
    const m = gltf.scene;
    m.traverse((o) => {
      if (!o.isMesh) return;
      if (o.name.startsWith("fx")) { o.frustumCulled = false; o.castShadow = false; return; }   // efectos de los ataques
      o.castShadow = true; o.receiveShadow = true;
    });
    if (op.ocultar && op.ocultar.length) m.traverse((o) => { if (op.ocultar.some((p) => o.name.startsWith(p))) o.visible = false; });
    escena.add(m);
    // encuadre: sin los efectos (en la pose de reposo están en la cadera a tamaño completo)
    m.updateMatrixWorld(true);
    const caja = new THREE.Box3();
    m.traverse((o) => { if (o.isMesh && !o.name.startsWith("fx") && o.visible) caja.expandByObject(o); });
    if (caja.isEmpty()) caja.setFromObject(m);
    const tam = caja.getSize(new THREE.Vector3()), c = caja.getCenter(new THREE.Vector3());
    const d = Math.max(tam.x, tam.y * 0.9, tam.z) * (cont.clientWidth < 600 ? 1.9 : 1.35) * (op.zoom || 1);
    // en modelos grandes (camión, Arañoide) los bloques del piso son más grandes para que se vea cómo avanzan
    celda = Math.max(1, Math.round(Math.max(tam.x, tam.z) / 5));
    if (celda > 1) { rejilla.scale.set(celda, 1, celda); rejilla.material.opacity = 0.95; }
    cam.position.set(c.x + d * 0.75, c.y + d * (op.alto || 0.42), c.z + d * 0.8);
    ctl.target.copy(c);
    ctl.minDistance = d * 0.25;
    ctl.maxDistance = d * 3;
    ctl.update();
    mezclador = new THREE.AnimationMixer(m);
    const clips = Object.fromEntries(gltf.animations.map((a) => [a.name, a]));
    op.listo && op.listo(gltf.animations.map((a) => a.name));
    api.animar = (nombre) => {
      const clip = clips[nombre];
      if (!clip) return;
      if (accion) accion.fadeOut(0.25);
      accion = mezclador.clipAction(clip).reset().fadeIn(0.25).play();
      velocidad = (op.velocidades && op.velocidades[nombre]) || 0;
    };
    if (op.inicial) api.animar(op.inicial);
    cont.classList.add("cargado");
  }, (ev) => {
    if (ev.total) op.progreso && op.progreso(ev.loaded / ev.total);
  }, () => { cont.classList.add("error"); });

  r.setAnimationLoop(() => {
    const dt = Math.min(reloj.getDelta(), 0.1);
    if (mezclador) mezclador.update(dt);
    // el piso corre como cinta hacia atrás del modelo: las personas miran hacia +Z; el Arañoide y el camión, hacia +X
    rejilla.position[eje] = (rejilla.position[eje] - velocidad * dt) % celda;
    ctl.update();
    r.render(escena, cam);
  });

  const api = {
    animar() {},
    girar(si) { ctl.autoRotate = si; },
    limpiar() {
      vivo = false;
      r.setAnimationLoop(null);
      obs.disconnect();
      ctl.dispose();
      escena.traverse((o) => {
        if (o.geometry) o.geometry.dispose();
        if (o.material) [].concat(o.material).forEach((mt) => mt.dispose());
      });
      pm.dispose();
      r.dispose();
    }
  };
  return api;
}
