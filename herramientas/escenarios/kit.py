"""Muebles y piezas de la Universidad New Age Storm (página y Roblox).

Convenciones: metros, Z arriba, dibujadas en coordenadas locales (se colocan con E.en). Lo que va en la pared mira a
-Y y tiene la pared en +Y; lo que se ve por atrás de la pared se quita. Las piezas que se repiten usan E.pieza.
Colores de la guía: butacas amarillas, casilleros azules, piso blanco de cuadros, paneles acústicos grises.
"""
import math, random
import numpy as np
import rotulos as R

PISO_A_PISO = 4.0
ALTO_SALON = 3.0


# ================================================================ muebles de salón
def _butaca(E, floja=False):
    f = "butacas"
    def asiento(u, v):          # concha de plástico: más honda al centro y con el frente caído
        x, y = (u - .5)*.44, (v - .5)*.42; return (x, y, .455 + .10*(abs(u - .5)*1.7)**3 - .020*math.sin(math.pi*v) - .030*max(0, .28 - v)/.28 + .03*max(0, v - .8)/.2)
    def respaldo(u, v):
        x = (u - .5)*(.42 - .05*v); return (x, .235 + .075*v - .045*(1 - (2*u - 1)**2) + .02, .60 + .30*v - .02*(2*u - 1)**4)
    E.hoja(f, "butaca_amarilla", asiento, 6, 5, .012); E.hoja(f, "butaca_amarilla", respaldo, 6, 4, .012)
    p = .19; q = .014
    for s in (-1, 1):
        a = .03 if floja and s > 0 else 0
        E.tubo(f, "fierro", [(s*p + a*2, -.20, q), (s*p + a, -.185, .43), (s*p, .17, .435), (s*(p + .012), .205, q)], .0115, dobla=.06)
        if E.lejos: E.tubo(f, "fierro", [(s*.13, .24, .44), (s*.13, .318, .85)], .010); continue
        E.cilindro(f, "goma", .016, .022, (s*p + a*2, -.20, .011)); E.cilindro(f, "goma", .016, .022, (s*(p + .012), .205, .011))
        E.tubo(f, "fierro", [(s*.13, .10, .432), (s*.13, .245, .462), (s*.13, .262, .60), (s*.13, .318, .85)], .010, dobla=.05)
    E.tubo(f, "fierro", [(-p, -.19, .15), (p, -.19, .15)], .008); E.tubo(f, "fierro", [(-p, .19, .15), (p, .19, .15)], .008)
    if not E.movil and E.fino:
        for k in range(5): E.tubo(f, "fierro", [(-.14 + k*.07, -.19, .15), (-.14 + k*.07, .19, .15)], .0035, lados=4, tapas=False)      # parrilla para libros
    E.tubo(f, "fierro", [(p, .12, .44), (p + .055, .10, .60), (p + .055, -.22, .665)], .0115, dobla=.07)       # brazo
    pal = [(.045, .10), (.115, .08), (.135, -.10), (.13, -.40), (.10, -.44), (-.22, -.44), (-.25, -.41), (-.25, -.24), (-.22, -.205), (.0, -.17), (.035, -.10)]
    with E.en(.165, .02, .69, 0): E.extrusion(f, "madera_clara", pal, .018, rot=(0, 0, 0), bisel=.003); E.extrusion(f, "negro", [(x*1.014, y*1.014) for x, y in pal], .010, rot=(0, 0, 0), bisel=0)


def butaca(E, x, y, rot=0, floja=False, tirada=False):
    r = E.r.random()
    if tirada:
        g = "atras" if r < .4 else "lado"
        with E.en(x, y, .235 if g == "lado" else .275, rot):
            with E.en(0, 0, 0, 0, ry=-88 if g == "lado" else 0, rx=-96 if g == "atras" else 0):
                with E.en(0 if g == "atras" else -.02, 0 if g == "atras" else 0, 0 if g == "lado" else 0): E.pieza("butaca", _butaca, 1 - r*.12)
        return
    with E.en(x, y, 0, rot): E.pieza("butaca_floja" if floja else "butaca", (lambda e: _butaca(e, True)) if floja else _butaca, 1 - r*.12)


def _silla(E, mat):
    f = "muebles"
    E.hoja(f, mat, lambda u, v: ((u - .5)*.43, (v - .5)*.42, .455 - .018*math.sin(math.pi*u)*math.sin(math.pi*v) - .03*max(0, .2 - v)/.2), 5, 5, .014)
    E.hoja(f, mat, lambda u, v: ((u - .5)*.40, .215 + .06*v - .04*(1 - (2*u - 1)**2), .62 + .22*v), 5, 3, .014)
    for s in (-1, 1):
        E.tubo(f, "cromo", [(s*.21, -.22, .01), (s*.185, -.17, .445), (s*.185, .17, .445), (s*.20, .24, .01)], .0105, dobla=.05)
        E.tubo(f, "cromo", [(s*.17, .12, .445), (s*.17, .225, .48), (s*.17, .275, .80)], .0095, dobla=.05); [E.cilindro(f, "goma", .015, .02, (s*a, b, .01)) for a, b in ((.21, -.22), (.20, .24))]


def silla(E, x, y, rot=0, mat="plastico_gris", tirada=False):
    with E.en(x, y, .24 if tirada else 0, rot):
        with E.en(rx=-95 if tirada else 0, z=.03 if tirada else 0): E.pieza("silla_" + mat, lambda e: _silla(e, mat), 1 - E.r.random()*.1)


def escritorio(E, x, y, rot=0, mat="madera", ancho=1.4, fondo=.7, cosas=True):
    with E.en(x, y, 0, rot):
        E.caja("muebles", mat, (ancho, fondo, .032), (0, 0, .745), bisel=.006); E.caja("muebles", "negro", (ancho - .02, fondo - .02, .012), (0, 0, .724))
        for s in (-1, 1):
            E.tubo("muebles", "metal_negro", [(s*(ancho/2 - .06), -fondo/2 + .05, .02), (s*(ancho/2 - .06), -fondo/2 + .05, .715), (s*(ancho/2 - .06), fondo/2 - .05, .715), (s*(ancho/2 - .06), fondo/2 - .05, .02)], .018, dobla=.05)
            for t in (-1, 1): E.cilindro("muebles", "goma", .022, .02, (s*(ancho/2 - .06), t*(fondo/2 - .05), .01))
        E.caja("muebles", mat, (ancho - .16, .018, .42), (0, fondo/2 - .07, .48))
        E.caja("muebles", "metal_gris", (.40, fondo - .14, .60), (ancho/2 - .32, 0, .41), bisel=.008)
        for k, (z, h) in enumerate(((.60, .16), (.42, .16), (.205, .23))): E.caja("muebles", "metal_gris", (.385, .018, h), (ancho/2 - .32, -fondo/2 + .062, z)); E.caja("muebles", "cromo", (.12, .02, .014), (ancho/2 - .32, -fondo/2 + .045, z + h/2 - .04))
        if cosas:
            for k in range(3): E.rotulo("objetos", lambda k=k: R.hoja(k + 3), f"hoja{k + 3}", .21, .28, (-ancho/2 + .35 + k*.05, -.08 + k*.03, .7625 + k*.0012), (0, 0, 8 - k*13))
            libro(E, -.02, .16, .762, 12, 1); libro(E, .0, .15, .797, -6, 3)


def libro(E, x, y, z, rot=0, k=0, tam=(.17, .24, .035), abierto=False, grupo="libros"):
    with E.en(x, y, z, rot):
        if abierto:
            for s in (-1, 1): E.hoja(grupo, "papel", lambda u, v, s=s: (s*u*tam[0], (v - .5)*tam[1], .008 + .022*math.sin(math.pi*min(1, u*1.05))), 4, 1)
            E.caja(grupo, f"libro{k % 7}", (tam[0]*2.05, tam[1]*1.03, .004), (0, 0, .003)); return
        w, d, h = tam; E.caja(grupo, "papel", (w - .008, d - .012, h - .006), (.002, 0, h/2)); E.caja(grupo, f"libro{k % 7}", (w, d, .003), (0, 0, .0015)); E.caja(grupo, f"libro{k % 7}", (w, d, .003), (0, 0, h - .0015)); E.caja(grupo, f"libro{k % 7}", (.004, d, h), (-w/2, 0, h/2))


def lomos(E, L, z, sem, prof=.2, hmax=.29, denso=.9, grupo="libros"):
    """hilera de libros a lo largo de X (0..L), lomo hacia -Y. Un solo color por lomo y algunos inclinados."""
    r = random.Random(sem); x = .01
    while x < L - .04:
        if r.random() > denso: x += r.uniform(.05, .16); continue
        g, h = r.uniform(.020, .052), r.uniform(.62, 1)*hmax
        if x + g > L: break
        p = prof*r.uniform(.8, 1); t = r.uniform(.78, 1); inc = r.uniform(5, 12) if r.random() < .05 else 0
        E.caja(grupo, f"libro{r.randrange(7)}", (g, p, h), (x + g/2 + (h*.5*math.sin(math.radians(inc))), p/2, z + h/2), (0, inc, 0), bisel=.003 if g > .03 and not E.movil else 0, sin="+y -z", tono=t); x += g + .0015 + (h*math.sin(math.radians(inc)) if inc else 0)


def _librero(E, ancho, alto, fondo, sem, mat, niveles, libros):
    f = "muebles"
    E.caja(f, mat, (ancho, .012, alto), (0, fondo/2 - .006, alto/2))
    for s in (-1, 1): E.caja(f, mat, (.022, fondo, alto), (s*(ancho/2 - .011), 0, alto/2), bisel=.004)
    for k in range(niveles + 1):
        z = .06 + k*(alto - .075)/niveles; E.caja(f, mat, (ancho - .03, fondo - .01, .020), (0, 0, z), bisel=.003)
        if libros and k < niveles:
            with E.en(-ancho/2 + .03, -fondo/2 + .03, 0): lomos(E, ancho - .06, z + .010, sem*31 + k, fondo*.72, min(.29, (alto - .075)/niveles - .05), .86)


def librero(E, x, y, rot=0, ancho=.9, alto=1.8, fondo=.32, libros=True, sem=0, mat="metal_gris", niveles=5):
    with E.en(x, y, 0, rot): E.pieza(f"librero{ancho}{alto}{sem % 3}{mat}{libros}", lambda e: _librero(e, ancho, alto, fondo, sem % 3, mat, niveles, libros))


def _archivero(E, abierto):
    f = "muebles"; E.caja(f, "metal_gris", (.47, .60, 1.32), (0, .01, .68), bisel=.012); E.caja(f, "metal_negro", (.43, .56, .03), (0, .01, .015))
    for k in range(4):
        z = .20 + k*.32; d = .28 if k == abierto else 0
        E.caja(f, "metal_gris", (.445, .022, .30), (0, -.302 - d, z), bisel=.006); E.caja(f, "cromo", (.13, .022, .016), (0, -.326 - d, z + .05)); E.caja(f, "aluminio", (.09, .008, .045), (0, -.315 - d, z + .10)); E.caja(f, "papel", (.075, .004, .032), (0, -.3205 - d, z + .10)); E.cilindro(f, "cromo", .009, .01, (.18, -.316 - d, z + .11), (90, 0, 0))
        if d:
            for s in (-1, 1): E.caja(f, "metal_gris", (.010, d, .20), (s*.205, -.29 - d/2, z - .04))
            for j in range(9): E.caja(f, "carton" if j % 3 else "papel", (.38, .004, .23), (0, -.30 - d + .03 + j*.028, z - .02), (4 - j, 0, 0))


def archivero(E, x, y, rot=0, abierto=-1):
    with E.en(x, y, 0, rot): E.pieza(f"archivero{abierto}", lambda e: _archivero(e, abierto))


# ================================================================ casilleros azules
def _casillero(E, modo):
    f, m = "casilleros", "metal_casillero"; w, d, h = .38, .45, 1.8
    if modo == "cerrado":
        pass
    else:
        for s in (-1, 1): E.caja(f, m, (.012, d, h), (s*(w/2 - .006), 0, h/2 + .08), bisel=0)
        E.caja(f, m, (w, .01, h), (0, d/2 - .005, h/2 + .08), sin="+y"); [E.caja(f, m, (w, d, .014), (0, 0, z)) for z in (.09, 1.50, h + .073)]
        E.tubo(f, "cromo", [(-w/2, .02, 1.44), (w/2, .02, 1.44)], .009, tapas=False)
    E.caja(f, "metal_negro", (w, d - .05, .08), (0, .02, .04), sin="+z -z")
    def puerta(e):
        e.caja(f, m, (w - .014, .018, h - .02), (0, 0, h/2), bisel=.005)
        for z0 in (h - .17, .12):
            for k in range(4): e.caja(f, "metal_negro", (.18, .006, .010), (0, -.0105, z0 + k*.026)); e.caja(f, m, (.18, .014, .005), (0, -.014, z0 + k*.026 + .010), (28, 0, 0), bisel=0)
        e.caja(f, "acero", (.045, .012, .17), (.125, -.012, h*.53), bisel=.003); e.caja(f, "metal_negro", (.026, .008, .10), (.125, -.0165, h*.53 - .01)); e.caja(f, "cromo", (.018, .024, .045), (.125, -.026, h*.53 - .015), bisel=.004)
        e.caja(f, "aluminio", (.075, .006, .034), (0, -.0115, h - .30), bisel=.002)
    if modo == "cerrado":
        with E.en(0, -d/2 - .004, .09): puerta(E)
    else:
        with E.en(-w/2 + .008, -d/2 - .004, .09, -(68 if modo == "abierto1" else 118)):
            with E.en(w/2 - .008): puerta(E)
        r = random.Random(modo)
        if modo == "abierto1": [libro(E, -.03 + r.uniform(-.02, .02), .02, 1.512 + k*.036, r.uniform(-12, 12), k + 2, grupo=f) for k in range(4)]; mochila(E, .0, .02, .10, 0, "tela_negra", grupo=f)
        else: E.hoja(f, "tela_roja", lambda u, v: ((u - .5)*(.26 - .06*(1 - v)), .02 + .03*math.sin(u*14)*(1 - v*.7), 1.42 - .75*(1 - v)), 9, 4, .008); E.bloque_redondo(f, "tela_gris", (.26, .30, .14), (0, 0, .17), .05)


def casillero(E, x, y, rot=0, n=1, abierto=(), sem=0, tirado=False):
    """Fila de n casilleros azules de 38 cm y 1.88 m, con rejillas, jaladera y porta-nombre."""
    with E.en(x, y, 0, rot):
        for i in range(n):
            with E.en(.19 + i*.38): m = "cerrado" if i not in abierto else ("abierto1", "abierto2")[(i + sem) % 2]; E.pieza("casillero_" + m, lambda e, m=m: _casillero(e, m), 1 - E.r.random()*.14)
        E.caja("casilleros", "metal_casillero", (.38*n, .47, .02), (.19*n, 0, 1.89), bisel=.004); [E.caja("casilleros", "metal_casillero", (.014, .45, 1.8), (x, 0, .98), bisel=.003) for x in (.007, .38*n - .007)]


# ================================================================ puertas y ventanas
def hoja_puerta(P, mat="madera", ancho=1.0, alto=2.1, ventanilla=True, grupo="puerta", barra=False):
    """Hoja con bisagra en x=0: chapa, zoclo de lámina, ventanilla angosta «como una mano», manija y cerradura."""
    P.caja(grupo, mat, (ancho, .044, alto), (ancho/2, 0, alto/2), bisel=.005)
    for s in (-1, 1):
        P.caja(grupo, "acero", (ancho - .06, .003, .22), (ancho/2, s*.0235, .14))
        if ventanilla:
            P.caja(grupo, "metal_negro", (.145, .010, .60), (ancho*.30, s*.024, 1.52), bisel=.003); P.caja(grupo, "vidrio_auto", (.10, .012, .555), (ancho*.30, s*.0245, 1.52), bisel=0)
        if barra: P.caja(grupo, "acero", (ancho*.78, .05, .07), (ancho/2, s*.05, 1.0), bisel=.012); [P.caja(grupo, "metal_negro", (.07, .05, .10), (ancho/2 + t*ancho*.40, s*.045, 1.0)) for t in (-1, 1)]
        else: P.caja(grupo, "acero", (.045, .006, .19), (ancho - .075, s*.025, 1.02), bisel=.002); P.tubo(grupo, "cromo", [(ancho - .075, s*.025, 1.05), (ancho - .075, s*.068, 1.05), (ancho - .19, s*.068, 1.05)], .0095, dobla=.02)
    for z in (.25, 1.05, 1.85): P.cilindro(grupo, "acero", .009, .10, (0, -.018, z))


def marco_puerta(E, ancho=1.0, alto=2.1, mat="metal_negro", prof=.21, grupo="puertas"):
    for s in (-1, 1): E.caja(grupo, mat, (.05, prof, alto + .05), (s*(ancho/2 + .03), 0, (alto + .05)/2), bisel=.006)
    E.caja(grupo, mat, (ancho + .11, prof, .05), (0, 0, alto + .03), bisel=.006)


def placa(E, x, z, txt, y=-.085, ancho=.24, alto=.13, fondo="1c3f73", rot=0):
    E.caja("letreros", "aluminio", (ancho + .012, .008, alto + .012), (x, y - .004, z), sin="+y"); E.rotulo("letreros", lambda: R.letrero(str(txt), 96, 52, fondo, "f4f4f0", "negra"), f"placa{txt}{fondo}", ancho, alto, (x, y - .0085, z))


def puerta_salon(E, x, y, rot=0, numero=None, abierta=0, mat="madera", dos_lados=False):
    with E.en(x, y, 0, rot):
        marco_puerta(E)
        if abierta is not None:
            with E.en(-.5, 0, 0, abierta): E.pieza("hoja_" + mat, lambda e: hoja_puerta(e, mat, grupo="puertas"))
        if numero:
            placa(E, .78, 1.72, numero)
            if dos_lados:
                with E.en(rz=180): placa(E, .78, 1.72, numero)


def puerta_lab(E, x, y, numero, rot=0):
    """2.º piso: sin ventanilla, lector de tarjeta con la lucecita en rojo y cerradura de llave."""
    with E.en(x, y, 0, rot):
        marco_puerta(E, mat="acero")
        with E.en(-.5): E.pieza("hoja_lab", lambda e: hoja_puerta(e, "metal_blanco", ventanilla=False, grupo="puertas"))
        E.bloque_redondo("lectores", "metal_negro", (.085, .03, .135), (.74, -.10, 1.22), .012); E.caja("lectores", "rojo_luz", (.022, .006, .010), (.74, -.1165, 1.265)); E.caja("lectores", "plastico_gris", (.055, .004, .045), (.74, -.116, 1.20))
        placa(E, .78, 1.72, numero, fondo="26313a"); E.rotulo("letreros", lambda: R.letrero("SOLO\nPERSONAL\nAUTORIZADO", 110, 80, "f0b51e", "1b1b1b", "negra"), "autorizado", .22, .16, (0, -.0265, 1.55))


def ventanal(E, x0, x1, y, base=.95, alto=1.75, modulo=1.2, repisa=True, abiertas=(), persianas=0, sem=0, afuera=False, exterior=True):
    """Ventanal corrido: cancelería de aluminio con antepecho; las hojas proyectables solo abren 20 cm."""
    L = x1 - x0; k = max(1, round(L/modulo)); g = "ventanas"; w = L/k; t = alto*.62; r = random.Random(sem)
    for i in range(k + 1): E.caja(g, "aluminio", (.045, .08, alto), (x0 + L*i/k, y, base + alto/2), bisel=.004)
    for z, h in ((base + .02, .045), (base + alto - .02, .045), (base + t, .035)): E.caja(g, "aluminio", (L, .08, h), ((x0 + x1)/2, y, z), bisel=.004)
    for i in range(k):
        xc = x0 + w*(i + .5); E.caja(g, "vidrio", (w - .05, .008, alto - t - .05), (xc, y, base + (alto + t)/2)); ab = i in abiertas
        with E.en(xc, y + .01, base + t - .02, rx=(18 if ab else 0)):         # hoja con bisagra arriba
            E.caja(g, "vidrio", (w - .10, .008, t - .10), (0, .0, -t/2 + .02))
            if E.fino and (ab or not E.movil):
                for s in (-1, 1): E.caja(g, "aluminio", (.030, .032, t - .05), (s*(w/2 - .042), 0, -t/2 + .02), bisel=.003)
                for z in (-.012, -t + .055): E.caja(g, "aluminio", (w - .07, .032, .030), (0, 0, z), bisel=.003)
                E.caja(g, "metal_negro", (.09, .03, .016), (0, -.03, -t + .07))
        if persianas and r.random() < persianas:                               # persiana a media altura
            b = r.uniform(.25, .8)*alto; n = int(b/(.05 if not E.movil else .09))
            for j in range(n): E.caja(g, "plastico_beige", (w - .06, .038, .0025), (xc, y - .075, base + alto - .06 - j*b/n), (28, 0, 0), bisel=0)
            E.caja(g, "plastico_beige", (w - .05, .045, .035), (xc, y - .075, base + alto - .03)); E.caja(g, "plastico_beige", (w - .06, .03, .018), (xc, y - .075, base + alto - .06 - b))
    if exterior: E.caja("muros", "exterior", (L + .3, .004, alto + .10), ((x0 + x1)/2, y + .34, base + alto/2), sin="+y -x +x -z +z", bisel=0)       # el día nublado, solo visible desde adentro
    if repisa: E.caja(g, "concreto", (L + .05, .24, .035), ((x0 + x1)/2, y - .09, base - .012), bisel=.008)


# ================================================================ techo y luz
def _lampara(E, larga, prendida):
    g = "lamparas"; an = .30
    for s in (-1, 1): E.caja(g, "metal_blanco", (larga, .022, .07), (0, s*an/2, -.035), bisel=.003); E.caja(g, "metal_blanco", (.022, an, .07), (s*larga/2, 0, -.035), bisel=.003)
    E.caja(g, "metal_blanco", (larga, an, .008), (0, 0, -.006), sin="+z")
    for s in (-1, 1): E.cilindro(g, "luz" if prendida else "luz_apagada", .013, larga - .10, (0, s*.07, -.035), (0, 90, 0), bisel=0)
    if not E.movil and E.fino:
        for k in range(int(larga/.16)): E.caja(g, "aluminio", (.004, an - .03, .035), (-larga/2 + .12 + k*.16, 0, -.050), bisel=0)
    E.plano(g, "luz" if prendida else "luz_apagada", larga - .06, an - .05, (0, 0, -.016), (180, 0, 0))


def lampara(E, x, y, z, larga=1.22, prendida=True, rot=0):
    with E.en(x, y, z, rot): E.pieza(f"lampara{larga}{'on' if prendida else 'off'}", lambda e: _lampara(e, larga, prendida))


def plafon(E, x0, x1, y0, y1, z, lamparas_cada=(3.0, 2.4), hueco=None, apagadas=(), rot=0):
    n = E.paso; E.caja("techo", "techo", (x1 - x0, y1 - y0, .03), ((x0 + x1)/2, (y0 + y1)/2, z + .015), sin="+z -x +x -y +y")
    nx, ny = max(1, round((x1 - x0)/lamparas_cada[0])), max(1, round((y1 - y0)/lamparas_cada[1]))
    for i in range(nx):
        for j in range(ny): lampara(E, x0 + (x1 - x0)*(i + .5)/nx, y0 + (y1 - y0)*(j + .5)/ny, z, prendida=(i, j) not in apagadas, rot=rot)
    # lo que trae cualquier techo de escuela, acomodado a la retícula de 60 cm: difusores de aire, detectores de humo y una placa caída
    r = random.Random(round((x1 - x0)*31 + (y1 - y0)*7)); W, F = x1 - x0, y1 - y0
    if min(W, F) < 3 or not E.fino: return
    lam = [(x0 + W*(i + .5)/nx, y0 + F*(j + .5)/ny) for i in range(nx) for j in range(ny)]
    def lugar():
        for _ in range(40):
            x, y = (math.floor(r.uniform(x0 + .7, x1 - .7)/.6) + .5)*.6, (math.floor(r.uniform(y0 + .7, y1 - .7)/.6) + .5)*.6
            if all(abs(x - a) > .95 or abs(y - b) > .62 for a, b in lam) and x0 + .4 < x < x1 - .4 and y0 + .4 < y < y1 - .4: lam.append((x, y)); return x, y
    for _ in range(max(1, round(W*F/55))):
        p = lugar()
        if p:
            for k in range(4): E.caja("techo", "metal_blanco", ((.56 - k*.13,)*2 + (.012,)), (*p, z - .004 - k*.007), (0, 0, 0), sin="+z", bisel=.004); E.caja("techo", "negro", ((.50 - k*.13,)*2 + (.002,)), (*p, z - .011 - k*.007), sin="+z", bisel=0) if k < 3 else None
    for _ in range(max(1, round(W*F/80))):
        p = lugar()
        if p: E.torno("techo", "plastico_blanco", [(0, -.050), (.030, -.048), (.044, -.034), (.055, -.030), (.058, 0)], (*p, z), suave=60)
    p = lugar()
    if p and W*F > 60:
        E.caja("techo", "oscuro", (.565, .565, .002), (*p, z - .003), sin="+z", bisel=0); E.caja("techo", "techo", (.58, .58, .016), (p[0] + .02, p[1] - .06, z - .17), (32, 6, 0)); [E.tubo("techo", "negro", [(p[0] - .1 + k*.1, p[1] + .1, z), (p[0] - .06 + k*.11, p[1] + .12, z - .18 - k*.07), (p[0] - .02 + k*.05, p[1] + .16, z - .30 - k*.10)], .004, lados=4, dobla=.05) for k in range(3)]


# ================================================================ cosas de pared
def _extintor(E):
    g = "extintores"; y = -.10
    E.torno(g, "metal_rojo", [(0, -.235), (.062, -.235), (.074, -.222), (.075, -.10), (.075, .13), (.066, .172), (.040, .20), (.022, .212), (.022, .225)], (0, y, 0), suave=50)
    E.torno(g, "negro", [(.076, -.232), (.078, -.20), (.076, -.198)], (0, y, 0)); E.cilindro(g, "cromo", .020, .035, (0, y, .240)); E.caja(g, "metal_negro", (.026, .13, .016), (0, y - .035, .275), (12, 0, 0)); E.caja(g, "metal_negro", (.022, .11, .012), (0, y - .035, .245), (-8, 0, 0))
    E.cilindro(g, "acero", .017, .014, (.026, y - .008, .238), (90, 0, 25)); E.tubo(g, "goma", [(0, y - .02, .235), (-.07, y - .03, .20), (-.092, y - .01, .06), (-.088, y, -.10)], .009, dobla=.05); E.cilindro(g, "goma", .014, .07, (-.087, y, -.13), r2=.010)
    E.caja(g, "metal_negro", (.05, .03, .22), (0, -.014, .05), sin="+y"); E.torno(g, "papel", [(.0762, -.06), (.0762, .09)], (0, y, 0), (0, 0, -150), vuelta=120, lados=6)


def extintor(E, x, y, z=1.0, rot=0, gabinete=False, letrero=True):
    with E.en(x, y, 0, rot):
        with E.en(0, 0, z): E.pieza("extintor", _extintor)
        if letrero: E.rotulo("letreros", lambda: R.letrero("EXTINTOR", 100, 130, "c3201b", "ffffff", "negra"), "extintor", .20, .26, (0, -.006, z + .62))


def letrero_salida(E, x, y, z, rot=0):
    with E.en(x, y, 0, rot): E.caja("letreros", "metal_blanco", (.40, .05, .18), (0, -.025, z), bisel=.006, sin="+y"); E.rotulo("letreros", R.salida, "salida", .37, .155, (0, -.0515, z), mat="pantallas")


def letrero_texto(E, x, y, z, txt, rot=0, ancho=1.4, alto=.3, fondo="1f4f8f", letra="f2f2ee", tam=None, tipo="normal", marco="aluminio"):
    with E.en(x, y, 0, rot):
        E.caja("letreros", marco, (ancho + .03, .025, alto + .03), (0, -.0125, z), bisel=.004, sin="+y"); k = min(420/ancho, 150/alto, 260)
        E.rotulo("letreros", lambda: R.letrero(txt, int(ancho*k), int(alto*k), fondo, letra, tipo), f"{txt}{fondo}{ancho:.2f}", ancho, alto, (0, -.0262 - (.014 if ancho > 1.7 else 0), z))


def tablero_avisos(E, x, y, z=1.5, rot=0, ancho=1.2, alto=.85, feria=False):
    r = random.Random(int(x*7 + y*3) + 5)
    with E.en(x, y, 0, rot):
        E.caja("avisos", "corcho", (ancho, .015, alto), (0, -.008, z), sin="+y", bisel=0)
        for s in (-1, 1): E.caja("avisos", "madera", (.035, .03, alto + .05), (s*ancho/2, -.015, z), sin="+y"); E.caja("avisos", "madera", (ancho + .035, .03, .035), (0, -.015, z + s*alto/2), sin="+y")
        n = int(ancho/.24)
        for k in range(n*2):
            if feria and k // 2 == n//2: continue
            i = r.randrange(9); w = r.uniform(.15, .20); px, pz = -ancho/2 + ancho*(k//2 + .5)/n + r.uniform(-.02, .02), z + (.19 if k % 2 else -.19) + r.uniform(-.03, .03)
            if r.random() < .28: q = r.randrange(4); E.rotulo("avisos", lambda q=q: R.cartel(*(("TORNEO\nDE\nAJEDREZ", "CAFETERÍA"), ("SE BUSCA\nGATO", "LLAMAR"), ("CURSO\nSABATINO", "INSCRÍBETE"), ("JUEGOS\nINTER", "ESTADIO"))[q], fondo=("2d5b8e", "c4a02a", "3b7a55", "8d2f3f")[q], sem=q), f"cartel{q}", w, w*1.35, (px, -.018, pz), (90, r.uniform(-7, 7), 0))
            else: E.rotulo("avisos", lambda i=i: R.hoja(i), f"hoja{i}", w, w*1.3, (px, -.018, pz), (90, r.uniform(-7, 7), 0))
            E.esfera("avisos", ("plastico_rojo", "plastico_azul", "plastico_amarillo")[k % 3], .007, (px, -.024, pz + w*.55))
        if feria: E.rotulo("avisos", lambda: R.cartel("FERIA DE\nPROYECTOS", "SÁB 13 NOV", sem=2), "feria", .42, .57, (0, -.0195, z), (90, -2, 0))


def pizarron(E, x, y, z=1.45, rot=0, ancho=4.0, tipo="normal", alto=None):
    alto = alto or ancho*290/960
    with E.en(x, y, 0, rot):
        E.rotulo("pizarron", lambda: R.pizarron(tipo), "pizarron_" + tipo, ancho, alto, (0, -.022, z))
        for s in (-1, 1): E.caja("pizarron", "aluminio", (.035, .035, alto + .06), (s*(ancho/2 + .012), -.0175, z), sin="+y"); E.caja("pizarron", "aluminio", (ancho + .05, .035, .035), (0, -.0175, z + s*(alto/2 + .012)), sin="+y")
        E.caja("pizarron", "aluminio", (ancho*.5, .075, .014), (0, -.055, z - alto/2 - .02)); E.caja("pizarron", "aluminio", (ancho*.5, .008, .022), (0, -.092, z - alto/2 - .012))
        for k, m in enumerate(("plastico_azul", "plastico_rojo", "negro")): E.cilindro("pizarron", m, .009, .13, (-.3 + k*.19, -.06, z - alto/2 - .004), (0, 90, k*4), bisel=0)
        E.caja("pizarron", "tela_gris", (.14, .05, .035), (.45, -.058, z - alto/2 + .004), bisel=.006)


def minisplit(E, x, y, z, rot=0):
    with E.en(x, y, z, rot):
        E.extrusion("muebles", "plastico_blanco", [(0, -.14), (.17, -.14), (.215, -.09), (.215, .05), (.185, .12), (.12, .145), (0, .145)], .92, (0, 0, 0), (90, 0, -90), bisel=.012)
        E.caja("muebles", "negro", (.80, .035, .02), (0, -.178, -.128), (35, 0, 0)); [E.caja("muebles", "plastico_blanco", (.78, .055, .004), (0, -.185 + k*.022, -.120 - k*.012), (52, 0, 0)) for k in range(2)]; E.caja("muebles", "luz_verde", (.012, .003, .006), (.36, -.2155, .0)); E.rotulo("muebles", lambda: R.letrero("NO SIRVE", 80, 40, "f3efe0", "22365e", "mano"), "nosirve", .16, .08, (-.25, -.2165, .0), (90, 4, 0))


def reloj_pared(E, x, y, z, rot=0, h=10, m=9, r=.16):
    with E.en(x, y, z, rot): E.torno("muebles", "metal_negro", [(r*.93, .034), (r, .034), (r*1.06, .025), (r*1.06, 0)][::-1], (0, 0, 0), (90, 0, 0)); E.rotulo("muebles", lambda: circulo(R.reloj(h, m)), f"reloj{h}{m}", r*1.38, r*1.38, (0, -.030, 0)); E.torno("muebles", "plastico_blanco", [(0, .029), (r*.95, .029)], (0, 0, 0), (90, 0, 0))


def circulo(im): return im.crop((im.width*.02, im.height*.02, im.width*.98, im.height*.98))


# ================================================================ máquinas
def bote_basura(E, x, y, rot=0, tirado=False, mat="metal_gris"):
    def f(e):
        e.torno("muebles", mat, [(0, .008), (.145, .008), (.155, .02), (.175, .54), (.185, .555), (.175, .565), (.163, .555), (.150, .06), (0, .06)], suave=60); [e.torno("muebles", mat, [(.158 + k*.0075, .15 + k*.18), (.165 + k*.0075, .16 + k*.18), (.160 + k*.0075, .17 + k*.18)]) for k in range(2)]
        for k in range(4): e.esfera("muebles", "papel", .055, (.06*math.cos(k*2), .06*math.sin(k*2), .46 + .03*k), (1, 1, .75), rot=(k*40, 20, 0))
    with E.en(x, y, .175 if tirado else 0, rot):
        with E.en(rx=90 if tirado else 0): E.pieza("bote" + mat, f)


def maquina_cafe(E, x, y, rot=0):
    def f(e):
        g = "maquinas"; e.caja(g, "metal_negro", (.78, .68, 1.80), (0, 0, .93), bisel=.015, sin="-y"); e.caja(g, "plastico_gris", (.78, .03, 1.80), (0, -.345, .93), bisel=.012); [e.cilindro(g, "goma", .03, .03, (a*.32, b*.28, .015)) for a in (-1, 1) for b in (-1, 1)]
        e.rotulo(g, lambda: R.cartel("CAFÉ", "AMERICANO · MOKA", "3b2417", "f2d9a8", 5, 200, 250), "cafe", .50, .625, (-.09, -.362, 1.42)); e.caja(g, "metal_negro", (.17, .02, .62), (.27, -.362, 1.42), bisel=.004)
        for k in range(6): e.bloque_redondo(g, "plastico_blanco", (.10, .02, .05), (.27, -.376, 1.64 - k*.075), .009)
        e.caja(g, "pantallas" if False else "azul_luz", (.10, .004, .03), (.27, -.374, 1.165)); e.caja(g, "negro", (.30, .012, .34), (-.09, -.364, .78)); e.caja(g, "acero", (.34, .06, .02), (-.09, -.385, .60)); [e.caja(g, "acero", (.02, .05, .36), (-.09 + s*.16, -.375, .78)) for s in (-1, 1)]; e.cilindro(g, "acero", .014, .06, (-.09, -.385, .93))
        e.torno(g, "papel", [(0, .615), (.026, .615), (.036, .70), (.033, .70), (.024, .625)], (-.09, -.395, 0)); e.caja(g, "acero", (.10, .012, .05), (.27, -.362, .98)); e.caja(g, "negro", (.12, .02, .10), (.27, -.362, .40))
    with E.en(x, y, 0, rot): E.pieza("maquina_cafe", f)


def expendedora(E, x, y, rot=0, rota=False):
    def f(e):
        g = "maquinas"; e.caja(g, "metal_rojo", (1.0, .80, 1.86), (0, .02, .97), bisel=.018, sin="-y"); e.caja(g, "metal_negro", (.96, .72, .06), (0, .02, .03))
        for (w, h, px, pz) in ((.08, 1.86, -.46, .97), (.26, 1.86, .37, .97), (.66, .10, -.09, 1.85), (.66, .42, -.09, .25)): e.caja(g, "metal_rojo", (w, .05, h), (px, -.40, pz), bisel=.008)
        e.caja(g, "negro", (.66, .02, 1.35), (-.09, -.02, 1.13)); r = random.Random(3)
        for k in range(5):
            z = .52 + k*.255; e.caja(g, "acero", (.66, .36, .012), (-.09, -.20, z))
            for j in range(6):
                if r.random() < .14: continue
                m = ("plastico_amarillo", "plastico_azul", "plastico_verde", "plastico_naranja", "plastico_rojo", "plastico_blanco")[(k*2 + j) % 6]; px = -.365 + j*.11
                if k < 2: e.torno(g, m, [(0, 0), (.028, 0), (.031, .01), (.031, .105), (.024, .118), (0, .118)], (px, -.30, z + .008))
                else: e.bloque_redondo(g, m, (.085, .045, .14), (px, -.30, z + .085), .018, (4, 0, 0), seg=2)
        e.caja(g, "vidrio", (.66, .008, 1.33), (-.09, -.415, 1.13)); e.caja(g, "luz", (.60, .02, .02), (-.09, -.36, 1.785)); e.rotulo(g, lambda: R.letrero("REFRESCOS Y BOTANAS", 260, 40, "f3e9d2", "a3231c", "negra"), "botanas", .62, .085, (-.09, -.4262, 1.85))
        e.caja(g, "negro", (.18, .01, .24), (.37, -.426, 1.36)); [e.caja(g, "plastico_gris", (.038, .01, .038), (.32 + (k % 3)*.05, -.431, 1.44 - (k//3)*.05), bisel=.004) for k in range(12)]; e.caja(g, "acero", (.12, .015, .05), (.37, -.427, 1.13)); e.caja(g, "negro", (.12, .02, .09), (.37, -.424, .55)); e.caja(g, "negro", (.56, .02, .20), (-.09, -.418, .27), bisel=.006); e.caja(g, "metal_gris", (.52, .012, .17), (-.09, -.427, .275), (8, 0, 0))
    with E.en(x, y, 0, rot): E.pieza("expendedora", f)


def computadora(E, x, y, z, rot=0, pantalla="escritorio", grupo="objetos", torre=False):
    with E.en(x, y, z, rot):
        E.caja(grupo, "negro", (.50, .028, .30), (0, .02, .30), (-4, 0, 0), bisel=.008); E.rotulo(grupo, lambda: R.monitor(pantalla), "monitor_" + pantalla, .47, .265, (0, .0045, .3015), (86, 0, 0), mat="pantallas"); E.caja(grupo, "negro", (.05, .02, .16), (0, .05, .11)); E.bloque_redondo(grupo, "negro", (.22, .16, .014), (0, .05, .007), .006)
        E.caja(grupo, "negro", (.42, .13, .018), (0, -.18, .010), (3, 0, 0), bisel=.005)
        if not E.movil: [E.caja(grupo, "plastico_gris", (.38, .016, .006), (0, -.225 + k*.022, .0205 + k*.0011), (3, 0, 0), bisel=0) for k in range(5)]
        E.bloque_redondo(grupo, "negro", (.055, .09, .03), (.29, -.18, .014), .013)


def telefono(E, x, y, z, rot=0, descolgado=True, grupo="objetos"):
    with E.en(x, y, z, rot):
        E.extrusion(grupo, "negro", [(-.10, 0), (.10, 0), (.10, .055), (-.10, .025)], .19, (0, 0, 0), (90, 0, 90), bisel=.006); [E.caja(grupo, "plastico_gris", (.018, .014, .006), (-.03 + (k % 3)*.028, -.05 + (k//3)*.024, .036 + (k//3)*.0036), (9, 0, 0), bisel=0) for k in range(12)]
        a = [(0, 0, 0), (.02, 0, .015), (.18, 0, .015), (.20, 0, 0)]
        with E.en(.18 if descolgado else -.07, -.17 if descolgado else -.02, .02 if descolgado else .06, 28 if descolgado else 90): E.tubo(grupo, "negro", [(0, 0, 0), (.03, 0, .018), (.17, 0, .018), (.20, 0, 0)], .015, dobla=.02); [E.cilindro(grupo, "negro", .028, .03, (q, 0, -.004)) for q in (.005, .195)]
        if descolgado: E.tubo(grupo, "negro", [(-.09, .02, .03)] + [(-.09 + .02*k, -.05 - .12*math.sin(k*.35) + .012*(-1)**k, .008) for k in range(1, 14)], .004, lados=4)


def taza(E, x, y, z, mat="ceramica", te=False, grupo="objetos"):
    with E.en(x, y, z): E.torno(grupo, mat, [(0, 0), (.030, 0), (.038, .008), (.040, .085), (.036, .085), (.034, .012), (0, .012)]); E.tubo(grupo, mat, [(.037, 0, .070), (.068, 0, .066), (.066, 0, .025), (.036, 0, .020)], .006, dobla=.02); E.torno(grupo, "corteza", [(0, .066), (.0355, .066)]); te and (E.tubo(grupo, "papel", [(.0, -.036, .07), (0, -.040, .088), (0, -.044, .05)], .0012, lados=4), E.caja(grupo, "plastico_rojo", (.022, .002, .024), (0, -.045, .038)))


def mochila(E, x, y, z=0, rot=0, mat="tela_azul", tirada=False, grupo="mochilas"):
    def f(e):
        g = grupo; e.bloque_redondo(g, mat, (.31, .17, .44), (0, 0, .22), .075, seg=3); e.bloque_redondo(g, mat, (.25, .07, .22), (0, -.10, .15), .032, seg=2); e.tubo(g, "negro", [(-.13, -.05, .33), (-.09, -.082, .40), (.09, -.082, .40), (.13, -.05, .33)], .005, dobla=.05); e.tubo(g, "negro", [(-.10, -.137, .24), (.10, -.137, .24)], .004)
        [e.tubo(g, "negro", [(s*.08, .07, .42), (s*.10, .13, .34), (s*.10, .115, .12), (s*.12, .07, .06)], .013, dobla=.06, lados=5) for s in (-1, 1)]; e.tubo(g, "negro", [(-.04, .04, .43), (-.03, .04, .475), (.03, .04, .475), (.04, .04, .43)], .008, dobla=.02)
    with E.en(x, y, z + (.09 if tirada else 0), rot):
        with E.en(rx=82 if tirada else 0): f(E)


def banca(E, x, y, rot=0, largo=1.8, mat="madera"):
    def f(e):
        for k in range(4): e.caja("bancas", mat, (largo, .095, .034), (0, -.20 + k*.112, .445), bisel=.008)
        for k in range(3): e.caja("bancas", mat, (largo, .030, .095), (0, .215 + k*.028, .56 + k*.115), (-13, 0, 0), bisel=.008)
        for s in (-1, 1):
            px = s*(largo/2 - .22); e.tubo("bancas", "metal_negro", [(px, -.25, .01), (px, -.21, .415), (px, .16, .415), (px, .21, .01)], .022, dobla=.06, lados=6); e.tubo("bancas", "metal_negro", [(px, .15, .41), (px, .225, .50), (px, .31, .86)], .018, dobla=.04, lados=6); e.tubo("bancas", "metal_negro", [(px, -.22, .42), (px, -.22, .64), (px, .235, .64)], .016, dobla=.08, lados=6); [e.cilindro("bancas", "metal_negro", .045, .012, (px, q, .006)) for q in (-.25, .21)]
    with E.en(x, y, 0, rot): E.pieza(f"banca{largo}", f)


# ================================================================ exterior
def camara(E, x, y, z, rot=0):
    with E.en(x, y, z, rot): E.cilindro("camaras", "metal_blanco", .045, .02, (0, -.01, 0), (90, 0, 0)); E.tubo("camaras", "metal_blanco", [(0, -.01, 0), (0, -.10, 0), (0, -.13, -.05)], .016, dobla=.03); E.bloque_redondo("camaras", "plastico_blanco", (.085, .22, .085), (0, -.17, -.075), .022, (14, 0, 0)); E.caja("camaras", "plastico_blanco", (.10, .26, .008), (0, -.18, -.025), (14, 0, 0)); E.cilindro("camaras", "negro", .034, .02, (0, -.283, -.104), (104, 0, 0)); E.cilindro("camaras", "rojo_luz", .005, .004, (.022, -.290, -.125), (104, 0, 0))


def poste_luz(E, x, y, alto=7.0, camara_=False, doblado=False, rot=0, camara=None):
    def f(e):
        e.torno("postes", "metal_negro", [(.0, 0), (.19, 0), (.19, .03), (.10, .05), (.085, .45), (.055, .50), (.040, alto - .4), (.030, alto)], suave=60); [e.cilindro("postes", "acero", .016, .05, (.145*math.cos(a), .145*math.sin(a), .045)) for a in (.8, 2.37, 3.94, 5.5)]
        e.tubo("postes", "metal_negro", [(0, 0, alto - .15), (0, 0, alto + .15), (1.25, 0, alto + .22)], .030, dobla=.35); e.extrusion("postes", "metal_gris", [(-.36, -.03), (.30, -.05), (.36, 0), (.22, .055), (-.30, .055), (-.38, .02)], .26, (1.45, 0, alto + .22), (90, 0, 0), bisel=.02); e.plano("postes", "luz_apagada", .5, .19, (1.42, 0, alto + .178), (180, 4, 0)); e.caja("postes", "metal_negro", (.10, .012, .24), (0, -.075, .75))
    with E.en(x, y, 0, rot): E.pieza(f"poste{alto}", f)
    if camara_ or camara:
        with E.en(x, y, 0, rot):
            if doblado: E.cilindro("camaras", "metal_blanco", .045, .02, (0, -.05, alto*.62), (90, 0, 0)); E.tubo("camaras", "metal_blanco", [(0, -.05, alto*.62), (.03, -.15, alto*.62 - .01), (.12, -.20, alto*.62 - .16), (.10, -.25, alto*.62 - .24)], .014, dobla=.04); [E.tubo("camaras", "negro", [(.11, -.24, alto*.62 - .23), (.13 + k*.02, -.26, alto*.62 - .34), (.10 + k*.03, -.27, alto*.62 - .42)], .003, lados=4, dobla=.04) for k in range(3)]
            else: globals()["camara"](E, 0, -.045, alto*.62)


def _arbol(E, sem, alto):
    r = random.Random(sem); g = "arboles"; h0 = alto*.38
    E.torno(g, "corteza", [(.26, -.05), (.17, .12), (.13, .5), (.115, h0)], lados=9, suave=80); puntas = []
    for k in range(5):
        a = k*1.257 + r.uniform(-.3, .3); L = alto*r.uniform(.20, .28); p1 = (math.cos(a)*L*.5, math.sin(a)*L*.5, h0 + L*.75); p2 = (math.cos(a)*L*1.05, math.sin(a)*L*1.05, h0 + L*1.35); E.tubo(g, "corteza", [(0, 0, h0 - .15), p1, p2], .055, lados=5, dobla=.4, tapas=False); puntas += [p2, tuple(np.add(p1, (0, 0, L*.45)))]
    puntas += [(0, 0, h0 + alto*.40), (.25, .1, h0 + alto*.29), (-.35, -.25, h0 + alto*.27)]; V, Nn, UV, F, C, k0 = [], [], [], [], [], 0; c0 = np.array((0, 0, h0 + alto*.24)); n = 7 if E.movil or not E.fino else 16
    for p in puntas:
        for j in range(n):
            o = np.array([r.gauss(0, 1) for _ in range(3)]); lej = np.linalg.norm(o); o = o*min(1, 1.55/lej); c = np.array(p) + o*alto*np.array((.082, .082, .060)); t = alto*r.uniform(.078, .108)*(1.12 - .22*min(lej, 1.55)); a = r.uniform(0, 6.3); b = r.uniform(-1.1, 1.1); u = np.array((math.cos(a), math.sin(a), 0)); w = np.array((-math.sin(a)*math.sin(b), math.cos(a)*math.sin(b), math.cos(b))); q = r.randrange(4); u0, v0 = (q % 2)*.5, (q//2)*.5
            d = (c - c0); d = d/max(np.linalg.norm(d), .01); luz = r.uniform(.30, .40) + .60*min(1, max(0, .25 + d[2]*.50 + np.linalg.norm(c - c0)/(alto*.5)*.45))
            for su, sv in ((-1, -1), (1, -1), (1, 1), (-1, 1)): V.append(c + u*t*su + w*t*sv); m = d*.7 + np.array((0, 0, 1.0)) + (u*su + w*sv)*.2; Nn.append(m); UV.append((u0 + .02 + .46*(su + 1)/2, v0 + .02 + .46*(sv + 1)/2)); C.append([luz]*3)
            F += [(k0, k0 + 1, k0 + 2), (k0, k0 + 2, k0 + 3), (k0, k0 + 2, k0 + 1), (k0, k0 + 3, k0 + 2)]; k0 += 4       # las dos caras con la misma normal: si no, media copa sale negra
    import base; E.M.setdefault(("follaje", "follaje"), base.Malla()); viejo = np.array(Nn, float)
    T_ = E.T; W = np.array(V) @ T_[:3, :3].T + T_[:3, 3]; E.M[("follaje", "follaje")].mas(W, base.norm(viejo @ np.linalg.inv(T_[:3, :3])), np.array(UV), np.array(C), np.array(F))


def arbol(E, x, y, alto=5.0, sem=0, z=0):
    k = sem % 3; s = alto/6.0
    with E.en(x, y, z, (sem*77) % 360): E.pieza(f"arbol{k}", lambda e: _arbol(e, k + 1, 6.0*(1 + .12*(k - 1))), .88 + .12*((sem*37 % 10)/10))


def arbusto(E, x, y, z=0, r=.45, sem=0):
    def f(e):
        q = random.Random(sem % 2 + 9); import base; V, Nn, UV, F, C, k0 = [], [], [], [], [], 0
        for j in range(12 if e.movil else 20):
            a, b = q.uniform(0, 6.3), q.uniform(.05, 1.2); d = np.array((math.cos(a)*math.cos(b), math.sin(a)*math.cos(b), math.sin(b)*.9)); c = d*.30 + np.array((0, 0, .06)); t = .24; g = q.uniform(0, 6.3); u = np.array((math.cos(g), math.sin(g), 0)); w = np.array((-math.sin(g)*.4, math.cos(g)*.4, .9)); i = q.randrange(4)
            for su, sv in ((-1, -1), (1, -1), (1, 1), (-1, 1)): V.append(c + u*t*su + w*t*sv); Nn.append(d + np.array((0, 0, .8))); UV.append(((i % 2)*.5 + .02 + .46*(su + 1)/2, (i//2)*.5 + .02 + .46*(sv + 1)/2)); C.append([.42 + .55*d[2]]*3)
            F += [(k0, k0 + 1, k0 + 2), (k0, k0 + 2, k0 + 3), (k0, k0 + 2, k0 + 1), (k0, k0 + 3, k0 + 2)]; k0 += 4       # las dos caras con la misma normal: si no, media copa sale negra
        e.M.setdefault(("follaje", "follaje"), base.Malla()).mas(np.array(V), base.norm(np.array(Nn)), np.array(UV), np.array(C), np.array(F))
    with E.en(x, y, z, sem*50): E.pieza(f"arbusto{sem % 2}", f)


PERFIL_AUTO = [(-2.16, .36), (-2.18, .62), (-2.10, .86), (-1.98, .94), (-1.42, .985), (-.98, 1.34), (-.72, 1.435), (.16, 1.44), (.46, 1.36), (1.02, .985), (1.72, .90), (2.06, .78), (2.17, .60), (2.15, .34)]


def _auto(E, color, abierto, viejo=False):
    """Sedán de 4.4 m: carrocería curva con salpicaderas, cristales oscuros, faros, espejos y rines."""
    g = "autos"; an = .86; pf = PERFIL_AUTO; ys = [-1, -.93, -.74, 0, .74, .93, 1] if not (E.movil or not E.fino) else [-1, -.82, 0, .82, 1]
    def mz(x): xs = [p[0] for p in pf]; return np.interp(x, xs, [p[1] for p in pf])
    cab = lambda z: max(0, min(1, (z - .93)/.50))
    def punto(u, w):                      # u: a lo largo del perfil (abajo atrás -> techo -> abajo adelante); w: a lo ancho
        x, z = u; an2 = an*(1 - .20*cab(z)**1.1)*(1 - .055*max(0, abs(x) - 1.6)/.6); k = abs(w); cae = (.055 if z > .9 else .03)*max(0, k - .72)/.28*(1 if k < .999 else 1.6); return (x*(1 - .012*k), w*an2, z - cae)
    P = np.array([[punto(u, w) for w in ys] for u in pf]); nu, nv = P.shape[:2]
    from base import norm, cuadros
    N2 = norm(np.cross(np.gradient(P, axis=0), np.gradient(P, axis=1))); ref = P - np.array((0, 0, .5)); s = np.sign((N2*ref).sum(-1, keepdims=True)); N2 = N2*np.where(s == 0, 1, s); I = np.arange(nu*nv).reshape(nu, nv)
    vid = {4: 1, 8: 1}; Fc, Fv = [], []
    for a in range(nu - 1):
        for b in range(nv - 1):
            q = [(I[a, b], I[a + 1, b], I[a + 1, b + 1]), (I[a, b], I[a + 1, b + 1], I[a, b + 1])]; centro = (0 < b < nv - 2); (Fv if a in vid and centro else Fc).extend(q)
            if a == 9 - 1 + 0: pass
    E._pon(g, color, P.reshape(-1, 3), N2.reshape(-1, 3), Fc); E._pon(g, "vidrio_auto", P.reshape(-1, 3) + N2.reshape(-1, 3)*.001, N2.reshape(-1, 3), Fv)
    # costados: paneles entre el perfil y el piso con arcos de rueda
    for s in (-1, 1):
        arr = [(p[0]*.988, p[1] - .075) for p in pf[1:-1] if p[1] < .99 or True]; cint = [(-1.98, .87), (-1.42, .915), (1.02, .915), (1.72, .84), (2.06, .72), (2.15, .56), (2.13, .32)]; ab = [(2.13, .32)]
        for cx in (1.36, -1.36):
            ab += [(cx + .37*math.cos(t), .30 + .37*math.sin(t)) for t in np.linspace(.05, math.pi - .05, 7 if E.movil or not E.fino else 9)] + ([(-.98 + .02, .24)] if cx > 0 else [])
        ab = [(2.13, .32), (1.76, .24)] + [(1.36 + .37*math.cos(t), .30 + .37*math.sin(t)) for t in np.linspace(.0, math.pi, 8)] + [(.98, .22), (-.98, .22)] + [(-1.36 + .37*math.cos(t), .30 + .37*math.sin(t)) for t in np.linspace(0, math.pi, 8)] + [(-1.76, .26), (-2.14, .34), (-2.16, .60), (-2.08, .80)]
        E.extrusion(g, color, ab + cint, .05, (0, s*(an - .024), 0), (90, 0, 0), bisel=.014)
        # ventanas laterales y postes
        for poly in ([(-.93, .955), (-.70, 1.335), (-.10, 1.36), (-.10, .955)], [(-.03, .955), (-.03, 1.36), (.18, 1.36), (.42, 1.29), (.88, .955)]):
            zs = [p[1] for p in poly]; V = [(x, s*(an*(1 - .20*cab(z)**1.1) + .004 - (.05*(z - .955)*0)), z) for x, z in poly]; n = np.cross(np.subtract(V[1], V[0]), np.subtract(V[2], V[0])); n = n*np.sign(n[1]*s); E._pon(g, "vidrio_auto", np.array(V), np.tile(n, (len(V), 1)), [(0, i, i + 1) for i in range(1, len(V) - 1)])
        lat = [(-1.42, .90), (-.98, 1.29), (-.72, 1.385), (.16, 1.39), (.46, 1.31), (1.02, .90)]; V = [(x, s*(an*(1 - .20*cab(z)**1.1) - .001), z) for x, z in lat]; n = np.cross(np.subtract(V[1], V[0]), np.subtract(V[3], V[0])); n = n*np.sign(n[1]*s); E._pon(g, color, np.array(V), np.tile(n, (6, 1)), [(0, i, i + 1) for i in range(1, 5)])
        E.caja(g, "negro", (.012, .006, .55), (-.065, s*(an + .002), .66)); E.caja(g, "negro", (.012, .006, .52), (.98, s*(an + .002), .62)); E.caja(g, "negro", (2.0, .012, .035), (0, s*(an + .004), .48), bisel=.004)
        for q in (.10, -.86): E.caja(g, "negro", (.16, .02, .025), (q, s*(an + .008), .80), bisel=.006)
        E.bloque_redondo(g, color, (.13, .15, .10), (.80, s*(an + .055), .985), .035, seg=2); E.caja(g, "espejo", (.004, .11, .07), (.733, s*(an + .055), .985)); E.bloque_redondo(g, "vidrio", (.10, .34, .13), (2.095, s*.63, .665), .03, (0, 0, -s*8), seg=2); E.bloque_redondo(g, "luz_apagada", (.05, .26, .09), (2.09, s*.63, .665), .02, seg=2); E.bloque_redondo(g, "plastico_rojo", (.06, .30, .13), (-2.145, s*.64, .715), .025, seg=2)
        for cx in (-1.36, 1.36):
            with E.en(cx, s*(an - .115), .315, 0 if s > 0 else 180): E.pieza("llanta", _llanta)
    E.caja(g, "negro", (4.0, 1.52, .12), (0, 0, .26), sin="+z"); E.bloque_redondo(g, "negro", (.16, 1.66, .20), (2.13, 0, .42), .05, seg=2); E.bloque_redondo(g, color, (.10, 1.68, .10), (2.155, 0, .54), .04, seg=2); E.bloque_redondo(g, color, (.14, 1.68, .26), (-2.14, 0, .47), .06, seg=2); E.caja(g, "negro", (.02, .78, .09), (2.165, 0, .665), bisel=.004); [E.caja(g, "cromo", (.012, .76, .008), (2.178, 0, .64 + k*.025)) for k in range(3)]
    for s, t in ((1, "UNAS-04-21"), (-1, "UNAS-04-21")): E.rotulo(g, lambda: R.letrero("ZMB·417·B", 120, 44, "eceae2", "1d2c4d", "negra", marco="1d2c4d"), "placa_auto", .30, .11, (s*2.215 if s > 0 else -2.214, 0, .42 if s > 0 else .56), (90, 0, 90*s))
    if abierto:
        for s, x in ((1, .92), (-1, .92), (1, -.07)) if abierto > 1 else ((1, .92),):
            with E.en(x, s*(an + .01), 0, s*62):
                with E.en(-.98 if True else 0, 0, 0): E.extrusion(g, color, [(.0, .27), (.96, .27), (.97, .90), (.02, .90)], .05, (0, 0, 0), (90, 0, 0), bisel=.012); E.extrusion(g, "negro", [(.06, .33), (.90, .33), (.90, .84), (.06, .84)], .012, (0, -s*.031, 0), (90, 0, 0), bisel=.003); E.extrusion(g, "vidrio_auto", [(.05, .90), (.94, .90), (.62, 1.31), (.05, 1.33)], .010, (0, 0, 0), (90, 0, 0), bisel=0)


def _llanta(E):
    g = "autos"
    if E.movil or not E.fino:
        E.torno(g, "goma", [(.20, -.10), (.305, -.09), (.315, 0), (.305, .09), (.20, .095)], (0, 0, 0), (-90, 0, 0), suave=60, lados=12); E.torno(g, "aluminio", [(0, .062), (.17, .060), (.205, .092)][::-1], (0, 0, 0), (-90, 0, 0), suave=60, lados=12)
        for k in range(5): a = k*1.2566; E.caja(g, "negro", (.065, .006, .035), (.115*math.cos(a), .0655, .115*math.sin(a)), (0, -math.degrees(a), 0), bisel=0, sin="-y -x +x -z +z")
        return
    E.torno(g, "goma", [(.20, -.095), (.27, -.105), (.305, -.09), (.315, -.05), (.315, .05), (.305, .09), (.27, .105), (.20, .095)], (0, 0, 0), (-90, 0, 0), suave=60)
    E.torno(g, "aluminio", [(0, .062), (.05, .070), (.06, .055), (.17, .060), (.205, .092), (.212, .080)][::-1], (0, 0, 0), (-90, 0, 0), suave=60); E.torno(g, "negro", [(0, -.03), (.205, -.03)][::-1], (0, 0, 0), (-90, 0, 0))
    for k in range(5): a = k*1.2566; E.caja(g, "negro", (.065, .006, .035), (.115*math.cos(a), .0655, .115*math.sin(a)), (0, -math.degrees(a), 0), bisel=0)


def auto(E, x, y, rot=0, color="metal_rojo", puertas_abiertas=False, subido=0.0, inclinado=0.0, bloques=False):
    color = {"plastico_rojo": "metal_rojo", "plastico_gris": "metal_gris", "plastico_blanco": "metal_blanco", "negro": "metal_negro", "plastico_azul": "metal_azul", "plastico_verde": "metal_verde", "plastico_beige": "metal_blanco"}.get(color, color); ab = 2 if puertas_abiertas else 0
    with E.en(x, y, subido, rot, ry=inclinado): _llantas_auto(E, color, ab)


def _llantas_auto(E, color, ab):
    """la carrocería se guarda una sola vez, sin color, y cada copia la pinta; lo demás (llantas, vidrios, faros) va aparte"""
    import base, texturas
    def parte(cuerpo):
        def f(e):
            _auto(e, "pintura_auto", ab)
            for k in [k for k in e.M if (k[1] == "pintura_auto") != cuerpo]: del e.M[k]
        return f
    if E.raiz is not E: return _auto(E, color, ab)
    E.pieza(f"auto_cuerpo_{ab}", parte(True), tuple(float(x) for x in texturas.a_lineal(base.MATS[color].color)), marca=color); E.pieza(f"auto_resto_{ab}", parte(False))


# ================================================================ basura, manchas
def hoja_suelta(E, x, y, rot=0, z=.003, arrugada=None):
    i = E.r.randrange(7)
    if E.r.random() < (.22 if arrugada is None else arrugada): E.esfera("basura", "papel", .035, (x, y, z + .03), (1, 1.2, .85), rot=(rot, 30, 0)); return
    E.rotulo("basura", lambda: R.hoja(i), f"hoja{i}", .215, .28, (x, y, z + E.r.random()*.003), (0, 0, rot))


def mancha(E, x, y, tam=(.6, .4), rot=0, mat="sangre", z=.0055, tipo=None, sem=None, pared=False):
    """calca con transparencia: sangre (charco, arrastre, salpicadura, mano) o mugre."""
    i = (E.r.randrange(3) if sem is None else sem)
    if mat == "sangre": t = tipo or "charco"; E.rotulo("manchas", lambda: R.sangre(i, t, 300 if t == "arrastre" else 200, 120 if t == "arrastre" else 200), f"sangre_{t}{i}", tam[0]*1.5, tam[1]*1.5, (x, y, z), (90, rot, 0) if pared else (0, 0, rot), mat="sangre")
    else: t = tipo or "mancha"; col = {"aceite": (14, 13, 12), "polvo": (232, 232, 228), "oxido": (112, 62, 30)}.get(mat, (58, 50, 40)); E.rotulo("manchas", lambda: R.mugre(i, t, 200, 200, col, {"aceite": .88, "polvo": .85}.get(mat, .5)), f"{mat}_{t}{i}", tam[0]*1.3, tam[1]*1.3, (x, y, z - .0005), (90, rot, 0) if pared else (0, 0, rot), mat="sangre" if mat == "aceite" else "calcas")


def chorreo(E, x, z, ancho, alto, y=-.004, sem=0, fuerza=.42):
    """escurrimiento de mugre en una pared local (cuelga desde z)"""
    E.rotulo("manchas", lambda: R.mugre(sem, "chorreo", 256, 200, (52, 46, 38), fuerza), f"chorreo{sem}{fuerza}", ancho, alto, (x, y, z - alto/2), mat="calcas")


def grieta(E, x, y, z, tam=1.0, rot=(0, 0, 0), sem=0): E.rotulo("manchas", lambda: R.grieta(sem, 200, 200), f"grieta{sem}", tam, tam, (x, y, z), rot, mat="calcas")
