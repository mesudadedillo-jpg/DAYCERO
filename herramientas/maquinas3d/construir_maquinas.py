"""Construye el Arañoide y el camión blindado: modela, hornea sombras, pinta con la imagen, arma, anima y guarda todos los archivos.
uso: python construir_maquinas.py [aranoide | guadanas | camion | atacado | todo] [carpeta_de_salida] [--repintar]
     (con Blender como módulo de Python, igual que construir_todo.py; además pide: pip install xatlas opencv-python scipy meshoptimizer)

salida/
  web/      aranoide.glb  camion_blindado.glb        con todas las animaciones, viendo hacia +X, para el visor de la página
  blender/  aranoide.blend  camion_blindado.blend    con texturas adentro y la cámara de tu imagen puesta (Numpad 0)
  roblox/   aranoide.fbx  camion_blindado.fbx  animaciones/aranoide_caminar.fbx …
  trabajo/  texturas y horneados intermedios; con --repintar se aprovechan y no se vuelve a hornear
"""
import os, shutil, subprocess, sys, time
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, AQUI)
import json, bpy
from maquinas import salidas as S
from maquinas.aranoide import Aranoide
from maquinas.camion_blindado import CamionBlindado
from maquinas.guadana import AranoideGuadanas
from maquinas.camion_atacado import CamionAtacado

DATO = lambda n: json.load(open(os.path.join(AQUI, 'maquinas', n)))
IMAGEN = lambda n: os.path.join(AQUI, 'imagenes', n + '.jpg')


def aprieta(ruta):
    """texturas a webp y malla comprimida (necesita Node y haber corrido npm install en esta carpeta); si no se puede, el .glb se queda como está"""
    if not shutil.which('node') or not os.path.isdir(os.path.join(AQUI, 'node_modules')): print('   sin comprimir:', ruta); return
    t = ruta + '.tmp.glb'; r = subprocess.run(['node', os.path.join(AQUI, 'aprieta.mjs'), ruta, t, '2048', '1024', '88'], capture_output=True, text=True)
    if r.returncode == 0: os.replace(t, ruta); print('  ', r.stdout.strip().splitlines()[-1][:160])
    else: print('   no se pudo comprimir:', r.stderr[-300:])


def aranoide(sal, hornea=True):
    A = Aranoide('web', os.path.join(sal, 'trabajo')); S.limpia()
    if hornea: A.hornea()
    S.limpia(); A.pinta(IMAGEN('aranoide')); S.limpia(); A.arma(); A.anima(); g = os.path.join(sal, 'web', 'aranoide.glb'); A.a_glb(g); aprieta(g)
    S.limpia(); A.arma(); A.anima(); A.usa('pose_imagen'); s = bpy.context.scene; s.frame_start, s.frame_end = 1, 91; S.a_blend(os.path.join(sal, 'blender', 'aranoide.blend'), DATO('aranoide_foto.json')['camara'], IMAGEN('aranoide'))
    return S.aranoide_roblox(A, os.path.join(sal, 'roblox'))



def guadanas(sal, hornea=True):
    """el Arañoide con guadañas: usa las texturas del Arañoide, así que primero hay que haber construido ese"""
    A = AranoideGuadanas('web', os.path.join(sal, 'trabajo')); S.limpia()
    if hornea: A.hornea_guadana()
    S.limpia(); A.pinta_guadana(); S.limpia(); A.arma(); A.anima(); g = os.path.join(sal, 'web', 'aranoide_guadanas.glb'); A.a_glb(g); aprieta(g)
    S.limpia(); A.arma(); A.anima(); A.usa('reposo'); s = bpy.context.scene; s.frame_start, s.frame_end = 1, 91; S.a_blend(os.path.join(sal, 'blender', 'aranoide_guadanas.blend'), DATO('aranoide_foto.json')['camara'], IMAGEN('aranoide'))
    return S.aranoide_roblox(A, os.path.join(sal, 'roblox'))


def camion(sal, hornea=True, Clase=CamionBlindado):
    X = Clase('web', os.path.join(sal, 'trabajo'), imagen=IMAGEN('camion')); S.limpia()
    if hornea: X.hornea()
    S.limpia(); X.pinta(); S.limpia(); X.arma(); X.anima(); g = os.path.join(sal, 'web', X.NOMBRE + '.glb'); X.a_glb(g); aprieta(g)
    S.limpia(); X.arma(); X.anima(); s = bpy.context.scene; s.frame_start, s.frame_end = 1, 121; S.a_blend(os.path.join(sal, 'blender', X.NOMBRE + '.blend'), DATO('camion_datos.json')['camara'], IMAGEN('camion'), X.ORIGEN, estudio=False)
    return S.camion_roblox(X, os.path.join(sal, 'roblox'))


def atacado(sal, hornea=True): return camion(sal, hornea, CamionAtacado)


if __name__ == '__main__':
    v = [a for a in sys.argv[1:] if not a.startswith('--')]; que = v[0] if v else 'todo'; sal = os.path.abspath(v[1] if len(v) > 1 else 'salida'); t = time.time(); [os.makedirs(os.path.join(sal, d), exist_ok=True) for d in ('web', 'blender', 'roblox', 'trabajo')]
    for n, f in (('aranoide', aranoide), ('guadanas', guadanas), ('camion', camion), ('atacado', atacado)):
        if que in (n, 'todo'): r = f(sal, '--repintar' not in sys.argv); print('LISTO', n, round(time.time() - t), 's; triángulos por malla en Roblox:', r, flush=True)
