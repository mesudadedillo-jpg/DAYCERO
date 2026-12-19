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
    u = max(0, math.sin(math.pi*min(1, max(0, (t - 0.25)/0.5))))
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

def g_lista(C, t):            # Elena repasa la lista de asistencia y tacha nombres
    C.escala.update({"PropArma": 0.0, "PropPluma": 1.0, "PropLista": 1.0, "PropPiso": 1.0})   # dejó el arma en el piso
    C.soltar("L"); C.soltar("R")
    C.brazo("L", adelante=16, abrir=-8, codo=88, torcer=70)                       # la lista frente a la panza, cruzando el cuerpo
    tacha = max(0.0, math.sin(math.pi*min(1, max(0, (t % 0.5 - 0.3)/0.15))))    # dos tachones por ciclo
    garab = 5*math.sin(2*math.pi*14*t)*(1 - tacha)                                 # escribe/repasa con la pluma
    C.brazo("R", adelante=20 + garab*0.4, abrir=-10 + 10*tacha, codo=96 + garab, torcer=55)
    C.cabeza(adelante=30, giro=4)
    C.columna(adelante=5)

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
    R = {}
    def add(cid, **kw):
        R[cid] = Receta(cid, **kw)

    # ---------- JOSH ----------
    def josh(v):
        P = {"g": 0.9, "s": 1.015}           # 1.78 m (brief)
        M = mats("clara", sudadera=("punto", (0.13, 0.27, 0.6)), playera=("tela", (0.93, 0.93, 0.91)), jeans=("mezclilla", (0.15, 0.18, 0.26)),
                 zapato=("cuero", (0.92, 0.92, 0.9)), pelo=("pelo", (0.025, 0.022, 0.022)), lunar=("liso", (0.16, 0.1, 0.07)))
        def vestir(E, J, P):
            humano.cuerpo(E, J, P); manos(E, J, P, L="agarre" if v >= 2 else "abierta", R="agarre")
            tenis(E, J, P)
            ropa.torso(E, J, "playera", t=0.007, hasta="cadera_alta")  # playera blanca debajo: queda oculta bajo la sudadera
            sudadera(E, J, "sudadera"); ropa.pantalon(E, J, "jeans", t=0.009); ropa.pelo(E, J, "coreano", s=P.get("s", 1))
            lunar(E, J, P, "L")
            if v == 3: ropa.antibalas(E, J); ropa.protectores(E, J)
        def piezas(J):
            ps = [armas.lentes(J, s=1.015, r=0.022), armas.auricular(J, s=1.015), armas.cordones(J)]
            if v == 1: ps += [armas.tubo(J, "R"), armas.mochila(J, color="plastico_negro")]
            else: ps += [armas.guillotina(J, "R"), armas.tubo(J, "L")]
            return ps
        E = dict(agarre_R=True, agarre_L=v >= 2)
        A = {"reposo": ("reposo", g_auricular if v == 1 else None), "caminar": ("caminar",), "correr": ("correr",),
             "ataque": ("golpe_arriba",) if v == 1 else ("tajo_diagonal",), "ataque_2": ("tajo_reves",) if v == 1 else ("empujar_rematar",), "especial": ("gesto", g_auricular, 2.4)}
        return dict(P=P, MATS=M, vestir=vestir, piezas=piezas, estilo=E, anims=A)
    for v in (1, 2, 3): add(f"josh_{v}", **josh(v))

    # ---------- VALE ----------
    def vale(v):
        P = {"s": 0.981, "fem": 1, "g": 0.88, "an": 0.92}     # 1.72 m (brief)
        M = mats("clara", playera=("tela", (0.92, 0.42, 0.08)), pants=("tela", (0.06, 0.06, 0.07)), franja=("tela", (0.92, 0.42, 0.08)),
                 zapato=("cuero", (0.8, 0.79, 0.75), {"sucio": 0.35}), suela_esp=("goma", (0.9, 0.86, 0.7)), pelo=("pelo", (0.4, 0.23, 0.11)))
        def vestir(E, J, P):
            humano.cuerpo(E, J, P); manos(E, J, P, R="agarre" if v == 2 else "abierta")
            tenis(E, J, P)
            ropa.torso(E, J, "playera", t=0.009, hasta="cadera_alta"); ropa.mangas(E, J, "playera", "corta", t=0.009)   # a la medida, sin pegarse
            ropa.pantalon(E, J, "pants", t=0.012, holgura=0.012)        # pants negros holgados
            franjas_pants(E, J, P, "franja")
            ropa.pelo(E, J, "coleta_larga", s=P.get("s", 1))
            if v == 2: ropa.antibalas(E, J, s=0.95); ropa.protectores(E, J, s=0.95)
        def piezas(J):
            ps = []
            if v == 2: ps += [armas.ballesta(J, "R"), armas.estuche_lapices(J), armas.varillas(J)]
            return ps
        E = dict(agarre_R=v == 2, v_correr=3.6, braceo=1.15)
        A = {"reposo": ("reposo", None), "caminar": ("caminar",), "correr": ("correr",),
             "ataque": ("disparar",) if v == 2 else ("patada_frontal",), "ataque_2": ("patada_lateral",)}
        return dict(P=P, MATS=M, vestir=vestir, piezas=piezas, estilo=E, anims=A)
    for v in (1, 2): add(f"vale_{v}", **vale(v))

    # ---------- ELENA ----------
    def elena(v):
        P = {"s": 0.96, "fem": 1, "g": 0.9, "an": 0.92}
        M = mats("morena", chamarra=("mezclilla", (0.27, 0.38, 0.58)), camisa=("tela", (0.92, 0.92, 0.94)), pantalon=("mezclilla", (0.16, 0.23, 0.42)),
                 zapato=("cuero", (0.04, 0.04, 0.045)), pelo=("pelo", (0.03, 0.025, 0.022)), lunar=("liso", (0.14, 0.09, 0.06)))
        def vestir(E, J, P):
            humano.cuerpo(E, J, P); manos(E, J, P, L="agarre" if v < 3 else "abierta", R="agarre")
            tenis(E, J, P, alto=True)                                  # botas negras
            lunar(E, J, P, "R", alto=0.03)                             # lunar arriba del ojo derecho
            ropa.pantalon(E, J, "pantalon", t=0.01)                     # jeans primero: la ropa de arriba queda por fuera
            ropa.torso(E, J, "camisa", t=0.007, hasta="cadera", cuello="redondo")    # la camisa blanca cubre el pecho en el escote de la chamarra
            ropa.torso(E, J, "chamarra", t=0.016, hasta="cadera", cuello="redondo", holgura=0.009)    # la chamarra siempre por fuera de la camisa
            ropa.mangas(E, J, "chamarra", "larga", t=0.015)
            ropa.pelo(E, J, "coleta")
            if v >= 2: ropa.antibalas(E, J, s=0.95); ropa.protectores(E, J, s=0.95)
            # puntos para los huesos de los objetos que cambian en reposo (lista, pluma y el arma que deja en el piso)
            for l in ("R", "L"):
                o = np.array(props.marco_agarre(J, l, 0.0).translation)
                J["prop_" + l + "0"] = o; J["prop_" + l + "1"] = o + np.array([0, 0, 0.05])
            pie = np.array(J["tob_R"]); J["prop_p0"] = np.array([pie[0] - 0.2, pie[1] - 0.1, 0.0]); J["prop_p1"] = J["prop_p0"] + np.array([0, 0, 0.1])
        def piezas(J):
            ps = [armas.lentes(J, "plastico_negro", s=0.96), armas.llavero(J, 11), armas.credencial(J)]
            piso = Matrix.Translation(Vector(J["prop_p0"]))
            if v < 3:
                ps.append(armas.extintor(J, "R", hueso="PropArma"))
                ps.append(armas.extintor(J, "R", M0=piso @ Matrix.Translation((0, -0.01, 0.39)), hueso="PropPiso"))     # parado en el piso
            if v == 3:
                ps += [armas.machete(J, "R", hueso="PropArma"), armas.extintor_hombro(J)]
                ps.append(armas.machete(J, "R", M0=piso @ Matrix.Translation((0, 0, 0.012)) @ Matrix(((0, 0, 1, 0), (0, -1, 0, 0), (1, 0, 0, 0), (0, 0, 0, 1))), hueso="PropPiso"))   # acostado en el piso
            ps += [armas.pluma(J, "R", hueso="PropPluma"), armas.lista_asistencia(J, "L", hueso="PropLista")]
            return ps
        E = dict(agarre_R=True, agarre_L=v < 3, props_reposo=True)
        A = {"reposo": ("reposo", g_lista), "caminar": ("caminar",), "correr": ("correr",),
             "ataque": ("chorro",) if v < 3 else ("tajo_diagonal",), "ataque_2": ("golpe_extintor",) if v < 3 else ("tajo_reves",)}
        return dict(P=P, MATS=M, vestir=vestir, piezas=piezas, estilo=E, anims=A,
                    huesos_extra=[("PropArma", "RightHand", "prop_R0", "prop_R1"), ("PropPluma", "RightHand", "prop_R0", "prop_R1"),
                                  ("PropLista", "LeftHand", "prop_L0", "prop_L1"), ("PropPiso", "HumanoidRootPart", "prop_p0", "prop_p1")])
    for v in (1, 2, 3): add(f"elena_{v}", **elena(v))

    # ---------- MATEO ----------
    def mateo(v):
        P = {"s": 1.12, "g": 1.15, "an": 1.12, "gb": 1.26, "gp": 0.95, "ll": 1.07, "lt": 0.97}     # en forma: brazos fuertes, piernas atléticas y largas
        M = mats("morena", sudadera=("punto", (0.32, 0.33, 0.35)), pants=("tela", (0.3, 0.3, 0.31), {"sucio": 0.3}),
                 zapato=("cuero", (0.12, 0.12, 0.13)), pelo=("pelo", (0.03, 0.025, 0.025)), cicatriz=("liso", (0.42, 0.24, 0.2)),
                 vendas=("vendas", (0.9, 0.87, 0.8), {"sucio": 0.35}))
        def vestir(E, J, P):
            humano.cuerpo(E, J, P); manos(E, J, P, L="puno", R="agarre" if v == 3 else "puno")
            tenis(E, J, P)
            sudadera(E, J, "sudadera", bolsa=False, cordones=False)
            ropa.pantalon(E, J, "pants", t=0.01); ropa.pelo(E, J, "rapado")
            ropa.vendas(E, J)                                          # manos vendadas de boxeo
            cicatriz_ojo(E, J, P, "L")
            if v >= 2: ropa.antibalas(E, J, s=1.08); ropa.protectores(E, J, s=1.08)
        def piezas(J):
            ps = [armas.cadena(J, s=1.12), armas.pulsera(J, "R")]
            if v == 3: ps += [armas.barreta(J, "R")]
            return ps
        E = dict(pesado=0.6, codo=25, agarre_R=v == 3, v_caminar=1.3)
        A = {"reposo": ("reposo", g_cruzar if v < 3 else g_barreta), "caminar": ("caminar", g_barreta if v == 3 else None),
             "correr": ("correr",), "ataque": ("punos",) if v < 3 else ("golpe_dos_manos",), "ataque_2": ("embestida_hombro",)}
        return dict(P=P, MATS=M, vestir=vestir, piezas=piezas, estilo=E, anims=A)
    for v in (1, 2, 3): add(f"mateo_{v}", **mateo(v))

    # ---------- SOFÍA ----------
    def sofia(v):
        P = {"s": 0.947, "fem": 1, "g": 0.86, "an": 0.9}     # 1.66 m (brief)
        M = mats("clara", playera=("tela", (0.2, 0.38, 0.72)), bata=("tela", (0.95, 0.95, 0.94)),
                 jeans=("mezclilla", (0.42, 0.43, 0.45)), zapato=("cuero", (0.55, 0.56, 0.58)), pelo=("pelo", (0.03, 0.025, 0.022)))
        def vestir(E, J, P):
            humano.cuerpo(E, J, P); manos(E, J, P, L="abierta" if v == 1 else "agarre", R="agarre")
            tenis(E, J, P)
            playera(E, J, "playera", "corta", 0.008)
            ropa.pantalon(E, J, "jeans", t=0.009)                    # primero el pantalón: la bata se mide encima
            ropa.torso(E, J, "bata", t=0.022, hasta="cintura", cuello="redondo"); ropa.mangas(E, J, "bata", "larga", t=0.021)   # le queda grande
            ropa.bata_suelta(E, J, "bata", s=P.get("s", 1), g=P.get("g", 1), largo=0.4)   # cae suelta desde el pecho
            ropa.pelo(E, J, "suelto")
            if v == 2: ropa.antibalas(E, J, s=0.93); ropa.protectores(E, J, s=0.93)
        def piezas(J):
            ps = [armas.reloj(J, "L"), armas.libreta(J), armas.credencial(J, girada=True), armas.pulsera(J, "R")]
            ps.append(armas.botiquin(J, "R" if v == 1 else "L"))
            if v == 2: ps += [armas.jeringa(J, "R")]
            return ps
        E = dict(agarre_R=True, agarre_L=v == 2)
        A = {"reposo": ("reposo", g_reloj), "caminar": ("caminar",), "correr": ("correr",),
             "ataque": ("botiquin",) if v == 1 else ("pinchar",), "ataque_2": ("tajo_reves",) if v == 1 else ("botiquin",), "especial": ("gesto", g_reloj, 3.0)}
        return dict(P=P, MATS=M, vestir=vestir, piezas=piezas, estilo=E, anims=A)
    for v in (1, 2): add(f"sofia_{v}", **sofia(v))

    # ---------- IVÁN ----------
    def ivan(v):
        P = {"s": 1.004, "g": 0.82, "flaco": 1, "an": 0.92}   # 1.76 m (brief)
        M = mats("clara" if v == 1 else "gris_vampiro", sudadera=("punto", (0.06, 0.06, 0.07)), jeans=("tela", (0.05, 0.05, 0.055)),
                 zapato=("cuero", (0.05, 0.05, 0.05)), pelo=("pelo", (0.03, 0.025, 0.022)))
        def vestir(E, J, P):
            humano.cuerpo(E, J, P); manos(E, J, P, R="agarre" if v == 2 else "abierta")
            tenis(E, J, P, alto=True); sudadera(E, J, "sudadera", holgura=0.012, bolsa=True); ropa.pantalon(E, J, "jeans", t=0.009); ropa.pelo(E, J, "emo", s=P.get("s", 1))
        def piezas(J):
            ps = [armas.calavera_estampado(J, dy=-0.15), armas.mordida(J, "R")]
            ps += [armas.cuerda_munecas(J)] if v == 1 else [armas.hacha(J, "R")]
            return ps
        E = dict(joroba=12, agarre_R=v == 2, braceo=0.7)
        A = {"reposo": ("reposo", g_munecas_amarradas if v == 1 else None), "caminar": ("caminar", g_munecas_amarradas if v == 1 else None),
             "correr": ("correr", g_munecas_amarradas if v == 1 else None),
             "ataque": ("empujon",) if v == 1 else ("golpe_arriba",), "ataque_2": ("embestida_hombro",) if v == 1 else ("tajo_reves",)}
        return dict(P=P, MATS=M, vestir=vestir, piezas=piezas, estilo=E, anims=A)
    for v in (1, 2): add(f"ivan_{v}", **ivan(v))

    # ---------- FERNANDA ----------
    def fernanda(v):
        P = {"s": 0.94, "fem": 1, "g": 0.86, "an": 0.9}
        M = mats("clara", sudadera=("punto", (0.93, 0.93, 0.91)), playera=("tela", (0.7, 0.1, 0.1)), jeans=("tela", (0.05, 0.05, 0.055)),
                 zapato=("cuero", (0.05, 0.05, 0.055)), suela=("goma", (0.92, 0.92, 0.9)), pelo=("pelo", (0.03, 0.025, 0.022)))
        def vestir(E, J, P):
            humano.cuerpo(E, J, P); manos(E, J, P, L="agarre" if v == 1 else "abierta", R="agarre" if v == 2 else "abierta")
            tenis(E, J, P)
            sudadera(E, J, "sudadera", holgura=0.03, mangas="larga", cordones=True)        # dos tallas más grande
            ropa.pantalon(E, J, "jeans", t=0.01); ropa.pelo(E, J, "suelto")
        def piezas(J):
            ps = [armas.gato_estampado(J, dy=-0.17, s=0.94), armas.lentes(J, "plastico_negro", s=0.94)]
            ps.append(armas.celular(J, "L") if v == 1 else armas.cuchillo(J, "R"))
            return ps
        E = dict(agarre_L=v == 1, agarre_R=v == 2, joroba=4)
        A = {"reposo": ("reposo", None), "caminar": ("caminar",), "correr": ("correr",), "ataque": ("estocada",) if v == 2 else ("pinchar",), "ataque_2": ("empujon",)}
        return dict(P=P, MATS=M, vestir=vestir, piezas=piezas, estilo=E, anims=A)
    for v in (1, 2): add(f"fernanda_{v}", **fernanda(v))

    # ---------- ZET ----------
    P = {"s": 0.98, "g": 1.05, "panza": 0.5}
    M = mats("clara", uniforme=("tela", (0.44, 0.46, 0.47)), gorra=("tela", (0.4, 0.42, 0.44)), zapato=("cuero", (0.06, 0.06, 0.06)), pelo=("pelo", (0.75, 0.74, 0.72)))
    def vestir(E, J, P):
        humano.cuerpo(E, J, P); manos(E, J, P, L="agarre", R="agarre"); tenis(E, J, P)
        ropa.torso(E, J, "uniforme", t=0.012, hasta="cadera", cuello="v"); ropa.mangas(E, J, "uniforme", "larga", t=0.012)
        ropa.pantalon(E, J, "uniforme", t=0.014); ropa.pelo(E, J, "corto"); ropa.gorra(E, J, "gorra")
        barba(E, J, P)
    add("zet", P=P, MATS=M, vestir=vestir, piezas=lambda J: [armas.trapeador(J, "R"), armas.llavero(J, 9, lado=-1)],
        estilo=dict(joroba=7, agarre_R=True, agarre_L=True, braceo=0.5, v_caminar=1.1),
        anims={"reposo": ("reposo", None), "caminar": ("caminar",), "correr": ("correr",), "ataque": ("trapeador",), "ataque_2": ("empujon",)})

    # ---------- ESTUDIANTE ----------
    M = mats("media", playera=("tela", (0.7, 0.14, 0.16)), jeans=("mezclilla", (0.17, 0.23, 0.36)), zapato=("cuero", (0.92, 0.92, 0.9)), pelo=("pelo", (0.07, 0.05, 0.04)))
    def vestir(E, J, P):
        humano.cuerpo(E, J, P); manos(E, J, P, R="agarre"); tenis(E, J, P)
        playera(E, J, "playera"); ropa.pantalon(E, J, "jeans", t=0.009); ropa.pelo(E, J, "corto")
    add("estudiante", P={}, MATS=M, vestir=vestir, piezas=lambda J: [armas.tubo(J, "R"), armas.mochila(J, color="gris")],
        estilo=dict(agarre_R=True), anims={"reposo": ("reposo", None), "caminar": ("caminar",), "correr": ("correr",), "ataque": ("golpe_arriba",), "ataque_2": ("tajo_reves",)})

    # ---------- SAÚL ----------
    def saul(v):
        inf = v == 2
        P = {"g": 0.84, "flaco": 1, "s": 1.01}               # 1.77 m (brief)
        M = mats("clara" if not inf else "infectada", inf, sudadera=("punto", (0.45, 0.46, 0.47)), jeans=("mezclilla", (0.18, 0.25, 0.42)),
                 zapato=("cuero", (0.9, 0.42, 0.08)), pelo=("pelo", (0.1, 0.07, 0.05)))
        def vestir(E, J, P):
            humano.cuerpo(E, J, P); manos(E, J, P, infectado=inf); tenis(E, J, P)
            sudadera(E, J, "sudadera", capucha="puesta", cordones=False); ropa.capucha_puesta(E, J, "sudadera", sombra=None)   # la cara se ve
            ropa.pantalon(E, J, "jeans", t=0.008)
            if not inf: ropa.vendas(E, J)
            else: mordidas(E, {k: np.array(x, float) for k, x in J.items()}, "saul_2")
        def piezas(J):
            return [armas.ojos_rojos(J, hundidos=0.04)] if inf else []
        E = dict(joroba=8) if not inf else dict(joroba=20, brazos_zombi=0.6, temblor=0.7, ladeo=12, v_caminar=1.0)
        A = {"reposo": ("reposo", None), "caminar": ("caminar",), "correr": ("correr",),
             "ataque": ("empujon",) if not inf else ("zarpazo",), "ataque_2": ("embestida_hombro",) if not inf else ("mordida",)}
        return dict(P=P, MATS=M, vestir=vestir, piezas=piezas, estilo=E, anims=A)
    for v in (1, 2): add(f"saul_{v}", **saul(v))

    # ---------- CAMILA ----------
    def camila(v):
        inf = v == 2
        P = {"s": 0.95, "fem": 1, "g": 0.86, "an": 0.9}
        M = mats("media" if not inf else "infectada", inf, sueter=("punto", (0.62, 0.55, 0.78)), jeans=("mezclilla", (0.18, 0.22, 0.34)),
                 zapato=("cuero", (0.15, 0.15, 0.16)), pelo=("pelo", (0.03, 0.025, 0.025)))
        def vestir(E, J, P):
            humano.cuerpo(E, J, P); manos(E, J, P, L="agarre" if not inf else "abierta", infectado=inf); tenis(E, J, P)
            ropa.torso(E, J, "sueter", t=0.011, hasta="cadera"); ropa.mangas(E, J, "sueter", "larga", t=0.011)
            ropa.pantalon(E, J, "jeans", t=0.008); ropa.pelo(E, J, "largo_negro")
            if inf: mordidas(E, {k: np.array(x, float) for k, x in J.items()}, "camila_2")
        def piezas(J):
            ps = [armas.lentes(J, "plastico_negro")]
            ps.append(armas.celular(J, "L", gatos=True) if not inf else armas.ojos_rojos(J))
            return ps
        E = {} if not inf else dict(joroba=16, brazos_zombi=0.7, temblor=0.6, ladeo=-10, v_caminar=1.0)
        A = {"reposo": ("reposo", g_telefono if not inf else None), "caminar": ("caminar",), "correr": ("correr",),
             "ataque": ("empujon",) if not inf else ("zarpazo",), "ataque_2": ("botiquin",) if not inf else ("mordida",)}
        return dict(P=P, MATS=M, vestir=vestir, piezas=piezas, estilo=E, anims=A)
    for v in (1, 2): add(f"camila_{v}", **camila(v))

    # ---------- ORTEGA ----------
    def ortega(v):
        inf = v == 2
        P = {"s": 0.98, "g": 1.02, "panza": 0.7}
        M = mats("morena" if not inf else "infectada", inf, camisa=("tela", (0.9, 0.45, 0.1)), pantalon=("tela", (0.6, 0.53, 0.38)),
                 zapato=("cuero", (0.04, 0.04, 0.045)), pelo=("pelo", (0.62, 0.6, 0.58)), corbata=("tela", (0.45, 0.08, 0.1)))
        def vestir(E, J, P):
            humano.cuerpo(E, J, P); manos(E, J, P, infectado=inf); tenis(E, J, P)
            ropa.torso(E, J, "camisa", t=0.01, hasta="cadera", cuello="alto"); ropa.mangas(E, J, "camisa", "larga", t=0.01)
            ropa.pantalon(E, J, "pantalon", t=0.014); ropa.pelo(E, J, "coronilla")      # camisa por fuera, pantalón recto
            bigote(E, J, P)
            if inf: mordidas(E, {k: np.array(x, float) for k, x in J.items()}, "ortega_2")
        def piezas(J):
            ps = [armas.lentes(J, "cromo", frente=True)]
            if inf: ps.append(armas.ojos_rojos(J))
            return ps
        E = {} if not inf else dict(joroba=18, brazos_zombi=0.8, temblor=0.8, ladeo=18, v_caminar=1.0)
        A = {"reposo": ("reposo", None), "caminar": ("caminar",), "correr": ("correr",),
             "ataque": ("empujon",) if not inf else ("zarpazo",), "ataque_2": ("tajo_reves",) if not inf else ("mordida",)}
        return dict(P=P, MATS=M, vestir=vestir, piezas=piezas, estilo=E, anims=A)
    for v in (1, 2): add(f"ortega_{v}", **ortega(v))

    # ---------- INFECTADOS ----------
    def infectado(cid, piel, P, prendas, vestir_extra, piezas, estilo, anims, fem=False, huesos_extra=()):
        M = mats(piel, True, **prendas)
        def vestir(E, J, P):
            humano.cuerpo(E, J, P); vestir_extra(E, J, P)
            Jn = {k: np.array(v, float) for k, v in J.items()}
            if cid in MUTACIONES: MUTACIONES[cid](E, Jn)
            mordidas(E, Jn, cid)
        add(cid, P=P, MATS=M, vestir=vestir, piezas=lambda J: piezas(J) + [armas.ojos_rojos(J, P.get("s", 1))], estilo=estilo, anims=anims, huesos_extra=huesos_extra)

    base_inf = dict(joroba=16, brazos_zombi=0.7, temblor=0.7, v_caminar=1.0)
    def a_inf(at1="zarpazo", at2="mordida", esp=None, rep=None):
        a = {"reposo": ("reposo", rep), "caminar": ("caminar",), "correr": ("correr",), "ataque": (at1,), "ataque_2": (at2,)}
        if esp: a["especial"] = ("gesto",) + esp
        return a

    def v_comun(E, J, P):
        manos(E, J, P, infectado=True); tenis(E, J, P, descalzo_R=True)
        sudadera(E, J, "sudadera", cordones=False); ropa.pantalon(E, J, "jeans", t=0.009); ropa.pelo(E, J, "desgrenado")
    infectado("comun", "infectada", {}, dict(sudadera=("punto", (0.42, 0.14, 0.16)), jeans=("mezclilla", (0.17, 0.22, 0.34)), zapato=("cuero", (0.85, 0.85, 0.82)), pelo=("pelo", (0.08, 0.07, 0.06))),
              v_comun, lambda J: [armas.credencial(J, girada=True), armas.mochila(J, rota=True, color="gris")], {**base_inf, "ladeo": 32}, a_inf())

    def v_corredor(E, J, P):
        manos(E, J, P, infectado=True); tenis(E, J, P)
        playera(E, J, "playera", "tirante", 0.006); ropa.pantalon(E, J, "short", t=0.008, largo="short"); ropa.pelo(E, J, "trenza")
    infectado("corredor", "infectada", {"fem": 1, "g": 0.86, "ll": 1.05, "s": 0.98},
              dict(playera=("tela", (0.15, 0.4, 0.78)), short=("tela", (0.08, 0.08, 0.1)), zapato=("cuero", (0.95, 0.42, 0.1)), pelo=("pelo", (0.2, 0.12, 0.07))),
              v_corredor, lambda J: [armas.dorsal(J, "214")], dict(joroba=8, brazos_zombi=0.0, temblor=0.4, v_caminar=1.4, v_correr=4.2, braceo=1.3),
              a_inf("embestida", "zarpazo"))

    def v_bata(E, J, P):
        manos(E, J, P, infectado=True); tenis(E, J, P)
        playera(E, J, "quirurgico", "corta", 0.008)
        ropa.pantalon(E, J, "quirurgico", t=0.012)
        ropa.torso(E, J, "bata", t=0.018, hasta="cintura", cuello="redondo"); ropa.mangas(E, J, "bata", "corta", t=0.017)
        ropa.bata_suelta(E, J, "bata", s=P.get("s", 1), g=P.get("g", 1), largo=0.36, rota=1.0)
        ropa.pelo(E, J, "desgrenado")
    infectado("bata", "infectada2", {"fem": 1, "g": 0.9, "s": 0.97},
              dict(bata=("tela", (0.9, 0.9, 0.88)), quirurgico=("tela", (0.3, 0.45, 0.5)), zapato=("cuero", (0.1, 0.1, 0.1)), pelo=("pelo", (0.3, 0.24, 0.18))),
              v_bata, lambda J: [armas.gafete(J)], {**base_inf, "joroba": 12}, a_inf("desgarrar", "embestida", rep=g_puerta))

    def v_guardia(E, J, P):
        manos(E, J, P, infectado=True); tenis(E, J, P, alto=True)
        playera(E, J, "uniforme", "corta", 0.01); ropa.chaleco(E, J, "chaleco")
        ropa.pantalon(E, J, "pantalon", t=0.013, cinturon="cinturon"); ropa.pelo(E, J, "corto"); ropa.gorra(E, J, "gorra")
    infectado("guardia", "infectada", {"s": 1.04, "g": 1.1, "an": 1.06, "panza": 0.4},
              dict(uniforme=("tela", (0.2, 0.25, 0.45)), chaleco=("tela", (0.06, 0.06, 0.07)), pantalon=("tela", (0.13, 0.15, 0.27)), gorra=("tela", (0.12, 0.15, 0.3)),
                   zapato=("cuero", (0.04, 0.04, 0.04)), pelo=("pelo", (0.15, 0.13, 0.12))),
              v_guardia, lambda J: [armas.radio(J), armas.linterna(J), armas.rotulo_espalda(J, "SEGURIDAD", alto=0.03)],
              {**base_inf, "cojera": "R", "brazo_roto": "R", "v_caminar": 0.55, "v_correr": 1.2, "joroba": 12}, a_inf("embestida_hombro", "mordida"))

    def v_eco(E, J, P):
        manos(E, J, P, infectado=True); tenis(E, J, P)
        playera(E, J, "playera"); ropa.pantalon(E, J, "short", t=0.008, largo="rodilla"); ropa.pelo(E, J, "desgrenado")
    infectado("eco", "infectada2", {"s": 0.85, "g": 0.84, "an": 0.88},
              dict(playera=("tela", (0.5, 0.52, 0.38)), short=("tela", (0.32, 0.28, 0.22)), zapato=("cuero", (0.45, 0.4, 0.35)), pelo=("pelo", (0.1, 0.08, 0.06))),
              v_eco, lambda J: [armas.bolsa_garganta(J)], {**base_inf, "joroba": 20}, a_inf("grito", "mordida", esp=(g_gritar, 2.0)))

    def v_caminante(E, J, P):
        manos(E, J, P, infectado=True); tenis(E, J, P)
        sudadera(E, J, "sudadera", cordones=False); ropa.pantalon(E, J, "pants", t=0.013); ropa.pelo(E, J, "desgrenado")
    infectado("caminante", "infectada", {"s": 1.04, "g": 1.15},
              dict(sudadera=("punto", (0.36, 0.38, 0.26)), pants=("tela", (0.24, 0.26, 0.2)), zapato=("cuero", (0.18, 0.15, 0.12)), pelo=("pelo", (0.1, 0.09, 0.07))),
              v_caminante, lambda J: [armas.sacos_gas(J)], {**base_inf, "joroba": 22, "v_caminar": 0.6, "v_correr": 1.4, "paso": 0.7},
              a_inf("soplo", "mordida", esp=(g_nube, 3.0)))

    def v_gancho(E, J, P):
        manos(E, J, P, infectado=True); tenis(E, J, P)
        playera(E, J, "playera"); ropa.pantalon(E, J, "jeans", t=0.007)
    infectado("gancho", "infectada2", {"s": 1.05, "g": 0.74, "flaco": 1, "lb": 1.45, "ll": 1.22, "an": 0.92},
              dict(playera=("tela", (0.22, 0.22, 0.22)), jeans=("mezclilla", (0.13, 0.13, 0.16)), zapato=("cuero", (0.1, 0.1, 0.1))),
              v_gancho, lambda J: armas.lengua_gancho(J)[0], {**base_inf, "joroba": 30, "brazos_zombi": 0.3, "paso": 1.2}, a_inf("lanzar_lengua", "zarpazo", esp=(g_lengua, 1.6)),
              huesos_extra=[("Lengua1", "Head", "lengua0", "lengua1"), ("Lengua2", "UpperTorso", "lengua_n", "lengua2"),     # lengua-bufanda
                            ("Lengua3", "Lengua2", "lengua2", "lengua3"), ("Lengua4", "Lengua3", "lengua3", "lengua4")])

    def v_crisol(E, J, P):
        manos(E, J, P, infectado=True); tenis(E, J, P)
        ropa.torso(E, J, "camisa", t=0.012, hasta="cadera", cuello="v")
        E.elip(np.array(J["cintura"]) + np.array([0, -0.13, 0.03]), (0.13, 0.08, 0.15), tag="piel", k=0.01, prioridad=0.03)   # camisa abierta
        ropa.mangas(E, J, "camisa", "corta", t=0.012)
        ropa.pantalon(E, J, "pants", t=0.016)
    infectado("crisol", "infectada", {"s": 1.02, "g": 1.25, "an": 1.08},
              dict(camisa=("tela", (0.42, 0.38, 0.3)), pants=("tela", (0.22, 0.22, 0.24)), zapato=("cuero", (0.12, 0.12, 0.12))),
              v_crisol, lambda J: [armas.panza_crisol(J)], {**base_inf, "joroba": 6, "pesado": 1.0, "v_caminar": 0.8}, a_inf("escupir_acido", "embestida"))

    def v_alfa(E, J, P):
        manos(E, J, P, L="abierta", R="abierta", infectado=True); tenis(E, J, P, descalzo_R=True)
        sudadera(E, J, "sudadera", capucha="puesta", cordones=False); ropa.capucha_puesta(E, J, "sudadera")
        ropa.pantalon(E, J, "jeans", t=0.008)
        # crecimientos de biomasa que rompen la sudadera por la espalda y un hombro
        ci, cu = np.array(J["cintura"]), np.array(J["cuello"])
        for i in range(7):
            z = ci[2] + (cu[2] - ci[2])*(0.05 + 0.14*i)
            sup = ropa._superficie(E, {"torso", "pelvis"}, np.array([0.0, 0.0, z]), (0, -1, 0))
            L = 0.05 + 0.035*math.sin(math.pi*i/6)
            E.cono(sup + np.array([0, -0.015, 0]), sup + np.array([0, L, 0.035]), 0.022, 0.003, tag="garra", k=0.008, prioridad=0.03)
        h = np.array(J["hombro_L"])
        for j, (dx, dz) in enumerate(((0.0, 0.0), (0.03, -0.03), (-0.02, -0.05), (0.035, 0.02))):
            b = h + np.array([dx, 0.02, 0.04 + dz])
            E.cono(b, b + np.array([0.02 + 0.01*j, 0.03, 0.05 - 0.01*j]), 0.018, 0.003, tag="garra", k=0.008, prioridad=0.03)
        E.elip(h + np.array([0.0, 0.02, 0.03]), (0.05, 0.045, 0.035), tag="garra", k=0.012, prioridad=0.025)
    infectado("alfa", "alfa", {"s": 0.93, "g": 0.8, "flaco": 1, "an": 0.9, "lb": 1.14},
              dict(sudadera=("punto", (0.12, 0.12, 0.13)), jeans=("mezclilla", (0.1, 0.1, 0.12)), zapato=("cuero", (0.06, 0.06, 0.06))),
              v_alfa, lambda J: [armas.ojos_rojos(J, 0.93, tam=1.45)], dict(joroba=14, ladeo=22, brazos_zombi=0.0, temblor=0.0, v_caminar=0.8, paso=0.85, braceo=0.15, codo=10),
              {"reposo": ("reposo", g_contar), "caminar": ("caminar",), "correr": ("correr",), "ataque": ("gesto", g_ordenar, 1.6),
               "ataque_2": ("gesto", g_contar, 3.0), "especial": ("gesto", g_senalar, 2.0)},
              huesos_extra=[(f"RightDedo{i}", "RightHand", f"dedo_R{i}_a", f"dedo_R{i}_b") for i in range(5)])
    return R
