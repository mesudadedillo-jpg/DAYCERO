"""Los infectados y cómo eran antes.

Cada uno se escribe primero como persona (ComunAntes, GuardiaAntes…) y su versión infectada es hija de esa persona más la clase
Infectado, que trae lo común: piel gris con venas negras, ojos, garras, quijada que mastica, mordidas, mugre, sangre y ropa rota."""
import momentos as MO
import math, os
import numpy as np
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree
import elenco as E, persona as P, prendas as R, calzado as Z, peinados as PN, objetos as O, mutaciones as MU
from rostros import *
from tela import s01
from gestos import *

J2 = 2*math.pi
def pulso(t, c, a): return math.exp(-((t - c)/a)**2)

# --------------------------------------------------------------------------- rotos de la ropa por lugar del cuerpo
def _rotos(self, c):
    """como en Prenda, pero el centro también puede ser (articulación, articulación, qué tanto, dirección): se busca sobre el cuerpo"""
    A = getattr(c, "bvh_", None)
    if A is None: A = c.bvh_ = BVHTree.FromPolygons([Vector(v) for v in c.B], [list(map(int, f)) for f in c.BF])
    L = []
    for cen, r, se in self.agujeros:
        if isinstance(cen, tuple) and isinstance(cen[0], str):
            a, b, t, d = cen; o = c.J[a]*(1 - t) + c.J[b]*t; d = np.asarray(d, float)/np.linalg.norm(d); h = A.ray_cast(Vector(o + d*.35), Vector(-d), .35); p0 = np.array(h[0]) + d*.014 if h[0] is not None else o + d*.10
        else: p0 = np.asarray(cen(c) if callable(cen) else cen, float)
        fa = np.random.default_rng(se).uniform(0, 6.28, 4)
        def f(P_, p0=p0, r=r, fa=fa): q = P_ - p0; a = np.arctan2(q[:, 2], q[:, 0] + q[:, 1]*.7); return r*(1 + .24*np.sin(3*a + fa[0]) + .18*np.sin(5*a + fa[1]) + .11*np.sin(9*a + fa[2]) + .06*np.sin(17*a + fa[3])) - np.linalg.norm(q, axis=1)
        L.append(f)
    return L
R.Prenda.rotos = _rotos

# --------------------------------------------------------------------------- cambios de cuerpo
def alarga_brazos(per, V, J, W, brazo=1.15, ante=1.2, mano=1.12):
    """brazos más largos: se estira cada hueso y todo lo que cuelga de él se recorre; las manos además crecen"""
    V, J = V.copy(), {k: np.array(v, float) for k, v in J.items()}
    for l, X in (("L", "Left"), ("R", "Right")):
        h, c, m = J["hombro_" + l], J["codo_" + l], J["muneca_" + l]; u, v = c - h, m - c; lu, lv = np.linalg.norm(u), np.linalg.norm(v); u, v = u/lu, v/lv; i = [per.HUESOS.index(X + n) for n in ("UpperArm", "LowerArm", "Hand")]; w = W[:, i].sum(1); s = 1 if l == "L" else -1; w = np.where(V[:, 0]*s > 0, w, 0)
        def mueve(P_, es_mano=None):
            P_ = np.atleast_2d(np.asarray(P_, float)); a = np.clip((P_ - h) @ u/lu, 0, 1); b = np.clip((P_ - c) @ v/lv, 0, 1); d = u*((brazo - 1)*lu*a)[:, None] + v*((ante - 1)*lv*b)[:, None]; g = np.clip((P_ - m) @ v/.03 + .5, 0, 1) if es_mano is None else np.full(len(P_), es_mano); return P_ + d + (P_ - m)*((mano - 1)*g)[:, None]
        V = V + (mueve(V) - V)*w[:, None]
        for k in ("codo_", "muneca_", "dedos_"): J[k + l] = mueve(J[k + l], 1. if k == "dedos_" else 0.)[0]
        for t in (per.uñas[:5] if l == "L" else per.uñas[5:]): t["p"] = mueve(t["p"], 1.)[0]; t["nud"] = [mueve(q, 1.)[0] for q in t["nud"]]; t["a"] *= mano; t["la"] *= mano
        M = np.array(per.agarre[l]); M[:3, 3] = mueve(M[:3, 3], 1.)[0]; per.agarre[l] = Matrix(M.tolist())
    return V, J

def alza_talon(per, V, J, W, H=.046, entre=(.30, .64)):
    """pie en zapatilla de tacón: el talón sube y la punta se queda en el piso"""
    V, J = V.copy(), {k: np.array(v, float) for k, v in J.items()}; w = np.zeros(len(V)); pies = np.zeros(len(V), bool)
    for l, X in (("L", "Left"), ("R", "Right")):
        s = 1 if l == "L" else -1; f = (W[:, per.HUESOS.index(X + "Foot")] > .5) & (V[:, 0]*s > 0) & (V[:, 2] < J["tob_" + l][2] + .01); tb, pu = J["tob_" + l], J["punta_" + l]; d = pu - tb; d[2] = 0; d = d/np.linalg.norm(d); a = (V - tb) @ d; lo, hi = a[f].min(), a[f].max(); q = (V[:, 0]*s > 0) & (V[:, 2] < tb[2] + .03); w = np.where(q, s01((a - lo)/(hi - lo), *entre), w); pies |= q
    V[:, 2] += H*(1 - w*pies)
    for k in J:
        if not k.startswith("punta"): J[k] = J[k] + np.array([0, 0, H])
    for t in per.uñas: t["p"] = t["p"] + np.array([0, 0, H]); t["nud"] = [q + np.array([0, 0, H]) for q in t["nud"]]
    for l in "LR": M = np.array(per.agarre[l]); M[2, 3] += H; per.agarre[l] = Matrix(M.tolist())
    return V, J


# =========================================================================== lo común
class Infectado:
    tono, infeccion, garras, mandibula, mugre = "infectada", 1., True, True, .60
    ojos = dict(tipo="lechoso", irritado=1.)
    anims = dict(solo=True, reposo=("reposo", None), caminar=("caminar",), trotar=("trotar",), correr=("correr",), ataque=("zarpazo",), ataque_2=("mordida",), golpe=(MO.Golpe(),), morir=(MO.MorirDeFrente(),), despertar=("despertar",))
    estilo = dict(solo=True, joroba=16, brazos_zombi=.7, temblor=.7, v_caminar=1.0, camina="zombi3", al_frente=(.92, .74), junta=.55, mece=.8)
    largo_garras, gordo_garras, color_garras = .010, 1., dict()
    hilos = ((-.011, .042), (.006, .066))                                     # baba: (de lado, largo) en metros
    mordidas_en = (("cuello", 1, .024),)
    quijada_ = dict(reposo=(4, 8), caminar=(5, 8), correr=(16, 5), base=9)    # cuánto cuelga y cuánto mastica, en grados
    pinta_cara = dict(rubor=0., chapas=0., sombra_ojos=.2, labios=(.45, .36, .38), sangre_boca=.9, barba=None)
    sangre_pelo = ()
    def objetos(self):
        L = [*super().objetos(), MU.garras(self, self.largo_garras, gordo=self.gordo_garras, **self.color_garras)]
        return L + ([MU.baba(self, self.hilos)] if self.hilos else [])
    def manchas(self):
        """sangre sobre todo lo que trae: pecho, manga, manos y alrededor de cada mordida"""
        J = self.J; y = J["pecho"][1] - .11; return [((.012, y, J["pecho"][2] + .060), .085, .95), ((-.080, y, J["cintura"][2] + .03), .050, .80), (J["muneca_R"], .050, .85), (J["dedos_L"], .055, .8), ((.115, y + .03, J["cintura"][2] - .10), .045, .7)] + [(m["p"] - m["u"]*.03, m["r"]*2.1, .85) for m in self.heridas]
    def retoca(self, L):
        L = super().retoca(L); S = self.manchas()
        for p in L:
            if p["mat"] in ("ojo", "boca", "saco", "careta", "luz", "hueso", "pantalla") or p["n"] in ("baba", "cristal", "pestanas"): continue
            p["sangre"] = list(p.get("sangre", ())) + S
            if p["mat"] == "piel": p["sucio"] = max(p.get("sucio", 0), .40)
        return L
    MASTICA = dict(golpear_puerta=(8, 11), agazapado=(4, 9), desorientado=(9, 13), trepar=(17, 7), escalones=(6, 9), colgado=(20, 6), golpe=(14, 6))
    def boca_en(self, n, t):
        q = {**self.MASTICA, **self.quijada_}
        if n == "morir": return 9 + 20*pulso(t, .05, .04) + 6*(t > .42)
        if n in q and n != "base": a, b = q[n]; return a + b*max(0., math.sin(J2*(3 if n in ("reposo", "agazapado", "golpear_puerta", "desorientado", "colgado") else 1)*t))**.7
        if n == "ataque_2": return 7 + 25*pulso(t, .30, .13) - 6*pulso(t, .49, .05)
        if n == "despertar": return 5 + 27*pulso(t, .85, .09) + 9*pulso(t, .25, .035)
        return q["base"] + 15*pulso(t, .40, .16)

class Antes:
    """la persona antes del contagio"""
    anims = {"contagio": ("contagio",)}; mandibula = True; se_vuelve = None
    def pintar(self, L, carpeta):
        """además de su textura, pinta cómo le quedaría la piel ya infectada. La transparencia de esa imagen dice cuándo le llega a cada punto:
        0 = donde lo mordieron, 1 = lo más lejano. La página la usa para que las venas vayan subiendo durante el contagio"""
        import copy, cv2
        from PIL import Image
        import pintura as PI, pintores as PT
        super().pintar(L, carpeta); cid = self.cid.replace("q_", "")
        if isinstance(self, Infectado): return
        z, x = self.lienzo, E.ELENCO[self.se_vuelve or cid.replace("_antes", "")](); self.mordidas_en = type(x).mordidas_en; Q = [dict(p) for p in z.p]; self.marcas([p for p in Q if p["mat"] == "piel"], seguro=True); H = self.heridas; o = H[0]["p"]
        for p in Q:
            if p["mat"] == "piel": p.update(tono=x.tono, infeccion=x.infeccion, sucio=max(p.get("sucio", 0), .25), pinta={**p.get("pinta", {}), **x._mezcla("pinta_cara")})
            elif p["mat"] == "ojo": p.update(x._mezcla("ojos"))
            p["sangre"] = list(p.get("sangre", ())) + [(H[0]["p"] - H[0]["u"]*.03, H[0]["r"]*2.2, .95)]
        y = copy.copy(z); y.p = Q; y.pinta(PT.PINTORES); A = np.ones(len(z.t), np.float32); lejos = max(np.linalg.norm(p["V"] - o, axis=1).max() for p in Q if p["mat"] == "piel")
        for i, p in enumerate(Q):
            m, g = z.de(i)
            if not len(m): continue
            V = g(p["V"]); d = np.linalg.norm(V - o, axis=1)/lejos; a = np.clip(d, 0, 1)**.85 + .16*(PI.fbm(V, .045, 3, 88) - .5); A[m] = np.maximum(a, .58) if p["mat"] == "ojo" else a
        N, hay = z.N, z.hay; I = np.zeros((N, N, 4), np.float32); I[hay, :3] = PI.srgb(y.C); I[hay, 3] = .35 + .65*np.clip(A, 0, 1); I = PI.rellena(I, hay, 8); vacio = I[..., 3] < .34; I[vacio] = (*PI.srgb(y.C.mean(0)), 1.); c = f"{P.SALIDA}/contagio"; os.makedirs(c, exist_ok=True); I = cv2.resize((np.clip(I[::-1], 0, 1)*255 + .5).astype(np.uint8), (1024, 1024), interpolation=cv2.INTER_AREA); Image.fromarray(I, "RGBA").save(f"{c}/{x.cid}.webp", quality=80, method=6, exact=True)
    def boca_en(self, n, t):                                                  # grita con la mordida, tose y se le traba la quijada en las convulsiones
        if n != "contagio": return 0.
        u = t*7; return 1.5 + 21*pulso(u, 1.10, .22) + 10*pulso(u, 1.55, .16) + 7*pulso(u, 2.8, .5) + 13*pulso(u, 4.06, .10) + 17*pulso(u, 4.48, .12) + 9*pulso(u, 5.0, .12) + 19*pulso(u, 5.44, .10) + 16*pulso(u, 5.80, .10) + 13*pulso(u, 6.16, .12) + 5*pulso(u, 6.8, .4)


# =========================================================================== DIEGO, el infectado común
class ComunAntes(Antes, P.Hombre):
    cid = "comun_antes"; alto = 1.75; Cara = CaraDiego; tono = "media"; peinado = PN.FlecoLadeado(color=(.155, .120, .105)); girada = False
    def sueter(self, **k): return R.Sudadera(color=(.50, .070, .080), mat="felpa", **k)
    def pantalon(self, **k): return R.Pantalon(color=(.15, .21, .36), **k)
    def ropa(self): return [Z.Tenis(color=(.88, .88, .86), sucio=max(.15, self.mugre)), self.pantalon(), self.sueter()]
    def objetos(self): return [O.mochila(self, (.36, .37, .39), vivos=(.22, .22, .23)), O.credencial(self, "DIEGO", "ALUMNO", girada=self.girada)]
class Comun(Infectado, ComunAntes):
    cid = "comun"; girada = 1; estilo = dict(ladeo=32, brazos_zombi=.62); mordidas_en = (("cuello", 1, .026), ("antebrazo", -1, .022))
    anims = dict(golpear_puerta=(MO.GolpearPuerta(),), agazapado=(MO.Agazapado(),), levantarse=(MO.CaerYLevantarse(),))
    def sueter(self): return super().sueter(agujeros=((("cintura", "pecho", .35, (-.45, -1, 0)), .036, 3), (("hombro_L", "codo_L", .45, (.9, -.5, .2)), .030, 5), (("codo_R", "muneca_R", .35, (-.5, -.8, .2)), .034, 8)))
    def pantalon(self): return super().pantalon(agujeros=((("rod_L", "rod_L", 0., (.1, -1, 0)), .038, 2),))


# =========================================================================== DANIELA, la corredora (mismo uniforme naranja con negro que Vale)
def numero(t, tinta=(246, 246, 244), filo=(16, 18, 26)):
    import cv2
    im = np.zeros((420, 760, 4), np.uint8); im[..., :3] = tinta; f = cv2.FONT_HERSHEY_DUPLEX; w, h = cv2.getTextSize(t, f, 11, 40)[0]; o = ((760 - w)//2, (420 + h)//2); cv2.putText(im, t, o, f, 11, (*filo, 255), 66, cv2.LINE_AA); cv2.putText(im, t, o, f, 11, (*tinta, 255), 40, cv2.LINE_AA); return im
class Short(R.Pantalon):
    """short deportivo: medio muslo, tela lisa y resorte"""
    pierna, suelta, tela, mat, vaquero, encoge, tiro = .52, .014, "algodon", "lisa", False, -.02, .035; ajuste = ((0, 1.), (.3, 1.4), (.6, 1.9), (1.6, 1.9), (2.1, 2.))
class CorredorAntes(Antes, P.Mujer):
    cid = "corredor_antes"; alto = 1.72; Cara = CaraDaniela; tono = "morena"; zonas = {"piernas": 1.04, "brazos": 1.05}; calcetin = dict(color=(.86, .86, .84), alto=.148)
    peinado = PN.Desgreñado(largo=.86, semilla=9); pinta_cara = dict(cejas=dict(grueso=.0040)); estilo = dict(v_caminar=1.4, v_correr=4.2, braceo=1.3)
    def camiseta(self, **k): n = numero("214"); return R.Playera(color=E.Vale1.NAR, mat="lisa", manga=.42, suelta=.012, largo=.045, estampado=((n, -.015, .235, "frente"), (n, -.02, .255, "atras")), **k)
    def short(self, **k): return Short(color=(.055, .055, .062), franja=E.Vale1.NAR, **k)
    def ropa(self): return [Z.Tenis(color=(.105, .105, .115), color_suela=(.90, .89, .86), franja=E.Vale1.NAR, sucio=max(.15, self.mugre)), self.short(), self.camiseta()]
class Corredor(Infectado, CorredorAntes):
    cid = "corredor"; estilo = dict(joroba=14, brazos_zombi=0., temblor=.45, v_caminar=1.3, v_correr=4.2, braceo=1., camina="camina_m"); anims = dict(morir=(MO.MorirDeFrente(-1),), trepar=(MO.TreparReja(),), desorientado=(MO.Desorientado(),), ataque=("embestida",), ataque_2=("zarpazo",)); quijada_ = dict(reposo=(15, 7), caminar=(15, 6), correr=(21, 5), base=18)
    mordidas_en = (("pantorrilla", 1, .028), ("antebrazo", 1, .022), ("hombro", -1, .024)); hilos = ((-.010, .055), (.008, .080), (.015, .035))
    def camiseta(self): return super().camiseta(agujeros=((("cintura", "pecho", .15, (.55, -1, 0)), .034, 4), (("hombro_R", "codo_R", .10, (-.6, -.7, .5)), .032, 6)))
    def short(self): return super().short(agujeros=((("cad_R", "rod_R", .30, (-.6, -.8, 0)), .030, 7),))


# =========================================================================== la doctora PAREDES
class BataAntes(Antes, P.Mujer):
    cid = "bata_antes"; alto = 1.69; Cara = CaraParedes; tono = "clara"; peinado = PN.MelenaLacia(color=(.235, .165, .125), punta=(.33, .235, .165)); guante = dict(color=(.17, .40, .80), desde=1.74); calcetin = None; sucia = {}
    pinta_cara = dict(cejas=dict(color=(.17, .12, .09)), labios=(.74, .34, .34))
    def deforma(self, V, J, W, n): V, J = alza_talon(self, V, J, W); return V, J, W
    def bata(self, **k): return R.Bata(color=(.93, .93, .92), largo=-.34, **k)
    def ropa(self): return [Z.Tacon(sucio=max(.05, self.mugre)), R.Pantalon(color=(.90, .90, .89), mat="lisa", vaquero=False, tela="algodon", suelta=.013), R.Playera(color=(.91, .91, .90), mat="punto", largo=.03, suelta=.009), self.bata()]
    def objetos(self): return [O.lentes(self, "ovalados", (.10, .10, .11), False), O.credencial(self, "DRA. PAREDES", "LAB. 203", baja=.22)]
class Bata(Infectado, BataAntes):
    cid = "bata"; guante = dict(color=(.15, .34, .66), desde=1.74, roto=1.); largo_garras, gordo_garras = .046, 1.10; anims = dict(morir=(MO.MorirDeRodillas(),), reposo=("reposo", g_puerta), ataque=("desgarrar",), ataque_2=("embestida",)); estilo = dict(joroba=12, brazos_zombi=.35, v_caminar=1.0, camina="zombi2"); mordidas_en = (("cuello", -1, .025),); mugre = .5
    def tajos(self):
        """sus propias garras: rasgones de los hombros a la cintura, por enfrente y por la espalda"""
        J = self.J; a, b = J["pecho"][2] + .075, J["cintura"][2] - .055; return tuple((g, d, a - .018*(i % 3), b + .030*((i*2) % 3), w) for i, (g, d, w) in enumerate(((-40, -9, .009), (-50, -9, .012), (-60, -8, .008), (43, 10, .011), (54, 9, .008), (141, -10, .009), (153, -10, .013), (165, -9, .010), (177, -8, .008), (212, 12, .010), (222, 11, .008))))
    def bata(self): return super().bata(rota=1., tajos=self.tajos(), agujeros=((("hombro_L", "codo_L", .55, (.9, -.4, .2)), .034, 12), (("cintura", "pecho", .55, (-.7, -.7, 0)), .030, 14), (("cintura", "pecho", .8, (.3, 1, 0)), .040, 15)))
    def manchas(self): J = self.J; y = J["pecho"][1] - .12; return super().manchas() + [((-.05, y, J["pecho"][2] - .02), .075, .9), ((-.150, y + .02, J["rod_R"][2] + .17), .055, .85), ((.02, -J["pecho"][1] + .13, J["pecho"][2]), .09, .7), ((-.115, y + .03, J["cintura"][2] + .06), .050, .8), ((.11, y + .03, J["cintura"][2] + .10), .045, .75), ((-.03, -J["pecho"][1] + .12, J["cintura"][2] + .05), .055, .75)]


# =========================================================================== DON RAMIRO, el guardia
AZUL, AZUL_OSCURO = (.095, .165, .36), (.055, .085, .175)
class ChalecoGuardia(R.Chaleco): color, cintas = AZUL_OSCURO, True
class GuardiaAntes(Antes, P.Hombre):
    cid = "guardia_antes"; alto = 1.77; Cara = CaraRamiro; tono = "morena_clara"; zonas = {"hombros": 1.06, "pecho": 1.08, "brazos": 1.12, "cintura": 1.05, "piernas": 1.04}
    peinado = PN.Militar(); pinta_cara = dict(barba=dict(color=(.10, .085, .08), fuerza=.35), cejas=dict(grueso=.0074)); estilo = dict(pesado=.4); visera = "arriba"
    def camisa(self, **k): return R.Camisa(color=AZUL, manga=1.94, largo=.03, suelta=.014, color_boton=(.12, .14, .20), **k)
    def pantalon(self, **k): return R.Pantalon(color=(.080, .135, .30), mat="lisa", vaquero=False, tela="algodon", suelta=.016, **k)
    def ropa(self): return [Z.Bota(sucio=max(.15, self.mugre)), self.pantalon(), self.camisa(), ChalecoGuardia(largo=-.030)]
    def objetos(self):
        S = O.superficie_tronco(self); z = self.J["pecho"][2]; cin = MU.cinturon(self, bolsas=((38, .062, .070), (-34, .050, .080), (118, .080, .066)))
        return [cin, MU.macana_colgada(self), O.radio(self), MU.casco_motin(self, self.visera, color=AZUL), MU.parche(self, MU.letrero("SEGURIDAD", fondo=(12, 18, 38)), 0., z + .015, .250, .066, "atras", S=S), MU.parche(self, MU.letrero("SEGURIDAD", fondo=(12, 18, 38)), -.068, z + .028, .098, .030, "frente", S=S)]
class Guardia(Infectado, GuardiaAntes):
    cid = "guardia"; visera = "rota"; anims = dict(escalones=(MO.SubirEscalones(),), ataque=("embestida_hombro",), ataque_2=("mordida",)); mordidas_en = (("antebrazo", 1, .026), ("cuello", -1, .024))
    estilo = dict(cojera="R", brazo_roto="R", brazos_zombi=.25, v_caminar=.55, v_correr=2.2, v_trotar=1.3, camina="zombi2~", joroba=12, pierna_rota=("R", (.55, 1., .10), .055, 38))
    def camisa(self): return super().camisa(agujeros=((("codo_L", "muneca_L", .35, (.6, -.8, .2)), .036, 21), (("hombro_R", "codo_R", .6, (-.9, -.4, .1)), .032, 22)))
    def pantalon(self): return super().pantalon(agujeros=((("rod_R", "rod_R", 0., (-.3, -1, 0)), .046, 23), (("cad_L", "rod_L", .55, (.5, -.9, 0)), .030, 24)))
    def manchas(self): return super().manchas() + [(self.J["rod_R"] + np.array([0, -.06, 0]), .075, .95)]


# =========================================================================== ECO
class Capri(R.Pantalon): pierna, suelta, mat, vaquero, tela = 1.50, .012, "lisa", False, "algodon"; ajuste = ((0, 1.), (.5, 1.1), (1, 1.3), (1.6, 1.7), (2.1, 1.8))
class EcoAntes(Antes, P.Mujer):
    cid = "eco_antes"; alto = 1.54; Cara = CaraEco; tono = "media"; zonas = {"brazos": .88, "piernas": .90, "pecho": .92, "cintura": .92}; calcetin = dict(color=(.84, .80, .70), alto=.150)
    peinado = PN.BobOndulado(color=(.165, .120, .095), punta=(.21, .155, .12))
    def ropa(self): return [Z.Tenis(color=(.72, .64, .50), color_suela=(.84, .80, .72), sucio=max(.15, self.mugre)), Capri(color=(.56, .43, .29)), self.camiseta()]
    def camiseta(self, **k): return R.Playera(color=(.90, .84, .52), mat="punto", suelta=.017, largo=.07, **k)
    def objetos(self): return [O.mochila(self, (.13, .13, .14), .26, .38, aparta=1.17)]
class Eco(Infectado, EcoAntes):
    cid = "eco"; tono = "verdosa"; ojos = dict(tipo="rojo", brillo=1.0); peinado = PN.Rizado(color=(.105, .080, .068), rizo=(14, 9., 46), punta_az=([0, 16, 34, 50, 70, 90, 120, 180], [-88, -96, -84, -98, -104, -106, -108, -108]), grueso_az=([0, 45, 90, 135, 180], [15, 20, 24, 24, 23])); mordidas_en = (("antebrazo", 1, .020),); hilos = ()
    largo_garras, gordo_garras = .034, 1.05; estilo = dict(joroba=20, ladeo=16, brazos_zombi=.35, camina="zombi2~"); anims = dict(morir=(MO.MorirDeEspaldas(),), ataque=("grito",), ataque_2=("mordida",), especial=("gesto", g_gritar, 2.)); quijada_ = dict(reposo=(6, 10), caminar=(6, 8), correr=(14, 5), base=20)
    def deforma(self, V, J, W, n): V, J = alarga_brazos(self, V, J, W, 1.10, 1.22, 1.14); return V, J, W
    def camiseta(self): return super().camiseta(agujeros=((("cintura", "pecho", .30, (.4, -1, 0)), .034, 31), (("hombro_L", "codo_L", .25, (.8, -.5, .4)), .026, 32)))
    def objetos(self):
        W = np.zeros((1, 15)); W[0, 1], W[0, 2] = .62, .38; c = self.ctx.cc; k = self.K["k"]; L = P.Mujer.objetos(self) + [MU.garras(self, self.largo_garras, gordo=self.gordo_garras)]
        return L + [MU.saco(self, (0, c[1] - .056*k, c[2] + .008*k), .049*k, W, color=(.62, .72, .46), brillo=.75, alfa=.66, dentro=6, venas=8, hacia=(0, -1, -.12), aplasta=(1.10, .92, 1.0), semilla=5, piel=(.40, .43, .36))]


# =========================================================================== CAMINANTE LACRIMÓGENO
OLIVA = (.275, .300, .165)
class CaminanteAntes(Antes, P.Hombre):
    cid = "caminante_antes"; alto = 1.81; Cara = CaraCaminante; tono = "morena"; zonas = {"cintura": 1.14, "pecho": 1.05, "cadera": 1.06, "piernas": 1.08, "brazos": 1.08}
    peinado = PN.TaperOndas(color=(.150, .115, .100)); estilo = dict(pesado=.6, v_caminar=1.2)
    def deforma(self, V, J, W, n): return E.panza(V, J, W, .055, .0), J, W
    def sudadera(self, **k): return R.Sudadera(color=OLIVA, mat="felpa", suelta=.026, **k)
    def ropa(self): return [Z.Bota(color=(.20, .155, .115), color_suela=(.12, .10, .085), color_agujeta=(.16, .13, .10), sucio=max(.15, self.mugre)), R.Pantalon(color=tuple(x*.86 for x in OLIVA), mat="felpa", vaquero=False, tela="felpa", suelta=.021), self.sudadera()]
class Caminante(Infectado, CaminanteAntes):
    cid = "caminante"; tono = "ceniza"; ojos = dict(tipo="rojo", brillo=.9); peinado = PN.Rizado(color=(.120, .092, .080), punta_az=([0, 14, 30, 48, 70, 90, 120, 180], [-70, -88, -58, -92, -104, -110, -114, -116])); estilo = dict(joroba=20, v_caminar=.6, v_correr=2.0, v_trotar=1.4, paso=.8, brazos_zombi=.4, camina="herida"); anims = dict(morir=(MO.MorirDeEspaldas(-1),), ataque=("soplo",), ataque_2=("mordida",), especial=("gesto", g_nube, 3.)); mordidas_en = (("antebrazo", -1, .026),); largo_garras = .014
    def bulto(self): J = self.J; return np.array([.0, J["cintura"][1] - .150, J["cintura"][2] - .020]), .118
    def sudadera(self): c, r = self.bulto(); return super().sudadera(agujeros=((tuple(c + np.array([0, -.045, 0])), r*1.02, 41), (("codo_L", "muneca_L", .5, (.6, -.8, .2)), .034, 42)))
    def objetos(self):
        W = np.zeros((1, 15)); W[0, 0], W[0, 1] = .55, .45; c, r = self.bulto(); J = self.J; S = O.superficie_todo(self); pu = []
        for s, l in ((1, "L"), (-1, "R")): h = J["hombro_" + l]; pu += [(h, (s*.45, -.30, .85), .036), (h + (s*-.045, 0, 0), (s*.10, .10, 1.), .029), (h + (s*.02, 0, 0), (s*.80, .25, .55), .031), (h + (s*-.02, .02, 0), (s*.2, .75, .65), .034), (h + (s*.05, 0, -.05), (s*.95, -.30, .15), .024), (h + (s*-.07, 0, 0), (s*.05, -.55, .85), .021)]
        return super().objetos() + [MU.saco(self, c, r, W, color=(.86, .72, .18), brillo=.8, alfa=.66, dentro=9, venas=10, semilla=9, piel=(.50, .45, .36)), MU.bultos(self, pu, (.84, .70, .20), .45, S)]


# =========================================================================== CAZADOR DE GANCHO
class GanchoAntes(Antes, P.Hombre):
    cid = "gancho_antes"; alto = 1.83; Cara = CaraGancho; tono = "clara"; zonas = {"brazos": .86, "piernas": .88, "pecho": .90, "cintura": .86, "hombros": .96}; peinado = PN.HighFade(color=(.190, .140, .110))
    def playera(self, **k): return R.Playera(color=(.115, .33, .155), mat="punto", suelta=.016, **k)
    def pantalon(self, **k): return R.Pantalon(color=(.125, .175, .33), suelta=.010, **k)
    def calzado_(self): return [Z.Tenis(color=(.47, .48, .50), color_suela=(.76, .76, .74))]
    def ropa(self): return self.calzado_() + [self.pantalon(), self.playera()]
class Gancho(Infectado, GanchoAntes):
    cid = "gancho"; Cara = CaraGanchoInfectado; tono = (.42, .43, .42); ojos = dict(tipo="rojo", brillo=1.3); mugre = .7; peinado = None; calvo = True
    largo_garras, gordo_garras = .058, 1.25; mordidas_en = (("cuello", 1, .026), ("hombro", -1, .026)); hilos = ((-.018, .070), (-.008, .110), (.007, .085), (.017, .125), (.024, .050)); quijada_ = dict(reposo=(23, 5), caminar=(22, 5), correr=(26, 4), base=27)
    estilo = dict(joroba=0, brazos_zombi=0., temblor=0., v_caminar=.95, v_correr=3.2)
    anims = dict(trotar=None, golpe=("golpe",), morir=("morir",), colgado=("colgado",), ataque=("lanzar_lengua",), ataque_2=("zarpazo",), especial=("saca_lengua",))
    @staticmethod
    def movimiento(Es, rig, sp):
        import cuadrupedo as CU, contagio as CT
        if sp[0] == "despertar": return CT.despierta_gancho(Es, rig)
        return CU.MOVIMIENTOS[sp[0]](Es, rig) if sp[0] in CU.MOVIMIENTOS else P.Persona.movimiento(Es, rig, sp)
    def deforma(self, V, J, W, n): V, J = alarga_brazos(self, V, J, W, 1.24, 1.46, 1.30); return V, J, W
    def calzado_(self): return [Z.Tenis(color=(.40, .41, .43), color_suela=(.60, .59, .56), pies="L", sucio=.8), Z.Calcetin(pies="R")]
    def playera(self): return super().playera(agujeros=((("cintura", "pecho", .10, (.6, -1, 0)), .044, 51), (("cintura", "pecho", .75, (-.35, 1, 0)), .046, 52), (("hombro_R", "codo_R", .22, (-.8, -.4, .4)), .036, 53)))
    def pantalon(self): return super().pantalon(agujeros=((("rod_L", "rod_L", 0., (.2, -1, 0)), .044, 54), (("rod_R", "tob_R", .35, (-.4, -1, 0)), .040, 55)))
    def objetos(self): return super().objetos() + [MU.lengua(self)]
    def huesos_extra(self): return super().huesos_extra() + MU.huesos_lengua(self)


# =========================================================================== CRISOL
class CrisolAntes(Antes, P.Hombre):
    cid = "crisol_antes"; alto = 1.78; Cara = CaraCrisol; tono = "morena"; peinado = None; calvo = True; zonas = {"cintura": 1.20, "pecho": 1.08, "cadera": 1.08, "brazos": 1.12, "piernas": 1.06}
    estilo = dict(pesado=.8, v_caminar=1.1); pinta_cara = dict(cejas=dict(color=(.10, .08, .07), grueso=.0070), barba=dict(color=(.11, .09, .085), fuerza=.42)); color_cejas = (.10, .08, .07)
    def deforma(self, V, J, W, n): return E.panza(V, J, W, .085, .0), J, W
    def playera(self, **k): return R.Playera(color=(.67, .55, .33), mat="punto", suelta=.015, largo=.075, **k)
    def ropa(self): return [Z.Tenis(color=(.09, .09, .095), color_suela=(.14, .14, .145), color_agujeta=(.12, .12, .125), sucio=max(.15, self.mugre)), R.Pantalon(color=(.165, .168, .180), mat="lisa", vaquero=False, tela="algodon", suelta=.018), self.playera()]
class Crisol(Infectado, CrisolAntes):
    cid = "crisol"; tono = "ceniza"; ojos = dict(tipo="rojo", brillo=1.6); mordidas_en = (("antebrazo", -1, .026),); largo_garras, gordo_garras = .026, 1.15; color_garras = dict(base=(.10, .09, .085), punta=(.02, .02, .02))
    estilo = dict(joroba=20, pesado=1., v_caminar=.8, brazos_zombi=0., temblor=.3, camina="camina_h"); anims = dict(morir=(MO.MorirDeEspaldas(),), ataque=("escupir_acido",), ataque_2=("embestida",)); hilos = ((-.012, .050), (.005, .090), (.015, .060))
    def bulto(self): J = self.J; return np.array([.0, J["cintura"][1] - .205, J["cintura"][2] - .045]), .172
    @staticmethod
    def movimiento(Es, rig, sp):
        """la mano izquierda va siempre abrazando la esfera, como si le pesara"""
        fn, n = P.Persona.movimiento(Es, rig, sp); c = Vector(rig.real["UpperTorso"]) + Vector((0, -.205, -.045)); u = Vector((.90, .34, -.26)).normalized(); d0 = Vector((-.22, -.93, -.10)); d0 = (d0 - u*d0.dot(u)).normalized(); p0 = c + u*(.172 + .022) - d0*.030
        if sp[0] in ("contagio", "despertar"): return fn, n
        def f(t):
            p = dict(fn(t)); rig.resolver({**p, "manos": None}); G = rig.ult[1]["LowerTorso"]; return {**p, "manos": {**(p.get("manos") or {}), "L": dict(p=("LowerTorso", tuple(p0)), polo=(.80, .55, -.25), d=G @ d0, n=G @ -u)}}
        return f, n
    def playera(self): c, r = self.bulto(); return super().playera(agujeros=((tuple(c + np.array([0, .010, -.010])), r*.98, 61), (("hombro_L", "codo_L", .15, (.7, -.4, .6)), .030, 62)))
    def objetos(self):
        W = np.zeros((1, 15)); W[0, 0], W[0, 1] = .55, .45; c, r = self.bulto(); J = self.J; S = O.superficie_todo(self); pu = []
        for s, l in ((1, "L"), (-1, "R")): h = J["hombro_" + l]; pu += [(h + (s*-.05, 0, 0), (s*.15, .15, 1.), .105, .017), (h, (s*.55, .10, .85), .125, .019), (h + (s*.03, 0, -.01), (s*.90, .0, .45), .095, .016), (h + (s*-.02, .02, 0), (s*.35, .75, .60), .110, .017), (h + (s*-.09, .02, 0), (s*.05, .65, .75), .085, .015), (h + (s*.05, 0, -.06), (s*.95, .25, .10), .070, .013), (h + (s*-.01, 0, 0), (s*.35, -.55, .80), .080, .014)]
        return super().objetos() + [MU.saco(self, c, r, W, color=(.66, .86, .16), brillo=1.0, alfa=.60, dentro=13, venas=13, semilla=3, piel=(.47, .47, .43)), MU.puas(self, pu, S=S)]


# =========================================================================== EL ALFA
class AlfaAntes(Antes, P.Hombre):
    cid = "alfa_antes"; alto = 1.66; Cara = CaraAlfa; tono = "clara"; zonas = {"brazos": .88, "piernas": .90, "pecho": .92, "cintura": .90, "hombros": .95}; peinado = PN.LadoMechon(color=(.170, .130, .110))
    estilo = dict(v_caminar=1.2, braceo=.6)
    def sudadera(self, **k): return R.ConCapucha(color=(.075, .075, .082), **k)
    def pantalon(self, **k): return R.Pantalon(color=(.33, .335, .35), suelta=.009, **k)
    def ropa(self): return [Z.Vestir(color=(.055, .052, .052), sucio=max(.10, self.mugre)), self.pantalon(), self.sudadera()]
    def objetos(self): return [O.lentes(self, "ovalados", (.08, .08, .085), False)]
class Alfa(Infectado, AlfaAntes):
    cid = "alfa"; tono = "alfa"; ojos = dict(tipo="rojo", brillo=2.0); peinado = None; calvo = True; dedos_sueltos = "R"; mandibula = False; hilos = (); mordidas_en = (("antebrazo", 1, .024),); largo_garras = .016
    pinta_cara = dict(sangre_boca=.25, cejas=dict(fuerza=.15)); estilo = dict(joroba=10, ladeo=10, brazos_zombi=0., temblor=0., v_caminar=.8, paso=.92, braceo=.3, codo=10, camina="camina_h")
    anims = dict(morir=(MO.MorirDeRodillas(-1),), reposo=("reposo", g_acechar), ataque=("gesto", g_ordenar, 1.6), ataque_2=("gesto", g_contar, 3.), especial=("gesto", g_senalar, 2.))
    def sudadera(self): return R.CapuchaPuesta(color=(.070, .070, .076), agujeros=((("cintura", "pecho", .25, (.55, -1, 0)), .040, 71), (("hombro_R", "codo_R", .55, (-.9, -.4, .1)), .036, 72), (("codo_L", "muneca_L", .30, (.6, -.8, .1)), .036, 73), (("cintura", "pecho", .70, (-.3, 1, 0)), .044, 74)))
    def pantalon(self): return super().pantalon(agujeros=((("rod_L", "rod_L", 0., (.2, -1, 0)), .044, 75), (("cad_R", "rod_R", .62, (-.3, -1, 0)), .036, 76), (("rod_R", "tob_R", .30, (-.2, -1, 0)), .030, 77)))
    def objetos(self): return P.Hombre.objetos(self) + [MU.garras(self, self.largo_garras)]


# =========================================================================== los que se transforman en la historia
class SaulAntes(Antes, E.Saul1): cid, se_vuelve = "saul_1", "saul_2"
class CamilaAntes(Antes, E.Camila1): cid, se_vuelve = "camila_1", "camila_2"
class OrtegaAntes(Antes, E.Ortega1): cid, se_vuelve = "ortega_1", "ortega_2"
class Saul2(Infectado, E.Saul1):
    cid = "saul_2"; mordidas_en = (("hombro", 1, .020),); estilo = dict(camina="zombi3~", al_frente=(.70, .95), junta=.55, mece=.8, joroba=20, brazos_zombi=.6, ladeo=12); peinado = E.Saul1.peinado; pinta_cara = dict(barba=dict(color=(.10, .08, .07), fuerza=.22))
    anims = dict(morir=(MO.MorirDeFrente(-1),))
    def sudadera(self): return super().sudadera(agujeros=((("cintura", "pecho", .30, (-.5, -1, 0)), .036, 81), (("codo_R", "muneca_R", .3, (-.6, -.8, .1)), .030, 82)))
class Camila2(Infectado, E.Camila1):
    cid = "camila_2"; mano_L = "abierta"; mordidas_en = (("cuello", -1, .024),); estilo = dict(camina="zombi2", ladeo=-10, temblor=.6)
    anims = dict(morir=(MO.MorirDeEspaldas(-1),))
    def sueter(self): return super().sueter(agujeros=((("cintura", "pecho", .35, (.5, -1, 0)), .036, 83), (("hombro_R", "codo_R", .5, (-.9, -.4, .1)), .032, 84)))
    def objetos(self): return [O.lentes(self, "redondos", (.09, .08, .08), True, grueso=.0014), MU.garras(self, self.largo_garras), MU.baba(self, self.hilos)]
class Ortega2(Infectado, E.Ortega1):
    cid = "ortega_2"; dedos_sueltos = "R"; mordidas_en = (("cuello", 1, .025), ("antebrazo", -1, .024)); estilo = dict(camina="herida~", joroba=18, brazos_zombi=.8, temblor=.8, ladeo=18); pinta_cara = dict(arrugas=.8)
    anims = dict(morir=(MO.MorirDeRodillas(),))
    def camisa(self): return super().camisa(agujeros=((("cintura", "pecho", .10, (-.5, -1, 0)), .038, 85), (("hombro_L", "codo_L", .5, (.9, -.4, .1)), .032, 86)))


E.ELENCO.update({k.cid: k for k in list(globals().values()) if isinstance(k, type) and issubclass(k, P.Persona) and k.cid and k.__module__ == __name__})
