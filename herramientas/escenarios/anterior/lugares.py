"""Los lugares del edificio académico (capítulo 1), armados con kit.py. Cada función dibuja en coordenadas
locales; el edificio completo (edificio.py) los acomoda piso por piso."""
import math, random
import kit
from kit import ALTO_SALON


def cascaron(E, W, F, H=ALTO_SALON, pared="pared_gris", piso="loseta", puertas=(), ventanas=True, techo=True,
             muro_ventana="N", lamparas=(3.0, 2.4)):
    """Piso, muros (con huecos de puerta en el muro sur/pasillo), ventanal y plafón.
    puertas: [(x_centro, ancho)] en el muro S. El muro N lleva el ventanal."""
    e = 0.15
    E.caja("piso", piso, (W, F, 0.12), (0, 0, -0.06))
    # muro S (pasillo) con puertas
    cur = -W/2
    for (cx, w) in sorted(puertas):
        if cx - w/2 > cur: E.caja("muros", pared, (cx - w/2 - cur, e, H), ((cur + cx - w/2)/2, -F/2, H/2))
        E.caja("muros", pared, (w, e, H - 2.2), (cx, -F/2, 2.2 + (H - 2.2)/2))
        cur = cx + w/2
    if cur < W/2: E.caja("muros", pared, (W/2 - cur, e, H), ((cur + W/2)/2, -F/2, H/2))
    # muros laterales
    for s in (-1, 1):
        E.caja("muros", pared, (e, F, H), (s*W/2, 0, H/2))
    # muro N: antepecho, ventanal y cerramiento
    if ventanas:
        E.caja("muros", "pared", (W, e, 0.95), (0, F/2, 0.475))
        E.caja("muros", "pared", (W, e, H - 2.7), (0, F/2, 2.7 + (H - 2.7)/2))
        kit.ventanal(E, -W/2 + 0.1, W/2 - 0.1, F/2, base=0.95, alto=1.75)
    else:
        E.caja("muros", pared, (W, e, H), (0, F/2, H/2))
    # zoclo
    for (cx, cy, l, rx) in ((0, -F/2 + 0.08, W, 0), (0, F/2 - 0.08, W, 0), (-W/2 + 0.08, 0, F, 90), (W/2 - 0.08, 0, F, 90)):
        E.caja("muros", "zoclo", (l, 0.01, 0.1), (cx, cy, 0.05), rot=(0, 0, rx))
    if techo:
        kit.plafon(E, -W/2, W/2, -F/2, F/2, H, lamparas)


def salon(E, numero="503", estado="normal", sem=0, hoja_aparte=False):
    """Salón de 14 x 10 m: paneles grises, 34 butacas de paleta en 6 filas, pizarrón con las flechas de Ortega,
    escritorio, minisplit que nadie sabía prender y ventanal. estado: "normal" | "503" (la mañana del 1.1) |
    "407" (atrancado con el archivero, libros de Cálculo) | "vacio"."""
    r = random.Random(sem or hash(numero) % 1000)
    W, F = 14.0, 10.0
    cascaron(E, W, F, puertas=[(-W/2 + 1.4, 1.1), (W/2 - 1.4, 1.1)])
    abierta = None if hoja_aparte else (75 if estado == "503" else 0)
    kit.puerta_salon(E, -W/2 + 1.4, -F/2, 0, numero=numero, abierta=abierta)
    kit.puerta_salon(E, W/2 - 1.4, -F/2, 0, numero=None)
    # frente: pizarrón en el muro -X, escritorio del profesor, mesa de la guillotina
    kit.pizarron(E, -W/2 + 0.1, 0, rot=-90, ancho=4.8, flechas=numero in ("503",))
    kit.escritorio(E, -W/2 + 1.8, 1.2, rot=-90)
    kit.silla(E, -W/2 + 1.1, 1.2, rot=-90)
    kit.minisplit(E, -W/2 + 0.2, -3.2, 2.7, rot=-90)
    kit.reloj_pared(E, W/2 - 0.1, 0, 2.6, rot=90)
    kit.bote_basura(E, -W/2 + 0.5, -4.2)
    E.caja("muebles", "madera_clara", (1.0, 0.6, 0.75), (-W/2 + 0.6, 3.8, 0.375))           # mesa de las hojas
    if estado != "503":
        E.caja("muebles", "acero", (0.45, 0.32, 0.06), (-W/2 + 0.6, 3.8, 0.78))           # guillotina de papel
        E.caja("muebles", "acero", (0.42, 0.04, 0.02), (-W/2 + 0.6, 3.66, 0.83), rot=(0, 0, 8))
    else:
        E.caja("muebles", "acero", (0.45, 0.32, 0.06), (-W/2 + 0.6, 3.8, 0.78))           # la guillotina ya sin hoja
    # 34 butacas en 6 filas (6, 6, 6, 6, 5, 5), mirando al pizarrón (-X)
    filas = [6, 6, 6, 6, 5, 5]
    for fi, nb in enumerate(filas):
        x = -W/2 + 3.6 + fi*1.55
        for k in range(nb):
            y = -3.6 + k*1.35 + (0.6 if nb == 5 else 0)
            tirada = estado == "503" and r.random() < 0.3
            floja = (fi == 3 and k == 5)      # «la de enfrente de mí bailaba mucho»
            if estado == "503" and fi == 3 and k == 5:
                kit.butaca(E, x, y, rot=-90 + r.uniform(-25, 25), floja=True); continue
            kit.butaca(E, x + (r.uniform(-0.15, 0.15) if estado != "normal" else 0), y, rot=-90 + (r.uniform(-30, 30) if estado == "503" else 0),
                       tirada=tirada)
    # librero del fondo
    kit.librero(E, W/2 - 0.3, -2.5, rot=90, sem=r.randrange(100))
    kit.librero(E, W/2 - 0.3, -1.5, rot=90, sem=r.randrange(100))
    if estado == "503":
        # mochilas pisoteadas, hojas, la pata de la butaca arrancada y los lentes de Ortega junto al escritorio
        for _ in range(8): kit.hoja_suelta(E, r.uniform(-5, 6), r.uniform(-4.5, 4.5), r.uniform(0, 180))
        for _ in range(5):
            E.caja("mochilas", r.choice(["tela_azul", "negro", "tela_roja", "plastico_gris"]), (0.32, 0.18, 0.42),
                   (r.uniform(-3, 6), r.uniform(-4, 4), 0.1), rot=(80, 0, r.uniform(0, 360)))
        E.caja("objetos", "negro", (0.13, 0.04, 0.03), (-W/2 + 2.6, 0.2, 0.015), rot=(0, 0, 20))  # los lentes, intactos
        E.cilindro("objetos", "cromo", 0.012, 0.5, (2.0, 2.4, 0.012), rot=(90, 0, 30))
        kit.mancha(E, -W/2 + 2.2, -1.6, (1.4, 0.9), 15)
        kit.mancha(E, -W/2 + 1.7, -4.2, (0.5, 0.8), 70)
    if estado == "407":
        # el archivero de cuatro cajones atrancando la puerta y el estante con los libros de Cálculo
        kit.archivero(E, -W/2 + 1.4, -F/2 + 0.45, rot=0)
        kit.librero(E, W/2 - 0.3, 2.5, rot=90, sem=4)
        for _ in range(6): kit.hoja_suelta(E, r.uniform(-5, 6), r.uniform(-4.5, 4.5), r.uniform(0, 180))
        E.caja("objetos", "plastico_blanco", (0.4, 0.28, 0.14), (2.0, F/2 - 0.7, 0.07))                 # botiquín abierto
        E.caja("objetos", "plastico_rojo", (0.4, 0.02, 0.04), (2.0, F/2 - 0.84, 0.15))


def pasillo(E, largo=64.0, ancho=3.6, H=ALTO_SALON, puertas_s=(), puertas_n=(), estado="normal", sem=1,
            casilleros_lados=("N", "S"), ventana_extremo=True):
    """Pasillo con casilleros grises a los dos lados, extintores a la mitad, máquina de café y bebedero.
    puertas_*: [(x, numero)]; el pasillo corre en X de -largo/2 a largo/2."""
    r = random.Random(sem)
    E.caja("piso", "loseta", (largo, ancho, 0.12), (0, 0, -0.06))
    kit.plafon(E, -largo/2, largo/2, -ancho/2, ancho/2, H, lamparas_cada=(4.0, ancho))
    huecos = {"S": [x for x, _ in puertas_s], "N": [x for x, _ in puertas_n]}
    for lado, y in (("S", -ancho/2), ("N", ancho/2)):
        xs = sorted(huecos[lado])
        cur = -largo/2
        for x in xs:
            if x - 0.6 > cur: E.caja("muros", "pared", (x - 0.6 - cur, 0.15, H), ((cur + x - 0.6)/2, y, H/2))
            E.caja("muros", "pared", (1.2, 0.15, H - 2.2), (x, y, 2.2 + (H - 2.2)/2))
            cur = x + 0.6
        if cur < largo/2: E.caja("muros", "pared", (largo/2 - cur, 0.15, H), ((cur + largo/2)/2, y, H/2))
        # casilleros entre puertas
        if lado in casilleros_lados:
            libres = [-largo/2 + 0.5] + [v for x in xs for v in (x - 0.8, x + 0.8)] + [largo/2 - 0.5]
            for a, b in zip(libres[::2], libres[1::2]):
                n = int((b - a) / 0.38)
                if n < 2: continue
                rot = 0 if lado == "S" else 180
                x0 = a if lado == "S" else b
                yy = y + (0.3 if lado == "S" else -0.3)
                abiertos = [i for i in range(n) if estado != "normal" and r.random() < 0.15]
                kit.casillero(E, x0, yy, rot, n=n, abierto=abiertos, sem=r.randrange(1000))
        for x, num in (puertas_s if lado == "S" else puertas_n):
            kit.puerta_salon(E, x, y, 0 if lado == "S" else 180, numero=num)
    # extremos: ventana al sur (oeste en coordenadas locales) y muro
    if ventana_extremo:
        E.caja("muros", "pared", (0.15, ancho, 0.95), (-largo/2, 0, 0.475))
        E.caja("muros", "pared", (0.15, ancho, H - 2.7), (-largo/2, 0, 2.7 + (H - 2.7)/2))
        with E.en(-largo/2, 0, 0, 90): kit.ventanal(E, -ancho/2 + 0.1, ancho/2 - 0.1, 0)
    else:
        E.caja("muros", "pared", (0.15, ancho, H), (-largo/2, 0, H/2))
    E.caja("muros", "pared", (0.15, ancho, H), (largo/2, 0, H/2))
    # extintor a la mitad, máquina de café, bebedero y tableros
    kit.extintor(E, 0.0, ancho/2 - 0.02, rot=180)
    kit.maquina_cafe(E, largo/2 - 1.0, ancho/2 - 0.5, rot=180)
    kit.tablero_avisos(E, -6, ancho/2 - 0.03, rot=180)
    kit.letrero_salida(E, largo/2 - 0.1, 0, 2.6, rot=90)
    kit.letrero_salida(E, -largo/2 + 0.1, 0, 2.6, rot=-90)
    if estado != "normal":
        for _ in range(int(largo / 3)): kit.hoja_suelta(E, r.uniform(-largo/2, largo/2), r.uniform(-ancho/2 + 0.4, ancho/2 - 0.4), r.uniform(0, 180))


def pasillo_quinto(E):
    """1.2: «Sesenta y cuatro metros de casilleros grises»: casilleros abiertos, hojas, una mancha larga en la
    pared, un zapato, un vaso de café derramado, la gorra de Mauricio y el casillero atravesado en el 504."""
    xs = [-24, -10, 6, 20]
    pasillo(E, 64, 3.6, puertas_s=[(x, f"50{i + 1}") for i, x in enumerate(xs)],
            puertas_n=[(x, f"50{i + 5}") for i, x in enumerate(xs)], estado="caos", sem=5)
    r = random.Random(9)
    kit.mancha(E, -14, 1.79, (2.6, 0.5), 0, z=1.0)                                   # la mano arrastrada en la pared
    E.caja("manchas", "sangre", (2.6, 0.004, 0.5), (-14, 1.72, 1.1), rot=(0, 8, 0))
    E.caja("objetos", "negro", (0.28, 0.11, 0.1), (-6, -0.6, 0.05), rot=(0, 0, 30))  # un zapato
    E.cilindro("objetos", "papel", 0.04, 0.1, (12, 0.8, 0.04), rot=(90, 0, 70))      # vaso de café
    kit.mancha(E, 12.3, 0.95, (0.6, 0.35), 20, mat="aceite")
    E.cilindro("objetos", "tela_roja", 0.11, 0.07, (-20, 0.3, 0.035))                # la gorra al revés de Mauricio
    E.caja("objetos", "tela_roja", (0.1, 0.12, 0.015), (-19.88, 0.3, 0.01))
    # el 504 (lado N, x=-24): casillero atravesado frente a la puerta, dos butacas y un bote encima
    with E.en(-24, 1.2, 0, 8):
        kit.casillero(E, -0.95, 0, 0, n=5, sem=3)
    kit.butaca(E, -24.3, 1.0, 40, tirada=True)
    kit.bote_basura(E, -23.4, 0.9, 30, tirado=True)
    # al fondo, junto a la ventana del extremo sur, la bolita
    kit.mancha(E, -30.5, 0.2, (1.6, 1.4), 30)


def cuarto_limpieza(E):
    """El cuarto de limpieza del quinto donde se encerró Zet toda la mañana: por la rejilla se ve todo el taller."""
    W, F, H = 3.2, 2.6, 3.0
    E.caja("piso", "concreto", (W, F, 0.1), (0, 0, -0.05))
    for s in (-1, 1): E.caja("muros", "pared", (0.15, F, H), (s*W/2, 0, H/2))
    E.caja("muros", "pared", (W, 0.15, H), (0, F/2, H/2))
    E.caja("muros", "pared", (W - 1.1, 0.15, H), (0.55, -F/2, H/2))
    E.caja("muros", "pared", (1.1, 0.15, H - 2.1), (-W/2 + 0.55, -F/2, 2.1 + (H - 2.1)/2))
    kit.puerta_salon(E, -W/2 + 0.55, -F/2, 0, mat="metal_casillero", abierta=-70)
    E.caja("techo", "concreto", (W, F, 0.1), (0, 0, H + 0.05))
    kit.lampara(E, 0, 0, H, larga=0.6)
    # la rejilla de ventilación hacia el taller (muro N, arriba)
    E.caja("rejilla", "aluminio", (0.6, 0.04, 0.35), (0.6, F/2 - 0.08, 2.2))
    for k in range(7): E.caja("rejilla", "negro", (0.55, 0.05, 0.015), (0.6, F/2 - 0.09, 2.06 + k*0.045))
    E.caja("rejilla", "negro", (0.4, 0.4, 0.3), (0.6, F/2 + 0.2, 2.2))                    # ducto detrás
    # estantes metálicos con productos
    with E.en(W/2 - 0.3, 0.2, 0, 90):
        for z in (0.1, 0.6, 1.1, 1.6, 2.0):
            E.caja("estantes", "metal_casillero", (1.8, 0.45, 0.02), (0, 0, z))
            for k in range(7):
                E.cilindro("productos", ["plastico_azul", "plastico_blanco", "plastico_amarillo", "plastico_verde"][k % 4], 0.06, 0.25,
                           (-0.8 + k*0.26, 0.05, z + 0.135), lados=8)
        for s in (-1, 1):
            for t in (-1, 1): E.caja("estantes", "metal_casillero", (0.03, 0.03, 2.1), (s*0.88, t*0.2, 1.05))
    # carrito de limpieza amarillo con cubeta y exprimidor
    with E.en(-0.6, 0.6, 0, 20):
        E.caja("carrito", "plastico_amarillo", (0.95, 0.5, 0.08), (0, 0, 0.15))
        E.caja("carrito", "plastico_amarillo", (0.05, 0.5, 0.8), (0.45, 0, 0.55))
        E.caja("carrito", "plastico_amarillo", (0.45, 0.45, 0.35), (-0.22, 0, 0.37))
        E.caja("carrito", "plastico_gris", (0.3, 0.3, 0.2), (-0.22, 0, 0.62))
        E.caja("carrito", "negro", (0.35, 0.4, 0.5), (0.2, 0, 0.5))                       # bolsa de basura
        for dx in (-0.4, 0.4):
            for dy in (-0.2, 0.2): E.cilindro("carrito", "goma", 0.05, 0.04, (dx, dy, 0.05), rot=(90, 0, 0))
    # trapeadores y escobas recargados en la esquina, cubetas, tarja
    for k in range(4):
        E.entre("trapeadores", "madera_clara", (-W/2 + 0.2 + k*0.12, F/2 - 0.25, 0.05), (-W/2 + 0.1 + k*0.12, F/2 - 0.12, 1.4), 0.025)
        E.caja("trapeadores", "tela_blanca" if k % 2 else "plastico_rojo", (0.25, 0.08, 0.12), (-W/2 + 0.2 + k*0.12, F/2 - 0.25, 0.08))
    E.cilindro("cubetas", "plastico_azul", 0.15, 0.3, (-W/2 + 0.9, F/2 - 0.35, 0.15), r2=0.17)
    E.cilindro("cubetas", "plastico_rojo", 0.15, 0.3, (-W/2 + 1.25, F/2 - 0.3, 0.15), r2=0.17)
    E.caja("tarja", "concreto", (0.7, 0.5, 0.35), (0.1, -F/2 + 0.4, 0.55))
    E.cilindro("tarja", "cromo", 0.015, 0.3, (0.1, -F/2 + 0.2, 0.85))
    # la silla de Zet frente a la rejilla, una cubeta volteada para subirse, el calendario y las llaves en un clavo
    kit.silla(E, 0.6, F/2 - 0.7, 180, mat="plastico_gris")
    E.cilindro("cubetas", "plastico_gris", 0.17, 0.32, (0.9, F/2 - 0.35, 0.16), r2=0.15)
    E.caja("calendario", "papel", (0.35, 0.01, 0.5), (-W/2 + 0.09, -0.3, 1.6), rot=(0, 0, 90))
    E.caja("calendario", "plastico_rojo", (0.35, 0.012, 0.08), (-W/2 + 0.09, -0.3, 1.85), rot=(0, 0, 90))
    E.cilindro("objetos", "papel", 0.04, 0.1, (0.15, -F/2 + 0.4, 0.78))               # el café de la mañana


def bano(E):
    """El baño del tercero, donde arañaron a Saúl: azulejo blanco, lavabos, espejo y cubículos."""
    W, F, H = 6.0, 5.0, 3.0
    E.caja("piso", "azulejo", (W, F, 0.1), (0, 0, -0.05))
    for s in (-1, 1): E.caja("muros", "azulejo", (0.15, F, H), (s*W/2, 0, H/2))
    E.caja("muros", "azulejo", (W, 0.15, H), (0, F/2, H/2))
    E.caja("muros", "azulejo", (W - 1.1, 0.15, H), (0.55, -F/2, H/2))
    E.caja("muros", "azulejo", (1.1, 0.15, H - 2.1), (-W/2 + 0.55, -F/2, 2.1 + (H - 2.1)/2))
    kit.puerta_salon(E, -W/2 + 0.55, -F/2, 0, abierta=-35)
    kit.plafon(E, -W/2, W/2, -F/2, F/2, H, (3.0, 2.5))
    # lavabos y espejo en el muro O
    E.caja("lavabos", "concreto", (0.6, 2.6, 0.08), (-W/2 + 0.35, 0.5, 0.85))
    for k in range(3):
        E.cilindro("lavabos", "plastico_blanco", 0.2, 0.12, (-W/2 + 0.35, -0.3 + k*0.8, 0.86), r2=0.16)
        E.cilindro("lavabos", "cromo", 0.015, 0.22, (-W/2 + 0.15, -0.3 + k*0.8, 0.98))
    E.caja("lavabos", "cromo", (0.02, 2.4, 0.9), (-W/2 + 0.08, 0.5, 1.55))
    # cubículos al E
    for k in range(3):
        y = -1.6 + k*1.3
        E.caja("cubiculos", "plastico_beige", (1.4, 0.03, 1.8), (W/2 - 0.7, y - 0.65, 1.1))
        with E.en(W/2 - 1.4, y, 0, 0 if k != 1 else 0):
            with E.en(0, -0.55, 0, 0 if k != 1 else -60):
                E.caja("cubiculos", "plastico_beige", (0.03, 1.1, 1.8), (0, 0.55, 1.1))
        E.cilindro("cubiculos", "plastico_blanco", 0.2, 0.4, (W/2 - 0.35, y, 0.2))
        E.caja("cubiculos", "plastico_blanco", (0.2, 0.42, 0.35), (W/2 - 0.12, y, 0.6))
    E.caja("cubiculos", "plastico_beige", (1.4, 0.03, 1.8), (W/2 - 0.7, 2.25, 1.1))
    kit.bote_basura(E, -W/2 + 0.4, -1.9)
    for _ in range(4): kit.hoja_suelta(E, random.uniform(-2, 2), random.uniform(-2, 2), random.uniform(0, 90))
    kit.mancha(E, 0.5, -0.4, (0.8, 0.6), 30)


def pasillo_laboratorios(E, largo=40.0):
    """1.3: el pasillo del segundo piso: olía a alcohol, la mitad de las lámparas apagadas y las de emergencia
    verdes; las puertas no tienen ventanilla sino lector de tarjeta con la lucecita en rojo."""
    ancho, H = 3.0, ALTO_SALON
    E.caja("piso", "loseta_oscura", (largo, ancho, 0.12), (0, 0, -0.06))
    E.caja("techo", "techo", (largo, ancho, 0.03), (0, 0, H + 0.015))
    for i in range(int(largo / 4)):
        x = -largo/2 + 2 + i*4
        if i % 2 == 0: kit.lampara(E, x, 0, H)
        else:
            E.caja("lamparas", "aluminio", (1.26, 0.32, 0.06), (x, 0, H - 0.03))
            E.caja("lamparas", "plastico_gris", (1.22, 0.26, 0.015), (x, 0, H - 0.065))       # apagada
        E.caja("emergencia", "plastico_blanco", (0.3, 0.1, 0.12), (x + 1.5, ancho/2 - 0.08, 2.75))
        E.caja("emergencia", "verde_salida", (0.25, 0.01, 0.06), (x + 1.5, ancho/2 - 0.135, 2.73))
    puertas = [-14, -6, 2, 10]
    for lado, y in (("S", -ancho/2), ("N", ancho/2)):
        cur = -largo/2
        for x in puertas:
            E.caja("muros", "pared", (x - 0.6 - cur, 0.15, H), ((cur + x - 0.6)/2, y, H/2))
            E.caja("muros", "pared", (1.2, 0.15, H - 2.2), (x, y, 2.2 + (H - 2.2)/2))
            cur = x + 0.6
        E.caja("muros", "pared", (largo/2 - cur, 0.15, H), ((cur + largo/2)/2, y, H/2))
        for i, x in enumerate(puertas):
            num = f"20{i + 1 if lado == 'N' else i + 5}"
            rot = 0 if lado == "S" else 180
            with E.en(x, y, 0, rot):
                for s in (-1, 1): E.caja("puertas", "aluminio", (0.06, 0.26, 2.15), (s*0.53, 0, 1.075))
                E.caja("puertas", "aluminio", (1.12, 0.26, 0.06), (0, 0, 2.18))
                E.caja("puertas", "metal_casillero", (1.0, 0.05, 2.1), (0, 0, 1.05))
                E.caja("puertas", "cromo", (0.12, 0.07, 0.03), (0.38, -0.04, 1.0))
                E.caja("lectores", "negro", (0.08, 0.03, 0.12), (0.75, -0.14, 1.25))
                E.caja("lectores", "rojo_luz", (0.02, 0.01, 0.02), (0.75, -0.158, 1.29))
                kit.letrero_texto(E, 0.75, -0.14, 1.95, num, ancho=0.3, alto=0.14, tam=0.08)
    for s in (-1, 1): E.caja("muros", "pared", (0.15, ancho, H), (s*largo/2, 0, H/2))
    kit.letrero_texto(E, -largo/2 + 0.1, 0, 2.5, "LABORATORIOS DE INVESTIGACIÓN", rot=-90, ancho=2.4, alto=0.3, tam=0.11)
    kit.extintor(E, -2, ancho/2 - 0.02, rot=180)
    E.caja("objetos", "plastico_blanco", (0.6, 0.6, 1.0), (largo/2 - 1, ancho/2 - 0.4, 0.5))     # contenedor RPBI
    E.caja("objetos", "plastico_rojo", (0.62, 0.62, 0.05), (largo/2 - 1, ancho/2 - 0.4, 1.02))


def vestibulo(E):
    """Planta baja del edificio académico: la puerta de vidrio (rota desde la mañana), la caseta de don Ramiro con
    su taza de café en el mostrador, la ventanilla de servicios escolares donde Elena sellaba constancias, el
    mostrador de la coordinación con el teléfono descolgado y el vaso de lápices, el tablero de corcho con el
    cartel de la feria de proyectos, el elevador con su letrero de fuera de servicio y la escalera principal."""
    W, F, H = 18.0, 14.0, 4.2
    E.caja("piso", "loseta", (W, F, 0.12), (0, 0, -0.06))
    kit.plafon(E, -W/2, W/2, -F/2, F/2, H, (4.0, 3.5))
    # fachada S de vidrio con la puerta doble rota
    for s in (-1, 1):
        x0, x1 = (1.3, W/2) if s > 0 else (-W/2, -1.3)
        E.caja("fachada", "vidrio", (x1 - x0, 0.03, H), ((x0 + x1)/2, -F/2, H/2))
        for k in range(int((x1 - x0) / 1.5) + 1):
            E.caja("fachada", "aluminio", (0.08, 0.15, H), (x0 + k*1.5 if s > 0 else x1 - k*1.5, -F/2, H/2))
    E.caja("fachada", "aluminio", (W, 0.15, 0.1), (0, -F/2, H - 0.05))
    E.caja("fachada", "aluminio", (2.6, 0.15, 0.1), (0, -F/2, 2.4))
    with E.en(-1.3, -F/2, 0, 0):                     # hoja izquierda: solo el marco, el vidrio en el piso
        E.caja("puertas", "aluminio", (1.25, 0.06, 0.06), (0.62, 0, 0.05))
        E.caja("puertas", "aluminio", (1.25, 0.06, 0.06), (0.62, 0, 2.35))
        E.caja("puertas", "aluminio", (0.06, 0.06, 2.3), (0.03, 0, 1.2)); E.caja("puertas", "aluminio", (0.06, 0.06, 2.3), (1.22, 0, 1.2))
    with E.en(1.3, -F/2, 0, -160):                   # hoja derecha abierta
        E.caja("puertas", "vidrio", (1.25, 0.02, 2.3), (0.62, 0, 1.2))
        E.caja("puertas", "aluminio", (0.06, 0.06, 2.3), (1.22, 0, 1.2))
    r = random.Random(3)
    for _ in range(40):                              # vidrios rotos
        E.caja("vidrios", "vidrio", (r.uniform(0.05, 0.25), r.uniform(0.05, 0.25), 0.006), (r.uniform(-2, 1), -F/2 + r.uniform(0.1, 2.5), 0.004),
               rot=(0, 0, r.uniform(0, 180)))
    # muros E, O y N
    E.caja("muros", "pared", (0.2, F, H), (-W/2, 0, H/2)); E.caja("muros", "pared", (0.2, F, H), (W/2, 0, H/2))
    E.caja("muros", "pared", (W, 0.2, H), (0, F/2, H/2))
    # caseta de vigilancia (caseta uno) a la derecha de la entrada
    with E.en(5.2, -3.8, 0, 0):
        E.caja("caseta", "plastico_beige", (2.4, 0.08, 1.05), (0, -1.0, 0.525))
        E.caja("caseta", "plastico_beige", (0.08, 2.0, 1.05), (-1.2, 0, 0.525))
        E.caja("caseta", "madera_clara", (2.5, 0.45, 0.04), (0, -1.0, 1.08))                       # mostrador
        E.caja("caseta", "vidrio", (2.4, 0.02, 1.2), (0, -1.0, 1.7)); E.caja("caseta", "vidrio", (0.02, 2.0, 1.2), (-1.2, 0, 1.7))
        E.caja("caseta", "aluminio", (2.5, 0.08, 0.06), (0, -1.0, 2.32)); E.caja("caseta", "aluminio", (0.08, 2.0, 0.06), (-1.2, 0, 2.32))
        E.caja("caseta", "plastico_beige", (2.5, 2.1, 0.06), (0, 0, 2.38))
        E.cilindro("caseta", "plastico_blanco", 0.045, 0.1, (0.6, -1.05, 1.15))                     # su taza de café
        E.caja("caseta", "plastico_beige", (0.35, 0.25, 0.04), (-0.3, -0.95, 1.12))                 # libreta de visitas
        E.caja("caseta", "negro", (0.08, 0.06, 0.14), (0.9, -0.95, 1.17))                           # cargador de la radio (vacío)
        E.caja("caseta", "negro", (0.4, 0.3, 0.3), (0.2, 0.5, 0.95)); E.caja("caseta", "pantalla", (0.36, 0.01, 0.26), (0.2, 0.34, 1.0))
        kit.silla(E, 0.2, 0, 180)
        kit.letrero_texto(E, 0, -1.04, 2.2, "CASETA 1 · VIGILANCIA", ancho=1.6, alto=0.18, tam=0.08)
    # ventanilla de servicios escolares (muro O)
    with E.en(-W/2 + 0.1, 0, 0, -90):
        E.caja("ventanilla", "madera", (4.0, 0.3, 1.1), (0, -0.15, 0.55))
        E.caja("ventanilla", "madera_clara", (4.1, 0.45, 0.04), (0, -0.2, 1.12))
        E.caja("ventanilla", "vidrio", (4.0, 0.02, 1.2), (0, -0.05, 1.75))
        for k in range(3): E.caja("ventanilla", "aluminio", (0.05, 0.05, 1.2), (-2 + k*2, -0.05, 1.75))
        kit.letrero_texto(E, 0, -0.08, 2.65, "SERVICIOS ESCOLARES", ancho=2.6, alto=0.3, tam=0.14)
        kit.reloj_pared(E, 1.6, -0.05, 2.65)                                                            # el reloj que señaló Elena
        E.caja("ventanilla", "negro", (0.15, 0.12, 0.1), (-1.0, -0.25, 1.19))                           # el sello
    # mostrador de la coordinación con el teléfono descolgado y el vaso de lápices
    with E.en(-4.5, 4.5, 0, 0):
        E.caja("coordinacion", "madera", (3.2, 0.7, 1.05), (0, 0, 0.525))
        E.caja("coordinacion", "madera_clara", (3.3, 0.8, 0.04), (0, 0, 1.07))
        E.caja("coordinacion", "negro", (0.2, 0.18, 0.08), (-0.9, 0, 1.13))
        E.caja("coordinacion", "negro", (0.22, 0.06, 0.05), (-0.75, -0.25, 1.11), rot=(0, 0, 30))        # auricular descolgado
        E.cilindro("coordinacion", "plastico_azul", 0.045, 0.11, (0.4, 0, 1.145))
        for k in range(6): E.cilindro("coordinacion", "plastico_amarillo", 0.004, 0.18, (0.4 + (k % 3 - 1)*0.015, (k // 3 - 0.5)*0.02, 1.22), lados=6)
        E.caja("coordinacion", "negro", (0.5, 0.04, 0.32), (0.9, 0.1, 1.3)); E.caja("coordinacion", "pantalla", (0.46, 0.01, 0.28), (0.9, 0.075, 1.3))
    kit.tablero_avisos(E, 1.0, F/2 - 0.12, rot=180, ancho=1.8)
    kit.letrero_texto(E, 1.0, F/2 - 0.14, 2.15, "FERIA DE PROYECTOS", rot=180, ancho=1.0, alto=0.16, fondo="plastico_naranja", tam=0.07)
    E.cilindro("objetos", "plastico_amarillo", 0.004, 0.17, (1.1, F/2 - 0.16, 1.6), rot=(90, 0, 0), lados=6)   # el lápiz clavado
    # elevador con la hoja de cuaderno pegada con cinta canela
    with E.en(6.5, F/2 - 0.1, 0, 180):
        E.caja("elevador", "acero", (1.6, 0.1, 2.4), (0, 0, 1.2))
        E.caja("elevador", "negro", (0.01, 0.11, 2.2), (0, 0, 1.1))
        E.caja("elevador", "acero", (0.1, 0.05, 0.25), (1.0, -0.03, 1.2))
        E.caja("elevador", "papel", (0.21, 0.005, 0.28), (0.25, -0.06, 1.5), rot=(0, 4, 0))
        E.caja("elevador", "carton", (0.25, 0.006, 0.04), (0.25, -0.062, 1.65))
        E.texto("elevador", "plumon_azul", "FUERA DE\\nSERVICIO", (0.25, -0.065, 1.5), tam=0.04, grosor=0.001)
    # banca del vestíbulo (la que atravesó Elena) y escalera principal al fondo
    kit.banca(E, -0.5, -F/2 + 1.2, 10)
    kit.letrero_texto(E, -W/2 + 2.5, F/2 - 0.12, 2.9, "EDIFICIO ACADÉMICO", rot=180, ancho=3.0, alto=0.4, tam=0.2, fondo="plastico_blanco", letra="plastico_azul")
    kit.letrero_salida(E, 0, -F/2 + 0.12, 2.6)
    kit.extintor(E, W/2 - 0.02, 2.0, rot=90)
    kit.expendedora(E, W/2 - 0.5, -1.0, rot=90)
