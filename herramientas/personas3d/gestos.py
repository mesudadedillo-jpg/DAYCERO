"""Gestos: lo que hace cada quien además de caminar y pelear (C = cuerpo de movimientos.py, t = avance 0..1)."""
import math
import numpy as np

def g_auricular(C, t):        # Josh se toca el auricular cuando BARK le habla
    v = min(1, max(0, (t - 0.12)/0.76))
    u = max(0, math.sin(math.pi*v))
    C.guardar_arma(0.08 < v < 0.92)          # antes de llevar la mano a la oreja guarda el arma en la funda
    C.brazo("R", adelante=55*u, abrir=55*u, codo=135*u, giro=-30*u)
    C.cabeza(lado=-12*u, adelante=-4*u)

def g_cruzar(C, t):           # Mateo cruza los brazos
    C.soltar("L"); C.soltar("R")
    C.brazo("L", adelante=18, abrir=-6, codo=95, torcer=75)
    C.brazo("R", adelante=22, abrir=-6, codo=92, torcer=80)
    C.columna(adelante=-3)

def g_reloj(C, t):            # Sofía mira su reloj
    u = max(0, math.sin(math.pi*min(1, max(0, (t - 0.2)/0.6))))
    C.brazo("L", adelante=50*u, abrir=-15*u, codo=110*u, giro=40*u)
    C.cabeza(adelante=22*u, giro=12*u)

def g_telefono(C, t):         # Camila con el teléfono en la oreja
    C.brazo("L", adelante=35, abrir=45, codo=140, giro=-20)
    C.cabeza(lado=10)

def g_puerta(C, t):           # la doctora golpea la puerta del cuarto frío con las palmas
    for lado, f in (("L", 0.0), ("R", 0.5)):
        u = 0.5 + 0.5*math.cos(2*math.pi*(4*t + f))
        C.brazo(lado, adelante=95 + 15*u, abrir=10, codo=20 + 25*u)
    C.columna(adelante=14)

def g_contar(C, t):           # el Alfa cuenta con los dedos de la derecha
    C.brazo("R", adelante=40, abrir=20, codo=95, giro=-10)
    C.cabeza(giro=-15, adelante=10)
    C.dedos = min(5, int(t*6))

def g_munecas_amarradas(C, t):  # Iván con las muñecas amarradas
    C.soltar("L"); C.soltar("R")
    C.brazo("L", adelante=38, abrir=-22, codo=62); C.brazo("R", adelante=38, abrir=-22, codo=62)

def g_buscar_mano(C, t):      # Extra «Entre»: se mira la mano izquierda a la altura del pecho, como si buscara algo escrito en ella
    u = max(0, math.sin(math.pi*min(1, max(0, (t - 0.12)/0.76))))
    gira = math.sin(t*2*math.pi*2)*10*u
    C.brazo("L", adelante=28*u, abrir=-16*u, codo=92*u, giro=20*u, torcer=(45 + gira)*u, muneca=-12*u)
    C.cabeza(adelante=30*u, giro=12*u, lado=4*u)
    C.columna(adelante=5*u)

def g_acechar(C, t):          # el Alfa quieto: respira hondo y recorre el lugar con la mirada, sin prisa
    C.cabeza(giro=28*math.sin(2*math.pi*t), adelante=6 + 4*math.sin(4*math.pi*t))
    C.columna(adelante=3, giro=8*math.sin(2*math.pi*t))
    C.brazo("R", adelante=6, abrir=4, codo=22 + 6*math.sin(4*math.pi*t))

def g_levantar_mano(C, t):    # Extra «Entre»: levanta la mano despacio, la sostiene arriba y la baja
    u = max(0, math.sin(math.pi*min(1, max(0, (t - 0.1)/0.8))))
    u = u*u*(3 - 2*u)
    C.brazo("L", adelante=150*u, abrir=12*u, codo=12*u, giro=10*u, muneca=-10*u)
    C.cabeza(adelante=-14*u, giro=6*u)
    C.columna(adelante=-4*u)

# Elena anota en la lista: la sostiene frente a la panza (inclinada hacia su cara) y la punta de la pluma va sobre
# la hoja. Los ángulos salen de ik.py (ver herramientas): rejilla de la punta sobre la hoja en a (a lo largo del
# renglón), b (de un renglón a otro) y alto (pluma levantada); en medio se interpola.
LISTA_L = dict(adelante=7.2, abrir=0.0, giro=10.2, codo=83.8, muneca=3.9, mano_giro=5.5, torcer=26.9)
_PL_A, _PL_B = (-0.05, 0.0, 0.05), (-0.05, 0.0, 0.05)
_PL = {  # (a, b): ((adelante, giro, codo, muneca, torcer) apoyada, (...) levantada 1.5 cm)
    (-0.05, 0.05): ((22.1, -6.5, 89.6, -6.8, 27.6), (21.6, -6.3, 92.6, -6.8, 27.8)),
    (0.0, 0.05): ((17.8, -0.4, 94.7, -7.9, 24.8), (17.2, -0.2, 97.8, -7.9, 24.9)),
    (0.05, 0.05): ((14.5, 5.1, 98.4, -8.8, 21.3), (13.8, 5.3, 101.6, -8.7, 21.3)),
    (-0.05, 0.0): ((14.0, -5.1, 94.8, -8.1, 29.5), (13.2, -4.9, 97.9, -8.1, 29.7)),
    (0.0, 0.0): ((8.9, 1.0, 100.0, -9.5, 25.9), (8.1, 1.1, 103.2, -9.5, 26.0)),
    (0.05, 0.0): ((5.1, 6.4, 103.8, -10.5, 21.5), (4.2, 6.5, 107.1, -10.5, 21.5)),
    (-0.05, -0.05): ((5.8, -4.1, 98.5, -9.7, 31.0), (4.8, -4.0, 101.7, -9.7, 31.2)),
    (0.0, -0.05): ((0.0, 1.8, 103.9, -11.4, 26.3), (-1.1, 1.8, 107.1, -11.5, 26.3)),
    (0.05, -0.05): ((-4.2, 7.0, 107.8, -12.6, 20.9), (-5.5, 7.0, 111.1, -12.7, 20.8)),
}
def _pluma_en(a, b, alto):
    """Ángulos del brazo derecho con la punta de la pluma en (a, b) de la hoja, alto metros arriba de ella."""
    def idx(v, xs):
        v = min(max(v, xs[0]), xs[-1]); i = 0 if v <= xs[1] else 1
        return i, (v - xs[i])/(xs[i + 1] - xs[i])
    ia, fa = idx(a, _PL_A); ib, fb = idx(b, _PL_B)
    w = alto/0.015
    def g(aa, bb): return np.array(_PL[(aa, bb)][0])*(1 - w) + np.array(_PL[(aa, bb)][1])*w
    A0, A1, B0, B1 = _PL_A[ia], _PL_A[ia + 1], _PL_B[ib], _PL_B[ib + 1]
    v = (g(A0, B0)*(1 - fa)*(1 - fb) + g(A1, B0)*fa*(1 - fb) + g(A0, B1)*(1 - fa)*fb + g(A1, B1)*fa*fb)
    return dict(zip(("adelante", "giro", "codo", "muneca", "torcer"), v))

# guion de un ciclo: (t, a, b, alto). Escribe un nombre, salta al renglón de abajo y escribe otro, tacha uno con
# un trazo largo, pone una palomita y vuelve al principio (el ciclo cierra donde empieza).
_GUION = [(0.00, -0.045, 0.045, 0.012), (0.04, -0.045, 0.045, 0.0), (0.24, 0.045, 0.045, 0.0), (0.27, 0.045, 0.045, 0.014),
          (0.31, -0.045, 0.0, 0.014), (0.34, -0.045, 0.0, 0.0), (0.54, 0.04, 0.0, 0.0), (0.57, 0.04, 0.0, 0.016),
          (0.61, -0.04, -0.04, 0.016), (0.63, -0.04, -0.04, 0.0), (0.71, 0.045, -0.04, 0.0), (0.74, 0.045, -0.04, 0.018),
          (0.80, 0.02, 0.02, 0.012), (0.82, 0.02, 0.02, 0.0), (0.84, 0.03, 0.01, 0.0), (0.87, 0.05, 0.035, 0.0),
          (0.89, 0.05, 0.035, 0.015), (1.00, -0.045, 0.045, 0.012)]
_ESCRIBE = ((0.04, 0.24), (0.34, 0.54))         # tramos con letra (zigzag fino); lo demás son trazos limpios

def g_lista(C, t):            # Elena repasa la lista de asistencia: anota nombres y tacha
    C.escala.update({"PropArma": 0.0, "PropBoquilla": 0.0, "PropValvula": 0.0, "PropManguera": 0.0, "PropPluma": 1.0, "PropLista": 1.0, "PropPiso": 1.0})   # dejó el extintor en el piso
    C.soltar("L"); C.soltar("R")
    C.columna(adelante=6)
    u = t % 1.0
    for k in range(len(_GUION) - 1):
        if _GUION[k][0] <= u <= _GUION[k + 1][0]: break
    t0, a0, b0, h0 = _GUION[k]; t1, a1, b1, h1 = _GUION[k + 1]
    f = (u - t0)/max(t1 - t0, 1e-6); f = f*f*(3 - 2*f)
    a, b, h = a0 + (a1 - a0)*f, b0 + (b1 - b0)*f, h0 + (h1 - h0)*f
    if any(x0 < u < x1 for x0, x1 in _ESCRIBE):        # letra: la punta sube y baja en el renglón
        b += 0.004*math.sin(2*math.pi*34*u); h = max(h, 0.0015*(1 + math.sin(2*math.pi*17*u + 1.0)))
    C.brazo("L", **LISTA_L)
    C.brazo("R", abrir=0.0, mano_giro=0.0, **_pluma_en(a, b, h))
    C.cabeza(adelante=28 + 3*math.sin(2*math.pi*u), giro=3 - 5*a/0.05)        # la vista sigue a la pluma

def g_barreta(C, t):          # Mateo 3: el brazo izquierdo pegado al estómago (herida oculta)
    C.soltar("L")
    C.brazo("L", adelante=12, abrir=-8, codo=100, torcer=80)

def g_gritar(C, t):
    u = max(0, math.sin(math.pi*min(1, t/0.7)))
    C.columna(adelante=-18*u); C.cabeza(adelante=-35*u)
    C.brazo("L", adelante=-25*u, abrir=35*u, codo=30); C.brazo("R", adelante=-25*u, abrir=35*u, codo=30)

def g_nube(C, t):
    u = max(0, math.sin(math.pi*min(1, t/0.8)))
    C.columna(adelante=30*u, giro=6*math.sin(2*math.pi*8*t)*u)
    C.brazo("L", adelante=20, abrir=55*u, codo=40); C.brazo("R", adelante=20, abrir=55*u, codo=40)
    C.cabeza(adelante=-20*u)

def g_lengua(C, t):
    u = max(0, math.sin(math.pi*min(1, t/0.6)))
    C.columna(adelante=25*u); C.cabeza(adelante=-30*u)
    C.lengua = u

def g_escupir(C, t):
    a = math.sin(math.pi*min(1, t/0.4)) if t < 0.4 else 0
    b = math.sin(math.pi*min(1, max(0, (t - 0.35)/0.3)))
    C.columna(adelante=-20*a + 30*b); C.cabeza(adelante=-25*a + 20*b)

def g_senalar(C, t):
    u = max(0, math.sin(math.pi*min(1, t/0.8)))
    C.brazo("R", adelante=88*u, abrir=10*u, codo=5)
    C.cabeza(giro=-10*u)

def g_ordenar(C, t):
    u = math.sin(math.pi*t)
    C.brazo("R", adelante=60 + 30*u, abrir=50 - 60*u, codo=15)
    C.columna(giro=-20 + 35*u)

