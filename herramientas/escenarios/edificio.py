"""El edificio académico completo (capítulo 1): cinco plantas de 4 m, 8 salones por planta, pasillo de 66 m con
casilleros, escalera principal (en el centro, lado norte) y escalera de emergencia (extremo oriente), elevador,
baños, laboratorios en el 2.º piso y los lugares del libro en su piso: el vestíbulo en planta baja, el 203 de la
doctora Paredes, el baño del tercero, el 407, el 503, el 504 atrancado y el cuarto de limpieza de Zet en el 5.º.

Plano (planta, metros): la fachada sur (hacia la explanada) en y = 0, el edificio hacia +Y hasta y = 23.6.
  salones sur  y 0 .. 10      (ventanas al sur)
  pasillo      y 10 .. 13.6   (x -33 .. 33)
  salones norte y 13.6 .. 23.6 (ventanas al norte)
  en X: salones [-33,-19] [-19,-5] | bloque central [-5,5] | [5,19] [19,33]; escalera de emergencia x 33 .. 39.
Bloque central norte: escalera principal (21 escalones por piso: 10 + descanso + 11).
Bloque central sur: vestíbulo (PB), elevador, baños, sala de maestros y, en el 5.º, el cuarto de limpieza.
"""
import math, random
import kit, lugares
from kit import ALTO_SALON

PISO = 4.0
Y_PAS0, Y_PAS1 = 10.0, 13.6
X0, X1 = -33.0, 33.0
SALONES_X = [-26.08, -11.92, 11.92, 26.08]          # centros de los salones (los muros vecinos no quedan en el mismo plano)
ESCALONES = 21


# ------------------------------------------------------------------ escaleras
def escalera(E, ancho=9.7, fondo=9.7, pisos=2, ultimo_descanso=True, puerta_entrada=None, rotulo=True, mat_pared="pared"):
    """Núcleo de escalera en U en coordenadas locales: la entrada en y = 0 (lado del pasillo) y los tramos hacia +Y.
    Cada piso: rellano de piso (y 0 .. 2.05), tramo A de 10 escalones subiendo hacia +Y por la mitad izquierda,
    descanso, y tramo B de 11 escalones regresando por la mitad derecha hasta el rellano del piso de arriba.
    pisos = cuántos pisos de tramos (el último piso solo lleva su rellano). Muros a los lados y al fondo."""
    sube = PISO / ESCALONES
    ra = 2.8 / 10                       # huella del tramo A
    rb = 2.8 / 11                       # huella del tramo B
    yA0 = 2.05; yA1 = yA0 + 2.8
    medio = 0.25
    xa0, xa1 = -ancho/2 + 0.15, -medio
    xb0, xb1 = medio, ancho/2 - 0.15
    for p in range(pisos + 1):
        z0 = p * PISO
        if p < pisos or ultimo_descanso:
            E.caja("escalones", "concreto", (ancho - 0.3, yA0, 0.2), (0, yA0/2, z0 - 0.1))           # rellano del piso
            E.caja("escalones", "loseta", (ancho - 0.3, yA0, 0.01), (0, yA0/2, z0 + 0.005))
        if p == pisos: break
        # tramo A: 10 escalones
        for k in range(10):
            z = z0 + (k + 1) * sube
            y = yA0 + k * ra
            E.caja("escalones", "concreto", (xa1 - xa0, ra, z - z0 + 0.05), ((xa0 + xa1)/2, y + ra/2, (z + z0 - 0.05)/2 + 0.0))
            E.caja("escalones", "goma", (xa1 - xa0, 0.04, 0.012), ((xa0 + xa1)/2, y + 0.03, z + 0.006))
        # descanso intermedio
        zd = z0 + 10 * sube
        E.caja("escalones", "concreto", (ancho - 0.3, fondo - yA1 - 0.15, 0.2), (0, (yA1 + fondo - 0.15)/2, zd - 0.1))
        E.caja("escalones", "loseta", (ancho - 0.3, fondo - yA1 - 0.15, 0.01), (0, (yA1 + fondo - 0.15)/2, zd + 0.005))
        # tramo B: 11 escalones regresando
        for k in range(11):
            z = zd + (k + 1) * sube
            y = yA1 - (k + 1) * rb
            E.caja("escalones", "concreto", (xb1 - xb0, rb, z - zd + 0.05), ((xb0 + xb1)/2, y + rb/2, (z + zd - 0.05)/2))
            E.caja("escalones", "goma", (xb1 - xb0, 0.04, 0.012), ((xb0 + xb1)/2, y + rb - 0.03, z + 0.006))
        # losa inclinada bajo los tramos y muro central
        E.caja("escalones", "concreto", (2*medio, yA1 - yA0, PISO), (0, (yA0 + yA1)/2, z0 + PISO/2 - 0.1))
        # barandales
        for (x, ya, yb, za, zb) in ((xa0 + 0.05, yA0, yA1, z0, zd), (xb1 - 0.05, yA1, yA0, zd, z0 + PISO)):
            E.entre("barandal", "cromo", (x, ya, za + 0.95), (x, yb, zb + 0.95), 0.045)
            for t in (0.0, 0.33, 0.66, 1.0):
                E.cilindro("barandal", "cromo", 0.015, 0.95, (x, ya + (yb - ya)*t, za + (zb - za)*t + 0.47), lados=6)
        E.entre("barandal", "cromo", (xa0 + 0.05, yA1, zd + 0.95), (xb1 - 0.05, yA1 + 0.05, zd + 0.95), 0.045)
        if rotulo:
            kit.letrero_texto(E, -ancho/2 + 0.12, 1.0, z0 + 2.2, "PISO " + ("PB" if p == 0 else str(p + 1)) if False else
                              ("PLANTA BAJA" if p == 0 else f"PISO {p + 1}"), rot=-90, ancho=1.0, alto=0.26, tam=0.1)
            kit.letrero_salida(E, 0, 0.12, z0 + 2.7, rot=180)
            if p % 2 == 0: kit.extintor(E, ancho/2 - 0.02, yA0 + 4.0, z0 + 1.0, rot=90)
    alto = (pisos + 1) * PISO
    # muros del núcleo (laterales y fondo), con ventana angosta en el fondo
    for s in (-1, 1):
        E.caja("muros", mat_pared, (0.15, fondo, alto), (s*ancho/2, fondo/2, alto/2 - 0.1))
    E.caja("muros", mat_pared, (ancho, 0.15, alto), (0, fondo, alto/2 - 0.1))
    for p in range(pisos + 1):
        z0 = p * PISO
        E.caja("ventanas", "vidrio", (1.2, 0.02, 1.6), (ancho/2 - 1.6, fondo - 0.08, z0 + 2.3))
        if p < pisos:
            kit.lampara(E, 0, yA1 + 1.5, z0 + PISO - 0.05, larga=1.2)


# ------------------------------------------------------------------ salones por piso
def salon_bajo(E, numero):
    """Salón como cascarón (para el modelo del edificio entero): muros, ventanal y unas cuantas butacas."""
    lugares.cascaron(E, 14.0, 10.0, puertas=[(-5.6, 1.1), (5.6, 1.1)], techo=False)
    kit.pizarron(E, -6.9, 0, rot=-90, ancho=4.8)
    for fi in range(6):
        for k in range(0, 6, 2):
            E.caja("butacas", "plastico_azul", (0.44, 0.42, 0.5), (-3.4 + fi*1.55, -3.6 + k*1.35, 0.45))


def laboratorio(E, numero="203", es_203=False, sem=0):
    """Laboratorio de investigación de 14 x 10 (2.º piso). El 203 lleva el cuarto frío con la bata colgada."""
    r = random.Random(sem)
    W, F = 14.0, 10.0
    lugares.cascaron(E, W, F, pared="pared", piso="loseta_oscura", puertas=[(-W/2 + 1.4, 1.1)])
    puerta_lab(E, -W/2 + 1.4, -F/2, numero)
    for y in (-1.6, 1.4):                                   # dos mesas largas de cubierta negra
        E.caja("mesas", "plastico_blanco", (6.4, 1.1, 0.86), (-0.6, y, 0.43))
        E.caja("mesas", "cubierta_negra", (6.6, 1.3, 0.05), (-0.6, y, 0.885))
        E.caja("mesas", "cubierta_negra", (6.6, 0.08, 0.4), (-0.6, y, 1.11))
        for x in (-3.2, -0.6, 2.0):
            E.caja("mesas", "acero", (0.45, 0.35, 0.04), (x, y + 0.35, 0.9))
            E.cilindro("mesas", "cromo", 0.015, 0.35, (x, y + 0.5, 1.07))
        for x in (-3.5, -2.0, -0.5, 1.0, 2.4):
            for lado in (-1, 1):
                E.cilindro("bancos", "negro", 0.18, 0.05, (x, y + lado*0.95, 0.68))
                E.cilindro("bancos", "cromo", 0.02, 0.66, (x, y + lado*0.95, 0.33))
        for i in range(6):
            E.cilindro("cristaleria", "vidrio", 0.04, 0.16, (-3.6 + r.random()*6.0, y + r.uniform(-0.35, 0.2), 0.99))
    # campana de extracción al oriente, tres refrigeradores con puerta de vidrio al poniente
    E.caja("campana", "plastico_blanco", (1.0, 1.8, 0.9), (W/2 - 0.6, -2.8, 0.45))
    E.caja("campana", "cubierta_negra", (1.05, 1.85, 0.04), (W/2 - 0.6, -2.8, 0.92))
    E.caja("campana", "plastico_blanco", (1.0, 1.8, 0.12), (W/2 - 0.6, -2.8, 2.28))
    for yy in (-3.68, -1.92): E.caja("campana", "plastico_blanco", (1.0, 0.04, 1.36), (W/2 - 0.6, yy, 1.62))
    E.caja("campana", "vidrio", (0.02, 1.72, 0.9), (W/2 - 1.08, -2.8, 1.75))
    for i in range(3):
        x, y = -W/2 + 0.7, -3.6 + i*1.0 + 1.5
        E.caja("refris", "plastico_blanco", (0.8, 0.9, 2.0), (x, y, 1.0))
        E.caja("refris", "vidrio", (0.02, 0.76, 1.6), (x + 0.41, y, 1.05))
        for z in (0.45, 0.85, 1.25, 1.6):
            E.caja("refris", "cromo", (0.68, 0.8, 0.015), (x, y, z))
            for j in range(4): E.cilindro("refris", "vidrio", 0.03, 0.12, (x + 0.15, y - 0.3 + j*0.2, z + 0.07))
    # centrífuga y analizador (el «microondas» blanco con pantalla verde)
    E.caja("equipo", "plastico_blanco", (0.55, 0.45, 0.4), (W/2 - 1.0, 1.6, 0.91 + 0.2))
    E.caja("equipo", "plastico_blanco", (0.5, 0.4, 0.32), (W/2 - 1.0, 0.8, 0.91 + 0.16))
    E.caja("equipo", "verde_salida", (0.18, 0.01, 0.1), (W/2 - 1.0, 0.59, 1.12))
    E.caja("equipo", "cubierta_negra", (1.0, 2.6, 0.05), (W/2 - 1.0, 1.2, 0.885))
    E.caja("equipo", "plastico_blanco", (0.95, 2.5, 0.86), (W/2 - 1.0, 1.2, 0.43))
    # perchero con batas
    E.cilindro("perchero", "cromo", 0.02, 1.8, (-W/2 + 0.5, -F/2 + 0.6, 0.9))
    for k in range(3):
        E.caja("perchero", "tela_blanca", (0.4, 0.04, 0.9), (-W/2 + 0.5, -F/2 + 0.62 + 0.03*k, 1.2), rot=(0, 0, 40*k))
    if es_203:
        # cuarto frío al fondo: marco metálico y la puerta con su ventanita redonda tapada con la bata limpia
        E.caja("cuarto_frio", "acero", (1.6, 0.3, 2.4), (1.2, F/2 - 0.15, 1.2))
        E.caja("cuarto_frio", "acero", (1.1, 0.08, 2.1), (1.2, F/2 - 0.34, 1.05))
        E.cilindro("cuarto_frio", "vidrio", 0.15, 0.1, (1.2, F/2 - 0.36, 1.62), rot=(90, 0, 0), lados=20)
        E.caja("bata", "tela_blanca", (0.5, 0.02, 0.85), (1.2, F/2 - 0.41, 1.42))
        E.caja("bata", "tela_blanca", (0.14, 0.03, 0.6), (0.93, F/2 - 0.42, 1.48), rot=(0, 8, 0))
        E.caja("bata", "tela_blanca", (0.14, 0.03, 0.6), (1.47, F/2 - 0.42, 1.48), rot=(0, -8, 0))
        E.caja("cuarto_frio", "cromo", (0.05, 0.12, 0.35), (1.65, F/2 - 0.41, 1.05))
        E.cilindro("objetos", "plastico_blanco", 0.045, 0.1, (-2.0, 1.4, 0.96))          # la taza con la bolsita de té
        E.caja("objetos", "plastico_naranja", (0.1, 0.08, 0.06), (2.6, 1.2, 0.94))          # la caja AV-7
        E.caja("objetos", "tela_blanca", (1.6, 0.6, 0.15), (-3.0, -3.6, 0.08), rot=(0, 0, 12))   # la bata que cubre a Saúl
        E.caja("objetos", "pantalla", (0.4, 0.01, 0.3), (-4.0, -0.7, 1.3))


def puerta_lab(E, x, y, numero, rot=0):
    """Puerta del 2.º piso: sin ventanilla, con lector de tarjeta y lucecita roja y cerradura de llave."""
    with E.en(x, y, 0, rot):
        for s in (-1, 1): E.caja("puertas", "aluminio", (0.06, 0.26, 2.15), (s*0.53, 0, 1.075))
        E.caja("puertas", "aluminio", (1.12, 0.26, 0.06), (0, 0, 2.18))
        E.caja("puertas", "metal_casillero", (1.0, 0.05, 2.1), (0, 0, 1.05))
        E.caja("puertas", "cromo", (0.12, 0.07, 0.03), (0.38, -0.04, 1.0))
        E.caja("lectores", "negro", (0.08, 0.03, 0.12), (0.75, -0.14, 1.25))
        E.caja("lectores", "rojo_luz", (0.02, 0.01, 0.02), (0.75, -0.158, 1.29))
        kit.letrero_texto(E, 0.75, -0.14, 1.95, str(numero), ancho=0.3, alto=0.14, tam=0.08)


def numero_salon(piso, i):
    """i = 0..7: los 4 del lado sur (de poniente a oriente) y luego los 4 del norte."""
    return f"{piso}{i + 1:02d}" if piso > 1 else f"1{i + 1:02d}"


# ------------------------------------------------------------------ un piso
def piso(E, n, detalle="alto"):
    """Planta n (1 = PB … 5) dibujada en z = 0 (para apilar, usa E.en(0, 0, (n-1)*PISO))."""
    r = random.Random(n * 17)
    caos = n in (4, 5)
    # --- salones
    for i, cx in enumerate(SALONES_X + SALONES_X):
        sur = i < 4
        num = numero_salon(n, i)
        with E.en(cx, 5.0 if sur else 18.6, 0, 180 if sur else 0):
            if detalle == "bajo":
                salon_bajo(E, num)
            elif n == 2:
                laboratorio(E, num, es_203=(num == "203"), sem=i)
            elif num == "503":
                lugares.salon(E, "503", "503")
            elif num == "407":
                lugares.salon(E, "407", "407")
            else:
                lugares.salon(E, num, "vacio" if caos else "normal", sem=n*10 + i)
    # --- pasillo: piso, plafón, casilleros entre puertas
    largo = X1 - X0
    E.caja("piso", "loseta_oscura" if n == 2 else "loseta", (largo + 6.0, Y_PAS1 - Y_PAS0, 0.12), ((X0 + X1 + 6.0)/2, (Y_PAS0 + Y_PAS1)/2, -0.06))
    if n == 2:
        E.caja("techo", "techo", (largo, Y_PAS1 - Y_PAS0, 0.03), (0, (Y_PAS0 + Y_PAS1)/2, ALTO_SALON + 0.015))
        for k in range(16):
            x = X0 + 2 + k*4
            if k % 2 == 0: kit.lampara(E, x, (Y_PAS0 + Y_PAS1)/2, ALTO_SALON)
            E.caja("emergencia", "plastico_blanco", (0.3, 0.1, 0.12), (x + 1.5, Y_PAS1 - 0.24, 2.75))
            E.caja("emergencia", "verde_salida", (0.25, 0.01, 0.06), (x + 1.5, Y_PAS1 - 0.295, 2.73))
    else:
        kit.plafon(E, X0, X1, Y_PAS0, Y_PAS1, ALTO_SALON, lamparas_cada=(4.0, 3.6))
    if detalle == "alto" and n != 2:
        for i, cx in enumerate(SALONES_X):
            for lado in ("S", "N"):
                xa, xb = cx - 4.8, cx + 4.8
                cuantos = int((xb - xa) / 0.38)
                abiertos = [k for k in range(cuantos) if caos and r.random() < 0.15]
                if lado == "S":
                    kit.casillero(E, xb, Y_PAS0 + 0.3, 180, n=cuantos, abierto=abiertos, sem=r.randrange(999))
                else:
                    if n == 5 and cx == SALONES_X[0]:
                        continue            # frente al 504 va el casillero atravesado
                    kit.casillero(E, xa, Y_PAS1 - 0.3, 0, n=cuantos, abierto=abiertos, sem=r.randrange(999))
    # cara de pasillo pintada (los salones traen paneles grises por dentro) y zoclo
    for cx in SALONES_X:
        for y, sg in ((Y_PAS0 + 0.085, 1), (Y_PAS1 - 0.085, -1)):
            for a, b in ((cx - 7.0, cx - 6.15), (cx - 5.05, cx + 5.05), (cx + 6.15, cx + 7.0)):
                E.caja("muros", "pared", (b - a, 0.02, ALTO_SALON), ((a + b)/2, y, ALTO_SALON/2))
                E.caja("muros", "zoclo", (b - a, 0.012, 0.1), ((a + b)/2, y + sg*0.015, 0.05))
    # muro poniente del pasillo con ventana (la «ventana del extremo sur» en el libro), muro oriente con la puerta de emergencia
    E.caja("muros", "pared", (0.15, Y_PAS1 - Y_PAS0, 0.95), (X0, (Y_PAS0 + Y_PAS1)/2, 0.475))
    E.caja("muros", "pared", (0.15, Y_PAS1 - Y_PAS0, ALTO_SALON - 2.7), (X0, (Y_PAS0 + Y_PAS1)/2, 2.7 + (ALTO_SALON - 2.7)/2))
    with E.en(X0, (Y_PAS0 + Y_PAS1)/2, 0, 90): kit.ventanal(E, -1.7, 1.7, 0)
    # tramos de muro del pasillo junto al bloque central (los salones ya traen su muro de pasillo)
    E.caja("muros", "pared", (10.0, 0.15, ALTO_SALON), (0, Y_PAS0, ALTO_SALON/2)) if n > 1 else None
    for sx in (-1, 1):
        E.caja("muros", "pared", (3.0, 0.15, ALTO_SALON), (sx*3.5, Y_PAS1, ALTO_SALON/2))      # boca de la escalera de 4 m
    E.caja("muros", "pared", (4.0, 0.15, ALTO_SALON - 2.4), (0, Y_PAS1, 2.4 + (ALTO_SALON - 2.4)/2))
    # extintor a la mitad, máquina de café, tableros, letreros
    kit.extintor(E, -12.0 + 5.2, Y_PAS1 - 0.48, rot=180) if False else kit.extintor(E, -5.4, Y_PAS1 - 0.02, rot=180)
    kit.maquina_cafe(E, 7.0 - 1.2, Y_PAS0 + 0.5, rot=0) if n != 2 else None
    kit.tablero_avisos(E, 3.5, Y_PAS0 + 0.1, rot=0, ancho=1.2) if n != 2 else None
    kit.letrero_salida(E, X1 - 0.1, (Y_PAS0 + Y_PAS1)/2, 2.6, rot=90)
    # --- bloque central sur: elevador y, según el piso, vestíbulo, baño, sala de maestros o cuarto de limpieza
    bloque_central_sur(E, n, detalle)
    # --- detalles del libro por piso
    if detalle == "alto":
        if n == 3:
            E.caja("objetos", "plastico_naranja", (0.55, 0.4, 0.06), (-20.0, Y_PAS0 + 1.6, 0.03), rot=(0, 0, 25))   # chaleco de brigadista
            E.caja("objetos", "plastico_amarillo", (0.5, 0.04, 0.02), (-20.0, Y_PAS0 + 1.6, 0.065), rot=(0, 0, 25))
        if caos:
            for _ in range(22): kit.hoja_suelta(E, r.uniform(X0 + 1, X1 - 1), r.uniform(Y_PAS0 + 0.6, Y_PAS1 - 0.6), r.uniform(0, 180))
        if n == 5:
            # el 504 (norte, poniente): casillero atravesado frente a la puerta, dos butacas y un bote encima
            cx = SALONES_X[0]
            with E.en(cx - 5.6, Y_PAS1 - 0.6, 0, 6):
                kit.casillero(E, -1.0, 0, 0, n=5, sem=3)
            kit.butaca(E, cx - 6.2, Y_PAS1 - 1.2, 40, tirada=True)
            kit.bote_basura(E, cx - 5.0, Y_PAS1 - 1.3, 30, tirado=True)
            E.cilindro("objetos", "tela_roja", 0.11, 0.07, (cx - 3.0, (Y_PAS0 + Y_PAS1)/2, 0.035))     # la gorra de Mauricio
            kit.mancha(E, X0 + 1.4, 11.6, (1.6, 1.4), 30)                                              # junto a la ventana del extremo
            E.caja("manchas", "sangre", (2.6, 0.004, 0.5), (-14, Y_PAS0 + 0.08, 1.1), rot=(0, 8, 0))
        if n == 4:
            E.caja("objetos", "negro", (0.1, 0.05, 0.16), (14.0, 11.5, 0.02), rot=(90, 0, 40))             # la radio de don Ramiro (sigue hablando)
    # --- escalera principal (bloque central norte) y de emergencia (extremo oriente): solo el rellano de este piso
    #     (los tramos se dibujan completos en edificio_completo / piso suelto)


def bloque_central_sur(E, n, detalle):
    """x -5 .. 5, y 0 .. 10. PB: vestíbulo con la entrada de vidrio. Pisos: elevador + baño + sala de maestros
    (5.º: el cuarto de limpieza de Zet en lugar del baño)."""
    # elevador (x -5 .. -2.5, y 7.5 .. 10), abre al pasillo
    E.caja("elevador", "concreto", (2.5, 0.15, ALTO_SALON + 0.8), (-3.75, 7.5, (ALTO_SALON + 0.8)/2))
    E.caja("elevador", "concreto", (0.15, 2.5, ALTO_SALON + 0.8), (-2.5, 8.75, (ALTO_SALON + 0.8)/2))
    with E.en(-3.75, 9.95, 0, 180):
        E.caja("elevador", "acero", (1.6, 0.1, 2.4), (0, 0, 1.2))
        E.caja("elevador", "negro", (0.01, 0.11, 2.2), (0, 0, 1.1))
        E.caja("elevador", "acero", (0.1, 0.05, 0.25), (1.0, -0.03, 1.2))
        if n == 1:
            E.caja("elevador", "papel", (0.21, 0.005, 0.28), (0.25, -0.06, 1.5), rot=(0, 4, 0))
            E.caja("elevador", "carton", (0.25, 0.006, 0.04), (0.25, -0.062, 1.65))
    if n == 1:
        vestibulo_pb(E, detalle)
        return
    # muro de fachada sur del bloque central con ventanas
    E.caja("muros", "pared", (10.0, 0.15, 0.95), (0, 0, 0.475))
    E.caja("muros", "pared", (10.0, 0.15, ALTO_SALON - 2.7), (0, 0, 2.7 + (ALTO_SALON - 2.7)/2))
    kit.ventanal(E, -4.9, 4.9, 0)
    E.caja("piso", "loseta", (10.0, 10.0, 0.12), (0, 5.0, -0.06))
    for sx in (-1, 1): E.caja("muros", "pared", (0.15, 10.0, ALTO_SALON), (sx*5.0, 5.0, ALTO_SALON/2))
    # sala de maestros / oficina al frente (y 0 .. 7.4)
    E.caja("muros", "pared", (10.0, 0.15, ALTO_SALON), (0, 7.4, ALTO_SALON/2)) if False else None
    E.caja("muros", "pared", (7.5, 0.15, ALTO_SALON), (1.25, 7.4, ALTO_SALON/2))
    kit.plafon(E, -5, 5, 0, 10, ALTO_SALON, (3.0, 3.0))
    if detalle == "alto":
        E.caja("muebles", "madera", (3.6, 1.2, 0.05), (0, 3.4, 0.76))
        for dx in (-1.6, 1.6):
            for dy in (-0.5, 0.5): E.caja("muebles", "fierro", (0.05, 0.05, 0.74), (dx, 3.4 + dy, 0.37))
        for k in range(4):
            kit.silla(E, -1.2 + k*0.8, 2.5, 0); kit.silla(E, -1.2 + k*0.8, 4.3, 180)
        kit.archivero(E, 4.4, 6.6, 180); kit.librero(E, -4.6, 3.0, -90, sem=n)
        kit.maquina_cafe(E, 4.4, 1.0, 90) if False else None
    if n == 5:
        # cuarto de limpieza de Zet: x 1.8 .. 5, y 7.4 .. 10; su rejilla mira al sur, hacia los talleres
        with E.en(3.4, 8.7, 0, 180):
            lugares.cuarto_limpieza(E) if detalle == "alto" else E.caja("muros", "pared", (3.2, 2.6, 0.1), (0, 0, 0.05))
    else:
        # baño (x -2.5 .. 5, y 7.4 .. 10) — el del 3.º es el del libro
        with E.en(1.25, 8.7, 0, 180):
            E.caja("piso", "azulejo", (7.4, 2.5, 0.12), (0, 0, -0.04))
            if detalle == "alto":
                for k in range(3):
                    E.cilindro("lavabos", "plastico_blanco", 0.2, 0.12, (-2.6 + k*0.8, 0.9, 0.86), r2=0.16)
                E.caja("lavabos", "concreto", (2.6, 0.55, 0.08), (-1.8, 0.95, 0.85))
                E.caja("lavabos", "cromo", (2.4, 0.02, 0.9), (-1.8, 1.2, 1.55))
                for k in range(3):
                    E.caja("cubiculos", "plastico_beige", (0.03, 1.3, 1.8), (0.6 + k*1.1, 0.3, 1.1))
                    E.cilindro("cubiculos", "plastico_blanco", 0.2, 0.4, (1.15 + k*1.1, 0.7, 0.2))
                kit.letrero_texto(E, -3.3, -1.3, 2.3, "SANITARIOS", ancho=1.0, alto=0.2, tam=0.08)
                if n == 3: kit.mancha(E, -0.5, 0.3, (0.7, 0.5), 30)


def vestibulo_pb(E, detalle):
    """Planta baja, bloque central sur (x -5 .. 5, y 0 .. 10): la entrada de vidrio (rota), la caseta de don Ramiro
    con su taza de café, la ventanilla de servicios escolares, la coordinación con el teléfono descolgado y el vaso
    de lápices, el tablero de corcho con la feria de proyectos, la banca y el letrero del edificio."""
    H = ALTO_SALON
    E.caja("piso", "loseta", (10.0, 10.0, 0.12), (0, 5.0, -0.06))
    kit.plafon(E, -5, 5, 0, 10, H, (3.0, 3.0))
    # fachada de vidrio con la puerta doble (la hoja izquierda rota)
    for s in (-1, 1):
        x0, x1 = (1.3, 5.0) if s > 0 else (-5.0, -1.3)
        E.caja("fachada", "vidrio", (x1 - x0, 0.03, H), ((x0 + x1)/2, 0, H/2))
        for k in range(4): E.caja("fachada", "aluminio", (0.08, 0.15, H), (x0 + (x1 - x0)*k/3, 0, H/2))
    E.caja("fachada", "aluminio", (10.0, 0.15, 0.1), (0, 0, H - 0.05))
    E.caja("fachada", "aluminio", (2.6, 0.15, 0.1), (0, 0, 2.4))
    E.caja("puertas", "aluminio", (1.25, 0.06, 0.06), (-0.67, 0, 0.05)); E.caja("puertas", "aluminio", (1.25, 0.06, 0.06), (-0.67, 0, 2.35))
    with E.en(1.3, 0, 0, -160):
        E.caja("puertas", "vidrio", (1.25, 0.02, 2.3), (0.62, 0, 1.2))
        E.caja("puertas", "aluminio", (0.06, 0.06, 2.3), (1.22, 0, 1.2))
    r = random.Random(3)
    for _ in range(30):
        E.caja("vidrios", "vidrio", (r.uniform(0.05, 0.22), r.uniform(0.05, 0.22), 0.006), (r.uniform(-1.8, 0.5), r.uniform(0.2, 2.2), 0.004),
               rot=(0, 0, r.uniform(0, 180)))
    for sx in (-1, 1): E.caja("muros", "pared", (0.15, 10.0, H), (sx*5.0, 5.0, H/2))
    # caseta de vigilancia (oriente)
    with E.en(3.4, 2.6, 0, 0):
        E.caja("caseta", "plastico_beige", (2.2, 0.08, 1.05), (0, -0.9, 0.525))
        E.caja("caseta", "plastico_beige", (0.08, 1.8, 1.05), (-1.1, 0, 0.525))
        E.caja("caseta", "madera_clara", (2.3, 0.45, 0.04), (0, -0.9, 1.08))
        E.caja("caseta", "vidrio", (2.2, 0.02, 1.1), (0, -0.9, 1.65)); E.caja("caseta", "vidrio", (0.02, 1.8, 1.1), (-1.1, 0, 1.65))
        E.caja("caseta", "plastico_beige", (2.3, 1.9, 0.06), (0, 0, 2.25))
        E.cilindro("caseta", "plastico_blanco", 0.045, 0.1, (0.6, -0.95, 1.15))           # su taza de café
        E.caja("caseta", "negro", (0.08, 0.06, 0.14), (0.9, -0.85, 1.17))                  # el cargador de la radio, vacío
        if detalle == "alto":
            kit.silla(E, 0.2, 0, 180)
            kit.letrero_texto(E, 0, -0.94, 2.05, "CASETA 1 · VIGILANCIA", ancho=1.5, alto=0.16, tam=0.07)
    # ventanilla de servicios escolares (poniente)
    with E.en(-4.92, 3.0, 0, -90):
        E.caja("ventanilla", "madera", (3.0, 0.3, 1.1), (0, -0.15, 0.55))
        E.caja("ventanilla", "madera_clara", (3.1, 0.45, 0.04), (0, -0.2, 1.12))
        E.caja("ventanilla", "vidrio", (3.0, 0.02, 1.2), (0, -0.05, 1.75))
        if detalle == "alto":
            kit.letrero_texto(E, 0, -0.08, 2.65, "SERVICIOS ESCOLARES", ancho=2.4, alto=0.28, tam=0.13)
            kit.reloj_pared(E, 1.3, -0.05, 2.65)
            E.caja("ventanilla", "negro", (0.15, 0.12, 0.1), (-0.8, -0.25, 1.19))
    # coordinación: mostrador con el teléfono descolgado, el vaso de lápices y la computadora
    if detalle == "alto":
        with E.en(1.8, 6.6, 0, 0):
            E.caja("coordinacion", "madera", (2.6, 0.7, 1.05), (0, 0, 0.525))
            E.caja("coordinacion", "madera_clara", (2.7, 0.8, 0.04), (0, 0, 1.07))
            E.caja("coordinacion", "negro", (0.2, 0.18, 0.08), (-0.8, 0, 1.13))
            E.caja("coordinacion", "negro", (0.22, 0.06, 0.05), (-0.65, -0.25, 1.11), rot=(0, 0, 30))
            E.cilindro("coordinacion", "plastico_azul", 0.045, 0.11, (0.3, 0, 1.145))
            for k in range(6): E.cilindro("coordinacion", "plastico_amarillo", 0.004, 0.18, (0.3 + (k % 3 - 1)*0.015, (k // 3 - 0.5)*0.02, 1.22), lados=6)
            E.caja("coordinacion", "negro", (0.5, 0.04, 0.32), (0.8, 0.1, 1.3)); E.caja("coordinacion", "pantalla", (0.46, 0.01, 0.28), (0.8, 0.075, 1.3))
        kit.tablero_avisos(E, -1.5, 9.85, rot=180, ancho=1.6)
        kit.letrero_texto(E, -1.5, 9.83, 2.1, "FERIA DE PROYECTOS", rot=180, ancho=1.0, alto=0.16, fondo="plastico_naranja", tam=0.07)
        E.cilindro("objetos", "plastico_amarillo", 0.004, 0.17, (-1.4, 9.8, 1.6), rot=(90, 0, 0), lados=6)   # el lápiz de Vale
        kit.banca(E, -2.0, 1.4, 10)
        kit.expendedora(E, 4.5, 6.0, 90)
    E.caja("muros", "pared", (5.0, 0.15, H), (2.5, 10.0, H/2))          # muro al pasillo con la boca del vestíbulo (x -2.5 .. 0)


# ------------------------------------------------------------------ fachada y azotea
def fachada_y_azotea(E, pisos=5):
    """La piel exterior: marco de concreto (columnas cada 14 m y cantos de losa en cada piso), antepechos, la
    escalera de emergencia, marquesina y letrero sobre la entrada, y la azotea con pretil, tinacos, equipos de aire
    y ductos. La azotea va en grupos «techo…» para que el visor la pueda esconder."""
    H = pisos * PISO
    y0, y1 = -0.15, 23.75
    xs = [X0, -19.0, -5.0, 5.0, 19.0, X1]
    for x in xs:
        for y in (y0, y1):
            E.caja("estructura", "concreto", (0.55, 0.5, H + 1.2), (x, y, (H + 1.2)/2 - 0.1))
    for p in range(pisos + 1):
        z = p * PISO
        for y in (y0, y1):
            E.caja("estructura", "concreto", (X1 - X0 + 0.6, 0.45, 0.55 if p else 0.3), (0, y, z - 0.2 if p else 0.0))
            if 0 < p < pisos or p == 0:
                pass
        if 0 < p:
            # entrepiso en los extremos y bajo el bloque central (cierra los huecos entre plafón y losa)
            for y, h in ((y0 + 0.1, 0.8),):
                pass
    # antepecho y cerramiento por fuera (franja de panel entre ventanales, cada piso)
    for p in range(pisos):
        z = p * PISO
        for y in (y0 - 0.05, y1 + 0.05):
            E.caja("fachada", "pared", (X1 - X0, 0.08, 0.6), (0, y, z + 0.3 + 0.35)) if p else None
            E.caja("fachada", "pared_azul", (X1 - X0, 0.08, 0.75), (0, y, z + 3.2 + 0.375 - 0.05))
    for x in (X0 - 0.1, X1 + 0.1):
        E.caja("fachada", "ladrillo", (0.12, 23.9, H + 1.0), (x, 11.8, (H + 1.0)/2 - 0.05))
    # caja de la escalera de emergencia (x 33 .. 39): muros de ladrillo
    E.caja("fachada", "ladrillo", (6.3, 0.2, H + 1.0), (36.0, 8.0, (H + 1.0)/2 - 0.05))
    E.caja("fachada", "ladrillo", (6.3, 0.2, H + 1.0), (36.0, 15.6, (H + 1.0)/2 - 0.05))
    E.caja("fachada", "ladrillo", (0.2, 7.8, H + 1.0), (39.1, 11.8, (H + 1.0)/2 - 0.05))
    # marquesina y letrero sobre la entrada (PB, bloque central sur)
    E.caja("fachada", "concreto", (8.0, 2.6, 0.25), (0, -1.3, 3.4))
    for sx in (-1, 1): E.cilindro("fachada", "acero", 0.08, 3.3, (sx*3.6, -2.4, 1.65), lados=10)
    kit.letrero_texto(E, 0, -2.62, 3.4, "EDIFICIO ACADÉMICO", ancho=5.0, alto=0.22, fondo="concreto", letra="plastico_azul", tam=0.2)
    kit.letrero_texto(E, -26.0, y0 - 0.1, H - 1.0, "UNIVERSIDAD NEW AGE STORM", ancho=9.0, alto=0.7, fondo="plastico_blanco", letra="plastico_azul", tam=0.45)
    # azotea: losa, pretil, tinacos, equipos y ductos
    E.caja("techo_losa", "concreto", (X1 - X0 + 6.6, 24.0, 0.3), (3.0, 11.8, H + 0.15))
    for (cx, cy, sx, sy) in ((3.0, -0.1, X1 - X0 + 6.8, 0.2), (3.0, 23.7, X1 - X0 + 6.8, 0.2), (X0 - 0.1, 11.8, 0.2, 24.0), (39.3, 11.8, 0.2, 24.0)):
        E.caja("techo_pretil", "concreto", (sx, sy, 1.0), (cx, cy, H + 0.8))
    for k, x in enumerate((-20.0, -17.5, 22.0)):
        E.cilindro("techo_tinacos", "negro", 0.75, 1.6, (x, 19.0, H + 1.1), lados=16)
        E.cilindro("techo_tinacos", "negro", 0.3, 0.12, (x, 19.0, H + 1.96), lados=12)
    for k in range(6):
        x = -28 + k*10
        E.caja("techo_equipos", "plastico_beige", (1.6, 1.0, 1.1), (x, 6.0, H + 0.85))
        E.cilindro("techo_equipos", "negro", 0.4, 0.05, (x, 6.0, H + 1.43), lados=14)
        E.caja("techo_ductos", "lamina", (0.6, 6.0, 0.6), (x, 10.0, H + 0.6))
    E.caja("techo_ductos", "lamina", (60.0, 0.7, 0.7), (0, 12.8, H + 0.65))
    E.caja("techo_acceso", "concreto", (3.0, 3.0, 2.6), (0, 18.0, H + 1.6))
    E.caja("techo_acceso", "metal_casillero", (1.0, 0.06, 2.1), (0, 16.47, H + 1.35))


# ------------------------------------------------------------------ todo
def nucleos(E, pisos=5):
    """La escalera principal (bloque central norte, entra desde el pasillo en y = 13.6) y la de emergencia (x 33..39)."""
    with E.en(0, Y_PAS1 + 0.05, 0, 0):
        escalera(E, ancho=9.7, fondo=9.75, pisos=pisos - 1)
    with E.en(X1 + 0.1, (Y_PAS0 + Y_PAS1)/2, 0, -90):
        escalera(E, ancho=7.4, fondo=5.8, pisos=pisos - 1, mat_pared="ladrillo")
        for p in range(pisos):
            z = p * PISO
            with E.en(0, 0.05, z, 0):
                abierta = 70 if p == 4 else 0           # en el 5.º, la puerta de la esquina que se abrió de golpe
                for s in (-1, 1): E.caja("puertas", "aluminio", (0.06, 0.2, 2.15), (s*0.62, 0, 1.075))
                with E.en(-0.6, 0, 0, abierta):
                    E.caja("puertas", "metal_casillero", (1.2, 0.05, 2.1), (0.6, 0, 1.05))
                    E.caja("puertas", "acero", (0.9, 0.08, 0.06), (0.6, -0.04, 1.0))
                E.caja("muros", "ladrillo", (2.5, 0.15, ALTO_SALON + 0.8), (-2.55, 0, (ALTO_SALON + 0.8)/2))
                E.caja("muros", "ladrillo", (2.5, 0.15, ALTO_SALON + 0.8), (2.55, 0, (ALTO_SALON + 0.8)/2))
                E.caja("muros", "ladrillo", (1.3, 0.15, ALTO_SALON + 0.8 - 2.2), (0, 0, 2.2 + (ALTO_SALON + 0.8 - 2.2)/2))


def edificio_completo(E, detalle="bajo", pisos=5):
    for n in range(1, pisos + 1):
        with E.en(0, 0, (n - 1) * PISO, 0):
            piso(E, n, detalle)
    nucleos(E, pisos)
    fachada_y_azotea(E, pisos)
