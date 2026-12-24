"""¿están sanos los GLB? sin piezas sueltas (hueso neutro), sin números rotos y con sus animaciones: python comprueba.py modelo.glb…"""
import sys,json,struct,numpy as np
mal=0
for r in sys.argv[1:]:
    b=open(r,'rb').read(); m=struct.unpack('<I',b[12:16])[0]; j=json.loads(b[20:20+m]); o=20+m+8; q=[]
    if any('neutral' in (n.get('name') or '').lower() for n in j['nodes']): q.append('piezas sin hueso')
    for a in j['accessors']:
        if a['componentType']!=5126 or 'bufferView' not in a: continue
        v=j['bufferViews'][a['bufferView']]
        if 'extensions' in v: continue
        w={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4,'MAT4':16}[a['type']]; x=np.frombuffer(b,np.float32,a['count']*w,o+v.get('byteOffset',0)+a.get('byteOffset',0))
        if not np.isfinite(x).all(): q.append('números rotos'); break
    t=sum(j['accessors'][p['indices']]['count']//3 for me in j['meshes'] for p in me['primitives'])
    if q or '-v' in sys.argv: print(r.split('/')[-1],q,t,'triángulos',[a['name'] for a in j.get('animations',[])])
    mal+=bool(q)
print('revisados',len(sys.argv)-1,'con problemas',mal)
