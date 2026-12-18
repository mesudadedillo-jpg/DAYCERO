/* Agrega al autobús blindado (el camión) las animaciones de motor y marcha:
   motor_apagado, motor_encendido, avanzar (con rebote y humo) y maxima_marcha (arrolla zombis).
   uso: node animar_camion.js autobus.glb zombi_a.glb zombi_b.glb salida.glb   (entradas sin comprimir) */
const { NodeIO, Document } = require("@gltf-transform/core");
const { ALL_EXTENSIONS } = require("@gltf-transform/extensions");
const { mergeDocuments } = require("@gltf-transform/functions");

const [, , SRC, ZA, ZB, DST] = process.argv;
const FPS = 30;
const PI = Math.PI;
const qEje = (ax, ang) => { const s = Math.sin(ang / 2), n = Math.hypot(...ax); return [ax[0] / n * s, ax[1] / n * s, ax[2] / n * s, Math.cos(ang / 2)]; };
const qMul = (a, b) => [a[3] * b[0] + a[0] * b[3] + a[1] * b[2] - a[2] * b[1], a[3] * b[1] - a[0] * b[2] + a[1] * b[3] + a[2] * b[0],
  a[3] * b[2] + a[0] * b[1] - a[1] * b[0] + a[2] * b[3], a[3] * b[3] - a[0] * b[0] - a[1] * b[1] - a[2] * b[2]];
const azar = (() => { let s = 7; return () => ((s = (s * 16807) % 2147483647) / 2147483647); })();

(async () => {
  const io = new NodeIO().registerExtensions(ALL_EXTENSIONS);
  const doc = await io.read(SRC);
  const root = doc.getRoot(), escena = root.getDefaultScene(), buf = root.listBuffers()[0];
  const nodo = (n) => root.listNodes().find((x) => x.getName() === n);

  // carrocería: cuerpo y puerta cuelgan de un nodo que vibra sobre las llantas
  const carro = doc.createNode("carroceria");
  for (const x of escena.listChildren().filter((n) => !n.getName().startsWith("rueda"))) { escena.removeChild(x); carro.addChild(x); }
  escena.addChild(carro);
  const ruedas = ["rueda_dd", "rueda_di", "rueda_td", "rueda_ti"].map(nodo);

  // humo del escape (atrás, abajo a la izquierda)
  const mHumo = doc.createMaterial("humo").setBaseColorFactor([0.52, 0.52, 0.53, 0.55]).setAlphaMode("BLEND").setRoughnessFactor(1).setMetallicFactor(0);
  const esfera = (() => {        // esfera baja de 10x8 caras
    const P = [], N = [], I = [], a = 10, b = 8;
    // nube: cuatro bolas encimadas de distinto tamaño, para que no parezca burbuja
    const bolas = [[0, 0, 0, 1], [0.55, 0.25, 0.2, 0.72], [-0.5, 0.18, -0.25, 0.68], [0.1, 0.55, -0.1, 0.62]];
    for (const [ox, oy, oz, rr] of bolas) {
      const base = P.length / 3;
      for (let j = 0; j <= b; j++) for (let i = 0; i <= a; i++) {
        const th = PI * j / b, ph = 2 * PI * i / a, v = [Math.sin(th) * Math.cos(ph), Math.cos(th), Math.sin(th) * Math.sin(ph)];
        const e = rr * (0.92 + 0.16 * azar());
        P.push(ox + v[0] * e, oy + v[1] * e, oz + v[2] * e); N.push(...v);
      }
      for (let j = 0; j < b; j++) for (let i = 0; i < a; i++) { const p = base + j * (a + 1) + i, q = p + a + 1; I.push(p, q, p + 1, p + 1, q, q + 1); }
    }
    const prim = doc.createPrimitive()
      .setAttribute("POSITION", doc.createAccessor().setType("VEC3").setArray(new Float32Array(P)).setBuffer(buf))
      .setAttribute("NORMAL", doc.createAccessor().setType("VEC3").setArray(new Float32Array(N)).setBuffer(buf))
      .setIndices(doc.createAccessor().setType("SCALAR").setArray(new Uint16Array(I)).setBuffer(buf)).setMaterial(mHumo);
    return doc.createMesh("fx_humo").addPrimitive(prim);
  })();
  const ESCAPE = [-6.0, 0.38, -0.95];
  const humos = [];
  for (let i = 0; i < 8; i++) { const n = doc.createNode("fx_humo_" + i).setMesh(esfera).setTranslation(ESCAPE).setScale([0, 0, 0]); escena.addChild(n); humos.push(n); }

  // zombis fijos (en pose de caminar) que el camión arrolla en máxima marcha
  const zombis = [];
  for (const [f, k] of [[ZA, 2], [ZB, 1]]) {
    const z = await io.read(f);
    const nuevos = new Set(); mergeDocuments(doc, z);
    const escZ = root.listScenes().find((s) => s !== escena);
    const malla = escZ.listChildren()[0].getMesh();
    for (let i = 0; i < k; i++) {
      const n = doc.createNode("zombi_arrollado_" + zombis.length).setMesh(malla).setScale([0, 0, 0]);
      escena.addChild(n); zombis.push(n);
    }
    for (const c of escZ.listChildren()) c.dispose();
    escZ.dispose();
  }
  for (const b of root.listBuffers().slice(1)) { for (const a of root.listAccessors()) if (a.getBuffer() === b) a.setBuffer(buf); b.dispose(); }

  // --- ayudantes para pistas
  function clip(nombre) { return root.listAnimations().find((a) => a.getName() === nombre) || doc.createAnimation(nombre); }
  function pista(anim, nodoX, ruta, tiempos, valores, interp = "LINEAR") {
    const tipo = ruta === "rotation" ? "VEC4" : "VEC3";
    const s = doc.createAnimationSampler().setInterpolation(interp)
      .setInput(doc.createAccessor().setType("SCALAR").setArray(new Float32Array(tiempos)).setBuffer(buf))
      .setOutput(doc.createAccessor().setType(tipo).setArray(new Float32Array(valores.flat())).setBuffer(buf));
    anim.addSampler(s).addChannel(doc.createAnimationChannel().setTargetNode(nodoX).setTargetPath(ruta).setSampler(s));
  }
  const tiempos = (T) => Array.from({ length: Math.round(T * FPS) + 1 }, (_, i) => i / FPS);
  function vibrar(anim, T, amp, frec, cabeceo = 0, golpes = []) {
    const t = tiempos(T);
    // frecuencias enteras por vuelta: el ciclo cierra sin brinco
    const f1 = Math.round(frec * T) / T, f2 = Math.round(frec * 1.7 * T) / T, f3 = Math.round(2 * T) / T;
    pista(anim, carro, "translation", t, t.map((x) => [0, amp * (Math.sin(2 * PI * f1 * x) * 0.6 + Math.sin(2 * PI * f2 * x + 1) * 0.4) + amp * 1.5 * Math.sin(2 * PI * f3 * x) * (cabeceo ? 1 : 0), 0]));
    pista(anim, carro, "rotation", t, t.map((x) => {
      let g = 0; for (const h of golpes) { const d = x - h; if (d > 0 && d < 0.35) g += 0.022 * Math.sin(PI * d / 0.35); }
      return qMul(qEje([0, 0, 1], cabeceo + g + amp * 0.35 * Math.sin(2 * PI * f2 * x)), qEje([1, 0, 0], amp * 0.6 * Math.sin(2 * PI * f1 * x + 2)));
    }));
  }
  function girarRuedas(anim, T, vueltasPorSeg) {
    const t = tiempos(T);
    for (const r of ruedas) pista(anim, r, "rotation", t, t.map((x) => qEje([0, 0, 1], -2 * PI * vueltasPorSeg * x)));
  }
  function ruedasQuietas(anim) { for (const r of ruedas) pista(anim, r, "rotation", [0], [[0, 0, 0, 1]]); }
  function humo(anim, T, periodo, tam, deriva) {
    const t = tiempos(T);
    humos.forEach((n, i) => {
      const fase = i / humos.length;
      const u = t.map((x) => ((x / periodo + fase) % 1));
      const jx = (azar() - 0.5) * 0.5, jz = (azar() - 0.5) * 0.6, gt = 0.8 + 0.4 * azar();
      pista(anim, n, "translation", t, u.map((k) => [ESCAPE[0] - deriva * k + jx * k, ESCAPE[1] + 1.1 * k + 0.35 * k * k, ESCAPE[2] - 0.25 * k + jz * k]));
      pista(anim, n, "rotation", t, u.map((k) => qEje([0.3, 1, 0.2], 2.5 * k + i)));
      pista(anim, n, "scale", t, u.map((k) => { const s = k > 0.95 ? 0 : tam * gt * (0.2 + 0.8 * Math.sqrt(k)) * (k > 0.8 ? 1 - (k - 0.8) * 2.5 : 1); return [s, s * 0.8, s]; }));
    });
  }
  function sinHumo(anim) { for (const n of humos) pista(anim, n, "scale", [0], [[0, 0, 0]], "STEP"); }
  function sinZombis(anim) { for (const n of zombis) pista(anim, n, "scale", [0], [[0, 0, 0]], "STEP"); }

  // motor apagado: todo quieto
  { const a = clip("motor_apagado"); pista(a, carro, "translation", [0, 2], [[0, 0, 0], [0, 0, 0]]); pista(a, carro, "rotation", [0, 2], [[0, 0, 0, 1], [0, 0, 0, 1]]); ruedasQuietas(a); sinHumo(a); sinZombis(a); }
  // motor encendido: vibra en su lugar y echa humo
  { const a = clip("motor_encendido"); vibrar(a, 2, 0.006, 11); ruedasQuietas(a); humo(a, 2, 1.2, 0.3, 1.3); sinZombis(a); }
  // avanzar: ya tenía las llantas; le sumo rebote y humo
  { const a = clip("avanzar"); vibrar(a, 2, 0.009, 6); humo(a, 2, 0.9, 0.3, 2.8); sinZombis(a); }
  // abrir la puerta: con el motor encendido
  { const a = clip("abrir_puerta"); ruedasQuietas(a); sinHumo(a); sinZombis(a); }
  // cualquier otra animación que ya traía el modelo (p. ej. la puerta colgando): motor encendido y sin zombis
  for (const an of root.listAnimations()) if (!["motor_apagado", "motor_encendido", "avanzar", "abrir_puerta"].includes(an.getName())) { ruedasQuietas(an); sinHumo(an); sinZombis(an); }
  // máxima marcha: llantas a 3 vueltas por segundo, nariz arriba, humo negro, y arrolla zombis
  const VMAX = 2 * PI * 0.52 * 3;   // ~9.8 m/s
  {
    const T = 4, a = clip("maxima_marcha"), golpes = [0.8, 1.7, 2.6];
    vibrar(a, T, 0.012, 14, 0.018, golpes); girarRuedas(a, T, 3); humo(a, T, 0.5, 0.36, 5.5);
    const t = tiempos(T), FRENTE = 5.35;
    zombis.forEach((n, i) => {
      const th = golpes[i], z0 = [0.45, -0.55, 0.05][i], lado = z0 >= 0 ? 1 : -1, vrel = VMAX + 1.0;
      const giroEje = [1, 0, lado * 0.6], vuela = 1.35;
      const frente = qEje([0, 1, 0], -PI / 2);      // los zombis miran hacia el camión
      const pos = [], rot = [], esc = [];
      for (const x of t) {
        const d = x - th;
        if (d < -1.25 || d > vuela) { pos.push([FRENTE + 14, 0, z0]); rot.push(frente); esc.push([0, 0, 0]); continue; }
        if (d <= 0) {             // camina hacia el camión mientras el piso corre
          pos.push([FRENTE + 0.25 - vrel * d, 0, z0]); rot.push(frente); esc.push([1, 1, 1]); continue;
        }
        // golpe: sale volando hacia arriba y al lado, girando, y cae detrás
        const vy = 4.6, g = 9.8, ty = (vy + Math.sqrt(vy * vy)) / g;
        const y = Math.max(0, vy * d - 0.5 * g * d * d);
        const enPiso = d > ty;
        const xx = FRENTE + 0.25 - VMAX * 0.45 * Math.min(d, ty) - (enPiso ? VMAX * (d - ty) : 0);
        const zz = z0 + lado * 6.2 * Math.min(d, ty) + (enPiso ? lado * 1.0 * (d - ty) : 0);
        pos.push([xx, y, zz]);
        rot.push(qMul(qEje(giroEje, -lado * 2 * PI * 1.6 * Math.min(d, ty + 0.15)), frente));
        esc.push([1, 1, 1]);
      }
      pista(a, n, "translation", t, pos); pista(a, n, "rotation", t, rot); pista(a, n, "scale", t, esc, "STEP");
    });
  }
  await io.write(DST, doc);
  console.log("listo", root.listAnimations().map((x) => x.getName()).join(", "), "vmax", VMAX.toFixed(1));
})();
