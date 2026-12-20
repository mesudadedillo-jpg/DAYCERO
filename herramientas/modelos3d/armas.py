"""Accesorios del libro: armas, protecciones, objetos personales y piezas de infectados."""
import math
import numpy as np
from mathutils import Vector, Matrix
from props import Pieza, marco_agarre, marco_hueso
import bpy

def T(x, y, z): return Matrix.Translation(Vector((x, y, z)))
# hoja en el plano del mango: largo sobre el mango (Z), filo hacia -Y (el lado que pega al picar), grosor en X
HOJA = Matrix(((0, 0, -1, 0), (-1, 0, 0, 0), (0, 1, 0, 0), (0, 0, 0, 1)))
def Rx(a): return Matrix.Rotation(math.radians(a), 4, "X")
def Ry(a): return Matrix.Rotation(math.radians(a), 4, "Y")
def Rz(a): return Matrix.Rotation(math.radians(a), 4, "Z")
def hueso_mano(l): return "LeftHand" if l == "L" else "RightHand"

def texto(p, t, M, alto, mt, prof=0.003):
    cu = bpy.data.curves.new("txt", "FONT"); cu.body = t; cu.size = alto; cu.extrude = prof
    cu.align_x = "CENTER"; cu.align_y = "CENTER"
    ob = bpy.data.objects.new("txt", cu); bpy.context.scene.collection.objects.link(ob)
    dep = bpy.context.evaluated_depsgraph_get()
    me = bpy.data.meshes.new_from_object(ob.evaluated_get(dep))
    bpy.data.objects.remove(ob); bpy.data.curves.remove(cu)
    p._add(me, mt, M)

# ------------------------------------------------------------ en la mano
def tubo(J, l="R", caida=0.35, M0=None, hueso=None):
    G = M0 if M0 is not None else marco_agarre(J, l, caida); p = Pieza("tubo", hueso or hueso_mano(l))
    p.cil((0, 0, -0.08), (0, 0, 0.42), 0.0135, "acero_viejo", M=G, segs=18)
    p.toro((0, 0, 0.42), 0.0115, 0.0028, "acero", M=G); p.toro((0, 0, -0.08), 0.0115, 0.0028, "acero", M=G)
    for z in (0.12, 0.25): p.cil((0, 0, z), (0, 0, z + 0.01), 0.0145, "oxido", M=G, segs=18)
    return p

def guillotina(J, l="R", caida=0.3, M0=None, hueso=None):
    """Hoja de guillotina de papelería con mango de cinta de aislar (17 vueltas)."""
    G = M0 if M0 is not None else marco_agarre(J, l, caida); p = Pieza("guillotina", hueso or hueso_mano(l))
    for i in range(17):
        z = -0.06 + i*0.0072
        p.toro((0, 0, z), 0.0125, 0.0034, "cinta", M=G, segs=14, anillo=6)
    p.caja((0, 0, 0.0), (0.012, 0.022, 0.12), "acero", M=G)
    p.prisma([(-0.011, 0.0), (0.03, 0.0), (0.042, 0.32), (0.0, 0.36), (-0.011, 0.34)], -0.0015, 0.0015, "cromo", M=G @ T(0, 0.016, 0.06) @ HOJA)
    p.caja((0, 0.004, 0.2), (0.004, 0.05, 0.28), "acero", M=G) if False else None
    return p

def ballesta(J, l="R"):
    G = marco_agarre(J, l, 1.0) @ Rz(180); p = Pieza("ballesta", hueso_mano(l))   # la culata sigue al antebrazo: apunta adonde apunta el brazo
    p.caja((0, 0.02, 0.18), (0.035, 0.04, 0.42), "plastico_negro", M=G, bisel=0.006)       # culata y riel
    p.caja((0, -0.03, 0.02), (0.03, 0.08, 0.035), "plastico_negro", M=G, bisel=0.006)       # empuñadura
    arco = G @ T(0, 0.03, 0.36)
    for sx in (1, -1):
        p.cil((0, 0, 0), (sx*0.2, -0.03, 0.06), 0.009, "negro", M=arco, segs=10)
        p.cil((sx*0.2, -0.03, 0.06), (0, 0, -0.16), 0.0012, "blanco", M=arco, segs=6)
    p.cil((0, 0.042, 0.05), (0, 0.042, 0.33), 0.0035, "lapiz", M=G, segs=6)                   # lápiz cargado
    p.cil((0, 0.042, 0.33), (0, 0.042, 0.345), 0.0035, "rosa", M=G, segs=6)
    p.cil((0, 0.06, 0.1), (0, 0.06, 0.2), 0.012, "negro", M=G, segs=12)                       # mira
    return p

def extintor(J, l="R", caida=0.9, M0=None, hueso=None):
    G = M0 if M0 is not None else marco_agarre(J, l, caida); p = Pieza("extintor", hueso or hueso_mano(l))
    c = G @ T(0, 0.01, 0.0) @ Rx(180)
    p.cil((0, 0, 0.02), (0, 0, 0.36), 0.055, "rojo", M=c, segs=24)
    p.esfera((0, 0, 0.02), 0.055, "rojo", esc=(1, 1, 0.5), M=c, segs=24)
    p.esfera((0, 0, 0.36), 0.055, "rojo", esc=(1, 1, 0.4), M=c, segs=24)
    p.cil((0, 0, -0.04), (0, 0, 0.0), 0.018, "acero", M=c, segs=14)
    p.caja((0.0, -0.03, -0.035), (0.016, 0.08, 0.012), "plastico_negro", M=c, bisel=0.003)   # palanca
    p.esfera((0.02, 0.01, -0.02), 0.012, "blanco", M=c, segs=10)                               # manómetro
    p.cil((0, 0.02, -0.02), (0.0, 0.09, 0.08), 0.006, "goma", M=c, segs=8)                     # manguera
    p.cil((0.0, 0.09, 0.08), (0.0, 0.1, 0.16), 0.006, "goma", M=c, segs=8)
    p.cil((0.0, 0.1, 0.16), (0.0, 0.1, 0.2), 0.011, "plastico_negro", M=c, segs=10, r2=0.016)
    p.caja((0.056, 0, 0.2), (0.002, 0.06, 0.08), "blanco", M=c)                                # etiqueta
    return p

def tanque_extintor(F, hueso, nombre="extintor"):
    """Extintor de polvo bien agarrado: F = marco con origen en la manija (el puño), X a lo largo de la manija y
    Z hacia abajo, a lo largo del tanque, que cuelga debajo de la mano."""
    p = Pieza(nombre, hueso)
    for sx in (1, -1):                                                       # manija de carga (pasa por el puño)
        p.cil((sx*0.045, 0, 0.0), (sx*0.03, 0, 0.045), 0.006, "plastico_negro", M=F, segs=8)
    p.cil((-0.045, 0, 0.0), (0.045, 0, 0.0), 0.0065, "plastico_negro", M=F, segs=10)
    p.cil((-0.03, 0.0, -0.021), (0.065, 0.0, -0.012), 0.0055, "plastico_negro", M=F, segs=8)   # palanca (arriba de la manija)
    p.cil((-0.03, 0.0, -0.021), (-0.03, 0.0, 0.04), 0.005, "plastico_negro", M=F, segs=8)
    p.cil((0, 0, 0.035), (0, 0, 0.085), 0.017, "acero", M=F, segs=16)        # válvula
    p.esfera((0.0, 0.03, 0.06), 0.013, "blanco", esc=(1, 0.5, 1), M=F, segs=12)   # manómetro
    p.toro((0.0, 0.037, 0.06), 0.012, 0.0018, "acero", eje=(0, 1, 0), M=F, segs=14, anillo=6)
    p.cil((0, 0.0, 0.06), (0, 0.032, 0.065), 0.006, "acero", M=F, segs=8)    # salida de la manguera
    p.cil((0, 0, 0.085), (0, 0, 0.1), 0.024, "acero", M=F, segs=18)          # cuello
    p.esfera((0, 0, 0.13), 0.056, "rojo", esc=(1, 1, 0.62), M=F, segs=24)
    p.cil((0, 0, 0.13), (0, 0, 0.4), 0.056, "rojo", M=F, segs=28, tapa=False)
    p.esfera((0, 0, 0.4), 0.056, "rojo", esc=(1, 1, 0.38), M=F, segs=24)
    p.cil((0, 0, 0.405), (0, 0, 0.43), 0.05, "plastico_negro", M=F, segs=24)   # base
    p.caja((0.0, -0.05, 0.26), (0.06, 0.012, 0.1), "blanco", M=F)              # etiqueta
    p.caja((0.0, -0.056, 0.24), (0.04, 0.002, 0.012), "rojo", M=F)
    p.caja((0.0, -0.056, 0.275), (0.045, 0.002, 0.008), "negro", M=F)
    return p

def manguera_guardada(F, hueso):
    """La manguera con su boquilla prendida al costado del tanque (cuando no lo está usando)."""
    p = Pieza("manguera", hueso)
    pts = [(0, 0.032, 0.065), (0, 0.06, 0.08), (0.0, 0.068, 0.13), (0.0, 0.066, 0.24)]
    for a, b in zip(pts, pts[1:]):
        p.cil(a, b, 0.0075, "goma", M=F, segs=10)
    p.cil((0.0, 0.066, 0.24), (0.0, 0.066, 0.34), 0.009, "plastico_negro", M=F, segs=12, r2=0.016)   # boquilla
    p.toro((0.0, 0.0, 0.26), 0.064, 0.004, "plastico_negro", M=F, segs=28, anillo=6)               # abrazadera
    return p

def boquilla(J, l, eje, hueso):
    """Boquilla en el puño (la mano que apunta el chorro): eje en el marco del puño."""
    G = marco_agarre(J, l, 0.0); d = Vector(eje).normalized()
    p = Pieza("boquilla", hueso)
    p.cil(-d*0.04, d*0.03, 0.0085, "goma", M=G, segs=12)
    p.cil(d*0.03, d*0.115, 0.009, "plastico_negro", M=G, segs=14, r2=0.017)
    p.toro(d*0.03, 0.0095, 0.0022, "plastico_negro", eje=d, M=G, segs=14, anillo=6)
    return p

def manguera_chorro(pts, MR, ML, hueso_a, hueso_b, r=0.0075, segs=10):
    """Manguera de la válvula (mano derecha) a la boquilla (mano izquierda), pesada entre las dos: se arma en
    la pose de chorro (pts) y se lleva a la de reposo invirtiendo la mezcla de las dos manos en esa pose."""
    import bmesh
    P = [Vector(q) for q in pts]
    L = [0.0]
    for a, b in zip(P, P[1:]): L.append(L[-1] + (b - a).length)
    p = Pieza("manguera_chorro", hueso_a)
    bm = bmesh.new(); anillos = []; ws = []
    for i, c in enumerate(P):
        t = (P[min(i + 1, len(P) - 1)] - P[max(i - 1, 0)]).normalized()
        e1 = t.orthogonal().normalized(); e2 = t.cross(e1)
        u = L[i]/L[-1]; w = u*u*(3 - 2*u)
        anillos.append([bm.verts.new(c + (e1*math.cos(2*math.pi*k/segs) + e2*math.sin(2*math.pi*k/segs))*r) for k in range(segs)])
        ws += [w]*segs
    for a, b in zip(anillos, anillos[1:]):
        for k in range(segs):
            bm.faces.new((a[k], a[(k + 1) % segs], b[(k + 1) % segs], b[k]))
    bm.faces.new(list(reversed(anillos[0]))); bm.faces.new(anillos[-1]); ws_ = ws
    MR, ML = Matrix(MR), Matrix(ML)
    for v, w in zip(bm.verts, ws_):
        M = MR*(1 - w) + ML*w
        v.co = M.inverted() @ v.co
    for f in bm.faces: f.smooth = True
    me = bpy.data.meshes.new("m"); bm.to_mesh(me); bm.free()
    p._add(me, "goma", Matrix())
    p.mezcla = (hueso_b, list(ws_))
    return p

def extintor_hombro(J):
    p = Pieza("extintor_hombro", "UpperTorso")
    c = Vector(J["pecho"]) + Vector((-0.12, 0.13, -0.08))
    M = T(*c) @ Ry(18)
    p.cil((0, 0, -0.17), (0, 0, 0.17), 0.055, "rojo", M=M, segs=22)
    p.esfera((0, 0, 0.17), 0.055, "rojo", esc=(1, 1, 0.4), M=M); p.esfera((0, 0, -0.17), 0.055, "rojo", esc=(1, 1, 0.4), M=M)
    p.cil((0, 0, 0.19), (0, 0, 0.23), 0.016, "acero", M=M, segs=12)
    h = Vector(J["hombro_L"]); cad = Vector(J["cad_R"])
    p.cil(h + Vector((0, -0.12, 0.0)), cad + Vector((0, -0.14, 0.12)), 0.007, "negro", segs=6)   # correa al frente
    p.cil(h + Vector((0, 0.11, 0.02)), c + Vector((0.0, 0.05, 0.16)), 0.007, "negro", segs=6)
    return p

def machete(J, l="R", caida=0.2, M0=None, hueso=None):
    G = M0 if M0 is not None else marco_agarre(J, l, caida); p = Pieza("machete", hueso or hueso_mano(l))
    p.caja((0, 0, 0.0), (0.022, 0.03, 0.13), "madera", M=G, bisel=0.006)
    for z in (-0.04, 0.0, 0.04): p.cil((-0.012, 0, z), (0.012, 0, z), 0.004, "laton", M=G, segs=8)
    p.prisma([(0.0, 0.0), (0.045, 0.0), (0.055, 0.38), (0.028, 0.5), (0.0, 0.42)], -0.0015, 0.0015, "acero", M=G @ T(0, 0.02, 0.065) @ HOJA)
    p.caja((0.0, 0.03, 0.09), (0.002, 0.03, 0.02), "blanco", M=G)                                # etiqueta del precio
    return p

def barreta(J, l="R", caida=0.3):
    G = marco_agarre(J, l, caida); p = Pieza("barreta", hueso_mano(l))
    p.cil((0, 0, -0.12), (0, 0, 0.5), 0.011, "rojo", M=G, segs=6)
    p.cil((0, 0, 0.5), (0, 0.06, 0.56), 0.011, "rojo", M=G, segs=6)
    p.caja((0, 0.07, 0.565), (0.024, 0.03, 0.006), "rojo", M=G)
    p.cil((0, 0, -0.12), (0, -0.02, -0.15), 0.011, "rojo", M=G, segs=6)
    p.caja((0, -0.025, -0.16), (0.026, 0.008, 0.02), "rojo", M=G)
    return p

def hacha(J, l="R", caida=0.35):
    G = marco_agarre(J, l, caida); p = Pieza("hacha", hueso_mano(l))
    p.cil((0, 0, -0.08), (0, 0, 0.3), 0.014, "madera", M=G, segs=12)
    p.prisma([(-0.03, -0.08), (0.03, -0.08), (0.02, 0.03), (-0.02, 0.03)], 0.26, 0.31, "acero_viejo", M=G @ T(0, -0.02, 0))   # el filo del hacha mira hacia donde pega
    p.prisma([(0.0, 0.0), (0.04, 0.0), (0.07, 0.04), (0.07, -0.05)], -0.003, 0.003, "acero", M=G @ T(0, 0.09, 0.285) @ Rx(-90) @ Rz(90)) if False else None
    p.caja((0, -0.085, 0.285), (0.007, 0.05, 0.08), "acero", M=G, bisel=0.002)
    return p

def cuchillo(J, l="R", caida=0.3):
    G = marco_agarre(J, l, caida); p = Pieza("cuchillo", hueso_mano(l))
    p.caja((0, 0, 0.0), (0.018, 0.026, 0.12), "plastico_negro", M=G, bisel=0.005)
    p.prisma([(0.0, 0.0), (0.035, 0.0), (0.03, 0.15), (0.0, 0.2)], -0.001, 0.001, "acero", M=G @ T(0, 0.014, 0.06) @ HOJA)
    return p

def trapeador(J, l="R"):
    G = marco_agarre(J, l, 0.75); p = Pieza("trapeador", hueso_mano(l))
    p.cil((0, 0, -0.6), (0, 0, 0.7), 0.012, "madera", M=G, segs=10)
    for i in range(14):
        a = 2*math.pi*i/14
        p.cil((0, 0, 0.7), (0.07*math.cos(a), 0.07*math.sin(a), 0.86), 0.012, "trapo", M=G, segs=6)
    return p

def botiquin(J, l="R"):
    G = marco_agarre(J, l, 0.95); p = Pieza("botiquin", hueso_mano(l))
    c = G @ T(0, 0.0, 0.0)
    p.cil((0, -0.05, 0.01), (0, 0.05, 0.01), 0.008, "plastico_negro", M=c, segs=8)
    p.caja((0, 0, 0.13), (0.09, 0.26, 0.18), "blanco", M=c, bisel=0.012)
    p.caja((0.046, 0, 0.13), (0.004, 0.08, 0.025), "rojo", M=c); p.caja((0.046, 0, 0.13), (0.004, 0.025, 0.08), "rojo", M=c)
    p.caja((-0.046, 0, 0.13), (0.004, 0.08, 0.025), "rojo", M=c); p.caja((-0.046, 0, 0.13), (0.004, 0.025, 0.08), "rojo", M=c)
    p.caja((0, 0, 0.045), (0.092, 0.262, 0.008), "gris", M=c)
    return p

def jeringa(J, l="R"):
    G = marco_agarre(J, l, -0.6); p = Pieza("jeringa", hueso_mano(l))
    p.cil((0, 0, 0.0), (0, 0, 0.1), 0.009, "vidrio", M=G, segs=12)
    p.cil((0, 0, 0.01), (0, 0, 0.07), 0.0075, "liquido", M=G, segs=12) if False else p.cil((0, 0, 0.01), (0, 0, 0.07), 0.0072, "acido", M=G, segs=12)
    p.cil((0, 0, 0.1), (0, 0, 0.13), 0.002, "acero", M=G, segs=6)
    p.cil((0, 0, -0.05), (0, 0, 0.0), 0.003, "blanco", M=G, segs=6); p.cil((0, 0, -0.055), (0, 0, -0.05), 0.012, "blanco", M=G, segs=12)
    return p

def celular(J, l="L", gatos=False):
    w = Vector(J["muneca_" + l]); d = (Vector(J["dedos_" + l]) - w).normalized()
    p = Pieza("celular", hueso_mano(l))
    M = marco_agarre(J, l, 0.85) @ T(0, 0.02, 0.0)
    p.caja((0, 0, 0.05), (0.01, 0.075, 0.15), "plastico_negro" if not gatos else "rosa", M=M, bisel=0.006)
    if gatos:
        for i, (y, z) in enumerate(((0.02, 0.09), (-0.02, 0.06), (0.015, 0.03), (-0.015, 0.11), (0.0, 0.0))):
            p.esfera((0.006, y, z), 0.008, ("blanco", "amarillo", "naranja", "gris", "blanco")[i], esc=(0.4, 1, 1), M=M, segs=8)
    return p

def libreta(J):
    p = Pieza("libreta", "UpperTorso")
    c = Vector(J["pecho"]) + Vector((0.07, -0.115, -0.02))
    p.caja(c, (0.07, 0.012, 0.1), "rojo", M=Matrix(), bisel=0.002)
    p.caja(c + Vector((0, -0.001, 0)), (0.064, 0.012, 0.094), "papel")
    return p

def reloj(J, l="L"):
    p = Pieza("reloj", "LeftLowerArm" if l == "L" else "RightLowerArm")
    w = Vector(J["muneca_" + l]); d = (w - Vector(J["codo_" + l])).normalized()
    c = w - d*0.03
    p.toro(c, 0.031, 0.006, "negro", eje=d, segs=20)
    afuera = d.cross(Vector((0, -1, 0))).normalized() * (1 if l == "L" else -1)
    p.cil(c + afuera*0.028, c + afuera*0.04, 0.022, "acero", segs=20)
    p.cil(c + afuera*0.04, c + afuera*0.0405, 0.019, "blanco", segs=20)
    return p

# ------------------------------------------------------------ en el cuerpo
def lentes(J, color="cromo", frente=False, s=1.0, r=0.021):
    ca = np.array(J["cabeza"]); p = Pieza("lentes", "Head")
    dz = 0.075 if frente else 0.012
    dy = -0.075 if frente else -0.093
    for sx in (1, -1):
        p.toro(ca + np.array([sx*0.033, dy, dz])*s, r*s, 0.0025, color, eje=(0, 1, 0.3 if frente else 0))
        p.cil(ca + np.array([sx*(0.033 + r), dy + 0.002, dz + 0.002])*s, ca + np.array([sx*0.079, 0.0, dz])*s, 0.0019, color, segs=8)
    p.cil(ca + np.array([-(0.033 - r), dy - 0.002, dz + 0.002])*s, ca + np.array([0.033 - r, dy - 0.002, dz + 0.002])*s, 0.0019, color, segs=8)
    return p

def auricular(J, s=1.0):
    ca = np.array(J["cabeza"]); a = Pieza("auricular", "Head")
    a.esfera(ca + np.array([-0.082, 0.008, -0.004])*s, 0.014, "plastico_negro", esc=(0.75, 1, 1.25))
    a.esfera(ca + np.array([-0.091, 0.004, -0.0])*s, 0.0045, "led")
    a.cil(ca + np.array([-0.082, -0.004, -0.02])*s, ca + np.array([-0.075, -0.05, -0.055])*s, 0.002, "plastico_negro", segs=6)
    return a

def cadena(J, s=1.0, color="acero"):
    """Cadena de plata al cuello (Mateo)."""
    p = Pieza("cadena", "UpperTorso")
    cu = Vector(J["cuello"])
    c = cu + Vector((0, -0.06, -0.05))*s           # rodea el cuello y cuelga por encima de la sudadera, sobre el pecho
    p.toro(c, 0.1*s, 0.003, color, eje=(0, -0.9, 1), segs=32, anillo=6)
    return p

def pulsera(J, l="R", color="rojo"):
    """Pulsera de hilo en la muñeca (Mateo y Sofía llevan la misma)."""
    p = Pieza("pulsera", "LeftLowerArm" if l == "L" else "RightLowerArm")
    w = Vector(J["muneca_" + l]); d = (w - Vector(J["codo_" + l])).normalized()
    p.toro(w - d*0.075, 0.036, 0.004, color, eje=d, segs=20, anillo=6)
    return p

def calavera_estampado(J, dy=-0.14, s=1.0):
    """Calavera blanca de banda de rock al frente de la sudadera (Iván)."""
    p = Pieza("calavera", "UpperTorso")
    pe = Vector(J["pecho"]); c = pe + Vector((0, dy, -0.01))*s
    M = Matrix.Translation(c) @ Rx(90)
    craneo = [(np.cos(a)*0.042, 0.012 + np.sin(a)*0.04) for a in np.linspace(0, 2*np.pi, 22, endpoint=False)]
    p.prisma([(x*s, y*s) for x, y in craneo], 0, 0.002, "blanco", M=M)
    p.prisma([(x*s, y*s) for x, y in [(-0.024, -0.018), (0.024, -0.018), (0.02, -0.045), (-0.02, -0.045)]], 0, 0.002, "blanco", M=M)
    for sx in (1, -1):
        ojo = [(sx*0.017 + np.cos(a)*0.011, 0.006 + np.sin(a)*0.012) for a in np.linspace(0, 2*np.pi, 12, endpoint=False)]
        p.prisma([(x*s, y*s) for x, y in ojo], 0.0005, 0.0032, "negro", M=M)
    p.prisma([(0, -0.006*s), (0.006*s, -0.018*s), (-0.006*s, -0.018*s)], 0.0005, 0.0032, "negro", M=M)
    return p

def gato_estampado(J, dy=-0.15, s=1.0):
    """Gato negro sentado estampado al frente de la sudadera (Fernanda)."""
    p = Pieza("gato", "UpperTorso")
    pe = Vector(J["pecho"]); c = pe + Vector((0, dy, -0.02))*s
    M = Matrix.Translation(c) @ Rx(90)
    cuerpo = [(np.cos(a)*0.042, -0.035 + np.sin(a)*0.05) for a in np.linspace(0, 2*np.pi, 20, endpoint=False)]
    p.prisma([(x*s, y*s) for x, y in cuerpo], 0, 0.003, "negro", M=M)
    cab = [(np.cos(a)*0.028, 0.035 + np.sin(a)*0.024) for a in np.linspace(0, 2*np.pi, 16, endpoint=False)]
    p.prisma([(x*s, y*s) for x, y in cab], 0, 0.003, "negro", M=M)
    for sx in (1, -1):
        p.prisma([(sx*0.012*s, 0.05*s), (sx*0.026*s, 0.05*s), (sx*0.024*s, 0.075*s)], 0, 0.003, "negro", M=M)
    cola = [(0.035, -0.07), (0.07, -0.05), (0.075, -0.01), (0.068, -0.012), (0.062, -0.045), (0.035, -0.06)]
    p.prisma([(x*s, y*s) for x, y in cola], 0, 0.003, "negro", M=M)
    return p

def mochila(J, rota=False, color="plastico_negro"):
    p = Pieza("mochila", "UpperTorso")
    pe = Vector(J["pecho"]); c = pe + Vector((0, 0.16, -0.03))
    p.caja(c, (0.28, 0.13, 0.38), color, bisel=0.04)
    p.caja(c + Vector((0, 0.07, -0.07)), (0.22, 0.05, 0.17), color, bisel=0.02)
    p.cil(c + Vector((-0.1, 0.075, 0.12)), c + Vector((0.1, 0.075, 0.12)), 0.004, "gris", segs=6)
    for sx in ((1, -1) if not rota else (1,)):
        h = Vector(J["hombro_" + ("L" if sx > 0 else "R")])
        p.cil(h + Vector((-sx*0.07, 0.09, 0.03)), h + Vector((-sx*0.075, -0.1, -0.06)), 0.012, color, segs=8)
        p.cil(h + Vector((-sx*0.075, -0.1, -0.06)), c + Vector((sx*0.1, -0.14, -0.22)), 0.011, color, segs=8)
    if rota:
        p.cil(c + Vector((-0.1, -0.05, 0.15)), c + Vector((-0.14, -0.02, -0.25)), 0.011, color, segs=8)
    return p

def placa(J, rayas=False, ancho=1.0):
    """Placa de polietileno al pecho con correas azules."""
    p = Pieza("placa", "UpperTorso")
    pe = Vector(J["pecho"]); c = pe + Vector((0, -0.145, 0.0))
    M = T(*c) @ Rx(-8)
    p.caja((0, 0, 0), (0.3*ancho, 0.012, 0.34), "polietileno", M=M, bisel=0.01)
    if rayas:
        for i in range(4):
            p.caja((-0.07 + i*0.035, -0.0065, 0.02 - i*0.004), (0.005, 0.003, 0.22), "gris", M=M @ Ry(-18))
    for sx in (1, -1):
        h = Vector(J["hombro_" + ("L" if sx > 0 else "R")])
        p.cil(c + Vector((sx*0.12, 0.0, 0.16)), h + Vector((-sx*0.06, 0.0, 0.07)), 0.008, "azul_correa", segs=6)
        p.cil(h + Vector((-sx*0.06, 0.0, 0.07)), h + Vector((-sx*0.08, 0.14, -0.05)), 0.008, "azul_correa", segs=6)
    p.cil(c + Vector((-0.17, 0.05, -0.12)), c + Vector((0.17, 0.05, -0.12)), 0.009, "azul_correa", segs=6)
    p.cil(c + Vector((-0.17, 0.05, -0.12)), c + Vector((-0.12, 0.27, -0.12)), 0.009, "azul_correa", segs=6)
    p.cil(c + Vector((0.17, 0.05, -0.12)), c + Vector((0.12, 0.27, -0.12)), 0.009, "azul_correa", segs=6)
    return p

def libros_antebrazos(J, cinta="cinta", colores=("libro_azul", "libro_rojo")):
    out = []
    for l, col in zip("LR", colores):
        hueso = "LeftLowerArm" if l == "L" else "RightLowerArm"
        p = Pieza("libros_" + l, hueso)
        a, b = Vector(J["codo_" + l]), Vector(J["muneca_" + l])
        d = (b - a).normalized(); c = a.lerp(b, 0.55)
        out_v = d.cross(Vector((0, -1, 0))).normalized() * (1 if l == "L" else -1)
        fwd = Vector((0, -1, 0))
        for k, (desp, rot) in enumerate(((out_v*0.045, 0), (fwd*0.045, 90))):
            Z = d; X = (out_v if rot == 0 else fwd); Y = Z.cross(X)
            M = Matrix.Translation(c + desp) @ Matrix((X, Y, Z)).transposed().to_4x4()
            p.caja((0, 0, 0), (0.025, 0.15, 0.2), col if k == 0 else "libro_verde", M=M, bisel=0.003)
            p.caja((0.001, 0.0, 0.0), (0.022, 0.146, 0.196), "papel", M=M)
        for z in (-0.06, 0.0, 0.06):
            p.toro(c + d*z, 0.062, 0.004, cinta, eje=d, segs=20, anillo=5)
        out.append(p)
    return out

def varillas(J):
    p = Pieza("varillas", "UpperTorso")
    pe = Vector(J["pecho"]); base = pe + Vector((0.08, 0.13, -0.22))
    for i in range(9):
        o = Vector((0.006*(i % 3), 0.006*(i // 3), 0))
        p.cil(base + o, base + o + Vector((-0.16, 0.01, 0.75)), 0.0022, "acero_viejo", segs=5)
    p.toro(base + Vector((-0.05, 0.01, 0.25)), 0.016, 0.004, "cinta", eje=(-0.2, 0, 1))
    p.toro(base + Vector((-0.02, 0.005, 0.1)), 0.016, 0.004, "cinta", eje=(-0.2, 0, 1))
    return p

def estuche_lapices(J):
    p = Pieza("estuche", "LeftUpperLeg")
    a, b = Vector(J["cad_L"]), Vector(J["rod_L"])
    c = a.lerp(b, 0.35) + Vector((0.075, 0.0, 0))
    p.caja(c, (0.03, 0.09, 0.16), "negro", bisel=0.008)
    for i in range(5):
        p.cil(c + Vector((0, -0.03 + 0.015*i, 0.06)), c + Vector((0, -0.03 + 0.015*i, 0.13)), 0.0035, "lapiz", segs=6)
    return p

def llavero(J, n=8, lado=1):
    p = Pieza("llavero", "LowerTorso")
    c = Vector(J["cintura"]) + Vector((lado*0.13, -0.06, -0.08))
    p.toro(c, 0.025, 0.0035, "acero", eje=(0, 1, 0))
    for i in range(n):
        a = math.radians(-60 + 120*i/max(n - 1, 1))
        q = c + Vector((math.sin(a)*0.02, 0, -0.025 - 0.005*abs(math.sin(a))))
        p.caja(q + Vector((math.sin(a)*0.02, 0, -0.025)), (0.012, 0.003, 0.05), "laton" if i % 2 else "cromo")
    return p

def credencial(J, girada=False):
    p = Pieza("credencial", "UpperTorso")
    cu = Vector(J["cuello"]); pe = Vector(J["pecho"])
    c = pe + Vector((0.03 if girada else 0.0, -0.13, 0.0))
    for sx in (1, -1):
        p.cil(cu + Vector((sx*0.05, -0.02, -0.02)), c + Vector((0, 0, 0.05)), 0.0025, "azul_correa", segs=6)
    p.caja(c, (0.055, 0.004, 0.085), "blanco", M=(Rz(50) if girada else Matrix()) if False else Matrix())
    p.caja(c + Vector((0, -0.003, 0.015)), (0.03, 0.002, 0.03), "gris")
    return p

def radio(J):
    p = Pieza("radio", "UpperTorso")
    h = Vector(J["hombro_L"]); c = h + Vector((-0.07, -0.07, -0.02))
    p.caja(c, (0.04, 0.03, 0.09), "plastico_negro", bisel=0.006)
    p.cil(c + Vector((0.01, 0, 0.045)), c + Vector((0.01, 0, 0.12)), 0.004, "goma", segs=6)
    p.esfera(c + Vector((0, -0.017, 0.03)), 0.004, "led")
    return p

def linterna(J):
    p = Pieza("linterna", "LowerTorso")
    c = Vector(J["cintura"]) + Vector((-0.14, -0.02, -0.12))
    p.cil(c, c + Vector((0, 0, -0.16)), 0.016, "plastico_negro", segs=12)
    p.cil(c + Vector((0, 0, -0.16)), c + Vector((0, 0, -0.19)), 0.022, "cromo", segs=12)
    return p

def dorsal(J, numero="214"):
    p = Pieza("dorsal", "UpperTorso")
    pe = Vector(J["pecho"]); c = pe + Vector((0, -0.128, -0.07))
    p.caja(c, (0.15, 0.004, 0.11), "blanco")
    texto(p, numero, Matrix.Translation(c + Vector((0, -0.003, 0))) @ Rx(90), 0.065, "negro", 0.002)
    for sx in (1, -1):
        for sz in (1, -1): p.esfera(c + Vector((sx*0.065, -0.003, sz*0.045)), 0.004, "acero", segs=6)
    return p

def estampado(J, t="RUIDO"):
    p = Pieza("estampado", "UpperTorso")
    pe = Vector(J["pecho"]); c = pe + Vector((0, -0.131, 0.03))
    texto(p, t, Matrix.Translation(c) @ Rx(90), 0.04, "blanco", 0.002)
    p.toro(c + Vector((0, 0.002, -0.06)), 0.03, 0.006, "rojo", eje=(0, 1, 0))
    return p

def rotulo_espalda(J, t, color="blanco", alto=0.035):
    p = Pieza("rotulo", "UpperTorso")
    pe = Vector(J["pecho"]); c = pe + Vector((0, 0.135, 0.06))
    texto(p, t, Matrix.Translation(c) @ Rx(90) @ Ry(180), alto, color, 0.002)
    return p

def cuerda_munecas(J):
    """Lazo de Iván: una vuelta en cada muñeca, cada una pegada a su mano (antes las dos seguían a la derecha y la
    izquierda se quedaba volando lejos de su muñeca)."""
    out = []
    for l in "LR":
        p = Pieza("cuerda_" + l, "LeftHand" if l == "L" else "RightHand")
        w = Vector(J["muneca_" + l]); d = (Vector(J["dedos_" + l]) - w).normalized()
        p.toro(w - d*0.034, 0.05, 0.0055, "trapo", eje=d, segs=20, anillo=6)      # dos vueltas apretadas sobre el puño de la manga
        p.toro(w - d*0.02, 0.0495, 0.0055, "trapo", eje=d, segs=20, anillo=6)       # (la manga mide unos 4.6 cm de radio ahí)
        out.append(p)
    return out

def mordida(J, l="R"):
    p = Pieza("mordida", "RightLowerArm" if l == "R" else "LeftLowerArm")
    a, b = Vector(J["codo_" + l]), Vector(J["muneca_" + l]); c = a.lerp(b, 0.5)
    d = (b - a).normalized()
    p.toro(c, 0.038, 0.009, "trapo", eje=d, segs=18, anillo=6)
    p.esfera(c + Vector((0, -0.04, 0)), 0.012, "biomasa", esc=(1, 0.4, 1))
    return p

def ojos_rojos(J, s=1.0, hundidos=0.0, tam=1.0):
    ca = np.array(J["cabeza"]); p = Pieza("ojos", "Head")
    for sx in (1, -1):
        c = ca + np.array([sx*0.03, -0.083 + hundidos, 0.005])*s
        p.esfera(c, 0.0105*s*tam, "ojo_rojo", esc=(1.2, 0.6, 0.8), segs=12)
    return p

def bolsa_garganta(J):
    p = Pieza("garganta", "Head")
    cu = Vector(J["cuello"]); c = cu + Vector((0, -0.06, 0.03))
    p.esfera(c, 0.06, "membrana", esc=(1.0, 1.05, 0.85), segs=20)
    p.esfera(c, 0.042, "biomasa", esc=(1, 1, 0.8), segs=14)
    return p

def sacos_gas(J):
    p = Pieza("sacos", "UpperTorso")
    pe = Vector(J["pecho"])
    for (x, y, z, r) in ((0.08, 0.13, 0.05, 0.07), (-0.07, 0.15, 0.0, 0.085), (0.12, 0.1, 0.15, 0.05), (-0.13, 0.1, 0.14, 0.055),
                         (0.0, 0.14, -0.12, 0.06), (0.15, 0.0, 0.17, 0.04), (-0.16, -0.02, 0.15, 0.04)):
        c = pe + Vector((x, y, z))
        p.esfera(c, r, "membrana", segs=18); p.esfera(c, r*0.72, "gas", segs=12)
    return p

def panza_crisol(J):
    p = Pieza("panza", "LowerTorso")
    ci = Vector(J["cintura"]); c = ci + Vector((0, -0.12, 0.03))
    p.esfera(c, 0.2, "membrana", esc=(1.05, 0.95, 1.0), segs=28)
    p.esfera(c + Vector((0, 0.02, -0.03)), 0.155, "acido", esc=(1, 0.9, 0.85), segs=20)
    rng = np.random.default_rng(4)
    for i in range(12):
        v = Vector(rng.normal(size=3)).normalized()
        if v.y > 0.2: v.y = -v.y
        p.esfera(c + v*0.12, rng.uniform(0.01, 0.025), "gas", segs=8)
    return p

def lengua_gancho(J):
    """La lengua del Cazador enrollada al cuello como bufanda: sale de la boca, da una vuelta al cuello
    y la punta con el anzuelo cuelga sobre el pecho. Huesos: Lengua1 (boca, sigue a la cabeza),
    Lengua2 (la vuelta, sigue al torso), Lengua3 y Lengua4 (la punta que cuelga)."""
    out = []
    ca, cu = Vector(J["cabeza"]), Vector(J["cuello"])
    s = (ca - cu).length / 0.15
    m0 = ca + Vector((0, -0.075, -0.062))*s; c1 = ca + Vector((0, -0.08, -0.115))*s
    N = cu + Vector((0, 0.004, 0.0))*s; R = 0.084*s
    hel = []
    for k in range(25):                       # una vuelta completa al cuello, bajando un poco
        a = math.radians(-90 + 380*k/24); z = 0.035*s - 0.06*s*k/24
        r = R + 0.012*s*k/24                  # la segunda pasada queda por fuera de la primera
        hel.append(N + Vector((math.cos(a)*r*1.05, math.sin(a)*r, z)))
    h0 = hel[-1]; h1 = h0 + Vector((0.025, -0.03, -0.12))*s; h2 = h1 + Vector((0.01, -0.015, -0.11))*s
    J["lengua0"] = np.array(m0); J["lengua1"] = np.array(c1); J["lengua_n"] = np.array(hel[0]); J["lengua2"] = np.array(h0)
    J["lengua3"] = np.array(h1); J["lengua4"] = np.array(h2)
    def tramo(p, pts, r0, r1):
        n = len(pts) - 1
        for k in range(n):
            ra = r0 + (r1 - r0)*k/n; rb = r0 + (r1 - r0)*(k + 1)/n
            p.cil(pts[k], pts[k + 1], ra, "lengua", segs=12, r2=rb); p.esfera(pts[k + 1], rb, "lengua", segs=12)
    p1 = Pieza("lengua1", "Lengua1"); tramo(p1, [m0, c1, hel[0]], 0.026, 0.026); out.append(p1)
    p2 = Pieza("lengua2", "Lengua2"); tramo(p2, hel, 0.026, 0.024); out.append(p2)
    p3 = Pieza("lengua3", "Lengua3"); tramo(p3, [h0, h0.lerp(h1, 0.5) + Vector((0, -0.01, 0)), h1], 0.024, 0.021); out.append(p3)
    p4 = Pieza("lengua4", "Lengua4"); tramo(p4, [h1, h1.lerp(h2, 0.5), h2], 0.021, 0.018)
    q = h2                                    # anzuelo de hueso en la punta
    hk = [q, q + Vector((0, -0.005, -0.06)), q + Vector((0, -0.035, -0.1)), q + Vector((0, -0.075, -0.085)), q + Vector((0, -0.085, -0.045))]
    rr = [0.02, 0.016, 0.014, 0.011, 0.007]
    for a, b, r1, r2 in zip(hk, hk[1:], rr, rr[1:]):
        p4.cil(a, b, r1, "hueso", segs=10, r2=r2); p4.esfera(b, r2, "hueso", segs=8)
    p4.cil(hk[-1], hk[-1] + Vector((0, 0.012, 0.035)), 0.007, "hueso", segs=8, r2=0.001)
    p4.cil(hk[2], hk[2] + Vector((0, 0.03, -0.015)), 0.006, "hueso", segs=8, r2=0.001)
    out.append(p4)
    return out, [m0, c1, h0, h1, h2]

def gafete(J):
    p = Pieza("gafete", "UpperTorso")
    pe = Vector(J["pecho"]); c = pe + Vector((0.08, -0.13, 0.06))
    p.caja(c, (0.06, 0.004, 0.035), "blanco"); p.caja(c + Vector((-0.018, -0.003, 0)), (0.016, 0.002, 0.022), "azul_correa")
    return p

def cordones(J, color="blanco"):
    p = Pieza("cordones", "UpperTorso")
    cu = Vector(J["cuello"])
    for sx in (1, -1):
        a = cu + Vector((sx*0.03, -0.085, -0.005)); b = cu + Vector((sx*0.036, -0.135, -0.16))
        p.cil(a, b, 0.0035, color, segs=6); p.cil(b, b + Vector((0, 0, -0.022)), 0.0045, "acero", segs=6)
    return p


def pluma(J, l="R", hueso=None, punta=None, eje=None):
    """Pluma de tinta azul en la mano, lista para escribir. punta/eje (en el marco del puño) la colocan para
    que la punta toque la hoja en la pose de escribir (los calcula ik.py)."""
    if punta is not None:
        G0 = marco_agarre(J, l, 0.0); p = Pieza("pluma", hueso or hueso_mano(l))
        d = Vector(eje).normalized(); q = Vector(punta)
        M = G0 @ Matrix.Translation(q) @ d.to_track_quat("Z", "Y").to_matrix().to_4x4()    # Z de la pluma = hacia la punta
        p.cil((0, 0, -0.14), (0, 0, -0.018), 0.0045, "azul_correa", M=M, segs=10)
        p.cil((0, 0, -0.018), (0, 0, 0.0), 0.0042, "blanco", M=M, segs=10, r2=0.0008)
        p.caja((0.0055, 0, -0.115), (0.0018, 0.004, 0.035), "azul_correa", M=M)       # clip
        p.cil((0, 0, -0.145), (0, 0, -0.14), 0.0047, "negro", M=M, segs=10)
        return p
    G = marco_agarre(J, l, 0.55); p = Pieza("pluma", hueso or hueso_mano(l))
    p.cil((0, 0, -0.03), (0, 0, 0.09), 0.0045, "azul_correa", M=G, segs=8)
    p.cil((0, 0, 0.09), (0, 0, 0.105), 0.0045, "blanco", M=G, segs=8, r2=0.001)
    p.caja((0.006, 0, 0.0), (0.002, 0.004, 0.035), "azul_correa", M=G)               # clip
    return p

def lista_asistencia(J, l="L", hueso=None, local=None):
    """Lista de asistencia (estaba doblada en cuatro): renglones con nombres y varios ya tachados en rojo.
    local: matriz de la hoja en el marco del puño (de ik.py) para que en la pose de leer quede de cara a ella."""
    G = marco_agarre(J, l, 0.0); p = Pieza("lista", hueso or hueso_mano(l))
    H = G @ (Matrix(local) if local is not None else T(0.0, 0.07, 0.03))
    p.caja((0, 0, 0), (0.0015, 0.15, 0.2), "papel", M=H)
    p.caja((0.0009, 0, 0.0), (0.0006, 0.15, 0.0015), "gris", M=H)          # doblez a la mitad
    p.caja((0.0009, 0.0, 0.0), (0.0006, 0.0015, 0.2), "gris", M=H)
    for i in range(9):
        z = -0.08 + i*0.02
        larg = 0.07 + 0.03*((i*37) % 5)/4
        p.caja((0.0012, -0.055 + larg/2, z), (0.0006, larg, 0.0025), "negro", M=H)          # nombre
        if i in (0, 1, 3, 4, 6):
            p.caja((0.0016, -0.055 + larg/2, z), (0.0006, larg + 0.01, 0.0016), "rojo", M=H)  # tachado
    return p
