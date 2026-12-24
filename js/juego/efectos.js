/* ==========================================================
   Efectos — humo, chispas, ácido, la lengua, charcos y los avisos en el piso
   Un aviso marca dónde va a pegar un ataque y se llena conforme se acerca: es lo que da tiempo de quitarse.
   ========================================================== */
import * as THREE from "three";

function lienzo(n, pinta) {
  const c = document.createElement("canvas"); c.width = c.height = n;
  pinta(c.getContext("2d"), n);
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace;
  return t;
}
const azar = (a, b) => a + Math.random() * (b - a);

/* ---------- partículas: cuadritos que siempre miran a la cámara ---------- */
class Nube {
  constructor(n, suma, textura) {
    this.n = n; this.i = 0; this.vivos = 0;
    this.D = Array.from({ length: n }, () => ({ t: 1, vida: 0 }));
    const g = new THREE.InstancedBufferGeometry();
    g.setAttribute("position", new THREE.BufferAttribute(new Float32Array([-1, -1, 0, 1, -1, 0, 1, 1, 0, -1, 1, 0]), 3));
    g.setIndex([0, 1, 2, 0, 2, 3]);
    this.pos = new THREE.InstancedBufferAttribute(new Float32Array(n * 3), 3).setUsage(THREE.DynamicDrawUsage);
    this.dat = new THREE.InstancedBufferAttribute(new Float32Array(n * 3), 3).setUsage(THREE.DynamicDrawUsage);
    this.col = new THREE.InstancedBufferAttribute(new Float32Array(n * 3), 3).setUsage(THREE.DynamicDrawUsage);
    g.setAttribute("aPos", this.pos); g.setAttribute("aDat", this.dat); g.setAttribute("aCol", this.col);
    g.instanceCount = 0;
    this.luz = { value: 1 };
    const m = new THREE.ShaderMaterial({
      uniforms: { uT: { value: textura }, uLuz: this.luz }, transparent: true, depthWrite: false, blending: suma ? THREE.AdditiveBlending : THREE.NormalBlending,
      vertexShader: `attribute vec3 aPos, aDat, aCol; varying vec2 vUv; varying vec4 vC;
        void main() { vUv = position.xy * .5 + .5; float s = sin(aDat.y), c = cos(aDat.y);
          vec4 p = viewMatrix * vec4(aPos, 1.); p.xy += mat2(c, s, -s, c) * position.xy * aDat.x; vC = vec4(aCol, aDat.z * smoothstep(.15, .8, -p.z)); gl_Position = projectionMatrix * p; }`,
      fragmentShader: `uniform sampler2D uT; uniform float uLuz; varying vec2 vUv; varying vec4 vC;
        void main() { vec4 t = texture2D(uT, vUv); gl_FragColor = vec4(vC.rgb * uLuz * t.rgb, vC.a * t.a);
          #include <tonemapping_fragment>
          #include <colorspace_fragment>
        }`
    });
    this.malla = new THREE.Mesh(g, m); this.malla.frustumCulled = false; this.malla.renderOrder = suma ? 12 : 10;
  }
  /* o = { x, y, z, vx, vy, vz, vida, t0, t1 (tamaño al nacer y al irse), c: [r, g, b], a, freno, cae, entra } */
  echa(o) {
    const p = this.D[this.i]; this.i = (this.i + 1) % this.n;
    p.t = 0; p.vida = o.vida; p.x = o.x; p.y = o.y; p.z = o.z; p.vx = o.vx || 0; p.vy = o.vy || 0; p.vz = o.vz || 0;
    p.t0 = o.t0; p.t1 = o.t1 === undefined ? o.t0 : o.t1; p.c = o.c; p.a = o.a === undefined ? 1 : o.a; p.freno = o.freno || 0; p.cae = o.cae || 0; p.entra = o.entra || 0.08;
    p.g = azar(0, 6.28); p.vg = o.gira === undefined ? azar(-0.6, 0.6) : o.gira; p.piso = o.piso;
  }
  cuadro(dt) {
    let k = 0;
    const P = this.pos.array, D = this.dat.array, C = this.col.array;
    for (const p of this.D) {
      if (p.t >= p.vida) continue;
      p.t += dt;
      if (p.t >= p.vida) continue;
      const u = p.t / p.vida, f = Math.exp(-p.freno * dt);
      p.vx *= f; p.vy = p.vy * f - p.cae * dt; p.vz *= f;
      p.x += p.vx * dt; p.y += p.vy * dt; p.z += p.vz * dt; p.g += p.vg * dt;
      if (p.piso !== undefined && p.y < p.piso) { p.y = p.piso; p.vx = p.vy = p.vz = 0; p.cae = 0; }
      P[k * 3] = p.x; P[k * 3 + 1] = p.y; P[k * 3 + 2] = p.z;
      D[k * 3] = p.t0 + (p.t1 - p.t0) * Math.sqrt(u); D[k * 3 + 1] = p.g; D[k * 3 + 2] = p.a * Math.min(1, u / p.entra) * (1 - u) * (u < 0.5 ? 1 : 2 - 2 * u + 0.0);
      C[k * 3] = p.c[0]; C[k * 3 + 1] = p.c[1]; C[k * 3 + 2] = p.c[2];
      k++;
    }
    this.malla.geometry.instanceCount = k; this.malla.visible = k > 0;
    if (k) { this.pos.needsUpdate = this.dat.needsUpdate = this.col.needsUpdate = true; }
  }
}

/* ---------- avisos en el piso ---------- */
const FORMAS = { circulo: 0, sector: 1, franja: 2, anillo: 3 };
function marca(forma, color) {
  const m = new THREE.ShaderMaterial({
    uniforms: { uF: { value: FORMAS[forma] }, uA: { value: 0 }, uAng: { value: 1 }, uK: { value: 1 }, uV: { value: 1 }, uC: { value: new THREE.Color(color) } },
    transparent: true, depthWrite: false, polygonOffset: true, polygonOffsetFactor: -6, polygonOffsetUnits: -6, side: THREE.DoubleSide,
    vertexShader: "varying vec2 v; void main() { v = position.xy * 2.; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.); }",
    fragmentShader: `uniform float uF, uA, uAng, uK, uV; uniform vec3 uC; varying vec2 v;
      void main() {
        float r = length(v), a = 0.;
        if (uF > 2.5) { float w = .10; a = smoothstep(w, 0., abs(r - uA * .95)) * (1. - uA) * .9; }
        else if (uF > 1.5) { vec2 q = vec2(v.x, v.y * .5 + .5); float o = smoothstep(.80, .97, abs(q.x)); float dentro = step(q.y, uA);
          float flecha = step(.5, fract(q.y * uK - abs(q.x) * .55 - uA * 2.)); a = .16 + o * .55 + dentro * (.16 + .16 * flecha); a *= smoothstep(0., .04, q.y) * smoothstep(1., .96, q.y); }
        else { float ang = abs(atan(v.x, v.y)); float lado = uF > .5 ? step(ang, uAng) : 1.; float o = smoothstep(.90, .975, r) * step(r, 1.); if (uF > .5) o = max(o, smoothstep(.05 / max(r, .05), 0., uAng - ang) * step(r, 1.));
          a = (step(r, 1.) * .15 + o * .62 + step(r, uA) * .24) * lado * step(r, 1.); }
        if (a < .01) discard; gl_FragColor = vec4(uC, a * uV);
        #include <colorspace_fragment>
      }`
  });
  const x = new THREE.Mesh(new THREE.PlaneGeometry(1, 1), m);
  x.rotation.x = -Math.PI / 2; x.renderOrder = 6;
  const g = new THREE.Group(); g.add(x); g.malla = x; g.u = m.uniforms;
  return g;
}

/* ---------- la lengua del Cazador ---------- */
class Lengua {
  constructor(escena) {
    this.N = 16; this.L = 7; const n = (this.N + 1) * this.L;
    this.g = new THREE.BufferGeometry();
    this.p = new THREE.BufferAttribute(new Float32Array(n * 3), 3).setUsage(THREE.DynamicDrawUsage); this.g.setAttribute("position", this.p);
    this.nm = new THREE.BufferAttribute(new Float32Array(n * 3), 3).setUsage(THREE.DynamicDrawUsage); this.g.setAttribute("normal", this.nm);
    const I = []; for (let i = 0; i < this.N; i++) for (let j = 0; j < this.L; j++) { const a = i * this.L + j, b = i * this.L + (j + 1) % this.L; I.push(a, a + this.L, b, b, a + this.L, b + this.L); }
    this.g.setIndex(I);
    this.malla = new THREE.Mesh(this.g, new THREE.MeshStandardMaterial({ color: 0x8f2a36, roughness: 0.28, metalness: 0, emissive: 0x2a0508, emissiveIntensity: 0.6 }));
    this.malla.frustumCulled = false; this.malla.visible = false;
    this.punta = new THREE.Group();
    const hueso = new THREE.MeshStandardMaterial({ color: 0xd8c9a4, roughness: 0.45 });
    const c = new THREE.Mesh(new THREE.ConeGeometry(0.045, 0.26, 8), hueso); c.rotation.x = Math.PI / 2; c.position.z = 0.12; this.punta.add(c);
    for (let k = 0; k < 3; k++) { const q = new THREE.Mesh(new THREE.ConeGeometry(0.018, 0.13, 6), hueso), a = k * 2.094; q.position.set(Math.cos(a) * 0.05, Math.sin(a) * 0.05, 0.02); q.rotation.set(-2.2, 0, 0); const w = new THREE.Group(); w.add(q); q.position.set(0, 0.05, 0.03); w.rotation.z = a; this.punta.add(w); }
    this.punta.visible = false;
    escena.add(this.malla, this.punta);
    this.t = 0; this.d = new THREE.Vector3(); this.n1 = new THREE.Vector3(); this.b1 = new THREE.Vector3(); this.q = new THREE.Vector3(); this.r = new THREE.Vector3();
  }
  /* de la boca (a) a la punta (b); tensa = 0..1: floja cuelga y se mueve, tensa va recta */
  pon(a, b, tensa, dt) {
    this.t += dt; this.malla.visible = this.punta.visible = true;
    const D = this.d.subVectors(b, a), l = D.length() || 1; D.divideScalar(l);
    this.n1.set(0, 1, 0).addScaledVector(D, -D.y).normalize(); this.b1.crossVectors(D, this.n1);
    const cuelga = (1 - tensa) * l * 0.16, P = this.p.array, N = this.nm.array; let k = 0;
    for (let i = 0; i <= this.N; i++) {
      const u = i / this.N, s = Math.sin(Math.PI * u), o = Math.sin(u * 9 - this.t * 26) * 0.09 * (1 - tensa * 0.75) * s, y = -cuelga * s;
      this.q.copy(a).addScaledVector(D, l * u).addScaledVector(this.b1, o).addScaledVector(this.n1, y);
      const R = 0.052 - 0.026 * u + 0.006 * Math.sin(u * 40);
      for (let j = 0; j < this.L; j++) {
        const w = j / this.L * Math.PI * 2, c = Math.cos(w), e = Math.sin(w) * 0.62;
        this.r.set(0, 0, 0).addScaledVector(this.b1, c).addScaledVector(this.n1, e);
        P[k] = this.q.x + this.r.x * R; P[k + 1] = this.q.y + this.r.y * R; P[k + 2] = this.q.z + this.r.z * R; N[k] = this.r.x; N[k + 1] = this.r.y; N[k + 2] = this.r.z; k += 3;
      }
    }
    this.p.needsUpdate = this.nm.needsUpdate = true;
    this.punta.position.copy(b); this.punta.lookAt(b.x + D.x, b.y + D.y, b.z + D.z);
  }
  quita() { this.malla.visible = this.punta.visible = false; }
  suelta() { this.malla.parent && this.malla.parent.remove(this.malla, this.punta); this.g.dispose(); }
}

export class Efectos {
  constructor(escena, y0, movil) {
    this.escena = escena; this.y0 = y0; this.G = new THREE.Group(); escena.add(this.G); this.vivos = [];
    const bola = lienzo(128, (x, n) => {
      // un cúmulo de bolas suaves: se ve más a humo que un círculo solo
      x.globalCompositeOperation = "lighter";
      for (let i = 0; i < 26; i++) { const a = i * 2.4, r = Math.sqrt(i / 26) * n * 0.27, q = n * (0.24 - 0.10 * i / 26), px = n / 2 + Math.cos(a) * r, py = n / 2 + Math.sin(a) * r, g = x.createRadialGradient(px, py, 0, px, py, q); g.addColorStop(0, "rgba(255,255,255,.13)"); g.addColorStop(1, "rgba(255,255,255,0)"); x.fillStyle = g; x.fillRect(0, 0, n, n); }
    });
    const punto = lienzo(64, (x, n) => { const g = x.createRadialGradient(n / 2, n / 2, 0, n / 2, n / 2, n / 2); g.addColorStop(0, "#fff"); g.addColorStop(0.25, "rgba(255,255,255,.85)"); g.addColorStop(1, "rgba(255,255,255,0)"); x.fillStyle = g; x.fillRect(0, 0, n, n); });
    this.humo = new Nube(movil ? 220 : 380, false, bola); this.gota = new Nube(160, false, punto); this.chispa = new Nube(120, true, punto);
    this.G.add(this.humo.malla, this.gota.malla, this.chispa.malla);
    this.texturas = [bola, punto];
    this.manchas = [0, 1].map((s) => lienzo(256, (x, n) => {
      x.fillStyle = "#fff"; x.beginPath();
      for (let i = 0; i <= 90; i++) { const a = i / 90 * Math.PI * 2, r = n * (0.34 + 0.05 * Math.sin(a * 3 + s * 2) + 0.035 * Math.sin(a * 7 + s) + 0.02 * Math.sin(a * 13 + 2 * s)); x[i ? "lineTo" : "moveTo"](n / 2 + Math.cos(a) * r, n / 2 + Math.sin(a) * r); }
      x.fill(); for (let i = 0; i < 16; i++) { const a = i * 2.4 + s, r = n * azar(0.38, 0.47); x.beginPath(); x.arc(n / 2 + Math.cos(a) * r, n / 2 + Math.sin(a) * r, n * azar(0.008, 0.026), 0, 7); x.fill(); }
    }));
  }
  luz(v) { this.humo.luz.value = this.gota.luz.value = Math.max(0.12, v); }

  /* algo que dura un rato: fn(avance 0..1, dt) cada cuadro; al acabar se quita solo */
  dura(s, fn, quita) { const e = { t: 0, s, fn, quita }; this.vivos.push(e); return e; }
  corta(e) { if (e && this.vivos.includes(e)) { this.vivos.splice(this.vivos.indexOf(e), 1); e.quita && e.quita(); } }

  /* aviso en el piso; o = { x, z, giro, radio | largo, ancho | angulo, dura, color, sigue() -> {x, z, giro} } */
  aviso(forma, o) {
    const m = marca(forma, o.color || 0xff3b30); this.G.add(m); m.position.y = this.y0 + 0.02;
    const coloca = (q) => {
      m.rotation.y = q.giro || 0;
      if (forma === "franja") { m.position.x = q.x + Math.sin(q.giro) * o.largo / 2; m.position.z = q.z + Math.cos(q.giro) * o.largo / 2; m.malla.scale.set(o.ancho, o.largo, 1); m.u.uK.value = o.largo * 1.4; m.rotation.y = q.giro + Math.PI; }
      else { m.position.x = q.x; m.position.z = q.z; m.malla.scale.setScalar(o.radio * 2); if (o.angulo) m.u.uAng.value = o.angulo * Math.PI / 360; if (forma === "sector") m.rotation.y = q.giro + Math.PI; }
    };
    coloca(o);
    return this.dura(o.dura, (u) => { if (o.sigue) coloca(o.sigue()); m.u.uA.value = u; m.u.uV.value = Math.min(1, u * 8); }, () => { this.G.remove(m); m.malla.geometry.dispose(); m.malla.material.dispose(); });
  }
  anillo(x, z, radio, color, dura = 0.7) { return this.aviso("anillo", { x, z, radio, color, dura }); }

  /* mancha en el piso que se queda (ácido, charco tóxico, sangre negra) */
  charco(x, z, radio, color, dura, brilla = 0.6) {
    const m = new THREE.Mesh(new THREE.PlaneGeometry(1, 1), new THREE.MeshStandardMaterial({ color, alphaMap: this.manchas[Math.random() < 0.5 ? 0 : 1], transparent: true, depthWrite: false, roughness: 0.32, metalness: 0, envMapIntensity: 0.35, emissive: color, emissiveIntensity: brilla, polygonOffset: true, polygonOffsetFactor: -5, polygonOffsetUnits: -5 }));
    m.rotation.x = -Math.PI / 2; m.rotation.z = azar(0, 6.28); m.position.set(x, this.y0 + 0.014, z); m.renderOrder = 5; this.G.add(m);
    return this.dura(dura, (u) => { const s = radio * 2 / 0.72 * Math.min(1, 0.35 + u * dura / 0.35 * 0.65); m.scale.set(s, s, 1); m.material.opacity = 0.92 * Math.min(1, (1 - u) * dura / 1.2); }, () => { this.G.remove(m); m.geometry.dispose(); m.material.dispose(); });
  }
  salpica(p, c, n = 9, fuerza = 2.2) {
    for (let i = 0; i < n; i++) { const a = azar(0, 6.28), v = azar(0.3, 1) * fuerza; this.gota.echa({ x: p.x, y: p.y, z: p.z, vx: Math.cos(a) * v, vy: azar(0.2, 1) * fuerza, vz: Math.sin(a) * v, vida: azar(0.35, 0.75), t0: azar(0.018, 0.045), t1: 0.012, c, a: 1, cae: 9, piso: this.y0 + 0.02 }); }
  }
  chispas(p, c, n = 10, fuerza = 3) {
    for (let i = 0; i < n; i++) { const a = azar(0, 6.28), v = azar(0.3, 1) * fuerza; this.chispa.echa({ x: p.x, y: p.y, z: p.z, vx: Math.cos(a) * v, vy: azar(-0.3, 1) * fuerza, vz: Math.sin(a) * v, vida: azar(0.15, 0.4), t0: azar(0.02, 0.05), t1: 0.005, c, a: 1, cae: 5 }); }
  }
  /* bocanada en una dirección (dx, dz), abierta `ang` grados */
  soplo(p, dx, dz, o) {
    for (let i = 0; i < (o.n || 6); i++) {
      const a = Math.atan2(dx, dz) + azar(-0.5, 0.5) * (o.ang || 40) * Math.PI / 180, v = azar(0.6, 1) * (o.v || 5);
      this.humo.echa({ x: p.x + azar(-0.05, 0.05), y: p.y + azar(-0.06, 0.06), z: p.z + azar(-0.05, 0.05), vx: Math.sin(a) * v, vy: azar(-0.25, 0.35), vz: Math.cos(a) * v, vida: azar(0.7, 1.15) * (o.vida || 1), t0: 0.10, t1: azar(0.45, 0.8) * (o.t || 1), c: o.c, a: o.a || 0.5, freno: 2.6 });
    }
  }
  lengua() { return new Lengua(this.G); }
  cuadro(dt) {
    this.humo.cuadro(dt); this.gota.cuadro(dt); this.chispa.cuadro(dt);
    for (const e of this.vivos.slice()) { e.t += dt; if (e.t >= e.s) { this.corta(e); continue; } e.fn(e.t / e.s, dt); }
  }
  quita() {
    this.vivos.slice().forEach((e) => this.corta(e));
    this.escena.remove(this.G);
    this.G.traverse((x) => { if (x.geometry) x.geometry.dispose(); if (x.material) x.material.dispose(); });
    this.texturas.concat(this.manchas).forEach((t) => t.dispose());
  }
}
