"""Formas básicas en metros (Z hacia arriba, el frente mira a +X). Cada función devuelve un bmesh con dos capas de UV:
«uv» en metros (así toda pieza recibe la misma cantidad de pixeles por centímetro) y «calca» de 0 a 1 para letreros."""
import math, random
import bmesh
from mathutils import Vector, Matrix, Euler

EJE = {'z': Matrix.Identity(4), 'x': Matrix.Rotation(math.pi/2, 4, 'Y'), 'y': Matrix.Rotation(-math.pi/2, 4, 'X'),
       '-z': Matrix.Rotation(math.pi, 4, 'X'), '-x': Matrix.Rotation(-math.pi/2, 4, 'Y'), '-y': Matrix.Rotation(math.pi/2, 4, 'X')}


def M(pos=(0, 0, 0), rot=(0, 0, 0), eje='z', esc=(1, 1, 1)):
    return Matrix.Translation(Vector(pos)) @ Euler([math.radians(a) for a in rot]).to_matrix().to_4x4() @ EJE[eje] @ Matrix.Diagonal((*esc, 1))


def nuevo():
    bm = bmesh.new(); bm.loops.layers.uv.new('uv'); bm.loops.layers.uv.new('calca'); return bm


def uv_caja(bm):
    """proyección por la cara dominante, en metros"""
    bm.normal_update(); L = bm.loops.layers.uv['uv']
    for f in bm.faces:
        n = f.normal; a = [abs(n.x)*1.001, abs(n.y), abs(n.z)*1.002]; k = a.index(max(a))
        for l in f.loops:
            c = l.vert.co
            l[L].uv = ((c.y if n.x > 0 else -c.y, c.z) if k == 0 else (-c.x if n.y > 0 else c.x, c.z) if k == 1 else (c.x, c.y if n.z > 0 else -c.y))


def biselar(bm, b, seg=1, ang=30):
    if b <= 0: return
    bm.normal_update()
    es = [e for e in bm.edges if len(e.link_faces) == 2 and e.calc_face_angle(0) > math.radians(ang)]
    if es: bmesh.ops.bevel(bm, geom=es, offset=b, segments=seg, profile=.5, affect='EDGES', clamp_overlap=True, offset_type='OFFSET')


def caja(tam, b=0.0, seg=1):
    bm = nuevo(); bmesh.ops.create_cube(bm, size=1, matrix=Matrix.Diagonal((*tam, 1))); biselar(bm, min(b, min(tam)*.45), seg); uv_caja(bm); return bm


def rrect(w, h, r, n=4):
    p = []
    for cx, cy, a0 in ((w/2-r, h/2-r, 0), (-w/2+r, h/2-r, 90), (-w/2+r, -h/2+r, 180), (w/2-r, -h/2+r, 270)):
        for i in range(n+1):
            a = math.radians(a0+90*i/n); p.append((cx+r*math.cos(a), cy+r*math.sin(a)))
    return p


def prisma(poli, alto, b=0.0, seg=1, ang=50):
    """polígono (XY, antihorario) levantado en Z y centrado; el bisel va solo en las aristas de tapa y esquinas vivas"""
    bm = nuevo(); v = [bm.verts.new((x, y, -alto/2)) for x, y in poli]; w = [bm.verts.new((x, y, alto/2)) for x, y in poli]; n = len(poli)
    bm.faces.new(v[::-1]); bm.faces.new(w)
    for i in range(n): bm.faces.new((v[i], v[(i+1) % n], w[(i+1) % n], w[i]))
    biselar(bm, b, seg, ang)
    grandes = [f for f in bm.faces if len(f.verts) > 4]
    if grandes: bmesh.ops.triangulate(bm, faces=grandes)
    uv_caja(bm); return bm


def torno(perfil, lados=24, a0=0, a1=360):
    """perfil [(radio, z)] girado sobre Z. Cada tramo de pared o de disco es una isla de UV."""
    bm = nuevo(); L = bm.loops.layers.uv['uv']; C = bm.loops.layers.uv['calca']; cerrado = abs(a1-a0) >= 359.9; m = lados if cerrado else lados+1
    an = [math.radians(a0+(a1-a0)*i/lados) for i in range(lados+1)]; aros = []
    for r, z in perfil:
        aros.append([bm.verts.new((0, 0, z))] if r < 1e-6 else [bm.verts.new((r*math.cos(a), r*math.sin(a), z)) for a in an[:m]])
    largo = 0; arc = (an[-1]-an[0]); z0, z1 = perfil[0][1], perfil[-1][1]
    for k in range(len(perfil)-1):
        (r0, za), (r1, zb) = perfil[k], perfil[k+1]; d = math.hypot(r1-r0, zb-za)
        if d < 1e-7: continue
        disco = abs(r1-r0) > abs(zb-za)*1.2; R = max(r0, r1)
        for i in range(lados):
            j = (i+1) % m; A, B = aros[k], aros[k+1]
            vs = [(A[0], None)] if len(A) == 1 else [(A[i], i), (A[j], i+1)]
            vt = [(B[0], None)] if len(B) == 1 else [(B[j], i+1), (B[i], i)]
            if len(vs)+len(vt) < 3: continue
            f = bm.faces.new([v for v, _ in vs+vt])
            for l, (v, q), z in zip(f.loops, vs+vt, [0]*len(vs)+[1]*len(vt)):
                q = i+.5 if q is None else q
                l[L].uv = (v.co.x, v.co.y if zb >= za and r1 < r0 else -v.co.y) if disco else (an[0]*R+arc*R*q/lados, largo+d*z)
                l[C].uv = (q/lados, (v.co.z-z0)/((z1-z0) or 1))
        largo += d
    bm.normal_update(); return bm


def cil(r, alto, b=0.0, lados=20, r2=None, tapas=True):
    r2 = r if r2 is None else r2; b = min(b, r*.6, r2*.6 if r2 else 1, alto*.45); h = alto/2
    p = ([(r-b, -h), (r, -h+b), (r2, h-b), (r2-b, h)] if b > 0 else [(r, -h), (r2, h)])
    return torno(([(0, -h)] if tapas else [])+p+([(0, h)] if tapas else []), lados)


def anillo(R, r, lados=48, sec=10, achata=1.0):
    return torno([(R+r*math.cos(a), r*achata*math.sin(a)) for a in [2*math.pi*i/sec for i in range(sec+1)]], lados)


def suaviza(p, n):
    """curva Catmull-Rom por los puntos"""
    p = [Vector(q) for q in p]
    if n <= 1 or len(p) < 3: return p
    q = [p[0]*2-p[1]]+p+[p[-1]*2-p[-2]]; o = []
    for i in range(1, len(q)-2):
        a, b, c, d = q[i-1:i+3]
        for k in range(n):
            t = k/n; o.append(.5*((2*b)+(c-a)*t+(2*a-5*b+4*c-d)*t*t+(3*b-a-3*c+d)*t**3))
    return o+[p[-1]]


def tubo(puntos, r, lados=8, suave=1, seccion=None, cerrado=False):
    """tubo por una ruta. r: número o lista (un radio por punto original). seccion: polígono 2D (escala r)."""
    pts = suaviza(puntos, suave); n = len(pts); m = len(puntos)
    R = [r]*n if not hasattr(r, '__len__') else [r[min(int(i/(n-1)*(m-1)), m-2)]*(1-((i/(n-1)*(m-1)) % 1 if i < n-1 else 1))+r[min(int(i/(n-1)*(m-1))+1, m-1)]*((i/(n-1)*(m-1)) % 1 if i < n-1 else 1) for i in range(n)]
    sec = seccion or [(math.cos(2*math.pi*k/lados), math.sin(2*math.pi*k/lados)) for k in range(lados)]; s = len(sec)
    bm = nuevo(); L = bm.loops.layers.uv['uv']; aros = []; up = None; lon = [0]
    for i, p in enumerate(pts):
        if cerrado: t = pts[(i+1) % n]-pts[i-1]
        else: t = (pts[min(i+1, n-1)]-pts[i]).normalized()+(pts[i]-pts[max(i-1, 0)]).normalized()
        t = t.normalized() if t.length > 1e-9 else Vector((0, 0, 1))
        if up is None: up = (Vector((0, 0, 1)) if abs(t.z) < .9 else Vector((1, 0, 0)))
        lado = t.cross(up).normalized(); up = lado.cross(t).normalized()
        k = 1.0
        if 0 < i < n-1 and not cerrado:   # en los codos la sección se ensancha para no adelgazar
            c = max(.35, math.cos((pts[i+1]-pts[i]).angle(pts[i]-pts[i-1], 0)/2)); k = 1/c if suave <= 1 else 1
        aros.append([bm.verts.new(p+lado*(x*R[i]*(k if abs(x) > 0 else 1))+up*(y*R[i])) for x, y in sec])
        if i: lon.append(lon[-1]+(pts[i]-pts[i-1]).length)
    per = [0]
    for k in range(s): a, b = sec[k], sec[(k+1) % s]; per.append(per[-1]+math.hypot(b[0]-a[0], b[1]-a[1]))
    rm = max(R)
    for i in range(n if cerrado else n-1):
        A, B = aros[i], aros[(i+1) % n]; l0, l1 = lon[i], lon[i+1] if i+1 < n else lon[i]+(pts[0]-pts[-1]).length
        for k in range(s):
            f = bm.faces.new((A[k], A[(k+1) % s], B[(k+1) % s], B[k]))
            for l, uv in zip(f.loops, ((per[k]*rm, l0), (per[k+1]*rm, l0), (per[k+1]*rm, l1), (per[k]*rm, l1))): l[L].uv = uv
    if not cerrado:
        for A, inv in ((aros[0], True), (aros[-1], False)):
            f = bm.faces.new(A[::-1] if inv else A); q = [sec[k] for k in range(s)]; q = q[::-1] if inv else q
            for l, (x, y) in zip(f.loops, q): l[L].uv = (x*rm, y*rm)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces); return bm


def marco(poli, ancho, alto):
    """aro de sección rectangular que sigue un contorno: para filos, empaques y marcos (sin tapas escondidas)"""
    return tubo([(x, y, 0) for x, y in poli], 1, seccion=[(-ancho/2, -alto/2), (ancho/2, -alto/2), (ancho/2, alto/2), (-ancho/2, alto/2)], cerrado=True)


def muelle(r, alto, vueltas, grosor, lados=6, paso=10):
    return tubo([(r*math.cos(2*math.pi*i/paso), r*math.sin(2*math.pi*i/paso), alto*i/(vueltas*paso)) for i in range(int(vueltas*paso)+1)], grosor, lados)


def placa(w, h, nx=1, ny=1, f=None):
    """hoja plana en XY mirando a +Z, con calca de 0 a 1; f(x,y)->z la deforma"""
    bm = nuevo(); L = bm.loops.layers.uv['uv']; C = bm.loops.layers.uv['calca']; V = {}
    for i in range(nx+1):
        for j in range(ny+1):
            x, y = (i/nx-.5)*w, (j/ny-.5)*h; V[i, j] = bm.verts.new((x, y, f(x, y) if f else 0))
    for i in range(nx):
        for j in range(ny):
            q = ((i, j), (i+1, j), (i+1, j+1), (i, j+1)); fa = bm.faces.new([V[a] for a in q])
            for l, (a, b) in zip(fa.loops, q): l[L].uv = (a/nx*w, b/ny*h); l[C].uv = (a/nx, b/ny)
    bm.normal_update(); return bm


def esfera(r, u=16, v=10, esc=(1, 1, 1)):
    p = [(r*math.sin(math.pi*i/v), -r*math.cos(math.pi*i/v)) for i in range(v+1)]; p[0] = (0, -r); p[-1] = (0, r)
    bm = torno(p, u); bm.transform(Matrix.Diagonal((*esc, 1))); return bm


def loft(secs, tapas=True):
    """une secciones (listas de puntos 3D con el mismo número de vértices)"""
    bm = nuevo(); L = bm.loops.layers.uv['uv']; A = [[bm.verts.new(p) for p in s] for s in secs]; n = len(secs[0]); v = 0
    for i in range(len(A)-1):
        dv = max((Vector(secs[i+1][k])-Vector(secs[i][k])).length for k in range(n)); u = 0
        for k in range(n):
            du = max((Vector(secs[i][(k+1) % n])-Vector(secs[i][k])).length, (Vector(secs[i+1][(k+1) % n])-Vector(secs[i+1][k])).length)
            f = bm.faces.new((A[i][k], A[i][(k+1) % n], A[i+1][(k+1) % n], A[i+1][k]))
            for l, q in zip(f.loops, ((u, v), (u+du, v), (u+du, v+dv), (u, v+dv))): l[L].uv = q
            u += du
        v += dv
    if tapas:
        for s in (A[0][::-1], A[-1]):
            f = bm.faces.new(s); f.normal_update(); n_ = f.normal; k = max(range(3), key=lambda i: abs(n_[i])); o = [i for i in range(3) if i != k]
            for l in f.loops: l[L].uv = (l.vert.co[o[0]], l.vert.co[o[1]])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces); return bm


def hoja(w, h, nx, ny, grosor, f=None, forma=None):
    """lámina con grueso en XY (caras de arriba, abajo y canto). f(x,y)->z la curva; forma(u,v)->(x,y) cambia el contorno"""
    bm = nuevo(); L = bm.loops.layers.uv['uv']; C = bm.loops.layers.uv['calca']; V = {}; F = f or (lambda x, y: 0)
    P = lambda i, j: forma(i/nx, j/ny) if forma else ((i/nx-.5)*w, (j/ny-.5)*h)
    for i in range(nx+1):
        for j in range(ny+1):
            x, y = P(i, j); z = F(x, y); e = 1e-3*max(w, h); n = Vector((-(F(x+e, y)-F(x-e, y))/(2*e), -(F(x, y+e)-F(x, y-e))/(2*e), 1)).normalized()
            for k in (0, 1): V[i, j, k] = bm.verts.new(Vector((x, y, z))+n*grosor*(k-.5))
    for k in (0, 1):
        for i in range(nx):
            for j in range(ny):
                q = [(i, j), (i+1, j), (i+1, j+1), (i, j+1)]; q = q if k else q[::-1]; fa = bm.faces.new([V[a, b, k] for a, b in q])
                for l, (a, b) in zip(fa.loops, q): x, y = P(a, b); l[L].uv = (x if k else -x, y); l[C].uv = (a/nx, b/ny)
    b = [(i, 0) for i in range(nx)]+[(nx, j) for j in range(ny)]+[(i, ny) for i in range(nx, 0, -1)]+[(0, j) for j in range(ny, 0, -1)]; t = 0
    for a, c in zip(b, b[1:]+b[:1]):
        d = (V[(*c, 0)].co-V[(*a, 0)].co).length; fa = bm.faces.new((V[(*a, 0)], V[(*c, 0)], V[(*c, 1)], V[(*a, 1)]))
        for l, uv in zip(fa.loops, ((t, 0), (t+d, 0), (t+d, grosor), (t, grosor))): l[L].uv = uv
        t += d
    bm.normal_update(); return bm


def fundir(bms, voxel, tris, bulto=0.0, esc=6.0, suave=6):
    """une sólidos como si fueran carne: remalla, abulta con ruido, suaviza y deja el número de triángulos pedido"""
    import bpy
    from mathutils import noise
    m = bmesh.new()
    for b in bms:
        me = bpy.data.meshes.new('x'); b.to_mesh(me); b.free(); m.from_mesh(me)
    me = bpy.data.meshes.new('carne'); m.to_mesh(me); m.free(); o = bpy.data.objects.new('carne', me); bpy.context.scene.collection.objects.link(o)
    bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active = o
    r = o.modifiers.new('r', 'REMESH'); r.mode = 'VOXEL'; r.voxel_size = voxel; bpy.ops.object.modifier_apply(modifier='r')
    q = o.modifiers.new('s', 'SMOOTH'); q.iterations = suave; q.factor = .5; bpy.ops.object.modifier_apply(modifier='s')
    if bulto:
        for v, n in [(v, v.normal.copy()) for v in o.data.vertices]: v.co += n*bulto*(noise.noise(v.co*esc)+.5*noise.noise(v.co*esc*2.7))
    n = sum(len(p.vertices)-2 for p in o.data.polygons); d = o.modifiers.new('d', 'DECIMATE'); d.ratio = min(1, tris/n); bpy.ops.object.modifier_apply(modifier='d')
    while o.data.uv_layers: o.data.uv_layers.remove(o.data.uv_layers[0])
    o.data.uv_layers.new(name='uv'); bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.smart_project(angle_limit=math.radians(75), island_margin=0, correct_aspect=True, scale_to_bounds=False); bpy.ops.object.mode_set(mode='OBJECT'); o.data.uv_layers.new(name='calca')
    b = bmesh.new(); b.from_mesh(o.data); L = b.loops.layers.uv['uv']; a3 = au = 0
    for f in b.faces: a3 += f.calc_area(); p = [l[L].uv for l in f.loops]; au += abs(sum(p[i].x*p[(i+1) % len(p)].y-p[(i+1) % len(p)].x*p[i].y for i in range(len(p))))/2
    k = math.sqrt(a3/max(au, 1e-9))
    for f in b.faces:
        for l in f.loops: l[L].uv = l[L].uv*k
    bpy.data.objects.remove(o); return b
