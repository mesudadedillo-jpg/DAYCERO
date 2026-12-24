"""Los escenarios nuevos del libro (capítulo 1). Cada función arma uno y devuelve (objetos, ficha).
Medidas sacadas del texto cuando el libro las da (el laboratorio mide catorce por diez)."""
import math, random
from base import Escenario, animar_objeto

ALTO = 3.2


def laboratorio():
    """1.3: «Dos mesas largas de laboratorio con cubierta negra, una campana de extracción, tres refrigeradores con
    puerta de vidrio y, al fondo, la puerta metálica de un cuarto frío con una ventanita redonda a la altura de la cara.»
    1.5: la bata limpia colgada en la ventanita; del otro lado la doctora Paredes golpea con las palmas abiertas."""
    E = Escenario("laboratorio")
    W, F = 14, 10
    E.cuarto(W, F, ALTO, huecos=[("S", -5.2, 1.1, 0, 2.2, "puerta"), ("O", 0, 7.0, 1.0, 1.5, "ventana"),
                                ("N", 4.5, 1.2, 0, 2.2, "puerta")], piso="loseta", pared="pared_gris", lamparas=(3, 3))
    # dos mesas largas: mueble blanco, cubierta negra, tarjas, llaves de gas y bancos
    for y in (-1.6, 1.4):
        E.caja("mesas", "plastico_blanco", (6.4, 1.1, 0.86), (-0.6, y, 0.43))
        E.caja("mesas", "cubierta_negra", (6.6, 1.3, 0.05), (-0.6, y, 0.885))
        E.caja("mesas", "cubierta_negra", (6.6, 0.08, 0.4), (-0.6, y, 1.11))          # repisa central
        for x in (-3.2, -0.6, 2.0):
            E.caja("mesas", "acero", (0.45, 0.35, 0.04), (x, y + 0.35, 0.9))           # tarja
            E.cilindro("mesas", "cromo", 0.015, 0.35, (x, y + 0.5, 1.07))
            E.entre("mesas", "cromo", (x, y + 0.5, 1.24), (x, y + 0.38, 1.24), 0.02)
        for x in (-3.6, -1.8, 0.0, 1.8, 2.2):
            E.cilindro("mesas", "cromo", 0.012, 0.12, (x, y, 1.37))                    # llaves de gas
        for x in (-3.5, -2.0, -0.5, 1.0, 2.4):
            for lado in (-1, 1):
                yy = y + lado*0.95
                E.cilindro("bancos", "negro", 0.18, 0.05, (x, yy, 0.68))
                E.cilindro("bancos", "cromo", 0.02, 0.66, (x, yy, 0.33))
                E.cilindro("bancos", "cromo", 0.2, 0.02, (x, yy, 0.25))
    # cristalería en las mesas y los dos frascos de Sofía «que parecían iguales»
    random.seed(3)
    for i in range(12):
        x = -3.6 + random.random()*6.0; y = random.choice((-1.6, 1.4)) + random.uniform(-0.35, 0.2)
        E.cilindro("cristaleria", "vidrio", 0.04, 0.16, (x, y, 0.99), r2=0.012 if i % 3 else 0.04)
    for k, x in enumerate((2.6, 2.75)):
        E.cilindro("frascos", "vidrio", 0.045, 0.12, (x, 1.25, 0.97))
        E.cilindro("frascos", "plastico_blanco", 0.047, 0.03, (x, 1.25, 1.045))
        E.caja("frascos", "papel", (0.06, 0.005, 0.05), (x, 1.2, 0.97))
    # campana de extracción contra el muro oriente
    E.caja("campana", "plastico_blanco", (1.0, 1.8, 0.9), (6.4, -2.8, 0.45))
    E.caja("campana", "cubierta_negra", (1.05, 1.85, 0.04), (6.4, -2.8, 0.92))
    E.caja("campana", "plastico_blanco", (1.0, 1.8, 0.12), (6.4, -2.8, 2.28))
    for yy in (-3.68, -1.92): E.caja("campana", "plastico_blanco", (1.0, 0.04, 1.36), (6.4, yy, 1.62))
    E.caja("campana", "vidrio", (0.02, 1.72, 0.9), (5.92, -2.8, 1.75))
    E.caja("campana", "aluminio", (0.6, 0.6, 0.9), (6.5, -2.8, 2.79))                 # ducto
    # tres refrigeradores con puerta de vidrio y frascos dentro
    for i in range(3):
        x = -6.3; y = -3.6 + i*1.0
        E.caja("refris", "plastico_blanco", (0.8, 0.9, 2.0), (x, y, 1.0))
        E.caja("refris", "vidrio", (0.02, 0.76, 1.6), (x + 0.41, y, 1.05))
        E.caja("refris", "aluminio", (0.03, 0.03, 0.6), (x + 0.43, y + 0.34, 1.1))
        for z in (0.45, 0.85, 1.25, 1.6):
            E.caja("refris", "cromo", (0.68, 0.8, 0.015), (x, y, z))
            for j in range(4):
                E.cilindro("refris", "vidrio", 0.03, 0.12, (x + 0.15, y - 0.3 + j*0.2, z + 0.07))
    # repisas del fondo con reactivos y un extintor
    for z in (1.3, 1.7, 2.1):
        E.caja("repisas", "aluminio", (3.0, 0.35, 0.03), (-3.0, 4.75, z))
        for j in range(14):
            E.cilindro("repisas", ("plastico_azul", "plastico_blanco", "vidrio", "plastico_naranja")[j % 4], 0.05, 0.18, (-4.3 + j*0.19, 4.75, z + 0.1))
    E.cilindro("extintor", "plastico_rojo", 0.08, 0.5, (-6.75, 3.0, 1.0))
    E.cilindro("extintor", "negro", 0.03, 0.08, (-6.75, 3.0, 1.29))
    E.caja("extintor", "pared", (0.1, 0.3, 0.02), (-6.85, 3.0, 1.0))
    # cuarto frío: marco metálico al fondo (muro N); la puerta es una pieza aparte que tiembla con los golpes
    E.caja("cuarto_frio", "acero", (1.5, 0.3, 2.4), (1.2, 4.9, 1.2))
    def puerta(P):
        P.caja("puerta", "acero", (1.1, 0.08, 2.1), (0.55, 0, 1.05))
        P.caja("puerta", "cromo", (0.05, 0.12, 0.35), (0.98, -0.07, 1.05))
        P.cilindro("puerta", "vidrio", 0.15, 0.1, (0.55, 0, 1.62), rot=(90, 0, 0), lados=20)       # la ventanita redonda
        P.cilindro("puerta", "cromo", 0.18, 0.09, (0.55, 0.002, 1.62), rot=(90, 0, 0), lados=20, r2=0.18)
        # la bata limpia colgada en la ventanita (para no verla)
        P.caja("bata", "tela_blanca", (0.5, 0.02, 0.85), (0.55, -0.07, 1.42))
        P.caja("bata", "tela_blanca", (0.14, 0.03, 0.6), (0.28, -0.08, 1.48), rot=(0, 8, 0))
        P.caja("bata", "tela_blanca", (0.14, 0.03, 0.6), (0.82, -0.08, 1.48), rot=(0, -8, 0))
        P.caja("bata", "cromo", (0.04, 0.06, 0.06), (0.55, -0.05, 1.86))
    pu = E.suelto("puerta_cuarto_frio", puerta, origen=(0.65, 4.72, 0))
    claves = []
    for i in range(9):                       # «un golpe cada pocos segundos, como un reloj descompuesto»
        t = i*0.6
        claves += [(t, (0.0, 0.0, 0.0)), (t + 0.06, (math.radians(-0.8), 0, math.radians(0.6))), (t + 0.18, (0.0, 0.0, 0.0))]
    animar_objeto(pu, "golpes", claves)
    # pizarrón con fórmulas y el reloj de pared
    E.caja("pizarron", "negro", (0.04, 3.0, 1.2), (6.88, 1.5, 1.6))
    E.caja("pizarron", "aluminio", (0.06, 3.0, 0.05), (6.85, 1.5, 0.98))
    E.texto("pizarron", "pintura_blanca", "C6H12O6 + 6O2 → ?", (6.84, 1.5, 1.75), tam=0.16, rot=(90, 0, -90))
    E.cilindro("reloj", "plastico_blanco", 0.17, 0.04, (-1.0, 4.88, 2.5), rot=(90, 0, 0), lados=24)
    E.caja("reloj", "negro", (0.012, 0.01, 0.12), (-1.0, 4.85, 2.54))
    E.caja("reloj", "negro", (0.09, 0.01, 0.01), (-0.97, 4.85, 2.5))
    return E.terminar(), dict(id="laboratorio", nombre="Laboratorio de investigación", aparece="1.3", alto=1.1, ocultar=["techo"],
                              inicial="golpes", nombres={"golpes": "Golpes en el cuarto frío"},
                              texto="Segundo piso, catorce por diez. Dos mesas largas de cubierta negra, la campana de extracción, tres refrigeradores con puerta de vidrio y, al fondo, el cuarto frío con la bata colgada en la ventanita.")


def talleres():
    """1.1: el techo de lámina de los talleres, tres metros más abajo que todo lo demás. 1.7: la cortina metálica
    medio abierta, la rampa, el contenedor de basura verde y el poste de luz con la cámara."""
    E = Escenario("talleres")
    W, F, H = 18, 12, 4.5
    E.caja("piso", "concreto", (W + 10, F + 10, 0.1), (0, -3, -0.05))
    E.caja("piso", "concreto_oscuro", (W, F, 0.06), (0, 0, 0.03))
    # muros de block a los lados y al fondo; al frente las columnas y la cortina
    for x in (-W/2, W/2):
        E.caja("muros", "pared_gris", (0.25, F, H), (x, 0, H/2))
    E.caja("muros", "pared_gris", (W, 0.25, H), (0, F/2, H/2))
    for x in (-W/2, -3, 3, W/2):
        E.caja("muros", "fierro", (0.3, 0.3, H), (x, -F/2, H/2))
    E.caja("muros", "pared_gris", (W, 0.25, 0.9), (0, -F/2, H - 0.45))
    for x0, x1 in ((-W/2, -3), (3, W/2)):
        E.caja("muros", "pared_gris", (x1 - x0 - 0.3, 0.25, H - 0.9), ((x0 + x1)/2, -F/2, (H - 0.9)/2))
    # techo de lámina acanalada a dos aguas (grupo techo para verlo por dentro)
    for lado in (-1, 1):
        for i in range(36):
            x = -W/2 - 0.4 + i*0.53
            E.caja("techo", "lamina", (0.27, F/2 + 0.6, 0.02), (x, lado*(F/4 + 0.15), H + 0.35 - 0.12*lado*0 + 0.0), rot=(lado*-7, 0, 0))
            E.caja("techo", "lamina", (0.27, F/2 + 0.6, 0.02), (x + 0.26, lado*(F/4 + 0.15), H + 0.39), rot=(lado*-7, 0, 0))
        for i in range(5):
            E.entre("techo", "fierro", (-W/2, lado*i*1.3, H + 0.75 - i*0.16), (W/2, lado*i*1.3, H + 0.75 - i*0.16), 0.12)
    # la cortina metálica (6 m) medio abierta: se enrolla hacia arriba
    E.cilindro("cortina", "lamina_oxido", 0.35, 6.2, (0, -F/2 - 0.1, H - 0.55), rot=(0, 90, 0), lados=14)
    def cortina(P):
        for k in range(26):
            P.caja("cortina", "lamina_oxido" if k % 7 == 3 else "lamina", (5.9, 0.04, 0.13), (0, 0, -k*0.135))
        P.caja("cortina", "fierro", (5.9, 0.07, 0.06), (0, 0, -26*0.135))
    co = E.suelto("cortina_metalica", cortina, origen=(0, -F/2 - 0.12, H - 0.9))
    animar_objeto(co, "cortina", [(0, (0, 0, 0)), (1.0, (0, 0, 0)), (3.5, (0, 0, 1.75)), (5.5, (0, 0, 1.75)), (7.5, (0, 0, 0))], ruta="location")
    # rampa de concreto hacia la cortina
    E.caja("rampa", "concreto", (6.4, 3.0, 0.2), (0, -F/2 - 1.6, 0.0), rot=(-3, 0, 0))
    for i in range(6):
        E.caja("rampa", "pintura_amarilla", (0.35, 3.0, 0.01), (-2.6 + i*1.05, -F/2 - 1.6, 0.11), rot=(-3, 0, 0))
    # adentro: banco de trabajo, pared de herramientas, tambos, llantas y un torno
    E.caja("taller", "madera", (4.0, 0.9, 0.06), (-5.0, 5.0, 0.95))
    for x in (-6.9, -3.1):
        E.caja("taller", "fierro", (0.08, 0.8, 0.95), (x, 5.0, 0.47))
    E.caja("taller", "lamina", (4.2, 0.03, 1.4), (-5.0, 5.85, 1.9))
    for j in range(12):
        x = -6.8 + j*0.33
        E.caja("taller", ("fierro", "plastico_rojo", "acero")[j % 3], (0.04, 0.02, 0.35 + 0.1*(j % 3)), (x, 5.82, 1.95))
    for i, (x, y) in enumerate(((7.4, 4.6), (7.4, 3.8), (6.6, 4.6), (7.4, -4.2))):
        E.cilindro("tambos", ("plastico_azul", "lamina_oxido", "plastico_azul", "plastico_rojo")[i], 0.3, 0.9, (x, y, 0.45), lados=16)
    for i in range(4):
        E.cilindro("llantas", "goma", 0.34, 0.22, (-7.6, -3.5, 0.11 + i*0.22), lados=16)
    E.caja("torno", "plastico_verde", (1.6, 0.6, 1.0), (2.0, 4.8, 0.5))
    E.cilindro("torno", "acero", 0.12, 0.5, (1.6, 4.6, 1.15), rot=(0, 90, 0))
    E.caja("taller", "aceite", (2.0, 1.4, 0.005), (-1.0, 0.5, 0.065))      # mancha de aceite
    # contenedor de basura verde donde estaba escondido el Alfa, a la orilla
    E.caja("contenedor", "plastico_verde", (2.0, 1.2, 1.2), (11.5, -5.0, 0.6))
    E.caja("contenedor", "plastico_verde", (2.1, 1.3, 0.06), (11.5, -5.1, 1.24), rot=(8, 0, 0))
    for x in (10.7, 12.3):
        E.cilindro("contenedor", "goma", 0.1, 0.08, (x, -5.5, 0.1), rot=(90, 0, 0))
    # poste de luz con la cámara de BARK
    E.cilindro("poste", "acero", 0.09, 7.0, (-11.5, -7.5, 3.5), r2=0.06)
    E.entre("poste", "acero", (-11.5, -7.5, 6.9), (-10.3, -7.5, 7.1), 0.07)
    E.caja("poste", "aluminio", (0.6, 0.3, 0.12), (-10.2, -7.5, 7.05))
    E.caja("poste", "luz", (0.5, 0.22, 0.02), (-10.2, -7.5, 6.98))
    E.caja("camara", "plastico_blanco", (0.12, 0.3, 0.12), (-11.5, -7.65, 5.2))
    E.cilindro("camara", "negro", 0.04, 0.05, (-11.5, -7.82, 5.2), rot=(90, 0, 0))
    return E.terminar(), dict(id="talleres", nombre="Los talleres", aparece="1.7", alto=0.6, ocultar=["techo"],
                              inicial="cortina", nombres={"cortina": "Cortina metálica"},
                              texto="El techo de lámina, tres metros más abajo que todo lo demás. La cortina metálica medio abierta, la rampa, el contenedor verde donde se escondía el Alfa y el poste con la última cámara de BARK.")


def cafeteria():
    """1.3 y 1.6: sobrevivientes escondidos en la cafetería; algo salió disparado de su techo (el Cazador)."""
    E = Escenario("cafeteria")
    W, F, H = 16, 12, 3.6
    E.cuarto(W, F, H, huecos=[("S", 0, 2.4, 0, 2.4, "puerta"), ("E", -1, 9.0, 0.9, 2.0, "ventana"),
                             ("O", 3, 3.0, 0, 2.4, "puerta")], piso="loseta_oscura", pared="pared", lamparas=(4, 3))
    # el hueco del techo por donde salió la lengua: una rejilla de ventilación arrancada
    E.caja("techo", "fierro", (1.2, 1.2, 0.05), (2.5, 1.0, H - 0.03))
    E.caja("rejilla", "aluminio", (1.0, 1.0, 0.03), (3.2, 0.2, 0.02), rot=(0, 0, 25))
    # barra de servicio: mostrador, vitrina, charolas y la caja
    E.caja("barra", "acero", (7.0, 0.9, 0.95), (-1.0, 4.8, 0.475))
    E.caja("barra", "acero", (7.0, 0.35, 0.03), (-1.0, 4.25, 0.92))
    E.caja("barra", "vidrio", (7.0, 0.02, 0.45), (-1.0, 4.4, 1.2), rot=(-20, 0, 0))
    for j in range(8):
        E.caja("barra", "plastico_naranja", (0.45, 0.35, 0.02), (-4.2 + j*0.9, 4.25, 0.95))
    E.caja("barra", "plastico_gris", (0.5, 0.4, 0.25), (3.0, 4.6, 1.08))
    E.caja("barra", "pantalla", (0.3, 0.02, 0.2), (3.0, 4.38, 1.3), rot=(-15, 0, 0))
    E.caja("barra", "pared_gris", (W, 0.4, 1.8), (0, 5.8, 0.9))           # cocina detrás
    E.texto("barra", "plastico_rojo", "CAFETERÍA", (0, 5.58, 2.5), tam=0.5, rot=(90, 0, 0))
    # mesas largas con bancas; algunas volteadas (barricada) y charolas tiradas
    random.seed(5)
    for fila, y in enumerate((-3.5, -1.0, 1.5)):
        for col, x in enumerate((-5.0, 0.0, 5.0)):
            volteada = (fila, col) in ((0, 2), (2, 0))
            if volteada:
                E.caja("mesas", "madera_clara", (3.0, 0.05, 0.9), (x, y + 0.4, 0.45))
                E.caja("mesas", "fierro", (2.6, 0.75, 0.05), (x, y + 0.02, 0.45))
                continue
            E.caja("mesas", "madera_clara", (3.0, 0.9, 0.05), (x, y, 0.76))
            E.caja("mesas", "fierro", (2.6, 0.06, 0.72), (x, y, 0.37))
            for lado in (-1, 1):
                E.caja("bancas", "plastico_azul", (2.8, 0.35, 0.04), (x, y + lado*0.75, 0.46))
                E.caja("bancas", "fierro", (2.4, 0.05, 0.44), (x, y + lado*0.75, 0.22))
            for k in range(3):
                E.caja("charolas", "plastico_naranja", (0.45, 0.35, 0.02), (x - 1 + k*1.0 + random.uniform(-0.2, 0.2), y + random.uniform(-0.2, 0.2), 0.8), rot=(0, 0, random.uniform(-20, 20)))
    for i in range(6):
        E.caja("charolas", "plastico_naranja", (0.45, 0.35, 0.02), (random.uniform(-6, 6), random.uniform(-5, 3), 0.01), rot=(0, 0, random.uniform(0, 90)))
    # botes de basura, máquina de refrescos y columnas
    for x in (-7.3, 7.3):
        E.cilindro("botes", "plastico_gris", 0.3, 0.9, (x, -5.3, 0.45))
    E.caja("maquina", "plastico_rojo", (1.0, 0.8, 1.9), (-7.4, 3.4, 0.95))
    E.caja("maquina", "pantalla", (0.02, 0.6, 1.0), (-6.89, 3.4, 1.2))
    for x in (-2.5, 2.5):
        E.caja("columnas", "pared", (0.5, 0.5, H), (x, -2.25, H/2))
    # el rastro: sangre y biomasa bajo el hueco del techo
    E.caja("rastro", "sangre", (1.6, 0.9, 0.004), (2.6, 0.6, 0.003), rot=(0, 0, 30))
    E.caja("rastro", "biomasa", (0.5, 0.5, 0.004), (2.2, 1.3, 0.004), rot=(0, 0, 10))
    return E.terminar(), dict(id="cafeteria", nombre="La cafetería", aparece="1.6", alto=1.1, ocultar=["techo"],
                              texto="Donde se escondieron los que no alcanzaron la biblioteca. Mesas volteadas, charolas en el piso y, en el techo, la rejilla arrancada por donde salió el Cazador.")


def estacionamiento():
    """1.2, 1.3 y 1.5: gente corriendo hacia el estacionamiento, la reja, el camión de transporte de la universidad
    y algo grande que saltó la reja (el Arañoide)."""
    E = Escenario("estacionamiento")
    W, F = 30, 20
    E.caja("piso", "asfalto", (W, F, 0.1), (0, 0, -0.05))
    E.caja("piso", "concreto", (W, 3.0, 0.16), (0, F/2 + 1.5, 0.03))           # banqueta del edificio
    for fila in (-1, 1):
        for i in range(10):
            x = -13.5 + i*3.0
            E.caja("lineas", "pintura_blanca", (0.12, 5.0, 0.01), (x, fila*4.5, 0.006))
        E.caja("lineas", "pintura_blanca", (28, 0.12, 0.01), (0, fila*7.0, 0.006))
    E.caja("lineas", "pintura_amarilla", (28, 0.15, 0.01), (0, 0, 0.006))
    # reja perimetral con malla y la puerta corrediza
    def tramo(x0, x1, y):
        n = int(abs(x1 - x0) // 2.5)
        for k in range(n + 1):
            x = x0 + (x1 - x0)*k/n
            E.cilindro("reja", "fierro", 0.04, 2.4, (x, y, 1.2), lados=8)
        for z in (0.1, 1.2, 2.35):
            E.entre("reja", "fierro", (x0, y, z), (x1, y, z), 0.04)
        E.caja("reja", "vidrio_esmerilado", (abs(x1 - x0), 0.01, 2.3), ((x0 + x1)/2, y, 1.2))
    tramo(-W/2, -3, -F/2); tramo(3, W/2, -F/2)
    for x in (-W/2, W/2):
        n = 8
        for k in range(n + 1):
            E.cilindro("reja", "fierro", 0.04, 2.4, (x, -F/2 + F*k/n, 1.2), lados=8)
        E.caja("reja", "vidrio_esmerilado", (0.01, F, 2.3), (x, 0, 1.2))
    def puerta(P):
        for k in range(7):
            P.cilindro("puerta", "fierro", 0.035, 2.3, (k*1.0, 0, 1.15), lados=8)
        for z in (0.1, 1.15, 2.3):
            P.entre("puerta", "fierro", (0, 0, z), (6.0, 0, z), 0.05)
        P.caja("puerta", "vidrio_esmerilado", (6.0, 0.01, 2.2), (3.0, 0, 1.15))
        # la reja quedó doblada donde saltó el Arañoide
        P.entre("puerta", "fierro", (4.0, 0, 2.3), (5.0, -0.4, 1.9), 0.05)
    pu = E.suelto("reja_corrediza", puerta, origen=(-3.0, -F/2 - 0.1, 0))
    animar_objeto(pu, "reja", [(0, (-3.0, -F/2 - 0.1, 0)), (1.0, (-3.0, -F/2 - 0.1, 0)), (4.0, (3.2, -F/2 - 0.1, 0)), (6.0, (3.2, -F/2 - 0.1, 0)), (8.0, (-3.0, -F/2 - 0.1, 0))], ruta="location")
    # coches abandonados con las puertas abiertas
    random.seed(9)
    colores = ("plastico_rojo", "plastico_azul", "plastico_blanco", "plastico_gris", "negro", "plastico_verde")
    for n, (x, y, gir) in enumerate(((-12, 4.5, 90), (-6, 4.5, 92), (3, 4.5, 85), (9, -4.5, 270), (-9, -4.5, 268), (12, 4.5, 110))):
        c = colores[n % len(colores)]
        a = math.radians(gir)
        def p(dx, dy, dz):
            return (x + dx*math.cos(a) - dy*math.sin(a), y + dx*math.sin(a) + dy*math.cos(a), dz)
        E.caja("coches", c, (4.2, 1.8, 0.75), p(0, 0, 0.62), rot=(0, 0, gir))
        E.caja("coches", c, (2.2, 1.6, 0.6), p(-0.2, 0, 1.28), rot=(0, 0, gir))
        E.caja("coches", "vidrio", (2.1, 1.62, 0.5), p(-0.2, 0, 1.3), rot=(0, 0, gir))
        for dx in (-1.35, 1.35):
            for dy in (-0.85, 0.85):
                E.cilindro("coches", "goma", 0.33, 0.25, p(dx, dy, 0.33), rot=(90, 0, gir))
        if n % 2 == 0:
            E.caja("coches", c, (1.0, 0.05, 0.7), p(0.4, 1.2, 0.85), rot=(0, 0, gir + 40))   # puerta abierta
    # el camión de transporte de la universidad (lo que salvó a todos en 1.9)
    E.caja("camion", "plastico_blanco", (8.0, 2.5, 2.6), (2, -1.5, 1.7))
    E.caja("camion", "plastico_azul", (8.02, 2.52, 0.35), (2, -1.5, 1.05))
    E.caja("camion", "vidrio", (0.05, 2.2, 1.0), (6.02, -1.5, 2.3))
    for k in range(5): E.caja("camion", "vidrio", (1.1, 2.54, 0.8), (-1.2 + k*1.4, -1.5, 2.3))
    for dx in (-1.2, 4.6):
        for dy in (-1.25, 1.25):
            E.cilindro("camion", "goma", 0.5, 0.35, (2 + dx, -1.5 + dy, 0.5), rot=(90, 0, 0), lados=16)
    E.texto("camion", "plastico_azul", "UNIVERSIDAD DE ZAMBURGO", (1.6, -2.77, 2.0), tam=0.32, rot=(90, 0, 0))
    # postes de luz y letrero
    for x in (-10, 0, 10):
        E.cilindro("postes", "acero", 0.08, 6.5, (x, 0.2, 3.25), r2=0.05)
        E.caja("postes", "aluminio", (0.8, 0.3, 0.12), (x, 0.2, 6.5))
        E.caja("postes", "luz", (0.7, 0.24, 0.02), (x, 0.2, 6.43))
    E.caja("letrero", "plastico_azul", (2.4, 0.08, 0.8), (-W/2 + 2, -F/2 + 0.6, 2.6))
    E.cilindro("letrero", "fierro", 0.04, 2.2, (-W/2 + 2, -F/2 + 0.6, 1.1))
    E.texto("letrero", "pintura_blanca", "ESTACIONAMIENTO", (-W/2 + 2, -F/2 + 0.55, 2.6), tam=0.24, rot=(90, 0, 0))
    return E.terminar(), dict(id="estacionamiento", nombre="El estacionamiento", aparece="1.5", alto=0.6, ocultar=[],
                              inicial="reja", nombres={"reja": "Reja corrediza"},
                              texto="La reja que saltó el Arañoide (todavía doblada), coches con las puertas abiertas de la gente que corrió y el camión de transporte de la universidad.")


def escaleras():
    """1.1: «Las escaleras del edificio académico olían a cloro y a café de máquina.» 1.2: en la esquina de las
    escaleras una puerta se abrió de golpe y un chorro blanco (el extintor de Elena)."""
    E = Escenario("escaleras")
    W, F, Hp = 6.0, 5.0, 3.6
    E.caja("piso", "loseta", (W, F, 0.1), (0, 0, -0.05))
    for x in (-W/2, W/2):
        E.caja("muros", "pared", (0.2, F, Hp*2), (x, 0, Hp))
    E.caja("muros", "pared", (W, 0.2, Hp*2), (0, F/2, Hp))
    # dos tramos de 12 escalones con descanso
    n, huella, peralte = 12, 0.3, Hp/2/12
    for lado, x in ((1, 1.35), (-1, -1.35)):
        for i in range(n):
            z0 = (0 if lado == 1 else Hp/2) + i*peralte
            y = (-1.8 + i*huella) if lado == 1 else (1.5 - i*huella)
            E.caja("escalones", "loseta", (2.4, huella, peralte), (x, y, z0 + peralte/2))
            E.caja("escalones", "goma", (2.4, 0.04, 0.012), (x, y - lado*huella/2 + lado*0.02, z0 + peralte + 0.006))
        # barandal
        y0, y1 = (-1.95, 1.65) if lado == 1 else (1.65, -1.95)
        zb = 0 if lado == 1 else Hp/2
        E.entre("barandal", "cromo", (x - lado*1.2, y0, zb + 0.95), (x - lado*1.2, y1, zb + Hp/2 + 0.95), 0.05)
        for k in range(5):
            t = k/4
            E.cilindro("barandal", "cromo", 0.015, 0.95, (x - lado*1.2, y0 + (y1 - y0)*t, zb + Hp/2*t + 0.47), lados=6)
    E.caja("escalones", "loseta", (W - 0.4, 1.4, 0.12), (0, 1.95 + 0.0, Hp/2 - 0.06))          # descanso
    E.caja("escalones", "loseta", (W - 0.4, 1.6, 0.12), (0, -1.75, Hp - 0.06))                 # piso de arriba
    # la puerta de la esquina (abierta de golpe) y el letrero del piso
    E.caja("muros", "pared", (W, 0.2, Hp*2), (0, -F/2, Hp*1.5 + 0.0)) if False else None
    def puerta(P):
        P.caja("puerta", "madera", (1.0, 0.05, 2.1), (0.5, 0, 1.05))
        P.caja("puerta", "cromo", (0.12, 0.08, 0.04), (0.88, 0, 1.0))
        P.caja("puerta", "vidrio", (0.3, 0.06, 0.6), (0.5, 0, 1.55))
    pu = E.suelto("puerta_esquina", puerta, origen=(W/2 - 1.2, -F/2 + 0.05, Hp))
    animar_objeto(pu, "abrir", [(0, (0, 0, 0)), (0.6, (0, 0, 0)), (0.75, (0, 0, math.radians(-100))), (0.95, (0, 0, math.radians(-88))), (3.0, (0, 0, math.radians(-88))), (4.0, (0, 0, 0))])
    E.caja("letrero", "plastico_azul", (0.03, 0.6, 0.3), (W/2 - 0.12, 0.5, Hp + 1.8))
    E.texto("letrero", "pintura_blanca", "PISO 5", (W/2 - 0.14, 0.5, Hp + 1.8), tam=0.12, rot=(90, 0, -90))
    E.caja("letrero", "plastico_azul", (0.03, 0.6, 0.3), (-W/2 + 0.12, 0.5, 1.8))
    E.texto("letrero", "pintura_blanca", "PISO 4", (-W/2 + 0.14, 0.5, 1.8), tam=0.12, rot=(90, 0, 90))
    # máquina de café y extintor en el descanso de abajo
    E.caja("maquina", "plastico_gris", (0.7, 0.6, 1.8), (-2.5, -1.8, 0.9))
    E.caja("maquina", "pantalla", (0.4, 0.02, 0.3), (-2.5, -2.11, 1.3))
    E.caja("maquina", "negro", (0.2, 0.05, 0.25), (-2.5, -2.11, 0.7))
    E.cilindro("extintor", "plastico_rojo", 0.08, 0.5, (2.85, 1.5, Hp/2 + 0.9))
    E.cilindro("extintor", "negro", 0.03, 0.08, (2.85, 1.5, Hp/2 + 1.19))
    # el polvo blanco del extintor todavía en el piso de arriba
    E.caja("polvo", "pintura_blanca", (2.0, 1.2, 0.004), (1.6, -1.6, Hp + 0.003), rot=(0, 0, 15))
    # ventana alta del cubo
    E.caja("ventanas", "vidrio", (0.02, 2.0, 1.2), (-W/2 + 0.11, 0.0, Hp + 1.6))
    return E.terminar(), dict(id="escaleras", nombre="Las escaleras del edificio", aparece="1.1", alto=0.5, ocultar=[],
                              inicial="abrir", nombres={"abrir": "Puerta de la esquina"},
                              texto="Olían a cloro y a café de máquina. En la esquina de arriba, la puerta que se abrió de golpe y el polvo blanco del extintor de Elena todavía en el piso.")


def biblioteca():
    """1.6: «Hay sobrevivientes escondidos en la biblioteca»; Pablo salió con un libro abrazado contra el pecho."""
    E = Escenario("biblioteca")
    W, F, H = 16, 12, 3.4
    E.cuarto(W, F, H, huecos=[("S", -4, 2.0, 0, 2.3, "puerta"), ("N", 0, 12.0, 0.8, 2.0, "ventana")],
             piso="madera", pared="pared", lamparas=(4, 3))
    random.seed(11)
    # libreros dobles en filas, con libros de colores
    for fila, x in enumerate((-6.0, -3.6, -1.2)):
        for y0 in (-3.5, 1.0):
            E.caja("libreros", "madera", (0.6, 3.6, 2.2), (x, y0, 1.1)) if False else None
            E.caja("libreros", "madera", (0.06, 3.6, 2.2), (x, y0, 1.1))
            for lado in (-1, 1):
                E.caja("libreros", "madera", (0.3, 0.05, 2.2), (x + lado*0.18, y0 - 1.8, 1.1))
                E.caja("libreros", "madera", (0.3, 0.05, 2.2), (x + lado*0.18, y0 + 1.8, 1.1))
                for z in (0.05, 0.5, 0.95, 1.4, 1.85):
                    E.caja("libreros", "madera", (0.32, 3.6, 0.03), (x + lado*0.18, y0, z))
                    yy = y0 - 1.75
                    while yy < y0 + 1.7:
                        g = random.uniform(0.025, 0.05); h = random.uniform(0.25, 0.38)
                        if random.random() < 0.06:
                            yy += 0.1; continue                        # hueco (libro que se llevaron)
                        E.caja("libros", f"libro{random.randrange(7)}", (0.24, g, h), (x + lado*0.2, yy + g/2, z + 0.015 + h/2))
                        yy += g + 0.003
    # mesas de lectura con lámparas y sillas (algunas tiradas)
    for k, (x, y) in enumerate(((3.0, -3.0), (6.0, -3.0), (3.0, 1.0), (6.0, 1.0))):
        E.caja("mesas", "madera_clara", (2.4, 1.2, 0.05), (x, y, 0.76))
        for dx in (-1.05, 1.05):
            for dy in (-0.5, 0.5):
                E.caja("mesas", "fierro", (0.05, 0.05, 0.74), (x + dx, y + dy, 0.37))
        E.cilindro("mesas", "plastico_verde", 0.12, 0.08, (x, y, 1.06), r2=0.05)
        E.cilindro("mesas", "cromo", 0.012, 0.25, (x, y, 0.9))
        for dx in (-0.6, 0.6):
            for lado in (-1, 1):
                tirada = random.random() < 0.25
                sx, sy = x + dx, y + lado*0.85
                if tirada:
                    E.caja("sillas", "madera", (0.45, 0.45, 0.04), (sx, sy, 0.24), rot=(85, 0, random.uniform(0, 60)))
                else:
                    E.caja("sillas", "madera", (0.45, 0.45, 0.04), (sx, sy, 0.46))
                    E.caja("sillas", "madera", (0.45, 0.04, 0.5), (sx, sy + lado*0.22, 0.72))
                    for ex in (-0.19, 0.19):
                        for ey in (-0.19, 0.19):
                            E.caja("sillas", "fierro", (0.03, 0.03, 0.44), (sx + ex, sy + ey, 0.22))
        for _ in range(3):
            E.caja("libros", f"libro{random.randrange(7)}", (0.17, 0.24, 0.035), (x + random.uniform(-0.9, 0.9), y + random.uniform(-0.4, 0.4), 0.8), rot=(0, 0, random.uniform(0, 90)))
    # mostrador de préstamo con computadora
    E.caja("mostrador", "madera", (3.2, 0.8, 1.05), (4.5, 4.8, 0.52))
    E.caja("mostrador", "madera_clara", (3.3, 0.9, 0.04), (4.5, 4.8, 1.06))
    E.caja("mostrador", "negro", (0.5, 0.04, 0.32), (4.0, 4.7, 1.3))
    E.caja("mostrador", "pantalla", (0.46, 0.01, 0.28), (4.0, 4.67, 1.3))
    E.texto("mostrador", "madera", "BIBLIOTECA", (4.5, 4.38, 0.75), tam=0.18, rot=(90, 0, 0))
    # barricada en la puerta: un librero acostado y mesas
    E.caja("barricada", "madera", (2.2, 0.4, 0.9), (-4.0, -5.2, 0.45))
    E.caja("barricada", "madera_clara", (1.8, 0.9, 0.05), (-3.5, -4.7, 0.6), rot=(70, 0, 10))
    return E.terminar(), dict(id="biblioteca", nombre="La biblioteca", aparece="1.6", alto=1.1, ocultar=["techo"],
                              texto="Donde se escondieron los sobrevivientes de la planta baja. Libreros con huecos, sillas tiradas y la barricada en la puerta. De aquí salió Pablo con un libro abrazado contra el pecho.")


TODOS = [laboratorio, talleres, cafeteria, estacionamiento, escaleras, biblioteca]
