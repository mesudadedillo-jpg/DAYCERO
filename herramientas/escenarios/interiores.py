"""Planta baja y segundo piso: laboratorios, vestíbulo, escaleras, biblioteca y cafetería."""
import math, random
import numpy as np
import kit, rotulos as R, lugares
from kit import ALTO_SALON
from lugares import muro, GRUESO, mesa, contacto


# ================================================================ laboratorio 203
def banco_lab(E):
    f = "bancos"; E.torno(f, "negro", [(0, .665), (.155, .665), (.175, .675), (.178, .70), (.165, .715), (0, .718)], suave=60); E.cilindro(f, "cromo", .016, .40, (0, 0, .47)); E.cilindro(f, "cromo", .026, .22, (0, 0, .17)); E.tubo(f, "cromo", [(.17*math.cos(a), .17*math.sin(a), .27) for a in [k*math.pi/8 for k in range(16)]], .009, lados=5, cerrado=True); [E.tubo(f, "cromo", [(0, 0, .27), (.17*math.cos(a), .17*math.sin(a), .27)], .006, lados=4, tapas=False) for a in (0, 2.09, 4.19)]
    for k in range(5): a = k*1.2566; E.tubo(f, "metal_negro", [(.02*math.cos(a), .02*math.sin(a), .085), (.23*math.cos(a), .23*math.sin(a), .055)], .015, lados=5); E.torno(f, "goma", [(0, -.012), (.022, -.012), (.026, 0), (.022, .012), (0, .012)], (.23*math.cos(a), .23*math.sin(a), .027), (90, 0, math.degrees(a)), lados=8)


def vaso(E, x, y, z, k=0, grupo="cristaleria"):
    li = ("liquido_azul", "liquido_verde", "liquido_ambar", None)[k % 4]; t = k % 5
    with E.en(x, y, z):
        if t in (0, 3): E.torno(grupo, "vidrio", [(0, 0), (.040, 0), (.045, .008), (.045, .115), (.049, .12)]); li and E.torno(grupo, li, [(.041, .004), (.042, .055), (0, .055)])
        elif t == 1: E.torno(grupo, "vidrio", [(0, 0), (.046, 0), (.05, .01), (.016, .095), (.016, .125), (.021, .13)], suave=70); li and E.torno(grupo, li, [(.046, .004), (.033, .045), (0, .045)])
        elif t == 2: E.torno(grupo, "vidrio", [(0, .002), (.03, .008), (.046, .045), (.03, .083), (.013, .095), (.013, .17), (.017, .175)], suave=80); li and E.torno(grupo, li, [(0, .005), (.028, .012), (.042, .042), (0, .043)], suave=80)
        else:
            for j in range(5): E.torno(grupo, "vidrio", [(0, .02), (.008, .025), (.008, .13)], (-.06 + j*.03, 0, 0), lados=6); E.cilindro(grupo, ("plastico_rojo", "plastico_azul")[j % 2], .009, .015, (-.06 + j*.03, 0, .135), lados=6)
            [E.caja(grupo, "madera_clara", (.17, .05, .008), (0, 0, q), bisel=.002) for q in (.012, .085)]; [E.caja(grupo, "madera_clara", (.008, .05, .10), (s*.085, 0, .055)) for s in (-1, 1)]


def mesa_lab(E, L=6.4, sem=0):
    g = "mesas"; r = random.Random(sem)
    E.caja(g, "metal_blanco", (L, 1.10, .74), (0, 0, .49), bisel=.01, sin="-z +z"); E.caja(g, "metal_negro", (L - .1, 1.0, .12), (0, 0, .06), sin="+z -z"); E.caja(g, "cubierta_negra", (L + .2, 1.34, .04), (0, 0, .88), bisel=.010)
    n = int(L/.8)
    for s in (-1, 1):
        for k in range(n):
            x = -L/2 + (k + .5)*L/n
            if k % 3 == 1: [(E.caja(g, "metal_blanco", (L/n - .03, .016, .20), (x, s*.557, .25 + j*.215), bisel=.004), E.tubo(g, "cromo", [(x - .07, s*.565, .29 + j*.215), (x - .07, s*.59, .29 + j*.215), (x + .07, s*.59, .29 + j*.215), (x + .07, s*.565, .29 + j*.215)], .005, lados=5)) for j in range(3)]
            else: [(E.caja(g, "metal_blanco", (L/n/2 - .02, .016, .64), (x + q*L/n/4, s*.557, .49), bisel=.004), E.caja(g, "cromo", (.012, .02, .12), (x + q*.035, s*.572, .66), bisel=.003)) for q in (-1, 1)]
    for s in (-1, 0, 1): E.caja(g, "acero", (.05, .05, .52), (s*(L/2 - .1), 0, 1.16), bisel=.004)
    for z in (1.16, 1.41): E.caja(g, "vidrio_esmerilado", (L - .1, .30, .010), (0, 0, z)); [E.caja(g, "acero", (L - .1, .012, .022), (0, q*.155, z), bisel=0) for q in (-1, 1)]
    for k in range(int(L/.42)):
        x = -L/2 + .3 + k*.42; r.random() < .85 and vaso(E, x, r.uniform(-.06, .06), 1.166, r.randrange(20)); r.random() < .7 and frasco(E, x + .1, r.uniform(-.05, .05), 1.416, r.randrange(12))
    for x in (-L*.36, L*.36):         # tarja con llave de laboratorio y tomas de gas
        E.caja(g, "acero", (.46, .36, .006), (x, .40, .903), bisel=.002); E.caja(g, "oscuro", (.40, .30, .004), (x, .40, .9065), sin="-z"); E.tubo(g, "metal_verde", [(x, .20, .90), (x, .20, 1.10), (x, .34, 1.12), (x, .36, 1.02)], .012, dobla=.06); E.caja(g, "plastico_azul", (.05, .012, .012), (x, .19, 1.02))
    for x in (-L*.18, 0, L*.18):
        for s in (-1, 1): E.torno(g, "plastico_amarillo", [(.022, .90), (.018, .93), (.010, .95), (.010, .97)], (x, s*.24, 0)); E.tubo(g, "cromo", [(x, s*.24, .96), (x, s*.31, .97)], .007, lados=5); E.caja(g, "plastico_amarillo", (.035, .008, .012), (x, s*.24, .985))


def frasco(E, x, y, z, k=0, grupo="cristaleria"):
    m = ("liquido_ambar", "plastico_blanco", "plastico_azul", "plastico_naranja")[k % 4]
    with E.en(x, y, z, k*41): E.torno(grupo, m, [(0, 0), (.036, 0), (.040, .006), (.040, .10), (.030, .118), (.018, .125), (.018, .135)], suave=60); E.cilindro(grupo, "negro" if k % 2 else "plastico_blanco", .022, .022, (0, 0, .146)); E.torno(grupo, "papel", [(.0406, .025), (.0406, .085)], vuelta=210, lados=8)


def microscopio(E, x, y, z, rot=0):
    g = "equipo"
    with E.en(x, y, z, rot): E.bloque_redondo(g, "plastico_blanco", (.18, .24, .04), (0, 0, .02), .012, seg=2); E.tubo(g, "plastico_blanco", [(0, .09, .03), (0, .11, .20), (0, .05, .31), (0, -.02, .33)], .024, dobla=.08); E.caja(g, "negro", (.14, .13, .014), (0, -.02, .13), bisel=.004); E.cilindro(g, "negro", .026, .12, (0, -.06, .33), (32, 0, 0)); [E.cilindro(g, "negro", .017, .07, (s*.028, -.115, .41), (32, 0, 0)) for s in (-1, 1)]; E.cilindro(g, "cromo", .024, .03, (0, -.01, .27)); E.cilindro(g, "cromo", .010, .07, (0, -.02, .225), (8, 0, 0)); [E.cilindro(g, "negro", .024, .025, (s*.045, .10, .10), (0, 90, 0)) for s in (-1, 1)]


def refrigerador(E, k=0):
    g = "refris"; r = random.Random(k); w, d, h = .92, .78, 2.0
    [E.caja(g, "metal_blanco", (.05, d, h), (s*(w/2 - .025), 0, h/2 + .05), bisel=.008) for s in (-1, 1)]; E.caja(g, "metal_blanco", (w, .04, h), (0, d/2 - .02, h/2 + .05)); [E.caja(g, "metal_blanco", (w, d, t), (0, 0, z), bisel=.008) for z, t in ((.17, .24), (h - .03, .16))]; E.caja(g, "metal_negro", (w - .06, d - .08, .05), (0, 0, .025)); E.caja(g, "luz", (w - .16, .02, .02), (0, -d/2 + .12, h - .125))
    for j, z in enumerate((.36, .74, 1.12, 1.50)):
        E.caja(g, "acero", (w - .11, d - .14, .010), (0, .02, z), bisel=0); [frasco(E, -.34 + q*.115, r.uniform(-.24, -.10), z + .006, r.randrange(16), g) for q in range(7) if r.random() < .8]; r.random() < .7 and E.caja(g, "plastico_blanco", (.22, .16, .12), (.15, .12, z + .066), bisel=.01)
    with E.en(0, -d/2 - .022, 0): [E.caja(g, "aluminio", (.05, .035, 1.62), (s*(w/2 - .03), 0, 1.10), bisel=.005) for s in (-1, 1)]; [E.caja(g, "aluminio", (w - .01, .035, .05), (0, 0, z), bisel=.005) for z in (.30, 1.90)]; E.caja(g, "vidrio", (w - .1, .008, 1.55), (0, 0, 1.10)); E.tubo(g, "cromo", [(w/2 - .05, -.02, .85), (w/2 - .05, -.06, .87), (w/2 - .05, -.06, 1.33), (w/2 - .05, -.02, 1.35)], .010, dobla=.03)
    E.rotulo(g, lambda: R.letrero("RIESGO\nBIOLÓGICO", 120, 60, "e8791c", "1b1b1b", "negra"), "riesgo", .24, .12, (-.2, -d/2 - .0265, 1.70)) if k == 1 else None; E.rotulo(g, lambda: R.monitor("verde", 90, 40), "termo", .14, .06, (.2, -d/2 - .0005 - .0, h + .02), mat="pantallas")


def campana(E):
    g = "campana"; w, d = 1.9, .95
    E.caja(g, "metal_blanco", (w, d, .80), (0, 0, .46), bisel=.01); E.caja(g, "metal_negro", (w - .1, d - .1, .08), (0, .02, .04)); E.caja(g, "cubierta_negra", (w + .02, d + .04, .05), (0, 0, .885), bisel=.01)
    [E.caja(g, "metal_blanco", (.09, d - .06, 1.40), (s*(w/2 - .045), .02, 1.61), bisel=.01) for s in (-1, 1)]; E.caja(g, "metal_blanco", (w, .04, 1.40), (0, d/2 - .03, 1.61)); E.caja(g, "metal_blanco", (w, d - .04, .26), (0, .01, 2.18), bisel=.01); E.caja(g, "luz", (w - .5, .08, .02), (0, -.10, 2.045)); E.caja(g, "vidrio", (w - .2, .010, .80), (0, -d/2 + .09, 1.68)); E.caja(g, "aluminio", (w - .18, .035, .04), (0, -d/2 + .085, 1.27), bisel=.005); [E.caja(g, "plastico_gris", (w - .24, .01, .012), (0, d/2 - .055, z)) for z in (1.10, 1.45, 1.80)]
    [E.cilindro(g, ("plastico_azul", "plastico_amarillo", "plastico_rojo")[k], .018, .03, (-.93 + .0, -d/2 - .005, .98 + k*.07), (90, 0, 0)) for k in range(3)]; E.rotulo(g, lambda: R.monitor("verde", 90, 40), "termo", .11, .05, (w/2 - .045, -d/2 + .028, 1.45), mat="pantallas")
    E.caja(g, "lamina", (.42, .42, .75), (.2, .12, 2.68), bisel=0); [vaso(E, -.55 + k*.3, .05 + .1*(k % 2), .912, k + 1, g) for k in range(4)]


def bata_colgada(P, x=0, y=0, z=1.86, grupo="bata"):
    def f(u, v): a = (u - .5); w = .50 + .16*(1 - v); s = 1 if v < .86 else 1 - (v - .86)*2.2; return (x + a*w*s, y - .035*math.sin(math.pi*u)*(.6 + .6*(1 - v)) - .016*math.sin(u*26 + v*2)*(1.15 - v) - .012, z - 1.02*(1 - v) - .05*abs(a)*(v > .8))
    P.hoja(grupo, "tela_blanca", f, 18, 8, .008)
    for s in (-1, 1): P.hoja(grupo, "tela_blanca", lambda u, v, s=s: (x + s*(.22 + .055*(1 - v)) + .045*math.cos(u*2*math.pi), y - .055 + .035*math.sin(u*2*math.pi), z - .07 - .60*(1 - v)), 8, 3)
    P.tubo(grupo, "acero", [(x, y - .01, z), (x, y - .05, z + .01), (x, y - .055, z + .05)], .005, lados=4)


def puerta_fria(P):
    P.bloque_redondo("puerta", "metal_blanco", (1.10, .10, 2.10), (.55, 0, 1.07), .035, seg=2); P.caja("puerta", "goma", (1.13, .03, 2.13), (.55, .055, 1.07)); P.caja("puerta", "acero", (.95, .006, .55), (.55, -.052, .36)); [P.caja("puerta", "cromo", (.16, .05, .09), (.10, -.045, z), bisel=.01) for z in (.45, 1.70)]
    P.torno("puerta", "cromo", [(.15, .050), (.150, .066), (.185, .066), (.195, .050)][::-1], (.55, 0, 1.60), (90, 0, 0)); P.torno("puerta", "vidrio_auto", [(0, .056), (.152, .056)], (.55, 0, 1.60), (90, 0, 0)); [P.cilindro("puerta", "acero", .008, .006, (.55 + .170*math.cos(a), -.067, 1.60 + .170*math.sin(a)), (90, 0, 0), lados=6) for a in [k*math.pi/4 for k in range(8)]]
    P.tubo("puerta", "cromo", [(.99, -.05, .92), (.99, -.12, .92), (.99, -.12, 1.20), (.99, -.05, 1.20)], .014, dobla=.03); P.caja("puerta", "cromo", (.09, .03, .40), (.99, -.055, 1.06), bisel=.008); P.rotulo("puerta", lambda: R.letrero("CUARTO FRÍO\n4 °C", 150, 60, "1d5b8a", "f2f6f8", "negra"), "frio", .34, .136, (.55, -.0525, 1.92))
    bata_colgada(P, .55, -.068, 1.84)


def laboratorio(E, numero="203", suelto=True, simple=False, puerta_fria_fija=False, sem=0):
    """1.3: 14 x 10, blanco y clínico; dos mesas largas de cubierta negra, campana de extracción, tres refrigeradores con
    puerta de vidrio, cuarto frío al fondo (muro oriente) con la bata colgada y ventana a la explanada (norte local)."""
    W, F, H = 14.0, 10.0, ALTO_SALON; r = random.Random(3 + sem)
    lugares.cascaron(E, W, F, H, pared="pared_clinica", piso="loseta", puertas=[(-W/2 + 1.4, 1.1)], abiertas=(3,), persianas=.2, sombra=640 if suelto else 0, apagadas=((1, 1), (3, 0), (0, 3)))
    kit.puerta_lab(E, -W/2 + 1.4, -F/2 - GRUESO/2, numero, rot=180)
    for k, y in enumerate((-1.75, 1.55)):
        with E.en(-.9, y): E.pieza("mesa_lab", lambda e: mesa_lab(e)) if simple else mesa_lab(E, 6.4, k + sem)
        for x in (-3.4, -1.9, -.4, 1.1, 1.9):
            for s in (-1, 1):
                with E.en(x + r.uniform(-.25, .25), y + s*(.98 + r.uniform(-.1, .2)), 0, r.uniform(0, 360)): E.pieza("banco_lab", banco_lab)
    with E.en(-W/2 + 3.4 + .8, -F/2 + .5, 0, 180): E.pieza("campana", campana)
    for k in range(3):
        with E.en(-W/2 + .41, -.1 + k*1.02, 0, 90): E.pieza(f"refri{k if not simple else 0}", lambda e, k=k: refrigerador(e, k))
    # cuarto frío al fondo
    with E.en(W/2, 1.2, 0, -90):
        E.caja("cuarto_frio", "acero", (1.46, .12, 2.36), (0, -.05, 1.18), bisel=.01) if False else [E.caja("cuarto_frio", "acero", t, p, bisel=.012) for t, p in (((.16, .16, 2.34), (-.65, -.07, 1.17)), ((.16, .16, 2.34), (.65, -.07, 1.17)), ((1.46, .16, .18), (0, -.07, 2.26)))]; E.caja("cuarto_frio", "oscuro", (1.16, .02, 2.18), (0, -.005, 1.09), sin="+y"); E.caja("cuarto_frio", "metal_gris", (.24, .10, .34), (.98, -.05, 1.45), bisel=.01); E.rotulo("cuarto_frio", lambda: R.monitor("verde", 90, 40), "termo", .16, .07, (.98, -.1015, 1.53), mat="pantallas"); E.tubo("cuarto_frio", "plastico_gris", [(.98, -.03, 1.62), (.98, -.03, H)], .014)
        E.caja("cuarto_frio", "lamina", (1.5, .5, .42), (0, -.25, 2.72), bisel=.01) if not simple else None
        if puerta_fria_fija:
            with E.en(-.55, -.13): puerta_fria(E)
    # mesa de equipo: centrífuga, analizador de pantalla verde, microscopios
    with E.en(W/2 - .42, -2.3, 0, -90):
        E.caja("equipo", "metal_blanco", (3.0, .70, .78), (0, 0, .47), bisel=.01); E.caja("equipo", "metal_negro", (2.9, .6, .08), (0, .02, .04)); E.caja("equipo", "cubierta_negra", (3.1, .78, .045), (0, 0, .882), bisel=.01); [E.caja("equipo", "cromo", (.14, .02, .014), (-1.2 + k*.6, -.36, .74), bisel=.003) for k in range(5)]; [E.caja("equipo", "metal_negro", (.008, .004, .70), (-.9 + k*.6, -.352, .47), bisel=0) for k in range(4)]
        E.bloque_redondo("equipo", "plastico_blanco", (.46, .46, .22), (-1.1, .02, 1.015), .05, seg=2); E.torno("equipo", "plastico_gris", [(.19, 0), (.18, .04), (.10, .065), (0, .07)], (-1.1, .02, 1.12), suave=80); E.caja("equipo", "negro", (.20, .01, .06), (-1.1, -.212, 1.0)); E.bloque_redondo("equipo", "plastico_blanco", (.56, .44, .36), (-.35, .02, 1.085), .03, seg=2); E.rotulo("equipo", lambda: R.monitor("verde"), "monitor_verde", .24, .15, (-.42, -.2015, 1.13), mat="pantallas"); [E.cilindro("equipo", "plastico_gris", .014, .01, (-.16, -.204, 1.04 + k*.05), (90, 0, 0)) for k in range(4)]
        microscopio(E, .35, .0, .905, 15); microscopio(E, .85, .05, .905, -20); kit.computadora(E, 1.28, .08, .905, -8, "tabla", "equipo"); E.rotulo("equipo", lambda: R.hoja(4, "grafica"), "hoja4g", .21, .28, (.0, -.2, .907), (0, 0, 12))
    with E.en(.6, -F/2, 0, 180): kit.pizarron(E, 0, 0, 1.6, ancho=3.4, tipo="lab"); kit.extintor(E, -2.6, 0, 1.0); kit.reloj_pared(E, 2.3, 0, 2.45); kit.letrero_texto(E, 3.4, 0, 1.75, "USE BATA\nY GUANTES", ancho=.42, alto=.30, fondo="e7b51f", letra="1c1c1c", tipo="negra")
    # lavaojos, perchero con batas y contenedor de residuos
    with E.en(-W/2, 4.1, 0, 90): E.caja("perchero", "madera", (1.1, .025, .10), (0, -.012, 1.90), sin="+y"); bata_colgada(E, -.28, -.02, 1.86, "perchero"); [E.tubo("perchero", "acero", [(x, -.02, 1.90), (x, -.07, 1.89), (x, -.08, 1.93)], .006, lados=4) for x in (.1, .4)]
    with E.en(-W/2 + .45, -2.6): E.bloque_redondo("objetos", "plastico_rojo", (.42, .42, .62), (0, 0, .32), .05, seg=2); E.bloque_redondo("objetos", "plastico_rojo", (.46, .46, .07), (0, 0, .66), .03, seg=2); E.rotulo("objetos", lambda: R.letrero("RPBI", 90, 60, "f3efe2", "a3201b", "negra"), "rpbi", .22, .15, (.2115, 0, .40), (90, 0, 90))
    kit.taza(E, -2.7, 1.12, .902, te=True); botella_dosis(E, 2.0, 1.05, .902); [kit.libro(E, x, y, .902, a, k) for x, y, a, k in ((-.9, 1.08, 20, 5), (-.3, -2.2, 70, 1))]; lugares.botiquin(E, .9, -1.35, .902, 20); [E.rotulo("objetos", lambda k=k: R.hoja(k), f"hoja{k}", .21, .28, (-1.6 + k*.3, -1.28 - (k % 2)*.06, .903 + k*.0004), (0, 0, k*23)) for k in (1, 3, 5)]
    E.hoja("objetos", "tela_blanca", lambda u, v: ((u - .5)*1.7, (v - .5)*.95, .05 + .06*math.sin(u*7)*math.sin(v*6 + 1) + .03*math.sin(u*17 + v*9)), 14, 10, pos=(3.9, -.6, 0), rot=(0, 0, 18)); [kit.hoja_suelta(E, r.uniform(-5, 5), r.uniform(-4, 4), r.uniform(0, 360)) for _ in range(8)]
    kit.mancha(E, 5.3, 1.1, (.9, .8), 10, tipo="salpicadura", sem=1); kit.mancha(E, 4.0, 1.0, (1.5, .5), 170, tipo="arrastre", sem=2); kit.mancha(E, 3.3, 3.3, (1.1, .8), 0, mat="mugre", sem=2); [E.caja("objetos", "vidrio", (q, q*.6, .004), (x, y, .005), (0, 0, q*900)) for q, x, y in ((.05, 1.9, .5), (.07, 2.1, .42), (.04, 2.25, .6), (.06, 1.75, .35))]


def botella_dosis(E, x, y, z):
    """los dos frascos «que parecían iguales»: azules los dos"""
    for k in range(2):
        with E.en(x + k*.13, y, z): E.torno("frascos", "vidrio", [(0, 0), (.026, 0), (.030, .006), (.030, .075), (.018, .092), (.018, .105)], suave=60); E.torno("frascos", "liquido_azul", [(0, .004), (.027, .006), (.027, .062), (0, .062)]); E.cilindro("frascos", "aluminio", .020, .016, (0, 0, .110)); E.torno("frascos", "papel", [(.0305, .02), (.0305, .055)], vuelta=170, lados=8)


def pasillo_laboratorios(E, largo=40.0, suelto=True):
    """1.3: segundo piso; olía a alcohol, la mitad de las lámparas apagadas y las de emergencia pintando todo de verde."""
    an, H = 3.0, ALTO_SALON; r = random.Random(8); xs = [-14, -6, 2, 10]
    E.caja("piso", "loseta_oscura", (largo + .3, an + .3, .12), (0, 0, -.06), sin="-z -x +x -y +y"); E.caja("techo", "techo", (largo, an, .03), (0, 0, H + .015), sin="+z -x +x -y +y")
    for i in range(10): kit.lampara(E, -18 + i*4, 0, H, prendida=i in (1, 6))
    for sg in (-1, 1):
        with E.en(0, sg*an/2, 0, 0 if sg > 0 else 180):
            muro(E, -largo/2, largo/2, H, "pared_verde", [(x*sg, 1.1, 0, 2.13) for x in xs]); E.caja("muros", "metal_gris", (largo, .012, .16), (0, -.006, .95), sin="+y")
            for i, x in enumerate(xs): kit.puerta_lab(E, x*sg, GRUESO/2, f"20{i + (1 if sg > 0 else 5)}")
            for k in range(5):                            # lámparas de emergencia verdes
                x = -16 + k*8 + (3 if sg > 0 else -1)
                E.bloque_redondo("emergencia", "plastico_blanco", (.34, .10, .15), (x, -.05, 2.62), .02, seg=2); [E.torno("emergencia", "luz_verde", [(0, .05), (.04, .04), (.05, 0)], (x + s*.10, -.10, 2.60), (90, 0, 0)) for s in (-1, 1)]
            if sg > 0:
                kit.extintor(E, -2.0, 0); kit.letrero_texto(E, 6, 0, 1.75, "LABORATORIOS DE\nINVESTIGACIÓN", ancho=1.5, alto=.5, fondo="26313a", tipo="negra"); kit.letrero_texto(E, -10, 0, 1.6, "ALTO\nRIESGO BIOLÓGICO", ancho=.7, alto=.45, fondo="e7b51f", letra="1c1c1c", tipo="negra")
                with E.en(14.6): lavaojos(E)
            else: kit.tablero_avisos(E, -6.0, 0, 1.55, ancho=1.4); kit.banca(E, 6.1, -.42, 0)
            [kit.chorreo(E, -15 + k*7.5, H - .02, 1.5, .9, sem=k % 3, fuerza=.34) for k in range(5)]
    for s in (-1, 1):
        with E.en(s*largo/2, 0, 0, -90*s): muro(E, -an/2, an/2, H, "pared_verde", [(0, 1.0, 0, 2.13)]); kit.marco_puerta(E); kit.letrero_salida(E, 0, 0, 2.55); E.caja("puertas", "metal_gris", (1.0, .045, 2.1), (0, GRUESO/2, 1.05)); E.caja("puertas", "acero", (.78, .05, .06), (0, .03, 1.0), bisel=.012)
    # tubería y charola de cables arriba, carrito volcado, contenedor RPBI, rastros
    [E.tubo("tuberia", m, [(-largo/2, y, H - .16), (largo/2, y, H - .16)], q, tapas=False) for y, q, m in ((1.32, .045, "metal_gris"), (1.20, .030, "metal_amarillo"), (1.12, .022, "acero"))]; [E.caja("tuberia", "acero", (.03, .34, .02), (-18 + k*4, 1.23, H - .22)) for k in range(10)]
    with E.en(17.6, .95): E.bloque_redondo("objetos", "plastico_rojo", (.50, .50, .78), (0, 0, .40), .05, seg=2); E.bloque_redondo("objetos", "plastico_rojo", (.54, .54, .08), (0, 0, .82), .03, seg=2); E.rotulo("objetos", lambda: R.letrero("RPBI", 90, 60, "f3efe2", "a3201b", "negra"), "rpbi", .24, .16, (0, -.2515, .46))
    with E.en(-1.2, -.3, .0, 24): carro_instrumental(E, tirado=True)
    kit.mancha(E, 4.6, -.2, (1.9, .6), 8, tipo="arrastre", sem=1); kit.mancha(E, 7.4, .2, (.8, .7), 30, sem=0); kit.mancha(E, -5.6, .2, (.7, .7), 0, tipo="salpicadura", sem=2)
    with E.en(2, 1.5): kit.mancha(E, -.95, -.008, (.17, .17), 6, tipo="mano", z=1.25, pared=True, sem=1)
    [kit.hoja_suelta(E, r.uniform(-19, 19), r.uniform(-1.2, 1.2), r.uniform(0, 360)) for _ in range(20)]; [kit.mancha(E, x, .3, (1.4, .9), 0, mat="mugre", sem=k) for k, x in enumerate((-15, -9, 13))]
    if suelto: E.sombra(-largo/2, -an/2, largo/2, an/2, px=1200)


def lavaojos(E):
    g = "objetos"; E.tubo(g, "metal_amarillo", [(0, -.02, 1.02), (0, -.30, 1.02), (0, -.30, .96)], .018, dobla=.05); E.torno(g, "acero", [(0, .90), (.10, .905), (.155, .955), (.16, .965)], (0, -.30, 0), suave=80); [E.torno(g, "plastico_amarillo", [(.02, .965), (.026, .99), (0, .995)], (s*.06, -.30, 0)) for s in (-1, 1)]; E.tubo(g, "acero", [(0, -.30, .90), (0, -.30, .4), (0, -.02, .36)], .016, dobla=.05); kit.letrero_texto(E, 0, 0, 1.55, "LAVAOJOS", ancho=.36, alto=.16, fondo="0d7a3b", tipo="negra")


def carro_instrumental(E, tirado=False):
    with E.en(0, 0, .26 if tirado else 0, 0, ry=90 if tirado else 0):
        g = "objetos"; [E.caja(g, "acero", (.50, .80, .02), (0, 0, z), bisel=.004) for z in (.22, .55, .88)]; [E.tubo(g, "acero", [(a*.24, b*.38, .07), (a*.24, b*.38, .92)], .011) for a in (-1, 1) for b in (-1, 1)]; [E.torno(g, "goma", [(0, -.012), (.032, -.012), (.036, 0), (.032, .012), (0, .012)], (a*.24, b*.38, .036), (90, 0, 0), lados=10) for a in (-1, 1) for b in (-1, 1)]; E.tubo(g, "acero", [(-.24, .38, .90), (-.24, .46, .96), (.24, .46, .96), (.24, .38, .90)], .011, dobla=.04)
    if tirado: [frasco(E, .55 + .16*k, -.35 + .25*(k % 3), .0, k) for k in range(5)]; [E.caja("objetos", "vidrio", (q, q*.6, .004), (x, y, .005), (0, 0, q*900)) for q, x, y in ((.05, .7, .1), (.07, .8, .2), (.04, .95, .0), (.06, .62, -.2), (.05, 1.1, .3))]


# ================================================================ vestíbulo
def caseta(E, w=2.4, d=2.0):
    """caseta uno, la de don Ramiro: su taza de café en el mostrador y el cargador de la radio vacío"""
    g = "caseta"; H = 2.35
    for a, b, rz, L in ((0, -d/2, 0, w), (-w/2, 0, -90, d)):
        with E.en(a, b, 0, rz): E.caja(g, "plastico_beige", (L, .07, 1.04), (0, 0, .52), bisel=.006); E.caja(g, "metal_azul", (L, .078, .12), (0, 0, .80), bisel=0); E.caja(g, "vidrio", (L - .1, .008, 1.14), (0, 0, 1.67)); [E.caja(g, "aluminio", (.05, .07, 1.24), (s*(L/2 - .025), 0, 1.68), bisel=.004) for s in (-1, 1)]; E.caja(g, "aluminio", (L, .07, .05), (0, 0, 2.28), bisel=.004); E.caja(g, "aluminio", (L, .07, .04), (0, 0, 1.08), bisel=.004)
    E.caja(g, "plastico_beige", (w + .12, d + .12, .10), (0, 0, H), bisel=.015); E.caja(g, "madera_clara", (w + .06, .46, .035), (0, -d/2 + .02, 1.055), bisel=.008); [E.caja(g, "aluminio", (.05, .05, H - .05), (w/2 - .025, d/2 - .025, (H - .05)/2), bisel=.004)]
    kit.taza(E, .62, -d/2 - .06, 1.074, "plastico_blanco", grupo=g); kit.libro(E, -.35, -d/2 - .02, 1.074, 4, 1, (.30, .22, .02), grupo=g); E.cilindro(g, "negro", .005, .14, (-.10, -d/2 - .04, 1.08), (0, 90, 30), bisel=0); E.bloque_redondo(g, "negro", (.09, .09, .05), (.92, -d/2 + .05, 1.098), .012, seg=2); E.caja(g, "rojo_luz", (.01, .004, .006), (.92, -d/2 + .003, 1.10)); kit.computadora(E, .1, -d/2 + .50, .76, 180, "camaras", g)
    with E.en(.1, -d/2 + .52): E.caja(g, "madera_clara", (1.7, .55, .03), (0, 0, .745), bisel=.006)
    kit.silla(E, .15, .35, 175, "plastico_gris"); kit.letrero_texto(E, 0, -d/2 - .035, 2.10, "CASETA 1 · VIGILANCIA", ancho=1.7, alto=.17, fondo="1c2f4a", tipo="negra")


def ventanilla(E, L=4.0):
    g = "ventanilla"; E.caja(g, "madera", (L, .28, 1.08), (0, -.14, .54), sin="+y", bisel=.008); E.caja(g, "madera_clara", (L + .1, .46, .035), (0, -.20, 1.10), bisel=.01); n = int(L/1.3); [E.caja(g, "madera", (L/n - .12, .02, .74), (-L/2 + (k + .5)*L/n, -.29, .56), bisel=.008) for k in range(n)]
    E.caja(g, "pantallas" if False else "luz_apagada", (L - .1, .01, 1.15), (0, .07, 1.72)); E.caja(g, "vidrio", (L, .010, 1.20), (0, -.04, 1.72)); [E.caja(g, "aluminio", (.045, .07, 1.22), (-L/2 + k*L/3, -.04, 1.73), bisel=.004) for k in range(4)]; E.caja(g, "aluminio", (L, .07, .05), (0, -.04, 2.34), bisel=.004); [E.torno(g, "aluminio", [(.07, 0), (.075, .012), (.085, 0)], (-L/3 + k*L/3, -.047, 1.55), (90, 0, 0)) for k in range(3)]
    kit.letrero_texto(E, 0, 0, 2.62, "SERVICIOS ESCOLARES", ancho=2.7, alto=.30, tipo="negra"); kit.reloj_pared(E, 1.78, 0, 2.62); E.bloque_redondo(g, "negro", (.06, .10, .035), (-1.0, -.30, 1.135), .01, seg=2); E.torno(g, "madera", [(.012, 0), (.012, .03), (.022, .05), (0, .07)], (-1.0, -.30, 1.15)); [E.rotulo(g, lambda k=k: R.hoja(k + 1), f"hoja{k + 1}", .21, .28, (-.72 + k*.03, -.27, 1.119 + k*.0012), (0, 0, 6 - k*11)) for k in range(3)]


def coordinacion(E, L=3.2):
    g = "coordinacion"; E.caja(g, "madera", (L, .68, 1.02), (0, 0, .51), bisel=.01); E.caja(g, "madera_clara", (L + .1, .80, .04), (0, 0, 1.05), bisel=.012); [E.caja(g, "madera", (L/4 - .08, .02, .74), (-L/2 + (k + .5)*L/4, -.345, .54), bisel=.008) for k in range(4)]; E.caja(g, "metal_negro", (L - .06, .62, .08), (0, .0, .04))
    kit.telefono(E, -.95, -.05, 1.07, 10, grupo=g); E.torno(g, "plastico_azul", [(0, 0), (.040, 0), (.044, .11), (.040, .11), (.036, .01), (0, .01)], (.30, -.12, 1.07)); [E.cilindro(g, ("plastico_amarillo", "plastico_rojo", "plastico_verde")[k % 3], .0042, .19, (.30 + (k % 3 - 1)*.016, -.12 + (k//3 - .5)*.02, 1.17), (k*5 - 12, 9 - k*4, 0), lados=6, bisel=0) for k in range(6)]; kit.computadora(E, .95, .08, 1.07, 180, "escritorio", g); [E.rotulo(g, lambda k=k: R.hoja(k), f"hoja{k}", .21, .28, (-.2 + k*.07, .1, 1.071 + k*.001), (0, 0, k*14)) for k in range(3)]


def elevador(E, letrero=True):
    """fuera de servicio, con su hoja de cuaderno pegada con cinta canela"""
    g = "elevador"; [E.caja(g, "acero", (.14, .10, 2.44), (s*.80, -.03, 1.22), bisel=.008) for s in (-1, 1)]; E.caja(g, "acero", (1.74, .10, .20), (0, -.03, 2.42), bisel=.008); [E.caja(g, "acero", (.725, .04, 2.31), (s*.366, .02, 1.16), bisel=.003) for s in (-1, 1)]; E.caja(g, "negro", (1.5, .06, .02), (0, -.02, .01)); E.rotulo(g, lambda: R.letrero("— —", 90, 40, "101214", "c4301f", "maquina"), "piso_elev", .22, .10, (0, -.0815, 2.42), mat="pantallas")
    E.caja(g, "acero", (.11, .015, .28), (1.05, -.0075, 1.18), bisel=.004); [E.cilindro(g, "plastico_gris", .022, .012, (1.05, -.018, 1.22 - k*.09), (90, 0, 0)) for k in range(2)]
    if letrero:
        def hoja():
            from PIL import ImageDraw; im = R.hoja(3, "raya", 150, 200); d = ImageDraw.Draw(im); d.rectangle((16, 18, 150, 190), fill=(243, 240, 231)); [d.line((0, y, 150, y), fill=(180, 200, 222)) for y in range(16, 200, 11)]; R.a_mano(d, 18, 40, "fuera\nde\nservicio", 36, (28, 48, 130), 3); d.rectangle((30, 0, 120, 14), fill=(168, 122, 66)); return im
        E.rotulo(g, hoja, "fuera_servicio", .23, .31, (.30, -.0015 - .0005, 1.52), (90, 3, 0))


def puerta_vidrio(E, ancho=1.25, alto=2.35, rota=False, grupo="puertas"):
    [E.caja(grupo, "aluminio", (.06, .045, alto), (x, 0, alto/2), bisel=.005) for x in (.03, ancho - .03)]; [E.caja(grupo, "aluminio", (ancho - .1, .045, h), (ancho/2, 0, z), bisel=.005) for z, h in ((.09, .16), (alto - .05, .09))]; [E.tubo(grupo, "acero", [(ancho - .14, s*.02, .85), (ancho - .14, s*.07, .87), (ancho - .14, s*.07, 1.43), (ancho - .14, s*.02, 1.45)], .012, dobla=.03) for s in (-1, 1)]
    if not rota: E.caja(grupo, "vidrio", (ancho - .1, .010, alto - .24), (ancho/2, 0, alto/2 + .04)); return
    r = random.Random(5); n = 22; c = (ancho*.52, 1.15); w, h = ancho/2 - .06, alto/2 - .14
    for k in range(n):                       # picos que quedaron en el marco
        a0, a1 = 2*math.pi*k/n, 2*math.pi*(k + 1)/n; q = lambda a: min(w/max(abs(math.cos(a)), 1e-3), h/max(abs(math.sin(a)), 1e-3)); m = (a0 + a1)/2; L = q(m)*r.uniform(.55, .93); P = np.array([(ancho/2 + q(a0)*math.cos(a0), 0, c[1] + .05 + q(a0)*math.sin(a0)), (ancho/2 + q(a1)*math.cos(a1), 0, c[1] + .05 + q(a1)*math.sin(a1)), (ancho/2 + L*math.cos(m), 0, c[1] + .05 + L*math.sin(m))]); [E._pon(grupo, "vidrio", P + (0, s*.003, 0), np.tile((0., s, 0), (3, 1)), [(0, 1, 2)]) for s in (-1, 1)]


def vidrios(E, x0, x1, y0, y1, n, sem=3):
    r = random.Random(sem)
    for _ in range(n):
        x, y, q, a = r.uniform(x0, x1), r.uniform(y0, y1), r.uniform(.03, .13), r.uniform(0, 6.3); P = np.array([(x + q*math.cos(a + b)*r.uniform(.6, 1.1), y + q*math.sin(a + b)*r.uniform(.6, 1.1), .006 + r.uniform(0, .012)) for b in (0, 2.0, 4.1)]); E._pon("vidrios", "vidrio_esmerilado", P, np.tile((0., 0, 1), (3, 1)), [(0, 1, 2)])


def fachada_vidrio(E, x0, x1, H, mod=1.5):
    n = max(1, round((x1 - x0)/mod)); E.caja("fachada", "vidrio", (x1 - x0, .012, H - .1), ((x0 + x1)/2, 0, H/2)); [E.caja("fachada", "metal_negro", (.07, .13, H), (x0 + (x1 - x0)*k/n, 0, H/2), bisel=.006) for k in range(n + 1)]; [E.caja("fachada", "metal_negro", (x1 - x0, .11, .07), ((x0 + x1)/2, 0, z), bisel=.006) for z in (.035, 2.42, H - .035)]


def vestibulo(E, W=18.0, F=14.0, H=4.0, suelto=True):
    """Planta baja: puerta de vidrio rota, caseta uno, servicios escolares, coordinación, tablero con la feria, elevador
    descompuesto, la banca que atravesó Elena y el arranque de la escalera principal."""
    E.caja("piso", "loseta", (W + .3, F + .3, .12), (0, 0, -.06), sin="-z -x +x -y +y"); kit.plafon(E, -W/2, W/2, -F/2, F/2, H, (4.0, 3.5), apagadas=((0, 1), (3, 2), (2, 3)))
    with E.en(0, -F/2):
        fachada_vidrio(E, -W/2, -1.35, H); fachada_vidrio(E, 1.35, W/2, H); E.caja("fachada", "vidrio", (2.6, .012, H - 2.6), (0, 0, 2.5 + (H - 2.6)/2)); [E.caja("fachada", "metal_negro", (2.7, .13, .09), (0, 0, z), bisel=.006) for z in (2.42, H - .04)]
        E.caja("muros", "exterior", (W + .4, .004, H - .4), (0, -.75, (H - .4)/2), sin="-y -x +x -z +z", bisel=0)       # la explanada nublada, solo visible desde adentro
        with E.en(-1.30): puerta_vidrio(E, rota=True)
        with E.en(1.30, 0, 0, 118): puerta_vidrio(E)
        E.caja("piso", "goma", (2.4, 1.5, .012), (0, 1.15, .006), bisel=.004); vidrios(E, -1.9, .6, -.2 + .3, 2.4, 60)
    for x, y, rz, L, hu in ((W/2, 0, -90, F, ()), (-W/2, 0, 90, F, ()), (0, F/2, 0, W, [(-5.6, 3.2, 0, 2.7), (6.4, 1.5, 0, 2.33)])):
        with E.en(x, y, 0, rz): muro(E, -L/2, L/2, H, "pared", hu); E.caja("muros", "pared_azul", (L, .004, .9), (0, -.002, .55), sin="+y", bisel=0) if not hu else None; [kit.chorreo(E, -L/2 + 2.5 + k*4, H - .02, 2.0, 1.2, sem=k % 3, fuerza=.28) for k in range(int(L/4.5))]
    [E.caja("estructura", "concreto", (.5, .5, H), (x, y, H/2)) or E.caja("estructura", "metal_negro", (.54, .54, 1.1), (x, y, .55), bisel=.01) for x, y in ((-3.2, -1.4), (3.2, -1.4), (-3.2, 3.6), (3.2, 3.6))]
    with E.en(6.2, -4.2): caseta(E)
    with E.en(-W/2, -1.0, 0, 90): ventanilla(E)
    with E.en(.2, 5.1): coordinacion(E)
    with E.en(0, F/2):
        kit.tablero_avisos(E, 1.2, 0, 1.65, ancho=2.0, alto=1.1, feria=True); E.cilindro("objetos", "plastico_amarillo", .0042, .17, (1.36, -.10, 1.70), (82, 0, 8), lados=6, bisel=0)
        with E.en(6.4): elevador(E)
        kit.letrero_texto(E, -1.4, 0, 3.0, "EDIFICIO ACADÉMICO", ancho=3.4, alto=.42, fondo="1c2f4a", tipo="negra"); kit.letrero_salida(E, -5.6, 0, 3.05); kit.extintor(E, 4.2, 0)
        with E.en(-5.6, .02): escalera_corta(E, 3.2)
    # sala de espera, expendedora, plantas y la banca atravesada en la entrada
    kit.banca(E, -.3, -F/2 + 2.6, 14); kit.banca(E, W/2 - .55, 2.2, -90); kit.banca(E, W/2 - .55, 4.6, -90)
    with E.en(W/2 - .45, .1, 0, -90): kit.expendedora(E, 0, 0)
    maceta(E, -W/2 + .6, -F/2 + .7); maceta(E, W/2 - .6, F/2 - .7, sem=1); maceta(E, 4.6, F/2 - .5, sem=2); kit.bote_basura(E, 3.8, -5.9); directorio(E, -W/2 + 3.4, 3.7)
    r = random.Random(4); [kit.hoja_suelta(E, r.uniform(-7, 7), r.uniform(-5, 5), r.uniform(0, 360)) for _ in range(22)]; kit.mochila(E, -1.9, -2.6, 0, 60, "tela_azul", tirada=True); kit.mochila(E, 3.9, 1.1, 0, 200, "tela_roja", tirada=True); lugares.zapato(E, 1.2, -2.2, 70)
    kit.mancha(E, .8, -4.4, (1.3, 1.1), 30, sem=0); kit.mancha(E, .1, -2.3, (2.4, .8), 100, tipo="arrastre", sem=1); kit.mancha(E, -2.0, 1.2, (.9, .9), 10, tipo="salpicadura", sem=2)
    with E.en(-3.2, -1.65): kit.mancha(E, .06, -.0225, (.18, .18), 0, tipo="mano", z=1.32, pared=True, sem=0)
    if suelto: E.sombra(-W/2, -F/2, W/2, F/2, px=720)


def escalera_corta(E, w):
    for k in range(9): E.caja("escalones", "concreto", (w - .02, .30, .19), (0, .15 + k*.29, .095 + k*.19), sin="+y -z -x +x"); E.caja("escalones", "goma", (w - .02, .05, .008), (0, .03 + k*.29, .194 + k*.19), bisel=0, sin="-z")
    [E.caja("muros", "pared", (.12, 2.8, 4.0), (s*(w/2 + .06), 1.4 + GRUESO, 2.0), sin="-z +z +y -y" + (" +x" if s > 0 else " -x")) for s in (-1, 1)]
    for s in (-1, 1): E.tubo("barandal", "acero", [(s*(w/2 - .10), .1, 1.0), (s*(w/2 - .10), 2.6, 2.64)], .021); [E.caja("barandal", "acero", (.05, .02, .02), (s*(w/2 - .05), .5 + k*.9, 1.24 + k*.59)) for k in range(3)]


def maceta(E, x, y, sem=0):
    with E.en(x, y): E.torno("plantas", "yeso", [(0, 0), (.16, 0), (.19, .30), (.215, .42), (.205, .43), (.18, .38), (0, .38)], suave=60); E.torno("plantas", "tierra", [(0, .385), (.18, .385)])
    r = random.Random(sem)
    for k in range(11):
        a = k*2.4; L = r.uniform(.55, .95); c = r.uniform(.25, .6)
        with E.en(x, y, .38, math.degrees(a)): E.hoja("plantas", "metal_verde", lambda u, v, L=L, c=c: (c*u**1.5 + .02, (v - .5)*.11*math.sin(math.pi*(.08 + .90*u))**.7, L*u - .55*c*u**3 + .012*abs(v - .5)), 6, 2, .004, tono=r.uniform(.65, 1))


def directorio(E, x, y):
    with E.en(x, y, 0, 25): [E.tubo("letreros", "acero", [(s*.40, .0, .02), (s*.40, 0, 1.75)], .018) for s in (-1, 1)]; [E.caja("letreros", "acero", (.05, .45, .02), (s*.40, 0, .01), bisel=.004) for s in (-1, 1)]; E.caja("letreros", "metal_negro", (.86, .03, 1.02), (0, 0, 1.24), bisel=.006); E.rotulo("letreros", lambda: R.letrero("5  SALONES 501-508\n4  SALONES 401-408\n3  SALONES 301-308\n2  LABORATORIOS\n1  SERVICIOS ESC.", 260, 300, "1c2f4a", "f0eee6", "normal"), "directorio", .82, .96, (0, -.0165, 1.24))


# ================================================================ escaleras
def escaleras(E):
    """1.1: olían a cloro y a café de máquina. 1.2: la puerta de la esquina que se abrió de golpe y el chorro del extintor."""
    W, F, Hp = 6.0, 5.4, 4.0; N = 11; pe = Hp/2/N; hu = .29; y0 = -F/2 + 1.35; an = 2.72; r = math.radians
    E.caja("piso", "loseta", (W + .3, F + .3, .1), (0, 0, -.05), sin="-z -x +x -y +y"); H = Hp + 3.0
    for x, y, rz, L, h in ((W/2, 0, -90, F, [(1.3, .0001, 0, 0.0001)]), (-W/2, 0, 90, F, ()), (0, F/2, 0, W, [(-1.55, 1.7, 2.9, 1.3), (1.55, 1.7, 2.9, 1.3)])):
        with E.en(x, y, 0, rz): muro(E, -L/2, L/2, H, "pared", [q for q in h if q[1] > .01]); E.caja("muros", "pared_azul", (L, .004, 1.2), (0, -.002, .70), sin="+y", bisel=0); [kit.chorreo(E, -1.2 + k*2.2, H - .02, 1.8, 1.6, sem=k, fuerza=.34) for k in range(2)]
    for x in (-1.55, 1.55):
        with E.en(x, F/2, 0): kit.ventanal(E, -.85, .85, GRUESO/2, base=2.9, alto=1.3, modulo=.85, repisa=True, abiertas=(1,) if x > 0 else ())
    def tramo(x, z0, sg, ya):         # zanca de concreto con escalones de terrazo y cinta antiderrapante
        for i in range(N):
            z = z0 + (i + 1)*pe; y = ya + sg*(i + .5)*hu; E.caja("escalones", "loseta", (an, hu + .025, .05), (x, y - sg*.012, z - .025), bisel=.008, sin="-z"); E.caja("escalones", "concreto", (an - .04, .03, pe), (x, y - sg*(hu/2 - .015), z - .05 - pe/2 + .02), sin="-z +z"); E.caja("escalones", "goma", (an - .12, .045, .006), (x, y - sg*(hu/2 - .045), z + .002), bisel=0, sin="-z")
        L = math.hypot(N*hu, N*pe); E.caja("escalones", "concreto", (an - .06, L + .1, .16), (x, ya + sg*N*hu/2, z0 + N*pe/2 - .06), (sg*math.degrees(math.atan2(pe, hu)), 0, 0))
        bx = x - math.copysign(an/2 - .07, x); a, b = np.array((bx, ya, z0)), np.array((bx, ya + sg*N*hu, z0 + N*pe)); E.tubo("barandal", "acero", [a + (0, 0, .95), b + (0, 0, .95)], .024); E.tubo("barandal", "acero", [a + (0, 0, .50), b + (0, 0, .50)], .012)
        for i in range(0, N + 1, 2): p = a + (b - a)*i/N; E.tubo("barandal", "metal_negro", [p, p + (0, 0, .95)], .013, tapas=False)
        with E.en(): E.tubo("barandal", "madera", [(math.copysign(W/2 - .07, x), a[1], z0 + .92), (math.copysign(W/2 - .07, x), b[1], z0 + N*pe + .92)], .024)
    ym = y0 + N*hu; tramo(1.55, 0, 1, y0); tramo(-1.55, Hp/2, -1, ym)
    for z, ya, yb in ((Hp/2, ym, F/2), (Hp, -F/2, y0)): E.caja("escalones", "loseta", (W - .02, yb - ya, .05), (0, (ya + yb)/2, z - .025), sin="-z"); E.caja("escalones", "concreto", (W - .02, yb - ya, .16), (0, (ya + yb)/2, z - .13), sin="+z")
    E.tubo("barandal", "acero", [(-.22, ym - .02, Hp/2 + .95), (.22, ym - .02, Hp/2 + .95)], .024); E.tubo("barandal", "acero", [(.12, y0 + .04, Hp + .95), (W/2 - .05, y0 + .04, Hp + .95)], .024); [E.tubo("barandal", "metal_negro", [(.12 + k*.35, y0 + .04, Hp), (.12 + k*.35, y0 + .04, Hp + .95)], .011, tapas=False) for k in range(9)]
    # la puerta de la esquina, en el muro oriente del piso de arriba, y el polvo del extintor
    px, py = W/2 - .02, -F/2 + .16
    with E.en(W/2, -F/2 + .68, Hp, -90): E.caja("muros", "oscuro", (1.0, .01, 2.1), (0, -.004, 1.05), sin="+y"); kit.marco_puerta(E, prof=.10); kit.placa(E, -.85 if False else .0, 2.36, "5.º PISO", y=-.012, ancho=.5)
    E.suelto("puerta_esquina", lambda P: P.en(rz=90).__enter__() and None or kit.hoja_puerta(P, "metal_rojo", barra=True), origen=(px - .05, py, Hp), anim=[("abrir", "rot", [(0, (0, 0, 0)), (.6, (0, 0, 0)), (.75, (0, 0, r(100))), (.95, (0, 0, r(88))), (3.0, (0, 0, r(88))), (4.0, (0, 0, 0))])])
    kit.mancha(E, .9, -F/2 + .66, (1.7, .85), 0, mat="polvo", tipo="polvo", z=Hp + .006, sem=1); kit.mancha(E, -1.55, -1.4, (1.5, 1.2), 20, mat="polvo", tipo="polvo", z=Hp + .006 - .0, sem=2) if False else None
    with E.en(1.1, -F/2 + .55, Hp + .078, 40, ry=90): kit._extintor(E)
    with E.en(-W/2, 0, 0, 90):
        kit.letrero_texto(E, .3, 0, Hp/2 + 1.7, "4.º ↑ 5.º", ancho=.6, alto=.26, fondo="1c2f4a", tipo="negra"); kit.extintor(E, -1.95, 0, 1.05)
    kit.maquina_cafe(E, -W/2 + .40, -.55, 90); kit.bote_basura(E, -W/2 + .35, .35); kit.letrero_texto(E, 0, F/2, 5.4, "EN CASO DE SISMO O INCENDIO\nNO CORRA · NO GRITE · NO EMPUJE", ancho=2.0, alto=.42, fondo="0d7a3b", tipo="negra")
    [kit.hoja_suelta(E, x, y, a) for x, y, a in ((-1.5, -1.6, 20), (-.6, -2.1, 80), (.4, -2.2, 200), (-1.9, .9, 140))]; kit.mancha(E, -1.0, -1.3, (.8, .5), 15, mat="aceite", sem=1); zapa = lugares.zapato(E, 1.6, -F/2 + .5, 40)
    with E.en(-2.2, 1.0, .035, 30, rx=90): E.torno("objetos", "papel", [(0, 0), (.026, 0), (.036, .09), (.033, .09), (.024, .01)])
    with E.en(W/2, 0, 0, -90): kit.mancha(E, -.2, -.008, (1.0, .32), -34, tipo="arrastre", z=2.1, pared=True, sem=1)
    for x, y, z in ((1.5, 1.9, H), (-1.5, -1.6, H)): kit.lampara(E, x, y, z - .02)
    E.sombra(-W/2, -F/2, W/2, F/2, px=420); E.sombra(-W/2, -F/2, W/2, y0, z=Hp, px=360); E.sombra(-W/2, ym, W/2, F/2, z=Hp/2, px=300)


# ================================================================ biblioteca
def estante_doble(E, sem=0, L=3.6, h=2.15):
    g = "libreros"; n = 5
    for s in (-1, 0, 1): E.caja(g, "madera", (.04 if s else .03, .58, h), (s*(L/2 - .02), 0, h/2), bisel=.006)
    E.caja(g, "madera", (L, .02, h - .1), (0, 0, h/2)); E.caja(g, "madera", (L, .56, .10), (0, 0, .05), bisel=.006); E.caja(g, "madera", (L + .04, .62, .035), (0, 0, h + .01), bisel=.008)
    for lado in (0, 180):
        with E.en(rz=lado):
            for k in range(n):
                z = .10 + k*(h - .10)/n; E.caja(g, "madera", (L - .06, .27, .022), (0, -.145, z), bisel=.004)
                for t in (0, 1):
                    with E.en(-L/2 + .05 + t*(L/2 - .02), -.265, 0): kit.lomos(E, L/2 - .08, z + .011, sem*97 + k*7 + t*3 + lado, .20, .30, .92)
    for s in (-1, 1): E.rotulo(g, lambda: R.letrero(("QA 300\nCÁLCULO", "PQ 7000\nLITERATURA")[sem % 2], 110, 70, "f0ead8", "2a2a2a", "normal"), f"signa{sem % 2}", .22, .14, (s*(L/2 + .0015), 0, 1.55), (90, 0, 90*s))


def biblioteca(E):
    """1.6: sobrevivientes escondidos en la biblioteca; Pablo salió con un libro abrazado contra el pecho."""
    W, F, H = 16.0, 12.0, 3.4; r = random.Random(11)
    E.caja("piso", "madera_piso", (W + .3, F + .3, .12), (0, 0, -.06), sin="-z -x +x -y +y"); kit.plafon(E, -W/2, W/2, -F/2, F/2, H, (4.0, 4.0), apagadas=((0, 0), (2, 1), (3, 2)))
    for x, y, rz, L, hu in ((W/2, 0, -90, F, ()), (-W/2, 0, 90, F, ()), (0, F/2, 0, W, [(0, 13.0, .85, 2.1)]), (0, -F/2, 180, W, [(4.0, 2.0, 0, 2.2)])):
        with E.en(x, y, 0, rz): muro(E, -L/2, L/2, H, "pared", hu); E.caja("muros", "madera", (L, .018, .08), (0, -.009, H - .30), sin="+y") if not hu else None
    with E.en(0, F/2): kit.ventanal(E, -6.5, 6.5, GRUESO/2, base=.85, alto=2.1, modulo=1.3, persianas=.45, sem=4)
    with E.en(-4.0, -F/2 - GRUESO/2, 0, 180):
        kit.marco_puerta(E, 1.9, 2.15); [(E.en(s*.95, 0, 0, 0 if s < 0 else 180).__enter__(), kit.hoja_puerta(E, "madera", .945, 2.14, grupo="puertas"), None) for s in ()]
        for s in (-1, 1):
            with E.en(-.95 if s < 0 else .95, 0, 0, 0 if s < 0 else 180): kit.hoja_puerta(E, "madera", .945, 2.14, grupo="puertas")
    for i, x in enumerate((-6.6, -4.4, -2.2)):
        for j, y in enumerate((-2.7, 1.8)):
            if (i, j) == (2, 0): continue
            with E.en(x, y, 0, 90 if (i + j) % 2 else -90): E.pieza("estante_doble", lambda e: estante_doble(e, 0), .90 + .10*((i*2 + j) % 3)/2)
    # un estante vencido contra el de junto, con los libros regados
    with E.en(-2.25, -2.7, .10, 90, rx=0):
        with E.en(rx=-24): E.pieza("estante_doble", lambda e: estante_doble(e, 0))
    for _ in range(46): kit.libro(E, r.uniform(-1.6, .9), r.uniform(-4.6, -.8), .004 + r.random()*.02, r.uniform(0, 360), r.randrange(7), (r.uniform(.13, .18), r.uniform(.19, .25), r.uniform(.02, .045)), abierto=r.random() < .22)
    for k, (x, y) in enumerate(((2.9, -2.9), (6.0, -2.9), (2.9, .9), (6.0, .9))):
        with E.en(x, y, 0, r.uniform(-3, 3)):
            mesa(E, 2.4, 1.2, .75, "madera", "metal_negro", "mesas"); E.torno("mesas", "metal_amarillo", [(0, 0), (.085, 0), (.09, .012), (.02, .03), (.011, .05), (.011, .33)], (0, 0, .75)); E.extrusion("mesas", "metal_verde", [(-.15, 0), (.15, 0), (.115, .075), (-.115, .075)], .13, (0, 0, 1.07), (90, 0, 0), bisel=.012); E.caja("mesas", "luz", (.22, .08, .004), (0, 0, 1.068), bisel=0)
            for _ in range(5): kit.libro(E, r.uniform(-1.0, 1.0), r.choice((-1, 1))*r.uniform(.25, .42), .752, r.uniform(0, 360), r.randrange(7), abierto=r.random() < .3)
            E.rotulo("objetos", lambda k=k: R.hoja(k + 1), f"hoja{k + 1}", .21, .28, (.55, -.3, .7525), (0, 0, 15*k)); [kit.taza(E, -.6, .1, .752)] if k == 2 else None
            for dx in (-.6, .6):
                for s in (-1, 1): t = r.random() < .28; silla_madera(E, dx + r.uniform(-.1, .1), s*(.92 + r.uniform(0, .25)), (180 if s < 0 else 0) + r.uniform(-18, 18), t)
    with E.en(4.4, 4.7):
        coordinacion_biblio(E)
    # barricada en la puerta: librero acostado, mesa y sillas
    with E.en(-4.0, -5.05, .29, 0, rx=90):
        with E.en(0, 0, -.0): kit._librero(E, 2.0, .95, .34, 5, "madera", 3, False) if False else None
    with E.en(-4.0, -5.35): E.caja("barricada", "madera", (2.3, .42, .04), (0, 0, .02), bisel=.006); [E.caja("barricada", "madera", (2.3, .42, .035), (0, 0, z), bisel=.006) for z in (.46, .92)]; [E.caja("barricada", "madera", (.035, .42, .90), (x, 0, .47), bisel=.006) for x in (-1.13, -.4, .35, 1.13)]; [kit.libro(E, -.9 + k*.23, 0, .95 if k % 3 else .055, 20*k, k) for k in range(9)]
    with E.en(-3.3, -4.55, .0, 12, rx=0):
        with E.en(0, 0, .62, rx=78): mesa(E, 1.8, .9, .72, "madera_clara", "metal_negro", "barricada")
    silla_madera(E, -5.2, -4.5, 60, True); silla_madera(E, -4.6, -4.2, 200, True)
    with E.en(W/2, -1.0, 0, -90): kit.tablero_avisos(E, 0, 0, 1.6, ancho=1.6); kit.extintor(E, -2.2, 0); kit.letrero_texto(E, 2.6, 0, 1.75, "SILENCIO", ancho=.9, alto=.28, fondo="26313a", tipo="negra"); kit.reloj_pared(E, 0, 0, 2.6)
    with E.en(-W/2, 0, 0, 90): [kit.librero(E, -4.6 + k*.92, -.18, 0, sem=k, mat="madera", alto=2.0) for k in range(3)]; kit.letrero_texto(E, 1.6, 0, 1.9, "CONSULTA", ancho=1.0, alto=.24, fondo="5a2f1c", tipo="negra")
    [kit.mochila(E, x, y, 0, a, m, tirada=t) for x, y, a, m, t in ((1.3, 3.7, 20, "tela_azul", False), (1.8, 3.9, -30, "tela_verde", True), (.8, 4.4, 70, "tela_negra", True), (7.3, -4.9, 0, "tela_roja", False))]; [E.hoja("objetos", m, lambda u, v: ((u - .5)*1.6, (v - .5)*.9, .03 + .025*math.sin(u*9)*math.sin(v*7) + .012*math.sin(u*23)), 14, 8, .01, pos=(x, y, 0), rot=(0, 0, a)) for x, y, a, m in ((-.2, 4.7, 10, "tela_gris"), (-1.9, 5.0, -14, "tela_roja"))]; [E.torno("objetos", "liquido_azul", [(0, 0), (.03, 0), (.032, .14), (.013, .17), (.013, .19)], (x, y, 0)) for x, y in ((.4, 4.1), (.55, 4.2), (-1.0, 4.4))]
    [kit.hoja_suelta(E, r.uniform(-7, 7), r.uniform(-5.4, 5), r.uniform(0, 360)) for _ in range(18)]; kit.mancha(E, -3.2, -4.0, (.8, .8), 0, tipo="salpicadura", sem=1); kit.mancha(E, .2, -5.0, (1.3, .5), 12, tipo="arrastre", sem=0)
    E.sombra(-W/2, -F/2, W/2, F/2, px=700)


def silla_madera(E, x, y, rot=0, tirada=False):
    def f(e):
        g = "sillas"; e.caja(g, "madera", (.43, .42, .03), (0, 0, .45), bisel=.010)
        for s in (-1, 1): e.caja(g, "madera", (.036, .036, .44), (s*.185, -.175, .22), bisel=.006); e.caja(g, "madera", (.036, .036, .90), (s*.185, .185, .45), (-3, 0, 0), bisel=.006); e.caja(g, "madera", (.022, .34, .03), (s*.185, 0, .20)); e.caja(g, "madera", (.022, .34, .05), (s*.185, 0, .41))
        [e.caja(g, "madera", (.34, .018, .055), (0, .205 + k*.006, .62 + k*.105), (-3, 0, 0), bisel=.005) for k in range(3)]; [e.caja(g, "madera", (.34, .02, .05), (0, q, .41)) for q in (-.175, .185)]
    with E.en(x, y, .23 if tirada else 0, rot):
        with E.en(ry=90 if tirada else 0): E.pieza("silla_madera", f, 1 - E.r.random()*.12)


def coordinacion_biblio(E):
    g = "mostrador"; E.caja(g, "madera", (3.4, .75, 1.02), (0, 0, .51), bisel=.01); E.caja(g, "madera_clara", (3.55, .90, .04), (0, 0, 1.05), bisel=.012); [E.caja(g, "madera", (.74, .02, .76), (-1.27 + k*.846, -.38, .54), bisel=.01) for k in range(4)]; E.caja(g, "metal_negro", (3.3, .68, .08), (0, 0, .04)); kit.computadora(E, -.7, .12, 1.07, 0, "tabla", g); kit.letrero_texto(E, 0, -.392, .56, "BIBLIOTECA", ancho=1.5, alto=.24, fondo="5a2f1c", tipo="negra")
    [kit.libro(E, .5 + (k % 2)*.02, -.05, 1.07 + k*.037, k*9, k, grupo=g) for k in range(6)]; [kit.libro(E, 1.2, .05, 1.07 + k*.034, -k*7, k + 3, grupo=g) for k in range(4)]; E.torno(g, "cromo", [(.045, 0), (.042, .015), (.02, .03), (.006, .038), (.006, .05), (0, .052)], (.05, -.25, 1.07)); kit.silla(E, -.6, 1.05, 10, "plastico_gris")


# ================================================================ cafetería
def mesa_cafe(E, tirada=False):
    g = "mesas"; E.bloque_redondo(g, "madera_clara", (2.4, .80, .035), (0, 0, .745), .017, seg=2); E.caja(g, "negro", (2.36, .76, .012), (0, 0, .722)); E.caja(g, "metal_negro", (1.9, .05, .05), (0, 0, .30))
    for s in (-1, 1): E.tubo(g, "metal_negro", [(s*.95, 0, .30), (s*.95, 0, .71)], .032); E.tubo(g, "metal_negro", [(s*.95, -.86, .02), (s*.95, -.80, .10), (s*.95, .80, .10), (s*.95, .86, .02)], .024, dobla=.06); [E.tubo(g, "metal_negro", [(s*.95, q*.72, .10), (s*.95, q*.72, .42)], .022) for q in (-1, 1)]; E.tubo(g, "metal_negro", [(s*.95, 0, .10), (s*.95, 0, .32)], .032, tapas=False)
    [E.bloque_redondo("bancas", "plastico_azul", (2.2, .32, .035), (0, q*.72, .44), .016, seg=2) for q in (-1, 1)]


def charola(E, x, y, z, rot=0, comida=True, k=0):
    g = "charolas"
    with E.en(x, y, z, rot):
        E.bloque_redondo(g, "plastico_naranja", (.42, .31, .014), (0, 0, .009), .006, seg=2); [E.caja(g, "plastico_naranja", t, p, bisel=.003) for t, p in (((.42, .010, .018), (0, .150, .018)), ((.42, .010, .018), (0, -.150, .018)), ((.010, .30, .018), (.205, 0, .018)), ((.010, .30, .018), (-.205, 0, .018)))]
        if comida: E.torno(g, "ceramica", [(0, .016), (.07, .016), (.105, .030), (.10, .034), (.068, .021), (0, .021)], (-.06, 0, 0), suave=70); E.esfera(g, ("plastico_amarillo", "carton", "plastico_verde")[k % 3], .055, (-.06, 0, .026), (1, .9, .45)); E.torno(g, "plastico_rojo", [(0, .016), (.026, .016), (.034, .10), (.031, .10), (.024, .02)], (.13, .06, 0)); E.cilindro(g, "papel", .002, .16, (.135, .06, .10), (8, 6, 0), lados=5, bisel=0); E.caja(g, "papel", (.10, .10, .006), (.13, -.07, .018), (0, 0, 12))


def cafeteria(E):
    """1.3 y 1.6: aquí se escondieron los que no alcanzaron la biblioteca; de su techo salió el Cazador de Gancho."""
    W, F, H = 16.0, 12.0, 3.5; r = random.Random(5); hx, hy = 2.4, .4
    E.caja("piso", "loseta_oscura", (W + .3, F + .3, .12), (0, 0, -.06), sin="-z -x +x -y +y"); e = .75         # plafón con el hueco por donde salió la lengua
    [E.caja("techo", "techo", (x1 - x0, y1 - y0, .03), ((x0 + x1)/2, (y0 + y1)/2, H + .015), sin="+z -x +x -y +y") for x0, x1, y0, y1 in ((-W/2, hx - e, -F/2, F/2), (hx + e, W/2, -F/2, F/2), (hx - e, hx + e, -F/2, hy - e), (hx - e, hx + e, hy + e, F/2))]; E.caja("techo", "oscuro", (1.5, 1.5, .02), (hx, hy, H + .5), sin="+z"); [E.caja("techo", "lamina", (1.5 if q else .02, .02 if q else 1.5, .5), (hx + (0 if q else s*.75), hy + (s*.75 if q else 0), H + .27)) for q in (0, 1) for s in (-1, 1)]
    for i in range(4):
        for j in range(3): kit.lampara(E, -6 + i*4, -4 + j*4, H, prendida=(i, j) not in ((2, 1), (3, 0), (0, 2)))
    for x, y, rz, L, hu in ((W/2, 0, -90, F, ()), (-W/2, 0, 90, F, [(-3.0, 1.1, 0, 2.13)]), (0, F/2, 0, W, [(-1.2, 7.6, 1.0, 1.25)]), (0, -F/2, 180, W, [(0, 2.3, 0, 2.3), (-5.2, 4.2, .9, 1.7), (5.2, 4.2, .9, 1.7)])):
        with E.en(x, y, 0, rz): muro(E, -L/2, L/2, H, "pared", hu); E.caja("muros", "azulejo", (L, .006, .90), (0, -.003, .55), sin="+y") if not hu else None; [kit.chorreo(E, -L/2 + 2 + k*4.5, H - .02, 2, 1.1, sem=k % 3, fuerza=.3) for k in range(3)]
    with E.en(0, -F/2, 0, 180):
        for x in (-5.2, 5.2): kit.ventanal(E, x - 2.1, x + 2.1, GRUESO/2, base=.9, alto=1.7, modulo=1.4, persianas=.3, sem=int(x))
        kit.marco_puerta(E, 2.2, 2.27); E.caja("muros", "exterior", (3.0, .004, 2.25), (0, .62, 1.125), sin="+y -x +x -z +z", bisel=0)
        with E.en(-1.1, GRUESO/2, 0, -70): puerta_vidrio(E, 1.09, 2.25)
        with E.en(1.1, GRUESO/2, 0, 180): puerta_vidrio(E, 1.09, 2.25)
    with E.en(-W/2, -3.0 + 6.0, 0, 90): kit.puerta_salon(E, -3.0 - 3.0 + 6.0 - .0, GRUESO/2) if False else None
    with E.en(-W/2, 0, 0, 90): kit.puerta_salon(E, -3.0, GRUESO/2, 0); kit.letrero_salida(E, -3.0, 0, 2.5)
    # cocina detrás del pasaplatos: campana, parrilla, repisas
    with E.en(-1.2, F/2):
        E.caja("barra", "azulejo", (7.6, .02, 1.25), (0, 1.35, 1.62)); E.caja("barra", "acero", (3.0, .7, .45), (-1.4, 1.0, 2.05), bisel=.01); E.caja("barra", "metal_negro", (2.4, .65, .10), (-1.4, .95, 1.06), bisel=.01); [E.torno("barra", "acero", [(0, 0), (.13, 0), (.135, .2), (.128, .2), (.125, .01)], (-2.1 + k*.7, .95, 1.11)) for k in range(3)]; [E.caja("barra", "acero", (2.6, .3, .02), (1.9, 1.15, z)) for z in (1.55, 1.95)]; [E.torno("barra", ("ceramica", "plastico_azul", "acero")[k % 3], [(0, 0), (.07, 0), (.09, .13), (.083, .13), (.06, .01)], (.8 + k*.25, 1.15, 1.56 + .4*(k % 2))) for k in range(9)]; E.caja("barra", "acero", (7.7, .42, .04), (0, .02, 1.0), bisel=.008)
        E.cilindro("barra", "lamina", .12, 7.5, (0, .16, 2.18), (0, 90, 0)); kit.letrero_texto(E, 0, 0, 2.72, "CAFETERÍA", ancho=2.8, alto=.46, fondo="8d2a1f", letra="f6ecd4", tipo="negra")
        [E.rotulo("letreros", lambda k=k: R.cartel(("TORTAS", "TACOS", "JUGOS", "CAFÉ")[k], "MENÚ DEL DÍA", ("a8641f", "7d2d22", "3b7a3f", "3b2417")[k], sem=k + 3), f"menu{k}", .42, .57, (-3.0 + k*.55 + (3.0 if k > 1 else 0), -.004, 2.75 - .02)) for k in range(4)]
    with E.en(-1.2, 4.55):                 # barra de servicio con vitrina y riel para charolas
        E.caja("barra", "acero", (7.2, .80, .86), (0, 0, .45), bisel=.01); [E.caja("barra", "metal_rojo", (7.2/5 - .06, .015, .62), (-2.88 + k*1.44, -.405, .46), bisel=.006) for k in range(5)]; E.caja("barra", "acero", (7.3, .86, .04), (0, 0, .90), bisel=.01); [E.tubo("barra", "acero", [(-3.6, -.50 - k*.09, .86), (3.6, -.50 - k*.09, .86)], .013) for k in range(4)]; [E.caja("barra", "acero", (.03, .40, .03), (-3.4 + k*1.7, -.60, .84)) for k in range(5)]
        E.hoja("barra", "vidrio", lambda u, v: ((u - .5)*5.2, -.36 + .30*(1 - math.cos(v*1.5)), .92 + .42*math.sin(v*1.5)), 1, 6, 0); E.hoja("barra", "vidrio", lambda u, v: ((.5 - u)*5.2, -.36 + .30*(1 - math.cos(v*1.5)), .92 + .42*math.sin(v*1.5)), 1, 6, 0); [E.tubo("barra", "acero", [(x, -.36, .92), (x, -.30, 1.20), (x, -.06, 1.34), (x, .10, 1.34), (x, .10, .92)], .012, dobla=.06) for x in (-2.6, 0, 2.6)]; E.caja("barra", "acero", (5.24, .24, .02), (0, .0, 1.345), bisel=.004)
        for k in range(7): E.caja("barra", "metal_negro", (.60, .42, .02), (-2.25 + k*.75, .10, .925), bisel=.004); [E.esfera("barra", ("carton", "plastico_amarillo", "plastico_verde", "plastico_rojo")[(k + j) % 4], .055, (-2.42 + k*.75 + (j % 3)*.16, .02 + (j//3)*.15, .945), (1, .9, .5)) for j in range(6) if (k*j) % 5 != 3]
        with E.en(3.1, .05, .92): E.bloque_redondo("barra", "plastico_gris", (.40, .42, .12), (0, 0, .06), .02, seg=2); E.caja("barra", "negro", (.34, .02, .16), (0, .05, .22), (18, 0, 0), bisel=.005); [E.caja("barra", "plastico_blanco", (.03, .03, .012), (-.12 + (k % 5)*.06, -.12 + (k//5)*.055, .124), bisel=.003) for k in range(15)]
        [charola(E, -3.25, .0, .92 + k*.018, 2*k, False) for k in range(9)]
    for fi, y in enumerate((-3.9, -1.2, 1.5)):
        for co, x in enumerate((-5.2, -1.3, 4.9 if fi == 1 else 5.2)):
            if (fi, co) in ((0, 2), (2, 0)):
                with E.en(x, y, .86, 8 if fi else -14, rx=96): E.pieza("mesa_cafe", mesa_cafe)
                continue
            a = r.uniform(-7, 7)
            with E.en(x + r.uniform(-.2, .2), y, 0, a): E.pieza("mesa_cafe", mesa_cafe); [r.random() < .75 and charola(E, -.8 + k*.8 + r.uniform(-.1, .1), r.choice((-.19, .19)), .764, r.uniform(-25, 25), r.random() < .8, k) for k in range(3)]
    for _ in range(8): charola(E, r.uniform(-6.5, 6.5), r.uniform(-5.2, 3), .0, r.uniform(0, 360), False)
    for x, y in ((-3.2, -2.55), (3.2, -2.55)): E.caja("columnas", "pared", (.5, .5, H), (x, y, H/2), bisel=.012, sin="-z"); E.caja("columnas", "metal_rojo", (.53, .53, 1.1), (x, y, .55), bisel=.012)
    # la rejilla arrancada, el plafón roto y lo que cayó
    with E.en(hx + .8, hy - .7, .03, 25, rx=6): [E.caja("rejilla", "aluminio", (1.1, .05, .03), (0, s*.52, 0)) for s in (-1, 1)]; [E.caja("rejilla", "aluminio", (.05, 1.1, .03), (s*.52, 0, 0)) for s in (-1, 1)]; [E.caja("rejilla", "aluminio", (1.0, .008, .03), (0, -.44 + k*.098, 0), (30, 0, 0), bisel=0) for k in range(10)]
    [E.extrusion("rejilla", "yeso", [(0, 0), (q, -.03), (q*1.1, q*.7), (.05, q*.8)], .02, (x, y, .012), (0, 0, a), bisel=.002) for q, x, y, a in ((.42, 1.7, .9, 20), (.30, 2.9, 1.2, 80), (.24, 2.0, -.5, 200), (.18, 3.4, .5, 140), (.34, 1.3, .0, 300))]; [E.tubo("rejilla", "negro", [(hx + a, hy + b, H + .3), (hx + a*.9, hy + b, H - .3), (hx + a*.6 + .1, hy + b*.8, H - .75)], .008, dobla=.2) for a, b in ((-.5, .3), (.45, -.4), (.2, .55))]
    kit.mancha(E, hx, hy, (1.5, 1.3), 30, sem=0); kit.mancha(E, hx - 1.7, hy + .2, (2.2, .7), 184, tipo="arrastre", sem=1); kit.mancha(E, hx + .6, hy + .9, (1.0, 1.0), 40, tipo="salpicadura", sem=2); kit.mancha(E, -4.0, 3.2, (1.4, 1.0), 0, mat="mugre", sem=1)
    with E.en(-W/2 + .45, 1.8, 0, 90): kit.expendedora(E, 0, 0)
    with E.en(-W/2 + .40, .5, 0, 90): kit.maquina_cafe(E, 0, 0)
    [bote_grande(E, x, -F/2 + .5) for x in (-2.0, 2.0)]
    with E.en(W/2, 0, 0, -90): kit.extintor(E, 3.6, 0); kit.tablero_avisos(E, 0, 0, 1.6, ancho=2.0); kit.reloj_pared(E, 0, 0, 2.7); kit.letrero_texto(E, -3.4, 0, 1.8, "LÁVESE LAS MANOS", ancho=.9, alto=.30, fondo="1d5b8a", tipo="negra")
    [kit.mochila(E, x, y, 0, a, m, tirada=True) for x, y, a, m in ((-3.4, .2, 30, "tela_azul"), (3.6, -3.4, 110, "tela_gris"), (-6.8, -2.4, 60, "tela_roja"))]; [E.torno("basura", "plastico_rojo", [(0, 0), (.026, 0), (.034, .09), (.031, .09), (.024, .008)], (x, y, .034), (90, 0, a)) for x, y, a in ((-2.6, -2.4, 30), (1.2, -4.2, 90), (.4, 2.3, 200), (6.3, -.1, 10))]; [kit.hoja_suelta(E, r.uniform(-7, 7), r.uniform(-5, 3.4), r.uniform(0, 360)) for _ in range(12)]
    E.sombra(-W/2, -F/2, W/2, F/2, px=700)


def bote_grande(E, x, y):
    with E.en(x, y): E.bloque_redondo("botes", "plastico_gris", (.52, .52, .86), (0, 0, .45), .06, seg=2); E.torno("botes", "metal_negro", [(.36, .86), (.35, .93), (.26, 1.06), (.12, 1.12), (0, 1.13)], suave=80); E.caja("botes", "oscuro", (.30, .02, .14), (0, -.30, .985), (24, 0, 0)); E.rotulo("botes", lambda: R.letrero("BASURA", 110, 50, "2c2f33", "e8e6de", "negra"), "basura", .30, .13, (0, -.2615, .60))
