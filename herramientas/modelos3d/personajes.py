"""El elenco como objetos.

Personaje
 ├─ Hombre / Mujer                     proporciones base
 │   ├─ Josh1 → Josh2 → Josh3          cada versión es hija de la anterior y solo cambia lo que cambia
 │   ├─ Mateo1 → Mateo2 → Mateo3
 │   │     └─ MateoEntre (Entre)       versión extra: Mateo 1 + piel gris, ojos rojos y vendas limpias
 │   ├─ Sofia1 → Sofia2
 │   │     └─ SofiaEntre (Entre)
 │   ├─ Saul1 → Saul2 (Infectada)      el infectado es el mismo personaje con la capa de infección encima
 │   └─ …
 └─ Infectado                          los infectados especiales (común, corredor, doctora, guardia, …)

Todo lo que un personaje define (proporciones, colores, estilo de movimiento y animaciones) se hereda y se
mezcla: una clase hija solo escribe lo que cambia. Las prendas son objetos (prendas.py) en una lista ordenada.
"""
import math
import numpy as np
from mathutils import Matrix, Vector
import humano, ropa, armas, props, mutaciones as mut
import prendas as pr
from elenco import (Receta, mats, manos, tenis, lunar, franjas_pants, cicatriz_ojo, bigote, barba, mordidas, MUTACIONES,
                    g_auricular, g_cruzar, g_reloj, g_telefono, g_puerta, g_contar, g_munecas_amarradas, g_lista, g_barreta,
                    g_gritar, g_nube, g_lengua, g_senalar, g_ordenar, g_buscar_mano, g_levantar_mano, g_acechar)

ANIMS_BASE = {"reposo": ("reposo", None), "caminar": ("caminar",), "correr": ("correr",)}


class Personaje:
    cid = None
    piel = "clara"
    infectado = False
    P = {}                # proporciones (se mezclan con las de las clases madre)
    colores = {}          # materiales de la ropa y del pelo
    estilo = {}           # cómo se mueve
    anims = {}            # animaciones (nombre: (movimiento, gesto, ...))
    huesos_extra = ()
    mano_L = mano_R = "abierta"
    calzado = {}
    pasos = ("calzar", "vestir_ropa", "peinar", "detalles", "equipo")    # orden en que se arma encima del cuerpo

    # ---- herencia de los diccionarios: la hija solo escribe lo que cambia
    def _mezcla(self, nombre):
        d = {}
        for k in reversed(type(self).__mro__):
            if nombre in vars(k): d.update(vars(k)[nombre])
        return d

    def proporciones(self): return self._mezcla("P")
    def materiales(self): return mats(self.piel, self.infectado, **self._mezcla("colores"))
    def estilo_(self): return self._mezcla("estilo")
    def animaciones(self): return {**ANIMS_BASE, **self._mezcla("anims")}

    # ---- lo que se arma encima del cuerpo
    def prendas(self): return []                     # lista ordenada de prendas (de abajo hacia arriba)
    def pelo(self): return None
    def equipo_(self): return []                     # chaleco antibalas y demás equipo
    def calzar(self, E, J, P): tenis(E, J, P, **self.calzado)
    def vestir_ropa(self, E, J, P):
        for p in self.prendas(): p.poner(E, J, P)
    def peinar(self, E, J, P):
        p = self.pelo()
        if p: p.poner(E, J, P)
    def detalles(self, E, J, P): pass               # lunares, cicatrices, barba, mordidas
    def equipo(self, E, J, P):
        for p in self.equipo_(): p.poner(E, J, P)

    def vestir(self, E, J, P):
        humano.cuerpo(E, J, P)
        manos(E, J, P, L=self.mano_L, R=self.mano_R, **({"infectado": True} if self.infectado else {}))
        for paso in self.pasos: getattr(self, paso)(E, J, P)

    # ---- objetos rígidos (armas, lentes, mochilas…)
    def accesorios(self, J): return []
    def armas(self, J): return []
    def piezas(self, J): return self.accesorios(J) + self.armas(J)

    def todas_las_prendas(self):
        return list(self.prendas()) + [x for x in [self.pelo()] if x] + list(self.equipo_())

    def receta(self):
        P = self.proporciones()
        self._P = P
        return Receta(self.cid, P=P, MATS=self.materiales(), vestir=self.vestir, piezas=self.piezas,
                      estilo=self.estilo_(), anims=self.animaciones(), huesos_extra=list(self.huesos_extra))


class Hombre(Personaje):
    pass


class Mujer(Personaje):
    P = {"fem": 1}


class Infectada:
    """Capa de infección sobre un personaje humano (Saúl, Camila, Ortega infectados): piel infectada, mordidas,
    ojos rojos y ataques de zombi."""
    piel = "infectada"
    infectado = True
    ojos = {}
    anims = {"reposo": ("reposo", None), "ataque": ("zarpazo",), "ataque_2": ("mordida",)}

    def detalles(self, E, J, P):
        mordidas(E, {k: np.array(x, float) for k, x in J.items()}, self.cid)

    def accesorios(self, J):
        return super().accesorios(J) + [armas.ojos_rojos(J, **self.ojos)]


class Entre:
    """Versión extra «Entre» (Archivo 12:58): el mismo personaje a medio camino, con piel gris de venas apenas
    dibujadas, ojos rojos, y su detalle propio."""
    estilo = {"temblor": 0.2}
    anims = {"reposo": ("reposo", g_buscar_mano), "especial": ("gesto", g_levantar_mano, 3.2)}

    def materiales(self):
        M = super().materiales()
        M["piel"] = ("piel", (0.63, 0.63, 0.61), 0.5, {"infectado": True, "sucio": 0.08})
        return M

    def piezas(self, J):
        return super().piezas(J) + [armas.ojos_rojos(J, s=self.proporciones().get("s", 1), hundidos=0.01)]


def marcar_funda(E, J, P):
    """Puntos para el hueso del arma en la mano derecha y para la funda en la cadera derecha (por fuera de la ropa)."""
    o = np.array(props.marco_agarre(J, "R", 0.0).translation)
    J["prop_R0"] = o; J["prop_R1"] = o + np.array([0, 0, 0.05])
    z = J["cad_R"][2] + 0.07*P.get("s", 1)
    regs = {"torso", "pelvis", "muslo_R"}                                         # sin el brazo que cuelga al lado
    # lo más ancho del costado derecho a esa altura (ropa incluida), visto de frente
    xs = [ropa._superficie(E, regs, np.array([0.0, y, z]), (1, 0, 0))[0] for y in np.linspace(-0.1, 0.1, 9)]
    x = min([v for v in xs if v > -0.395] or [-0.18])          # (-0.4 = el rayo no tocó nada)
    c = np.array([x - 0.02, 0.015, z])
    J["funda0"] = c; J["funda1"] = c + np.array([0, 0, -0.05])

def funda(J):
    """Marco del arma guardada: colgada de la cadera derecha, apuntando al piso, por fuera de la ropa."""
    c = Vector(J["funda0"])
    X, Z = Vector((1, 0, 0)), Vector((0, 0, -1)); Y = Z.cross(X)
    return Matrix.Translation(c) @ Matrix((X, Y, Z)).transposed().to_4x4()


# =========================================================================== JOSH
class Josh1(Hombre):
    cid = "josh_1"
    P = {"g": 0.9, "s": 1.015}
    colores = dict(sudadera=("punto", (0.13, 0.27, 0.6)), playera=("tela", (0.93, 0.93, 0.91)), jeans=("mezclilla", (0.15, 0.18, 0.26)),
                   zapato=("cuero", (0.92, 0.92, 0.9)), pelo=("pelo", (0.025, 0.022, 0.022)), lunar=("liso", (0.16, 0.1, 0.07)))
    mano_R = "agarre"
    estilo = dict(agarre_R=True, agarre_L=False, guardar=("PropArma", "PropFunda"))
    anims = {"reposo": ("reposo", None), "ataque": ("golpe_arriba",), "ataque_2": ("tajo_reves",), "especial": ("gesto", g_auricular, 2.6)}
    huesos_extra = [("PropArma", "RightHand", "prop_R0", "prop_R1"), ("PropFunda", "LowerTorso", "funda0", "funda1")]
    pasos = Personaje.pasos + ("marcar_props",)
    def prendas(self):
        return [pr.Torso("playera", t=0.007, hasta="cadera_alta"), pr.Sudadera("sudadera"), pr.Pantalon("jeans", t=0.009)]
    def pelo(self): return pr.Pelo("coreano", escalar=True)
    def detalles(self, E, J, P): lunar(E, J, P, "L")
    def marcar_props(self, E, J, P): marcar_funda(E, J, P)
    def accesorios(self, J): return [armas.lentes(J, s=1.015, r=0.022), armas.auricular(J, s=1.015), armas.cordones(J)]
    def arma_derecha(self, J, **kw): return armas.tubo(J, "R", **kw)
    def armas(self, J):
        return [self.arma_derecha(J, hueso="PropArma"), self.arma_derecha(J, M0=funda(J), hueso="PropFunda"),     # en la mano y en la funda
                armas.mochila(J, color="plastico_negro")]

class Josh2(Josh1):
    cid = "josh_2"
    mano_L = "agarre"
    estilo = dict(agarre_L=True)
    anims = {"ataque": ("tajo_diagonal",), "ataque_2": ("empujar_rematar",)}
    def arma_derecha(self, J, **kw): return armas.guillotina(J, "R", **kw)
    def armas(self, J):
        return [self.arma_derecha(J, hueso="PropArma"), self.arma_derecha(J, M0=funda(J), hueso="PropFunda"), armas.tubo(J, "L")]

class Josh3(Josh2):
    cid = "josh_3"
    def equipo_(self): return [pr.Armadura()]


# =========================================================================== VALE
class Vale1(Mujer):
    cid = "vale_1"
    P = {"s": 0.981, "g": 0.84, "an": 0.92}
    colores = dict(playera=("tela", (0.92, 0.42, 0.08)), pants=("tela", (0.06, 0.06, 0.07)), franja=("tela", (0.92, 0.42, 0.08)),
                   zapato=("cuero", (0.8, 0.79, 0.75), {"sucio": 0.35}), suela_esp=("goma", (0.9, 0.86, 0.7)), pelo=("pelo", (0.4, 0.23, 0.11)))
    estilo = dict(agarre_R=False, v_correr=3.6, braceo=1.15)
    anims = {"ataque": ("patada_frontal",), "ataque_2": ("patada_lateral",)}
    def prendas(self):
        return [pr.Torso("playera", t=0.009, hasta="cadera_alta"), pr.Mangas("playera", "corta", t=0.009),
                pr.Pantalon("pants", t=0.012, holgura=0.012)]
    def vestir_ropa(self, E, J, P):
        super().vestir_ropa(E, J, P); franjas_pants(E, J, P, "franja")
    def pelo(self): return pr.Pelo("coleta_larga", escalar=True)

class Vale2(Vale1):
    cid = "vale_2"
    mano_R = "agarre"
    estilo = dict(agarre_R=True)
    anims = {"ataque": ("disparar",)}
    def equipo_(self): return [pr.Armadura(s=0.95)]
    def armas(self, J): return [armas.ballesta(J, "R"), armas.estuche_lapices(J), armas.varillas(J)]


# =========================================================================== ELENA
# la hoja y la pluma en el marco de cada puño (de ik.py): en la pose de anotar la hoja queda de cara a ella y la
# punta de la pluma sobre la hoja
LISTA_LOCAL = ((-0.1338, 0.9167, -0.3765, 0.0708), (-0.3931, 0.2997, 0.8693, 0.0361), (0.9097, 0.2643, 0.3203, 0.0404), (0, 0, 0, 1))
# extintor (de ik.py, con el esqueleto de Elena): el tanque cuelga de la manija en la mano derecha; en el chorro
# la izquierda apunta la boquilla y la manguera va pesada entre las dos manos
EXT_TK = ((0.1110, -0.9333, 0.3416, 0.0000), (-0.2884, -0.3591, -0.8876, 0.0000), (0.9511, 0.0000, -0.3090, -0.0000), (0.0000, 0.0000, 0.0000, 1.0000))
EXT_BOQ = (0.0000, 0.9707, -0.2401)
EXT_BOQ_PUNTA, EXT_BOQ_DIR = (0.5454, 0.0372, 0.8335), (0.5977, 0.2401, -0.7650)
EXT_MANG = ((-0.20909, -0.26009, 0.86845), (-0.21967, -0.26818, 0.85780), (-0.22141, -0.27383, 0.85400), (-0.21549, -0.27743, 0.85623), (-0.20308, -0.27943, 0.86370), (-0.18537, -0.28022, 0.87562), (-0.16355, -0.28024, 0.89119), (-0.13879, -0.27990, 0.90959), (-0.11229, -0.27962, 0.93005), (-0.08523, -0.27982, 0.95175), (-0.05878, -0.28091, 0.97391), (-0.03414, -0.28332, 0.99571), (-0.01249, -0.28747, 1.01636), (0.00500, -0.29378, 1.03506), (0.01713, -0.30265, 1.05102), (0.02272, -0.31452, 1.06343), (0.02059, -0.32980, 1.07150))
EXT_MR = ((0.7785, -0.4314, -0.4559, 0.6083), (0.5802, 0.7716, 0.2607, -0.2064), (0.2393, -0.4674, 0.8510, 0.2663), (0.0000, 0.0000, 0.0000, 1.0000))
EXT_ML = ((0.3910, 0.4328, 0.8123, -0.9284), (-0.9203, 0.1972, 0.3379, -0.2310), (-0.0140, -0.8796, 0.4754, 0.6281), (0.0000, 0.0000, 0.0000, 1.0000))
PLUMA_PUNTA, PLUMA_EJE = (0.0054, -0.0223, -0.059), (0.0856, -0.3525, -0.9319)
class Elena1(Mujer):
    cid = "elena_1"; version = 1
    P = {"s": 0.96, "g": 0.86, "an": 0.92}
    piel = "morena"
    colores = dict(chamarra=("mezclilla", (0.27, 0.38, 0.58)), camisa=("tela", (0.92, 0.92, 0.94)), pantalon=("mezclilla", (0.16, 0.23, 0.42)),
                   zapato=("cuero", (0.04, 0.04, 0.045)), pelo=("pelo", (0.03, 0.025, 0.022)), lunar=("liso", (0.14, 0.09, 0.06)))
    mano_L = mano_R = "agarre"
    calzado = dict(alto=True)                                  # botas negras
    estilo = dict(agarre_R=True, agarre_L=False, props_reposo=True, carga="lado", extintor=True)   # el extintor colgando de la manija, a un lado
    anims = {"reposo": ("reposo", g_lista), "ataque": ("chorro",), "ataque_2": ("golpe_extintor",)}
    huesos_extra = [("PropArma", "RightHand", "prop_R0", "prop_R1"), ("PropPluma", "RightHand", "prop_R0", "prop_R1"),
                    ("PropLista", "LeftHand", "prop_L0", "prop_L1"), ("PropPiso", "HumanoidRootPart", "prop_p0", "prop_p1"),
                    ("PropManguera", "RightHand", "prop_R0", "prop_R1"), ("PropValvula", "RightHand", "prop_R0", "prop_R1"),
                    ("PropBoquilla", "LeftHand", "prop_b0", "prop_b1")]
    pasos = ("calzar", "detalles", "vestir_ropa", "peinar", "equipo", "marcar_props")
    def detalles(self, E, J, P): lunar(E, J, P, "R", alto=0.03)          # lunar arriba del ojo derecho
    def prendas(self):
        return [pr.Pantalon("pantalon", t=0.01),                           # jeans primero: la ropa de arriba queda por fuera
                pr.Torso("camisa", t=0.007, hasta="cadera", cuello="redondo"),
                pr.Torso("chamarra", t=0.016, hasta="cadera", cuello="redondo", holgura=0.009),
                pr.Mangas("chamarra", "larga", t=0.015)]
    def pelo(self): return pr.Pelo("coleta")
    def marcar_props(self, E, J, P):
        # puntos para los huesos de los objetos que cambian en reposo (lista, pluma y el arma que deja en el piso)
        for l in ("R", "L"):
            o = np.array(props.marco_agarre(J, l, 0.0).translation)
            J["prop_" + l + "0"] = o; J["prop_" + l + "1"] = o + np.array([0, 0, 0.05])
        J["prop_b0"] = np.array(EXT_BOQ_PUNTA); J["prop_b1"] = J["prop_b0"] + np.array(EXT_BOQ_DIR)*0.05   # punta de la boquilla
        pie = np.array(J["tob_R"]); J["prop_p0"] = np.array([pie[0] - 0.2, pie[1] - 0.1, 0.0]); J["prop_p1"] = J["prop_p0"] + np.array([0, 0, 0.1])
    def accesorios(self, J): return [armas.lentes(J, "plastico_negro", s=0.96), armas.llavero(J, 11), armas.credencial(J)]
    def piso(self, J): return Matrix.Translation(Vector(J["prop_p0"]))
    def armas(self, J):
        F = props.marco_agarre(J, "R", 0.0) @ Matrix(EXT_TK)                          # manija en el puño, tanque abajo
        Fp = self.piso(J) @ Matrix.Translation((0, 0, 0.435)) @ Matrix.Rotation(math.pi, 4, "X")   # parado en el piso
        return [armas.tanque_extintor(F, "PropArma"), armas.manguera_guardada(F, "PropManguera"),
                armas.boquilla(J, "L", EXT_BOQ, "PropBoquilla"), armas.manguera_chorro(EXT_MANG, EXT_MR, EXT_ML, "PropValvula", "PropBoquilla"),
                armas.tanque_extintor(Fp, "PropPiso", "extintor_piso"), armas.manguera_guardada(Fp, "PropPiso")]
    def piezas(self, J):
        return super().piezas(J) + [armas.pluma(J, "R", hueso="PropPluma", punta=PLUMA_PUNTA, eje=PLUMA_EJE),
                                    armas.lista_asistencia(J, "L", hueso="PropLista", local=LISTA_LOCAL)]

class Elena2(Elena1):
    cid = "elena_2"
    def equipo_(self): return [pr.Armadura(s=0.95)]

class Elena3(Elena2):
    cid = "elena_3"
    mano_L = "abierta"
    estilo = dict(agarre_L=False, carga=None, extintor=False)          # con el machete ya no carga el extintor
    anims = {"ataque": ("tajo_diagonal",), "ataque_2": ("tajo_reves",)}
    def armas(self, J):
        acostado = Matrix(((0, 0, 1, 0), (0, -1, 0, 0), (1, 0, 0, 0), (0, 0, 0, 1)))
        return [armas.machete(J, "R", hueso="PropArma"), armas.extintor_hombro(J),
                armas.machete(J, "R", M0=self.piso(J) @ Matrix.Translation((0, 0, 0.012)) @ acostado, hueso="PropPiso")]   # acostado en el piso


# =========================================================================== MATEO
class Mateo1(Hombre):
    cid = "mateo_1"
    P = {"s": 1.12, "g": 1.15, "an": 1.12, "gb": 1.26, "gp": 0.95, "ll": 1.07, "lt": 0.97}     # en forma: brazos fuertes, piernas atléticas y largas
    piel = "morena"
    colores = dict(sudadera=("punto", (0.32, 0.33, 0.35)), pants=("tela", (0.3, 0.3, 0.31), {"sucio": 0.3}),
                   zapato=("cuero", (0.12, 0.12, 0.13)), pelo=("pelo", (0.03, 0.025, 0.025)), cicatriz=("liso", (0.42, 0.24, 0.2)),
                   vendas=("vendas", (0.9, 0.87, 0.8), {"sucio": 0.35}))
    mano_L = mano_R = "puno"
    estilo = dict(pesado=0.6, codo=25, agarre_R=False, v_caminar=1.3)
    anims = {"reposo": ("reposo", g_cruzar), "caminar": ("caminar", None), "ataque": ("punos",), "ataque_2": ("embestida_hombro",)}
    def prendas(self): return [pr.Sudadera("sudadera", bolsa=False, cordones=False), pr.Pantalon("pants", t=0.01)]
    def pelo(self): return pr.Pelo("rapado")
    def detalles(self, E, J, P):
        pr.Vendas().poner(E, J, P)                              # manos vendadas de boxeo
        cicatriz_ojo(E, J, P, "L")
    def accesorios(self, J): return [armas.cadena(J, s=1.12), armas.pulsera(J, "R")]

SIN_BRAZALES = ("brazal_L", "brazal_R", "brazal_realce_L", "brazal_realce_R")
class Mateo2(Mateo1):
    """1.3: la armadura, pero en las muñecas y medio antebrazo lleva vendas en vez de brazales."""
    cid = "mateo_2"
    def detalles(self, E, J, P): cicatriz_ojo(E, J, P, "L")             # las vendas van después de la ropa (encima de la manga)
    def equipo_(self): return [pr.Vendas(antebrazo=0.45), pr.Armadura(s=1.08, falta=SIN_BRAZALES)]

class Mateo3(Mateo2):
    """1.7: la armadura ya golpeada; la mano izquierda herida (sangre y una vuelta de la venda rota) del lado de la
    palma, que él esconde: se ve sobre todo cuando abre o gira la mano en los ataques."""
    cid = "mateo_3"
    def equipo_(self): return [pr.Vendas(antebrazo=0.45, herida="L"), pr.Armadura(s=1.08, dano=0.45, semilla=17, falta=SIN_BRAZALES)]
    mano_R = "agarre"
    estilo = dict(agarre_R=True)
    anims = {"reposo": ("reposo", g_barreta), "caminar": ("caminar", g_barreta), "ataque": ("golpe_dos_manos",)}
    def armas(self, J): return [armas.barreta(J, "R")]

class MateoEntre(Entre, Mateo2):
    """Extra «Entre»: Mateo con la armadura (como en la versión 2) muy dañada, piel gris, ojos rojos y vendas limpias."""
    cid = "mateo_entre"
    colores = dict(vendas=("vendas", (0.96, 0.95, 0.93), {"sucio": 0.0}))
    estilo = dict(temblor=0.25)
    anims = {"ataque": ("punos",), "ataque_2": ("embestida_hombro",)}
    def materiales(self):
        M = super().materiales()
        M["vendas"] = ("vendas", (0.96, 0.95, 0.93), 0.9, {"sucio": 0.0})
        return M
    def equipo_(self):                   # le arrancaron la hombrera izquierda, una placa del brazo y una del abdomen
        return [pr.Vendas(antebrazo=0.45, herida="L"),                   # la herida de la mano sigue ahí
                pr.Armadura(s=1.08, dano=0.8, semilla=1258, falta=("hombrera_L", "lamina_L", "placa_R", "lama_1", "realce_L",
                                                                    "correa_1", "codera_L") + SIN_BRAZALES)]
    def equipo(self, E, J, P):
        super().equipo(E, J, P)
        Jn = {k: np.array(x, float) for k, x in J.items()}
        mut.mordida(E, "cuello", Jn["cuello"] + np.array([-0.045, -0.01, 0.0]), (1, 0.2, 0), seed=31)          # una en el cuello
        mut.mordida(E, "brazo_L", Jn["hombro_L"] + (Jn["codo_L"] - Jn["hombro_L"])*0.3, (-1, 0.1, 0), tam=0.045, seed=32)   # y otra donde ya no hay hombrera


# =========================================================================== SOFÍA
class Sofia1(Mujer):
    cid = "sofia_1"
    P = {"s": 0.947, "g": 0.82, "an": 0.9}
    colores = dict(playera=("tela", (0.2, 0.38, 0.72)), bata=("tela", (0.95, 0.95, 0.94)),
                   jeans=("mezclilla", (0.42, 0.43, 0.45)), zapato=("cuero", (0.55, 0.56, 0.58)), pelo=("pelo", (0.03, 0.025, 0.022)))
    mano_R = "agarre"
    estilo = dict(agarre_R=True, agarre_L=False)
    anims = {"reposo": ("reposo", None), "ataque": ("botiquin",), "ataque_2": ("tajo_reves",), "especial": ("gesto", g_reloj, 3.0)}
    lado_botiquin = "R"
    def bata(self): return pr.Bata("bata", t=0.022, manga="larga", t_manga=0.021, largo=0.4)     # le queda grande y cae suelta desde el pecho
    def prendas(self):
        return [pr.Playera("playera", "corta", 0.008), pr.Pantalon("jeans", t=0.009), self.bata()]   # el pantalón antes: la bata se mide encima
    def pelo(self): return pr.Pelo("suelto")
    def accesorios(self, J): return [armas.reloj(J, "L"), armas.libreta(J), armas.credencial(J, girada=True), armas.pulsera(J, "R")]
    def armas(self, J): return [armas.botiquin(J, self.lado_botiquin)]

SOLO_TORSO = tuple(x + l for x in ("hombrera_", "lamina_", "placa_", "codera_", "brazal_", "brazal_realce_") for l in "LR") + ("bolsas",)
class Sofia2(Sofia1):
    """La armadura va debajo de la bata (más holgada, con escote en V y más abierta al frente para que se vea)."""
    cid = "sofia_2"
    mano_L = "agarre"
    estilo = dict(agarre_L=True)
    anims = {"ataque": ("pinchar",), "ataque_2": ("botiquin",)}
    lado_botiquin = "L"
    def armadura(self): return pr.Armadura(s=0.93, falta=SOLO_TORSO, t=0.011)
    def bata(self): return super().bata().con(cuello="v", abierta=0.075)
    def prendas(self):
        return [pr.Playera("playera", "corta", 0.008), pr.Pantalon("jeans", t=0.009), self.armadura(), self.bata()]
    def armas(self, J): return super().armas(J) + [armas.jeringa(J, "R")]

class SofiaEntre(Entre, Sofia2):
    """Extra «Entre»: Sofía con la armadura (como en la versión 2) apenas dañada, piel gris, ojos rojos, la manga izquierda
    arremangada y las horas escritas en el antebrazo (sin brazal ahí, para que se lean)."""
    cid = "sofia_entre"
    colores = dict(tinta=("liso", (0.05, 0.07, 0.22)))
    mano_L = mano_R = "abierta"
    estilo = dict(agarre_R=False, agarre_L=False, temblor=0.2)
    anims = {"ataque": ("embestida_hombro",), "ataque_2": ("empujon",)}
    def bata(self): return super().bata().con(arremangada_L=0.36)
    def materiales(self):
        M = super().materiales(); M["tinta"] = ("liso", (0.05, 0.07, 0.22), 0.6); return M
    def detalles(self, E, J, P):
        co, mu = np.array(J["codo_L"]), np.array(J["muneca_L"])
        mut.escritura(E, "antebrazo_L", co + (mu - co)*0.42, co + (mu - co)*0.84, (0, 1, 0.25), renglones=4, seed=1258)
    def accesorios(self, J): return [armas.reloj(J, "L"), armas.credencial(J, girada=True), armas.pulsera(J, "R")]
    def armas(self, J): return []
    def armadura(self): return pr.Armadura(s=0.93, dano=0.25, semilla=503, falta=SOLO_TORSO, t=0.011)     # apenas dañada


# =========================================================================== IVÁN
class Ivan1(Hombre):
    cid = "ivan_1"
    P = {"s": 1.004, "g": 0.82, "flaco": 1, "an": 0.92}
    colores = dict(sudadera=("punto", (0.06, 0.06, 0.07)), jeans=("tela", (0.05, 0.05, 0.055)), zapato=("cuero", (0.05, 0.05, 0.05)), pelo=("pelo", (0.03, 0.025, 0.022)))
    calzado = dict(alto=True)
    estilo = dict(joroba=12, agarre_R=False, braceo=0.7)
    anims = {"reposo": ("reposo", g_munecas_amarradas), "caminar": ("caminar", g_munecas_amarradas), "correr": ("correr", g_munecas_amarradas),
             "ataque": ("empujon",), "ataque_2": ("embestida_hombro",)}
    def prendas(self): return [pr.Sudadera("sudadera", holgura=0.012, bolsa=True), pr.Pantalon("jeans", t=0.009)]
    def pelo(self): return pr.Pelo("emo", escalar=True)
    def accesorios(self, J): return [armas.calavera_estampado(J, dy=-0.15), armas.mordida(J, "R")]
    def armas(self, J): return armas.cuerda_munecas(J)

class Ivan2(Ivan1):
    cid = "ivan_2"
    piel = "gris_vampiro"
    mano_R = "agarre"
    estilo = dict(agarre_R=True)
    anims = {"reposo": ("reposo", None), "caminar": ("caminar", None), "correr": ("correr", None), "ataque": ("golpe_arriba",), "ataque_2": ("tajo_reves",)}
    def armas(self, J): return [armas.hacha(J, "R")]


# =========================================================================== FERNANDA
class Fernanda1(Mujer):
    cid = "fernanda_1"
    P = {"s": 0.94, "g": 0.86, "an": 0.9}
    colores = dict(sudadera=("punto", (0.93, 0.93, 0.91)), playera=("tela", (0.7, 0.1, 0.1)), jeans=("tela", (0.05, 0.05, 0.055)),
                   zapato=("cuero", (0.05, 0.05, 0.055)), suela=("goma", (0.92, 0.92, 0.9)), pelo=("pelo", (0.03, 0.025, 0.022)))
    mano_L = "agarre"
    estilo = dict(agarre_L=True, agarre_R=False, joroba=4)
    anims = {"ataque": ("pinchar",), "ataque_2": ("empujon",)}
    def prendas(self): return [pr.Sudadera("sudadera", holgura=0.03, mangas="larga", cordones=True), pr.Pantalon("jeans", t=0.01)]   # dos tallas más grande
    def pelo(self): return pr.Pelo("suelto")
    def accesorios(self, J): return [armas.gato_estampado(J, dy=-0.17, s=0.94), armas.lentes(J, "plastico_negro", s=0.94)]
    def armas(self, J): return [armas.celular(J, "L")]

class Fernanda2(Fernanda1):
    cid = "fernanda_2"
    mano_L, mano_R = "abierta", "agarre"
    estilo = dict(agarre_L=False, agarre_R=True)
    anims = {"ataque": ("estocada",)}
    def armas(self, J): return [armas.cuchillo(J, "R")]


# =========================================================================== ZET
class Zet(Hombre):
    cid = "zet"
    P = {"s": 0.98, "g": 1.05, "panza": 0.5}
    colores = dict(uniforme=("tela", (0.44, 0.46, 0.47)), gorra=("tela", (0.4, 0.42, 0.44)), zapato=("cuero", (0.06, 0.06, 0.06)), pelo=("pelo", (0.75, 0.74, 0.72)))
    mano_L = mano_R = "agarre"
    estilo = dict(joroba=7, agarre_R=True, agarre_L=True, braceo=0.5, v_caminar=1.1)
    anims = {"ataque": ("trapeador",), "ataque_2": ("empujon",)}
    def prendas(self): return [pr.Camisa("uniforme", t=0.012, hasta="cadera", cuello="v"), pr.Pantalon("uniforme", t=0.014)]
    def peinar(self, E, J, P):
        pr.Pelo("corto").poner(E, J, P); pr.Gorra("gorra").poner(E, J, P)
    def detalles(self, E, J, P): barba(E, J, P)
    def armas(self, J): return [armas.trapeador(J, "R"), armas.llavero(J, 9, lado=-1)]


# =========================================================================== ESTUDIANTE
class Estudiante(Hombre):
    cid = "estudiante"
    piel = "media"
    colores = dict(playera=("tela", (0.7, 0.14, 0.16)), jeans=("mezclilla", (0.17, 0.23, 0.36)), zapato=("cuero", (0.92, 0.92, 0.9)), pelo=("pelo", (0.07, 0.05, 0.04)))
    mano_R = "agarre"
    estilo = dict(agarre_R=True)
    anims = {"ataque": ("golpe_arriba",), "ataque_2": ("tajo_reves",)}
    def prendas(self): return [pr.Playera("playera"), pr.Pantalon("jeans", t=0.009)]
    def pelo(self): return pr.Pelo("corto")
    def armas(self, J): return [armas.tubo(J, "R"), armas.mochila(J, color="gris")]


# =========================================================================== SAÚL
class Saul1(Hombre):
    cid = "saul_1"
    P = {"g": 0.84, "flaco": 1, "s": 1.01}
    colores = dict(sudadera=("punto", (0.45, 0.46, 0.47)), jeans=("mezclilla", (0.18, 0.25, 0.42)), zapato=("cuero", (0.9, 0.42, 0.08)), pelo=("pelo", (0.1, 0.07, 0.05)))
    estilo = dict(joroba=8)
    anims = {"ataque": ("empujon",), "ataque_2": ("embestida_hombro",)}
    def prendas(self):
        return [pr.Sudadera("sudadera", capucha="puesta", cordones=False), pr.Capucha("sudadera", sombra=None),   # la cara se ve
                pr.Pantalon("jeans", t=0.008)]
    def detalles(self, E, J, P): pr.Vendas().poner(E, J, P)

class Saul2(Infectada, Saul1):
    cid = "saul_2"
    ojos = dict(hundidos=0.04)
    estilo = dict(joroba=20, brazos_zombi=0.6, temblor=0.7, ladeo=12, v_caminar=1.0)


# =========================================================================== CAMILA
class Camila1(Mujer):
    cid = "camila_1"
    P = {"s": 0.95, "g": 0.86, "an": 0.9}
    piel = "media"
    colores = dict(sueter=("punto", (0.62, 0.55, 0.78)), jeans=("mezclilla", (0.18, 0.22, 0.34)), zapato=("cuero", (0.15, 0.15, 0.16)), pelo=("pelo", (0.03, 0.025, 0.025)))
    mano_L = "agarre"
    anims = {"reposo": ("reposo", g_telefono), "ataque": ("empujon",), "ataque_2": ("botiquin",)}
    def prendas(self): return [pr.Camisa("sueter", t=0.011, hasta="cadera"), pr.Pantalon("jeans", t=0.008)]
    def pelo(self): return pr.Pelo("largo_negro")
    def accesorios(self, J): return [armas.lentes(J, "plastico_negro")]
    def armas(self, J): return [armas.celular(J, "L", gatos=True)]

class Camila2(Infectada, Camila1):
    cid = "camila_2"
    mano_L = "abierta"
    estilo = dict(joroba=16, brazos_zombi=0.7, temblor=0.6, ladeo=-10, v_caminar=1.0)
    def armas(self, J): return []


# =========================================================================== ORTEGA
class Ortega1(Hombre):
    cid = "ortega_1"
    P = {"s": 0.98, "g": 1.02, "panza": 0.7}
    piel = "morena"
    colores = dict(camisa=("tela", (0.9, 0.45, 0.1)), pantalon=("tela", (0.6, 0.53, 0.38)), zapato=("cuero", (0.04, 0.04, 0.045)),
                   pelo=("pelo", (0.62, 0.6, 0.58)), corbata=("tela", (0.45, 0.08, 0.1)))
    anims = {"ataque": ("empujon",), "ataque_2": ("tajo_reves",)}
    def prendas(self): return [pr.Camisa("camisa", t=0.01, hasta="cadera", cuello="alto"), pr.Pantalon("pantalon", t=0.014)]   # camisa por fuera
    def pelo(self): return pr.Pelo("coronilla")
    def detalles(self, E, J, P): bigote(E, J, P)
    def accesorios(self, J): return [armas.lentes(J, "cromo", frente=True)]

class Ortega2(Infectada, Ortega1):
    cid = "ortega_2"
    estilo = dict(joroba=18, brazos_zombi=0.8, temblor=0.8, ladeo=18, v_caminar=1.0)
    def detalles(self, E, J, P):
        Ortega1.detalles(self, E, J, P); Infectada.detalles(self, E, J, P)


# =========================================================================== INFECTADOS ESPECIALES
class Infectado(Hombre):
    piel = "infectada"
    infectado = True
    estilo = dict(joroba=16, brazos_zombi=0.7, temblor=0.7, v_caminar=1.0)
    anims = {"ataque": ("zarpazo",), "ataque_2": ("mordida",)}
    def mutar(self, E, Jn):
        if self.cid in MUTACIONES: MUTACIONES[self.cid](E, Jn)
    def detalles(self, E, J, P):
        Jn = {k: np.array(v, float) for k, v in J.items()}
        self.mutar(E, Jn); mordidas(E, Jn, self.cid)
    def piezas(self, J): return super().piezas(J) + [armas.ojos_rojos(J, self.proporciones().get("s", 1))]

class Comun(Infectado):
    cid = "comun"
    colores = dict(sudadera=("punto", (0.42, 0.14, 0.16)), jeans=("mezclilla", (0.17, 0.22, 0.34)), zapato=("cuero", (0.85, 0.85, 0.82)), pelo=("pelo", (0.08, 0.07, 0.06)))
    calzado = dict(descalzo_R=True)
    estilo = dict(ladeo=32)
    def prendas(self): return [pr.Sudadera("sudadera", cordones=False), pr.Pantalon("jeans", t=0.009)]
    def pelo(self): return pr.Pelo("desgrenado")
    def armas(self, J): return [armas.credencial(J, girada=True), armas.mochila(J, rota=True, color="gris")]

class Corredor(Infectado, Mujer):
    cid = "corredor"
    P = {"g": 0.86, "ll": 1.05, "s": 0.98}
    colores = dict(playera=("tela", (0.15, 0.4, 0.78)), short=("tela", (0.08, 0.08, 0.1)), zapato=("cuero", (0.95, 0.42, 0.1)), pelo=("pelo", (0.2, 0.12, 0.07)))
    def estilo_(self): return dict(joroba=8, brazos_zombi=0.0, temblor=0.4, v_caminar=1.4, v_correr=4.2, braceo=1.3)
    anims = {"ataque": ("embestida",), "ataque_2": ("zarpazo",)}
    def prendas(self): return [pr.Playera("playera", "tirante", 0.006), pr.Pantalon("short", t=0.008, largo="short")]
    def pelo(self): return pr.Pelo("trenza")
    def armas(self, J): return [armas.dorsal(J, "214")]

class DoctoraBata(Infectado, Mujer):
    cid = "bata"
    P = {"g": 0.9, "s": 0.97}
    piel = "infectada2"
    colores = dict(bata=("tela", (0.9, 0.9, 0.88)), quirurgico=("tela", (0.3, 0.45, 0.5)), zapato=("cuero", (0.1, 0.1, 0.1)), pelo=("pelo", (0.3, 0.24, 0.18)))
    estilo = dict(joroba=12)
    anims = {"reposo": ("reposo", g_puerta), "ataque": ("desgarrar",), "ataque_2": ("embestida",)}
    def prendas(self):
        return [pr.Playera("quirurgico", "corta", 0.008), pr.Pantalon("quirurgico", t=0.012),
                pr.Bata("bata", t=0.018, manga="corta", t_manga=0.017, largo=0.36, rota=1.0)]
    def pelo(self): return pr.Pelo("desgrenado")
    def armas(self, J): return [armas.gafete(J)]

class Guardia(Infectado):
    cid = "guardia"
    P = {"s": 1.04, "g": 1.1, "an": 1.06, "panza": 0.4}
    colores = dict(uniforme=("tela", (0.2, 0.25, 0.45)), chaleco=("tela", (0.06, 0.06, 0.07)), pantalon=("tela", (0.13, 0.15, 0.27)), gorra=("tela", (0.12, 0.15, 0.3)),
                   zapato=("cuero", (0.04, 0.04, 0.04)), pelo=("pelo", (0.15, 0.13, 0.12)))
    calzado = dict(alto=True)
    estilo = dict(cojera="R", brazo_roto="R", v_caminar=0.55, v_correr=1.2, joroba=12)
    anims = {"ataque": ("embestida_hombro",), "ataque_2": ("mordida",)}
    def prendas(self): return [pr.Playera("uniforme", "corta", 0.01), pr.Chaleco("chaleco"), pr.Pantalon("pantalon", t=0.013, cinturon="cinturon")]
    def peinar(self, E, J, P):
        pr.Pelo("corto").poner(E, J, P); pr.Gorra("gorra").poner(E, J, P)
    def armas(self, J): return [armas.radio(J), armas.linterna(J), armas.rotulo_espalda(J, "SEGURIDAD", alto=0.03)]

class Eco(Infectado):
    cid = "eco"
    P = {"s": 0.85, "g": 0.84, "an": 0.88}
    piel = "infectada2"
    colores = dict(playera=("tela", (0.5, 0.52, 0.38)), short=("tela", (0.32, 0.28, 0.22)), zapato=("cuero", (0.45, 0.4, 0.35)), pelo=("pelo", (0.1, 0.08, 0.06)))
    estilo = dict(joroba=20)
    anims = {"ataque": ("grito",), "ataque_2": ("mordida",), "especial": ("gesto", g_gritar, 2.0)}
    def prendas(self): return [pr.Playera("playera"), pr.Pantalon("short", t=0.008, largo="rodilla")]
    def pelo(self): return pr.Pelo("desgrenado")
    def armas(self, J): return [armas.bolsa_garganta(J)]

class Caminante(Infectado):
    cid = "caminante"
    P = {"s": 1.04, "g": 1.15}
    colores = dict(sudadera=("punto", (0.36, 0.38, 0.26)), pants=("tela", (0.24, 0.26, 0.2)), zapato=("cuero", (0.18, 0.15, 0.12)), pelo=("pelo", (0.1, 0.09, 0.07)))
    estilo = dict(joroba=22, v_caminar=0.6, v_correr=1.4, paso=0.7)
    anims = {"ataque": ("soplo",), "ataque_2": ("mordida",), "especial": ("gesto", g_nube, 3.0)}
    def prendas(self): return [pr.Sudadera("sudadera", cordones=False), pr.Pantalon("pants", t=0.013)]
    def pelo(self): return pr.Pelo("desgrenado")
    def armas(self, J): return [armas.sacos_gas(J)]

class Gancho(Infectado):
    cid = "gancho"
    P = {"s": 1.05, "g": 0.74, "flaco": 1, "lb": 1.45, "ll": 1.22, "an": 0.92}
    piel = "infectada2"
    colores = dict(playera=("tela", (0.22, 0.22, 0.22)), jeans=("mezclilla", (0.13, 0.13, 0.16)), zapato=("cuero", (0.1, 0.1, 0.1)))
    estilo = dict(joroba=30, brazos_zombi=0.3, paso=1.2)
    anims = {"ataque": ("lanzar_lengua",), "ataque_2": ("zarpazo",), "especial": ("gesto", g_lengua, 1.6)}
    huesos_extra = [("Lengua1", "Head", "lengua0", "lengua1"), ("Lengua2", "UpperTorso", "lengua_n", "lengua2"),     # lengua-bufanda
                    ("Lengua3", "Lengua2", "lengua2", "lengua3"), ("Lengua4", "Lengua3", "lengua3", "lengua4")]
    def prendas(self): return [pr.Playera("playera"), pr.Pantalon("jeans", t=0.007)]
    def armas(self, J): return armas.lengua_gancho(J)[0]

class Crisol(Infectado):
    cid = "crisol"
    P = {"s": 1.02, "g": 1.25, "an": 1.08}
    colores = dict(camisa=("tela", (0.42, 0.38, 0.3)), pants=("tela", (0.22, 0.22, 0.24)), zapato=("cuero", (0.12, 0.12, 0.12)))
    estilo = dict(joroba=6, pesado=1.0, v_caminar=0.8)
    anims = {"ataque": ("escupir_acido",), "ataque_2": ("embestida",)}
    def vestir_ropa(self, E, J, P):
        ropa.torso(E, J, "camisa", t=0.012, hasta="cadera", cuello="v")
        E.elip(np.array(J["cintura"]) + np.array([0, -0.13, 0.03]), (0.13, 0.08, 0.15), tag="piel", k=0.01, prioridad=0.03)   # camisa abierta
        ropa.mangas(E, J, "camisa", "corta", t=0.012)
        ropa.pantalon(E, J, "pants", t=0.016)
    def armas(self, J): return [armas.panza_crisol(J)]

class Alfa(Infectado):
    cid = "alfa"
    P = {"s": 0.93, "g": 0.8, "flaco": 1, "an": 0.9, "lb": 1.14}
    piel = "alfa"
    colores = dict(sudadera=("punto", (0.12, 0.12, 0.13)), jeans=("mezclilla", (0.1, 0.1, 0.12)), zapato=("cuero", (0.06, 0.06, 0.06)))
    calzado = dict(descalzo_R=True)
    def estilo_(self): return dict(joroba=14, ladeo=22, brazos_zombi=0.0, temblor=0.0, v_caminar=0.8, paso=0.85, braceo=0.15, codo=10)
    anims = {"reposo": ("reposo", g_acechar), "ataque": ("gesto", g_ordenar, 1.6), "ataque_2": ("gesto", g_contar, 3.0), "especial": ("gesto", g_senalar, 2.0)}
    huesos_extra = [(f"RightDedo{i}", "RightHand", f"dedo_R{i}_a", f"dedo_R{i}_b") for i in range(5)]
    def prendas(self): return [pr.Sudadera("sudadera", capucha="puesta", cordones=False), pr.Capucha("sudadera"), pr.Pantalon("jeans", t=0.008)]
    def vestir_ropa(self, E, J, P):
        super().vestir_ropa(E, J, P)
        # crecimientos de biomasa que rompen la sudadera por la espalda y un hombro
        import math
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
    def armas(self, J): return [armas.ojos_rojos(J, 0.93, tam=1.45)]


ELENCO = [Josh1, Josh2, Josh3, Vale1, Vale2, Elena1, Elena2, Elena3, Mateo1, Mateo2, Mateo3, Sofia1, Sofia2, MateoEntre, SofiaEntre,
          Ivan1, Ivan2, Fernanda1, Fernanda2, Zet, Estudiante, Saul1, Saul2, Camila1, Camila2, Ortega1, Ortega2,
          Comun, Corredor, DoctoraBata, Guardia, Eco, Caminante, Gancho, Crisol, Alfa]


def construir_elenco():
    return {k.cid: k().receta() for k in ELENCO}


def quienes_usan(clase):
    """Los personajes que llevan una prenda (por ejemplo pr.Bata) o que heredan de una clase (por ejemplo Mateo1).
    Sirve para volver a construir solo los modelos que cambian."""
    out = []
    for k in ELENCO:
        if isinstance(clase, type) and issubclass(k, clase): out.append(k.cid); continue
        try:
            if any(isinstance(p, clase) for p in k().todas_las_prendas()): out.append(k.cid)
        except TypeError:
            pass
    return out
