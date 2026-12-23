"""Pasa un GLB de escenario (sin meshopt) a FBX para Roblox: python glb_a_fbx.py entrada.glb salida.fbx"""
import sys, os, bpy
sys.path.insert(0, os.path.dirname(__file__))
import base
base.limpiar()
bpy.ops.import_scene.gltf(filepath=sys.argv[1])
obs = [o for o in bpy.context.scene.objects if o.type == "MESH"]
n = base.contar_caras(obs)
base.exportar_fbx(sys.argv[2], obs)
print("OK", sys.argv[2], n)
