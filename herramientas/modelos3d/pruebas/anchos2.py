import numpy as np, sys
from PIL import Image
from scipy import ndimage
ref = np.array(Image.open('/mnt/user-data/uploads/e019ab97-image.webp').convert('L')).astype(int) < 185
lab,_=ndimage.label(ref)
def comp(x0,x1):
    c=lab[:60,x0:x1]; v=np.bincount(c[c>0]).argmax(); m=lab==v; m[:,:x0]=0; m[:,x1:]=0; return m
def nuestro(n,l):
    a=np.array(Image.open(f"/tmp/_cmp_{n}_{l}.png").convert('RGBA'))[:,:,3]>128
    lo,_=ndimage.label(a); return lo==np.bincount(lo[lo>0]).argmax()
def perfil(m):
    ys,xs=np.nonzero(m); top,bot=ys.min(),ys.max()
    hy=top+int(0.06*(bot-top)); cx=np.nonzero(m[hy])[0].mean()
    for y in range(top+int(0.4*(bot-top)), bot):
        if not m[y,int(cx)-1:int(cx)+2].any(): cr=y; break
    D=cr-top; res={}
    for f in np.arange(0.20,1.0,0.04):
        y=int(top+f*D); l,k=ndimage.label(m[y]); segs=[np.nonzero(l==i)[0] for i in range(1,k+1)]
        s=min(segs,key=lambda s:0 if s.min()<=cx<=s.max() else min(abs(s.min()-cx),abs(s.max()-cx)))
        res[round(f,2)]=(len(s)/D,k)
    # piernas: ancho de cada pierna (promedio de los 2 segmentos más cercanos al centro) bajo la entrepierna
    for f in np.arange(1.04,1.8,0.08):
        y=int(top+f*D)
        if y>=m.shape[0] or y>bot: break
        l,k=ndimage.label(m[y]); segs=sorted([np.nonzero(l==i)[0] for i in range(1,k+1)],key=lambda s:abs(s.mean()-cx))[:2]
        res[round(f,2)]=(np.mean([len(s) for s in segs])/D,k)
    return res
pares=[("fem espalda",comp(110,235),nuestro("f","espalda")),("hom espalda",comp(230,365),nuestro("m","espalda")),("fem frente",comp(0,125),nuestro("f","frente")),("hom frente",comp(360,480),nuestro("m","frente"))]
for nom,a,b in pares:
    pa,pb=perfil(a),perfil(b); print(nom," f(desde coronilla, 1=entrepierna) ref nuestro dif%")
    print("  "+"  ".join(f"{t:.2f}:{pa[t][0]:.3f}/{pb[t][0]:.3f}({100*(pb[t][0]-pa[t][0])/pa[t][0]:+.0f}{'' if pa[t][1]==pb[t][1] else '*'})" for t in sorted(pa) if t in pb))
