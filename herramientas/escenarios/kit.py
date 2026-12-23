"""Muebles y piezas de la Universidad New Age Storm para armar los lugares del libro (página y Roblox).

Cada función recibe el Escenario E y dibuja en coordenadas locales (usa E.en(...) para moverla).
Convenciones: metros, Z arriba. Un salón mira con el pizarrón hacia -X, la puerta en -Y (pasillo) y las
ventanas en +Y (afuera). Alturas del edificio: 4 m de piso a piso, 3.2 m libres en los salones.
"""
import math, random

PISO_A_PISO = 4.0
ALTO_SALON = 3.2


# ---------------------------------------------------------------- muebles
def butaca(E, x, y, rot=0, floja=False, tirada=False):
    """Butaca de paleta: asiento y respaldo de plástico, paleta de fórmica a la derecha y patas de tubo."""
    with E.en(x, y, 0, rot):
        if tirada:
            with E.en(0, 0, 0.22, 0):
                E.caja("butacas", "plastico_azul", (0.44, 0.42, 0.03), (0, 0, 0), rot=(85, 0, 0))
                E.caja("butacas", "fierro", (0.4, 0.04, 0.5), (0, 0.05, 0.0), rot=(0, 0, 0))
            return
        E.caja("butacas", "plastico_azul", (0.44, 0.42, 0.03), (0, 0, 0.45))
        E.caja("butacas", "plastico_azul", (0.42, 0.03, 0.34), (0, 0.21, 0.72), rot=(-8, 0, 0))
        E.caja("butacas", "madera_clara", (0.32, 0.46, 0.022), (0.27, -0.12, 0.72))          # paleta
        E.caja("butacas", "fierro", (0.02, 0.02, 0.26), (0.36, -0.02, 0.59))                 # brazo de la paleta
        for dx in (-0.19, 0.19):
            for dy in (-0.18, 0.18):
                if floja and dx > 0 and dy < 0:
                    E.caja("butacas", "fierro", (0.022, 0.022, 0.44), (dx + 0.03, dy, 0.2), rot=(0, 14, 0))
                else:
                    E.cilindro("butacas", "fierro", 0.011, 0.45, (dx, dy, 0.225), lados=6)
        E.caja("butacas", "fierro", (0.4, 0.02, 0.02), (0, 0.18, 0.06))
        E.caja("butacas", "fierro", (0.4, 0.02, 0.02), (0, -0.18, 0.06))
        E.caja("butacas", "fierro", (0.02, 0.02, 0.3), (0, 0.2, 0.6))


def escritorio(E, x, y, rot=0, mat="madera", ancho=1.4, fondo=0.7):
    with E.en(x, y, 0, rot):
        E.caja("muebles", mat, (ancho, fondo, 0.04), (0, 0, 0.75))
        E.caja("muebles", mat, (0.03, fondo - 0.05, 0.72), (-ancho/2 + 0.03, 0, 0.37))
        E.caja("muebles", mat, (0.03, fondo - 0.05, 0.72), (ancho/2 - 0.03, 0, 0.37))
        E.caja("muebles", mat, (ancho - 0.08, 0.02, 0.4), (0, fondo/2 - 0.04, 0.52))
        E.caja("muebles", "madera_clara", (0.4, fondo - 0.08, 0.6), (ancho/2 - 0.25, 0, 0.42))   # cajonera
        for z in (0.25, 0.45, 0.62):
            E.caja("muebles", "aluminio", (0.1, 0.01, 0.015), (ancho/2 - 0.25, -fondo/2 + 0.03, z))


def silla(E, x, y, rot=0, mat="plastico_gris"):
    with E.en(x, y, 0, rot):
        E.caja("muebles", mat, (0.42, 0.42, 0.03), (0, 0, 0.46))
        E.caja("muebles", mat, (0.42, 0.03, 0.38), (0, 0.2, 0.68))
        for dx in (-0.18, 0.18):
            for dy in (-0.18, 0.18):
                E.cilindro("muebles", "fierro", 0.01, 0.46, (dx, dy, 0.23), lados=6)


def librero(E, x, y, rot=0, ancho=0.9, alto=1.8, fondo=0.35, libros=True, sem=0):
    r = random.Random(sem)
    with E.en(x, y, 0, rot):
        E.caja("muebles", "metal_casillero", (ancho, 0.02, alto), (0, fondo/2, alto/2))
        for s in (-1, 1):
            E.caja("muebles", "metal_casillero", (0.02, fondo, alto), (s*ancho/2, 0, alto/2))
        n = 5
        for k in range(n + 1):
            z = 0.05 + k*(alto - 0.08)/n
            E.caja("muebles", "metal_casillero", (ancho, fondo, 0.02), (0, 0, z))
            if libros and k < n:
                xx = -ancho/2 + 0.03
                while xx < ancho/2 - 0.05:
                    g = r.uniform(0.025, 0.06); h = r.uniform(0.2, 0.3)
                    if r.random() < 0.12: xx += 0.08; continue
                    E.caja("libros", f"libro{r.randrange(7)}", (g, fondo*0.75, h), (xx + g/2, 0, z + 0.01 + h/2))
                    xx += g + 0.004


def archivero(E, x, y, rot=0):
    with E.en(x, y, 0, rot):
        E.caja("muebles", "metal_casillero", (0.47, 0.62, 1.33), (0, 0, 0.665))
        for k in range(4):
            z = 0.17 + k*0.32
            E.caja("muebles", "metal_casillero", (0.45, 0.01, 0.3), (0, -0.315, z))
            E.caja("muebles", "aluminio", (0.12, 0.02, 0.02), (0, -0.33, z + 0.08))
            E.caja("muebles", "papel", (0.06, 0.005, 0.03), (0, -0.322, z + 0.12))


def casillero(E, x, y, rot=0, n=1, abierto=(), torcido=False, color="metal_casillero", sem=0):
    """Fila de n casilleros de 38 cm, 1.8 m de alto, con rejillas, manija y número."""
    r = random.Random(sem)
    with E.en(x, y, 0, rot):
        E.caja("casilleros", color, (0.38*n, 0.45, 1.8), (0.38*n/2, 0, 0.98))
        E.caja("casilleros", "fierro", (0.38*n, 0.45, 0.08), (0.38*n/2, 0, 0.04))
        for i in range(n):
            cx = 0.19 + i*0.38
            if i in abierto:
                with E.en(cx - 0.18, -0.23, 0, -100 + r.uniform(-15, 15)):
                    E.caja("casilleros", color, (0.36, 0.015, 1.76), (0.18, 0, 0.98))
                E.caja("casilleros", "negro", (0.34, 0.01, 1.7), (cx, -0.215, 0.98))
                if r.random() < 0.6:
                    E.caja("casilleros", f"libro{r.randrange(7)}", (0.25, 0.3, 0.05), (cx, 0, 1.55))
                continue
            E.caja("casilleros", color, (0.36, 0.012, 1.76), (cx, -0.228, 0.98))
            for k in range(3):
                E.caja("casilleros", "negro", (0.2, 0.004, 0.012), (cx, -0.236, 1.72 - k*0.03))
                E.caja("casilleros", "negro", (0.2, 0.004, 0.012), (cx, -0.236, 0.3 - k*0.03))
            E.caja("casilleros", "cromo", (0.03, 0.03, 0.12), (cx + 0.13, -0.245, 1.05))
            E.caja("casilleros", "aluminio", (0.07, 0.004, 0.035), (cx, -0.236, 1.55))


def puerta_salon(E, x, y, rot=0, numero=None, abierta=0, mat="madera"):
    """Puerta de 1 m con marco de aluminio, ventanilla angosta «como una mano» y placa con el número."""
    with E.en(x, y, 0, rot):
        for s in (-1, 1):
            E.caja("puertas", "aluminio", (0.06, 0.26, 2.15), (s*0.53, 0, 1.075))
        E.caja("puertas", "aluminio", (1.12, 0.26, 0.06), (0, 0, 2.18))
        if abierta is None:
            pass                                   # la hoja va aparte (animada)
        else:
          with E.en(-0.5, 0, 0, abierta):
            E.caja("puertas", mat, (1.0, 0.045, 2.1), (0.5, 0, 1.05))
            E.caja("puertas", "vidrio", (0.1, 0.05, 0.55), (0.3, 0, 1.55))
            E.caja("puertas", "cromo", (0.12, 0.07, 0.03), (0.88, 0, 1.0))
        if numero:
            E.caja("puertas", "plastico_azul", (0.28, 0.02, 0.14), (0.78, -0.14, 2.0))
            E.texto("puertas", "pintura_blanca", str(numero), (0.78, -0.152, 2.0), tam=0.09, rot=(90, 0, 0), grosor=0.003)


def ventanal(E, x0, x1, y, base=0.95, alto=1.75, modulo=1.2):
    """Ventanal corrido con cancelería de aluminio; las hojas abren 20 cm (por seguridad)."""
    L = x1 - x0
    E.caja("ventanas", "vidrio", (L, 0.02, alto), ((x0 + x1)/2, y, base + alto/2))
    k = max(1, round(L / modulo))
    for i in range(k + 1):
        xx = x0 + L*i/k
        E.caja("ventanas", "aluminio", (0.05, 0.1, alto), (xx, y, base + alto/2))
    for z in (base, base + alto, base + alto*0.72):
        E.caja("ventanas", "aluminio", (L, 0.1, 0.05), ((x0 + x1)/2, y, z))
    E.caja("ventanas", "concreto", (L, 0.3, 0.04), ((x0 + x1)/2, y - 0.1, base - 0.02))     # repisa


def lampara(E, x, y, z, larga=1.22):
    E.caja("lamparas", "aluminio", (larga + 0.04, 0.32, 0.06), (x, y, z - 0.03))
    E.caja("lamparas", "luz", (larga, 0.26, 0.015), (x, y, z - 0.065))


def plafon(E, x0, x1, y0, y1, z, lamparas_cada=(3.0, 2.4), hueco=None):
    """Plafón de placas de 60 cm (la textura trae la retícula) con lámparas."""
    E.caja("techo", "techo", (x1 - x0, y1 - y0, 0.03), ((x0 + x1)/2, (y0 + y1)/2, z + 0.015))
    nx = max(1, round((x1 - x0) / lamparas_cada[0])); ny = max(1, round((y1 - y0) / lamparas_cada[1]))
    for i in range(nx):
        for j in range(ny):
            lampara(E, x0 + (x1 - x0)*(i + 0.5)/nx, y0 + (y1 - y0)*(j + 0.5)/ny, z)


def extintor(E, x, y, z=1.0, rot=0, gabinete=True):
    with E.en(x, y, 0, rot):
        if gabinete:
            E.caja("extintores", "plastico_rojo", (0.32, 0.18, 0.7), (0, 0.09, z))
            E.caja("extintores", "vidrio", (0.28, 0.01, 0.6), (0, -0.005, z))
        E.cilindro("extintores", "plastico_rojo", 0.08, 0.46, (0, 0.09, z - 0.04))
        E.cilindro("extintores", "negro", 0.025, 0.08, (0, 0.09, z + 0.23))
        E.caja("extintores", "papel", (0.1, 0.005, 0.12), (0, 0.005, z + 0.45))


def letrero_salida(E, x, y, z, rot=0):
    with E.en(x, y, 0, rot):
        E.caja("letreros", "plastico_blanco", (0.36, 0.06, 0.16), (0, 0, z))
        E.caja("letreros", "verde_salida", (0.32, 0.005, 0.12), (0, -0.032, z))


def bote_basura(E, x, y, rot=0, tirado=False, mat="aluminio"):
    if tirado:
        E.cilindro("muebles", mat, 0.18, 0.6, (x, y, 0.18), rot=(90, 0, rot), lados=12)
    else:
        E.cilindro("muebles", mat, 0.18, 0.6, (x, y, 0.3), lados=12, r2=0.2)


def maquina_cafe(E, x, y, rot=0):
    with E.en(x, y, 0, rot):
        E.caja("maquinas", "plastico_gris", (0.75, 0.65, 1.83), (0, 0, 0.915))
        E.caja("maquinas", "pantalla", (0.4, 0.01, 0.55), (-0.08, -0.33, 1.25))
        E.caja("maquinas", "negro", (0.22, 0.12, 0.26), (-0.05, -0.3, 0.58))
        E.caja("maquinas", "plastico_naranja", (0.12, 0.01, 0.4), (0.25, -0.33, 1.25))
        E.cilindro("maquinas", "papel", 0.035, 0.09, (-0.05, -0.28, 0.5))


def expendedora(E, x, y, rot=0):
    with E.en(x, y, 0, rot):
        E.caja("maquinas", "plastico_rojo", (0.95, 0.8, 1.85), (0, 0, 0.925))
        E.caja("maquinas", "vidrio", (0.62, 0.01, 1.2), (-0.12, -0.405, 1.15))
        for k in range(5):
            for j in range(5):
                E.caja("maquinas", ["plastico_amarillo", "plastico_azul", "plastico_verde", "plastico_naranja", "plastico_blanco"][(k + j) % 5],
                       (0.08, 0.08, 0.14), (-0.38 + j*0.13, -0.3, 0.68 + k*0.22))
        E.caja("maquinas", "negro", (0.16, 0.01, 0.5), (0.33, -0.405, 1.3))


def tablero_avisos(E, x, y, z=1.5, rot=0, ancho=1.2):
    r = random.Random(int(x*7 + y*3))
    with E.en(x, y, 0, rot):
        E.caja("avisos", "aluminio", (ancho + 0.04, 0.03, 0.84), (0, 0.01, z))
        E.caja("avisos", "corcho", (ancho, 0.02, 0.8), (0, 0, z))
        for k in range(6):
            E.caja("avisos", r.choice(["papel", "papel", "plastico_amarillo", "plastico_blanco"]), (r.uniform(0.18, 0.3), 0.004, r.uniform(0.2, 0.3)),
                   (r.uniform(-ancho/2 + 0.2, ancho/2 - 0.2), -0.012, z + r.uniform(-0.25, 0.25)), rot=(0, r.uniform(-6, 6), 0))


def pizarron(E, x, y, z=1.45, rot=0, ancho=4.0, flechas=False):
    with E.en(x, y, 0, rot):
        E.caja("pizarron", "aluminio", (ancho + 0.08, 0.04, 1.28), (0, 0.01, z))
        E.caja("pizarron", "pizarron", (ancho, 0.02, 1.2), (0, -0.005, z))
        E.caja("pizarron", "aluminio", (ancho, 0.1, 0.03), (0, -0.05, z - 0.62))
        if flechas:                                       # las flechas de Ortega
            r = random.Random(7)
            for k in range(14):
                x0 = r.uniform(-ancho/2 + 0.3, ancho/2 - 0.6); z0 = z + r.uniform(-0.45, 0.45)
                L = r.uniform(0.3, 0.8); a = r.uniform(-25, 25)
                with E.en(x0, -0.018, 0, 0):
                    E.caja("pizarron", "plumon_azul", (L, 0.002, 0.012), (L/2, 0, z0 - z + z), rot=(0, a, 0))
            E.texto("pizarron", "plumon_azul", "dy/dx = ky  →  y = Ce^kx", (0, -0.018, z + 0.3), tam=0.12, grosor=0.002)


def minisplit(E, x, y, z, rot=0):
    with E.en(x, y, 0, rot):
        E.caja("muebles", "plastico_blanco", (0.9, 0.22, 0.3), (0, 0, z))
        E.caja("muebles", "plastico_gris", (0.8, 0.01, 0.04), (0, -0.112, z - 0.1))


def reloj_pared(E, x, y, z, rot=0):
    with E.en(x, y, 0, rot):
        E.cilindro("muebles", "plastico_blanco", 0.16, 0.04, (0, 0, z), rot=(90, 0, 0), lados=20)
        E.caja("muebles", "negro", (0.01, 0.006, 0.11), (0, -0.022, z + 0.04))
        E.caja("muebles", "negro", (0.08, 0.006, 0.01), (0.03, -0.022, z))


def banca(E, x, y, rot=0, largo=1.8, mat="madera"):
    with E.en(x, y, 0, rot):
        for k in range(3):
            E.caja("bancas", mat, (largo, 0.12, 0.04), (0, -0.14 + k*0.14, 0.45))
        for k in range(2):
            E.caja("bancas", mat, (largo, 0.1, 0.04), (0, 0.26, 0.62 + k*0.13), rot=(-12, 0, 0))
        for s in (-1, 1):
            E.caja("bancas", "fierro", (0.05, 0.5, 0.44), (s*(largo/2 - 0.15), 0, 0.22))
            E.caja("bancas", "fierro", (0.05, 0.05, 0.45), (s*(largo/2 - 0.15), 0.25, 0.65), rot=(-12, 0, 0))


def poste_luz(E, x, y, alto=7.0, camara=False, doblado=False):
    E.cilindro("postes", "acero", 0.09, alto, (x, y, alto/2), r2=0.06, lados=10)
    E.entre("postes", "acero", (x, y, alto - 0.1), (x + 1.2, y, alto + 0.1), 0.07)
    E.caja("postes", "aluminio", (0.6, 0.3, 0.12), (x + 1.3, y, alto + 0.05))
    E.caja("postes", "luz", (0.5, 0.22, 0.02), (x + 1.3, y, alto - 0.02))
    if camara:
        if doblado:
            E.entre("postes", "fierro", (x, y - 0.1, alto*0.7), (x + 0.2, y - 0.35, alto*0.7 - 0.25), 0.04)
        else:
            E.caja("camaras", "plastico_blanco", (0.14, 0.32, 0.14), (x, y - 0.25, alto*0.7))
            E.cilindro("camaras", "negro", 0.045, 0.05, (x, y - 0.43, alto*0.7), rot=(90, 0, 0))


def arbol(E, x, y, alto=5.0, sem=0):
    """Árbol: tronco con tres ramas y una copa de varios bultos con textura de follaje (dos tonos)."""
    r = random.Random(sem)
    E.cilindro("arboles", "madera", 0.16, alto*0.55, (x, y, alto*0.275), r2=0.1, lados=9)
    for k in range(3):
        a = r.uniform(0, 6.28) + k*2.1
        E.entre("arboles", "madera", (x, y, alto*0.45), (x + math.cos(a)*1.0, y + math.sin(a)*1.0, alto*0.68), 0.09)
    for k in range(7):
        a = r.uniform(0, 6.28); d = r.uniform(0.2, 1.1) if k else 0
        E.esfera("follaje", "pasto" if k % 2 else "follaje", alto*r.uniform(0.15, 0.22),
                 (x + math.cos(a)*d, y + math.sin(a)*d, alto*r.uniform(0.62, 0.86)), esc=(1.15, 1.15, 0.85))


def auto(E, x, y, rot=0, color="plastico_rojo", puertas_abiertas=False, subido=0.0, inclinado=0.0):
    """Sedán de 4.4 m con llantas, vidrios, faros y defensa."""
    with E.en(x, y, subido, rot):
        with E.en(0, 0, 0, 0):
            E.caja("autos", color, (4.4, 1.78, 0.62), (0, 0, 0.62), rot=(inclinado, 0, 0))
            E.caja("autos", color, (2.3, 1.62, 0.5), (-0.2, 0, 1.17), rot=(inclinado, 0, 0))
            E.caja("autos", "vidrio", (2.32, 1.6, 0.42), (-0.2, 0, 1.18), rot=(inclinado, 0, 0))
            E.caja("autos", "negro", (0.08, 1.7, 0.2), (2.22, 0, 0.5))
            E.caja("autos", "negro", (0.08, 1.7, 0.2), (-2.22, 0, 0.5))
            for s in (-1, 1):
                E.caja("autos", "plastico_blanco", (0.03, 0.3, 0.12), (2.21, s*0.6, 0.7))
                E.caja("autos", "rojo_luz", (0.03, 0.3, 0.1), (-2.21, s*0.6, 0.72))
            for dx in (-1.38, 1.38):
                for dy in (-0.82, 0.82):
                    E.cilindro("autos", "goma", 0.33, 0.24, (dx, dy, 0.33), rot=(90, 0, 0), lados=14)
                    E.cilindro("autos", "aluminio", 0.2, 0.25, (dx, dy, 0.33), rot=(90, 0, 0), lados=10)
            if puertas_abiertas:
                for s, dx in ((1, 0.35), (-1, 0.35), (1, -0.75)):
                    with E.en(dx + 0.55, s*0.89, 0, s*55):
                        E.caja("autos", color, (1.05, 0.06, 0.72), (-0.52, 0, 0.75))
                        E.caja("autos", "vidrio", (0.9, 0.03, 0.4), (-0.5, 0, 1.25))


def letrero_texto(E, x, y, z, txt, rot=0, ancho=1.4, alto=0.3, fondo="plastico_azul", letra="pintura_blanca", tam=0.14):
    with E.en(x, y, 0, rot):
        E.caja("letreros", fondo, (ancho, 0.03, alto), (0, 0, z))
        E.texto("letreros", letra, txt, (0, -0.018, z), tam=tam, grosor=0.004)


def hoja_suelta(E, x, y, rot=0, z=0.002):
    E.caja("basura", "papel", (0.21, 0.28, 0.002), (x, y, z), rot=(0, 0, rot))


def mancha(E, x, y, tam=(0.6, 0.4), rot=0, mat="sangre", z=0.003):
    E.caja("manchas", mat, (tam[0], tam[1], 0.003), (x, y, z), rot=(0, 0, rot))
