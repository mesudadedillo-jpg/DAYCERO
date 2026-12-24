"""Exteriores del campus (capítulo 1) con luz de sábado nublado: fachada del edificio, explanada, talleres, gimnasio,
estacionamiento, entrada del estadio y el campus completo. La fachada sur del edificio está en y = 0 y la explanada baja
hacia -Y; la zona baja (talleres y estacionamiento) queda tres metros abajo."""
import math, random
import numpy as np
import kit, rotulos as R, lugares, interiores
from lugares import muro, GRUESO

NUBLADO = dict(cielo=1.0, lamparas=.6, sol=.42, difuso=26, dir=(.45, -.62, .75), pct=80, minimo=.32, gama=.50)


def suelo_calca(E, tipo, x, y, tam, rot=0, z=.012, sem=0):
    if tipo == "hojas": E.rotulo("hojarasca", lambda: R.hojarasca(sem % 3, 256, 256), f"hojarasca{sem % 3}", tam[0], tam[1], (x, y, z), (0, 0, rot), mat="hojarasca")
    else: kit.mancha(E, x, y, (tam[0]/1.3, tam[1]/1.3), rot, mat=tipo, z=z, sem=sem % 3, tipo="llanta" if tipo == "llanta" else None)


# ================================================================ explanada
def fuente(E, x, y):
    """la fuente seca: gris, con sarro, hojas y basura en el fondo"""
    with E.en(x, y):
        g = "fuente"; E.torno(g, "concreto", [(5.0, 0), (5.0, .14), (4.6, .15), (4.55, .30), (4.55, .30)], lados=48); E.torno(g, "concreto", [(4.45, .0), (4.38, .50), (4.52, .53), (4.56, .60), (4.50, .66), (4.02, .66), (3.96, .60), (3.96, .08)], lados=48, suave=50); E.torno(g, "concreto_oscuro", [(3.98, .10), (2.2, .06), (0, .06)][::-1][::-1], lados=48)
        E.torno(g, "concreto", [(.95, .05), (.95, .22), (.62, .30), (.40, .42), (.33, .80), (.40, 1.02), (.60, 1.10), (1.55, 1.32), (1.72, 1.44), (1.70, 1.50), (1.60, 1.49), (.55, 1.28), (.30, 1.30), (.22, 1.50), (.20, 1.90), (.32, 2.02), (.95, 2.16), (1.04, 2.25), (1.02, 2.29), (.94, 2.28), (.30, 2.13), (.14, 2.20), (.10, 2.50), (.17, 2.62), (.15, 2.76), (0, 2.82)], lados=36, suave=48)
        for k in range(12): a = k*math.pi/6; E.cilindro(g, "acero", .022, .16, (3.3*math.cos(a), 3.3*math.sin(a), .16)); E.caja(g, "concreto", (.26, .10, .46), (4.50*math.cos(a), 4.50*math.sin(a), .25), (0, 0, math.degrees(a) + 90), bisel=.02)
        r = random.Random(4); [suelo_calca(E, "hojas", 2.4*math.cos(k*1.3) , 2.4*math.sin(k*1.3), (2.6, 2.2), k*50, .115, k) for k in range(5)]; kit.mancha(E, 1.7, -1.3, (2.2, 1.7), 25, mat="mugre", z=.108, sem=1); kit.mancha(E, -1.9, 1.5, (2.0, 1.6), 80, mat="oxido", z=.106, sem=2)
        [E.torno("basura", m, [(0, 0), (.033, 0), (.033, .115), (.026, .122), (0, .122)], (2.8*math.cos(a), 2.8*math.sin(a), .13), (90, 0, a*70)) for a, m in ((.6, "plastico_rojo"), (2.2, "aluminio"), (4.4, "plastico_azul"))]


def asta(E, x, y):
    """asta sin bandera, con la cuerda suelta golpeando el tubo"""
    with E.en(x, y):
        for k, s in enumerate((3.8, 2.9, 2.0)): E.caja("asta", "concreto", (s, s, .20), (0, 0, .10 + k*.20), bisel=.02, sin="-z")
        E.torno("asta", "acero", [(.24, .60), (.24, .63), (.13, .66), (.11, .95), (.10, 1.0), (.055, 12.4), (.05, 12.5)], lados=14); [E.cilindro("asta", "acero", .016, .05, (.19*math.cos(a), .19*math.sin(a), .645)) for a in (.8, 2.4, 3.9, 5.5)]; E.esfera("asta", "metal_amarillo", .13, (0, 0, 12.6)); E.caja("asta", "acero", (.05, .09, .16), (.12, 0, 1.75), bisel=.008)
        E.tubo("asta", "tela_blanca", [(.115, .0, 1.72), (.34, .06, 4.0), (.30, .10, 7.0), (.16, .03, 10.4), (.07, 0, 12.35)], .008, lados=4, dobla=1.2, tapas=False); E.tubo("asta", "tela_blanca", [(.115, .02, 1.72), (.13, .03, 7), (.07, .02, 12.35)], .008, lados=4, tapas=False); [E.torno("asta", "cromo", [(.0, 0), (.022, 0), (.022, .05), (0, .05)], (.20 + k*.05, .05, 2.6 + k*1.0), lados=6) for k in range(2)]
        E.rotulo("asta", lambda: R.letrero("PLAZA CÍVICA", 180, 46, "7a6032", "f3e6bd", "negra"), "plaza", .90, .23, (0, -1.0015, .47)) if False else None


def kiosco(E, x, y, rot=0):
    """el kiosco de dulces, con el techo de lámina a tres metros (sobre él brincó Josh)"""
    with E.en(x, y, 0, rot):
        g = "kiosco"; E.caja(g, "concreto", (3.8, 3.2, .16), (0, 0, .08), bisel=.015); w, f = 3.0, 2.4
        for a, b, rz, L in ((0, f/2, 180, w), (-w/2, 0, -90, f), (w/2, 0, 90, f)):
            with E.en(a, b, .16, rz): E.caja(g, "lamina", (L, .05, 2.45), (0, 0, 1.225)); [E.caja(g, "metal_rojo", (.07, .07, 2.5), (s*L/2, 0, 1.25), bisel=.006) for s in (-1, 1)]; E.caja(g, "metal_rojo", (L, .06, .10), (0, 0, .9), bisel=.006)
        E.caja(g, "metal_amarillo", (w, .06, 1.0), (0, -f/2, .66), bisel=.008); E.caja(g, "metal_rojo", (w + .02, .07, .10), (0, -f/2, .22), bisel=.006); E.caja(g, "madera_clara", (w + .16, .62, .045), (0, -f/2 - .02, 1.185), bisel=.012); E.caja(g, "metal_rojo", (w + .1, .10, .46), (0, -f/2, 2.40), bisel=.01); kit.letrero_texto(E, 0, -f/2 - .052, 2.40, "DULCES · REFRESCOS", ancho=2.5, alto=.34, fondo="b3261e", letra="f8e7b0", tipo="negra")
        for k in range(8):               # vitroleros
            m = ("plastico_rojo", "plastico_amarillo", "plastico_naranja", "plastico_verde")[k % 4]; X = -1.25 + k*.33; E.torno(g, "vidrio", [(0, 0), (.09, 0), (.115, .04), (.115, .17), (.08, .21), (.08, .235)], (X, -f/2 - .12, 1.21), suave=70); E.torno(g, m, [(0, .008), (.085, .008), (.106, .04), (.106, .10 + .02*(k % 3)), (.05, .13 + .02*(k % 3)), (0, .14 + .02*(k % 3))], (X, -f/2 - .12, 1.21), suave=70); E.cilindro(g, "metal_rojo", .085, .025, (X, -f/2 - .12, 1.455))
        E.cilindro(g, "lamina_oxido", .13, w - .1, (0, -f/2 + .10, 2.32), (0, 90, 0)); E.caja(g, "lamina_oxido", (w - .14, .03, .62), (0, -f/2 + .06, 1.98)); E.caja(g, "metal_negro", (w - .14, .05, .05), (0, -f/2 + .06, 1.66), bisel=.006)
        for k in range(4): E.caja(g, "metal_gris", (w - .2, .30, .025), (0, f/2 - .22, .75 + k*.42)); [E.caja(g, ("plastico_rojo", "plastico_amarillo", "plastico_azul", "carton")[(j + k) % 4], (.22, .18, .18 + .05*(j % 3)), (-1.2 + j*.30, f/2 - .24, .86 + k*.42), bisel=.008) for j in range(9) if (j*k) % 5 != 3]
        E.bloque_redondo(g, "plastico_rojo", (.62, .60, .95), (1.0, .2, .64), .03, seg=2)
        for s in (-1, 1): [E.tubo(g, "metal_negro", [(s*1.85, t*1.55, .16), (s*1.85, t*1.55, 2.92)], .035) for t in (-1, 1)]
        with E.en(0, 0, 3.02, rx=-4): lamina_acanalada(E, "techo_kiosco", "lamina", 4.3, 3.9); [E.caja("techo_kiosco", "metal_negro", (4.2, .06, .08), (0, t*1.5, -.07)) for t in (-1, 0, 1)]
        [E.torno(g, "plastico_azul", [(0, 0), (.13, 0), (.15, .30), (.155, .32), (.14, .32), (.12, .02)], (-1.6 + k*.36, -f/2 - .9 - .1*k, 0)) for k in range(2)]


def lamina_acanalada(E, g, m, w, f, paso=.30, alto=.035):
    """techo de lámina con canales a lo largo de Y"""
    n = int(w/paso); p = w/n
    for k in range(n): x = -w/2 + k*p; E.caja(g, m, (p*.72, f, .012), (x + p*.36, 0, 0), bisel=0, sin="-x +x -y +y"); E.caja(g, m, (p*.30, f, alto), (x + p*.86, 0, alto/2 - .006), bisel=min(.012, alto*.3))


def jardinera(E, x, y, w, f, arboles=(), sem=0, h=.45):
    with E.en(x, y):
        g = "jardinera"; t = .32; r = random.Random(sem)
        for a, b, L, rz in ((0, -f/2 + t/2, w, 0), (0, f/2 - t/2, w, 0), (-w/2 + t/2, 0, f - 2*t, 90), (w/2 - t/2, 0, f - 2*t, 90)):
            with E.en(a, b, 0, rz): E.caja(g, "concreto", (L, t, h - .06), (0, 0, (h - .06)/2), sin="-z +z"); E.caja(g, "concreto", (L + (.08 if rz == 0 else 0), t + .08, .07), (0, 0, h - .03), bisel=.012)
        E.caja("terreno", "pasto", (w - 2*t, f - 2*t, .04), (0, 0, h - .09), sin="-z -x +x -y +y")
        for k, (ax, ay, al) in enumerate(arboles): kit.arbol(E, ax, ay, al, sem=sem + k, z=h - .08); suelo_calca(E, "hojas", ax + .4, ay - .3, (3.6, 3.2), k*70, h - .055, sem + k)
        for k in range(int((w + f)/2.2)):
            s = r.choice((-1, 1)); lado = r.random() < w/(w + f); kit.arbusto(E, r.uniform(-w/2 + .8, w/2 - .8) if lado else s*(w/2 - .85), s*(f/2 - .85) if lado else r.uniform(-f/2 + .8, f/2 - .8), h - .08, sem=k)


def reja(E, x0, y0, x1, y1, alto=2.4, z=0, paso=2.6, malla=True, doblada=None):
    L = math.hypot(x1 - x0, y1 - y0); n = max(1, round(L/paso)); a = math.degrees(math.atan2(y1 - y0, x1 - x0))
    with E.en(x0, y0, z, a):
        for k in range(n + 1):
            with E.en(L*k/n): E.pieza(f"poste_reja{alto}", lambda e: (e.tubo("reja", "metal_gris", [(0, 0, 0), (0, 0, alto), (0, -.22, alto + .30)], .032, dobla=.10), e.caja("reja", "concreto", (.22, .22, .06), (0, 0, .03), bisel=.01)))
        for q in (.10, alto - .02): E.tubo("reja", "metal_gris", [(0, 0, q), (L, 0, q)], .021, tapas=False)
        for q in range(3): E.tubo("reja", "oxido", [(0, -.06 - q*.07, alto + .07 + q*.10), (L, -.06 - q*.07, alto + .07 + q*.10)], .004, lados=3, tapas=False)
        m = max(1, round(L/6)); V = []
        for k in range(m): u0, u1 = L*k/m, L*(k + 1)/m; E.plano("reja", "malla", u1 - u0, alto - .12, ((u0 + u1)/2, 0, alto/2 + .04), uv=(0, 0, round(u1 - u0), round(alto)))


def explanada(E, largo=72.0, ancho=64.0, solo=True):
    """Al sur del edificio: andadores, jardineras, la fuente seca, el asta a sesenta metros, el kiosco, bancas, postes con
    cámaras y el carro rojo subido al pasto con las puertas abiertas y la alarma sonando."""
    E.caja("terreno", "concreto", (ancho, largo, .12), (0, -largo/2, -.06), sin="-z"); E.caja("terreno", "adoquin", (12.0, largo - .4, .03), (0, -largo/2, .0), sin="-z")
    for x0, x1 in ((-ancho/2 + .2, -6.0), (6.0, ancho/2 - .2)): E.caja("terreno", "adoquin", (x1 - x0, 6.0, .03), ((x0 + x1)/2, -30.0, .0), sin="-z")
    for s in (-1, 1): [E.caja("terreno", "concreto", (.22, L, .07), (s*6.1, y, .02), sin="-z") for y, L in ((-13.5, 27), (-52.5, 39))]
    for s in (-1, 1): jardinera(E, s*19.0, -14.0, 21.0, 19.0, [(-5, 4, 6.4), (5.5, -4.5, 5.6), (1, 1, 7.0)], 10 + s); jardinera(E, s*19.0, -50.5, 21.0, 28.0, [(-5.5, -8, 6.6), (6, 7.5, 6.0), (3.5, -6, 7.2), (5 if s > 0 else 7, 1, 5.4)], 20 + s)
    for s in (-1, 1):
        for k in range(5): y = -7.0 - k*12.0; abs(y + 30) > 4 and kit.banca(E, s*7.4, y, 90*s); 
        for y in (-22.5, -41.5): kit.bote_basura(E, s*7.3, y, 0, tirado=(s > 0 and y < -40))
    fuente(E, 0, -22.0); asta(E, 0, -60.0); kiosco(E, 13.5, -30.0)
    with E.en(-15.5, -42.0): kit.auto(E, 0, 0, 35, "metal_rojo", True, .43, -4)
    for q in (-.75, .75): suelo_calca(E, "llanta", -9.6 + q*.6, -46.4 - q, (.55, 7.5), -52, .020, 0)
    [kit.poste_luz(E, x, y, 7.0, camara=True, rot=0 if x < 0 else 180) for x, y in ((-7.4, -3.5), (7.4, -3.5), (-7.4, -34.6), (7.4, -34.6), (-7.4, -66), (7.4, -66))]
    r = random.Random(7); [kit.hoja_suelta(E, r.uniform(-24, 24), r.uniform(-32, -28) if k % 2 else r.uniform(-2, -1), r.uniform(0, 360), z=.02) for k in range(14)]; [kit.hoja_suelta(E, r.uniform(-5.5, 5.5), r.uniform(-68, -3), r.uniform(0, 360), z=.02) for _ in range(26)]
    [kit.mochila(E, x, y, .016, a, m, tirada=t) for x, y, a, m, t in ((-3.2, -13, 30, "tela_azul", True), (2.7, -38.5, 110, "tela_negra", True), (4.4, -52, 200, "tela_roja", False), (-2.4, -47, 70, "tela_verde", True), (8.8, -27.4, 10, "tela_gris", True))]; [lugares.zapato(E, x, y, a, z=.016) for x, y, a in ((1.4, -33.2, 50), (-4.1, -36, 160))]
    kit.mancha(E, 2.0, -35.5, (1.8, 1.4), 20, z=.021, sem=0); kit.mancha(E, 3.6, -36.8, (2.6, .9), -40, tipo="arrastre", z=.021, sem=1); [suelo_calca(E, "mugre", x, y, (4.5, 3.6), a, .0195, k) for k, (x, y, a) in enumerate(((-2, -8, 10), (3, -44, 60), (-3, -56, 130), (18, -31, 0), (-20, -29, 40)))]; [suelo_calca(E, "hojas", x, y, (3.4, 3), a, .021, k) for k, (x, y, a) in enumerate(((-5, -17, 0), (5, -28, 40), (-4.6, -39, 90), (5, -60, 140), (22, -28.5, 30), (-24, -31, 10)))]
    # reja y escalinata hacia la avenida
    for s in (-1, 1): reja(E, *((-ancho/2 + .1, -largo + .3, -6.4, -largo + .3) if s < 0 else (6.4, -largo + .3, ancho/2 - .1, -largo + .3)), alto=2.3); E.caja("borde", "concreto", (.7, .7, 3.0), (s*6.4, -largo + .3, 1.5), bisel=.02, sin="-z"); E.caja("borde", "concreto", (.86, .86, .12), (s*6.4, -largo + .3, 3.05), bisel=.02)
    E.tubo("borde", "metal_negro", [(-6.2, -largo + .3, 3.4), (-6.2, -largo + .3, 3.9), (6.2, -largo + .3, 3.9), (6.2, -largo + .3, 3.4)], .05); E.caja("borde", "metal_azul", (9.6, .10, .86), (0, -largo + .3, 3.95), bisel=.02); [kit.letrero_texto(E, 0, -largo + .3 + (.052 if a else -.052), 3.95, "UNIVERSIDAD NEW AGE STORM", rot=a, ancho=9.2, alto=.62, fondo="1c3f73", tipo="negra") for a in (0, 180)]
    for k in range(6): E.caja("borde", "concreto", (12.0, .42, .17), (0, -largo - .20 - k*.40, -.17*k - .10), bisel=.012, sin="-z")
    E.caja("borde", "concreto", (ancho, .25, 1.2), (0, -largo - .125, -.62), sin="+z -z +y") if solo else None
    if solo: E.sombra(-ancho/2, -largo, ancho/2, 0, z=.0, px=1024, dz=.0185)


# ================================================================ fachada del edificio académico
PISO = 4.0; X0, X1 = -33.0, 33.0; FY = 23.6


def _ventana_mod(E, w, k, h=1.80):
    """módulo de cancelería visto desde afuera (en y = 0, mira a -Y): vidrio oscuro, persianas y hojas abiertas 20 cm"""
    g = "ventanas"; [E.caja(g, "aluminio", (.05, .09, h), (s*(w/2 - .025), 0, h/2), sin="+y -z +z") for s in (-1, 1)]; [E.caja(g, "aluminio", (w, .09, .05), (0, 0, z), sin="+y -x +x") for z in (.025, h*.62, h - .025)]
    E.caja(g, "vidrio_oscuro", (w - .08, .01, h - .06), (0, .03, h/2), sin="+y -x +x -z +z")
    if k == 1: E.caja(g, "persiana", (w - .10, .006, h*.62), (0, .0, h*.68), sin="+y"); [E.caja(g, "negro", (w - .10, .004, .006), (0, -.004, h*.38 + j*.09), sin="+y -x +x") for j in range(1, 12)]
    if k == 2:
        with E.en(0, -.02, h*.61, rx=-14): [E.caja(g, "aluminio", t, p) for t, p in (((.04, .035, h*.56), (-w/2 + .06, 0, -h*.28)), ((.04, .035, h*.56), (w/2 - .06, 0, -h*.28)), ((w - .1, .035, .04), (0, 0, -h*.56)))]; E.caja(g, "vidrio_oscuro", (w - .16, .008, h*.54), (0, 0, -h*.28))
    if k == 3: E.caja(g, "persiana", (w - .10, .006, h*.26), (0, 0, h*.86), sin="+y")
    if k == 4: E.caja(g, "luz_apagada", (w - .3, .004, .10), (0, .02, h*.90), sin="+y"); E.extrusion(g, "oscuro", [(-.30, .30), (-.05, .18), (.22, .34), (.34, .75), (.10, .98), (-.20, .86)], .006, (0, .018, 0), (90, 0, 0), bisel=0)


def fachada_edificio(E, detalle=True):
    """La piel de afuera: muros amarillo hueso, pilares negros, ventanas corridas por salón, vestíbulo de vidrio, torre de
    ladrillo de la escalera de emergencia y azotea con impermeabilizante, tinacos, equipos y ductos."""
    H = 5*PISO; r = random.Random(3); bays = [X0, -19.0, -5.0, 5.0, 19.0, X1]
    for y, rz, sg in ((0, 0, -1), (FY, 180, 1)):
        with E.en(0, y, 0, rz):
            for p in range(5):
                z = p*PISO; pb = p == 0 and rz == 0
                for a, b in (((X0, -5.0), (5.0, X1)) if pb else ((X0, X1),)): E.caja("fachada", "fachada", (b - a, .20, 1.0), ((a + b)/2, .10, z + .5), sin="+y -z"); E.caja("fachada", "fachada", (b - a, .20, PISO - 2.8), ((a + b)/2, .10, z + 2.8 + (PISO - 2.8)/2), sin="+y"); E.caja("fachada", "concreto", (b - a, .34, .07), ((a + b)/2, .03, z + 1.0), sin="+y")
                E.caja("fachada", "metal_negro" if False else "concreto", (X1 - X0, .10, .16), (0, -.04, z + PISO - .08), sin="+y") if p < 4 else None
                for a, b in zip(bays, bays[1:]):
                    if pb and a == -5.0: continue
                    n = round((b - a - .9)/1.87); w = (b - a - .9)/n
                    for i in range(n):
                        q = r.random(); k = 1 if q < .20 else 2 if q < .30 else 3 if q < .42 else 4 if q < .46 else 0
                        with E.en(a + .45 + w*(i + .5), .10, z + 1.0): E.pieza(f"mod{round(w*100)}_{k}", lambda e, k=k, w=w: _ventana_mod(e, w, k), r.uniform(.82, 1))
            for x in bays: E.caja("fachada", "metal_negro", (.75, .62, H + .5), (x, .02, (H + .5)/2), bisel=.03, sin="-z")
            for a, b in zip(bays, bays[1:]): m = (a + b)/2; (b - a > 11) and E.caja("fachada", "fachada", (.34, .30, H), (m, .02, H/2), sin="-z +z +y")
            E.caja("fachada", "concreto_oscuro", (X1 - X0, .06, .42), (0, -.02, .21), sin="+y -z") if rz else [E.caja("fachada", "concreto_oscuro", (28, .06, .42), (s*19, -.02, .21), sin="+y -z") for s in (-1, 1)]
            [kit.chorreo(E, X0 + 2.5 + k*3.9 + r.uniform(-1, 1), (1 + k % 4)*PISO + .97, 2.4, 1.9, y=-.004, sem=k % 3, fuerza=.34) for k in range(17)]
    for s in (-1, 1):
        with E.en(s*33.0, FY/2, 0, 90*s): E.caja("fachada", "fachada", (FY, .2, H), (0, .10, H/2), sin="+y -z"); [E.caja("fachada", "concreto", (FY, .10, .16), (0, -.04, k*PISO - .08), sin="+y") for k in range(1, 5)]; [kit.chorreo(E, -8 + k*5.2, H - .3, 4.0, 5.5, y=-.004, sem=k % 3, fuerza=.40) for k in range(4)]; E.caja("fachada", "concreto_oscuro", (FY, .06, .42), (0, -.02, .21), sin="+y -z")
        with E.en(s*33.0, FY/2, 0, 90*s):
            if s < 0:
                for p in range(5):
                    with E.en(0, -.02, p*PISO + 1.0): E.caja("ventanas", "metal_negro", (3.4, .05, 1.95), (0, .02, .90)); [E.pieza("mod160_0", lambda e: _ventana_mod(e, 1.6, 0)) if False else _ventana_mod(E, 1.6, k*3) for k in ()]
                    for k in (-1, 1):
                        with E.en(k*.82, -.06, p*PISO + 1.0): E.pieza(f"mod160_{0 if (p + k) % 3 else 3}", lambda e, q=0 if (p + k) % 3 else 3: _ventana_mod(e, 1.6, q))
    # torre de la escalera de emergencia (oriente)
    TX, TY0, TY1, TH = 39.2, 8.0, 15.6, H + 2.6
    for a, b, rz, L in ((36.1, TY0, 0, 6.2), (36.1, TY1, 180, 6.2), (TX, (TY0 + TY1)/2, 90, TY1 - TY0)):
        with E.en(a, b, 0, rz):
            E.caja("fachada", "ladrillo", (L, .2, TH), (0, .10, TH/2), sin="+y -z"); E.caja("fachada", "concreto_oscuro", (L + .1, .06, .42), (0, -.02, .21), sin="+y -z"); [E.caja("fachada", "concreto", (L + .06, .08, .22), (0, -.03, k*PISO - .1), sin="+y") for k in range(1, 6)]
            if rz == 90:
                for p in range(5): E.caja("ventanas", "metal_negro", (1.5, .04, 1.5), (1.4, -.005, p*PISO + 2.5), bisel=.01); E.caja("ventanas", "vidrio_oscuro", (1.34, .02, 1.34), (1.4, -.02, p*PISO + 2.5)); E.caja("ventanas", "metal_negro", (.04, .03, 1.34), (1.4, -.03, p*PISO + 2.5)); E.caja("fachada", "concreto", (1.7, .16, .07), (1.4, -.06, p*PISO + 1.72))
                kit.letrero_texto(E, 0, -.0, 5.2 + PISO*3 - .9, "UNAS", ancho=3.4, alto=1.15, fondo="1c3f73", tipo="negra", marco="metal_negro") if False else None
            if rz == 0:
                kit.marco_puerta(E, 1.2, 2.2); E.caja("puertas", "metal_rojo", (1.18, .05, 2.18), (0, -.0, 1.09), bisel=.004); E.caja("puertas", "acero", (.9, .06, .06), (0, -.05, 1.0), bisel=.01); kit.letrero_texto(E, 0, -.0, 2.62, "SALIDA DE EMERGENCIA", ancho=1.9, alto=.28, fondo="0d7a3b", tipo="negra")
    E.caja("techo_losa", "azotea", (6.4, 7.8, .2), (36.1, 11.8, TH - .4), sin="-z"); [E.caja("techo_pretil", "concreto", t, p, bisel=.02) for t, p in (((6.6, .28, .12), (36.1, TY0 + .06, TH + .05)), ((6.6, .28, .12), (36.1, TY1 - .06, TH + .05)), ((.28, 7.9, .12), (TX - .06, 11.8, TH + .05)), ((.28, 7.9, .12), (33.0, 11.8, TH + .05)))]; E.caja("fachada", "ladrillo", (.2, 7.4, 2.7), (33.05, 11.8, H + 1.25), sin="+x")
    # entrada: vestíbulo de vidrio, marquesina y escalón
    with E.en(0, .05):
        interiores.fachada_vidrio(E, -4.6, -1.35, 3.0, 1.1); interiores.fachada_vidrio(E, 1.35, 4.6, 3.0, 1.1); E.caja("fachada", "vidrio_oscuro", (9.4, .02, 3.9), (0, .55, 1.95), sin="+y"); E.caja("fachada", "fachada", (9.4, .3, 1.0), (0, .15, 3.5), sin="+y"); [E.caja("fachada", "metal_negro", (2.7, .13, .09), (0, 0, z), bisel=.006) for z in (2.42, 2.98)]
        with E.en(-1.30): interiores.puerta_vidrio(E, rota=True)
        with E.en(1.30, 0, 0, 62 + 180 - 124 + 90): interiores.puerta_vidrio(E)
    E.caja("fachada", "concreto", (10.6, 3.2, .26), (0, -1.55, 3.42), bisel=.02); E.caja("fachada", "metal_negro", (10.7, .10, .40), (0, -3.18, 3.44), bisel=.01); [E.caja("fachada", "metal_negro", (.28, .28, 3.3), (s*4.8, -2.75, 1.65), bisel=.02) for s in (-1, 1)]; kit.letrero_texto(E, 0, -3.235, 3.44, "EDIFICIO ACADÉMICO", ancho=5.2, alto=.34, fondo="26282b", letra="f0e6c4", tipo="negra", marco="metal_negro"); [E.caja("terreno", "concreto", (11.0 - k*.6, 3.6 - k*.45, .15), (0, -1.75 + k*.1, .075 + k*.15 - .15), sin="-z") for k in range(2)]
    kit.letrero_texto(E, -26.0, -.32, H - 1.15 + 1.0, "UNIVERSIDAD NEW AGE STORM", ancho=11.4, alto=.92, fondo="efe7cf", letra="1c3f73", tipo="negra", marco="metal_negro")
    interiores.vidrios(E, -1.6, .8, -2.2, .3, 26)
    azotea(E, H)


def azotea(E, H):
    E.caja("techo_losa", "azotea", (66.2, 23.6, .2), (0, FY/2, H + .0), sin="-z")
    for a, b, L, rz in ((0, .06, 66.4, 0), (0, FY - .06, 66.4, 180), (-33.0 + .06, FY/2, 23.4, 90), (33.0 - .06, FY/2, 23.4, -90)):
        with E.en(a, b, H, rz): E.caja("techo_pretil", "fachada", (L, .22, 1.0), (0, 0, .5), sin="-z +z"); E.caja("techo_pretil", "concreto", (L + .1, .34, .10), (0, 0, 1.05), bisel=.02)
    for k, (x, y) in enumerate(((-20, 19), (-17.4, 19), (22, 18.6))):
        E.caja("techo_tinacos", "block_rojo", (2.0, 2.0, .9), (x, y, H + .55), sin="-z"); E.torno("techo_tinacos", "negro", [(0, 0), (.80, 0), (.82, .05)] + [(.82 + (.02 if j % 2 else -.01), .12 + j*.13) for j in range(10)] + [(.80, 1.42), (.55, 1.62), (.30, 1.68), (.30, 1.78), (0, 1.80)], (x, y, H + 1.0), suave=50); E.tubo("techo_tinacos", "acero", [(x + .84, y, H + 1.12), (x + 1.15, y, H + 1.12), (x + 1.15, y, H + .16), (x + 1.15, 13.4, H + .16)], .03, dobla=.08)
    def equipo(e): e.bloque_redondo("techo_equipos", "metal_blanco", (1.7, 1.05, 1.0), (0, 0, .68), .04, seg=2); [e.caja("techo_equipos", "metal_negro", (1.72, .02, .03), (0, -.525, .35 + j*.10)) for j in range(7)]; e.torno("techo_equipos", "metal_negro", [(.40, 0), (.42, .06), (.36, .07), (.35, .01), (0, .01)][::-1][::-1], (0, 0, 1.18), suave=40); [e.caja("techo_equipos", "metal_negro", (.30, .10, .004), (.18*math.cos(a), .18*math.sin(a), 1.20), (0, 14, math.degrees(a))) for a in (0, 1.57, 3.14, 4.71)]; [e.caja("techo_equipos", "concreto", (.2, 1.2, .18), (s*.65, 0, .09)) for s in (-1, 1)]
    for k in range(6):
        x = -28 + k*10 + (3.2 if k == 3 else 0)
        with E.en(x, 5.6, H + .1): E.pieza("equipo_aire", equipo)
        E.caja("techo_ductos", "lamina", (.62, 5.4, .55), (x, 9.0, H + .62)); [E.caja("techo_ductos", "metal_gris", (.70, .05, .63), (x, 6.6 + j*1.6, H + .62)) for j in range(4)]; [E.caja("techo_ductos", "metal_negro", (.8, .06, .35), (x, y, H + .25)) for y in (7.4, 10.4)]
    E.caja("techo_ductos", "lamina", (58.0, .75, .68), (-1, 12.1, H + .68)); [E.caja("techo_ductos", "metal_gris", (.05, .84, .77), (-29.5 + j*2.9, 12.1, H + .68)) for j in range(21)]; [E.caja("techo_ductos", "metal_negro", (.06, .9, .3), (-28 + j*5.8, 12.1, H + .24)) for j in range(11)]
    with E.en(0, 18.4, H + .1): E.caja("techo_acceso", "fachada", (3.4, 3.2, 2.6), (0, 0, 1.3), sin="-z"); E.caja("techo_acceso", "concreto", (3.8, 3.6, .16), (0, 0, 2.66), bisel=.02); E.caja("techo_acceso", "metal_gris", (1.0, .06, 2.1), (0, -1.62, 1.05), bisel=.01); E.tubo("techo_acceso", "acero", [(1.2, 1.2, 2.7), (1.2, 1.2, 7.4)], .04); [E.caja("techo_acceso", "acero", (.02, 1.1 - j*.12, .02), (1.2, 1.2, 6.0 + j*.24)) for j in range(6)]; [E.tubo("techo_acceso", "acero", [(1.2, 1.2, 6.4), (a, b, 2.7)], .008, lados=4) for a, b in ((-1.6, 1.4), (1.6, -1.5))]
    r = random.Random(2); [kit.mancha(E, r.uniform(-30, 30), r.uniform(2, 22), (4.5, 3.2), r.uniform(0, 180), mat="mugre", z=H + .108, sem=k % 3) for k in range(9)]


def edificio(E):
    fachada_edificio(E); E.caja("terreno", "concreto", (84, 38, .1), (2.6, 10.6, -.05), sin="-z"); E.caja("terreno", "adoquin", (12, 5.0, .03), (0, -5.9, 0), sin="-z")
    for s in (-1, 1): E.caja("terreno", "pasto", (27, 3.2, .05), (s*20, -5.0, .02), sin="-z"); [E.caja("terreno", "concreto", t, p, sin="-z") for t, p in (((27.3, .16, .16), (s*20, -6.65, .08)), ((27.3, .16, .16), (s*20, -3.35, .08)))]; [kit.arbusto(E, s*20 - 12 + k*2.0, -5.0 + .5*(k % 3 - 1), .02, sem=k) for k in range(13)]; [kit.arbol(E, s*20 + q, -5.0, 5.2, sem=k + (s > 0), z=0) for k, q in enumerate((-8, 6))]
    kit.banca(E, -7.5, -4.0, 180); kit.banca(E, 7.5, -4.0, 180); [kit.poste_luz(E, x, -7.6, 7.0, camara=True, rot=90) for x in (-30, 30)]; [suelo_calca(E, "hojas", x, y, (3.4, 3), a, .02, k) for k, (x, y, a) in enumerate(((-10, -1.7, 0), (16, -1.8, 40), (28, -2, 90), (-26, -1.7, 140)))]
    E.sombra(-39.4, -8.4, 44.6, 29.6, px=1024, dz=.018)


# ================================================================ quinto piso
def quinto_piso(E):
    """El piso de Josh: ocho salones (501-508), pasillo de casilleros, elevador, sala de maestros, el cuarto de limpieza de
    Zet, la boca de la escalera principal y la de emergencia. Sur en y = 0, pasillo y 10 .. 13.6."""
    with E.burdo():
        xs = [-26.0, -12.0, 12.0, 26.0]; H = 3.0
        for i, cx in enumerate(xs + xs):
            sur = i < 4; num = f"50{i + 1}"
            with E.en(cx, 4.93 if sur else 18.67, 0, 180 if sur else 0): lugares.salon(E, num, "503" if num == "503" else "vacio", sem=50 + i, sombra=0, simple=True)
        ps = [x for cx in xs for x in (cx - 5.6, cx + 5.6)]
        with E.en(0, 11.8):
            an = 3.4; E.caja("piso", "loseta", (72.0, an + .3, .12), (3.0, 0, -.06), sin="-z -x +x -y +y"); kit.plafon(E, -33, 33, -an/2, an/2, H, (4.0, an), apagadas=[(i, 0) for i in (2, 5, 9, 13)])
            for sg in (-1, 1):
                with E.en(0, sg*an/2, 0, 0 if sg > 0 else 180):
                    for a, b, hu in ((-33, -5, [(p, 1.1, 0, 2.13) for p in sorted(sg*q for q in ps) if p < 0]), (5, 33, [(p, 1.1, 0, 2.13) for p in sorted(sg*q for q in ps) if p > 0])):
                        muro(E, a, b, H, "pared", hu, tapa=False); pt = sorted(q[0] for q in hu)
                        for u, v in ((pt[0] + 1, pt[1] - 1), (pt[2] + 1, pt[3] - 1)): n = int((v - u)/.38); kit.casillero(E, u + ((v - u) - n*.38)/2, -.235, 0, n=n, abierto=[j for j in range(n) if E.r.random() < .12], sem=E.r.randrange(99))
                        for k, p in enumerate(pt): nn = [q for q in range(8) if abs((xs + xs)[q] - sg*p) < 7 and (q < 4) == (sg < 0)]; k % 2 == 0 and nn and kit.placa(E, p + .78, 1.72, f"50{nn[0] + 1}", y=-.001)
                    muro(E, -5, 5, H, "pared", [(0, 4.0, 0, 2.5)] if sg > 0 else [(-3.4, .001, 0, .001)][1:] + [(3.75, 1.5, 0, 2.33), (-3.4, 1.0, 0, 2.13), (0, 1.1, 0, 2.13)], tapa=False)
                    if sg < 0:
                        with E.en(3.75): interiores.elevador(E, True)
                        kit.puerta_salon(E, 0, GRUESO/2, 0); kit.maquina_cafe(E, 1.8, -.38, 0)
                    else: kit.tablero_avisos(E, -3.6, 0, 1.55, ancho=1.4, feria=True); kit.extintor(E, 3.2, 0); kit.letrero_salida(E, 0, 0, 2.75)
            with E.en(-33, 0, 0, 90): muro(E, -an/2, an/2, H, "pared", [(0, an - .6, .95, 1.75)]); kit.ventanal(E, -an/2 + .3, an/2 - .3, GRUESO/2, abiertas=(1,))
            with E.en(33, 0, 0, -90): muro(E, -an/2, an/2, H, "pared", [(0, 1.4, 0, 2.2)], dos=True); kit.marco_puerta(E, 1.3, 2.17); kit.letrero_salida(E, 0, 0, 2.6)
            with E.en(33.05, .65, 0, -20): kit.hoja_puerta(E, "metal_rojo", 1.28, 2.15, barra=True, grupo="puertas")
            lugares.barricada_504 and None
            r = random.Random(8); [kit.hoja_suelta(E, r.uniform(-32, 32), r.uniform(-1.1, 1.1), r.uniform(0, 360)) for _ in range(40)]; kit.mancha(E, -31.0, .1, (1.3, 1.0), 30, sem=0); kit.mancha(E, -28.4, -.2, (2.0, .6), 4, tipo="arrastre", sem=1); kit.mancha(E, 9.5, -.3, (.9, .9), 70, tipo="salpicadura", sem=2); lugares.gorra(E, -21.0, .3, 0, 200); lugares.zapato(E, -1.4, -.5, 30); [kit.mochila(E, x, y, 0, a, m, tirada=True) for x, y, a, m in ((7.6, .9, 40, "tela_azul"), (-13.8, .7, 150, "tela_gris"))]
        with E.en(26 + 5.6 - .1, 10.9, 0, 0): lugares.barricada_504(E, 0, 0, 176)
        # bloque central sur: sala de maestros, elevador y cuarto de limpieza
        E.caja("piso", "loseta", (10, 10.1, .12), (0, 5.05, -.06), sin="-z -x +x -y +y")
        with E.en(0, 0, 0, 180): muro(E, -5, 5, H, "pared", [(0, 9.4, .95, 1.75)]); kit.ventanal(E, -4.7, 4.7, GRUESO/2, persianas=.4)
        for s in (-1, 1):
            with E.en(s*4.9, 5, 0, -90*s): muro(E, -5, 5, H, "pared", tapa=False)
        with E.en(0, 7.3, 0, 0): muro(E, -4.9, 4.9, H, "pared", [(-.4, 1.1, 0, 2.13)], dos=True)
        for x in (-2.4, 1.7):
            with E.en(x, 8.7, 0, 90): muro(E, -1.35, 1.35, H, "pared", dos=True)
        with E.en(0, 3.4): lugares.mesa(E, 3.8, 1.3, .75, "madera"); [kit.silla(E, -1.3 + k*.87, s*1.05, 180 if s < 0 else 0, tirada=(k, s) == (2, 1)) for k in range(4) for s in (-1, 1)]; [kit.taza(E, x, y, .75) for x, y in ((-.9, .3), (.6, -.35), (1.4, .2))]
        kit.librero(E, -4.70, 2.4, 90, sem=3); kit.librero(E, -4.70, 3.35, 90, sem=4); kit.archivero(E, 4.6, 6.4, -90); kit.archivero(E, 4.6, 5.9, -90); kit.plafon(E, -4.9, 4.9, 0, 7.3, H, (3.2, 3.6))
        with E.en(3.3, 8.75, 0, 0):
            lugares.estante_metal(E, 1.6, .4) if False else None
            with E.en(1.35, .1, 0, -90): lugares.estante_metal(E, 1.8, .40); [lugares.botella(E, -.7 + j*.28, 0, .115 + k*.477, j + 2*k) for k in range(4) for j in range(6)]
            lugares.carrito(E, -.1, -.4, 20); [lugares.trapeador(E, -1.1 + k*.17, 1.0, 180, 9, escoba=k % 2 == 1) for k in range(3)]; kit.silla(E, .4, .7, 160); lugares.cubeta(E, -.6, .8)
        # escaleras: la principal (norte) y la de emergencia (oriente)
        with E.en(0, 13.65): tramo_escalera(E, 9.6, 9.8, 4.0, "pared")
        with E.en(33.15, 11.8, 0, -90): tramo_escalera(E, 7.4, 5.9, 1.4, "ladrillo", corto=True)
    lugares.sombra_local(E, -33, 0, 39, 23.6, 1024)


def tramo_escalera(E, an, fo, boca, mat, corto=False):
    """núcleo en U: rellano, tramo que baja y tramo que sube (se ven cortados a la altura del piso)"""
    H = 3.0; a = an/2 - .1; yr = 1.9 if not corto else 1.6; hu = .27; n = 9 if not corto else 7; pe = .18
    E.caja("piso", "loseta", (an, yr, .12), (0, yr/2, -.06), sin="-z -x +x -y"); E.caja("piso", "concreto_oscuro", (an, fo - yr, .05), (0, (yr + fo)/2, -n*pe - .02), sin="-z -x +x -y +y")
    for i in range(n):
        for s in (-1, 1): z = (i + 1)*pe if s > 0 else -(i + 1)*pe; y = yr + (i + .5)*hu; E.caja("escalones", "concreto", (a - .25, hu, .18), (s*(a/2 + .12), y, z - .09), sin="-z"); E.caja("escalones", "goma", (a - .3, .045, .008), (s*(a/2 + .12), y - hu/2 + .035, z + .003), bisel=0, sin="-z")
        E.caja("escalones", "concreto", (a - .25, hu, (i + 1)*pe + n*pe - .18), (a/2 + .12, yr + (i + .5)*hu, ((i + 1)*pe - .18 - n*pe)/2), sin="-z +z -y +y")
    yd = yr + n*hu; E.caja("escalones", "concreto", (a - .25, fo - yd - .1, .18), (a/2 + .12, (yd + fo - .1)/2, n*pe - .09)); E.caja("escalones", "loseta", (a - .25, fo - yd - .1, .02), (a/2 + .12, (yd + fo - .1)/2, n*pe + .005), sin="-z")
    for s in (-1, 1): z1 = s*n*pe; E.tubo("barandal", "acero", [(s*.10, yr, .95), (s*.10, yd, z1 + .95)], .024); [E.tubo("barandal", "metal_negro", [(s*.10, yr + (yd - yr)*t, z1*t), (s*.10, yr + (yd - yr)*t, z1*t + .95)], .013, tapas=False) for t in (0, .25, .5, .75, 1)]
    for x, y, rz, L in ((an/2, fo/2, -90, fo), (-an/2, fo/2, 90, fo), (0, fo, 0, an)):
        with E.en(x, y, 0, rz): muro(E, -L/2, L/2, H, mat, [(0, 2.4, 1.2, 1.3)] if rz == 0 else (), zoclo=False); rz == 0 and kit.ventanal(E, -1.2, 1.2, GRUESO/2, base=1.2, alto=1.3)
    kit.lampara(E, 0, 1.0, H - .01)


# ================================================================ talleres
def cortina_metalica(P, ancho=6.1, n=22, h=.135):
    for k in range(n): P.hoja("cortina", "lamina_oxido" if k % 7 == 3 else "lamina", lambda u, v, k=k: ((u - .5)*ancho, -.018*math.sin(math.pi*v) , -(k + 1 - v)*h), 1, 4)
    P.caja("cortina", "metal_negro", (ancho, .08, .09), (0, 0, -n*h - .02), bisel=.008); P.caja("cortina", "acero", (.22, .05, .04), (0, -.06, -n*h + .02), bisel=.006); P.caja("cortina", "oscuro", (ancho, .004, n*h), (0, .03, -n*h/2), sin="-y"); P.rotulo("cortina", lambda: R.letrero("NO OBSTRUIR", 220, 60, "e3b01d", "1b1b1b", "negra"), "obstruir", 2.0, .54, (0, -.026, -1.25))


def torno_taller(E):
    g = "torno"; m = "metal_verde"; E.caja(g, m, (.62, .55, .72), (-.85, 0, .36), bisel=.02); E.caja(g, m, (.45, .50, .72), (.95, 0, .36), bisel=.02); E.caja(g, "metal_negro", (1.4, .5, .05), (.1, 0, .14)); E.caja(g, m, (2.4, .34, .22), (0, 0, .84), bisel=.02); [E.caja(g, "acero", (1.7, .05, .03), (.30, s*.11, .965), bisel=.008) for s in (-1, 1)]; E.bloque_redondo(g, m, (.66, .46, .52), (-.87, 0, 1.18), .04, seg=2); E.torno(g, "acero", [(0, .0), (.14, 0), (.15, .02), (.15, .10), (.05, .115), (0, .115)], (-.54, 0, 1.22), (0, 90, 0)); [E.caja(g, "acero", (.05, .035, .06), (-.40, .09*math.cos(a), 1.22 + .09*math.sin(a)), (math.degrees(a), 0, 0)) for a in (0, 2.09, 4.19)]; E.cilindro(g, "acero", .022, .85, (.0, 0, 1.22), (0, 90, 0)); E.bloque_redondo(g, m, (.30, .28, .34), (.92, 0, 1.12), .03, seg=2); E.torno(g, "cromo", [(.07, 0), (.085, .01), (.07, .02)], (1.10, 0, 1.18), (0, 90, 0))
    E.caja(g, m, (.42, .52, .10), (.15, -.02, 1.02), bisel=.015); E.caja(g, "acero", (.12, .30, .10), (.15, .03, 1.12), bisel=.01); [E.torno(g, "cromo", [(.075, 0), (.09, .012), (.075, .024)], (.02 + k*.26, -.30, .98), (90, 0, 0)) for k in range(2)]; [E.cilindro(g, c, .022, .03, (-1.05 + k*.09, -.24, 1.32), (90, 0, 0)) for k, c in enumerate(("plastico_verde", "plastico_rojo", "negro"))]; E.rotulo(g, lambda: R.letrero("USE LENTES", 120, 40, "e3b01d", "1b1b1b", "negra"), "uselentes", .34, .11, (-.88, -.2315, 1.08))


def fresadora(E):
    g = "fresadora"; m = "metal_verde"; E.caja(g, m, (.75, .85, .18), (0, 0, .09), bisel=.02); E.bloque_redondo(g, m, (.42, .42, 1.55), (0, .18, .95), .05, seg=2); E.bloque_redondo(g, m, (.34, .85, .32), (0, -.10, 1.80), .05, seg=2); E.cilindro(g, m, .13, .42, (0, -.42, 1.72)); E.cilindro(g, "acero", .05, .25, (0, -.42, 1.40)); E.cilindro(g, "metal_negro", .11, .30, (0, -.42, 2.05)); E.caja(g, m, (.30, .38, .45), (0, -.15, .82), bisel=.02); E.caja(g, "acero", (1.15, .28, .07), (0, -.36, 1.08), bisel=.01); [E.torno(g, "cromo", [(.07, 0), (.085, .012), (.07, .024)], (s*.62, -.36, 1.08), (0, 90, 0)) for s in (-1, 1)]; E.caja(g, "acero", (.20, .16, .10), (0, -.36, 1.165), bisel=.01); E.tubo(g, "cromo", [(.13, -.42, 1.72), (.26, -.50, 1.66)], .012); E.esfera(g, "negro", .025, (.27, -.51, 1.655))


def tambo(E, x, y, m="metal_azul", tirado=False):
    with E.en(x, y, .30 if tirado else 0, 30 if tirado else 0, rx=90 if tirado else 0): E.torno("tambos", m, [(0, .02), (.275, .02), (.29, 0), (.295, .02), (.285, .04), (.285, .28), (.30, .30), (.285, .32), (.285, .58), (.30, .60), (.285, .62), (.285, .86), (.295, .88), (.285, .90), (.27, .875), (0, .875)], suave=45); E.cilindro("tambos", "metal_negro", .035, .02, (.15, 0, .885))


def llanta_suelta(E, x, y, z=.11, rx=0, rz=0):
    with E.en(x, y, z, rz, rx=rx): E.torno("llantas", "goma", [(.19, -.09), (.27, -.105), (.325, -.09), (.335, -.03), (.335, .03), (.325, .09), (.27, .105), (.19, .09), (.17, .07), (.17, -.07), (.19, -.09)], suave=50)


def banco_taller(E, L=4.0):
    g = "taller"; E.caja(g, "madera", (L, .85, .07), (0, 0, .93), bisel=.012); [E.caja(g, "metal_negro", (.08, .08, .90), (a*(L/2 - .1), b*.35, .45)) for a in (-1, 1) for b in (-1, 1)]; E.caja(g, "metal_negro", (L - .2, .75, .04), (0, 0, .24)); E.caja(g, "metal_rojo", (.62, .70, .46), (-L/2 + .55, 0, .66), bisel=.01); [E.caja(g, "cromo", (.4, .02, .02), (-L/2 + .55, -.36, .52 + k*.15), bisel=.004) for k in range(3)]
    with E.en(L/2 - .55, -.22, .965): E.caja(g, "metal_azul", (.16, .30, .06), (0, 0, .03), bisel=.01); E.caja(g, "metal_azul", (.13, .16, .14), (0, .05, .12), bisel=.015); E.caja(g, "metal_azul", (.13, .09, .14), (0, -.12, .12), bisel=.015); E.cilindro(g, "acero", .018, .22, (0, -.25, .10), (90, 0, 0)); E.cilindro(g, "acero", .009, .22, (0, -.34, .10), (0, 90, 0))
    E.caja(g, "madera_clara", (L, .03, 1.25), (0, .40, 1.72)); r = random.Random(int(L*10))
    for k in range(int(L/.22)):
        x = -L/2 + .18 + k*.22; t = k % 5; h = .26 + .05*(k % 3)
        if t == 4 and k % 2: E.caja(g, "negro", (.05, .003, h), (x, .383, 1.75)); continue        # la silueta vacía: alguien se llevó la herramienta
        if t == 0: E.caja(g, "cromo", (.022, .012, h), (x, .375, 1.75), bisel=.003); [E.torno(g, "cromo", [(.014, -.006), (.028, -.006), (.028, .006), (.014, .006)], (x, .375, 1.75 + s*h/2), (90, 0, 0), lados=8) for s in (-1, 1)]
        elif t == 1: E.cilindro(g, "madera_clara", .014, h, (x, .372, 1.72)); E.caja(g, "metal_negro", (.12, .03, .04), (x, .37, 1.72 + h/2), bisel=.006)
        elif t == 2: E.cilindro(g, "plastico_rojo", .018, .11, (x, .372, 1.88)); E.cilindro(g, "cromo", .005, h - .08, (x, .372, 1.72))
        elif t == 3: E.extrusion(g, "acero", [(-.03, .16), (.03, .16), (.05, -.18), (-.05, -.18)], .004, (x, .378, 1.78), (90, 0, 0), bisel=0); E.caja(g, "madera", (.09, .025, .10), (x, .372, 1.98), bisel=.01)


def auto_en_bloques(E, x, y, rot, color):
    with E.en(x, y, .34, rot): E.pieza(f"autob_{color}", lambda e: (setattr(kit, "_SIN", True), kit._auto(e, color, 0), setattr(kit, "_SIN", False)))
    with E.en(x, y, 0, rot):
        for a in (-1.2, 1.2):
            for b in (-.55, .55): [E.caja("taller", "concreto", (.40, .20, .19), (a, b, .10 + k*.20), (0, 0, 6*(k + a)), bisel=.01) for k in range(2)]


def talleres(E, suelto=True, exterior=False):
    """Tres metros más abajo que todo lo demás. Nave de block pintado de rojo con techo de lámina, cortina metálica medio
    abierta y la oscuridad detrás, autos sobre bloques, tornos, herramientas tiradas, ductos y el respiradero; afuera, la rampa,
    el contenedor verde del Alfa y el poste con la cámara doblada."""
    Z = -3.0; W, F, H = 20.0, 14.0, 5.0; al = (H + 1.15)
    with E.en(0, 0, Z):
        E.caja("terreno", "concreto_oscuro", (W + 16, F + 21, .12), (0, -3.5, -.06), sin="-z"); E.caja("piso", "concreto", (W, F, .06), (0, 0, .03), sin="-z")
        for x, rz in ((W/2, -90), (-W/2, 90)):
            with E.en(x, 0, 0, rz):
                muro(E, -F/2, F/2, H, "block_rojo", [(k, 2.0, 3.3, 1.0) for k in (-3.6, 3.6)], zoclo=False, dos=exterior)
                for k in (-3.6, 3.6): E.caja("ventanas", "vidrio_esmerilado", (2.0, .012, 1.0), (k, .08, 3.8)); [E.caja("ventanas", "metal_negro", (.04, .06, 1.0), (k + q, .07, 3.8)) for q in (-1, -.33, .33, 1)]
        with E.en(0, F/2): muro(E, -W/2, W/2, H, "block_rojo", [(-7.0 + k*4.66, 2.4, 3.3, 1.0) for k in range(4)], zoclo=False, dos=exterior); [(E.caja("ventanas", "vidrio_esmerilado", (2.4, .012, 1.0), (-7.0 + k*4.66, .08, 3.8)), [E.caja("ventanas", "metal_negro", (.04, .06, 1.0), (-7.0 + k*4.66 + q, .07, 3.8)) for q in (-1.2, -.4, .4, 1.2)]) for k in range(4)]; [kit.chorreo(E, -8 + k*3.3, H - .02, 2.2, 1.9, sem=k % 3, fuerza=.45) for k in range(6)]
        with E.en(0, -F/2, 0, 180): muro(E, -W/2, W/2, H, "block_rojo", [(0, 6.2, 0, 4.1), (-7.2, 1.0, 0, 2.13)], zoclo=False, dos=True)
        for x in (-W/2, -3.3, 3.3, W/2): E.caja("estructura", "metal_negro", (.30, .34, H), (x, -F/2 - .02, H/2))
        with E.en(0, -F/2 - GRUESO): kit.letrero_texto(E, 0, -.03, 4.62, "TALLER DE MÁQUINAS Y HERRAMIENTAS", ancho=6.4, alto=.52, fondo="1c3f73", tipo="negra", marco="metal_negro"); [E.caja("fachada", "metal_amarillo", (.10, .10, 1.1), (s*3.75, -.35, .55), bisel=.01) for s in (-1, 1)]; [kit.chorreo(E, x, H - .05, 2.4, 2.0, y=-.004, sem=k, fuerza=.45) for k, x in enumerate((-8, -5.4, 8.4))]
        with E.en(7.2, -F/2 - GRUESO/2, 0, 0): kit.marco_puerta(E, 1.0); E.caja("puertas", "metal_gris", (.98, .045, 2.08), (0, 0, 1.04), bisel=.004); E.caja("puertas", "acero", (.14, .06, .03), (.36, -.05, 1.0))
        # techo a dos aguas, armaduras y respiradero
        pe = math.degrees(math.atan2(1.15, F/2))
        for s in (-1, 1):
            with E.en(0, s*(F/4 + .25), H + .60 - .04, 0, rx=-s*pe): lamina_acanalada(E, "techo", "lamina", W + 1.0, F/2 + .9, .5, .05); [E.caja("techo", "tragaluz", (.9, F/2 + .4, .075), (q, 0, 0), sin="-y +y", bisel=0) for q in (-6.2, -2.0, 2.0, 6.2)]
        for k in range(6):
            x = -W/2 + 1.6 + k*3.36
            for s in (-1, 1): E.entre("techo_armadura", "metal_negro", (x, s*F/2, H - .08), (x, 0, H + 1.0), .10); [E.entre("techo_armadura", "metal_negro", (x, s*F/2*t, H - .30), (x, s*F/2*(t - .22), H + 1.0*(1 - t + .22) - .08), .05) for t in (.25, .5, .75, .95)]
            E.entre("techo_armadura", "metal_negro", (x, -F/2, H - .34), (x, F/2, H - .34), .10)
        E.caja("techo_respiradero", "lamina", (8.0, 1.3, .10), (0, 0, H + 1.62)); [E.caja("techo_respiradero", "metal_gris", (8.0, .02, .16), (0, s*.6, H + 1.18 + k*.13), (s*35, 0, 0)) for s in (-1, 1) for k in range(3)]
        # ductos y ventiladores (por aquí andaban los infectados)
        E.caja("ductos", "lamina", (W - 1.0, .70, .60), (0, F/2 - 1.0, 4.45)); [E.caja("ductos", "metal_gris", (.05, .78, .68), (-W/2 + 1.4 + k*2.2, F/2 - 1.0, 4.45)) for k in range(9)]; [E.tubo("ductos", "metal_negro", [(-W/2 + 1.4 + k*4.4, F/2 - 1.0, 4.78), (-W/2 + 1.4 + k*4.4, F/2 - 1.0, H)], .012, lados=4) for k in range(5)]
        for x in (-5.2, 5.2): E.caja("ductos", "lamina", (.60, 4.5, .5), (x, F/2 - 3.4, 4.45)); E.caja("ductos", "metal_negro", (.52, .02, .42), (x, F/2 - 5.66, 4.45)); [E.caja("ductos", "aluminio", (.50, .03, .012), (x, F/2 - 5.68, 4.30 + k*.06), (30, 0, 0)) for k in range(6)]
        with E.en(-W/2 + .06, 0, 4.0, 90): E.torno("ductos", "metal_negro", [(.50, 0), (.55, .02), (.55, .20), (.50, .22)], (0, 0, 0), (90, 0, 0)); [E.caja("ductos", "metal_gris", (.42, .012, .16), (.25*math.cos(a), -.10, .25*math.sin(a)), (25, -math.degrees(a), 0)) for a in (.3, 1.87, 3.44, 5.0)]; [E.tubo("ductos", "metal_negro", [(-.53, -.21, z), (.53, -.21, z)], .008, lados=4) for z in (-.3, -.1, .1, .3)]
        # adentro
        for x, L in ((-6.6, 4.4), (6.4, 4.4)):
            with E.en(x, F/2 - .48): banco_taller(E, L)
        with E.en(-7.0, 1.6, .06, 0): torno_taller(E)
        with E.en(-7.0, -1.4, .06, 6): E.pieza("torno_taller", torno_taller) if False else torno_taller(E)
        with E.en(-3.4, 4.0, .06): fresadora(E)
        with E.en(0, 0, .06): auto_en_bloques(E, 5.4, .6, 82, "metal_gris")
        with E.en(2.4, -1.7, .0): E.caja("fosa", "oscuro", (1.1, 4.6, .01), (0, 0, .066), sin="-z"); [E.caja("fosa", "metal_amarillo", t, p, bisel=.004) for t, p in (((.12, 4.9, .02), (-.61, 0, .07)), ((.12, 4.9, .02), (.61, 0, .07)), ((1.34, .12, .02), (0, 2.39, .07)), ((1.34, .12, .02), (0, -2.39, .07)))]; [E.caja("fosa", "metal_gris", (1.06, .20, .03), (0, -2.1 + k*.24, .06)) for k in range(5)]
        with E.en(-1.6, 1.0, .06, 14): E.bloque_redondo("soldadura", "metal_rojo", (.5, .8, .62), (0, 0, .45), .04, seg=2); [E.torno("soldadura", "goma", [(0, -.03), (.10, -.03), (.10, .03), (0, .03)], (s*.27, .25, .10), (0, 90, 0)) for s in (-1, 1)]; E.tubo("soldadura", "negro", [(0, -.4, .4), (.1, -.7, .05), (.7, -.9, .02), (.9, -.3, .02), (1.4, -.5, .02)], .014, dobla=.25)
        [(E.torno("soldadura", m, [(0, 0), (.11, 0), (.115, .02), (.115, 1.15), (.09, 1.28), (.035, 1.34), (.035, 1.42), (0, 1.42)], (9.3, 2.2 - k*.28, .06), suave=60), E.caja("soldadura", "metal_gris", (.10, .06, .06), (9.3, 2.2 - k*.28, 1.50))) for k, m in enumerate(("metal_verde", "metal_amarillo", "metal_gris"))]; E.tubo("soldadura", "acero", [(9.45, 1.4, 1.0), (9.12, 1.4, 1.0), (9.12, 2.45, 1.0), (9.45, 2.45, 1.0)], .008, lados=4)
        for x, y, m, t in ((9.4, 5.0, "metal_azul", False), (9.4, 4.3, "oxido", False), (8.8, 4.7, "metal_azul", False), (8.5, -5.4, "metal_rojo", False), (4.9, -5.2, "oxido", True)): tambo(E, x, y, m, t)
        [llanta_suelta(E, -9.3, -5.0, .16 + i*.21) for i in range(5)]; [llanta_suelta(E, -9.3, -4.2, .16 + i*.21) for i in range(3)]; llanta_suelta(E, -8.1, -5.4, .17, 0); llanta_suelta(E, -9.75, -3.3, .36, 80, 90)
        r = random.Random(5)
        for k in range(26):               # herramientas tiradas
            with E.en(r.uniform(-6, 6), r.uniform(-5.6, 4.0), .068, r.uniform(0, 360)): (E.caja("herramientas", "cromo", (.025, .24, .012), (0, 0, .006), bisel=.003), E.torno("herramientas", "cromo", [(.012, 0), (.026, 0), (.026, .012), (.012, .012)], (0, .12, 0), lados=8)) if k % 3 == 0 else (E.cilindro("herramientas", "plastico_rojo", .015, .10, (0, 0, .015), (90, 0, 0)), E.cilindro("herramientas", "cromo", .004, .15, (0, .12, .015), (90, 0, 0))) if k % 3 == 1 else (E.cilindro("herramientas", "madera_clara", .014, .28, (0, 0, .015), (90, 0, 0)), E.caja("herramientas", "metal_negro", (.12, .035, .035), (0, .14, .018), bisel=.006))
        with E.en(1.3, 3.2, .06, 30): E.caja("herramientas", "metal_rojo", (.52, .24, .20), (0, 0, .10), bisel=.012); E.caja("herramientas", "oscuro", (.46, .18, .004), (0, 0, .2025)); E.tubo("herramientas", "cromo", [(-.2, 0, .20), (-.2, 0, .30), (.2, 0, .30), (.2, 0, .20)], .009, dobla=.04)
        [kit.mancha(E, x, y, t, a, mat="aceite", z=.068, sem=k) for k, (x, y, t, a) in enumerate(((-1.0, -.6, (2.2, 1.6), 20), (5.2, .4, (2.4, 1.8), 80), (-6.8, .2, (1.6, 1.2), 0), (2.2, 3.0, (1.3, 1.0), 40)))]; kit.mancha(E, -3.4, -4.3, (2.4, .8), 12, tipo="arrastre", z=.069, sem=1); kit.mancha(E, -1.4, -4.0, (1.2, 1.0), 12, z=.069, sem=0); kit.mancha(E, -4.8, -8.6, (.9, .9), 0, tipo="salpicadura", z=.008, sem=2)
        for k in range(4): kit.lampara(E, -7.2 + k*4.8, -.2, H - .40, larga=1.8, prendida=k == 1)
        E.caja("cortina", "lamina_oxido", (6.5, .62, .62), (0, -F/2 - .42, 4.32), bisel=.02); [E.caja("cortina", "metal_negro", (.10, .16, 4.05), (s*3.12, -F/2 - .24, 2.02), bisel=.008) for s in (-1, 1)]
        if suelto: pass
        # contención, barandal y rampa por el oriente
        yc = -F/2 - 13.8; E.caja("terreno", "concreto", (W + 16 - 5.4, .40, 3.0), (-2.7, yc, 1.5), sin="-z"); E.caja("terreno", "concreto", (W + 16 - 5.2, .56, .14), (-2.7, yc, 3.06)); E.caja("terreno", "pasto", (W + 16 - 5.4, 2.0, .10), (-2.7, yc - 1.2, 2.98)) ; E.caja("terreno", "tierra", (W + 16 - 5.4, .02, 3.0), (-2.7, yc - 2.2, 1.45)); xa, xb = -W/2 - 8, W/2 + 2.6
        for z in (3.55, 4.05): E.tubo("barandal", "metal_negro", [(xa, yc, z), (xb, yc, z)], .026)
        [E.tubo("barandal", "metal_negro", [(xa + .1 + k*(xb - xa - .2)/14, yc, 3.1), (xa + .1 + k*(xb - xa - .2)/14, yc, 4.05)], .024, tapas=False) for k in range(15)]; [kit.grieta(E, x, yc + .204, z, 1.6, (90, a, 180), k) for k, (x, z, a) in enumerate(((-9, 1.6, 0), (1.5, 1.4, 40), (7, 1.7, 90)))]
        with E.en(0, yc + .204, 0, 180): [kit.chorreo(E, -10 + k*4.1, 2.98, 2.6, 2.6, sem=k % 3, fuerza=.5) for k in range(6)]
        xr, y1 = W/2 + 5.3, -4.0; y0 = yc - 1.0; Lr = math.hypot(y1 - y0, 3.0); ang = math.degrees(math.atan2(3.0, y1 - y0))
        E.caja("terreno", "concreto", (4.8, Lr, .24), (xr, (y0 + y1)/2, 1.5 - .11), (-ang, 0, 0), sin="-z"); [E.caja("lineas", "pintura_amarilla", (4.4, .16, .006), (xr, y1 + (y0 - y1)*(k + .5)/9, 3.0*(k + .5)/9 + .016), (-ang, 0, 0), sin="-z -x +x -y +y") for k in range(9)]
        for s in (-1, 1): E.extrusion("rampa", "concreto", [(y1, 0), (y0, 0), (y0, 3.35), (y0 + .4, 3.35), (y1 - .5, .45), (y1, .45)], .26, (xr + s*2.52, 0, 0), (90, 0, 90), bisel=.02)
        # contenedor, postes y barda
        with E.en(-W/2 - 3.4, -3.6, 0, 96):
            g = "contenedor"; E.extrusion(g, "metal_verde", [(-.62, .16), (.55, .16), (.72, 1.28), (-.72, 1.08)], 2.0, (0, 0, 0), (90, 0, 90), bisel=.02); [E.caja(g, "metal_verde", (.08, 1.34, .07), (x, .02, .66 + .04), bisel=.012) for x in (-.98, -.5, 0, .5, .98)]; E.caja(g, "metal_negro", (1.86, 1.2, .01), (0, 0, 1.19), (8, 0, 0)); [E.torno(g, "goma", [(0, -.03), (.09, -.03), (.09, .03), (0, .03)], (a*.8, b*.42, .09), (0, 90, 0)) for a in (-1, 1) for b in (-1, 1)]; [E.caja(g, "metal_verde", (.14, .5, .12), (s*1.06, 0, .72), bisel=.015) for s in (-1, 1)]
            with E.en(0, .72, 1.30, rx=62): E.bloque_redondo(g, "plastico_verde", (2.0, 1.4, .05), (0, -.70, .0), .02, seg=2) if False else E.bloque_redondo(g, "metal_verde", (2.0, .06, 1.35), (0, 0, .62), .02, seg=2)
            [E.esfera("basura", "negro", .26, (x, y, 1.22), (1.1, .9, .7)) for x, y in ((-.5, .1), (.2, .2), (.6, -.1))]
        kit.mancha(E, -W/2 - 3.2, -4.8, (1.1, .9), 0, z=.008, sem=1); kit.poste_luz(E, -W/2 - 5.6, -F/2 - 4.0, 7.0, camara=True, doblado=True); kit.poste_luz(E, W/2 + 1.6, -F/2 - 8.0, 7.0, camara=True, rot=180)
        [tambo(E, x, y, m, t) for x, y, m, t in ((-W/2 + .5, -F/2 - .7, "oxido", False), (-W/2 + 1.2, -F/2 - .6, "metal_azul", False))]; [llanta_suelta(E, W/2 - .8, -F/2 - .75, .12 + k*.21) for k in range(4)]; kit.auto(E, 6.2, -F/2 - 6.0, 24, "metal_blanco", True); [suelo_calca(E, t, x, y, q, a, .012, k) for k, (t, x, y, q, a) in enumerate((("mugre", -3, -10.5, (5, 4), 0), ("hojas", -11, -9, (3.6, 3.2), 40), ("mugre", 8, -14, (6, 4), 70), ("llanta", 0, -12.5, (.6, 8), 8), ("llanta", 1.6, -12.4, (.6, 8), 8), ("hojas", -14, -15, (4, 3.4), 80)))]
    if suelto: r = math.radians; E.suelto("cortina_metalica", cortina_metalica, origen=(0, -F/2 - .26, Z + 4.12), anim=[("cortina", "pos", [(0, (0, -F/2 - .26, Z + 4.12)), (1.0, (0, -F/2 - .26, Z + 4.12)), (3.5, (0, -F/2 - .26, Z + 5.90)), (5.5, (0, -F/2 - .26, Z + 5.90)), (7.5, (0, -F/2 - .26, Z + 4.12))])])
    if suelto: E.sombra(-W/2 - 8, yc + .2, W/2 + 8, F/2, z=Z, px=900, dz=.0075); E.sombra(-W/2, -F/2, W/2, F/2, z=Z + .06, px=560, dz=.006)


# ================================================================ gimnasio
def arco(x, W, H0, fl): return H0 + fl*math.sqrt(max(0, 1 - (x/(W/2))**2))


def gimnasio(E, exterior=False):
    """La cancha de duela bajo los arcos de acero, gradas de concreto y la puerta lateral entreabierta por donde entraron los
    de intercambio."""
    W, F, H0, fl = 34.0, 24.0, 4.0, 4.6; r = random.Random(9); an = [math.pi*k/16 for k in range(17)]; pt = [(-W/2*math.cos(a), H0 + fl*math.sin(a)) for a in an]
    E.caja("terreno", "concreto", (W + 5, F + 5, .12), (0, 0, -.06), sin="-z")
    if not exterior:
        E.caja("piso", "concreto", (W, F, .04), (0, 0, .02), sin="-z"); E.caja("piso", "duela", (28.6, 17.6, .05), (0, -2.4, .045), sin="-z"); E.caja("lineas", "metal_negro", (28.8, 17.8, .04), (0, -2.4, .045), sin="-z +z")
        L = "lineas"; z = .0725; lin = lambda t, p, m="pintura_blanca": E.caja(L, m, (*t, .002), (*p, z), sin="-z -x +x -y +y", bisel=0)
        for y in (-9.9, 5.1): lin((28, .06), (0, y))
        for x in (-14, 14, 0): lin((.06, 15), (x, -2.4))
        def aro(cx, cy, R0, a0, a1, m="pintura_blanca", n=36):
            t = np.radians(np.linspace(a0, a1, n + 1)); V = np.concatenate([np.stack([cx + (R0 + d)*np.cos(t), cy + (R0 + d)*np.sin(t), 0*t + z + .001], 1) for d in (-.03, .03)]); E._pon(L, m, V, np.tile((0., 0, 1), (len(V), 1)), [f for i in range(n) for f in ((i, i + 1, n + 2 + i), (i, n + 2 + i, n + 1 + i))])
        aro(0, -2.4, 1.8, 0, 360)
        for s in (-1, 1):
            E.caja(L, "pintura_roja", (5.8, 4.9, .002), (s*11.1, -2.4, z - .0008), sin="-z -x +x -y +y"); [lin((5.8, .06), (s*11.1, -2.4 + q*2.45)) for q in (-1, 1)]; lin((.06, 4.9), (s*8.2, -2.4)); aro(s*8.2, -2.4, 1.8, 90 if s > 0 else -90, 270 if s > 0 else 90, n=20); aro(s*12.42, -2.4, 6.75, 112 if s > 0 else -68, 248 if s > 0 else 68, n=30)
            with E.en(s*15.3, -2.4, .04, 90*s):         # tablero: base con contrapeso, brazo, acrílico, aro y red
                g = "tableros"; E.bloque_redondo(g, "metal_azul", (1.1, 1.9, .42), (0, -.1 + .2, .21), .05, seg=2); [E.tubo(g, "metal_negro", [(q*.25, .4, .4), (q*.25, .9, 2.7), (q*.25, 2.55, 3.35)], .05, dobla=.3) for q in (-1, 1)]; E.tubo(g, "metal_negro", [(0, -.5, .4), (0, 1.4, 2.9)], .035); E.caja(g, "vidrio_esmerilado", (1.80, .03, 1.05), (0, 2.62, 3.42)); [E.caja(g, "pintura_blanca", t, p) for t, p in (((1.84, .04, .05), (0, 2.62, 2.89)), ((1.84, .04, .05), (0, 2.62, 3.95)), ((.05, .04, 1.08), (-.9, 2.62, 3.42)), ((.05, .04, 1.08), (.9, 2.62, 3.42)))]; [E.caja(g, "pintura_roja", t, p) for t, p in (((.62, .045, .04), (0, 2.625, 3.12)), ((.62, .045, .04), (0, 2.625, 3.55)), ((.04, .045, .44), (-.3, 2.625, 3.33)), ((.04, .045, .44), (.3, 2.625, 3.33)))]; E.caja(g, "metal_negro", (1.8, .06, .10), (0, 2.63, 2.83))
                c = (0, 2.98); E.tubo(g, "plastico_naranja", [(c[0] + .23*math.cos(a), c[1] + .23*math.sin(a), 3.05) for a in [k*math.pi/9 for k in range(18)]], .010, lados=6, cerrado=True); E.caja(g, "plastico_naranja", (.12, .14, .06), (0, 2.70, 3.03)); [E.tubo(g, "tela_blanca", [(c[0] + .22*math.cos(a), c[1] + .22*math.sin(a), 3.04), (c[0] + .15*math.cos(a + d*.35), c[1] + .15*math.sin(a + d*.35), 2.82), (c[0] + .12*math.cos(a + d*.7), c[1] + .12*math.sin(a + d*.7), 2.62)], .0035, lados=3, tapas=False) for a in [k*math.pi/6 for k in range(12)] for d in (-1, 1)]
    # muros de ladrillo y tímpanos de lámina
    for x, rz in ((W/2, -90), (-W/2, 90)):
        with E.en(x, 0, 0, rz if not exterior else -rz): muro(E, -F/2, F/2, H0, "ladrillo", [(5.0*(1 if x > 0 else -1)*(-1 if exterior else 1), 1.9, 0, 2.35)] if x > 0 else (), zoclo=False); [kit.chorreo(E, -9 + k*4.5, H0 - .02, 2.2, 2.0, sem=k % 3, fuerza=.4) for k in range(5)]
    for y, rz in ((F/2, 0), (-F/2, 180)):
        with E.en(0, y, 0, rz + (180 if exterior else 0)):
            muro(E, -W/2, W/2, H0, "ladrillo", [(0, 4.0, 0, 2.75)] if y < 0 else (), zoclo=False); n = 34; V, F2 = [], []
            sg = 1
            for i in range(n):              # tímpano curvo
                x0_, x1_ = -W/2 + W*i/n, -W/2 + W*(i + 1)/n; a_, b_ = arco(x0_, W, H0, fl), arco(x1_, W, H0, fl); hz = (i % 2)*.03; k0 = len(V); V += [(x0_, -hz + .05, H0), (x1_, -hz + .05, H0), (x1_, -hz + .05, b_), (x0_, -hz + .05, a_)]; F2 += [(k0, k0 + 1, k0 + 2), (k0, k0 + 2, k0 + 3)]
            E._pon("muros", "lamina", np.array(V), np.tile((0., -1, 0), (len(V), 1)), F2)
    for k in range(7):                       # arcos dobles con celosía
        y = -F/2 + .2 + k*(F - .4)/6
        def f(e):
            e.tubo("arcos", "metal_blanco", [(x, 0, z - .06) for x, z in pt], .07, lados=8); e.tubo("arcos", "metal_blanco", [(x*.965, 0, z - .50 - .12*math.sin(a)) for (x, z), a in zip(pt, an)], .055, lados=8); [e.tubo("arcos", "metal_blanco", [(pt[i][0], 0, pt[i][1] - .06), (pt[i + 1][0]*.965, 0, pt[i + 1][1] - .50 - .12*math.sin(an[i + 1]))], .025, lados=5, tapas=False) for i in range(16)]
        with E.en(0, y): (exterior and k not in (0, 6)) or E.pieza("arco", f)
    for i in range(16):
        (xa, za), (xb, zb) = pt[i], pt[i + 1]; L = math.hypot(xb - xa, zb - za)
        with E.en((xa + xb)/2, 0, (za + zb)/2 + .05, 0, ry=-math.degrees(math.atan2(zb - za, xb - xa))): lamina_acanalada(E, "techo", "lamina", L + .03, F + .8, .45, .05); [E.caja("techo", "tragaluz", (L + .04, 1.0, .075), (0, q, .0), sin="-x +x", bisel=0) for q in (-8.2, -2.8, 2.8, 8.2)]      # tiras de lámina translúcida
    # puertas
    with E.en(0, -F/2 - GRUESO/2):
        kit.marco_puerta(E, 3.9, 2.72)
        for s in (-1, 1):
            with E.en(s*1.93, 0, 0, 0 if s < 0 else 180): kit.hoja_puerta(E, "metal_azul", 1.92, 2.70, barra=True, grupo="puertas")
        with E.en(0, -GRUESO/2): kit.letrero_texto(E, 0, -.01, 3.35, "GIMNASIO", ancho=3.0, alto=.62, fondo="1c3f73", tipo="negra", marco="metal_negro")
    with E.en(W/2 + GRUESO/2, -5.0, 0, 90):
        kit.marco_puerta(E, 1.8, 2.32)
        with E.en(-.9, 0, 0, -52): kit.hoja_puerta(E, "metal_azul", .89, 2.3, barra=True, grupo="puertas")
        with E.en(.9, 0, 0, 180): kit.hoja_puerta(E, "metal_azul", .89, 2.3, barra=True, grupo="puertas")
    if exterior: return
    for k in range(6):                       # gradas
        E.caja("gradas", "concreto", (27, .82, .44), (0, 7.4 + k*.80, .22 + k*.44), sin="-z"); E.caja("gradas", "concreto", (27, .02, k*.44 + .01), (0, 7.4 + k*.80 + .40, k*.22), sin="-z") if k == 5 else None
        for s in (-1, 1): E.caja("gradas", "concreto", (.02, .80, .44*(k + 1)), (s*13.49, 7.4 + k*.80, .22*(k + 1)), sin="-z +y -y")
        for b in (-9.1, 0, 9.1): E.caja("gradas", "plastico_azul", (8.0, .34, .04), (b, 7.32 + k*.80, .485 + k*.44), bisel=.012); [E.caja("gradas", "metal_negro", (.05, .28, .05), (b + q, 7.34 + k*.80, .445 + k*.44)) for q in (-3.6, 0, 3.6)]
        for b in (-4.55, 4.55): E.caja("gradas", "concreto", (.95, .40, .22), (b, 7.18 + k*.80, .55 + k*.44 - .0), sin="-z") if k < 5 else None; E.caja("gradas", "pintura_amarilla", (.95, .05, .006), (b, 7.02 + k*.80, .445 + k*.44))
    for x in (-13.6, 13.6): E.tubo("barandal", "metal_negro", [(x, 7.1, .1), (x, 7.1, 1.35), (x, 11.5, 3.75), (x, 11.5, 2.6)], .026, dobla=.1)
    with E.en(0, F/2 - .1, 0): E.caja("marcador", "metal_negro", (3.6, .22, 1.5), (0, -.12, 6.0), bisel=.02); E.rotulo("marcador", lambda: marcador(), "marcador", 3.4, 1.3, (0, -.2355, 6.0), mat="pantallas"); kit.letrero_texto(E, 0, -.0, 7.35, "LOBOS DE ZAMBURGO", ancho=5.4, alto=.62, fondo="1c3f73", letra="f0c23a", tipo="negra") if False else kit.letrero_texto(E, 0, 0, 7.25, "UNIVERSIDAD NEW AGE STORM", ancho=6.2, alto=.62, fondo="1c3f73", letra="f0e6c4", tipo="negra")
    for x, y in [(-11 + i*5.5, -7 + j*7.5) for i in range(5) for j in range(2)]:
        with E.en(x, y, 7.1): E.pieza("campana", lambda e: (e.torno("lamparas", "metal_gris", [(.05, .35), (.10, .33), (.27, .06), (.29, 0), (.27, .01), (.09, .28)], suave=60), e.torno("lamparas", "luz_apagada", [(0, .03), (.24, .03)][::-1]), e.tubo("lamparas", "negro", [(0, 0, .35), (0, 0, 1.1)], .008, lados=4)))
    # vestidores, colchonetas, balones, conos, la mochila de Vale
    with E.en(-W/2, -7.6, 0, 90): kit.letrero_texto(E, 0, 0, 2.6, "VESTIDORES", ancho=1.9, alto=.32, fondo="1c3f73", tipo="negra"); kit.marco_puerta(E, 1.0); E.caja("puertas", "metal_gris", (1.0, .05, 2.1), (0, -.01, 1.05), bisel=.004); kit.extintor(E, 1.8, 0); kit.banca(E, -3.0, -.5, 0)
    [E.bloque_redondo("objetos", ("plastico_azul", "plastico_rojo")[k % 2], (2.0, 1.0, .08), (-14.9, 3.4, .09 + k*.085), .02, (0, 0, 90 + 3*k), seg=2) for k in range(5)]; E.bloque_redondo("objetos", "plastico_azul", (2.0, 1.0, .08), (-13.4, 1.2, .11), .02, (0, 0, 40), seg=2)
    with E.en(14.9, 4.2, .04, 0):
        [E.tubo("objetos", "metal_negro", [(a*.5, b*.3, .08), (a*.5, b*.3, 1.0)], .014) for a in (-1, 1) for b in (-1, 1)]; [E.tubo("objetos", "metal_negro", [(-.5, b*.3, z), (.5, b*.3, z)], .010, lados=5) for b in (-1, 1) for z in (.15, .5, .95)]; [balon(E, -.35 + (k % 3)*.34, 0, .28 + (k//3)*.36) for k in range(5)]
    [balon(E, x, y, .19) for x, y in ((-6, -6), (-3.1, -1), (2.4, -7.3), (5.6, .8), (9.3, -5.2), (12.8, 2.6))]; [E.torno("objetos", "plastico_naranja", [(.14, 0), (.14, .015), (.10, .02), (.02, .30), (0, .30)], (x, y, .07)) for x, y in ((-10, -11.0), (-9, -11.0), (-8, -11.2))]
    kit.mochila(E, 14.3, -7.4, .04, 40, "tela_azul"); [kit.mochila(E, x, y, z, a, m, tirada=True) for x, y, z, a, m in ((3.0, 7.2, .5, 20, "tela_roja"), (-7, 8.0, .94, 90, "tela_gris"))]; [E.torno("basura", "liquido_azul", [(0, 0), (.032, 0), (.034, .15), (.013, .19), (.013, .21)], (x, y, .11), (90, 0, a)) for x, y, a in ((1.2, -9.4, 40), (-12.2, 4.4, 100), (7.8, 5.6, 10))]; [kit.hoja_suelta(E, r.uniform(-13, 13), r.uniform(-10, 5), r.uniform(0, 360), z=.075) for _ in range(12)]
    kit.mancha(E, 10.8, -4.4, (1.9, 1.5), 20, z=.076, sem=0); kit.mancha(E, 13.4, -4.9, (3.2, .9), -8, tipo="arrastre", z=.0762, sem=1); kit.mancha(E, 6.0, -2.0, (1.4, 1.4), 60, tipo="salpicadura", z=.076, sem=2); [kit.mancha(E, x, y, t, a, mat="mugre", z=.0745, sem=k) for k, (x, y, t, a) in enumerate(((-7, -4, (3, 2.2), 0), (4, 2, (3.4, 2.4), 60), (-1, -8.6, (3, 2), 20)))]
    E.sombra(-W/2, -F/2, W/2, F/2, z=.0, px=900, dz=.0738)


def balon(E, x, y, z): E.esfera("balones", "plastico_naranja", .12, (x, y, z)); [E.tubo("balones", "negro", [(x + .1205*(math.cos(a)*u[0] + math.sin(a)*v[0]), y + .1205*(math.cos(a)*u[1] + math.sin(a)*v[1]), z + .1205*(math.cos(a)*u[2] + math.sin(a)*v[2])) for a in [k*math.pi/8 for k in range(16)]], .0022, lados=3, cerrado=True) for u, v in (((1, 0, 0), (0, 1, 0)), ((1, 0, 0), (0, 0, 1)), ((0, 1, 0), (0, 0, 1)))]


def marcador():
    from PIL import Image, ImageDraw
    im = Image.new("RGB", (380, 146), (12, 13, 15)); d = ImageDraw.Draw(im); f = R.fuente("maquina", 58); g = R.fuente("negra", 17)
    for x, t, n in ((80, "LOCAL", "42"), (300, "VISITA", "38")): d.text((x, 24), t, font=g, fill=(230, 226, 214), anchor="mm"); d.text((x, 84), n, font=f, fill=(235, 62, 40), anchor="mm")
    d.text((190, 60), "08:17", font=R.fuente("maquina", 40), fill=(240, 170, 40), anchor="mm"); d.text((190, 112), "PERIODO 3", font=g, fill=(230, 226, 214), anchor="mm"); return im


# ================================================================ estacionamiento
def camion(E, x, y, rot=0, z=0):
    """el camión azul de transporte, 42 asientos"""
    with E.en(x, y, z, rot):
        g = "camion"; L, w = 11.6, 2.5; m = "metal_azul"
        E.bloque_redondo(g, m, (L, w, 1.12), (0, 0, .96), .12, seg=2); E.bloque_redondo(g, m, (L - .06, w - .06, .46), (0, 0, 2.92), .20, seg=3); E.caja(g, "metal_blanco", (L - .2, w + .015, .16), (0, 0, 1.36), bisel=.004); E.caja(g, "metal_amarillo", (L - .2, w + .017, .05), (0, 0, 1.22), bisel=0); E.caja(g, "vidrio_oscuro", (L - .30, w - .10, 1.32), (0, 0, 2.12)); [E.caja(g, m, (.12, w - .04, 1.30), (-L/2 + .10 + k*1.27, 0, 2.12), bisel=.01) for k in range(9)]
        E.caja(g, "negro", (L - .4, w - .3, .35), (0, 0, .38)); [E.caja(g, "negro", (.22, w - .04, .30), (s*(L/2 + .0), 0, .55), bisel=.05) for s in (-1, 1)]; E.bloque_redondo(g, "vidrio_oscuro", (.08, w - .30, 1.35), (L/2 - .03, 0, 2.08), .035, seg=2); E.caja(g, "negro", (.05, w - .8, .28), (L/2 + .01, 0, 2.90), bisel=.01); E.rotulo(g, lambda: R.letrero("TRANSPORTE UNAS", 220, 34, "101112", "f0a62a", "maquina"), "ruta", 1.6, .24, (L/2 + .037, 0, 2.90), (90, 0, 90), mat="pantallas")
        for s in (-1, 1):
            E.bloque_redondo(g, "vidrio", (.06, .34, .20), (L/2 + .0, s*.92, .98), .03, seg=2); E.bloque_redondo(g, "luz_apagada", (.05, .28, .15), (L/2 - .0, s*.92, .98), .02, seg=2); E.caja(g, "plastico_rojo", (.05, .16, .42), (-L/2 - .0, s*1.05, 1.02), bisel=.01); E.tubo(g, "negro", [(L/2 - .1, s*1.2, 2.7), (L/2 + .22, s*1.42, 2.65), (L/2 + .22, s*1.42, 2.45)], .016, dobla=.08); E.bloque_redondo(g, "negro", (.08, .20, .36), (L/2 + .22, s*1.42, 2.26), .03, seg=2)
            for cx in (-3.55, 3.55):
                E.torno(g, "negro", [(.56, -.0), (.56, .02), (0, .02)], (cx, s*(w/2 - .01), .50), (-90*s, 0, 0)); E.torno(g, "goma", [(.28, -.14), (.44, -.15), (.49, -.12), (.50, 0), (.49, .12), (.44, .15), (.28, .14)], (cx, s*(w/2 - .13), .50), (-90*s, 0, 0), suave=60); E.torno(g, "aluminio", [(.28, .13), (.24, .06), (.12, .05), (.10, .14), (0, .15)], (cx, s*(w/2 - .13), .50), (-90*s, 0, 0), suave=60)
            E.rotulo(g, lambda: R.letrero("UNIVERSIDAD NEW AGE STORM", 420, 44, "2f5b8f", "f1efe6", "negra"), "costado", 5.2, .50, (0, s*(w/2 + .010), .98), (90, 0, 0 if s < 0 else 180))
        with E.en(L/2 - 1.15, -w/2 - .012): E.caja(g, "negro", (.96, .03, 2.25), (0, 0, 1.50), bisel=.01); E.caja(g, "vidrio_oscuro", (.38, .036, 2.0), (-.22, 0, 1.52)); E.caja(g, "vidrio_oscuro", (.38, .036, 2.0), (.22, 0, 1.52))
        [E.bloque_redondo(g, "metal_blanco", (1.5, 1.3, .16), (q, 0, 3.20), .05, seg=2) for q in (-2.6, 2.0)]; kit.mancha(E, -2.0, -w/2 - .0085, (1.9, .6), 0, tipo="arrastre", z=1.5, pared=True, sem=1)


def estacionamiento(E, W=60.0, F=40.0, solo=True):
    """Zona baja: coches abandonados con las puertas abiertas, la caseta con la pluma, la reja de la avenida doblada y el
    camión azul de transporte."""
    E.caja("terreno", "asfalto", (W, F, .12), (0, 0, -.06), sin="-z"); lin = lambda t, p, m="pintura_blanca", a=0: E.caja("lineas", m, (*t, .003), (*p, .0035), (0, 0, a), sin="-z -x +x -y +y", bisel=0)
    for s in (-1, 1):
        for i in range(19): lin((.12, 5.0), (-W/2 + 3 + i*3.0, s*(F/2 - 3.6))); lin((.12, 5.0), (-W/2 + 3 + i*3.0, s*3.9)) if 1 <= i < 18 else None
        lin((54.1, .12), (0, s*(F/2 - 1.15))); [E.bloque_redondo("topes", "concreto", (1.7, .16, .13), (-W/2 + 4.5 + i*3.0, s*(F/2 - 1.7), .06), .04, seg=2) for i in range(18)]
        for k in range(4): x = -21 + k*14; y = s*11.0; lin((1.7, .16), (x, y)); [lin((.75, .16), (x + s*-1*(-.62), y + q*.22), a=q*-s*38) for q in (-1, 1)]
    E.caja("camellon", "concreto", (W - 9, 2.0, .16), (0, 0, .08), bisel=.015, sin="-z"); E.caja("terreno", "pasto", (W - 9.5, 1.5, .03), (0, 0, .165), sin="-z"); [kit.arbol(E, -24 + k*8, 0, 5.4, sem=k, z=.12) for k in range(7)]; [kit.arbusto(E, -21.5 + k*4, .1*(k % 3 - 1), .14, sem=k) for k in range(12)]
    for a in ((-W/2 + .3, -F/2 + .3, -4.6, -F/2 + .3), (4.6, -F/2 + .3, W/2 - .3, -F/2 + .3), (-W/2 + .3, F/2 - .3, -W/2 + .3, -F/2 + .3), (W/2 - .3, -F/2 + .3, W/2 - .3, F/2 - .3)): reja(E, *a)
    # la reja corrediza, doblada hacia adentro (por aquí entraron los Corredores del estadio)
    with E.en(-4.4, -F/2 + .1, 0):
        dob = lambda x, z: -1.5*max(0, min(1, (x - 2.6)/3.0))*max(0, z - .5)/1.8*math.exp(-((x - 5.6)/2.6)**2)*-1; pz = lambda x, z: (x, dob(x, z), z - abs(dob(x, z))*.38)
        for z in (.12, 1.2, 2.3): E.tubo("reja_corrediza", "metal_negro", [pz(x*.55, z) for x in range(17)], .030, lados=6)
        [E.tubo("reja_corrediza", "metal_negro", [pz(x, z) for z in (.12, .8, 1.5, 2.3)], .016, lados=5, tapas=False) for x in np.linspace(0, 8.8, 37)]; E.caja("reja_corrediza", "acero", (10.5, .08, .03), (4.4, 0, .015))
        kit.mancha(E, 5.6, 1.6, (1.8, 1.4), 20, z=.010, sem=0); kit.mancha(E, 5.0, 4.6, (3.4, 1.0), 84, tipo="arrastre", z=.010, sem=1)
    with E.en(-7.6, -F/2 + 3.2):
        g = "caseta"; E.caja(g, "concreto", (3.0, 3.0, .16), (0, 0, .08), bisel=.015, sin="-z"); w = 2.3
        for rz in (0, 90, 180, 270):
            with E.en(rz=rz): E.caja(g, "fachada", (w, .10, 1.0), (0, -w/2 + .05, .66), bisel=.006); E.caja(g, "vidrio_oscuro", (w - .16, .02, 1.15), (0, -w/2 + .05, 1.74)); [E.caja(g, "metal_negro", (.09, .11, 1.2), (s*(w/2 - .05), -w/2 + .055, 1.75), bisel=.006) for s in (-1, 1)]; E.caja(g, "metal_negro", (w, .12, .08), (0, -w/2 + .05, 1.18), bisel=.006); E.caja(g, "fachada", (w, .10, .30), (0, -w/2 + .05, 2.46), bisel=.006)
        E.caja(g, "concreto", (3.1, 3.1, .16), (0, 0, 2.70), bisel=.02); kit.letrero_texto(E, 0, -w/2 - .0, 2.46, "ACCESO", ancho=1.3, alto=.24, fondo="1c3f73", tipo="negra"); E.caja(g, "metal_negro", (.9, .03, .06), (0, -w/2 - .06, 1.20))
        with E.en(2.3, 0): E.bloque_redondo("pluma", "metal_amarillo", (.40, .40, 1.05), (0, 0, .52), .03, seg=2); E.caja("pluma", "metal_negro", (.16, .5, .16), (0, 0, .95), bisel=.01); [E.caja("pluma", "pintura_roja" if k % 2 else "pintura_blanca", (.55, .05, .10), (.35 + k*.55, 0, 0), bisel=.006) for k in ()]; 
        with E.en(2.3, 0, .95, 0, ry=-24): [E.caja("pluma", "pintura_roja" if k % 2 else "pintura_blanca", (.60, .05, .11), (.30 + k*.60, 0, 0), bisel=.006) for k in range(8)]
    col = ("metal_rojo", "metal_gris", "metal_blanco", "metal_negro", "metal_azul", "metal_verde", "metal_blanco", "metal_gris"); r = random.Random(11)
    with E.burdo():
        lug = []
        for k in range(16): s = (-1, 1)[k % 2]; i = (k//2)*2 + r.randrange(2); i = min(i, 17); lug.append((-W/2 + 4.5 + i*3.0, s*(F/2 - 4.3), 90*s, k % 4 == 1, k))
        for k in range(8): s = (-1, 1)[k % 2]; lug.append((-W/2 + 7.5 + k*6.0, s*4.0, -90*s, k % 3 == 0, k + 3))
        for x, y, a, ab, k in lug:
            if y > 10 and -2 < x < 14: continue
            kit.auto(E, x + r.uniform(-.2, .2), y + r.uniform(-.3, .3), a + r.uniform(-4, 4), col[k % 8], ab)
        kit.auto(E, 12.5, -11.4, 28, "metal_gris", True); kit.auto(E, 15.8, -9.6, 196, "metal_rojo", False); kit.auto(E, -3.6, -12.4, 74, "metal_blanco", True)
    camion(E, 6.0, 12.2, 184); [kit.poste_luz(E, x, y, 8.0, camara=x == 0, rot=0 if x < 0 else 180) for x, y in ((-26, -.0), (0, .3), (25.2, 0))]; [kit.poste_luz(E, x, s*(F/2 - .8), 8.0, rot=-90*s) for x in (-20, 20) for s in (-1, 1)]
    with E.en(-W/2 + 5, -F/2 + .2): [E.tubo("letreros", "metal_negro", [(s*1.2, 0, 0), (s*1.2, 0, 3.4)], .04) for s in (-1, 1)]; E.caja("letreros", "metal_negro", (3.0, .06, 1.0), (0, 0, 3.4), bisel=.01); [kit.letrero_texto(E, 0, .035 if a else -.035, 3.4, "ESTACIONAMIENTO", rot=a, ancho=2.8, alto=.84, fondo="1c3f73", tipo="negra") for a in (0, 180)]
    [suelo_calca(E, "aceite" if k % 3 else "mugre", r.uniform(-26, 26), r.choice((-1, 1))*r.uniform(8, 14), (2.0, 1.6) if k % 3 else (5, 4), r.uniform(0, 180), .0085, k) for k in range(12)]; [suelo_calca(E, "llanta", 10 + q, -13.6, (.5, 7), 24, .009, 0) for q in (0, 1.5)]; [suelo_calca(E, "hojas", -24 + k*8, 2.4*(1 if k % 2 else -1), (3.4, 2.8), k*50, .0095, k) for k in range(7)]
    interiores.vidrios(E, 11, 14, -13.5, -12, 14); interiores.vidrios(E, -5, -3, -14.5, -13.4, 12, 5); [kit.hoja_suelta(E, r.uniform(-25, 25), r.uniform(-15, 15), r.uniform(0, 360), z=.012) for _ in range(12)]; [kit.mochila(E, x, y, .005, a, m, tirada=True) for x, y, a, m in ((9.6, -9.6, 30, "tela_azul"), (-1.4, -10.4, 100, "tela_roja"))]; lugares.zapato(E, 1.2, -13.8, 80, z=.006); kit.bote_basura(E, -11, -F/2 + 2.4, 20, tirado=True)
    if solo: E.sombra(-W/2, -F/2, W/2, F/2, px=1024, dz=.0075)


# ================================================================ entrada del estadio
def entrada_estadio(E):
    """El día de la inauguración de los Juegos Interuniversitarios: el arco azul, taquillas, torniquetes, vallas, lonas y la
    tribuna del estadio al fondo."""
    W, F = 44.0, 34.0; r = random.Random(21); E.caja("terreno", "concreto", (W, F, .12), (0, 0, -.06), sin="-z"); E.caja("terreno", "adoquin", (14, F - .2, .03), (0, 0, 0), sin="-z"); az = "metal_azul"
    # arco: dos torres con zócalo y una viga curva con armadura
    for s in (-1, 1):
        x = s*7.6; E.caja("arco", "concreto_oscuro", (2.5, 2.0, .8), (x, 0, .4), bisel=.03, sin="-z"); E.caja("arco", "concreto", (2.1, 1.6, 6.2), (x, 0, 3.9), bisel=.03); [E.caja("arco", az, (2.16, 1.66, .16), (x, 0, z), bisel=.01) for z in (2.2, 4.1, 6.0)]; E.caja("arco", az, (2.3, 1.8, .9), (x, 0, 7.35), bisel=.03)
        for a in (0, 180):
            with E.en(x, 0, 0, a): lona(E, 0, -.90, 4.05, 1.55, 3.2, "JUEGOS\nINTER\nUNIVER\nSITARIOS", "8d1f1a" if s < 0 else "1c3f73", 3)
    n = 20; an = [math.pi*(.0 + k/n) for k in range(n + 1)]; ext = [(-8.75*math.cos(a), 7.7 + 3.1*math.sin(a)) for a in an]; inn = [(-6.7*math.cos(a), 7.7 + 1.75*math.sin(a)) for a in an]
    for y in (-.75, .75): E.tubo("arco", "metal_blanco", [(x, y, z) for x, z in inn], .07, lados=8)
    E.hoja("arco", az, lambda u, v: ((-8.75*math.cos(math.pi*u)), (v - .5)*1.9, 7.7 + 3.1*math.sin(math.pi*u)), 28, 2, .10); E.hoja("arco", az, lambda u, v: ((-6.7*math.cos(math.pi*(1 - u))), (v - .5)*1.7, 7.7 + 1.75*math.sin(math.pi*u)), 28, 2, .06)
    for sy in (-1, 1):
        for i in range(n):
            V = np.array([(ext[i][0], sy*.84, ext[i][1]), (ext[i + 1][0], sy*.84, ext[i + 1][1]), (inn[i + 1][0], sy*.84, inn[i + 1][1]), (inn[i][0], sy*.84, inn[i][1])]); E._pon("arco", "metal_blanco" if i % 2 else az, V, np.tile((0., sy, 0), (4, 1)), [(0, 1, 2), (0, 2, 3)]) if i % 2 == 0 else E._pon("arco", az, V, np.tile((0., sy, 0), (4, 1)), [(0, 1, 2), (0, 2, 3)])
    E.caja("arco", "metal_blanco", (13.4, 1.0, 1.35), (0, 0, 7.05), bisel=.03); [E.caja("arco", az, (13.5, 1.06, .10), (0, 0, z), bisel=.01) for z in (6.40, 7.72)]; E.rotulo("arco", lambda: R.letrero("ESTADIO DE ZAMBURGO", 900, 92, "eef0ee", "1c3f73", "negra", margen=.05), "estadio", 11.8, 1.14, (0, -.512, 7.05)); E.rotulo("arco", lambda: R.letrero("ESTADIO DE ZAMBURGO", 900, 92, "eef0ee", "1c3f73", "negra", margen=.05), "estadio", 11.8, 1.14, (0, .512, 7.05), (90, 0, 180)); [E.torno("arco", "luz_apagada", [(0, .10), (.05, .08), (.08, 0)][::-1], (-6.2 + k*1.38, -.54, 6.30), (180, 0, 0)) for k in range(10)]
    [kit.camara(E, s*6.5, -.8, 5.6, 0) for s in (-1, 1)]
    # torniquetes con techo de lona, taquillas y vallas
    for k in range(8):
        with E.en(-5.6 + k*1.6, 2.6): E.pieza("torniquete", torniquete)
    [E.tubo("torniquetes", "metal_negro", [(x, y, 0), (x, y, 2.75)], .04) for x in (-6.6, -2.2, 2.2, 6.6) for y in (1.6, 3.6)]; E.hoja("torniquetes", "tela_azul", lambda u, v: ((u - .5)*14.0, 2.6 + (v - .5)*2.7, 2.78 + .42*math.sin(math.pi*v) - .05*abs(math.sin(u*math.pi*3))), 18, 8, .02); [kit.letrero_texto(E, -5.6 + k*3.7, 1.22, 2.62, f"PUERTA {k + 1}", ancho=1.3, alto=.26, fondo="1c3f73", tipo="negra") for k in range(4)]
    for s in (-1, 1): taquilla(E, s*13.2, -4.2, 0, s)
    def valla(e): e.tubo("vallas", "metal_gris", [(-1.05, 0, .16), (-1.05, 0, 1.08), (1.05, 0, 1.08), (1.05, 0, .16)], .020, dobla=.12); e.tubo("vallas", "metal_gris", [(-1.05, 0, .22), (1.05, 0, .22)], .016); [e.tubo("vallas", "metal_gris", [(-.9 + k*.15, 0, .22), (-.9 + k*.15, 0, 1.07)], .007, lados=5, tapas=False) for k in range(13)]; [e.caja("vallas", "metal_gris", (.05, .62, .02), (q*.95, 0, .02)) for q in (-1, 1)]; [e.tubo("vallas", "metal_gris", [(q*.95, 0, .02), (q*.95, 0, .25)], .016) for q in (-1, 1)]
    for s in (-1, 1):
        for k in range(5):
            with E.en(s*4.4 if k else s*4.7, -13.6 + k*2.25, 0, 90 + (0 if k else s*24)): E.pieza("valla", valla)
        for k in range(4):
            with E.en(s*(9.9 + k*2.2), 2.6, 0, 0): E.pieza("valla", valla)
    for x, y, a in ((1.9, -9.6, 30), (-1.2, -5.0, 80)):
        with E.en(x, y, .32, a, rx=84): E.pieza("valla", valla)
    for x in (-19.6, -16.4, 16.4, 19.6): lona_asta(E, x, 7.2, ("8d1f1a", "1c3f73")[int(x) % 2], ("JUEGOS", "2026")[int(abs(x)) % 2])
    # tribuna al fondo
    with E.en(0, F/2 - 4.2): tribuna(E, W - .6)
    [reflector(E, x, y, a) for x, y, a in ((-19.8, -13.6, 45), (19.8, -13.6, 135))]
    # mesa de registro, conos, basura, globos y confeti de la inauguración
    with E.en(-9.0, -10.4, 0, 20): lugares.mesa(E, 2.2, .8, .74, "madera_clara"); E.hoja("objetos", "tela_azul", lambda u, v: ((u - .5)*2.24, -.42 - .03*math.sin(u*30)*(1 - v), .10 + .66*v), 24, 2, .01); E.rotulo("objetos", lambda: R.letrero("REGISTRO", 200, 60, "33507e", "f1efe6", "negra"), "registro", 1.0, .30, (0, -.475, .48)); [E.rotulo("objetos", lambda k=k: R.hoja(k), f"hoja{k}", .21, .28, (-.6 + k*.3, 0, .7415), (0, 0, k*20)) for k in range(4)]; kit.silla(E, .4, .8, 10, tirada=False); kit.silla(E, -.7, 1.0, 40, tirada=True)
    [E.torno("objetos", "plastico_naranja", [(.19, 0), (.19, .03), (.14, .035), (.03, .68), (0, .68)], (x, y, 0)) for x, y in ((-3.2, -14.6), (3.2, -14.6), (8.8, -12.4), (10.4, -13.2))]; [kit.bote_basura(E, x, y, a, tirado=t) for x, y, a, t in ((9.8, -1.6, 0, False), (-9.6, -1.4, 40, True))]
    [kit.hoja_suelta(E, r.uniform(-12, 12), r.uniform(-15, 1), r.uniform(0, 360), z=.018) for _ in range(34)]
    E.rotulo("confeti", confeti, "confeti", 9, 9, (-2, -5.5, .0195), (0, 0, 10), mat="hojarasca"); E.rotulo("confeti", confeti, "confeti", 9, 9, (5.5, -10, .0194), (0, 0, 130), mat="hojarasca"); E.rotulo("confeti", confeti, "confeti", 8, 8, (-9, -11.5, .0194), (0, 0, 60), mat="hojarasca")
    [kit.mochila(E, x, y, .016, a, m, tirada=True) for x, y, a, m in ((2.8, -6.6, 30, "tela_roja"), (-2.8, -10.8, 140, "tela_azul"), (6.6, -4.2, 80, "tela_negra"))]; [lugares.zapato(E, x, y, a, z=.016) for x, y, a in ((.4, -8.2, 20), (-1.9, -7.4, 130))]; kit.mancha(E, .9, -3.6, (1.7, 1.3), 10, z=.020, sem=0); kit.mancha(E, 1.6, -6.4, (3.2, .9), 100, tipo="arrastre", z=.020, sem=1); [suelo_calca(E, "mugre", x, y, (5, 4), a, .0178, k) for k, (x, y, a) in enumerate(((-12, -8, 0), (11, -8, 50), (0, 6, 20)))]; [kit.arbusto(E, s*(17 + k*1.3), -.6, 0, sem=k) for s in (-1, 1) for k in range(4)]
    E.sombra(-W/2, -F/2, W/2, F/2, px=1000, dz=.0168)


def confeti():
    from PIL import Image, ImageDraw
    r = random.Random(3); im = Image.new("RGBA", (512, 512), (0, 0, 0, 0)); d = ImageDraw.Draw(im); c = ((30, 80, 160), (180, 40, 35), (230, 180, 40), (238, 238, 230), (60, 140, 80))
    for _ in range(420): x, y = min(500, max(8, r.gauss(256, 105))), min(500, max(8, r.gauss(256, 105))); a = r.uniform(0, 3.1); q = r.uniform(2, 3.6); u, v = math.cos(a)*q, math.sin(a)*q; d.polygon([(x - u - v, y - v + u), (x + u - v, y + v + u), (x + u + v, y + v - u), (x - u + v, y - v - u)], fill=(*r.choice(c), 255))
    return im


def lona(E, x, y, z, w, h, txt, fondo, sem=0): E.hoja("lonas", "tela_gris", lambda u, v: (x + (u - .5)*w, y + .012 + .02*math.sin(u*9 + v*4), z + (v - .5)*h), 6, 8, .01) if False else None; E.caja("lonas", "metal_negro", (w + .08, .03, .04), (x, y + .02, z + h/2 + .02)); E.caja("lonas", "metal_negro", (w + .08, .03, .04), (x, y + .02, z - h/2 - .02)); E.rotulo("lonas", lambda: R.cartel(txt, "ZAMBURGO 2026", fondo, sem=sem, w=220, h=int(220*h/w)), f"lona{fondo}{txt[:3]}", w, h, (x, y, z))


def lona_asta(E, x, y, fondo, txt):
    with E.en(x, y, 0, 0): E.torno("lonas", "metal_blanco", [(.16, 0), (.16, .04), (.06, .06), (.045, 6.4), (0, 6.45)], lados=10); [E.tubo("lonas", "metal_blanco", [(0, 0, z), (1.15, 0, z)], .018) for z in (6.2, 3.0)]; [E.rotulo("lonas", lambda: R.cartel("JUEGOS\nINTER-\nUNIS" if fondo[0] == "8" else "ZAM\nBURGO", "2026", fondo, sem=5, w=150, h=430), f"pendon{fondo}", 1.05, 3.1, (.60, -.0 - .006*(1 if a == 0 else -1), 4.6), (90, 0, a)) for a in (0, 180)]


def torniquete(E): g = "torniquetes"; E.bloque_redondo(g, "acero", (.28, 1.15, .95), (0, 0, .50), .04, seg=2); E.caja(g, "metal_negro", (.30, 1.17, .06), (0, 0, .05)); E.caja(g, "metal_azul", (.29, .40, .03), (0, -.30, .985), bisel=.008); E.caja(g, "luz_verde", (.10, .10, .006), (0, -.34, 1.003)); E.cilindro(g, "metal_negro", .07, .10, (.17, .05, .82), (0, 90, 0)); [E.tubo(g, "cromo", [(.20, .05, .82), (.20 + .48*math.cos(b), .05 + .30*math.cos(a) , .82 + .42*math.sin(a))], .017) for a, b in ((0, .1), (2.09, .5), (4.19, .5))]


def taquilla(E, x, y, rot, s):
    with E.en(x, y, 0, rot):
        g = "taquillas"; w, f, h = 4.2, 2.8, 2.7; E.caja(g, "concreto", (w + .5, f + .5, .15), (0, 0, .075), bisel=.015, sin="-z")
        for a, b, rz, L in ((0, -f/2, 0, w), (0, f/2, 180, w), (-w/2, 0, -90, f), (w/2, 0, 90, f)):
            with E.en(a, b, .15, rz): E.caja(g, "fachada", (L, .10, h), (0, .05, h/2), sin="+y -z"); E.caja(g, "metal_azul", (L + .02, .11, .55), (0, .05, .28), sin="+y -z"); kit.chorreo(E, 0, h - .1, L*.8, 1.5, sem=int(abs(rz)) % 3, fuerza=.3)
        with E.en(0, -f/2, .15):
            for q in (-1.1, 1.1): E.caja(g, "metal_negro", (1.3, .08, 1.15), (q, -.0, 1.55), bisel=.01); E.caja(g, "vidrio_oscuro", (1.16, .04, 1.0), (q, -.03, 1.56)); E.caja(g, "acero", (1.5, .34, .04), (q, -.14, .98), bisel=.01); E.torno(g, "aluminio", [(.08, 0), (.085, .01), (.10, 0)], (q, -.052, 1.45), (90, 0, 0)); E.rotulo(g, lambda: R.letrero("CERRADO" if s > 0 else "GENERAL\nENTRADA LIBRE", 130, 60, "efece0", "8d1f1a", "negra"), f"taq{s}", .48, .22, (q, -.0535, 1.86))
            kit.letrero_texto(E, 0, -.0, 2.42, "TAQUILLA", ancho=2.4, alto=.42, fondo="1c3f73", tipo="negra")
        with E.en(0, 0, h + .15): E.caja(g, "metal_azul", (w + .9, f + 1.0, .14), (0, -.15, .07), bisel=.02)
        with E.en(0, -.15, h + .50, rx=4): lamina_acanalada(E, g, "metal_azul", w + .9, f + 1.2, .4, .05); E.caja(g, "metal_negro", (w + .5, f + .7, .28), (0, 0, -.18), sin="+z -z")
        with E.en(1.2*s, f/2 + .0, .15, 180): kit.marco_puerta(E, .9); E.caja(g, "metal_gris", (.9, .05, 2.05), (0, -.0, 1.02), bisel=.004)


def reflector(E, x, y, rot):
    with E.en(x, y, 0, rot): E.torno("postes", "metal_gris", [(.0, 0), (.45, 0), (.45, .35), (.20, .38), (.10, 13.6), (0, 13.7)], lados=12); E.caja("postes", "metal_gris", (.10, 3.0, .10), (.1, 0, 13.0)); E.caja("postes", "metal_gris", (.10, 3.0, .10), (.1, 0, 12.1)); [(E.bloque_redondo("postes", "metal_negro", (.16, .52, .42), (.24, -1.2 + k*.8, z), .05, (0, 22, 0), seg=2), E.caja("postes", "luz_apagada", (.012, .42, .32), (.325, -1.2 + k*.8, z - .035), (0, 22, 0))) for k in range(4) for z in (13.0, 12.1)]


def tribuna(E, L):
    """frente del estadio: costillas de concreto, faldón azul, rampas y las gradas asomando"""
    n = int(L/4.3); p = L/n
    def costilla(e): e.extrusion("tribuna", "concreto", [(-.6, 0), (.9, 0), (.9, 4.2), (-2.6, 7.2), (-3.0, 7.2), (-3.0, 6.4), (-.6, 3.6)], .42, (0, 0, 0), (90, 0, 90), bisel=.03)
    for k in range(n + 1):
        with E.en(-L/2 + k*p, 0, 0, 0): E.pieza("costilla", costilla)
    with E.en(0, .9): E.caja("tribuna", "concreto", (L, .2, 3.4), (0, .1, 1.7), sin="+y -z"); E.caja("tribuna", "oscuro", (4.0, .02, 3.0), (0, -.012, 1.5), sin="+y"); [E.caja("tribuna", "metal_azul", (.22, .16, 3.1), (s*2.1, -.04, 1.55), bisel=.01) for s in (-1, 1)]; E.caja("tribuna", "metal_azul", (4.4, .16, .30), (0, -.04, 3.14), bisel=.01); [kit.chorreo(E, -L/2 + 3 + k*5.6, 3.35, 3.2, 2.4, sem=k % 3, fuerza=.5) for k in range(7)]; [kit.letrero_texto(E, q, -.02, 2.5, t, ancho=1.9, alto=.4, fondo="1c3f73", tipo="negra") for q, t in ((-10.6, "ZONA A"), (10.6, "ZONA B"))]
    E.hoja("tribuna", "metal_azul", lambda u, v: ((u - .5)*(L + .3), -3.05, 6.35 + 1.15*v), max(4, n), 1, .10); E.caja("tribuna", "metal_blanco", (L + .3, .05, .10), (0, -3.10, 7.42)); E.caja("tribuna", "concreto_oscuro", (L, 3.9, .12), (0, -1.0, 5.3), (-39, 0, 0)); kit.letrero_texto(E, 0, -3.11, 6.90, "JUEGOS INTERUNIVERSITARIOS · INAUGURACIÓN", ancho=16, alto=.80, fondo="eef0ee", letra="8d1f1a", tipo="negra", marco="metal_blanco")
    for k in range(7): E.caja("tribuna", "concreto", (L, .72, .36), (0, -2.55 + k*.70, 7.0 + (-k)*.0 + .0 - k*.36 + 0), sin="-z") if False else None
    [E.tubo("tribuna", "metal_blanco", [(x, -2.8, 7.4), (x, -2.8, 8.4)], .03) for x in np.linspace(-L/2 + .3, L/2 - .3, 15)]; [E.tubo("tribuna", "metal_blanco", [(-L/2 + .3, -2.8, z), (L/2 - .3, -2.8, z)], .026) for z in (7.95, 8.4)]


# ================================================================ campus
ZB = -3.0


def nave(E, W, F, H, letrero, pared="fachada"):
    """cafetería y biblioteca vistas por fuera (el interior va en su propio modelo)"""
    for a, b, rz, L in ((0, -F/2, 0, W), (0, F/2, 180, W), (-W/2, 0, -90, F), (W/2, 0, 90, F)):
        with E.en(a, b, 0, rz):
            E.caja("fachada", pared, (L, .2, 1.0), (0, .10, .5), sin="+y -z"); E.caja("fachada", pared, (L, .2, H - 2.8 + .7), (0, .10, (H + .7 + 2.8)/2), sin="+y"); E.caja("fachada", "concreto_oscuro", (L, .06, .4), (0, -.02, .2), sin="+y -z"); n = round((L - .8)/1.87); w = (L - .8)/n; [E.caja("fachada", "metal_negro", (.45, .4, H + .75), (s*L/2, .02, (H + .75)/2), sin="-z", bisel=.02) for s in (-1, 1)]
            for i in range(n):
                if rz == 0 and abs(-L/2 + .4 + w*(i + .5)) < 1.2: continue
                with E.en(-L/2 + .4 + w*(i + .5), .10, 1.0): E.pieza(f"mod{round(w*100)}_{(i*7) % 4 if (i*7) % 4 != 2 else 0}", lambda e, k=(i*7) % 4 if (i*7) % 4 != 2 else 0, w=w: _ventana_mod(e, w, k))
            if rz == 0: E.caja("puertas", "vidrio_oscuro", (2.2, .10, 2.7), (0, .02, 1.35)); [E.caja("puertas", "metal_negro", (.08, .16, 2.75), (s*1.1, 0, 1.38)) for s in (-1, 0, 1)]; E.caja("fachada", "concreto", (4.6, 2.0, .18), (0, -.9, 3.05), bisel=.02); kit.letrero_texto(E, 0, -.05, H + .25, letrero, ancho=5.0, alto=.62, fondo="1c3f73", tipo="negra", marco="metal_negro")
    E.caja("techo_losa", "azotea", (W, F, .15), (0, 0, H + .2), sin="-z"); [E.caja("techo_pretil", "concreto", t, (*p, H + .74), bisel=.02) for t, p in (((W + .1, .3, .1), (0, -F/2 + .1)), ((W + .1, .3, .1), (0, F/2 - .1)), ((.3, F, .1), (-W/2 + .1, 0)), ((.3, F, .1), (W/2 - .1, 0)))]; [E.bloque_redondo("techo_equipos", "metal_blanco", (1.6, 1.0, .9), (x, 1.5, H + .75), .04, seg=2) for x in (-4, 3)]


def campus(E):
    """Todo junto, como en el mapa del juego. La fachada sur del edificio en y = 0; zona baja al oriente (z = -3)."""
    E.paso = 4.0; E.junta = True
    with E.burdo():
        E.caja("terreno", "pasto", (152, 190, .1), (-19, -32, -.17), sin="-z"); E.caja("terreno", "concreto_oscuro", (73, 150, .1), (93.5, -40, ZB - .17), sin="-z"); E.caja("terreno", "concreto", (.6, 150, 3.2), (57, -40, ZB/2 - .1)); [E.tubo("barandal", "metal_negro", [(57, -115, z), (57, 35, z)], .04) for z in (.5, 1.0)]
        for k in range(38):
            with E.en(57, -114.5 + k*4.0): E.pieza("poste_bar", lambda e: e.tubo("barandal", "metal_negro", [(0, 0, 0), (0, 0, 1.0)], .035))
        E.caja("terreno", "asfalto", (226, 16, .1), (17.5, -135, -.15), sin="-z"); [E.caja("terreno", "concreto", (226, 2.4, .22), (17.5, y, -.10), sin="-z") for y in (-125.8, -144.2)]
        def raya(e): e.caja("lineas", "pintura_amarilla", (4.0, .22, .01), (0, 0, -.092), sin="-z -x +x -y +y")
        for k in range(28):
            with E.en(-91 + k*8, -135): E.pieza("raya", raya)
        for x0, y0, x1, y1 in ((-60, -15, -32, -15), (-52, 14, -40, 14), (-60, -15, -60, 14), (0, 29.5, 0, 46), (39, 8, 57, 8), (0, -72, 0, -125)): L = math.hypot(x1 - x0, y1 - y0); E.caja("terreno", "adoquin", (4.0 if x0 == x1 else L, L if x0 == x1 else 4.0, .06), ((x0 + x1)/2, (y0 + y1)/2, -.11), sin="-z")
        fachada_edificio(E); E.caja("terreno", "concreto", (84, 38, .1), (2.6, 10.6, -.05), sin="-z"); explanada(E, solo=False)
        with E.en(82, -40, 0, -90): talleres(E, suelto=False, exterior=True);
        with E.en(82, -40, 0, -90):
            with E.en(0, -7.26, -3 + 4.12): cortina_metalica(E)
        with E.en(92, -88, ZB): estacionamiento(E, solo=False)
        with E.en(-72, -32): gimnasio(E, exterior=True)
        with E.en(-46, 14, 0, 90): nave(E, 16, 12, 3.6, "CAFETERÍA")
        with E.en(-6, 52, 0, 0): nave(E, 18, 12, 3.8, "BIBLIOTECA")
        r = random.Random(12)
        for k in range(46):
            x, y = r.uniform(-92, 52), r.uniform(-122, 58)
            if (-40 < x < 46 and -78 < y < 34) or (-93 < x < -52 and -48 < y < -16) or (-56 < x < -34 and 2 < y < 26) or (-20 < x < 8 and 38 < y < 62) or abs(x) < 4 and y < -70 or abs(y + 15) < 4 or abs(x + 60) < 4: continue
            kit.arbol(E, x, y, r.uniform(5, 8), sem=k, z=-.12)
        reja(E, -94, -123, -7, -123, z=-.1, paso=6); reja(E, 7, -123, 56, -123, z=-.1, paso=6)
    E.sombra(-95, -127, 57, 63, z=-.12, px=1024, dz=.075); E.sombra(57.4, -115, 130, 35, z=ZB, px=640, dz=.02)
