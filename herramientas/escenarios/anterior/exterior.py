"""El exterior del campus (capítulo 1): la explanada con la fuente seca y el asta, los talleres tres metros más abajo,
el gimnasio y el estacionamiento con el camión azul. Coordenadas: la fachada sur del edificio académico en y = 0
(el edificio hacia +Y); la explanada se extiende hacia -Y. Cada función dibuja en el origen local de E."""
import math, random
import kit

# ------------------------------------------------------------------ explanada
def fuente(E, x, y):
    """Fuente redonda seca: brocal de concreto, fondo de concreto con sarro y hojas, pedestal con tres tazones."""
    with E.en(x, y, 0, 0):
        E.cilindro("fuente", "concreto", 4.2, 0.12, (0, 0, 0.06), lados=40)
        E.cilindro("fuente", "concreto_oscuro", 4.0, 0.02, (0, 0, 0.13), lados=40)
        for k in range(40):
            a = 2*math.pi*k/40
            E.caja("fuente", "concreto", (0.68, 0.38, 0.55), (4.2*math.cos(a), 4.2*math.sin(a), 0.3), rot=(0, 0, math.degrees(a) + 90))
        E.cilindro("fuente", "concreto", 0.35, 1.6, (0, 0, 0.9), lados=16, r2=0.22)
        for z, r in ((1.0, 1.6), (1.75, 1.0), (2.35, 0.55)):
            E.cilindro("fuente", "concreto", r, 0.16, (0, 0, z), lados=28, r2=r*0.7)
        E.cilindro("fuente", "cromo", 0.04, 0.3, (0, 0, 2.6), lados=8)
        r = random.Random(4)
        for _ in range(26):
            a, d = r.uniform(0, 6.3), r.uniform(1.0, 3.8)
            E.caja("hojas", "madera_clara", (0.08, 0.05, 0.004), (d*math.cos(a), d*math.sin(a), 0.145), rot=(0, 0, r.uniform(0, 180)))
        E.caja("fuente", "tierra", (2.2, 1.4, 0.006), (1.6, -1.2, 0.143), rot=(0, 0, 25))     # sarro y lodo seco


def asta(E, x, y):
    """Asta de 12 m sin bandera, con su base de tres escalones y la cuerda suelta golpeando el tubo."""
    with E.en(x, y, 0, 0):
        for k, s in enumerate((3.6, 2.8, 2.0)):
            E.caja("asta", "concreto", (s, s, 0.2), (0, 0, 0.1 + k*0.2))
        E.cilindro("asta", "aluminio", 0.1, 12.0, (0, 0, 6.6), r2=0.05, lados=12)
        E.esfera("asta", "pintura_amarilla", 0.14, (0, 0, 12.66))
        E.cilindro("asta", "tela_blanca", 0.006, 11.0, (0.09, 0.02, 6.2), lados=4)
        E.caja("asta", "aluminio", (0.04, 0.08, 0.2), (0.11, 0, 1.6))


def kiosco_dulces(E, x, y, rot=0):
    """Kiosco de dulces en medio de la explanada: caseta de lámina pintada, techo de lámina a 3 m, mostrador con
    frascos, cortina enrollable a medio bajar."""
    with E.en(x, y, 0, rot):
        E.caja("kiosco", "concreto", (3.6, 3.0, 0.15), (0, 0, 0.075))
        for sx in (-1, 1):
            E.caja("kiosco", "lamina", (0.06, 2.4, 2.4), (sx*1.5, 0.2, 1.35))
        E.caja("kiosco", "lamina", (3.0, 0.06, 2.4), (0, 1.4, 1.35))
        E.caja("kiosco", "pintura_amarilla", (3.06, 2.5, 0.5), (0, 0.15, 2.8))
        E.caja("kiosco", "lamina", (3.0, 0.5, 1.0), (0, -1.0, 0.65))          # mostrador
        E.caja("kiosco", "madera_clara", (3.1, 0.6, 0.05), (0, -1.0, 1.18))
        for k in range(6):
            E.cilindro("kiosco", "vidrio", 0.11, 0.26, (-1.2 + k*0.48, -1.05, 1.34), lados=12)
            E.cilindro("kiosco", ("plastico_rojo", "plastico_amarillo", "plastico_naranja", "plastico_verde")[k % 4], 0.09, 0.15, (-1.2 + k*0.48, -1.05, 1.29), lados=10)
        E.caja("kiosco", "lamina_oxido", (2.9, 0.05, 0.9), (0, -1.28, 2.1))       # cortina a medio bajar
        E.cilindro("kiosco", "lamina", 0.14, 3.0, (0, -1.28, 2.62), rot=(0, 90, 0), lados=12)
        # techo de lámina a 3 m (sobre él brincó Josh)
        for k in range(14):
            E.caja("techo_kiosco", "lamina", (0.27, 4.0, 0.02), (-1.85 + k*0.285, 0, 3.0), rot=(-5, 0, 0))
            E.caja("techo_kiosco", "lamina", (0.04, 4.0, 0.05), (-1.71 + k*0.285, 0, 3.02), rot=(-5, 0, 0))
        for sx in (-1, 1):
            for sy in (-1, 1):
                E.cilindro("kiosco", "fierro", 0.05, 3.0, (sx*1.9, sy*1.9, 1.5), lados=8)
        kit.letrero_texto(E, 0, -1.33, 2.82, "DULCES · REFRESCOS", ancho=2.2, alto=0.3, fondo="plastico_rojo", tam=0.14)


def jardinera(E, x, y, ancho, fondo, arboles=0, sem=0):
    with E.en(x, y, 0, 0):
        E.caja("jardinera", "concreto", (ancho, fondo, 0.45), (0, 0, 0.225))
        E.caja("pasto", "pasto", (ancho - 0.3, fondo - 0.3, 0.05), (0, 0, 0.45))
        r = random.Random(sem)
        for k in range(arboles):
            kit.arbol(E, r.uniform(-ancho/2 + 1.2, ancho/2 - 1.2), r.uniform(-fondo/2 + 1.2, fondo/2 - 1.2), r.uniform(5, 7.5), sem=sem + k)


def explanada(E, largo=72.0, ancho=64.0):
    """La explanada al sur del edificio: andadores de concreto, jardineras con pasto, la fuente seca, el asta a 60 m,
    el kiosco de dulces, bancas, botes, postes de luz con cámaras (la 4, en el poste junto a los talleres, quedó solo
    el soporte doblado) y el auto subido a la jardinera con las puertas abiertas."""
    E.caja("piso", "concreto", (ancho, largo, 0.12), (0, -largo/2, -0.06))
    E.caja("piso", "loseta_oscura", (12.0, largo - 2, 0.02), (0, -largo/2, 0.01))           # andador central
    for x0, x1 in ((-ancho/2 + 2, -6.0), (6.0, ancho/2 - 2)):
        E.caja("piso", "loseta_oscura", (x1 - x0, 6.0, 0.02), ((x0 + x1)/2, -30.0, 0.01))       # andador transversal
    for sx in (-1, 1):
        jardinera(E, sx*19.0, -14.0, 20.0, 18.0, arboles=3, sem=10 + sx)
        jardinera(E, sx*19.0, -47.0, 20.0, 26.0, arboles=4, sem=20 + sx)
        for k in range(4):
            kit.banca(E, sx*7.5, -8.0 - k*12.0, 90*sx)
        kit.bote_basura(E, sx*7.0, -20.0, 0)
        kit.bote_basura(E, sx*7.0, -40.0, 0)
    fuente(E, 0, -22.0)
    asta(E, 0, -60.0)
    kiosco_dulces(E, 12.0, -30.0, rot=0)
    # el auto que se subió a la jardinera con las puertas abiertas (la alarma sonando)
    kit.auto(E, -14.5, -40.0, rot=35, color="plastico_rojo", puertas_abiertas=True, subido=0.45, inclinado=-6)
    E.caja("marcas", "goma", (0.25, 8.0, 0.004), (-11.0, -46.0, 0.004), rot=(0, 0, 35))
    E.caja("marcas", "goma", (0.25, 8.0, 0.004), (-12.4, -45.0, 0.004), rot=(0, 0, 35))
    # postes de luz con cámaras
    for i, (px, py) in enumerate(((-9.5, -4.0), (9.5, -4.0), (-9.5, -34.0), (9.5, -34.0), (-9.5, -64.0), (9.5, -64.0))):
        kit.poste_luz(E, px, py, alto=7.0, camara=True)
    # mochilas, hojas y un zapato: la gente que corrió
    r = random.Random(7)
    for _ in range(18): kit.hoja_suelta(E, r.uniform(-20, 20), r.uniform(-60, -3), r.uniform(0, 180), z=0.03)
    for k in range(4):
        E.caja("objetos", ("plastico_azul", "negro", "plastico_rojo", "plastico_verde")[k], (0.35, 0.22, 0.42), (r.uniform(-5, 5), r.uniform(-50, -10), 0.21), rot=(0, 70 if k % 2 else 0, r.uniform(0, 180)))
    kit.mancha(E, 2.0, -35.0, (1.2, 0.8), 20, z=0.025)
    # borde sur: barandal y escalinata hacia la avenida
    E.caja("borde", "concreto", (ancho, 0.4, 0.6), (0, -largo, 0.3))
    for k in range(6):
        E.caja("borde", "concreto", (12.0, 0.4, 0.15), (0, -largo - 0.4 - k*0.4, -0.15*k - 0.075))


# ------------------------------------------------------------------ talleres (zona baja, −3 m)
def cortina(E, x, y, z):
    """Las tablillas de la cortina metálica, colgando hacia abajo desde (x, y, z)."""
    for k in range(20):
        E.caja("cortina", "lamina_oxido" if k % 7 == 3 else "lamina", (6.1, 0.04, 0.13), (x, y, z - k*0.135))
    E.caja("cortina", "fierro", (6.1, 0.07, 0.06), (x, y, z - 20*0.135))


def talleres(E, cortina_aparte=False):
    """Talleres de mecánica y soldadura, tres metros más abajo que todo lo demás: muro de contención con barandal arriba,
    rampa vehicular que baja desde el nivel de la explanada, nave de block con techo de lámina a dos aguas y un
    respiradero en la cumbrera, la cortina metálica medio abierta, adentro bancos, torno, tambos, llantas, la fosa;
    afuera el contenedor verde (donde se escondía el Alfa) y el poste con la última cámara de BARK."""
    Z = -3.0
    W, F, H = 20.0, 14.0, 5.0
    with E.en(0, 0, Z, 0):
        E.caja("piso", "concreto_oscuro", (W + 16, F + 22, 0.12), (0, -3, -0.06))
        E.caja("piso", "concreto", (W, F, 0.08), (0, 0, 0.04))
        # nave de block
        for x in (-W/2, W/2):
            E.caja("muros", "ladrillo", (0.25, F, H), (x, 0, H/2))
        E.caja("muros", "ladrillo", (W, 0.25, H), (0, F/2, H/2))
        for k in range(4):
            E.caja("ventanas", "vidrio_esmerilado", (2.0, 0.04, 0.8), (-7.5 + k*5.0, F/2 - 0.1, 3.8))
        for x in (-W/2, -3.2, 3.2, W/2):
            E.caja("muros", "fierro", (0.3, 0.3, H), (x, -F/2, H/2))
        E.caja("muros", "ladrillo", (W, 0.25, 1.0), (0, -F/2, H - 0.5))
        for x0, x1 in ((-W/2, -3.2), (3.2, W/2)):
            E.caja("muros", "ladrillo", (x1 - x0 - 0.3, 0.25, H - 1.0), ((x0 + x1)/2, -F/2, (H - 1.0)/2))
        kit.letrero_texto(E, -6.6, -F/2 - 0.15, 3.2, "TALLER DE MÁQUINAS Y HERRAMIENTAS", ancho=5.0, alto=0.4, fondo="plastico_azul", tam=0.16)
        # techo de lámina a dos aguas, armaduras y el respiradero en la cumbrera (la rejilla que se ve desde el cuarto de Zet)
        pend = 8.0
        for lado in (-1, 1):
            for i in range(40):
                x = -W/2 - 0.5 + i*0.53
                E.caja("techo", "lamina", (0.3, F/2 + 0.8, 0.02), (x, lado*(F/4 + 0.2), H + 0.5), rot=(lado*-pend, 0, 0))
                E.caja("techo", "lamina", (0.05, F/2 + 0.8, 0.06), (x + 0.26, lado*(F/4 + 0.2), H + 0.53), rot=(lado*-pend, 0, 0))
        for k in range(5):
            x = -W/2 + 2 + k*4
            E.entre("estructura", "fierro", (x, -F/2, H), (x, 0, H + 1.0), 0.12)
            E.entre("estructura", "fierro", (x, F/2, H), (x, 0, H + 1.0), 0.12)
            E.entre("estructura", "fierro", (x, -F/2, H), (x, F/2, H), 0.1)
        E.caja("techo_respiradero", "lamina", (8.0, 1.2, 0.5), (0, 0, H + 1.25))
        for k in range(16):
            E.caja("techo_respiradero", "fierro", (0.04, 1.25, 0.4), (-3.75 + k*0.5, 0, H + 1.25))
        E.caja("techo_respiradero", "lamina", (8.4, 1.6, 0.04), (0, 0, H + 1.52))
        # cortina metálica de 6 m medio abierta
        E.cilindro("cortina", "lamina_oxido", 0.35, 6.4, (0, -F/2 - 0.1, H - 0.6), rot=(0, 90, 0), lados=14)
        if not cortina_aparte:
            cortina(E, 0, -F/2 - 0.14, H - 1.0)
        # adentro
        for (bx, by) in ((-6.0, 6.2), (6.0, 6.2)):
            E.caja("taller", "madera", (4.0, 0.9, 0.06), (bx, by, 0.95))
            for x in (bx - 1.9, bx + 1.9): E.caja("taller", "fierro", (0.08, 0.8, 0.95), (x, by, 0.47))
            E.caja("taller", "lamina", (4.2, 0.03, 1.4), (bx, F/2 - 0.15, 1.9))
            for j in range(12):
                E.caja("taller", ("fierro", "plastico_rojo", "acero")[j % 3], (0.04, 0.02, 0.35 + 0.1*(j % 3)), (bx - 1.8 + j*0.33, F/2 - 0.18, 1.95))
            E.caja("taller", "acero", (0.25, 0.15, 0.2), (bx + 1.4, by, 1.08))                 # tornillo de banco
        E.caja("torno", "plastico_verde", (2.2, 0.7, 1.05), (-6.0, 1.5, 0.52))
        E.cilindro("torno", "acero", 0.14, 0.6, (-6.6, 1.3, 1.2), rot=(0, 90, 0))
        E.caja("fresadora", "plastico_verde", (0.9, 0.9, 1.9), (-2.5, 4.5, 0.95))
        E.caja("fresadora", "acero", (0.3, 0.6, 0.5), (-2.5, 4.0, 1.5))
        E.caja("soldadura", "plastico_azul", (0.6, 0.5, 0.8), (6.5, 0.5, 0.4))
        for k in range(3): E.cilindro("soldadura", "plastico_verde", 0.12, 1.4, (7.4 + k*0.3, 0.9, 0.7), lados=10)
        E.caja("fosa", "concreto_oscuro", (1.2, 5.0, 0.02), (2.5, -1.5, 0.085))
        E.caja("fosa", "pintura_amarilla", (1.5, 5.3, 0.01), (2.5, -1.5, 0.084))
        kit.auto(E, 2.5, -1.5, rot=90, color="plastico_gris")
        for i, (x, y) in enumerate(((9.2, 5.6), (9.2, 4.8), (8.4, 5.6), (9.2, -5.2))):
            E.cilindro("tambos", ("plastico_azul", "lamina_oxido", "plastico_azul", "plastico_rojo")[i], 0.3, 0.9, (x, y, 0.45), lados=16)
        for i in range(5): E.cilindro("llantas", "goma", 0.34, 0.22, (-9.4, -4.5, 0.11 + i*0.22), lados=16)
        E.caja("taller", "aceite", (2.4, 1.6, 0.005), (-1.0, 0.5, 0.082))
        for k in range(4): kit.lampara(E, -7.5 + k*5.0, 0, H - 0.05, larga=2.0)
        # muro de contención al frente (el nivel de arriba), con barandal; rampa que baja 3 m por el oriente
        E.caja("contencion", "concreto", (W + 16, 0.4, 3.0), (0, -F/2 - 11.0, 1.5))
        for k in range(18):
            E.cilindro("barandal", "fierro", 0.03, 1.0, (-W/2 - 7.5 + k*2.0, -F/2 - 11.0, 3.5), lados=6)
        E.entre("barandal", "fierro", (-W/2 - 8, -F/2 - 11.0, 4.0), (W/2 + 8, -F/2 - 11.0, 4.0), 0.05)
        with E.en(W/2 + 4.5, -F/2 - 2.0, 0, 0):
            largo = 18.0
            E.caja("rampa", "concreto", (5.0, largo, 0.3), (0, -largo/2 + 4.0, 1.5 - 0.15), rot=(-math.degrees(math.atan2(3.0, largo)), 0, 0))
            for k in range(9):
                E.caja("rampa", "pintura_amarilla", (5.0, 0.15, 0.01), (0, 4.0 - 2.0*k - 1.0, 3.0*(k + 0.5)/9 + 0.02))
            E.caja("rampa", "concreto", (0.3, largo, 3.1), (-2.6, -largo/2 + 4.0, 1.55))
        # contenedor verde y poste con la última cámara (la 4: solo el soporte doblado)
        E.caja("contenedor", "plastico_verde", (2.0, 1.2, 1.2), (-W/2 - 3.0, -4.0, 0.6))
        E.caja("contenedor", "plastico_verde", (2.1, 1.3, 0.06), (-W/2 - 3.0, -4.1, 1.24), rot=(8, 0, 0))
        for x in (-W/2 - 3.8, -W/2 - 2.2):
            E.cilindro("contenedor", "goma", 0.1, 0.08, (x, -4.5, 0.1), rot=(90, 0, 0))
        kit.poste_luz(E, -W/2 - 5.0, -F/2 - 3.0, alto=7.0, camara=True, doblado=True)
        kit.poste_luz(E, W/2 + 1.5, -F/2 - 6.0, alto=7.0, camara=True)


# ------------------------------------------------------------------ gimnasio
def gimnasio(E):
    """Gimnasio de duela: nave de 34 x 24 con arcos de acero, cancha de básquet con tableros, gradas de concreto a un
    lado, puerta lateral (por donde entraron los de intercambio) y vestidores."""
    W, F, H = 34.0, 24.0, 9.0
    E.caja("piso", "concreto", (W + 4, F + 4, 0.12), (0, 0, -0.06))
    E.caja("piso", "madera_clara", (W - 2, F - 8, 0.04), (0, -2.0, 0.02))
    # líneas de la cancha
    for x in (-13.0, 13.0):
        E.caja("lineas", "pintura_blanca", (0.06, 15.0, 0.005), (x, -2.0, 0.043))
    for y in (-9.5, 5.5):
        E.caja("lineas", "pintura_blanca", (26.0, 0.06, 0.005), (0, y, 0.043))
    E.caja("lineas", "pintura_blanca", (0.06, 15.0, 0.005), (0, -2.0, 0.043))
    E.cilindro("lineas", "pintura_blanca", 1.8, 0.005, (0, -2.0, 0.044), lados=32)
    E.cilindro("lineas", "madera_clara", 1.74, 0.006, (0, -2.0, 0.045), lados=32)
    for s in (-1, 1):
        E.caja("lineas", "plastico_rojo", (5.8, 4.9, 0.005), (s*10.1, -2.0, 0.043))
        # tablero
        E.caja("tableros", "fierro", (0.15, 0.15, 3.2), (s*14.5, -2.0, 1.6))
        E.entre("tableros", "fierro", (s*14.5, -2.0, 3.0), (s*12.3, -2.0, 3.3), 0.1)
        E.caja("tableros", "vidrio", (0.04, 1.8, 1.05), (s*12.25, -2.0, 3.45))
        E.cilindro("tableros", "plastico_naranja", 0.23, 0.03, (s*11.95, -2.0, 3.05), lados=16)
    # muros, arcos y techo curvo
    for x in (-W/2, W/2):
        E.caja("muros", "ladrillo", (0.3, F, 4.0), (x, 0, 2.0))
    for y in (-F/2, F/2):
        E.caja("muros", "ladrillo", (W, 0.3, 4.0), (0, y, 2.0)) if y > 0 else None
    for x0, x1 in ((-W/2, -2.0), (2.0, W/2)):
        E.caja("muros", "ladrillo", (x1 - x0, 0.3, 4.0), ((x0 + x1)/2, -F/2, 2.0))
    E.caja("muros", "ladrillo", (4.0, 0.3, 1.4), (0, -F/2, 3.3))
    for k in range(7):
        y = -F/2 + k*F/6
        for j in range(12):
            a0, a1 = math.pi*j/12, math.pi*(j + 1)/12
            E.entre("arcos", "acero", (-W/2*math.cos(a0), y, 4.0 + 5.0*math.sin(a0)), (-W/2*math.cos(a1), y, 4.0 + 5.0*math.sin(a1)), 0.25)
    for j in range(16):
        a0, a1 = math.pi*j/16, math.pi*(j + 1)/16
        xm = -W/2*(math.cos(a0) + math.cos(a1))/2
        zm = 4.0 + 5.0*(math.sin(a0) + math.sin(a1))/2
        largo_seg = math.hypot(W/2*(math.cos(a1) - math.cos(a0)), 5.0*(math.sin(a1) - math.sin(a0)))
        ang = math.degrees(math.atan2(5.0*(math.sin(a1) - math.sin(a0)), -W/2*(math.cos(a1) - math.cos(a0))))
        E.caja("techo", "lamina", (largo_seg + 0.05, F + 0.6, 0.04), (xm, 0, zm + 0.15), rot=(0, -ang, 0))
    for y in (-F/2, F/2):
        for j in range(12):
            a = math.pi*(j + 0.5)/12
            E.caja("muros", "lamina", (W/12*0.98, 0.1, 5.0*math.sin(a)), (-W/2*math.cos(a), y, 4.0 + 2.5*math.sin(a)))
    for k in range(6):
        kit.lampara(E, -12 + k*4.8, -2.0, 8.0, larga=1.5)
    # gradas de concreto al norte
    for k in range(6):
        E.caja("gradas", "concreto", (26.0, 0.8, 0.45 + k*0.45), (0, 7.0 + k*0.8, (0.45 + k*0.45)/2))
        E.caja("gradas", "plastico_azul", (26.0, 0.32, 0.04), (0, 6.95 + k*0.8, 0.47 + k*0.45))
    # puerta doble al sur, puerta lateral entreabierta al oriente, vestidores y marcador
    for s in (-1, 1):
        E.caja("puertas", "metal_casillero", (1.9, 0.06, 2.6), (s*0.98, -F/2 - 0.1, 1.3))
    with E.en(W/2 + 0.1, -6.0, 0, 90):
        with E.en(-0.6, 0, 0, 40): E.caja("puertas", "metal_casillero", (1.2, 0.06, 2.2), (0.6, 0, 1.1))
    E.caja("muros", "ladrillo", (0.3, 2.0, 1.8), (W/2, -6.0, 3.1))
    E.caja("vestidores", "azulejo", (8.0, 0.2, 3.0), (-11.0, -10.0, 1.5))
    kit.letrero_texto(E, -11.0, -10.12, 2.4, "VESTIDORES", ancho=1.6, alto=0.25, tam=0.1)
    E.caja("marcador", "negro", (3.0, 0.2, 1.2), (0, F/2 - 0.2, 6.0))
    E.caja("marcador", "rojo_luz", (0.6, 0.02, 0.4), (-0.8, F/2 - 0.31, 6.0)); E.caja("marcador", "rojo_luz", (0.6, 0.02, 0.4), (0.8, F/2 - 0.31, 6.0))
    for k in range(5):
        E.esfera("balones", "plastico_naranja", 0.12, (-6 + k*2.7, -6 + (k % 2)*3, 0.16))
    E.caja("objetos", "plastico_azul", (0.4, 0.25, 0.45), (14.0, -7.0, 0.27))          # la mochila de Vale


# ------------------------------------------------------------------ estacionamiento
def camion(E, x, y, rot=0):
    """El camión azul de transporte de la universidad, 42 asientos, 12 m."""
    with E.en(x, y, 0, rot):
        E.caja("camion", "plastico_azul", (12.0, 2.55, 2.4), (0, 0, 1.75))
        E.caja("camion", "plastico_blanco", (12.02, 2.57, 0.3), (0, 0, 1.15))
        E.caja("camion", "plastico_blanco", (11.8, 2.4, 0.1), (0, 0, 3.0))
        E.caja("camion", "vidrio", (0.05, 2.3, 1.2), (6.01, 0, 2.15))
        for k in range(8):
            for s in (-1, 1):
                E.caja("camion", "vidrio", (1.15, 0.02, 0.85), (-4.6 + k*1.3, s*1.285, 2.3))
        E.caja("camion", "vidrio", (0.9, 0.02, 1.9), (5.1, -1.285, 1.55))          # puerta
        E.caja("camion", "negro", (0.1, 2.4, 0.4), (6.02, 0, 0.75)); E.caja("camion", "negro", (0.1, 2.4, 0.4), (-6.02, 0, 0.75))
        for s in (-1, 1):
            E.caja("camion", "plastico_blanco", (0.03, 0.35, 0.18), (6.03, s*0.9, 1.0))
            E.caja("camion", "rojo_luz", (0.03, 0.3, 0.25), (-6.03, s*0.9, 1.1))
        for dx in (-3.6, 3.8):
            for dy in (-1.1, 1.1):
                E.cilindro("camion", "goma", 0.52, 0.36, (dx, dy, 0.52), rot=(90, 0, 0), lados=16)
                E.cilindro("camion", "aluminio", 0.3, 0.37, (dx, dy, 0.52), rot=(90, 0, 0), lados=10)
        for k in range(10):
            for s in (-1, 1):
                E.caja("asientos", "tela_azul", (0.5, 0.9, 0.5), (-4.8 + k*1.05, s*0.6, 1.1))
                E.caja("asientos", "tela_azul", (0.12, 0.9, 0.7), (-5.0 + k*1.05, s*0.6, 1.6))
        kit.letrero_texto(E, 0, -1.3, 2.05, "UNIVERSIDAD NEW AGE STORM · TRANSPORTE", ancho=6.0, alto=0.01, fondo="plastico_azul", tam=0.22)
        E.caja("camion", "pantalla", (1.6, 0.04, 0.25), (6.03, 0, 2.85), rot=(0, 0, 90))


def estacionamiento(E, W=60.0, F=40.0):
    """Estacionamiento de la zona baja: cajones, coches abandonados con puertas abiertas, el camión azul, postes,
    caseta de acceso, reja perimetral con la reja corrediza doblada (por donde saltó el Arañoide) y la reja de la
    avenida."""
    E.caja("piso", "asfalto", (W, F, 0.12), (0, 0, -0.06))
    for fila in (-1, 1):
        for i in range(19):
            x = -W/2 + 3 + i*3.0
            E.caja("lineas", "pintura_blanca", (0.12, 5.0, 0.01), (x, fila*(F/2 - 4.0), 0.006))
        for i in range(19):
            x = -W/2 + 3 + i*3.0
            E.caja("lineas", "pintura_blanca", (0.12, 5.0, 0.01), (x, fila*5.5, 0.006))
    E.caja("lineas", "pintura_amarilla", (W - 4, 0.15, 0.01), (0, 0, 0.006))
    for k in range(6):
        E.caja("lineas", "pintura_blanca", (1.6, 0.4, 0.01), (-W/2 + 6 + k*9.5, -12.0, 0.006))
    # banquetas y camellón con árboles
    E.caja("camellon", "concreto", (W - 10, 1.6, 0.18), (0, 0, 0.09))
    E.caja("camellon", "pasto", (W - 10.4, 1.2, 0.04), (0, 0, 0.19))
    for k in range(7): kit.arbol(E, -24 + k*8, 0, 5.5, sem=k)
    # reja perimetral
    def tramo(x0, y0, x1, y1):
        n = max(1, int(math.hypot(x1 - x0, y1 - y0) // 2.5))
        for k in range(n + 1):
            E.cilindro("reja", "fierro", 0.04, 2.4, (x0 + (x1 - x0)*k/n, y0 + (y1 - y0)*k/n, 1.2), lados=8)
        for z in (0.1, 1.2, 2.35):
            E.entre("reja", "fierro", (x0, y0, z), (x1, y1, z), 0.04)
        E.entre("reja", "vidrio_esmerilado", (x0, y0, 1.2), (x1, y1, 1.2), 0.01, alto=2.3)
    tramo(-W/2, -F/2, -4.0, -F/2); tramo(4.0, -F/2, W/2, -F/2)
    tramo(-W/2, -F/2, -W/2, F/2); tramo(W/2, -F/2, W/2, F/2)
    # reja corrediza de la avenida, doblada por arriba
    for k in range(9):
        E.cilindro("reja_corrediza", "fierro", 0.035, 2.3, (-4.0 + k*1.0, -F/2 - 0.2, 1.15), lados=8)
    for z in (0.1, 1.15):
        E.entre("reja_corrediza", "fierro", (-4.0, -F/2 - 0.2, z), (4.0, -F/2 - 0.2, z), 0.05)
    E.entre("reja_corrediza", "fierro", (-4.0, -F/2 - 0.2, 2.3), (0.5, -F/2 - 0.2, 2.3), 0.05)
    E.entre("reja_corrediza", "fierro", (0.5, -F/2 - 0.2, 2.3), (2.0, -F/2 - 0.9, 1.7), 0.05)
    E.entre("reja_corrediza", "fierro", (2.0, -F/2 - 0.9, 1.7), (4.0, -F/2 - 0.3, 2.1), 0.05)
    # caseta de acceso con pluma
    with E.en(-7.0, -F/2 + 2.5, 0, 0):
        E.caja("caseta", "pared", (2.4, 2.4, 2.6), (0, 0, 1.3))
        E.caja("caseta", "vidrio", (2.42, 1.6, 1.0), (0, 0, 1.6))
        E.caja("caseta", "concreto", (2.8, 2.8, 0.15), (0, 0, 2.68))
        E.caja("pluma", "plastico_amarillo", (0.4, 0.4, 1.0), (2.0, 0, 0.5))
        E.caja("pluma", "pintura_blanca", (4.5, 0.08, 0.08), (4.3, 0, 1.0), rot=(0, -25, 0))
    # coches
    colores = ("plastico_rojo", "plastico_gris", "plastico_blanco", "negro", "plastico_azul", "plastico_verde", "plastico_beige")
    r = random.Random(11)
    for k in range(14):
        fila = (-1, 1)[k % 2]
        x = -W/2 + 4.5 + (k // 2)*7.5 + r.uniform(-0.3, 0.3)
        y = fila*(F/2 - 4.0)
        kit.auto(E, x, y, rot=90 + r.uniform(-6, 6), color=colores[k % len(colores)], puertas_abiertas=(k % 3 == 0))
    for k in range(5):
        x = -W/2 + 9 + k*9.0
        kit.auto(E, x, -5.5 if k % 2 else 5.5, rot=90 + r.uniform(-15, 15), color=colores[(k + 3) % len(colores)], puertas_abiertas=(k % 2 == 0))
    kit.auto(E, 12.0, -11.0, rot=28, color="plastico_gris", puertas_abiertas=True)       # el que se quedó a media salida
    camion(E, 6.0, 11.0, rot=180)
    for (px, py) in ((-20, -10), (0, -10), (20, -10), (-20, 10), (0, 10), (20, 10)):
        kit.poste_luz(E, px, py, alto=8.0, camara=(px == 0))
    kit.letrero_texto(E, -W/2 + 3.0, -F/2 + 0.6, 2.6, "ESTACIONAMIENTO", ancho=2.6, alto=0.7, tam=0.24)
    E.cilindro("letreros", "fierro", 0.04, 2.2, (-W/2 + 3.0, -F/2 + 0.6, 1.1))
    for _ in range(10):
        kit.hoja_suelta(E, r.uniform(-25, 25), r.uniform(-15, 15), r.uniform(0, 180), z=0.01)
