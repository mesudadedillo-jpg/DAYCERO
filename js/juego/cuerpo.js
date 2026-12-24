/* ==========================================================
   Cuerpo — el modelo de alguien y sus animaciones
   Cada quien trae las suyas (caminar, correr, sus ataques) y todos comparten las de modelos/animaciones/cuerpo.glb
   (rodar, zafarse, caerse, agarrar, gritar…): se pasan hueso por hueso a su esqueleto. En Roblox son animaciones R15 normales.
   ========================================================== */
import * as THREE from "three";
import * as SkeletonUtils from "three/addons/utils/SkeletonUtils.js";

const RAIZ = "HumanoidRootPart", BOCA = "Mandibula", CADERA = "LowerTorso", PECHO = "UpperTorso", PASOS = /^(caminar|trotar|correr)/;
const ARRIBA = new THREE.Vector3(0, 1, 0), qa = new THREE.Quaternion(), qb = new THREE.Quaternion(), qc = new THREE.Quaternion(), qg = new THREE.Quaternion();
const CON_BOCA = /^(gritar|agarrar|abalanzarse|toser_gas|inflarse|embestir|tomar_vuelo)$/;
const hechos = new Map();                 // modelo -> sus animaciones ya completas

function descanso(raiz) {
  const D = {};
  raiz.traverse((x) => { if (x.isBone || x.name === RAIZ) D[x.name] = { q: x.quaternion.clone(), p: x.position.clone() }; });
  return D;
}

/* la misma animación en otro esqueleto: se queda con cuánto gira cada hueso desde su descanso y se lo suma al descanso del otro */
function pasar(clip, A, B, abierta) {
  const T = [], q = new THREE.Quaternion(), Q = new THREE.Quaternion();
  for (const t of clip.tracks) {
    const k = t.name.lastIndexOf("."), h = t.name.slice(0, k), p = t.name.slice(k + 1), a = A[h], b = B[h];
    if (!a || !b) continue;
    if (p === "quaternion") {
      Q.copy(b.q).multiply(a.q.clone().invert());
      const V = new Float32Array(t.values.length);
      for (let i = 0; i < V.length; i += 4) q.fromArray(t.values, i).premultiply(Q).toArray(V, i);
      T.push(new THREE.QuaternionKeyframeTrack(t.name, t.times, V));
    } else if (p === "position" && h === RAIZ) {
      const e = b.p.y / a.p.y, V = new Float32Array(t.values.length);
      for (let i = 0; i < V.length; i += 3) { V[i] = b.p.x + (t.values[i] - a.p.x) * e; V[i + 1] = b.p.y + (t.values[i + 1] - a.p.y) * e; V[i + 2] = b.p.z + (t.values[i + 2] - a.p.z) * e; }
      T.push(new THREE.VectorKeyframeTrack(t.name, t.times, V));
    }
  }
  if (abierta && CON_BOCA.test(clip.name)) {
    const c = B[BOCA].q, d = clip.duration, u = clip.name === "agarrar" ? [0, 0.2, 0.34, 0.6, 0.8, 1] : [0, 0.15, 0.85, 1], w = clip.name === "agarrar" ? [0.3, 1, 0.15, 0.4, 1, 0.3] : [0.35, 1, 1, 0.35];
    T.push(new THREE.QuaternionKeyframeTrack(BOCA + ".quaternion", u.map((x) => x * d), w.flatMap((x) => c.clone().slerp(abierta, x).toArray())));
  }
  return new THREE.AnimationClip(clip.name, clip.duration, T);
}

/* cuánto abre la boca este infectado cuando más la abre en sus propios ataques */
function bocaAbierta(clips, D) {
  if (!D[BOCA]) return null;
  let mejor = null, m = 0.05;
  for (const c of clips) for (const t of c.tracks) {
    if (t.name !== BOCA + ".quaternion") continue;
    for (let i = 0; i < t.values.length; i += 4) { const q = new THREE.Quaternion().fromArray(t.values, i), a = q.angleTo(D[BOCA].q); if (a > m) { m = a; mejor = q; } }
  }
  return mejor;
}

/* gltf = el modelo descargado; comun = modelos/animaciones/cuerpo.glb */
export function animaciones(url, gltf, comun) {
  if (hechos.has(url)) return hechos.get(url);
  const C = Object.fromEntries(gltf.animations.map((a) => [a.name, a]));
  if (comun) {
    const A = descanso(comun.scene), B = descanso(gltf.scene), abierta = bocaAbierta(gltf.animations, B);
    for (const a of comun.animations) if (!C[a.name]) C[a.name] = pasar(a, A, B, abierta);
  }
  hechos.set(url, C);
  return C;
}

/* el mismo material, con un tinte que se puede prender (al recibir un golpe) y que se deshace en puntitos al irse */
function material(m, u) {
  const n = m.clone();
  n.onBeforeCompile = (s) => {
    s.uniforms.uTinte = u.uTinte; s.uniforms.uVa = u.uVa;
    s.fragmentShader = s.fragmentShader.replace("#include <common>", "#include <common>\nuniform vec4 uTinte; uniform float uVa;")
      .replace("#include <opaque_fragment>", `outgoingLight = mix(outgoingLight, uTinte.rgb, uTinte.a);
        if (uVa < 1.0 && fract(sin(dot(floor(gl_FragCoord.xy), vec2(12.9898, 78.233))) * 43758.5453) > uVa) discard;
        #include <opaque_fragment>`);
  };
  n.customProgramCacheKey = () => "juego";
  return n;
}

const siluetas = new Map();
function matSilueta(color) {
  if (!siluetas.has(color)) siluetas.set(color, new THREE.MeshBasicMaterial({ color, transparent: true, opacity: 0.42, depthTest: false, depthWrite: false, fog: false }));
  return siluetas.get(color);
}

export class Cuerpo {
  constructor(molde, clips, sombra) {
    this.caja = new THREE.Group();
    this.m = SkeletonUtils.clone(molde);
    this.clips = clips;
    this.u = { uTinte: { value: new THREE.Vector4(1, 1, 1, 0) }, uVa: { value: 1 } };
    this.mallas = []; this.estelas = []; this.H = {}; this.contorno = null;
    this.m.traverse((x) => {
      this.H[x.name] = x;
      if (!x.isMesh) return;
      // de sus efectos solo se usa la estela de los golpes; lo demás (lengua, humo, ácido) lo dibuja efectos.js a la distancia que toque
      if (x.name.startsWith("fx")) { x.visible = false; x.frustumCulled = false; if (x.name.startsWith("fx_estela")) this.estelas.push(x); return; }
      x.castShadow = x.receiveShadow = false; x.frustumCulled = false;
      x.material = material(x.material, this.u);
      this.mallas.push(x);
    });
    this.caja.add(this.m);
    if (sombra) { this.sombra = sombra; this.caja.add(sombra); }
    this.mz = new THREE.AnimationMixer(this.m);
    this.base = null; this.sola = null; this.mitad = null; this.brazos = null; this.nombre = ""; this.tinte = 0; this.fin = null; this.tuerce = 0; this.torcido = false; this.qCadera = new THREE.Quaternion(); this.qPecho = new THREE.Quaternion();
    this.mz.addEventListener("finished", (e) => { if (this.sola && e.action === this.sola) { const f = this.fin; this.fin = null; if (!this.queda) this.corta(0.18); f && f(); } });
  }
  accion(n) { const c = this.clips[n]; return c ? this.mz.clipAction(c) : null; }
  tiene(n) { return !!this.clips[n]; }
  dura(n) { return this.clips[n] ? this.clips[n].duration : 0; }

  /* la mitad de una animación: «abajo» = cadera y piernas; «arriba» = lo demás */
  parte(n, cual) {
    const k = n + "|" + cual, c = this.clips[n];
    if (!this.clips[k] && c) this.clips[k] = new THREE.AnimationClip(k, c.duration, c.tracks.filter((t) => /^(HumanoidRootPart|LowerTorso|(Left|Right)(UpperLeg|LowerLeg|Foot))\./.test(t.name) === (cual === "abajo")));
    return k;
  }
  /* los brazos y el tronco hacen una cosa (rociar) mientras las piernas caminan; null = otra vez completo */
  arriba(n) {
    if (this.mitad === n) return;
    if (this.brazos) { this.brazos.fadeOut(0.15); this.brazos = null; }
    this.mitad = n;
    if (n) { this.brazos = this.accion(this.parte(n, "arriba")); this.brazos.reset().setLoop(THREE.LoopRepeat, Infinity).fadeIn(0.15).play(); }
    const b = this.nombre.replace("|abajo", ""); if (b) { this.ciclo(b, this.base ? this.base.timeScale : 1, 0.15); }
  }
  /* lo que hace mientras no haga otra cosa: reposo, caminar, trotar, correr… */
  ciclo(n, ritmo = 1, fundido = 0.22) {
    if (this.mitad) n = this.parte(n, "abajo");
    if (this.nombre === n) { if (this.base) this.base.timeScale = ritmo; return; }
    const a = this.accion(n);
    if (!a) return;
    const antes = this.base;
    a.enabled = true; a.setLoop(THREE.LoopRepeat, Infinity); a.clampWhenFinished = false; a.timeScale = ritmo;
    if (antes && PASOS.test(n) && PASOS.test(this.nombre)) a.time = (antes.time / antes.getClip().duration) * a.getClip().duration;       // no se le cruzan los pies al cambiar de paso
    else a.time = 0;
    a.setEffectiveWeight(this.sola ? 0 : 1).play();
    if (!this.sola) { if (antes) { antes.fadeOut(fundido); a.fadeIn(fundido); } }
    else if (antes) antes.stop();
    this.base = a; this.nombre = n;
  }
  /* en qué parte del paso va, 0..1 (0 = el pie izquierdo hasta adelante) */
  get fase() { const b = this.base; return b ? (((b.time / b.getClip().duration) % 1) + 1) % 1 : 0; }
  /* algo que pasa una vez (o se repite hasta que se corte): o = { dura, desde, fundido, repite, queda, fin } */
  vez(n, o = {}) {
    const a = this.accion(n);
    if (!a) { o.fin && setTimeout(o.fin, 300); return 0.3; }
    const d = a.getClip().duration, f = o.fundido === undefined ? 0.1 : o.fundido;
    if (this.sola && this.sola !== a) this.sola.fadeOut(f); else if (this.base && !this.sola) this.base.fadeOut(f);
    a.reset(); a.setLoop(o.repite ? THREE.LoopRepeat : THREE.LoopOnce, Infinity); a.clampWhenFinished = true;
    a.paused = false;
    a.timeScale = o.ritmo ? o.ritmo : o.dura ? (d - (o.desde || 0)) / o.dura : 1;
    a.time = o.desde || 0;
    a.setEffectiveWeight(1).fadeIn(f).play();
    const estela = /^ataque/.test(n);
    this.estelas.forEach((x) => { x.visible = estela; });
    this.sola = a; this.queda = !!(o.queda || o.repite); this.fin = o.fin || null; this.nombreSola = n;
    return (d - (o.desde || 0)) / a.timeScale;
  }
  /* deja lo que estaba haciendo una vez y vuelve a lo de siempre */
  corta(fundido = 0.18) {
    if (!this.sola) return;
    this.sola.fadeOut(fundido); this.sola = null; this.fin = null; this.nombreSola = "";
    this.estelas.forEach((x) => { x.visible = false; });
    if (this.base) { this.base.enabled = true; this.base.setEffectiveWeight(1); this.base.play(); this.base.fadeIn(fundido); }
  }
  /* se queda quieto en ese segundo de lo que está haciendo (con la lengua estirada, por ejemplo) */
  congela(t) { if (this.sola) { this.sola.time = t; this.sola.paused = true; } }
  hueso(n, v) { const h = this.H[n]; return h ? h.getWorldPosition(v) : v.copy(this.caja.position).setY(this.caja.position.y + 1.2); }
  flash(r, g, b, a = 0.5) { this.u.uTinte.value.set(r, g, b, a); }
  /* se ve a través de las paredes (color) o ya no (null) */
  silueta(color) {
    if (color === null) { if (this.contorno) this.contorno.forEach((x) => { x.visible = false; }); this.marcado = null; return; }
    if (!this.contorno) this.contorno = this.mallas.map((x) => {
      const s = x.isSkinnedMesh ? new THREE.SkinnedMesh(x.geometry, matSilueta(color)) : new THREE.Mesh(x.geometry, matSilueta(color));
      if (x.isSkinnedMesh) s.bind(x.skeleton, x.bindMatrix);
      s.position.copy(x.position); s.quaternion.copy(x.quaternion); s.scale.copy(x.scale); s.frustumCulled = false; s.renderOrder = 20;
      x.parent.add(s); return s;
    });
    if (this.marcado !== color) this.contorno.forEach((x) => { x.material = matSilueta(color); x.visible = true; });
    this.marcado = color;
  }
  va(v) { this.u.uVa.value = v; if (this.sombra) this.sombra.visible = v > 0.4; }
  /* camina hacia un lado del que mira: la cadera y las piernas voltean hacia donde va, y el pecho se queda mirando a su lugar */
  voltea() {
    const c = this.H[CADERA], p = this.H[PECHO];
    if (!c || !p || Math.abs(this.tuerce) < 0.02 || this.sola) return;
    this.qCadera.copy(c.quaternion); this.qPecho.copy(p.quaternion); this.torcido = true;
    qa.identity(); for (let x = c.parent; x && x !== this.caja; x = x.parent) qa.premultiply(x.quaternion);            // cómo está el papá de la cadera, visto desde la persona
    qg.setFromAxisAngle(ARRIBA, this.tuerce);
    qb.copy(qa).multiply(c.quaternion);                                                                              // la cadera
    p.quaternion.premultiply(qc.copy(qb).invert().multiply(qg.clone().invert()).multiply(qb));
    c.quaternion.copy(qa.invert()).multiply(qg).multiply(qb);
  }
  cuadro(dt) {
    if (this.torcido) { this.H[CADERA].quaternion.copy(this.qCadera); this.H[PECHO].quaternion.copy(this.qPecho); this.torcido = false; }
    this.mz.update(dt);
    this.voltea();
    const t = this.u.uTinte.value;
    if (t.w > 0) t.w = Math.max(0, t.w - dt * 6);
  }
  quita() {
    this.mz.stopAllAction(); this.mz.uncacheRoot(this.m);
    if (this.caja.parent) this.caja.parent.remove(this.caja);
    this.mallas.forEach((x) => x.material.dispose());
  }
}
