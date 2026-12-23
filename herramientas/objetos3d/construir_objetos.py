"""python construir_objetos.py salida [objeto …]   →  salida/glb, salida/fbx y salida/texturas (después: node a_web.mjs)"""
import importlib, os, sys, time
import bpy   # primero Blender: de ahí salen mathutils y bmesh
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, AQUI)
CLASES = dict(maletin_bark='bark.Maletin', dron_mensajero='bark.Dron', capsula_medica='bark.Capsula', jeringa_milagrosa='dosis.Milagrosa', jeringa_infectada='dosis.Infectada', frascos_dosis='dosis.Frascos',
              camara_seguridad='escuela.Camara', lockers='escuela.Lockers', expendedora='escuela.Expendedora', extintor_pared='escuela.Extintor', barricada='escuela.Barricada', trampa_piso='escuela.Trampa', quiste='colmena.Quiste')
if __name__ == '__main__':
    args = [a for a in sys.argv[1:] if not a.startswith('--')]; sal = os.path.abspath(args[0]); rapido = '--rapido' in sys.argv; [os.makedirs(os.path.join(sal, d), exist_ok=True) for d in ('glb', 'fbx', 'texturas')]
    for n in args[1:] or CLASES:
        t = time.time(); mod, cl = CLASES[n].split('.'); O = getattr(importlib.import_module(mod), cl)()
        if rapido: O.tex = 512
        O.cerrar(); O.desplegar(); O.hornear(os.path.join(sal, 'texturas'), 3 if rapido else 6); O.montar(); O.a_glb(os.path.join(sal, 'glb', n+'.glb')); tr = O.tris()
        mx = 0 if rapido else O.a_fbx(os.path.join(sal, 'fbx', n+'.fbx')); print('LISTO', n, 'triángulos', tr, 'malla mayor en Roblox', mx, round(time.time()-t), 's', flush=True)
