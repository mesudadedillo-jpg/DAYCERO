"""El elenco de Día Cero: cada versión de cada personaje según el libro."""
import math
import numpy as np
from mathutils import Matrix, Vector
import props
import humano, ropa, armas, mutaciones as mut
import movimientos as mv

PIEL = {"clara": (0.88, 0.71, 0.6), "media": (0.76, 0.56, 0.42), "morena": (0.6, 0.42, 0.3), "oscura": (0.42, 0.29, 0.21),
        "gris_vampiro": (0.66, 0.66, 0.64), "infectada": (0.56, 0.58, 0.54), "infectada2": (0.5, 0.52, 0.49), "alfa": (0.24, 0.24, 0.25)}

def mats(piel, infectado=False, **ropa_):
    M = {"piel": ("piel", PIEL[piel], 0.5, {"infectado": infectado, "sucio": 0.25 if infectado else 0.0}),
         "suela": ("goma", (0.86, 0.85, 0.8), 0.85), "agujeta": ("tela", (0.92, 0.92, 0.9), 0.8),
         "metal": ("metal", (0.75, 0.75, 0.77), 0.3, {"metal": 1.0}), "liga": ("goma", (0.1, 0.1, 0.12), 0.6),
         "cordon": ("tela", (0.9, 0.9, 0.88), 0.8), "sombra": ("liso", (0.01, 0.01, 0.012), 0.95),
         "costura": ("liso", (0.025, 0.025, 0.03), 0.9),          # línea entre prendas
         "moreton": ("biomasa", (0.26, 0.1, 0.16), 0.45),         # piel amoratada alrededor de una mordida
         "vendas": ("vendas", (0.93, 0.91, 0.86), 0.9, {"sucio": 0.15 if infectado else 0.0}),
         "garra": ("biomasa", (0.07, 0.05, 0.05), 0.35), "cinturon": ("cuero", (0.1, 0.07, 0.05), 0.5),
         # equipo de protección negro
         "antibalas": ("tela", (0.035, 0.035, 0.04), 0.85, {"escala": 1.6}), "correa": ("tela", (0.015, 0.015, 0.018), 0.75),
         "velcro": ("tela", (0.09, 0.09, 0.1), 0.95), "protector": ("cuero", (0.03, 0.03, 0.034), 0.4),
         # armadura de placas negras de los protas
         "armadura": ("plastico", (0.026, 0.027, 0.03), 0.55), "rayon": ("plastico", (0.36, 0.36, 0.35), 0.7, {"sucio": 0.25}), "acolchado": ("tela", (0.055, 0.058, 0.064), 0.92, {"escala": 2.2}),
         "guante": ("cuero", (0.028, 0.028, 0.03), 0.55),
         # mutaciones
         "tumor": ("biomasa", (0.36, 0.12, 0.15), 0.3), "herida": ("biomasa", (0.32, 0.03, 0.05), 0.25),
         "hueso_exp": ("plastico", (0.86, 0.8, 0.66), 0.5), "pustula_gas": ("biomasa", (0.78, 0.66, 0.2), 0.25),
         "acido_piel": ("biomasa", (0.48, 0.86, 0.14), 0.2, {"emision": (0.4, 0.9, 0.1, 1.2)})}
    if "pelo" in ropa_:   # pelo rapado: sombra corta del color del pelo sobre la piel
        pc, sc = np.array(ropa_["pelo"][1]), np.array(PIEL[piel])
        M["rapado"] = ("tela", tuple(pc*0.8 + sc*0.2), 0.95, {"escala": 3.0})
    for k, v in ropa_.items():
        tipo, col = v[0], v[1]
        extra = dict(v[2]) if len(v) > 2 else {}
        if infectado and tipo not in ("pelo",): extra.setdefault("sucio", 0.75)
        M[k] = (tipo, col, {"pelo": 0.55, "cuero": 0.45, "goma": 0.8}.get(tipo, 0.85), extra)
    return M


# --------------------------------------------------------------------------- mutaciones de los infectados
def _m_comun(E, J):
    mut.herida(E, "torso", J["hombro_L"] + V3(-0.04, 0, -0.06), (0, 1, 0), tam=0.035)          # la mordida de Diego
    mut.brotes(E, "cuello", J["cuello"] + V3(0, 0, 0.04), (1, 0, 0), n=5, r=(0.008, 0.016), radio=0.03, seed=11)

def _m_guardia(E, J):    # fracturado: huesos que salen del antebrazo y la espinilla, brazo derecho hinchado
    mut.brotes(E, "brazo_R", (J["hombro_R"] + J["codo_R"])/2, (1, 0, 0), n=12, r=(0.014, 0.028), radio=0.05, seed=21)
    mut.espolones(E, "antebrazo_R", J["codo_R"], J["muneca_R"], (0, 1, 0), n=3, largo=(0.04, 0.07), r=0.012, seed=22)
    mut.espolones(E, "pierna_L", J["rod_L"], J["tob_L"], (0, 1, 0), n=1, largo=(0.04, 0.05), r=0.012, seed=23, inclinar=(0, 0, 0.2))

def _m_bata(E, J):
    mut.brotes(E, "cuello", J["cuello"] + V3(0, 0, 0.03), (0, -1, 0), n=7, r=(0.01, 0.022), radio=0.04, seed=31)
    mut.herida(E, "torso", J["cintura"] + V3(0.04, 0, 0.04), (0, 1, 0), tam=0.04, seed=32)

def _m_eco(E, J):
    for sx in (1, -1):
        mut.brotes(E, "cara", J["cabeza"] + V3(sx*0.045, -0.02, -0.03), (-sx, 0.4, 0), n=4, r=(0.006, 0.012), radio=0.02, seed=41 + sx)

def _m_caminante(E, J):  # sacos de gas por la espalda y el hombro
    mut.brotes(E, "torso", J["pecho"] + V3(0, 0, -0.02), (0, -1, 0), n=12, r=(0.025, 0.05), radio=0.12, tag="pustula_gas", seed=51)
    mut.brotes(E, "brazo_R", J["hombro_R"] + V3(0, 0, 0.02), (0, 0, -1), n=5, r=(0.02, 0.035), radio=0.04, tag="pustula_gas", seed=52)

def _m_gancho(E, J):     # tumores que le deforman el lado derecho del cuello, la cara y el hombro
    mut.brotes(E, "cuello", J["cuello"] + V3(-0.02, 0, 0.05), (1, 0, 0), n=10, r=(0.012, 0.03), radio=0.05, seed=61)
    mut.brotes(E, "cara", J["cabeza"] + V3(-0.035, -0.02, -0.03), (1, 0, 0), n=5, r=(0.01, 0.02), radio=0.03, seed=62)
    mut.brotes(E, "brazo_R", J["hombro_R"], (0, 0, -1), n=6, r=(0.015, 0.03), radio=0.05, seed=63)

def _m_crisol(E, J):     # ampollas de ácido que brillan en la panza y los hombros
    mut.brotes(E, "torso", J["cintura"], (0, 1, 0), n=12, r=(0.015, 0.035), radio=0.12, tag="acido_piel", seed=71)
    for k, sx in (("L", 1), ("R", -1)):
        mut.brotes(E, "brazo_" + k, J["hombro_" + k], (0, 0, -1), n=5, r=(0.012, 0.025), radio=0.04, tag="acido_piel", seed=72 + sx)

def _m_corredor(E, J):   # la columna se le marca y le rompe la playera
    mut.espolones(E, "torso", J["cintura"], J["cuello"] + V3(0, 0, -0.05), (0, -1, 0), n=5, largo=(0.02, 0.035), r=0.009, seed=81, inclinar=(0, 0, 0.6))

V3 = lambda *a: np.array(a, float)

def mordidas(E, J, cid):
    """Varias mordidas repartidas por el cuerpo de cada infectado (cada uno con su propio juego de lugares)."""
    L = lambda a, b, t: J[a] + (J[b] - J[a])*t
    lugares = [("antebrazo_L", lambda: L("codo_L", "muneca_L", 0.45), (0, 1, 0.2)),
               ("cuello", lambda: J["cuello"] + V3(-0.045, -0.01, 0.0), (1, 0.2, 0)),
               ("pierna_L", lambda: L("rod_L", "tob_L", 0.35), (0, -1, 0)),
               ("brazo_R", lambda: L("hombro_R", "codo_R", 0.45), (1, 0.1, 0)),
               ("antebrazo_R", lambda: L("codo_R", "muneca_R", 0.55), (0, -1, 0)),
               ("muslo_R", lambda: L("cad_R", "rod_R", 0.55), (0, 1, 0)),
               ("torso", lambda: J["pecho"] + V3(0.07, 0, -0.06), (0, 1, 0)),
               ("pierna_R", lambda: L("rod_R", "tob_R", 0.3), (0, 1, 0))]
    rng = np.random.default_rng(sum(ord(ch)*(i + 1) for i, ch in enumerate(cid)))
    usar = sorted(rng.choice(len(lugares), size=4, replace=False))
    for j in usar:
        reg, c, d = lugares[j]
        if cid == "gancho" and reg == "cuello": continue      # ahí va la bufanda de lengua
        mut.mordida(E, reg, c(), d, tam=0.048, seed=100 + j)

MUTACIONES = {"comun": _m_comun, "guardia": _m_guardia, "bata": _m_bata, "eco": _m_eco, "caminante": _m_caminante,
              "crisol": _m_crisol, "corredor": _m_corredor}

# --------------------------------------------------------------------------- recetas
class Receta:
    def __init__(self, cid, P, MATS, vestir, piezas, estilo, anims, huesos_extra=(), velocidades=None):
        self.cid, self.P, self.MATS, self._vestir, self._piezas = cid, P, MATS, vestir, piezas
        self.estilo, self.anims, self.HUESOS_EXTRA = estilo, anims, huesos_extra
        self.velocidades = velocidades

    def esculpir(self, E, J, P):
        self._vestir(E, J, P)
        return self._piezas(J)

def manos(E, J, P, L="abierta", R="abierta", infectado=False):
    g = P.get("g", 1)
    garras = "garra" if infectado else None
    humano.mano(E, J, "L", "garra" if infectado and L == "abierta" else L, g=g, garras=garras)
    humano.mano(E, J, "R", "garra" if infectado and R == "abierta" else R, g=g, garras=garras)

def tenis(E, J, P, tag="zapato", descalzo_R=False, alto=False):
    humano.zapato(E, J, "L", tag=tag, alto=alto)
    if descalzo_R: humano.pie_descalzo(E, J, "R")
    else: humano.zapato(E, J, "R", tag=tag, alto=alto)

def sudadera(E, J, tag, capucha="caida", holgura=0.0, bolsa=True, mangas="larga", cordones=True):
    zc = ropa.torso(E, J, tag, t=0.014 + holgura, hasta="muslo" if holgura > 0.01 else "cadera", cuello="redondo")
    ropa.mangas(E, J, tag, mangas, t=0.013 + holgura)
    if capucha == "caida": ropa.capucha_caida(E, J, tag)
    if bolsa: ropa.bolsa_canguro(E, J, tag, t=0.014 + holgura, zcorte=zc)

def playera(E, J, tag, manga="corta", t=0.008):
    ropa.torso(E, J, tag, t=t, hasta="cadera")
    ropa.mangas(E, J, tag, manga, t=t)

def lunar(E, J, P, lado="L", alto=-0.02, tag="lunar"):
    """Lunar pequeño en el cachete (lado L = izquierdo del personaje)."""
    sx = 1 if lado == "L" else -1; s = P.get("s", 1)
    ca = np.array(J["cabeza"])
    E.elip(ca + np.array([sx*0.038, -0.083, alto])*s, (0.004*s, 0.003*s, 0.004*s), tag=tag, k=0.002, prioridad=0.002)

def franjas_pants(E, J, P, tag):
    """Franja por fuera de cada pierna del pants, de la cadera al tobillo."""
    s = P.get("s", 1)
    t = getattr(E, "_pantalon", {}).get("t", 0.02)
    for lado, sx in (("L", 1), ("R", -1)):
        cd, ro, tb = (np.array(J[k + "_" + lado]) for k in ("cad", "rod", "tob"))
        # franja: capa delgada sólo en la banda lateral exterior de la pierna
        for reg, a_, b_ in (("muslo_" + lado, cd, ro), ("pierna_" + lado, ro, tb)):
            d = b_ - a_; d = d / np.linalg.norm(d)
            fuera = np.cross(d, np.array([0, 1.0, 0])); fuera *= sx / max(np.linalg.norm(fuera), 1e-9)
            if fuera[0]*sx < 0: fuera = -fuera
            E.capa({reg}, t - 0.0015, tag, k=0.004, prioridad=0.004,
                   cortes=[(a_ + np.array([0, -0.013, 0])*s, np.array([0, -1.0, 0])), (a_ + np.array([0, 0.013, 0])*s, np.array([0, 1.0, 0])),
                           (a_, -fuera)])

def cicatriz_ojo(E, J, P, lado="L", tag="cicatriz"):
    """Tres zarpazos tipo gato que cruzan el ojo de arriba abajo (Mateo)."""
    sx = 1 if lado == "L" else -1; s = P.get("s", 1); ca = np.array(J["cabeza"])
    for i, dx in enumerate((-0.012, 0.0, 0.012)):
        a = ca + np.array([sx*(0.03 + dx), -0.086, 0.042])*s
        b = ca + np.array([sx*(0.038 + dx), -0.084, -0.03])*s
        E.cono(a, b, 0.0016*s, 0.0012*s, tag=tag, k=0.0015, prioridad=0.0015)

def bigote(E, J, P, tag="pelo"):
    s = P.get("s", 1); ca = np.array(J["cabeza"])
    for sx in (1, -1):
        E.elip(ca + np.array([sx*0.014, -0.091, -0.045])*s, (0.017*s, 0.006*s, 0.006*s), tag=tag, k=0.004, prioridad=0.003)

def barba(E, J, P, tag="pelo"):
    """Barba corta que cubre quijada y mentón."""
    E.capa({"cara"}, 0.004*P.get("s", 1), tag, k=0.006, prioridad=0.006,      # solo quijada y mentón: la boca y los cachetes quedan libres
           cortes=[(np.array(J["cabeza"]) + np.array([0, 0, -0.068])*P.get("s", 1), np.array([0, 0, 1.0]))])

# --------------------------------------------------------------------------- gestos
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

# --------------------------------------------------------------------------- personajes
def construir_elenco():
    """El elenco vive en personajes.py como clases (cada versión hija de la anterior)."""
    from personajes import construir_elenco as _construir
    return _construir()
