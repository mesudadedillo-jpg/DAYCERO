"""Los movimientos que comparten todos al jugar: rodar, zafarse, caerse y pararse, usar algo, que te arrastren, agarrar, abalanzarse…
Se hacen una sola vez, sobre el maniquí base, y cualquiera con el mismo esqueleto los usa (la página los pasa hueso por hueso; en Roblox son
animaciones R15 normales). Cada movimiento es una clase, igual que en momentos.py.

    python3 practica.py salida.glb          -> esqueleto y movimientos (sin malla)
    python3 practica.py carpeta/ --fbx      -> un FBX por movimiento, para Roblox"""
import sys, os, math; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
from mathutils import Matrix, Vector
import momentos as MO, movimientos as mv
from momentos import Momento
from anim import R

def manos(*a, **k): return dict(L=(*a,), R=(*a,), **k)

# =========================================================================== de las personas
class Rodar:
    """rueda hacia adelante y sale parado: el cuerpo se hace bola y da la vuelta completa. El avance lo pone el juego"""
    dura, ciclo = .62, False
    def __call__(e, Es, rig):
        h0 = rig.cab["LeftUpperLeg"].z; s3 = lambda x: (lambda v: v*v*(3 - 2*v))(min(1., max(0., x)))
        def fn(u):
            bola = s3(u/.24)*(1 - s3((u - .74)/.26)); th = 360.*s3((u - .10)/.70); C = mv.Cuerpo(rig, Es)
            C.gira("LowerTorso", ax=24*bola); C.gira("UpperTorso", ax=52*bola); C.cabeza(adelante=38*bola)
            for l in "LR": C.brazo(l, adelante=74*bola + 8, abrir=6, codo=20 + 84*bola)
            alto = h0*(1 - bola) + (.36 + .10*math.sin(math.radians(th*.5)))*bola; G = R(th); H = Vector((0, 0, alto)); C.raiz = Vector((0, 0, alto - h0))
            for l in "LR":
                B = rig.tobillo[l]; dy = -.06 if l == "L" else .10; pie = Vector((B.x, B.y + dy - .24*bola, (B.z - h0)*(1 - bola) + (-.30)*bola)); C.pies[l] = (H + G @ (pie - Vector((0, 0, 0))), G @ R(-24*bola, 0, 0))
            C.rot["HumanoidRootPart"] = G @ C.rot.get("HumanoidRootPart", Matrix.Identity(3)); return C.pose()
        return fn, round(e.dura*30)
class Alerta(Momento):
    """parado, listo: rodillas flojas, las manos arriba de la cintura, voltea a los lados"""
    dura = 3.2; base = dict(tor=9., cab=-3., h=.958, ly=-.15, ry=.17, rp=5., lg=-8., rg=22., tor_g=-6., L=("empuja", .06, -.50, -.34), R=("empuja", .12, -.40, -.42))
    def claves(e, Es): return [(0., {}), (.80, dict(h=.950, tor=11., cab_g=14., x=.012)), (1.60, dict(h=.958, tor=9., cab_g=4., x=0.)), (2.40, dict(h=.950, tor=11., cab_g=-16., x=-.012)), (e.dura, dict(e.base, cab_g=0., x=0.))]
class Tocado(Momento):
    """le pegan: se le va el hombro y encoge la cabeza, medio paso atrás"""
    dura, ciclo, entra, sale = .52, False, .04, .16
    def claves(e, Es): return [(0., {}), (.09, dict(tor=16., tor_g=-24., cab=18., cab_g=20., cab_l=-10., x=-.02, y=.05, h=.945, tiembla=.4, L=("empuja", .10, -.44, .02), R=("vientre", .10, .06))), (.22, dict(tor=20., tor_g=-14., y=.10, h=.93, ry=.20, L=("empuja", .16, -.40, -.05))), (e.dura, dict(e.DE_PIE))]
class Derribado(Momento):
    """lo tumban de espaldas"""
    dura, ciclo, entra = .95, False, .04
    def claves(e, Es):
        f = dict(e.BOCA_ARRIBA, cab=22., ly=-.34, lz=.06, lp=-10., ry=-.22, rz=.0, rp=0., rg=16., lg=-14.); f.update(L=("tendida", .56, .36, .8, .1, -1), R=("tendida", .52, .30, .8, .1, -1))
        return [(0., {}), (.12, dict(tor=-16., cab=10., y=.10, h=.93, ry=.26, rz=.06, L=("busca", .5, -.4), R=("busca", .5, -.4))), (.34, dict(tor=-8., pel=-26., cab=26., y=.28, h=.52, ly=-.10, L=("busca", .6, -.5), R=("busca", .6, -.5))), (.54, dict(f, h=.150, pel=-74.)), (.66, dict(f, h=.165, cab=30.)), (.78, dict(f)), (e.dura, dict(f))]
class Pararse(Momento):
    """de espaldas en el piso a de pie: se apoya en una mano, junta los pies y se levanta"""
    dura, ciclo, sale = 1.05, False, .12
    def __init__(e): d = Derribado(); f = dict(e.BOCA_ARRIBA, cab=22., ly=-.34, lz=.06, lp=-10., ry=-.22, rz=0., rp=0., rg=16., lg=-14.); f.update(L=("tendida", .56, .36, .8, .1, -1), R=("tendida", .52, .30, .8, .1, -1)); e.base = f
    def claves(e, Es): return [(0., dict(e.base)), (.22, dict(h=.17, pel=-40., tor=34., cab=24., y=.30, L=("piso", .30, .42), R=("ofrece", .10, -.30))), (.46, dict(h=.34, pel=4., tor=40., cab=8., y=.16, ly=-.10, lz=0., lp=0., ry=.10, rp=24., L=("piso", .30, .30), R=("ofrece", .14, -.44))), (.72, dict(h=.66, pel=14., tor=36., cab=-6., y=.05, rp=12., L=("busca", .30, -.70), R=("busca", .30, -.66))), (e.dura, dict(e.DE_PIE))]
class Agarrado(Momento):
    """lo traen agarrado: empuja con los dos brazos, se echa para atrás y se sacude"""
    dura = 1.2; base = dict(tor=-6., cab=-14., h=.93, ly=-.20, ry=.24, rp=8., **manos("empuja", .16, -.74, .06), tiembla=.5)
    def claves(e, Es): return [(0., {}), (.24, dict(tor=-14., tor_g=22., cab_g=-26., x=.03, h=.915, L=("empuja", .22, -.86, .12), R=("empuja", .10, -.56, -.05))), (.50, dict(tor=6., tor_g=4., cab=6., cab_g=0., y=.04, h=.90)), (.76, dict(tor=-14., tor_g=-22., cab_g=26., x=-.03, y=0., h=.92, R=("empuja", .22, -.86, .12), L=("empuja", .10, -.56, -.05))), (1.0, dict(tor=4., tor_g=-4., cab_g=0., x=0., h=.905)), (e.dura, dict(e.base, tor_g=0., cab_g=0., x=0., y=0.))]
class Zafarse(Momento):
    """junta los brazos y se los quita de encima de un empujón"""
    dura, ciclo, sale = .80, False, .22; base = dict(tor=-6., cab=-14., h=.93, ly=-.20, ry=.24, rp=8., **manos("empuja", .16, -.74, .06), tiembla=.4)
    def claves(e, Es): return [(0., {}), (.16, dict(tor=26., cab=20., h=.86, y=.03, tiembla=0., **manos("empuja", .04, -.34, -.10))), (.30, dict(tor=10., cab=-8., h=.94, y=-.10, ly=-.36, **manos("empuja", .46, -.86, .04))), (.42, dict(tor=16., **manos("empuja", .66, -.70, 0.))), (e.dura, dict(e.DE_PIE))]
class Arrastrado(Momento):
    """lo jalan con la lengua: se cuelga hacia atrás con los talones clavados y jala con las dos manos"""
    dura = .9; base = dict(tor=6., pel=-24., cab=10., h=.84, y=.22, ly=-.42, lp=-24., ry=-.22, rp=-18., L=("ofrece", -.02, -.10), R=("ofrece", -.02, -.22), tiembla=.6)
    def claves(e, Es): return [(0., {}), (.22, dict(tor=14., tor_g=10., h=.82, ly=-.36, L=("ofrece", -.02, -.02), cab_g=-14.)), (.45, dict(tor=2., tor_g=0., h=.85, ly=-.46, ry=-.16, cab_g=0.)), (.68, dict(tor=12., tor_g=-10., h=.82, ry=-.26, cab_g=14., R=("ofrece", -.02, -.14))), (e.dura, dict(e.base, tor_g=0., cab_g=0.))]
class Usar(Momento):
    """usa algo que tiene enfrente, a la altura de la cintura"""
    dura = 1.0; base = dict(tor=16., cab=16., h=.955, ly=-.14, ry=.12, L=("empuja", .02, -.62, -.36), R=("empuja", -.02, -.66, -.30))
    def claves(e, Es): return [(0., {}), (.25, dict(R=("empuja", -.06, -.70, -.22), tor_g=4., cab=18.)), (.50, dict(L=("empuja", -.02, -.68, -.28), R=("empuja", .04, -.58, -.38), tor_g=-3.)), (.75, dict(R=("empuja", -.02, -.72, -.26), L=("empuja", .06, -.58, -.40), cab=14.)), (e.dura, dict(e.base, tor_g=0.))]
class Armar(Momento):
    """levanta y empuja cosas pesadas: arma la barricada"""
    dura = 1.1; base = dict(tor=34., pel=8., cab=-6., h=.86, ly=-.26, ry=.20, rp=14., **manos("empuja", .14, -.62, -.42))
    def claves(e, Es): return [(0., {}), (.30, dict(tor=16., pel=2., h=.93, cab=-2., **manos("empuja", .12, -.66, -.10))), (.55, dict(tor=26., y=-.10, h=.90, rp=26., **manos("empuja", .14, -.86, -.06), tiembla=.4)), (.80, dict(tor=30., y=-.06, h=.88, tiembla=0., **manos("empuja", .18, -.70, -.30))), (e.dura, dict(e.base, y=0.))]
class Rociar(Momento):
    """el extintor: la derecha lo sostiene en la cadera y la izquierda barre con la boquilla"""
    dura = 1.0; base = dict(tor=14., cab=4., h=.935, ly=-.22, ry=.20, rp=6., R=("vientre", -.06, .06), L=("empuja", -.10, -.72, -.16))
    def claves(e, Es): return [(0., {}), (.25, dict(tor_g=-14., tor=17., cab_g=8.)), (.50, dict(tor_g=0., tor=15., y=.012)), (.75, dict(tor_g=14., tor=17., cab_g=-8., y=0.)), (e.dura, dict(e.base, tor_g=0., cab_g=0.))]
class Toser(Momento):
    """se dobla tosiendo, con el brazo en la boca"""
    dura = 1.3; base = dict(tor=24., cab=20., h=.93, L=("vientre", .02, 0.), R=("cara", .03))
    def claves(e, Es): return [(0., {}), (.12, dict(tor=38., cab=32., h=.90, tiembla=.7)), (.30, dict(tor=26., cab=20., h=.925, tiembla=.1)), (.42, dict(tor=42., cab=34., h=.89, tiembla=.8)), (.62, dict(tor=30., cab=22., tiembla=.1)), (.95, dict(tor=20., cab=8., h=.94)), (e.dura, dict(e.base, tiembla=0.))]
class Inyectarse(Momento):
    """se pica en el antebrazo izquierdo y aprieta"""
    dura, ciclo, entra, sale = 1.9, False, .10, .25
    def claves(e, Es): return [(0., {}), (.35, dict(tor=10., cab=24., cab_g=14., L=("ofrece", -.16, -.30), R=("empuja", .20, -.40, .06))), (.62, dict(cab=28., R=("empuja", -.42, -.50, -.16))), (.74, dict(tor=16., tiembla=.7, R=("empuja", -.46, -.54, -.22))), (1.25, dict(tor=14., tiembla=.25)), (1.45, dict(cab=-14., tor=-4., tiembla=.5, R=("empuja", .10, -.36, -.10))), (e.dura, dict(e.DE_PIE))]
class Lanzar(Momento):
    """avienta algo por arriba del hombro, con todo el cuerpo"""
    dura, ciclo, entra, sale = .85, False, .06, .24
    def claves(e, Es): return [(0., {}), (.26, dict(tor=-10., tor_g=-38., cab_g=30., y=.08, ry=.34, rp=10., ly=-.20, L=("frente", .02), R=("mano", .34, .16, 1.62, (0, .3, .9), (-.4, -.8, 0), (.9, .3, -.2)))), (.42, dict(tor=20., tor_g=26., cab_g=-10., y=-.12, ly=-.46, rp=40., h=.93, L=("vientre", .05, .10), R=("frente", .10))), (.56, dict(tor=30., tor_g=34., h=.91, R=("empuja", -.30, -.70, -.40))), (e.dura, dict(e.DE_PIE))]
class Cubrirse(Momento):
    """se planta de lado con los antebrazos por delante"""
    dura = 1.6; base = dict(tor=14., tor_g=-16., cab=6., cab_g=12., h=.90, ly=-.30, ry=.24, rp=8., lg=-6., rg=34., L=("empuja", -.22, -.50, .10), R=("empuja", -.16, -.38, -.04))
    def claves(e, Es): return [(0., {}), (.8, dict(tor=16., h=.893, L=("empuja", -.22, -.48, .09))), (e.dura, dict(e.base))]
class Estocar(Momento):
    """una estocada larga: se avienta de lado con el brazo derecho estirado"""
    dura, ciclo, entra, sale = .85, False, .05, .26
    def claves(e, Es): return [(0., {}), (.20, dict(tor=6., tor_g=-34., cab_g=28., h=.91, y=.06, ry=.24, L=("frente", -.10), R=("empuja", .16, -.10, -.16))), (.34, dict(tor=26., pel=10., tor_g=34., cab_g=-22., cab=-10., h=.80, y=-.22, ly=-.72, ry=.52, rp=44., L=("abre", -.30), R=("frente", .0))), (.52, dict(tor=28., h=.80)), (e.dura, dict(e.DE_PIE))]

class Saltar(Momento):
    """brinca: se estira, recoge las piernas y las baja buscando el piso"""
    dura, ciclo, entra = .80, False, .05
    def claves(e, Es): return [(0., {}), (.08, dict(tor=16., h=.93, **manos("busca", .36, -.70))), (.22, dict(tor=6., cab=-10., h=1.0, ly=-.18, lz=.26, lp=24., ry=.16, rz=.12, rp=46., L=("abre", -.20), R=("empuja", .14, -.40, .10))), (.46, dict(tor=12., cab=6., h=.98, ly=-.24, lz=.34, lp=10., ry=.06, rz=.26, rp=30., **manos("abre", -.24))), (e.dura, dict(tor=16., cab=12., h=.97, ly=-.20, lz=.16, lp=-4., ry=.10, rz=.10, rp=10., **manos("abre", -.38)))]
class Barrida(Momento):
    """se barre: una pierna estirada por delante, la otra doblada y una mano rozando el piso"""
    dura, ciclo, entra, sale = .68, False, .03, .16
    def claves(e, Es):
        f = dict(h=.36, y=.06, pel=-34., tor=16., cab=20., ly=-.86, lz=.05, lp=-24., lg=-6., ry=-.02, rz=.06, rp=30., rg=24., L=("frente", -.30), R=("piso", .34, .34)); return [(0., {}), (.12, dict(tor=20., h=.70, ly=-.40, ry=.16, rp=20., **manos("busca", .42, -.56))), (.22, dict(f)), (.44, dict(f, tor=20., h=.35)), (e.dura, dict(e.DE_PIE, tor=16., h=.90))]
class Girar:
    """da vueltas con el arma por fuera: una vuelta completa por ciclo"""
    dura, ciclo = .42, True
    def __call__(e, Es, rig):
        h0 = rig.cab["LeftUpperLeg"].z
        def fn(u):
            C = mv.Cuerpo(rig, Es); C.gira("LowerTorso", ax=9); C.gira("UpperTorso", ax=17); C.cabeza(adelante=-8); C.brazo("R", adelante=22, abrir=80, codo=12); C.brazo("L", adelante=10, abrir=62, codo=34); G = R(0, 0, 360.*u); H = Vector((0, 0, h0*.93)); C.raiz = Vector((0, 0, h0*(.93 - 1)))
            for l, f in (("L", 0.), ("R", .5)):
                B = rig.tobillo[l]; sube = max(0., math.sin(2*math.pi*(u*2 + f)))*.07; C.pies[l] = (H + G @ Vector((B.x*1.35, B.y + (-.10 if l == "L" else .12), B.z - h0*.93 + sube)), G @ R(8 if l == "L" else -10, 0, 0))
            C.rot["HumanoidRootPart"] = G @ C.rot.get("HumanoidRootPart", Matrix.Identity(3)); return C.pose()
        return fn, round(e.dura*30)
class Esconderse(MO.EnLaEsquina):
    """hecho bolita en el piso, con la cara entre las rodillas; de repente se asoma"""
    dura = 4.6
    def claves(e, Es): return [(0., {}), (.40, dict(tor=51., cab=42.)), (.80, dict(tor=46.)), (1.50, dict(tor=50., tiembla=.3)), (2.10, dict(tor=34., cab=-20., cab_g=14., tiembla=.1)), (2.80, dict(cab=-22., cab_g=-16.)), (3.40, dict(tor=50., cab=42., cab_g=0., tiembla=.4)), (e.dura, dict(e.base))]

# =========================================================================== de los infectados
class Abalanzarse(Momento):
    """en el aire, con los brazos por delante y las piernas atrás"""
    dura = .6; base = dict(tor=34., pel=26., cab=-46., h=.90, y=-.10, ly=.42, lz=.30, lp=62., ry=.62, rz=.22, rp=70., **manos("frente", .12), tiembla=.4)
    def claves(e, Es): return [(0., {}), (.3, dict(tor=38., ly=.52, lz=.34, L=("frente", .02), R=("frente", .20))), (e.dura, dict(e.base))]
class TomarVuelo(Momento):
    """se agacha antes de saltar: es el aviso"""
    dura, ciclo, entra = .34, False, .06
    def claves(e, Es): return [(0., {}), (.22, dict(tor=46., pel=16., cab=-44., h=.70, y=.06, ly=-.10, ry=.24, rp=34., **manos("busca", .46, -.44), tiembla=.5)), (e.dura, dict(h=.66, tiembla=.8))]
class Agarrar(Momento):
    """tiene a alguien enfrente: lo rodea con los brazos y lo muerde"""
    dura = 1.3; base = dict(tor=20., cab=-6., h=.945, y=-.04, ly=-.18, ry=.20, rp=8., L=("empuja", .02, -.80, .10), R=("empuja", .06, -.76, -.04), tiembla=.4)
    def claves(e, Es): return [(0., {}), (.22, dict(tor=8., cab=-34., cab_l=14., tor_g=8.)), (.40, dict(tor=36., cab=20., cab_l=22., tor_g=-6., y=-.10, tiembla=1.)), (.66, dict(tor=30., cab=26., cab_g=-16.)), (.84, dict(tor=8., cab=-30., cab_l=-14., cab_g=0., tor_g=-10., y=-.02, tiembla=.3)), (1.04, dict(tor=35., cab=18., cab_l=-20., tor_g=6., y=-.09, tiembla=1.)), (e.dura, dict(e.base, tor_g=0., cab_l=0., cab_g=0.))]
class Gritar(Momento):
    """se dobla y grita hacia arriba con los brazos abiertos"""
    dura, ciclo, entra, sale = 1.5, False, .08, .28
    def claves(e, Es): return [(0., {}), (.26, dict(tor=36., cab=26., h=.91, **manos("vientre", .04, .04))), (.46, dict(tor=-16., cab=-42., h=.955, tiembla=1.2, **manos("abre", -.38))), (1.08, dict(tor=-12., cab=-36., tiembla=1.2)), (e.dura, dict(e.DE_PIE, tor=10.))]
class Aturdido(Momento):
    """no sabe ni dónde está: se tambalea con la cabeza colgando"""
    dura = 1.8; base = dict(tor=22., cab=26., h=.93, ly=-.10, ry=.16, L=("cuelga", .3), R=("cuelga", .2))
    def claves(e, Es): return [(0., {}), (.45, dict(x=.06, tor_l=14., cab_l=18., pel_l=5., h=.915, L=("busca", .52, -.50))), (.90, dict(x=0., tor_l=0., cab_l=0., pel_l=0., tor=28., cab=34., h=.92, L=("cuelga", .3))), (1.35, dict(x=-.06, tor_l=-14., cab_l=-18., pel_l=-5., tor=20., h=.915, R=("busca", .52, -.50))), (e.dura, dict(e.base, x=0., tor_l=0., cab_l=0., pel_l=0.))]
class Empujado(Momento):
    """el chorro lo avienta para atrás: se tapa la cara y recula"""
    dura = .7; base = dict(tor=-8., cab=22., h=.92, y=.04, ly=-.24, lp=-10., ry=.20, L=("empuja", -.16, -.52, .26), R=("empuja", -.10, -.44, .16), tiembla=.6)
    def claves(e, Es): return [(0., {}), (.18, dict(ly=.02, lz=.07, tor_g=8.)), (.35, dict(ly=.24, lz=0., lp=0., ry=-.18, rp=-10., tor_g=0.)), (.52, dict(ry=.02, rz=.07, tor_g=-8.)), (e.dura, dict(e.base, ry=.20, rz=0., rp=0., tor_g=0.))]
class Atrapado(Momento):
    """tiene un pie en la trampa: jala y jala"""
    dura = 1.4; base = dict(tor=24., cab=22., h=.90, x=-.03, ly=-.16, ry=.10, L=("busca", .40, -.56), R=("busca", .30, -.70))
    def claves(e, Es): return [(0., {}), (.24, dict(tor=6., cab=-20., y=.12, h=.92, ry=.32, rz=0., rp=20., tiembla=.9)), (.48, dict(tor=34., cab=30., y=.02, h=.86, tiembla=.2)), (.80, dict(tor=10., tor_g=24., cab=-10., cab_g=20., y=.10, h=.91, tiembla=1.)), (1.08, dict(tor=36., tor_g=0., cab_g=0., cab=34., y=0., h=.85, tiembla=.2, L=("busca", .20, -.86))), (e.dura, dict(e.base, y=0.))]
class ToserGas(Momento):
    """se echa atrás y tose una bocanada al frente"""
    dura, ciclo, entra, sale = 1.1, False, .06, .24
    def claves(e, Es): return [(0., {}), (.30, dict(tor=-10., cab=-24., h=.965, **manos("busca", .5, -.5))), (.44, dict(tor=38., cab=2., y=-.08, h=.92, ly=-.26, tiembla=.8, **manos("abre", -.50))), (.60, dict(tor=26., cab=-6.)), (.70, dict(tor=40., cab=4., tiembla=.8)), (e.dura, dict(e.DE_PIE, tor=16.))]
class Inflarse(Momento):
    """se va inflando, se dobla hacia atrás y revienta"""
    dura, ciclo, entra, sale = 2.1, False, .10, .30
    def claves(e, Es): return [(0., {}), (.35, dict(tor=18., cab=14., h=.95, **manos("vientre", .02, .02), tiembla=.4)), (.80, dict(tor=2., cab=-14., tiembla=.7)), (1.30, dict(tor=-20., cab=-38., h=.93, tiembla=1.4, **manos("abre", -.45))), (1.44, dict(tor=44., cab=26., h=.84, y=-.06, tiembla=1., **manos("abre", -.30))), (1.70, dict(tor=40., cab=30., tiembla=.2, **manos("cuelga", .4))), (e.dura, dict(e.DE_PIE, tor=20.))]
class Embestir(Momento):
    """el Crisol a toda carrera: el hombro por delante, sin frenar"""
    dura = .62; base = dict(tor=44., tor_g=-30., pel=16., cab=-34., cab_g=24., h=.88, y=-.05, ly=-.42, lz=.04, lp=-16., ry=.46, rz=.12, rp=54., L=("empuja", -.20, -.46, .06), R=("empuja", .16, -.10, -.22), tiembla=.3)
    def claves(e, Es): return [(0., {}), (.155, dict(ly=.02, lz=0., lp=8., ry=.22, rz=.34, rp=62., h=.86)), (.31, dict(ly=.46, lz=.12, lp=54., ry=-.42, rz=.04, rp=-16., h=.88)), (.465, dict(ly=.22, lz=.34, lp=62., ry=.02, rz=0., rp=8., h=.86)), (e.dura, dict(e.base))]

MOVIMIENTOS = dict(alerta=Alerta, rodar=Rodar, tocado=Tocado, derribado=Derribado, pararse=Pararse, agarrado=Agarrado, zafarse=Zafarse, arrastrado=Arrastrado, usar=Usar, armar=Armar, rociar=Rociar, toser=Toser, inyectarse=Inyectarse, lanzar=Lanzar, cubrirse=Cubrirse, estocar=Estocar, saltar=Saltar, barrida=Barrida, girar=Girar, esconderse=Esconderse,
                   abalanzarse=Abalanzarse, tomar_vuelo=TomarVuelo, agarrar=Agarrar, gritar=Gritar, aturdido=Aturdido, empujado=Empujado, atrapado=Atrapado, toser_gas=ToserGas, inflarse=Inflarse, embestir=Embestir)

def esqueleto(sexo="hombre"):
    """solo los huesos del maniquí base (con las suelas, para que pise bien)"""
    import numpy as np
    from cuerpo import armar_esqueleto
    from maniqui import ManiquiHombre, ManiquiMujer
    from persona import RigPersona
    bpy.ops.wm.read_factory_settings(use_empty=True); bpy.context.scene.render.fps = 30
    m = (ManiquiHombre if sexo == "hombre" else ManiquiMujer)(); V, J, W = m.media(); V = np.vstack([V, V*[-1, 1, 1]]); arm = armar_esqueleto({k: Vector(v) for k, v in J.items()}); arm.name = "Esqueleto"
    p = V[V[:, 2] < .03]; return arm, RigPersona(arm, {s: p[p[:, 0]*x > .01][::3] for s, x in (("L", 1), ("R", -1))}, {})

if __name__ == "__main__":
    sal = sys.argv[1]; cual = [a for a in sys.argv[2:] if not a.startswith("--")]
    arm, rig = esqueleto(); E = mv.Estilo(); E.cid = "practica"
    for n, K in MOVIMIENTOS.items():
        if cual and n not in cual: continue
        m = K(); fn, nn = m(E, rig); rig.grabar(n, fn, nn, ciclo=m.ciclo); print(n, nn, flush=True)
    if "--fbx" in sys.argv:
        os.makedirs(sal, exist_ok=True)
        for a in bpy.data.actions:
            arm.animation_data.action = a; bpy.context.scene.frame_start, bpy.context.scene.frame_end = [int(v) for v in a.frame_range]
            bpy.ops.export_scene.fbx(filepath=f"{sal}/{a.name}.fbx", object_types={"ARMATURE"}, apply_scale_options="FBX_SCALE_UNITS", add_leaf_bones=False, bake_anim=True, bake_anim_use_all_actions=False, bake_anim_use_nla_strips=False, bake_anim_simplify_factor=0.)
    else:
        bpy.ops.export_scene.gltf(filepath=sal, export_format="GLB", export_animations=True, export_animation_mode="ACTIONS", export_force_sampling=True, export_optimize_animation_size=True, export_yup=True)
        print("OK", os.path.getsize(sal)//1024, "KB")
