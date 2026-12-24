"""El elenco de Día Cero sobre los maniquíes nuevos. Cada versión es hija de la anterior y solo escribe lo que cambia."""
import math
import numpy as np
from mathutils import Matrix, Vector
import persona as P, prendas as R, calzado as Z, peinados as PN, objetos as O
from rostros import *
from tela import s01
from gestos import *
import momentos as MO

# =========================================================================== JOSH
class Josh1(P.Hombre):
    cid = "josh_1"; alto = 1.78; Cara = CaraJosh; tono = "clara"; zonas = {"brazos": .97, "pecho": .98}
    pinta_cara = dict(lunares=[(9, -27, 1.5)], cejas=dict(grueso=.0060, alto=.0158, base=.68, color=(.070, .055, .050)), labios=(.78, .50, .46))
    peinado = PN.LacioCorto()
    mano_R = "agarre"
    estilo = dict(agarre_R=True, agarre_L=False, guardar=("PropArma", "PropFunda"))
    anims = {"ataque": ("golpe_arriba",), "ataque_2": ("tajo_reves",), "especial": ("gesto", g_auricular, 2.6), "contar": (MO.Contar(),), "respirar": (MO.RespirarContando(),)}
    def ropa(self): return [Z.Tenis(), R.Pantalon(color=(.17, .21, .32)), R.Playera(color=(.90, .90, .88), mat="punto", interior=True, manga=.25, largo=.12, cuello=dict(radio=.008, baja=.004)), R.ConCapucha(color=(.13, .29, .62))]
    def arma(self): return O.tubo_acero()
    def objetos(self): return [O.lentes(self), O.auricular(self), O.mochila(self)] + self.armas()
    def armas(self): return [O.arma(O.en(self.arma(), self.puño("R", .30)), "PropArma"), O.en(self.arma(), self.funda(), "PropFunda")]
    def funda(self):
        """el arma guardada: colgada de la cadera derecha, apuntando al piso, por fuera de la ropa"""
        S = O.superficie_tronco(self); z = self.J["cad_R"][2] + .07; x = min([r[0][0] for y in np.linspace(-.08, .08, 7) for r in [O.pega_a(S, (0, y, z), (-1, 0, 0))] if r] or [-.18]); self.p_funda = np.array([x - .022, .015, z]); return Matrix.Translation(self.p_funda) @ Matrix.Rotation(math.pi, 4, "X")
    def huesos_extra(self): o = np.array(self.agarre["R"].translation); f = self.p_funda; return [("PropArma", "RightHand", o, o + (0, 0, .05)), ("PropFunda", "LowerTorso", f, f - (0, 0, .05))]
class Josh2(Josh1):
    cid = "josh_2"; mano_L = "agarre"; estilo = dict(agarre_L=True); anims = {"ataque": ("tajo_diagonal",), "ataque_2": ("empujar_rematar",), "respirar": (MO.RespirarContando(False),)}
    def arma(self): return O.guillotina()
    def armas(self): return super().armas() + [O.arma(O.en(O.tubo_acero(), self.puño("L", .35)), "LeftHand")]
class Josh3(Josh2):
    cid = "josh_3"
    def ropa(self): return super().ropa() + [R.Chaleco(largo=-.055)]
    def objetos(self): return super().objetos() + [O.armadura(self, dano=.45, rayones=True)]


def panza(V, J, W, cuanto=.05, alto=.02):
    """barriga: empuja hacia enfrente (y poquito a los lados) lo que queda entre el pecho y la cadera"""
    z = J["cintura"][2] + alto; t = W[:, 0] + W[:, 1]; g = np.exp(-((V[:, 2] - z)/.115)**2)*np.clip(t, 0, 1); y0 = J["cintura"][1]; f = np.clip((y0 - V[:, 1])/.10, -.25, 1); V = V.copy(); V[:, 1] -= cuanto*g*np.clip(f, 0, 1); V[:, 0] *= 1 + 1.1*cuanto*g; return V

# =========================================================================== VALE
class Vale1(P.Mujer):
    cid = "vale_1"; alto = 1.72; Cara = CaraVale; tono = "rosada"; zonas = {"piernas": 1.03, "brazos": 1.04}
    ojos = dict(tipo="normal", iris=(.40, .47, .40)); color_cejas = (.24, .15, .095)
    pinta_cara = dict(pecas=.60, cejas=dict(grueso=.0036, arco=.0040, inclina=.0020, color=(.25, .16, .105)), labios=(.80, .46, .43))
    peinado = PN.ColaConMechones(color=(.37, .235, .150), punta=(.47, .315, .205))
    estilo = dict(agarre_R=False, v_correr=3.6, braceo=1.15)
    anims = {"ataque": ("patada_frontal",), "ataque_2": ("patada_lateral",), "saltar": (MO.SaltarBanca(),), "cansada": (MO.Cansada(),)}
    NAR = (.93, .43, .09)
    def ropa(self): return [Z.Tenis(color=(.80, .79, .75), sucio=.55, franja=self.NAR), R.Pantalon(color=(.085, .085, .095), mat="lisa", vaquero=False, franja=self.NAR, suelta=.017, ajuste=((0, 1.), (.5, 1.15), (1, 1.4), (1.6, 1.8), (2.1, 1.9)), tela="algodon"), R.Playera(color=self.NAR, mat="punto", largo=.02)]
class Vale2(Vale1):
    cid = "vale_2"; mano_R = "agarre"; mugre = .10
    estilo = dict(agarre_R=True); anims = {"solo": True, "reposo": ("reposo", None), "caminar": ("caminar",), "trotar": ("trotar",), "correr": ("correr",), "ataque": ("disparar",), "ataque_2": ("patada_lateral",), "recargar": (MO.Recargar(),)}
    def ropa(self): return super().ropa() + [R.Chaleco(largo=-.05)]
    def objetos(self): return [O.armadura(self, sin=("espalda",)), O.arma(O.en(O.ballesta(), self.puño("R", 1.) @ Matrix.Rotation(0, 4, "Z")), "RightHand"), O.estuche_lapices(self), O.varillas(self)]


# =========================================================================== ELENA
class Elena1(P.Mujer):
    cid = "elena_1"; alto = 1.68; Cara = CaraElena; tono = "morena_clara"
    pinta_cara = dict(lunares=[(-7, 33.5, 1.5)], cejas=dict(grueso=.0040, inclina=.0014, color=(.085, .062, .055)), labios=(.72, .38, .36))
    peinado = PN.ColaChinaConRizos()
    mano_L = mano_R = "agarre"
    estilo = dict(agarre_R=True, agarre_L=False, props_reposo=True, carga="lado", extintor=True)
    anims = {"reposo": ("reposo", g_lista), "ataque": ("chorro",), "ataque_2": ("golpe_extintor",), "llaves": (MO.ProbarLlaves(),)}
    def ropa(self): return [Z.Bota(), R.Pantalon(color=(.20, .28, .46)), R.Playera(color=(.90, .90, .91), mat="punto", interior=True, suelta=.008, manga=.3, largo=.10), R.Chamarra(color=(.33, .43, .60))]
    def llaves(self):
        """el llavero de la cintura y el mismo en la mano (solo se ve cuando prueba llaves)"""
        L = O.llavero(self, 13, llavero_rojo=True); [p.update(hueso="PropCinto") for p in L]; self.p_cinto = np.mean([p["V"].mean(0) for p in L], 0); return [L, O.en(O.manojo(13), self.puño("R", .95), "PropLlaves"), O.credencial(self, "ELENA", "JEFA DE GRUPO", baja=.22, ancho=.058, nuca=False)]
    HOJA = ((-.1338, .9167, -.3765, .0708), (-.3931, .2997, .8693, .0361), (.9097, .2643, .3203, .0404), (0, 0, 0, 1))      # la hoja en el puño izquierdo: en la pose de anotar queda de cara a ella
    PLUMA = (.0856, -.3525, -.9319)
    def lista_y_pluma(self):
        """la hoja va en la izquierda; la pluma se acomoda en la derecha para que la punta caiga sobre los renglones mientras escribe"""
        import gestos as g
        H = self.agarre["L"] @ Matrix(self.HOJA); ts = [t for t in np.linspace(.05, .53, 25) if t < .24 or t > .34]; K = self.momentos("reposo", ts); Q = []
        for t, m in zip(ts, K):
            k = next(i for i in range(len(g._GUION) - 1) if g._GUION[i][0] <= t <= g._GUION[i + 1][0]); a, b = g._GUION[k], g._GUION[k + 1]; f = (t - a[0])/(b[0] - a[0]); f = f*f*(3 - 2*f); Q.append(m["RightHand"].inverted() @ m["LeftHand"] @ H @ Vector((.0015 + a[3] + (b[3] - a[3])*f, a[1] + (b[1] - a[1])*f, a[2] + (b[2] - a[2])*f)))
        p = sum(Q, Vector((0, 0, 0)))/len(Q); self.error_pluma = max((q - p).length for q in Q); d = (self.agarre["R"].to_3x3() @ Vector(self.PLUMA)).normalized(); return O.en(O.hoja_lista(), H, "PropLista") + O.en(O.pluma(), Matrix.Translation(p) @ d.to_track_quat("Z", "Y").to_matrix().to_4x4(), "PropPluma")
    def piso(self): p = self.J["tob_R"]; return Vector((p[0] - .22, p[1] - .06, 0))
    def equipo(self):
        c, r = self.momentos("caminar", [.25])[0], self.momentos("ataque", [.5])[0]; oR, oL = self.agarre["R"].translation, self.agarre["L"].translation; pu = (c["RightHand"].to_3x3() @ self.agarre["R"].to_3x3().col[2]); pu.z = 0; pu.normalize(); y = -pu; z = Vector((0, 0, 1)); x = y.cross(z); T_ = c["RightHand"].inverted() @ (Matrix.Translation(c["RightHand"] @ oR) @ Matrix((x, y, z)).transposed().to_4x4()); F = Vector((.05, -1, -.10)).normalized(); w = r["LeftHand"] @ oL; B = r["LeftHand"].inverted() @ (Matrix.Translation(w) @ F.to_track_quat("Z", "Y").to_matrix().to_4x4() @ Matrix.Translation((0, 0, .070)))
        va = r["RightHand"] @ T_ @ O.SALIDA_VALVULA; dv = (r["RightHand"] @ T_).to_3x3() @ Vector((0, 1, 0)); self.b0 = np.array(B.translation); self.b1 = self.b0 + np.array(B.to_3x3().col[2])*.05; P0 = Matrix.Translation(self.piso() + Vector((0, 0, .427))); return [O.arma(O.en(O.extintor(), T_), "PropArma"), O.en(O.manguera_guardada(), T_, "PropManguera"), O.en(O.boquilla(), B, "PropBoquilla"), O.manguera_de_chorro(r["RightHand"], r["LeftHand"], va, w - F*.028, dv, F, ("PropValvula", "PropBoquilla")), O.en(O.extintor() + O.manguera_guardada(), P0, "PropPiso")]
    def objetos(self): return [O.lentes(self, "cuadrados", (.06, .06, .065), False)] + self.llaves() + self.equipo() + [self.lista_y_pluma()]
    def huesos_extra(self):
        R_, L_, p = np.array(self.agarre["R"].translation), np.array(self.agarre["L"].translation), np.array(self.piso()); a = np.array([0, 0, .05]); b0, b1 = getattr(self, "b0", L_), getattr(self, "b1", L_ + a); return [(n, "RightHand", R_, R_ + a) for n in ("PropArma", "PropPluma", "PropManguera", "PropValvula", "PropLlaves")] + [("PropCinto", "LowerTorso", self.p_cinto, self.p_cinto + a), ("PropLista", "LeftHand", L_, L_ + a), ("PropPiso", "HumanoidRootPart", p, p + a*2), ("PropBoquilla", "LeftHand", b0, b1)]
class Elena2(Elena1):
    cid = "elena_2"; mugre = .10
    def ropa(self): return super().ropa() + [R.Chaleco(largo=-.05)]
    def objetos(self): return super().objetos() + [O.armadura(self)]
class Elena3(Elena2):
    cid = "elena_3"; mano_L = "suelta"; mugre = .22
    estilo = dict(agarre_L=False, carga=None, extintor=False)
    anims = {"ataque": ("tajo_diagonal",), "ataque_2": ("tajo_reves",)}
    def equipo(self): return [O.arma(O.en(O.machete(), self.puño("R", .2)), "PropArma"), O.extintor_espalda(self), O.en(O.machete(), Matrix.Translation(self.piso() + Vector((0, 0, .014))) @ Matrix.Rotation(math.pi/2, 4, "Y") @ Matrix.Rotation(math.pi/2, 4, "Z"), "PropPiso")]


# =========================================================================== MATEO
class Mateo1(P.Hombre):
    cid = "mateo_1"; alto = 1.96; Cara = CaraMateo; tono = "morena"; zonas = {"hombros": 1.09, "brazos": 1.24, "pecho": 1.12, "cintura": 1.06, "piernas": 1.10, "cuello": 1.16, "manos": 1.06}
    pinta_cara = dict(cejas=dict(grueso=.0060, alto=.0152, color=(.060, .046, .043)), barba=dict(color=(.095, .072, .062), fuerza=.80, recortada=True), cicatrices=[dict(p=[(-11 + 9*i, 31 - 3*i), (-8 + 8.4*i, 12), (-6 + 8*i, -9), (-3 + 7.5*i, -27 + 4*i)], ancho=(.0014, .0019, .0013)[i]) for i in range(3)])
    peinado = PN.Militar()
    mano_L = mano_R = "puno"
    estilo = dict(pesado=.6, codo=25, agarre_R=False, v_caminar=1.3)
    anims = {"reposo": ("reposo", g_cruzar), "ataque": ("punos",), "ataque_2": ("embestida_hombro",), "agitado": (MO.Agitado(),)}
    GRIS = (.43, .44, .46)
    def sudadera(self, **k): return R.ConCapucha(color=self.GRIS, bolsa=False, cordones=False, suelta=.022, agujeros=[(lambda c: c.J["hombro_R"] + np.array([-.030, -.045, -.015]), .046, 5)], **k)
    def vendas(self, a=1.62, sangre=1.): return [R.Cascaron(cond=R.tramo_brazo(l, a, 2.62), vueltas=17, sangre=[(np.array(self.J["dedos_" + l]) + np.array([0, -.02, .045]), .036, sangre)]) for l in "LR"]
    def ropa(self): return [Z.Tenis(color=(.13, .13, .14), color_suela=(.80, .80, .78), color_agujeta=(.75, .75, .75)), R.Pantalon(color=(.40, .40, .41), mat="felpa", vaquero=False, suelta=.017, tela="algodon")] + self.vendas() + [self.sudadera()]
    def objetos(self): return [O.cadena(self), O.pulsera(self, "R", t=.80)]
class Mateo2(Mateo1):
    cid = "mateo_2"; mugre = .10
    SIN = tuple(x + l for x in ("brazal_", "brazal2_") for l in "LR")
    def ropa(self): v = self.vendas(1.45); return super().ropa()[:2] + v + [self.sudadera(manga=1.50), R.Chaleco(largo=-.05)]
    def objetos(self): return [O.pulsera(self, "R", t=.80), O.armadura(self, sin=self.SIN)]
class Mateo3(Mateo2):
    cid = "mateo_3"; mugre = .30; mano_R = "agarre"; estilo = dict(agarre_R=True)
    anims = {"reposo": ("reposo", g_barreta), "caminar": ("caminar", g_barreta), "ataque": ("golpe_dos_manos",)}
    def vendas(self, a=1.45, sangre=1.): v = super().vendas(a, 1.); v[0].sangre = [(np.array(self.J["muneca_L"]) + np.array([-.03, 0, -.03]), .062, 1.), (np.array(self.J["dedos_L"]) + np.array([-.02, 0, .05]), .05, 1.)]; return v
    def objetos(self): return [O.pulsera(self, "R", t=.80), O.armadura(self, sin=self.SIN, dano=.85), O.arma(O.en(O.barreta(), self.puño("R", .3)), "RightHand")]


# =========================================================================== SOFÍA
class Sofia1(P.Mujer):
    cid = "sofia_1"; alto = 1.66; Cara = CaraSofia; tono = "clara"; zonas = {"brazos": .95}
    peinado = PN.BobFleco(volumen=.95); pinta_cara = dict(chapas=1.15, cejas=dict(grueso=.0033, arco=.0026, color=(.10, .08, .075)), labios=(.82, .46, .45))
    mano_R = "agarre"
    estilo = dict(agarre_R=True, agarre_L=False)
    anims = {"ataque": ("botiquin",), "ataque_2": ("tajo_reves",), "especial": ("gesto", g_reloj, 3.0), "atender": (MO.DeRodillas(),)}
    lado_botiquin = "R"
    def bata(self, **k): return R.Bata(**k)
    def base_(self): return [Z.Tenis(color=(.56, .57, .59)), R.Pantalon(color=(.44, .45, .48)), R.Playera(color=(.20, .37, .66), mat="punto", largo=.03, suelta=.010)]
    def ropa(self): return self.base_() + [self.bata()]
    def botiquin(self): return O.arma(O.en(O.botiquin(), self.cuelga(self.lado_botiquin)), {"L": "LeftHand", "R": "RightHand"}[self.lado_botiquin])
    def objetos(self): return [O.reloj(self, "L", t=.975), O.pulsera(self, "R", t=.985), O.libreta(self), O.credencial(self, "SOFIA", "LABORATORIO", girada=True, baja=.24), self.botiquin()]
class Sofia2(Sofia1):
    cid = "sofia_2"; mano_L = "agarre"; mano_R = "agarre"; lado_botiquin = "L"; mugre = .12
    estilo = dict(agarre_L=True); anims = {"ataque": ("pinchar",), "ataque_2": ("botiquin",)}
    def ropa(self): return self.base_() + [R.Chaleco(largo=-.05), self.bata(abierta=(.055, .12))]
    def objetos(self): return super().objetos() + [O.arma(O.en(O.jeringa(), self.puño("R", -.35)), "RightHand")]


# =========================================================================== IVÁN
import dibujos as D
class Ivan0(P.Hombre):
    """antes de la mordida: el que nunca hablaba"""
    cid = "ivan_0"; alto = 1.76; Cara = CaraIvan; tono = "clara"; zonas = {"brazos": .88, "piernas": .92, "pecho": .93, "cintura": .92, "hombros": .96}
    pinta_cara = dict(ojera=.9, cejas=dict(grueso=.0050))
    peinado = PN.TapaCara()
    estilo = dict(joroba=12, agarre_R=False, braceo=.7)
    anims = {"ataque": ("empujon",), "ataque_2": ("embestida_hombro",), "aguantar": (MO.AguantarPuerta(),)}
    def venda(self): return []
    def ropa(self): return [Z.Bota(), R.Pantalon(color=(.085, .085, .095), suelta=.008, gastado=.35)] + self.venda() + [R.ConCapucha(color=(.105, .105, .115), suelta=.033, bolsa=True, estampado=[(D.calavera(), -.020, .230, "frente")])]
class Ivan1(Ivan0):
    """mordido: la venda en el antebrazo, las muñecas amarradas y la fiebre"""
    cid = "ivan_1"
    anims = {"reposo": ("reposo", g_munecas_amarradas), "caminar": ("caminar", g_munecas_amarradas), "trotar": ("trotar", g_munecas_amarradas), "correr": ("correr", g_munecas_amarradas), "fiebre": (MO.ConFiebre(),), "aguantar": None}
    def venda(self): return [R.Cascaron(cond=R.tramo_brazo("R", 1.35, 2.35), vueltas=13, sangre=[(np.array(self.J["muneca_R"]) + np.array([.0, -.02, .03]), .045, 1.)])]
    def objetos(self): return [O.cuerda_munecas(self)]
class Ivan2(Ivan1):
    cid = "ivan_2"; tono = "gris"; mano_R = "agarre"; mugre = .25; ojos = dict(tipo="normal", iris=(.30, .22, .17), irritado=1.); pinta_cara = dict(ojera=1.6, rubor=.2, labios=(.55, .42, .42))
    estilo = dict(agarre_R=True)
    anims = {"reposo": ("reposo", None), "caminar": ("caminar", None), "trotar": ("trotar", None), "correr": ("correr", None), "ataque": ("golpe_arriba",), "ataque_2": ("tajo_reves",), "fiebre": None}
    def objetos(self): return [O.arma(O.en(O.hacha(), self.puño("R", .35)), "RightHand")]


# =========================================================================== FERNANDA
class Fernanda1(P.Mujer):
    cid = "fernanda_1"; alto = 1.65; Cara = CaraFernanda; tono = "clara"
    peinado = PN.BobCortina(); pinta_cara = dict(chapas=1.25, cejas=dict(grueso=.0046, arco=.0030, inclina=-.0010, alto=.0200, base=.72, color=(.070, .056, .054)), labios=(.82, .44, .44))
    mano_L = "telefono"
    estilo = dict(agarre_L=True, agarre_R=False, joroba=4)
    anims = {"ataque": ("pinchar",), "ataque_2": ("empujon",), "esquina": (MO.EnLaEsquina(),)}
    def ropa(self): return [Z.Tenis(color=(.09, .09, .10), color_suela=(.90, .90, .88), color_agujeta=(.92, .92, .92)), R.Pantalon(color=(.085, .085, .095), mat="felpa", vaquero=False, suelta=.016, tela="algodon"), R.Playera(color=(.64, .09, .09), mat="punto", interior=True, manga=.25, largo=.10, cuello=dict(radio=.009, baja=.004)), R.ConCapucha(color=(.88, .88, .86), suelta=.038, cierre=.085, manga=2.03, puno=.05, largo=-.005, bolsa=False, estampado=[(D.gato(), -.085, .150, "frente")])]
    def objetos(self): return [self.lentes(), O.en(O.celular(), self.puño("L", .55, (.022, 0, .035)), "LeftHand")]
    def lentes(self): return O.lentes(self, "suaves", (.075, .068, .072), True, grueso=.00135)
class Fernanda2(Fernanda1):
    cid = "fernanda_2"; mano_L, mano_R = "suelta", "agarre"; mugre = .22
    estilo = dict(agarre_L=False, agarre_R=True); anims = {"solo": True, "reposo": ("reposo", None), "caminar": ("caminar",), "trotar": ("trotar",), "correr": ("correr",), "ataque": ("estocada",), "ataque_2": ("empujon",)}
    def objetos(self): return [self.lentes(), O.arma(O.en(O.cuchillo(), self.puño("R", .3)), "RightHand")]


# =========================================================================== MAURICIO, su hermano
class Mauricio(P.Hombre):
    """la gorra que siempre traía al revés, hecha bolita en la mano"""
    cid = "mauricio"; alto = 1.80; Cara = CaraMauricio; tono = "clara"; zonas = {"brazos": .93, "piernas": .95, "pecho": .95, "cintura": .95}
    pinta_cara = dict(cejas=dict(grueso=.0052, inclina=-.0026), chapas=.6); peinado = PN.Cortinas(); mano_R = "agarre"
    estilo = dict(agarre_R=True, joroba=3)
    anims = {"reposo": (MO.EstrujarGorra(),), "ataque": ("empujon",), "ataque_2": ("tajo_reves",), "hablar": (MO.HablarRapido(),)}
    def ropa(self): return [Z.Tenis(color=(.085, .085, .095), color_suela=(.90, .90, .88), color_agujeta=(.14, .14, .15)), R.Pantalon(color=(.86, .86, .85), mat="felpa", vaquero=False, suelta=.016, tela="algodon"), R.Playera(color=(.68, .10, .10), mat="punto", largo=.03, suelta=.014)]
    def objetos(self): return [O.mochila(self, (.15, .19, .30), vivos=(.09, .11, .17)), O.arma(O.en(O.gorra_bolita(), self.puño("R", .10)), "RightHand")]


# =========================================================================== ZET
class Zet(P.Hombre):
    cid = "zet"; alto = 1.64; Cara = CaraZet; tono = "clara"; zonas = {"cintura": 1.10, "pecho": 1.04}
    pinta_cara = dict(arrugas=1., cejas=dict(color=(.62, .61, .59), grueso=.0075), barba=dict(color=(.60, .59, .57), fuerza=.55), rubor=.9)
    CANAS = (.50, .49, .47); color_cejas = (.62, .61, .59)
    peinado = PN.BajoGorra()
    mano_L = mano_R = "agarre"
    estilo = dict(joroba=7, agarre_R=True, agarre_L=True, braceo=.5, v_caminar=1.1)
    anims = {"ataque": ("trapeador",), "ataque_2": ("empujon",)}
    def deforma(self, V, J, W, n): return panza(V, J, W, .045), J, W
    def vello(self): return [PN.Barba(self.boca_z, color=self.CANAS)]
    def ropa(self): return [Z.Bota(color=(.12, .10, .09)), R.Pantalon(color=(.36, .38, .41), mat="lona", vaquero=False, suelta=.016, tiro=.01), R.Camisa(color=(.47, .50, .53), manga=1.55, largo=-.02, puno=.045, suelta=.018)]
    def objetos(self): return [O.gorra(self, (.42, .45, .48), "plana", .014), O.llavero(self, 11, -1), O.arma(O.en(O.trapeador(), self.puño("R", .72)), "RightHand")]


# =========================================================================== ESTUDIANTE, SAÚL, CAMILA, ORTEGA
class Estudiante(P.Hombre):
    cid = "estudiante"; alto = 1.74; Cara = CaraEstudiante; tono = "morena_clara"
    peinado = PN.LowTaper(color=PN.CASTAÑO_OSCURO)
    mano_R = "agarre"; estilo = dict(agarre_R=True); anims = {"ataque": ("golpe_arriba",), "ataque_2": ("tajo_reves",)}
    def ropa(self): return [Z.Tenis(), R.Pantalon(color=(.20, .26, .40)), R.Playera(color=(.62, .13, .15), mat="punto")]
    def objetos(self): return [O.mochila(self, (.33, .34, .36), vivos=(.20, .20, .21)), O.arma(O.en(O.tubo_acero(), self.puño("R", .3)), "RightHand")]

class Saul1(P.Hombre):
    cid = "saul_1"; alto = 1.77; Cara = CaraSaul; tono = "media"; zonas = {"brazos": .90, "piernas": .93, "pecho": .95, "cintura": .94}
    pinta_cara = dict(barba=dict(color=(.10, .08, .07), fuerza=.22))
    peinado = PN.BajoCapucha(color=(.20, .155, .135))
    estilo = dict(joroba=8); anims = {"ataque": ("empujon",), "ataque_2": ("embestida_hombro",), "hombro": (MO.TaparseElHombro(),)}
    ROJAS = True
    def sudadera(self, **k): return R.CapuchaPuesta(color=(.52, .53, .55), rayas_hombro=(.72, .08, .07), **k)
    def ropa(self): return [Z.Tenis(color=(.92, .44, .10)), R.Pantalon(color=(.20, .28, .46), suelta=.009)] + [R.Cascaron(cond=R.tramo_brazo(l, 1.75, 2.5), vueltas=15) for l in "LR"] + [self.sudadera()]

class Camila1(P.Mujer):
    cid = "camila_1"; alto = 1.67; Cara = CaraCamila; tono = "morena"
    pinta_cara = dict(cejas=dict(arco=.0042, inclina=.0020)); peinado = PN.LargoLacio(x_raya=.014, cara=((36, 49, 50, 46, 42, 42, 44), (50, 54, 54, 56, 56, 54, 52)), frente=(-89, -82, -66, -74, -117, -140, -140))
    mano_L = "telefono"; anims = {"reposo": ("reposo", g_telefono), "ataque": ("empujon",), "ataque_2": ("botiquin",), "lentes": (MO.AcomodarseLentes(),)}
    def sueter(self, **k): return R.Sudadera(color=(.62, .54, .76), mat="felpa", largo=.03, suelta=.020, cuello=dict(radio=.018, baja=.012), **k)
    def ropa(self): return [Z.Tenis(color=(.16, .16, .17), color_suela=(.88, .88, .86)), R.Pantalon(color=(.21, .26, .40)), self.sueter()]
    def objetos(self): return [O.lentes(self, "redondos", (.09, .08, .08), True, grueso=.0014), O.en(O.celular(True), self.puño("L", .55, (.022, 0, .035)), "LeftHand")]

class Ortega1(P.Hombre):
    cid = "ortega_1"; alto = 1.72; Cara = CaraOrtega; tono = "morena"; zonas = {"cintura": 1.16, "pecho": 1.06, "cadera": 1.06, "brazos": 1.04}
    CANAS = (.54, .53, .51); color_cejas = (.36, .35, .34); pinta_cara = dict(arrugas=.8, cejas=dict(grueso=.0062), barba=dict(color=(.40, .38, .36), fuerza=.18))
    peinado = PN.Herradura(color=(.56, .55, .53))
    anims = {"ataque": ("empujon",), "ataque_2": ("tajo_reves",), "pizarron": (MO.Pizarron(),)}
    def deforma(self, V, J, W, n): return panza(V, J, W, .080, .0), J, W
    def vello(self): return [PN.Bigote(self.boca_z, color=self.CANAS)]
    def camisa(self, **k): return R.Camisa(color=(.84, .42, .11), manga=1.94, largo=-.01, suelta=.014, **k)
    def ropa(self): return [Z.Vestir(), R.Pantalon(color=(.62, .54, .39), mat="lisa", vaquero=False, suelta=.015, tela="algodon", tiro=.0), self.camisa()]
    def objetos(self): return [O.lentes(self, "ovalados", (.72, .68, .55), True)]


ELENCO = {k.cid: k for k in list(globals().values()) if isinstance(k, type) and issubclass(k, P.Persona) and k.cid}
import infectados                                            # noqa: agrega a los infectados y a sus versiones de antes
