"""Los lugares del edificio académico (capítulo 1). Cada función dibuja en coordenadas locales; edificio.py los acomoda.

Los muros de los cuartos son de una sola cara (la de adentro): desde afuera no estorban y el cuarto se ve completo
desde cualquier lado, como una maqueta. La orilla de arriba lleva una tapa que marca el corte.
"""
import math, random
import kit, rotulos as R
from kit import ALTO_SALON

GRUESO = .15


def muro(E, x0, x1, H, mat="pared", huecos=(), z0=0.0, zoclo=True, tapa=True, grupo="muros", dos=False, remate=None):
    """Muro en y = 0 que se ve desde -Y. huecos: [(centro, ancho, base, alto)]. dos=True: también la cara de atrás."""
    e = GRUESO; hs = sorted(huecos); cur = x0; atras = "" if dos else " +y"
    def b(a, c, z, w, izq=False, der=False):
        if c - a < .01 or w - z < .01: return
        E.caja(grupo, mat, (c - a, e, w - z), ((a + c)/2, e/2, (z + w)/2), sin="-z" + (" -x" if not izq else "") + (" +x" if not der else "") + atras + ("" if w < H - .01 + z0 and False else " +z"))
    def canto(a, c, z, sg):
        if c - a > .01: E.caja(grupo, mat, (c - a, e, .002), ((a + c)/2, e/2, z), sin="-x +x -y +y " + ("-z" if sg > 0 else "+z"))
    for (c, w, base, h) in hs:
        a, d = c - w/2, c + w/2; b(cur, a, z0, z0 + H, der=True, izq=cur > x0); b(a, d, z0, z0 + base); b(a, d, z0 + base + h, z0 + H)
        if base > 0: canto(a, d, z0 + base, 1)
        canto(a, d, z0 + base + h, -1); cur = d
    b(cur, x1, z0, z0 + H, izq=cur > x0)
    if tapa: E.caja("muros", "corte", (x1 - x0 + e, e, .004), ((x0 + x1 + e)/2, e/2, z0 + H + .002), sin="-z")
    if zoclo:
        cur = x0
        for (c, w, base, h) in [q for q in hs if q[2] < .1] + [(x1 + 50, 100, 0, 1)]:
            if c - w/2 - .09 > cur: E.caja(grupo, "zoclo", (c - w/2 - .09 - cur, .014, .10), ((cur + c - w/2 - .09)/2, -.007, z0 + .05), sin="+y -z"); 
            cur = c + w/2 + .09
    if remate: E.caja(grupo, remate, (x1 - x0, .016, .05), ((x0 + x1)/2, -.008, z0 + H - .03), sin="+y")


def cascaron(E, W, F, H=ALTO_SALON, pared="pared_gris", piso="loseta", puertas=(), ventanas=True, techo=True, lamparas=(3.0, 2.4),
             abiertas=(), persianas=0, sombra=640, apagadas=(), norte=()):
    """Cuarto con puertas al sur (pasillo) y ventanal al norte; medidas interiores W x F."""
    E.caja("piso", piso, (W + .3, F + .3, .12), (0, 0, -.06), sin="-z -x +x -y +y")
    with E.en(0, -F/2, 0, 180): muro(E, -W/2, W/2, H, pared, [(-c, w, 0, 2.13) for c, w in puertas])
    for s in (-1, 1):
        with E.en(s*W/2, 0, 0, -90*s): muro(E, -F/2, F/2, H, pared)
    with E.en(0, F/2, 0, 0):
        if ventanas:
            hv = min(1.75, H - .95 - .22); muro(E, -W/2, W/2, H, "pared", [(0, W - .5, .95, hv)]); kit.ventanal(E, -W/2 + .25, W/2 - .25, GRUESO/2, base=.95, alto=hv, abiertas=abiertas, persianas=persianas)
        else: muro(E, -W/2, W/2, H, pared, list(norte))
    if techo: kit.plafon(E, -W/2, W/2, -F/2, F/2, H, lamparas, apagadas=apagadas)
    if sombra: E.sombra(-W/2, -F/2, W/2, F/2, px=sombra) if abs(E.T[0, 0] - 1) < 1e-6 and not E.T[:3, 3].any() else sombra_local(E, -W/2, -F/2, W/2, F/2, sombra)


def sombra_local(E, x0, y0, x1, y1, px=640, z=0.0, dz=.004):
    import numpy as np
    P = [(E.T @ np.array((x, y, z, 1.)))[:3] for x in (x0, x1) for y in (y0, y1)]; a, b = np.min(P, 0), np.max(P, 0); E.sombra(a[0], a[1], b[0], b[1], a[2], px, dz)


def guillotina(E, x, y, z, rot=0, hoja=True):
    with E.en(x, y, z, rot):
        E.caja("muebles", "madera_clara", (.46, .34, .028), (0, 0, .020)); E.caja("muebles", "metal_verde", (.46, .02, .05), (0, .165, .045)); E.caja("muebles", "acero", (.014, .36, .018), (.226, 0, .036)); [E.cilindro("muebles", "goma", .014, .01, (a*.2, b*.14, .005)) for a in (-1, 1) for b in (-1, 1)]
        E.cilindro("muebles", "acero", .012, .05, (.24, .16, .045), (0, 90, 0))
        if hoja: E.extrusion("muebles", "acero", [(0, 0), (.40, -.02), (.42, .03), (.02, .055)], .005, (.243, .16, .05), (90, 0, -90), bisel=.001); E.cilindro("muebles", "negro", .014, .13, (.243, -.30, .058), (90, 0, 0))


def salon(E, numero="503", estado="normal", sem=0, hoja_aparte=False, sombra=640, simple=False):
    """Salón de 14 x 10 x 3 m: paneles grises, 34 butacas amarillas en 6 filas, pizarrón al oriente, ventanal al norte
    (a la izquierda de quien ve el pizarrón) y puertas al pasillo por el sur. El 407 se dibuja en espejo.
    estado: normal | vacio | 503 (la mañana del 1.1) | 407 (atrancado con el archivero)."""
    r = random.Random(sem or sum(map(ord, numero))); W, F, H = 14.0, 10.0, ALTO_SALON; caos = estado in ("503", "407")
    cascaron(E, W, F, H, puertas=[(-W/2 + 1.4, 1.1), (W/2 - 1.4, 1.1)], abiertas=(2, 5, 9) if caos else (4,), persianas=.0 if simple else .32, sombra=sombra, apagadas=((0, 1), (3, 2)) if caos else ())
    xp = W/2 - 1.4
    with E.en(rz=0):
        kit.puerta_salon(E, xp, -F/2 - GRUESO/2, 180, numero=None, abierta=None if hoja_aparte else (0 if estado != "vacio" else -35)); kit.placa(E, xp - .78, 1.72, numero, y=-F/2 - GRUESO - .001) if False else None
        kit.puerta_salon(E, -xp, -F/2 - GRUESO/2, 180)
    ex = W/2       # muro del pizarrón
    kit.pizarron(E, ex, -.2, 1.55, rot=-90, ancho=4.2, tipo={"503": "503", "407": "407"}.get(estado, "normal"))
    kit.escritorio(E, ex - 1.7, 2.3, rot=-90); kit.silla(E, ex - .95, 2.4, rot=-78, mat="negro" if False else "plastico_gris")
    kit.minisplit(E, ex, -3.3, 2.55, rot=-90); kit.reloj_pared(E, ex, 3.1, 2.45, rot=-90, h=8, m=2 if estado != "503" else 47)
    kit.bote_basura(E, ex - .45, -4.45, 20)
    # mesa de la guillotina en la esquina del fondo junto a la puerta, tablero y extintor
    with E.en(ex - .62, 4.45, 0, 0): E.pieza("mesa_chica", lambda e: mesa(e, 1.0, .6, .74)); guillotina(E, 0, 0, .755, rot=8, hoja=estado != "503"); [E.rotulo("objetos", lambda k=k: R.hoja(k), f"hoja{k}", .21, .28, (-.33 + k*.012, -.05, .757 + k*.002), (0, 0, 90 + k*6)) for k in range(3)]
    kit.tablero_avisos(E, -W/2, 2.6, 1.55, rot=90, ancho=1.5); kit.extintor(E, -W/2, -3.9, 1.0, rot=90)
    kit.librero(E, -W/2 + .18, -1.1, rot=90, sem=r.randrange(9)); kit.librero(E, -W/2 + .18, -.18, rot=90, sem=r.randrange(9) + 1)
    # 34 butacas en 6 filas (6, 6, 6, 6, 5, 5) mirando al pizarrón (+X)
    for fi, nb in enumerate((6, 6, 6, 6, 5, 5)):
        for k in range(nb):
            x = ex - 3.45 - fi*1.42; y = 3.55 - k*1.32 - (.6 if nb == 5 else 0); q = r.random()
            floja = estado == "503" and fi == 3 and k == 0
            if estado == "407" and x > 3 and False: continue
            j = {"503": (.30, 34), "407": (.10, 9), "vacio": (.05, 6)}.get(estado, (.03, 3)); tir = q < {"503": .24, "407": .06}.get(estado, 0) and not floja
            kit.butaca(E, x + r.uniform(-j[0], j[0])*.6, y + r.uniform(-j[0], j[0])*.45, 90 + r.uniform(-j[1], j[1]), floja=floja, tirada=tir)
    # muebles pegados a la pared: moldura, contactos y la mugre de siempre
    for s, w in ((180, W), (0, 0)):
        if w and not simple:
            with E.en(0, -F/2, 0, s): E.caja("muros", "madera", (W - 5.2, .02, .09), (0, -.01, .86), sin="+y")
    if not simple:
        for x in (-3.2, 2.0):
            with E.en(x, -F/2, 0, 180): contacto(E, 0, .38)
        with E.en(ex, 0, 0, -90): contacto(E, 2.9, .38); kit.chorreo(E, -3.4, 2.38, .9, 1.0, sem=1)
    if estado == "503":
        for _ in range(16): kit.hoja_suelta(E, r.uniform(-6, 6), r.uniform(-4.5, 4.5), r.uniform(0, 360))
        for k in range(6): kit.mochila(E, r.uniform(-5.4, 3), r.uniform(-4, 4), 0, r.uniform(0, 360), ("tela_azul", "tela_negra", "tela_roja", "tela_gris", "tela_verde", "tela_azul")[k], tirada=k % 3 > 0)
        lentes(E, ex - 2.45, 1.2, .0, 25); E.cilindro("objetos", "cromo", .011, .46, (-2.0, -2.4, .013), (90, 0, 34))      # los lentes de Ortega, intactos; la pata de la butaca
        kit.mancha(E, ex - 2.2, -1.3, (.95, .8), 15, sem=0); kit.mancha(E, ex - 1.75, -3.2, (1.7, .62), 78, tipo="arrastre", sem=1); kit.mancha(E, 1.2, -1.0, (.7, .7), 40, tipo="salpicadura", sem=2)
        with E.en(xp + .95, -F/2, 0, 180): kit.mancha(E, 0, -.005, (.17, .17), 8, tipo="mano", z=1.18, pared=True, sem=1)
        [kit.libro(E, *p, abierto=q) for p, q in (((-1.2, 1.9, .004, 40, 2), True), ((2.6, -3.1, .004, 110, 5), False), ((-4.4, -.4, .004, 12, 0), True))]
    if estado == "407":
        # el archivero de cuatro cajones atrancando la puerta, butacas encimadas y el estante con los libros de Cálculo
        kit.archivero(E, xp, -F/2 + .42, 180, abierto=2); kit.archivero(E, -xp, -F/2 + .42, 180); kit.butaca(E, -xp + .7, -F/2 + .75, 150, tirada=True); kit.butaca(E, xp - .75, -F/2 + .8, 200, tirada=True)
        kit.librero(E, -W/2 + .18, .74, rot=90, sem=4)
        for _ in range(9): kit.hoja_suelta(E, r.uniform(-6, 6), r.uniform(-4.3, 4.3), r.uniform(0, 360))
        botiquin(E, 1.2, 4.35, 0, 15); [kit.libro(E, -5.6 + .3*k, .9 + .22*k, .004, 30*k, k + 1, abierto=k == 1) for k in range(4)]; kit.mochila(E, 2.2, 4.5, 0, 10, "tela_negra"); kit.mochila(E, 2.7, 4.42, 0, -30, "tela_roja", tirada=True); kit.mancha(E, 1.6, 3.9, (.4, .4), 0, tipo="salpicadura", sem=0)


def mesa(E, ancho, fondo, alto=.74, mat="madera_clara", pata="metal_negro", grupo="muebles"):
    E.caja(grupo, mat, (ancho, fondo, .026), (0, 0, alto - .013), bisel=.005); E.caja(grupo, "negro", (ancho - .012, fondo - .012, .010), (0, 0, alto - .030), bisel=0)
    for s in (-1, 1):
        for t in (-1, 1): E.caja(grupo, pata, (.032, .032, alto - .04), (s*(ancho/2 - .05), t*(fondo/2 - .05), (alto - .04)/2), bisel=.004)
        E.caja(grupo, pata, (.022, fondo - .12, .045), (s*(ancho/2 - .05), 0, alto - .07)); E.caja(grupo, pata, (ancho - .12, .022, .045), (0, s*(fondo/2 - .05), alto - .07))


def contacto(E, x, z): E.caja("muros", "plastico_blanco", (.075, .008, .115), (x, -.004, z), sin="+y", bisel=.003); [E.caja("muros", "negro", (.006, .002, .016), (x + a, -.0085, z + b), bisel=0) for a in (-.008, .008) for b in (-.025, .025)]


def lentes(E, x, y, z, rot=0):
    with E.en(x, y, z, rot):
        for s in (-1, 1): E.tubo("objetos", "cromo", [(s*.034 + .024*math.cos(a), .0, .024 + .019*math.sin(a)) for a in [k*math.pi/6 for k in range(12)]], .0018, lados=5, cerrado=True); E.tubo("objetos", "negro", [(s*.058, 0, .03), (s*.060, .10, .03), (s*.058, .135, .012)], .002, lados=5)
        E.tubo("objetos", "cromo", [(-.010, 0, .028), (0, -.002, .032), (.010, 0, .028)], .0016, lados=5)


def botiquin(E, x, y, z=0, rot=0, grupo="objetos"):
    with E.en(x, y, z, rot):
        [E.caja(grupo, "plastico_blanco", t, p, bisel=.004) for t, p in (((.38, .25, .01), (0, 0, .006)), ((.38, .01, .10), (0, -.12, .05)), ((.38, .01, .10), (0, .12, .05)), ((.01, .25, .10), (-.185, 0, .05)), ((.01, .25, .10), (.185, 0, .05)))]
        with E.en(0, .125, .10, rx=-20): E.caja(grupo, "plastico_blanco", (.38, .02, .24), (0, .0, .12), bisel=.008); E.caja(grupo, "plastico_rojo", (.12, .003, .036), (0, -.0115, .12)); E.caja(grupo, "plastico_rojo", (.036, .003, .12), (0, -.0115, .12))
        E.cilindro(grupo, "tela_blanca", .032, .06, (-.10, .02, .05), (0, 90, 20)); E.cilindro(grupo, "liquido_ambar", .022, .09, (.02, -.03, .055)); E.cilindro(grupo, "plastico_blanco", .015, .02, (.02, -.03, .11)); E.caja(grupo, "carton", (.09, .06, .05), (.12, .03, .04)); E.cilindro(grupo, "tela_blanca", .03, .05, (.28, -.06, .03), (90, 0, 40)); E.caja(grupo, "tela_blanca", (.24, .05, .004), (.36, -.14, .004), (0, 0, 24))


# ================================================================ pasillo del quinto
def pasillo(E, largo=64.0, ancho=3.6, H=ALTO_SALON, puertas_s=(), puertas_n=(), estado="normal", sem=1, lados=("N", "S"), ventana=True, sombra=1400, sin_puerta=()):
    """Pasillo a lo largo de X con casilleros azules a los dos lados, extintor a la mitad, máquina de café y avisos."""
    r = random.Random(sem); E.caja("piso", "loseta", (largo + .3, ancho + .3, .12), (0, 0, -.06), sin="-z -x +x -y +y"); kit.plafon(E, -largo/2, largo/2, -ancho/2, ancho/2, H, (4.0, ancho), apagadas=[(i, 0) for i in range(16) if estado != "normal" and r.random() < .3])
    for lado, sg, ps in (("S", -1, puertas_s), ("N", 1, puertas_n)):
        with E.en(0, sg*ancho/2, 0, 0 if sg > 0 else 180):
            q = lambda x: x*sg; muro(E, -largo/2, largo/2, H, "pared", [(q(x), 1.1, 0, 2.13) for x, _ in ps]); E.caja("muros", "plastico_azul", (largo, .004, .09), (0, -.002, 2.12), sin="+y -z") if False else None
            for x, num in ps:
                kit.puerta_salon(E, q(x), GRUESO/2, 0, numero=None, abierta=None if num in sin_puerta else 0); kit.placa(E, q(x) + .78, 1.72, num, y=-.001)
            lb = [-largo/2 + .5] + [v for x in sorted(q(x) for x, _ in ps) for v in (x - 1.0, x + 1.0)] + [largo/2 - .5]
            if lado in lados:
                for a, b in zip(lb[::2], lb[1::2]):
                    pausa = [t for t in (-6.6, 0.0) if a < t < b] if sg > 0 else []        # huecos para el tablero y el extintor
                    tr = []; c = a
                    for t in pausa: tr.append((c, t - 1.0)); c = t + 1.0
                    tr.append((c, b if not (sg > 0 and b > largo/2 - 1) else b - 1.6))
                    for u, v in tr:
                        n = int((v - u)/.38)
                        if n > 1: kit.casillero(E, u + ((v - u) - n*.38)/2, -.235, 0, n=n, abierto=[i for i in range(n) if estado != "normal" and r.random() < .13], sem=r.randrange(99))
            if sg > 0:
                kit.extintor(E, 0, 0, 1.0); kit.tablero_avisos(E, -6.6, 0, 1.55, ancho=1.5, feria=True); kit.maquina_cafe(E, largo/2 - 1.2, -.38, 0)
            for k in range(int(largo/9)): kit.chorreo(E, -largo/2 + 3 + k*9 + r.uniform(-2, 2), H - .02, 1.4, .8, sem=k % 3, fuerza=.3)
    for s in (-1, 1):
        with E.en(s*largo/2, 0, 0, -90*s):
            if s < 0 and ventana: muro(E, -ancho/2, ancho/2, H, "pared", [(0, ancho - .6, .95, 1.75)]); kit.ventanal(E, -ancho/2 + .3, ancho/2 - .3, GRUESO/2, abiertas=(1,))
            else: muro(E, -ancho/2, ancho/2, H, "pared")
            kit.letrero_salida(E, 0, 0, 2.72 if s > 0 else 2.84) if s > 0 else None
    if sombra: sombra_local(E, -largo/2, -ancho/2, largo/2, ancho/2, sombra)
    if estado != "normal":
        for _ in range(int(largo*.75)): kit.hoja_suelta(E, r.uniform(-largo/2 + .5, largo/2 - .5), r.uniform(-ancho/2 + .6, ancho/2 - .6), r.uniform(0, 360))


def barricada_504(E, x, y, rot=0):
    """el 504: un casillero atravesado frente a la puerta, dos butacas y un bote de basura metálico"""
    with E.en(x, y, .235, rot):
        with E.en(rx=90): kit.casillero(E, -.95, 0, 0, n=5, sem=3)
    kit.butaca(E, x - .55, y - .62, rot + 40, tirada=True); kit.butaca(E, x + .55, y - .75, rot - 160, tirada=True)
    with E.en(z=0): kit.bote_basura(E, x + 1.35, y - .45, 30, tirado=True)


def gorra(E, x, y, z=0, rot=0, mat="tela_roja"):
    with E.en(x, y, z, rot): E.torno("objetos", mat, [(.095, 0), (.098, .04), (.078, .085), (.040, .108), (0, .113)], lados=14, suave=80); E.hoja("objetos", mat, lambda u, v: ((u - .5)*.17, -.07 - .085*v*math.sin(math.pi*(.15 + .7*u)), .012 - .012*v*v), 6, 3, .004)


def zapato(E, x, y, rot=0, mat="tela_negra", z=0): 
    with E.en(x, y, z, rot): E.bloque_redondo("objetos", mat, (.095, .20, .085), (0, .035, .055), .035, seg=2); E.bloque_redondo("objetos", mat, (.095, .15, .06), (0, -.09, .045), .028, seg=2); E.caja("objetos", "plastico_blanco", (.098, .285, .022), (0, -.018, .012), bisel=.006); E.caja("objetos", "plastico_blanco", (.05, .06, .004), (0, -.055, .078), (18, 0, 0))


def pasillo_quinto(E):
    """1.2: «Sesenta y cuatro metros de casilleros»: abiertos, hojas, una mancha larga en la pared, un zapato, un vaso
    de café, la gorra de Mauricio y el 504 atrancado."""
    xs = [-24, -10, 6, 20]; pasillo(E, 64, 3.6, puertas_s=[(x, f"50{i + 1}") for i, x in enumerate(xs)], puertas_n=[(x, f"50{i + 5}") for i, x in enumerate(xs)], estado="caos", sem=5)
    detalles_pasillo(E)
    with E.en(20, -1.8, 0, 180): barricada_504(E, 0, -.75, 4)


def detalles_pasillo(E):
    with E.en(-4.4, 1.8, 0, 0): kit.mancha(E, 0, -.006, (1.35, .42), 0, tipo="arrastre", z=1.15, pared=True, sem=1); kit.mancha(E, -1.0, -.007, (.16, .16), -12, tipo="mano", z=1.22, pared=True, sem=2)
    zapato(E, -1.4, -.5, 30); gorra(E, -17.4, .3, .0, 200); kit.mancha(E, 2.6, .75, (.5, .32), 20, mat="aceite", sem=1)
    with E.en(2.45, .62, .036, 70, rx=90): E.torno("objetos", "papel", [(0, 0), (.026, 0), (.036, .09), (.033, .09), (.024, .01)])
    kit.mancha(E, -29.6, .2, (1.2, 1.0), 30, sem=0); kit.mancha(E, -26.6, -.2, (1.8, .6), 4, tipo="arrastre", sem=0); kit.mancha(E, 9.5, -.3, (.8, .8), 70, tipo="salpicadura", sem=2); kit.mochila(E, 7.6, .9, 0, 40, "tela_azul", tirada=True); kit.mochila(E, -13.8, .7, 0, 150, "tela_gris", tirada=True)
    [kit.libro(E, x, y, .004, a, k, abierto=o) for x, y, a, k, o in ((-3, .3, 30, 1, True), (4.4, -.6, 80, 3, False), (4.7, -.45, 10, 5, False), (-12.8, -.5, 130, 2, True), (13, .4, 60, 0, True))]


# ================================================================ cuarto de limpieza de Zet
def botella(E, x, y, z, k=0, grupo="productos"):
    m = ("plastico_azul", "plastico_blanco", "plastico_amarillo", "plastico_verde", "plastico_naranja", "liquido_azul")[k % 6]
    with E.en(x, y, z, k*37 % 360):
        if k % 3 == 0: E.torno(grupo, m, [(0, 0), (.044, 0), (.048, .01), (.048, .15), (.040, .175), (.018, .195), (.016, .215), (0, .215)]); E.cilindro(grupo, "plastico_rojo", .020, .025, (0, 0, .225)); E.torno(grupo, "papel", [(.0488, .04), (.0488, .12)], vuelta=200, lados=8)
        elif k % 3 == 1: E.bloque_redondo(grupo, m, (.11, .07, .20), (0, 0, .10), .022, seg=2); E.torno(grupo, m, [(.02, .195), (.013, .215), (.013, .235)]); E.bloque_redondo(grupo, "plastico_blanco", (.03, .085, .032), (0, -.015, .25), .010, seg=2); E.caja(grupo, "plastico_rojo", (.012, .012, .035), (0, -.035, .225))
        else: E.torno(grupo, m, [(0, 0), (.075, 0), (.08, .01), (.08, .19), (.074, .20), (.03, .21), (.028, .235), (0, .235)]); E.tubo(grupo, m, [(.06, 0, .20), (.075, 0, .245), (-.075, 0, .245), (-.06, 0, .20)], .007, dobla=.03)


def cubeta(E, x, y, z=0, mat="plastico_azul", volteada=False, grupo="cubetas", agua=False):
    p = [(0, .004), (.115, .004), (.12, .012), (.148, .27), (.158, .275), (.156, .29), (.143, .285), (.114, .02), (0, .02)]
    with E.en(x, y, z + (.29 if volteada else 0), 0, rx=180 if volteada else 0): E.torno(grupo, mat, p, suave=60); not volteada and (E.tubo(grupo, "acero", [(.15*math.cos(a), .02 + .05*math.sin(a), .27 - .10*math.sin(a)) for a in [k*math.pi/8 for k in range(9)]], .003, lados=4), agua and E.torno(grupo, "liquido_verde", [(0, .20), (.137, .20)]))


def tarja(E, x, y, z, rot=0, w=.7, f=.52, grupo="tarja"):
    with E.en(x, y, z, rot):
        t = .04; [E.caja(grupo, "yeso", a, b, bisel=.008) for a, b in (((w, f, t), (0, 0, -.30)), ((w, t, .34), (0, -f/2 + t/2, -.15)), ((w, t, .42), (0, f/2 - t/2, -.11)), ((t, f, .34), (-w/2 + t/2, 0, -.15)), ((t, f, .34), (w/2 - t/2, 0, -.15)))]
        E.tubo(grupo, "cromo", [(0, f/2 - .01, .20), (0, f/2 - .10, .22), (0, f/2 - .24, .22), (0, f/2 - .25, .16)], .012, dobla=.06); [E.cilindro(grupo, "cromo", .022, .03, (s*.09, f/2 - .03, .20), (90, 0, 0)) for s in (-1, 1)]; E.cilindro(grupo, "acero", .03, .006, (0, 0, -.278)); E.tubo(grupo, "plastico_blanco", [(0, 0, -.32), (0, 0, -.52), (0, f/2, -.56)], .024, dobla=.06); [E.tubo(grupo, "metal_gris", [(a*(w/2 - .06), b*(f/2 - .06), -.32), (a*(w/2 - .06), b*(f/2 - .06), -z + .005)], .016) for a in (-1, 1) for b in (-1, 1)]


def trapeador(E, x, y, rot=0, inc=9, mat="tela_blanca", escoba=False):
    with E.en(x, y, 0, rot, rx=-inc):
        E.cilindro("trapeadores", "madera_clara", .012, 1.35, (0, 0, .82), bisel=0)
        if escoba: E.extrusion("trapeadores", "plastico_verde", [(-.10, .10), (.10, .10), (.03, .20), (-.03, .20)], .04, bisel=.006); E.extrusion("trapeadores", "corcho", [(-.13, 0), (.13, 0), (.10, .11), (-.10, .11)], .035, bisel=.0)
        else: E.caja("trapeadores", "plastico_azul", (.14, .03, .04), (0, 0, .16)); [E.tubo("trapeadores", mat, [(-.06 + k*.0133, 0, .15), (-.10 + k*.022, .02*math.sin(k*2), .06), (-.12 + k*.027, .05*math.sin(k*1.7), .012)], .009, lados=4, dobla=.04, tapas=False) for k in range(10)]


def estante_metal(E, w=1.8, f=.42, h=2.05, n=5, grupo="estantes"):
    for s in (-1, 1):
        for t in (-1, 1): E.caja(grupo, "metal_gris", (.035, .035, h), (s*(w/2 - .018), t*(f/2 - .018), h/2), bisel=.003)
        E.entre(grupo, "metal_gris", (s*(w/2 - .01), -f/2 + .03, .15), (s*(w/2 - .01), f/2 - .03, h*.5), .003, .02)
    for k in range(n): E.caja(grupo, "metal_gris", (w, f, .03), (0, 0, .10 + k*(h - .14)/(n - 1)), bisel=.004)


def carrito(E, x, y, rot=0):
    """carrito de limpieza amarillo con exprimidor, bolsa y letrero de piso mojado"""
    g = "carrito"
    with E.en(x, y, 0, rot):
        E.bloque_redondo(g, "plastico_amarillo", (1.0, .52, .07), (0, 0, .17), .03, seg=2); [E.torno(g, "goma", [(0, -.018), (.05, -.018), (.055, 0), (.05, .018), (0, .018)], (a*.42, b*.20, .055), (90, 0, 0)) for a in (-1, 1) for b in (-1, 1)]; [E.caja(g, "acero", (.03, .05, .06), (a*.42, b*.20, .11)) for a in (-1, 1) for b in (-1, 1)]
        E.tubo(g, "acero", [(.46, -.22, .20), (.46, -.22, .95), (.46, .22, .95), (.46, .22, .20)], .013, dobla=.08); E.tubo(g, "acero", [(.05, -.22, .20), (.05, -.22, .90), (.05, .22, .90), (.05, .22, .20)], .011, dobla=.06)
        E.hoja(g, "tela_azul", lambda u, v: (.255 + .19*math.cos(u*2*math.pi)*(1 - .12*(1 - v)), .20*math.sin(u*2*math.pi)*(1 - .1*(1 - v)) + .012*math.sin(u*31), .24 + .64*v), 20, 4, .006); E.esfera(g, "plastico_gris", .15, (.255, 0, .74), (1, 1, .45))
        t = [(-.40, -.19), (-.04, -.19), (-.04, .19), (-.40, .19)]; E.bloque_redondo(g, "plastico_amarillo", (.42, .42, .32), (-.24, 0, .37), .05, seg=2); E.caja(g, "oscuro", (.34, .34, .01), (-.24, 0, .527), sin="-z"); E.caja(g, "liquido_verde", (.33, .33, .004), (-.24, 0, .5345)); E.bloque_redondo(g, "plastico_gris", (.20, .36, .16), (-.33, 0, .60), .02, (0, -8, 0), seg=2); E.tubo(g, "acero", [(-.36, -.19, .62), (-.36, -.22, .78), (-.55, -.22, 1.02)], .012, dobla=.05); E.esfera(g, "plastico_rojo", .022, (-.55, -.22, 1.03))
        for s in (-1, 1): E.extrusion(g, "plastico_amarillo", [(-.13, 0), (.13, 0), (.09, .58), (-.09, .58)], .012, (.55 + s*.03, 0, .22), (90, 0, 90), bisel=.003) if s > 0 else None
        E.rotulo(g, lambda: R.letrero("PISO\nMOJADO", 90, 90, "f1c21e", "1c1c1c", "negra"), "mojado", .15, .15, (.588, 0, .60), (90, 0, 90))


def cuarto_limpieza(E, suelto=True):
    """1.9: el cuarto de limpieza del quinto donde se encerró Zet; por la rejilla «se ve todo el taller»."""
    W, F, H = 3.2, 2.6, 2.9
    E.caja("piso", "concreto", (W + .3, F + .3, .1), (0, 0, -.05), sin="-z -x +x -y +y")
    for a, b, rz, L, hu in ((W/2, 0, -90, F, ()), (-W/2, 0, 90, F, ()), (0, F/2, 0, W, [(.6, .62, 2.02, .36)]), (0, -F/2, 180, W, [(W/2 - .62, 1.0, 0, 2.13)])):
        with E.en(a, b, 0, rz): muro(E, -L/2, L/2, H, "pared", hu); kit.chorreo(E, -.3, H - .02, 1.6, 1.3, sem=int(rz) % 3, fuerza=.42)
    with E.en(-W/2 + .62, -F/2 - GRUESO/2, 0, 180):
        kit.marco_puerta(E, .9)
        with E.en(.45, 0, 0, 105): 
            with E.en(-.9): kit.hoja_puerta(E, "metal_gris", .9, ventanilla=False, grupo="puertas"); E.rotulo("puertas", lambda: R.letrero("LIMPIEZA", 150, 46, "e9e6da", "2b2d30", "normal"), "limpieza", .34, .105, (.45, -.0245, 1.62))
    E.caja("techo", "concreto", (W, F, .06), (0, 0, H + .03), sin="+z"); E.caja("techo", "lamina", (.42, F, .30), (-1.05, 0, H - .17), bisel=.01); [E.caja("techo", "lamina", (.46, .03, .34), (-1.05, y, H - .17)) for y in (-.8, 0, .8)]
    with E.en(.35, -.1, H): E.cilindro("lamparas", "negro", .04, .03, (0, 0, -.015)); E.tubo("lamparas", "negro", [(0, 0, 0), (0, 0, -.42)], .004, lados=4); E.cilindro("lamparas", "negro", .02, .05, (0, 0, -.44)); E.esfera("lamparas", "luz", .04, (0, 0, -.50))
    # la rejilla hacia el taller y el ducto
    with E.en(.6, F/2, 2.2):
        [E.caja("rejilla", "aluminio", (.028, .03, .42), (s*.32, -.012, 0)) for s in (-1, 1)]; [E.caja("rejilla", "aluminio", (.668, .03, .028), (0, -.012, s*.20)) for s in (-1, 1)]; [E.caja("rejilla", "aluminio", (.62, .035, .004), (0, .0, -.165 + k*.047), (38, 0, 0), bisel=0) for k in range(8)]; E.caja("rejilla", "luz_apagada", (.62, .01, .36), (0, GRUESO + .01, 0), sin="+y"); [E.cilindro("rejilla", "acero", .007, .006, (a*.32, -.029, b*.18), (90, 0, 0)) for a in (-1, 1) for b in (-1, 1)]
    with E.en(W/2 - .24, .28, 0, -90):
        estante_metal(E, 1.8, .42)
        for k in range(4):
            z = .115 + k*(2.05 - .14)/4
            for j in range(7): (j + k) % 5 == 4 or botella(E, -.78 + j*.255, (-.05, .05)[j % 2], z, j + k*3)
        [E.cilindro("productos", "papel", .055, .10, (-.70 + j*.125, .02 + (j % 2)*.03, 2.065 + .05 - .025), bisel=.004) for j in range(6)]; E.caja("productos", "carton", (.42, .32, .24), (.55, 0, 2.05 + .10), (0, 0, 6)); [E.hoja("productos", ("tela_blanca", "tela_azul", "tela_roja")[k], lambda u, v: ((u - .5)*.26, (v - .5)*.24, .012*math.sin(u*9 + k)), 6, 4, .02, pos=(.15, 0, 2.075 + k*.028)) for k in range(3)]
    carrito(E, -.35, .35, 24)
    [trapeador(E, -W/2 + .16 + k*.17, F/2 - .30, 180 - 6 + k*5, 9, escoba=k % 2 == 1) for k in range(4)]
    cubeta(E, -W/2 + 1.02, F/2 - .30, mat="plastico_azul", agua=True); cubeta(E, -W/2 + .30, .1, mat="plastico_rojo")
    with E.en(W/2 - .55, -F/2 + .31, .84, 180): tarja(E, 0, 0, 0); E.caja("tarja", "azulejo", (.9, .008, .5), (0, .255, .32), sin="+y")
    kit.silla(E, .62, F/2 - .72, 180); cubeta(E, 1.02, F/2 - .30, mat="plastico_gris", volteada=True)
    with E.en(-W/2, -.35, 0, 90):
        E.rotulo("calendario", lambda: R.cartel("NOVIEMBRE", "FERRETERÍA ZAMBURGO", "8f2d25", sem=9), "calendario", .30, .40, (0, -.006, 1.72), (90, 2, 0)); [E.cilindro("objetos", "acero", .006, .05, (x, -.025, 1.62), (90, 0, 0)) for x in (-.45, -.60)]; [E.tubo("objetos", "acero", [(-.45 + .022*math.cos(a), -.04, 1.595 + .022*math.sin(a)) for a in [k*math.pi/5 for k in range(10)]], .002, lados=4, cerrado=True)]; [E.caja("objetos", "cromo", (.014, .003, .055), (-.455 + k*.012, -.042, 1.545), (0, -12 + k*12, 0), bisel=0) for k in range(3)]
        E.hoja("objetos", "tela_azul", lambda u, v: (-.60 + (u - .5)*(.34 - .10*v), -.035 - .05*math.sin(math.pi*u) - .012*math.sin(u*19)*(1 - v), 1.60 - .72*(1 - v)), 12, 5, .01)
    gorra(E, .66, F/2 - .74, .475, 30, "tela_negra"); kit.taza(E, .98, F/2 - .32, .30, "plastico_blanco"); kit.mancha(E, -.5, -.5, (.8, .6), 20, mat="mugre", sem=1); kit.mancha(E, W/2 - .6, -F/2 + .75, (.6, .5), 70, mat="mugre", sem=2); E.caja("objetos", "negro", (.10, .045, .16), (.30, .72, .025), (90, 0, 25), bisel=.006)
    if suelto: E.sombra(-W/2, -F/2, W/2, F/2, px=460)


# ================================================================ baño del tercero
def excusado(E):
    g, m = "cubiculos", "ceramica"; E.torno(g, m, [(0, 0), (.105, 0), (.11, .02), (.085, .10), (.095, .20), (.165, .33), (.185, .385), (.18, .40), (.145, .395), (.12, .32), (.05, .24), (0, .235)], (0, -.06, 0), suave=70)
    with E.en(0, -.06, .405): E.T = E.T @ __import__("numpy").diag([1, 1.22, 1, 1]); E.torno(g, "plastico_blanco", [(.125, 0), (.185, 0), (.19, .010), (.185, .020), (.125, .020)], suave=70)
    E.bloque_redondo(g, m, (.40, .17, .36), (0, .26, .56), .03, seg=2); E.bloque_redondo(g, m, (.42, .19, .035), (0, .26, .755), .015, seg=2); E.caja(g, m, (.20, .22, .30), (0, .16, .22), bisel=.02); E.cilindro(g, "cromo", .014, .05, (-.13, .17, .66), (90, 0, 0)); E.caja(g, "cromo", (.07, .012, .016), (-.105, .142, .66))
    with E.en(0, .155, .425, rx=-12): E.bloque_redondo(g, "plastico_blanco", (.37, .022, .40), (0, 0, .20), .010, seg=2)


def lavabo(E, x):
    g = "lavabos"; E.torno(g, "ceramica", [(0, 0), (.10, 0), (.165, .055), (.200, .125), (.196, .135), (.186, .128), (.150, .062), (.09, .022), (0, .018)], (x, -.30, .872), suave=80); E.cilindro(g, "cromo", .020, .004, (x, -.30, .892))
    E.cilindro(g, "cromo", .024, .02, (x, -.065, .882)); E.tubo(g, "cromo", [(x, -.065, .88), (x, -.065, 1.10), (x, -.20, 1.10), (x, -.215, 1.05)], .012, dobla=.045); E.caja(g, "cromo", (.012, .055, .010), (x + .03, -.075, .92), (0, 0, 30)); E.tubo(g, "cromo", [(x, -.30, .83), (x, -.30, .55), (x, -.02, .52)], .018, dobla=.05)


def bano(E, suelto=True):
    """1.3: el baño del tercero, donde arañaron a Saúl."""
    W, F, H = 6.0, 5.0, 2.9
    E.caja("piso", "azulejo", (W + .3, F + .3, .1), (0, 0, -.05), sin="-z -x +x -y +y", tono=.86)
    for a, b, rz, L, hu in ((W/2, 0, -90, F, ()), (-W/2, 0, 90, F, ()), (0, F/2, 0, W, [(-.4, 2.0, 2.05, .55)]), (0, -F/2, 180, W, [(W/2 - .62, 1.0, 0, 2.13)])):
        with E.en(a, b, 0, rz): muro(E, -L/2, L/2, H, "azulejo", hu, zoclo=False); E.caja("muros", "pared_azul", (L, .004, .10), (0, -.002, 1.55), sin="+y", bisel=0) if not hu else None
    kit.plafon(E, -W/2, W/2, -F/2, F/2, H, (3.0, 2.5), apagadas=((1, 0),)); E.caja("ventanas", "vidrio_esmerilado", (2.0, .01, .55), (-.4, F/2 + .07, 2.325)); [E.caja("ventanas", "aluminio", (.03, .05, .55), (-.4 + s, F/2 + .07, 2.325)) for s in (-.98, -.33, .33, .98)]; [E.caja("ventanas", "aluminio", (2.0, .05, .03), (-.4, F/2 + .07, z)) for z in (2.065, 2.585)]
    with E.en(-W/2 + .62, -F/2 - GRUESO/2, 0, 180):
        kit.marco_puerta(E, .9)
        with E.en(.45, 0, 0, 142): 
            with E.en(-.9): kit.hoja_puerta(E, "madera", .9, ventanilla=False, grupo="puertas"); E.rotulo("puertas", lambda: R.letrero("H", 90, 90, "1f4f8f", "ffffff", "negra"), "h", .20, .20, (.45, -.0245, 1.62))
    # lavabos, espejo estrellado, jabonera, secador y toallas en el muro poniente
    with E.en(-W/2, .55, 0, 90):
        E.caja("lavabos", "cubierta_negra", (2.9, .56, .045), (0, -.29, .85), bisel=.01, sin="+y"); E.caja("lavabos", "cubierta_negra", (2.9, .02, .10), (0, -.01, .92), sin="+y"); [E.caja("lavabos", "pared_azul", (.08, .50, .83), (s*1.38, -.25, .415)) for s in (-1, 1)]; [lavabo(E, x) for x in (-.95, 0, .95)]
        E.caja("lavabos", "espejo", (2.7, .012, 1.0), (0, -.008, 1.58), sin="+y"); [E.caja("lavabos", "aluminio", (.03, .022, 1.04), (s*1.36, -.012, 1.58)) for s in (-1, 1)]; [E.caja("lavabos", "aluminio", (2.75, .022, .03), (0, -.012, 1.58 + s*.51)) for s in (-1, 1)]; E.rotulo("manchas", lambda: R.grieta(4, 200, 200), "grieta4", .9, .9, (.75, -.0155, 1.6), mat="calcas"); E.rotulo("manchas", lambda: R.grieta(4, 200, 200), "grieta4", .7, .7, (.95, -.016, 1.55), (90, 140, 0), mat="calcas")
        kit.mancha(E, -.35, -.0165, (.17, .17), 10, tipo="mano", z=1.42, pared=True, sem=0)
        [(E.bloque_redondo("lavabos", "plastico_blanco", (.10, .09, .17), (x, -.055, 1.17), .02, seg=2), E.caja("lavabos", "plastico_gris", (.05, .02, .025), (x, -.10, 1.10))) for x in (-.48, .48)]
        E.bloque_redondo("lavabos", "metal_blanco", (.27, .16, .24), (1.72, -.08, 1.30), .04, seg=2); E.torno("lavabos", "cromo", [(.03, -.03), (.032, .03)], (1.72, -.11, 1.16)); kit.chorreo(E, 0, .80, 2.6, .7, sem=2)
    # cubículos al oriente: mamparas de lámina con patas, puertas a medio abrir
    for k in range(3):
        y = -1.55 + k*1.18
        with E.en(W/2, y, 0, -90):
            with E.en(0, -.42): E.pieza("excusado", excusado)
            E.torno("cubiculos", "papel", [(.02, -.05), (.055, -.05), (.055, .05), (.02, .05)], (.45, -.70, .72), (0, 90, 0)); E.caja("cubiculos", "acero", (.012, .10, .10), (.52, -.70, .74))
            E.caja("cubiculos", "metal_mampara", (.028, 1.45, 1.75), (.59, -.735, 1.05), bisel=.004); E.cilindro("cubiculos", "acero", .016, .18, (.59, -1.38, .09)); E.caja("cubiculos", "metal_mampara", (.16, .030, 1.75), (.51, -1.46, 1.05), bisel=.004); E.caja("cubiculos", "metal_mampara", (.18, .030, 1.75), (-.50, -1.46, 1.05), bisel=.004)
            with E.en(-.41, -1.46, 0, (-62, -14, 84)[k]): E.caja("cubiculos", "metal_mampara", (.82, .024, 1.62), (.41, 0, 1.06), bisel=.004); E.caja("cubiculos", "acero", (.05, .04, .08), (.76, 0, 1.05)); E.rotulo("cubiculos", lambda: R.letrero("NO SIRVE", 120, 60, "efe9d6", "8f1f1f", "mano"), "nosirve2", .22, .11, (.42, -.0135, 1.45), (90, -5, 0)) if k == 1 else None
    E.caja("cubiculos", "metal_mampara", (.028, 1.45, 1.75), (W/2 - .735, 1.42, 1.05), (0, 0, 90), bisel=.004); E.tubo("cubiculos", "acero", [(W/2 - 1.46, -2.45, 1.95), (W/2 - 1.46, 1.45, 1.95)], .018)
    kit.bote_basura(E, -W/2 + .32, -.62); [E.esfera("basura", "papel", .05, (x, y, .035), (1, .8, .7)) for x, y in ((-2.2, -.7), (-1.8, -.9), (-2.4, -1.1), (.6, 1.4))]
    [kit.hoja_suelta(E, x, y, a) for x, y, a in ((.2, 1.7, 20), (-1.2, 1.2, 100))]; kit.mancha(E, .35, -.5, (.95, .8), 30, sem=0); kit.mancha(E, -.75, -1.35, (1.7, .55), 48, tipo="arrastre", sem=1); kit.mancha(E, 1.0, .2, (.6, .6), 80, tipo="salpicadura", sem=2); kit.mancha(E, -1.7, .8, (1.3, 1.0), 0, mat="mugre", sem=1)
    with E.en(.95, F/2, 0, 0): [E.rotulo("manchas", lambda k=k: R.sangre(k, "arrastre", 300, 120), f"sangre_arrastre{k}", .60, .16, (.15 + .02*k, -.006, 1.30 + k*.055), (90, 14, 0), mat="sangre") for k in range(3)]      # tres rayas de uñas
    if suelto: E.sombra(-W/2, -F/2, W/2, F/2, px=560)
