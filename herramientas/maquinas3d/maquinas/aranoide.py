"""El Arañoide completo: junta Cuerpo + ocho Patas, les pone textura, esqueleto y animaciones, y exporta."""
import json, os, pickle
import bpy, numpy as np
from mathutils import Matrix
from .piezas import Calidad, Malla
from .pata import Pata
from .cuerpo import Cuerpo
from .aligera import solo_visible
from .movimientos import Movimientos, PATAS
from .fotometal import Fotometal
from . import horneado as H, metal, material, postura

MATS = list(metal.METALES)
PADRE = dict(coxa='cuerpo', femur='coxa', tibia='femur', eslabon='tibia', dedo_a='eslabon', dedo_b='eslabon', camisa='coxa', vastago='tibia', camisa_tobillo='tibia', vastago_tobillo='eslabon', vastago_a='dedo_a', vastago_b='dedo_b')
ORDEN = 'coxa femur tibia eslabon dedo_a dedo_b camisa vastago camisa_tobillo vastago_tobillo vastago_a vastago_b'.split()      # primero los padres
NOMBRE = dict(coxa='cadera', eslabon='tobillo')            # los nombres de nodo que ya usa la página: pata_izq_1_cadera, _femur, _tibia...
LARGO = dict(coxa=300, femur=700, tibia=650, eslabon=170, dedo_a=430, dedo_b=430, camisa=380, vastago=320, camisa_tobillo=230, vastago_tobillo=220, vastago_a=140, vastago_b=160)
# marco de la pieza (x a lo largo, y arriba) -> marco de un hueso de Blender (y a lo largo, z arriba)
HUESO = np.array([[0, 1., 0, 0], [0, 0, 1., 0], [1., 0, 0, 0], [0, 0, 0, 1.]])


def nodo(n):
    """pata_izq_1_coxa -> pata_izq_1_cadera"""
    a, l, i, t = n.split('_', 3); return f'{a}_{l}_{i}_{NOMBRE.get(t, t)}'


class Aranoide:
    def __init__(self, nivel='web', carpeta='.', N=2048):
        self.nivel, self.N, self.dir = nivel, N, carpeta; os.makedirs(os.path.join(carpeta, 'tex'), exist_ok=True); Calidad.usa(nivel); self.mov = Movimientos()

    # ------------------------------------------------------------ piezas y texturas
    def _guarda(self, c): return os.path.join(self.dir, 'tex', f'horno_{c}_{self.nivel}.pkl')

    def hornea(self, muestras=12):
        """despliega y hornea; el resultado se guarda para poder repintar sin volver a hornear"""
        corta = (lambda m: m) if self.nivel == 'alta' else solo_visible
        P = [corta(Pata.tramo(n)) for n in Pata.TRAMOS]; print('pata', sum(p.triangulos() for p in P), 'triángulos'); D, d = H.despliega(P, self.N); pos = postura.pata(np.array([1029., 0, 635.]), 0., 42.3, -51.5, -69., -73.); self._horno('pata', D, d, [pos[n] for n in Pata.TRAMOS], Pata.TRAMOS, muestras)
        todo = corta(Cuerpo.todo()); V = todo.verts(); A, B = Malla(), Malla()
        for f, m in zip(todo.F, todo.mat): (B if V[list(f)][:, 2].mean() < 836 or m == 'acero2' else A).mete(V[list(f)], [tuple(range(len(f)))], m)
        P = [Malla().mete(X.verts(), X.F, X.mat, True) for X in (A, B)]; print('cuerpo', [p.triangulos() for p in P], 'triángulos'); D, d = H.despliega(P, self.N, escalas=[1., .55]); self._horno('cuerpo', D, d, None, ['arriba', 'abajo'], muestras)      # el chasis va casi escondido: le toca menos textura

    def _horno(self, c, D, d, mat, nombres, muestras):
        o = H.malla_uv('horno_' + c, D, mat); S = H.hornea_sombras(o, self.N, muestras); G = H.cuadricula(D, self.N, MATS); bpy.data.objects.remove(o); pickle.dump(dict(D=D, pxmm=d, S=S.astype(np.float16), pos=G[0], nor=G[1].astype(np.float16), ide=G[2], pie=G[3], tramos=nombres, mats=MATS), open(self._guarda(c), 'wb'))

    def pinta(self, imagen=None):
        """pinta el metal; con la imagen a la mano, el desgaste se copia de ella"""
        d = {c: pickle.load(open(self._guarda(c), 'rb')) for c in ('pata', 'cuerpo')}; imagen = imagen or os.path.join(self.dir, 'ref', 'aranoide.jpg'); F = None
        if os.path.exists(imagen): F = Fotometal(imagen, dict(pata=dict(zip(d['pata']['tramos'], d['pata']['D'])), cuerpo=d['cuerpo']['D']))
        for c in ('pata', 'cuerpo'): metal.pinta(d[c], c, os.path.join(self.dir, 'tex', f'{c}_{self.nivel}'), self.N, F and F.hoja(c, d[c]))

    # ------------------------------------------------------------ esqueleto
    def arma(self):
        dp, dc = (pickle.load(open(self._guarda(c), 'rb')) for c in ('pata', 'cuerpo')); t = os.path.abspath(os.path.join(self.dir, 'tex')); mp = material.con_texturas('metal_patas', f'{t}/pata_{self.nivel}'); mc = material.con_texturas('metal_cuerpo', f'{t}/cuerpo_{self.nivel}', True, 5.)
        self.mallas = {n: material.malla(n, d, mp) for n, d in zip(dp['tramos'], dp['D'])}; self.mallas.update({n: material.malla('cuerpo_' + n, d, mc) for n, d in zip(dc['tramos'], dc['D'])})
        # postura de descanso: de pie, simétrica
        self.base = self.mov.coloca((0, 0, 0, 0, 0, 0), self.mov.pie0); self.base['cuerpo'] = np.eye(4)
        ad = bpy.data.armatures.new('Aranoide'); arm = bpy.data.objects.new('Aranoide', ad); bpy.context.collection.objects.link(arm); self.arm = arm; bpy.context.view_layer.objects.active = arm; bpy.ops.object.mode_set(mode='EDIT'); self.rep = {}
        def hueso(n, M, largo, padre):
            b = ad.edit_bones.new(n); B = M @ HUESO; b.head = B[:3, 3] * .001; b.tail = (B[:3, 3] + B[:3, 1] * largo) * .001; b.align_roll(B[:3, 2]); b.parent = ad.edit_bones[padre] if padre else None; b.use_deform = True; self.rep[n] = np.array(b.matrix)
        C = np.eye(4); C[:3, 3] = (0, 0, 900); self.marco_cuerpo = C; hueso('raiz', np.eye(4), 400, None); hueso('cuerpo', C, 500, 'raiz')
        for p in PATAS:
            for k in ORDEN: hueso(nodo(f'{p}_{k}'), self.base[f'{p}_{k}'], LARGO[k], 'cuerpo' if k == 'coxa' else nodo(f'{p}_{PADRE[k]}'))
        bpy.ops.object.mode_set(mode='OBJECT'); self.padres = {b.name: b.parent.name if b.parent else None for b in ad.bones}; ad.display_type = 'STICK'
        for b in arm.pose.bones: b.rotation_mode = 'QUATERNION'
        # cada pieza cuelga de su hueso
        def cuelga(nom, me, M, hueso):
            o = bpy.data.objects.new(nom, me); bpy.context.collection.objects.link(o); o.parent = arm; o.parent_type = 'BONE'; o.parent_bone = hueso; b = ad.bones[hueso]; cola = np.array(b.matrix_local) @ np.array(Matrix.Translation((0, b.length, 0))); W = M.copy(); W[:3, 3] *= .001; o.matrix_basis = Matrix(np.linalg.inv(cola) @ W); return o
        self.cuelga = cuelga; self.objetos = [cuelga('chasis_' + n, self.mallas[n], np.eye(4), 'cuerpo') for n in ('arriba', 'abajo')]
        for p in PATAS: self.objetos += [cuelga(nodo(f'{p}_{k}') + '_malla', self.mallas[k], self.base[f'{p}_{k}'], nodo(f'{p}_{k}')) for k in Pata.TRAMOS]
        bpy.context.view_layer.update(); return arm

    # ------------------------------------------------------------ animación
    def _bases(self, pose):
        """matrices de los tramos (mm) -> giro y posición de cada hueso respecto a su descanso"""
        W = {'raiz': self.rep['raiz']}; X = pose['cuerpo'] @ self.marco_cuerpo @ HUESO; X = X.copy(); X[:3, 3] *= .001; W['cuerpo'] = X
        for p in PATAS:
            for k in Pata.TRAMOS: X = pose[f'{p}_{k}'] @ HUESO; X[:3, 3] *= .001; W[nodo(f'{p}_{k}')] = X
        out = {}
        for n, X in W.items():
            q = self.padres[n]; out[n] = np.linalg.inv(self.rep[n]) @ X if q is None else np.linalg.inv(np.linalg.inv(self.rep[q]) @ self.rep[n]) @ np.linalg.inv(W[q]) @ X
        return out

    def accion(self, nombre, poses, fps=30):
        """crea una acción de Blender con una lista de posturas (una por cuadro)"""
        ns = list(self.padres); L = {n: [] for n in ns}; Qs = {n: [] for n in ns}
        for pose in poses:
            for n, B in self._bases(pose).items():
                M = Matrix(B); q = M.to_quaternion(); a = Qs[n][-1] if Qs[n] else None
                if a is not None and sum(x * y for x, y in zip(a, q)) < 0: q = -q
                Qs[n].append(tuple(q)); L[n].append(tuple(M.to_translation()))
        act = bpy.data.actions.new(nombre); sl = act.slots.new(id_type='OBJECT', name='Aranoide'); st = act.layers.new('capa').strips.new(type='KEYFRAME'); cb = st.channelbag(sl, ensure=True); m = len(poses); x = np.arange(1, m + 1, dtype=np.float32)
        def curva(ruta, i, y, grupo):
            f = cb.fcurves.new(ruta, index=i); f.keyframe_points.add(m); co = np.empty(m * 2, np.float32); co[::2] = x; co[1::2] = y; f.keyframe_points.foreach_set('co', co); f.keyframe_points.foreach_set('interpolation', [1] * m); f.update()
        for n in ns:
            Q, P = np.array(Qs[n]), np.array(L[n])
            if n != 'raiz':
                for i in range(4): curva(f'pose.bones["{n}"].rotation_quaternion', i, Q[:, i], n)
            if n in ('cuerpo',) or np.abs(P - 0).max() > 1e-4:
                for i in range(3): curva(f'pose.bones["{n}"].location', i, P[:, i], n)
        act.use_fake_user = True; act.use_frame_range = True; act.frame_start, act.frame_end = 1, m; return act

    def anima(self, fps=30):
        s = bpy.context.scene; s.render.fps = fps; self.acciones = {}
        for a, dura in self.mov.DURA.items(): n = int(round(dura * fps)); self.acciones[a] = self.accion(a, [self.mov.cuadro(a, dura * i / n) for i in range(n + 1)], fps)
        self.acciones['pose_imagen'] = self.accion('pose_imagen', [self.pose_imagen()] * 2, fps); return self.acciones

    @staticmethod
    def pose_imagen():
        """la postura exacta que tiene en la imagen de referencia (se midió junto con la cámara)"""
        J = json.load(open(os.path.join(os.path.dirname(__file__), 'aranoide_foto.json'))); out = dict(cuerpo=np.array(J['cuerpo']))
        for n, a in J['patas'].items(): out.update({f"pata_{'der' if n[0] == 'I' else 'izq'}_{n[1]}_{k}": M for k, M in postura.pata(np.array(a[0]), *a[1:]).items()})
        return out

    def a_glb(self, ruta):
        self.usa('caminar'); bpy.ops.export_scene.gltf(filepath=ruta, export_format='GLB', export_animations=True, export_animation_mode='ACTIONS', export_force_sampling=True, export_optimize_animation_size=False, export_yup=True, export_image_format='AUTO', export_apply=False, export_def_bones=False, export_extras=False)

    def usa(self, accion):
        """pone una acción (o ninguna) en el esqueleto"""
        ad = self.arm.animation_data_create(); ad.action = self.acciones.get(accion) if isinstance(accion, str) else accion
        if ad.action is not None: ad.action_slot = ad.action.slots[0]
        else:
            for b in self.arm.pose.bones: b.matrix_basis = Matrix.Identity(4)

