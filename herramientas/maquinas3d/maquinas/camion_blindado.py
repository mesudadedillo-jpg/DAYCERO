"""El camión completo: modela las piezas, las despliega, las hornea, las pinta con la imagen, arma los nodos y las animaciones, y exporta."""
import json, os, pickle, time
import bpy, numpy as np, cv2
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from .piezas import *
from . import camion as C_, horneado as H, fotopintura as FP
from .camion import FOTO, RUEDA, RL, todo, Cadenas

ESTORBA_NO = ('espejos', 'jaula', 'interior', 'bastidor', 'canastilla', 'carga')          # sobre esto no descansan las cadenas


def triangula(M):
    """caras -> triángulos, con el material de cada uno"""
    T, m = [], []
    for f, a in zip(M.F, M.mat):
        for j in range(1, len(f) - 1): T.append((f[0], f[j], f[j + 1])); m.append(a)
    return np.array(T, int).reshape(-1, 3), m

def normal_eslabon(V, largo=ESLABON['largo'], ancho=ESLABON['ancho'], r=ESLABON['r']):
    """normales redondas para el alambre de un eslabón, aunque su corte sea un triángulo"""
    L, R = largo / 2 - ancho / 2, ancho / 2 - r; c = np.column_stack([np.clip(V[:, 0], -L, L), 0 * V[:, 0], 0 * V[:, 0]]); d = (V - c) * (1, 1, 0); d /= np.maximum(np.linalg.norm(d, axis=1, keepdims=True), 1e-9); n = V - c - d * R; return n / np.linalg.norm(n, axis=1, keepdims=True)

def mueve(V, K): return V @ K[:3, :3].T + K[:3, 3]


class CamionBlindado:
    HOJAS = 'ABC'; CLAVE = 'camion'; NOMBRE = 'camion_blindado'     # CLAVE = con qué nombre se guardan sus horneados y texturas

    def __init__(self, nivel='web', carpeta='.', N=2048, imagen=None):
        self.nivel, self.N, self.dir, self.imagen = nivel, N, carpeta, imagen or os.path.join(carpeta, 'ref', 'camion.jpg'); os.makedirs(os.path.join(carpeta, 'tex'), exist_ok=True); Calidad.usa(nivel); self.modela()

    # ------------------------------------------------------------ geometría
    def modela(self):
        self.L = todo(); self.P = {d['n']: d for d in self.L}; self.cad = Cadenas([d['M'].movida(k) for d in self.L if d['n'] not in ESTORBA_NO for k in d['en']]).matrices(); self.eslabones = [k for l in self.cad.values() for k, _ in l]; print('   piezas', len(self.L), 'triángulos únicos', sum(d['M'].triangulos() for d in self.L), 'eslabones', len(self.eslabones))

    def _escena(self, cadenas=True):
        """todo en su lugar: (nombre de la pieza, copia, V, T, materiales)"""
        for d in self.L:
            V = d['M'].verts(); T, m = triangula(d['M'])
            for i, k in enumerate(d['en']): yield d['n'], i, mueve(V, k), T if np.linalg.det(k[:3, :3]) > 0 else T[:, ::-1], m
        if cadenas:
            V = self.P['eslabon0']['M'].verts(); T, m = triangula(self.P['eslabon0']['M']); n = len(V); K = np.array(self.eslabones); yield 'eslabon', 0, (np.einsum('kij,vj->kvi', K[:, :3, :3], V) + K[:, None, :3, 3]).reshape(-1, 3), (T[None] + np.arange(len(K))[:, None, None] * n).reshape(-1, 3), m * len(K)

    def recorta(self, rayos=64):
        """quita las caras que no se alcanzan a ver desde ningún lado (contra la pared, dentro de otra pieza o hacia el piso).
        La puerta no cuenta como estorbo, porque se abre; lo de adentro se queda si se ve por el parabrisas, la entrada o la ventana del chofer"""
        def arbol(nodos, piso):
            Vs, Ts, k = [], [], 0
            for n, i, V, T, m in self._escena(False):
                if (self.P[n]['nodo'] if i == 0 else 'cuerpo') in nodos: q = np.array([not a.startswith('vidrio') for a in m]); Vs.append(V); Ts.append(T[q] + k); k += len(V)
            if piso: Vs.append(np.array([[-3e4, -3e4, 0], [3e4, -3e4, 0], [3e4, 3e4, 0], [-3e4, 3e4, 0]])); Ts.append(np.array([[k, k + 1, k + 2], [k, k + 2, k + 3]]))
            return BVHTree.FromPolygons([Vector(v) for v in np.vstack(Vs)], np.vstack(Ts).tolist(), epsilon=0.)
        fijo, suelto = arbol(('cuerpo', 'pala', 'rueda'), True), arbol(('puerta',), False); i = np.arange(rayos) + .5; f = np.arccos(1 - i / rayos * .97); a = np.pi * (1 + 5 ** .5) * i; D = np.stack([np.sin(f) * np.cos(a), np.sin(f) * np.sin(a), np.cos(f)], 1);  rng = np.random.default_rng(3); antes = despues = 0; u = rng.random((40, 2)); g = lambda x, y, z: np.stack(np.broadcast_arrays(x, y, z), 1); huecos = np.vstack([g(120., -980 + 1960 * u[:20, 0], 1800 + 580 * u[:20, 1]), g(-830 + 750 * u[20:34, 0], -1225., 450 + 1850 * u[20:34, 1]), g(-800 + 600 * u[34:, 0], 1225., 1790 + 520 * u[34:, 1])]); afuera = np.vstack([g(1500., 0 * u[:20, 0], 1700.), g(-1200 + 1300 * u[20:34, 0], -3200., 1650.), g(-500., 3000 + 0 * u[34:, 0], 1700.)])
        vistas = self._desde_afuera()
        for d in self.L:
            M = d['M']; V = M.verts(); antes += M.triangulos()
            if d['nodo'] == 'cadena': despues += M.triangulos(); continue
            ve = vistas[d['n']].copy()
            for ic, K in enumerate(d['en']):
                if d['nodo'] == 'rueda': B = BVHTree.FromPolygons([Vector(v) for v in mueve(V, K)], M.F, epsilon=0.)          # gira: solo cuenta lo que se tapa ella misma
                else: B = suelto if d['nodo'] == 'puerta' and ic == 0 else fijo
                W = mueve(V, K); s = 1 if np.linalg.det(K[:3, :3]) > 0 else -1
                for j, f in enumerate(M.F):
                    if ve[j]: continue
                    p = W[list(f)]; tr = np.stack([np.repeat(p[:1], len(f) - 2, 0), p[1:-1], p[2:]], 1); nt = np.cross(tr[:, 1] - tr[:, 0], tr[:, 2] - tr[:, 0]); at = np.linalg.norm(nt, axis=1); A = at.sum()
                    if A < 1e-9: continue
                    pt = at / A; mayor = int(np.argmax(at)); marcos = {}; tope = 1 if A > 5000 else 2
                    for q in range(int(np.clip(A / 9000, 1, 260)) + (A > 300) + 3 * (A > 3000)):
                        k = mayor if q == 0 else rng.choice(len(pt), p=pt); c = (tr[k].mean(0) if q == 0 else rng.dirichlet((.9, .9, .9)) @ tr[k])
                        if k not in marcos: n = nt[k] / max(at[k], 1e-12) * s; e1 = np.cross(n, (0, 0, 1.) if abs(n[2]) < .9 else (1., 0, 0)); e1 /= max(np.linalg.norm(e1), 1e-9); w = np.cross(n, e1); marcos[k] = n, D[:, :1] * e1 + D[:, 1:2] * w + D[:, 2:] * n
                        n, R = marcos[k]; c0 = c + n * .2; c = Vector(c0); libre = 0
                        for h in range(rayos):
                            if B.ray_cast(c, Vector(R[h]), 9000.)[0] is None:
                                libre += 1
                                if libre >= tope: break
                            if libre + rayos - h - 1 < tope: break
                        if libre >= tope: ve[j] = True; break
                        if d['n'] in ('interior', 'bastidor', 'pared', 'pared_izq', 'marco_entrada', 'techo', 'frente', 'trasera') and q < 24:       # ¿se ve desde afuera por alguna ventana?
                            for t, o in zip(huecos, afuera):
                                r = t - c0; l = np.linalg.norm(r)
                                if r @ n > 0 and l > 1 and (t - o) @ (c0 - t) > 0 and B.ray_cast(c, Vector(r / l), l + 250)[0] is None: ve[j] = True; break
                            if ve[j]: break
            F = [f for f, s in zip(M.F, ve) if s]; m = [a for a, s in zip(M.mat, ve) if s]; us = np.unique(np.concatenate([np.array(f) for f in F])); inv = np.full(len(V), -1); inv[us] = np.arange(len(us)); d['M'] = Malla().mete(V[us], [tuple(int(inv[i]) for i in f) for f in F], m); despues += d['M'].triangulos()
        print('   recorte', antes, '->', despues, 'triángulos únicos')

    def _desde_afuera(self):
        """toma vistas alrededor del camión y apunta qué caras salen en alguna: esas no se quitan nunca"""
        from .foto import mira
        out = {d['n']: np.zeros(len(d['M'].F), bool) for d in self.L}; V, T, P, F, k = [], [], [], [], 0; nom = [d['n'] for d in self.L]
        for n, i, v, t, m in self._escena(False): V.append(v); T.append(t + k); k += len(v); f = np.concatenate([[j] * (len(c) - 2) for j, c in enumerate(self.P[n]['M'].F)]); F.append(f); P.append(np.where([a.startswith('vidrio') for a in m], -1 - nom.index(n), nom.index(n)) if i == 0 or self.P[n]['nodo'] != 'puerta' else np.full(len(t), nom.index(n)))
        V, T, P, F = np.vstack(V), np.vstack(T), np.concatenate(P), np.concatenate(F); c = np.array([-3800., 0, 1300]); cams = [FOTO]
        for i in range(14): a = 2 * np.pi * (i + .3) / 14; cams.append(mira(c + (9500 * np.cos(a), 7600 * np.sin(a), (500, 3600, 1500)[i % 3]), c, 62))
        cams += [mira((2600, -1500, 1700), (-600, 0, 1700), 60), mira((2600, 1500, 2300), (-600, 0, 1500), 60), mira((-1500, -5200, 900), (-1500, 0, 800), 60), mira((-5800, -5200, 900), (-5800, 0, 800), 60), mira((-1500, 5200, 900), (-1500, 0, 800), 60), mira((-5800, 5200, 900), (-5800, 0, 800), 60), mira((-7600, -3000, 6500), (-6000, 0, 2900), 60), mira((-2500, 3500, 6500), (-3500, 0, 2800), 60)]; abierta = [mira((400, -3900, 1700), (-1000, 0, 1500), 60), mira((-1700, -3700, 1800), (-300, 0, 1400), 60), mira((-450, -3300, 2000), (-450, 0, 1200), 70)]
        for j, C in enumerate(cams + abierta):
            q = P >= 0
            if j >= len(cams): q &= ~np.isin(P, [nom.index(d['n']) for d in self.L if d['nodo'] == 'puerta'])
            p, z = C.proyecta(V); t = T[q]; s = (z[t] > 60).all(1); idx, _, _, _ = FP.rasteriza(p, t[s], C.ANCHO, C.ALTO, prof=z); u = np.unique(idx[idx >= 0]); pi, fi = P[q][s][u], F[q][s][u]
            for n in np.unique(pi): out[nom[n]][fi[pi == n]] = True
        return out

    # ------------------------------------------------------------ horno
    def _guarda(self, h): return os.path.join(self.dir, 'tex', f'horno_{self.CLAVE}_{h}_{self.nivel}.pkl')

    def hornea(self, muestras=12, dist=(.55, .05, .010)):
        t = time.time(); self.recorta(); print('   ', round(time.time() - t), 's'); 
        for h in self.HOJAS:
            L = [d for d in self.L if d['hoja'] == h]; D, px = H.despliega([d['M'] for d in L], self.N, escalas=[d['esc'] for d in L]); nom = [d['n'] for d in L]; [d.update(N=normal_eslabon(d['V'])) for d, q in zip(D, L) if q['nodo'] == 'cadena']
            for o in list(bpy.data.objects): bpy.data.objects.remove(o)
            ob = H.malla_uv('horno', D); V, T, k = [], [], 0                       # lo demás solo hace sombra
            for n, i, v, tt, m in self._escena():
                if n in nom and i == 0 and n != 'eslabon': continue
                q = np.array([not a.startswith('vidrio') for a in m]); V.append(v * .001); T.append(tt[q] + k); k += len(v)
            V.append(np.array([[-60, -60, 0], [60, -60, 0], [60, 60, 0], [-60, 60, 0.]])); T.append(np.array([[k, k + 1, k + 2], [k, k + 2, k + 3]])); me = bpy.data.meshes.new('sombra'); me.from_pydata(np.vstack(V).tolist(), [], np.vstack(T).tolist()); bpy.context.collection.objects.link(bpy.data.objects.new('sombra', me)); S = H.hornea_sombras(ob, self.N, muestras, dist)
            P, N, TT, uv, mt, pie, k = [], [], [], [], [], [], 0
            for j, d in enumerate(D): P.append(d['V']); N.append(d['N']); TT.append(d['T'] + k); uv.append(d['uv']); mt += d['mat']; pie += [j] * len(d['T']); k += len(d['V'])
            P, N, TT, uv = map(np.vstack, (P, N, TT, uv)); idx, a, b, _ = FP.rasteriza(uv * self.N - .5, TT, self.N, self.N, holgura=.8); hay = idx >= 0; q = TT[idx[hay]]; w = np.stack([1 - a[hay] - b[hay], a[hay], b[hay]], 1)[..., None]; pos = (P[q] * w).sum(1).astype(np.float32); nor = (N[q] * w).sum(1); nor = (nor / np.maximum(np.linalg.norm(nor, axis=1, keepdims=True), 1e-6)).astype(np.float32); et = sorted(set(mt)); num = {e: i for i, e in enumerate(et)}
            pickle.dump(dict(D=D, nombres=nom, px=px, hay=hay, pos=pos, nor=nor, S=S[hay].astype(np.float16), et=et, mat=np.array([num[m] for m in mt], np.int16)[idx[hay]], pie=np.array(pie, np.int16)[idx[hay]], esc=np.array([d['esc'] for d in L])), open(self._guarda(h), 'wb')); print('   hoja', h, round(time.time() - t), 's')
        pickle.dump({d['n']: d['M'] for d in self.L}, open(self._guarda('mallas'), 'wb'))

    # ------------------------------------------------------------ pintura
    def pinta(self, ajuste=None):
        """ajuste = tono por capa para que, con las luces de la página, se vea como la imagen (camion_tono.json)"""
        t = time.time(); r = os.path.join(os.path.dirname(__file__), 'camion_tono.json'); ajuste = ajuste if ajuste is not None else json.load(open(r)) if os.path.exists(r) else {}; ets = sorted({a for d in self.L for a in d['M'].mat}); capas = sorted({a.split('@')[1] for a in ets}) + ['_copia']; num = {c: i for i, c in enumerate(capas)}; nue = {e: i for i, e in enumerate(ets)}; esc = []; G = {}
        for n, i, V, T, m in self._escena():
            c = np.array([num['_copia'] if i else num[a.split('@')[1]] for a in m]); esc.append((V, T, c, np.array([-1 if i else nue[a] for a in m])))
            if i == 0 and n != 'eslabon':
                for k in np.unique(c): G.setdefault(capas[k], []).append((V, T[c == k]))
        foto = FP.Fotopintura(FOTO, self.imagen, esc, capas, ets); print('   vista de la imagen', round(time.time() - t), 's')
        def geo(c): V, T, k = [], [], 0; [(V.append(v), T.append(q + sum(len(x) for x in V[:-1]))) for v, q in G[c]]; return np.vstack(V), np.vstack(T)
        X = {h: FP.Hoja(pickle.load(open(self._guarda(h), 'rb')), foto) for h in self.HOJAS}; junta = {}
        for h in self.HOJAS: X[h].de_la_foto(geo); X[h].medianas(junta); print('   hoja', h, 'de la imagen: %.0f%%' % (100 * X[h].w.mean()), round(time.time() - t), 's')
        base = {k: v if isinstance(k, tuple) else np.average([b for _, b in v], 0, [a for a, _ in v]) for k, v in junta.items()}; self.base = base; Z = np.load(os.path.join(os.path.dirname(__file__), 'letreros.npz')); le = {k: (Z[k], Z['marco'][i]) for i, k in enumerate(('banda', 'copete', 'transporte'))}
        for h in self.HOJAS: X[h].termina(base, os.path.join(self.dir, 'tex', f'{self.CLAVE}_{h}_{self.nivel}'), self.N, le, ajuste); print('   pintada', h, round(time.time() - t), 's')
        self._fotopintura = foto; np.savez_compressed(os.path.join(self.dir, 'tex', 'capas.npz'), E=foto.E.astype(np.int16), ets=np.array(ets), cad=foto.cad_ancha)

    # ------------------------------------------------------------ armado
    SUELTOS = {}                                                          # piezas que cuelgan aparte: nombre del nodo -> de dónde cuelgan (mm)
    def nodo_de(self, q, i): return q['nodo'] if i == 0 else 'cuerpo'
    def nodo_cadena(self, n, K): return 'puerta' if n in ('D11', 'D12', 'E1') and -866 < K[0, 3] < -44 and K[1, 3] < -1215 else 'pala' if n[0] == 'P' else 'cadenas'
    def deforma(self, V): return V                                        # golpes en la lámina: los agrega la versión atacada

    ORIGEN = np.array([-3845., 0., 0.])                                   # el camión queda centrado en el origen, viendo hacia +X
    BISAGRA = np.array([-52., -1238., 372.]); ESCAPE = np.array([-8300., -760., 430.])

    def _junta(self, partes, centro):
        """partes = [(V, N, T, uv, hoja)] -> malla de Blender en metros con una sola lista de materiales"""
        hojas = [h for h in (*self.HOJAS, 'vidrio') if any(p[4] == h for p in partes)]; V, N, T, U, M, k = [], [], [], [], [], 0
        for v, n, t, u, h, *_ in partes: V.append((v - centro) * .001); N.append(n); T.append(t + k); U.append(u); M += [hojas.index(h)] * len(t); k += len(v)
        V, N, T, U = map(np.vstack, (V, N, T, U)); me = bpy.data.meshes.new('m'); me.from_pydata(V.tolist(), [], T.tolist()); me.uv_layers.new(name='UVMap').data.foreach_set('uv', U[T.ravel()].ravel().astype(np.float32)); [me.materials.append(self.mats[h]) for h in hojas]; me.polygons.foreach_set('material_index', M); me.polygons.foreach_set('use_smooth', [True] * len(T)); me.normals_split_custom_set(N[T.ravel()].tolist()); return me

    def arma(self):
        from . import material
        t = os.path.abspath(os.path.join(self.dir, 'tex')); self.mats = {h: material.con_texturas(f'camion_{h}', f'{t}/{self.CLAVE}_{h}_{self.nivel}') for h in self.HOJAS}
        for m in self.mats.values(): m.use_backface_culling = True; m.node_tree.nodes['Principled BSDF'].inputs['Specular IOR Level'].default_value = .16          # pintura vieja y seca: casi no brilla
        def liso(n, color, rug, alfa=1., luz=0.):
            m = bpy.data.materials.new(n); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = (*color, 1); b.inputs['Roughness'].default_value = rug; b.inputs['Alpha'].default_value = alfa
            if luz: b.inputs['Emission Color'].default_value = (*color, 1); b.inputs['Emission Strength'].default_value = luz
            if alfa < 1: m.surface_render_method = 'BLENDED'
            return m
        v = material.con_texturas('vidrio', f'{t}/{self.CLAVE}_B_{self.nivel}', solo_color=True, rugosidad=.09, alfa=.80); self.mats.update(vidrio=v, humo=liso('humo', (.36, .35, .34), 1., .13), faro=liso('luz_faro', (1., .93, .78), .4, 1., 5.), roja=liso('luz_roja', (1., .035, .02), .4, 1., 5.)); self.mats['vidrio'].use_backface_culling = True
        D = {h: pickle.load(open(self._guarda(h), 'rb')) for h in self.HOJAS}; self.obj = {}; partes = self.partes = {}
        def pon(nodo, d, h, K, eslabon=None): R = K[:3, :3]; partes.setdefault(nodo, []).append((self.deforma(mueve(d['V'], K)), d['N'] @ R.T, d['T'] if np.linalg.det(R) > 0 else d['T'][:, ::-1], d['uv'], h, eslabon))          # eslabon = (variante, lugar) si es de cadena
        for h in self.HOJAS:
            for n, d in zip(D[h]['nombres'], D[h]['D']):
                q = self.P[n]
                if q['nodo'] in ('rueda', 'cadena'): continue
                gl = np.array([a.startswith('vidrio') for a in d['mat']])
                for i, K in enumerate(q['en']):
                    nodo = self.nodo_de(q, i); pon(nodo, dict(d, T=d['T'][~gl]), h, K)
                    if gl.any(): pon('vidrios_puerta' if nodo == 'puerta' else 'vidrios', dict(d, T=d['T'][gl]), 'vidrio', K)
        e = self.eslabones_d = [D['C']['D'][D['C']['nombres'].index(f'eslabon{v}')] for v in range(4)]
        for n, l in self.cad.items():
            for K, v in l: K = K.copy(); nodo = self.nodo_cadena(n, K); K[:3, 3] = self.deforma(K[None, :3, 3])[0]; partes.setdefault(nodo, []).append((mueve(e[v]['V'], K), e[v]['N'] @ K[:3, :3].T, e[v]['T'] if np.linalg.det(K[:3, :3]) > 0 else e[v]['T'][:, ::-1], e[v]['uv'], 'C', (v, K)))
        def objeto(n, me, centro, padre=None):
            o = bpy.data.objects.new(n, me); bpy.context.collection.objects.link(o); o['centro'] = [float(c) for c in centro]; o.location = Vector((centro - (np.array(padre['centro']) if padre else self.ORIGEN)) * .001); o.parent = padre; o.rotation_mode = 'XYZ'; self.obj[n] = o; return o
        raiz = objeto('camion', None, self.ORIGEN); car = objeto('carroceria', None, self.ORIGEN + (0, 0, 700), raiz); cen = self.centros = dict(cuerpo=self.ORIGEN + (0, 0, 700), cadenas=self.ORIGEN + (0, 0, 700), puerta=self.BISAGRA, pala=np.array([300., 0, 400.]), vidrios=self.ORIGEN + (0, 0, 700), vidrios_puerta=self.BISAGRA, **self.SUELTOS)
        for n in ('cuerpo', 'cadenas', 'puerta', 'pala', *self.SUELTOS): objeto(n, self._junta(partes[n], cen[n]), cen[n], car)
        objeto('vidrios', self._junta(partes['vidrios'], cen['cuerpo']), cen['cuerpo'], car); objeto('vidrios_puerta', self._junta(partes['vidrios_puerta'], self.BISAGRA), self.BISAGRA, self.obj['puerta'])
        for n, p, i in (('rueda_dd', 'rueda', 0), ('rueda_di', 'rueda', 1), ('rueda_td', 'rueda_doble', 0), ('rueda_ti', 'rueda_doble', 1)):
            K = self.P[p]['en'][i]; d = D['C']['D'][D['C']['nombres'].index(p)]; pon(n, d, 'C', K); cen[n] = K[:3, 3].copy(); objeto(n, self._junta(partes[n], cen[n]), cen[n], raiz)
        # efectos: humo del escape, faros prendidos y luces rojas de parada
        import bmesh
        for i in range(8): bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=2, radius=.17); me = bpy.data.meshes.new('humo'); bm.to_mesh(me); bm.free(); me.materials.append(self.mats['humo']); me.polygons.foreach_set('use_smooth', [True] * len(me.polygons)); objeto(f'fx_humo_{i}', me, self.ESCAPE, raiz)
        def disco_luz(n, K, c, mat): v = mueve(np.column_stack([c, np.zeros(len(c))]), K); o = K[:3, 3]; me = bpy.data.meshes.new('luz'); me.from_pydata(((v - o) * .001).tolist(), [], [tuple(range(len(c)))]); me.materials.append(self.mats[mat]); objeto(n, me, o, car)
        for s, l in ((-1, 'der'), (1, 'izq')): disco_luz(f'fx_faro_{l}', C_.Camion.en_frente(s * 818, 869, 30), rect(-86, 86, -62, 60, 16, 4), 'faro')
        for y, l in ((-880, 'der'), (762, 'izq')): disco_luz(f'fx_roja_{l}', marco((116.5, y, 2581), (0, 1, 0), (0, 0, 1)), disco(58, 20), 'roja')
        bpy.context.view_layer.update(); print('   triángulos', {n: len(o.data.polygons) if o.data else 0 for n, o in self.obj.items() if not n.startswith('fx')}); return raiz

    # ------------------------------------------------------------ animaciones
    VUELTA = 2 * np.pi * RL * .001
    DURA = dict(motor_apagado=2., motor_encendido=2., avanzar=2 * VUELTA / 3.3, maxima_marcha=14 * VUELTA / 9.8, abrir_puerta=3.6)

    def cuadro(self, a, t):
        """nodo -> (posición extra en metros, giro xyz en radianes, tamaño) en el segundo t de la animación a"""
        s = 2 * np.pi * t / self.DURA[a]; q = {}; an = dict(motor_apagado=0., abrir_puerta=.8, motor_encendido=1., avanzar=1.6, maxima_marcha=2.8)[a]; o = lambda k, f=0.: np.sin(k * s + f); v = dict(avanzar=3.3, maxima_marcha=9.8).get(a, 0.); cero, uno = (0., 0., 0.), (1., 1., 1.)
        q['carroceria'] = ((0, 0, .0004 * o(1) + an * .0011 * (o(23) + .6 * o(31, 1.)) + (v > 0) * an * .0032 * (o(3, .4) + .6 * o(5, 2.))), (an * (.00045 * o(19) + (v > 0) * .0014 * o(2, .7)), an * (.0002 * o(17, .5) + (v > 0) * .0011 * o(3, 1.9)), 0), uno)
        for i, n in enumerate(('dd', 'di', 'td', 'ti')): q['rueda_' + n] = ((0, 0, (v > 0) * .003 * o(4 + i, i)), (0, v * t / (RL * .001), 0), uno)
        ab = 0.
        if a == 'abrir_puerta': f = lambda x: x * x * x * (x * (x * 6 - 15) + 10); ab = np.interp(t, [0, .25, .32, .39, .46], [0, 0, .02, 0, 0]) if t < .46 else f(min((t - .46) / 1.05, 1)) + .035 * np.sin(np.clip((t - 1.40) / .5, 0, 1) * np.pi) if t < 2.35 else 1 - f(min((t - 2.35) / .95, 1)) + .012 * np.sin(np.clip((t - 3.28) / .3, 0, 1) * np.pi)
        q['puerta'] = (cero, (0, 0, np.radians(104) * ab), uno); q['pala'] = ((0, 0, (v > 0) * .002 * o(9)), (0, (v > 0) * an * .0011 * o(11, 1.), 0), uno); chispa = .0001
        pr = a != 'motor_apagado'; q['fx_faro_der'] = q['fx_faro_izq'] = (cero, cero, (1.,) * 3 if pr else (chispa,) * 3); r = a == 'abrir_puerta' and .30 < t < 3.45
        for l, k in (('der', 0), ('izq', 1)): q['fx_roja_' + l] = (cero, cero, (1. if r and (int(t / .3) + k) % 2 else chispa,) * 3)
        for i in range(8):
            if not pr: q[f'fx_humo_{i}'] = (cero, cero, (chispa,) * 3); continue
            u = (t / self.DURA[a] * (1 if a != 'maxima_marcha' else 3) + i / 8) % 1; e = np.sin(np.pi * u ** .6) * (.35 + 1.5 * u) + chispa; q[f'fx_humo_{i}'] = ((-(.25 + .30 * v) * u - .05, -.10 * u + .05 * np.sin(i * 2.4) * u, .55 * u ** 1.2 / (1 + .15 * v)), (0, 0, i + u), (e,) * 3)
        return q

    def anima(self, fps=30):
        """una pista de NLA por animación en cada nodo; el exportador de glTF junta las que se llaman igual"""
        bpy.context.scene.render.fps = fps; self.animados = sorted(self.cuadro('avanzar', 0)); reposo = {n: tuple(self.obj[n].location) for n in self.animados}; [setattr(self.obj[n], 'scale', (1e-4,) * 3) for n in self.animados if n.startswith('fx_')]
        for a, dura in self.DURA.items():
            m = int(round(dura * fps)); C = [self.cuadro(a, dura * i / m) for i in range(m + 1)]; x = np.arange(m + 1) * dura * fps / m
            for n in self.animados:
                o = self.obj[n]; act = bpy.data.actions.new(f'{a}_{n}'); sl = act.slots.new(id_type='OBJECT', name=n); cb = act.layers.new('capa').strips.new(type='KEYFRAME').channelbag(sl, ensure=True); L, R, S = (np.array([c[n][k] for c in C], float) for k in range(3)); L = L + reposo[n]
                for ruta, Y in (('location', L), ('rotation_euler', R), ('scale', S)):
                    quieta = np.ptp(Y, axis=0).max() < 1e-7
                    for k in range(3):
                        f = cb.fcurves.new(ruta, index=k); X, y = (x[[0, -1]], Y[[0, -1], k]) if quieta else (x, Y[:, k]); f.keyframe_points.add(len(X)); co = np.empty(len(X) * 2, np.float32); co[::2] = X; co[1::2] = y; f.keyframe_points.foreach_set('co', co); f.keyframe_points.foreach_set('interpolation', [0 if n.startswith('fx_roja') else 1] * len(X)); f.update()
                ad = o.animation_data_create(); tr = ad.nla_tracks.new(); tr.name = a; st = tr.strips.new(a, 0, act); st.action_slot = sl; st.name = a; st.extrapolation = 'NOTHING'; tr.mute = a != 'motor_apagado'

    def a_glb(self, ruta):
        bpy.ops.export_scene.gltf(filepath=ruta, export_format='GLB', export_animations=True, export_animation_mode='NLA_TRACKS', export_force_sampling=False, export_optimize_animation_size=False, export_yup=True, export_image_format='AUTO', export_apply=False, export_extras=False)
