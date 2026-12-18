"""Ropa y pelo como capas de la escultura."""
import numpy as np
from sdf import eje_a_matriz

def base(x, y, z):
    return np.stack([_n(x), _n(y), _n(z)], 1)

def Mz(d):
    return eje_a_matriz(d)[:, [1, 2, 0]]
V = lambda *a: np.array(a, float)

def _n(v): v = np.asarray(v, float); return v / np.linalg.norm(v)

def torso(E, J, tag, t=0.012, hasta="cadera", cuello="redondo", s=1.0, k=0.012, holgura=0.0):
    """Prenda del torso. hasta: 'cintura' | 'cadera' | 'muslo'."""
    ci, ca, cu = np.array(J["cintura"]), np.array(J["cadera"]), np.array(J["cuello"])
    zcorte = {"cintura": ci[2] - 0.02*s, "cadera_alta": ca[2] + 0.005*s, "cadera": ca[2] - 0.035*s, "muslo": ca[2] - 0.11*s}[hasta]
    zc = cu[2] + (0.05 if cuello == "alto" else 0.012 if cuello == "redondo" else -0.02)*s
    cortes = [((0, 0, zcorte), (0, 0, -1)), ((0, 0, zc), (0, 0, 1))]
    pant = getattr(E, "_pantalon", None)
    if pant: holgura = max(holgura, pant["t"] + 0.005*s - t)    # la prenda de arriba siempre queda por encima del pantalón
    prims = E.capa({"torso", "pelvis", "cuello", "muslo_L", "muslo_R"}, t + holgura, tag, k=k, cortes=cortes)
    # dobladillo: una franja un poco más gruesa al borde de abajo, para que se vea dónde termina la prenda
    E.capa({"torso", "pelvis", "muslo_L", "muslo_R"}, t + holgura + 0.0055*s, tag, k=0.003,
           cortes=[((0, 0, zcorte), (0, 0, -1)), ((0, 0, zcorte + 0.024*s), (0, 0, 1))], prioridad=0.003)
    E._arriba = dict(prims=prims + [p for p in E.prims if p.region == "capa_" + tag and p not in prims and p.prioridad == 0.003], t=t + holgura, z=zcorte)
    if cuello in ("redondo", "alto"):   # cuello acanalado
        E.toro(cu + V(0, 0.005*s, zc - cu[2] - 0.006*s), 0.052*s + t*0.6, 0.0075*s, tag=tag, k=0.006, M=Mz(V(0, 0.25, 1)))
    return zcorte

def mangas(E, J, tag, largo="larga", t=0.012, s=1.0, puno=True, holgura=0.0, k=0.012):
    for lado in ("L", "R"):
        h, co, mu = (np.array(J[x + "_" + lado]) for x in ("hombro", "codo", "muneca"))
        if largo == "larga":
            fa = _n(mu - co)
            E.capa({"brazo_" + lado, "antebrazo_" + lado}, t + holgura, tag, k=k,
                   cortes=[(mu - fa*0.012*s, fa)])
            if puno:
                E.toro(mu - fa*0.025*s, 0.031*s + t, 0.009*s, tag=tag, k=0.006, M=Mz(fa))
            # pliegue en el codo
            E.toro(co + _n(co - h)*0.01*s, 0.036*s + t, 0.006*s, tag=tag, k=0.008, M=Mz(_n(co - h)))
        elif largo == "corta":
            ua = _n(co - h)
            corte = h + (co - h)*0.62
            E.capa({"brazo_" + lado}, t + 0.006*s + holgura, tag, k=k, cortes=[(corte, ua)])
        elif largo == "tirante":
            pass

def _engrosar(prims, dt):
    if dt <= 0: return
    for p in prims:
        kw = p.kw
        if p.tipo == "cono": kw["ra"] += dt; kw["rb"] += dt
        elif p.tipo == "elip": kw["r"] = tuple(np.array(kw["r"]) + dt)
        elif p.tipo == "caja": kw["d"] = tuple(np.array(kw["d"]) + 2*dt)
        elif p.tipo == "tubo": kw["RX"] = np.asarray(kw["RX"]) + dt; kw["RY"] = np.asarray(kw["RY"]) + dt
        p.aabb = p._aabb()

def pantalon(E, J, tag, t=0.01, largo="largo", s=1.0, holgura=0.0, cinturon=None, k=0.012, bastilla=True):
    ci = np.array(J["cintura"])
    ztop = ci[2] - 0.035*s
    regiones = {"pelvis", "muslo_L", "muslo_R"}
    cortes_base = [((0, 0, ztop), (0, 0, 1))]
    if largo == "largo":
        regiones |= {"pierna_L", "pierna_R"}
    arriba = getattr(E, "_arriba", None)
    E._pantalon = dict(t=t + holgura + 0.004*s)
    E.capa({"pelvis", "torso"}, t + holgura, tag, k=k, cortes=cortes_base)
    if arriba and cinturon:
        # camisa fajada: termina dentro del pantalón y se ve el cinturón
        for p in arriba["prims"]: p.cortes.append(((0, 0, ztop - 0.012*s), (0, 0, -1)))
    elif arriba:
        # la prenda de arriba tapa la pretina: se engruesa si el pantalón quedaría por encima
        _engrosar(arriba["prims"], t + holgura + 0.009*s - arriba["t"])
    if not arriba or cinturon:
        E.capa({"pelvis", "torso"}, t + holgura + 0.004*s, tag, k=0.003,
               cortes=[((0, 0, ztop), (0, 0, 1)), ((0, 0, ztop - 0.035*s), (0, 0, -1))], prioridad=-0.003)   # pretina
    for lado in ("L", "R"):
        cd, ro, tb = (np.array(J[x + "_" + lado]) for x in ("cad", "rod", "tob"))
        if largo == "largo":
            E.capa({"muslo_" + lado}, t + holgura, tag, k=k, cortes=cortes_base)
            E.capa({"pierna_" + lado}, t + holgura + 0.004*s, tag, k=k, cortes=[(tb + V(0, 0, 0.045*s), (0, 0, -1))])
            if bastilla:
                E.toro(tb + V(0, 0.003, 0.05*s), 0.036*s + t + holgura, 0.007*s, tag=tag, k=0.008)
            # pliegues sobre el empeine y detrás de la rodilla
            E.toro(ro + V(0, 0.01, 0.01*s), 0.045*s + t + holgura, 0.006*s, tag=tag, k=0.01)
        elif largo == "short":
            corte = cd + (ro - cd)*0.5
            E.capa({"muslo_" + lado}, t + 0.008*s + holgura, tag, k=k, cortes=cortes_base + [(corte, _n(ro - cd))])
        elif largo == "rodilla":
            corte = cd + (ro - cd)*0.92
            E.capa({"muslo_" + lado}, t + 0.008*s + holgura, tag, k=k, cortes=cortes_base + [(corte, _n(ro - cd))])
    if cinturon:
        E.capa({"pelvis", "torso"}, t + holgura + 0.0025*s, cinturon, k=0.004,
               cortes=[((0, 0, ztop + 0.008*s), (0, 0, 1)), ((0, 0, ztop - 0.03*s), (0, 0, -1))], prioridad=0.004)
        E.caja((0, -0.115*s - t, ztop - 0.012*s), (0.055*s, 0.012*s, 0.038*s), tag="metal", k=0.003, redondeo=0.004, prioridad=0.01)

def capucha_caida(E, J, tag, s=1.0, t=0.012):
    cu = np.array(J["cuello"])
    E.toro(cu + V(0, 0.05*s, -0.02*s), 0.075*s, 0.03*s, tag=tag, k=0.02, M=Mz(V(0, 0.6, 1)))
    E.elip(cu + V(0, 0.095*s, -0.06*s), (0.1*s, 0.035*s, 0.075*s), tag=tag, k=0.025)

def capucha_puesta(E, J, tag, s=1.0, sombra="sombra"):
    ca = np.array(J["cabeza"])
    E.capa({"craneo", "cara"}, 0.03*s, tag, k=0.02, cortes=[(ca + V(0, -0.05*s, 0), (0, -1, 0.35))])
    E.elip(ca + V(0, 0.03*s, -0.1*s), (0.1*s, 0.1*s, 0.06*s), tag=tag, k=0.03)
    E.elip(ca + V(0, -0.025*s, -0.005*s), (0.062*s, 0.06*s, 0.085*s), tag=sombra, k=0.004, prioridad=0.02)

def bolsa_canguro(E, J, tag, s=1.0, t=0.012, zcorte=None):
    """Bolsa canguro pegada a la tela: sigue la forma del cuerpo y termina arriba del dobladillo."""
    ci, ca = np.array(J["cintura"]), np.array(J["cadera"])
    z0 = (zcorte if zcorte is not None else ca[2] - 0.035*s) + 0.03*s
    z1 = z0 + 0.13*s
    cortes = [((0, 0, z0), (0, 0, -1)), ((0, 0, z1), (0, 0, 1)),
              ((0.1*s, 0, 0), (1, 0, 0)), ((-0.1*s, 0, 0), (-1, 0, 0)), ((0, ci[1] - 0.02*s, 0), (0, 1, 0))]
    E.capa({"torso", "pelvis"}, t + 0.0065*s, tag, k=0.003, cortes=cortes, prioridad=0.004)

def cordones(E, J, s=1.0, tag="cordon"):
    cu = np.array(J["cuello"])
    for sx in (1, -1):
        a = cu + V(sx*0.03*s, -0.06*s, 0.0*s); b = a + V(sx*0.004, -0.03*s, -0.15*s)
        E.cono(a, b, 0.0045*s, 0.004*s, tag=tag, k=0.002, prioridad=0.01)
        E.elip(b, 0.008*s, tag="metal", k=0.002, prioridad=0.01)

def gorra(E, J, tag, s=1.0, visera=True):
    ca = np.array(J["cabeza"])
    E.capa({"craneo"}, 0.018*s, tag, k=0.01, cortes=[(ca + V(0, 0, 0.02*s), (0, 0.15, -1))], prioridad=0.008)
    if visera:
        E.caja(ca + V(0, -0.115*s, 0.035*s), (0.15*s, 0.085*s, 0.008*s), tag=tag, k=0.006, redondeo=0.004,
               M=eje_a_matriz(V(1, 0, 0), V(0, 1, 0.25)), prioridad=0.01)
    E.elip(ca + V(0, 0.0, 0.122*s), 0.008*s, tag=tag, k=0.004, prioridad=0.01)

def vendas(E, J, s=1.0, tag="vendas"):
    """Manos vendadas de boxeador (Mateo)."""
    for lado in ("L", "R"):
        w0 = np.array(J["muneca_" + lado]); d = _n(np.array(J["dedos_" + lado]) - w0)
        for i in range(5):
            p = w0 + d*(-0.035 + 0.02*i)*s
            E.toro(p, 0.028*s, 0.0075*s, tag=tag, k=0.004, M=Mz(d), prioridad=0.012)

def chaleco(E, J, tag, s=1.0, t=0.03, bolsas=True):
    ci, cu = np.array(J["cintura"]), np.array(J["cuello"])
    E.capa({"torso", "pelvis"}, t, tag, k=0.01, cortes=[((0, 0, ci[2] - 0.08*s), (0, 0, -1)), ((0, 0, cu[2] - 0.05*s), (0, 0, 1))], prioridad=0.008)
    if bolsas:
        for sx in (1, -1):
            for zz in (0.0, 0.09):
                E.caja(ci + V(sx*0.07*s, -0.135*s, zz*s), (0.07*s, 0.03*s, 0.065*s), tag=tag, k=0.004, redondeo=0.006, prioridad=0.01)

def falda_bata(E, J, tag, s=1.0, largo=0.38, rota=0.0, rnd=None):
    """Faldón de bata abierto al frente: paneles que siguen a cada muslo."""
    rnd = rnd or np.random.default_rng(3)
    ca = np.array(J["cadera"])
    for lado, sx in (("L", 1), ("R", -1)):
        cd, ro = np.array(J["cad_" + lado]), np.array(J["rod_" + lado])
        th = _n(ro - cd)
        for ang in (-60, 0, 70, 130):  # frente-lado, lado, atrás-lado, atrás
            a = np.radians(ang)
            off = V(sx*np.cos(a)*0.088, np.sin(a)*0.088, 0)*s
            if ang == -60: off = V(sx*0.058, -0.085, 0)*s
            L = largo*s*(1 - rota*rnd.uniform(0, 0.6))
            c = cd + off + th*(L/2 - 0.02*s)
            nrm = _n(V(off[0], off[1], 0))
            tan = np.cross(V(0, 0, 1), nrm)
            M = np.stack([tan, nrm, -th], 1)
            E.caja(c, (0.105*s, 0.012*s, L), tag=tag, k=0.016, redondeo=0.006, M=M, prioridad=0.006)


# ------------------------------------------------------------------ equipo de protección
def _superficie(E, regiones, origen, d, lejos=0.4, paso=0.002):
    """Primer punto del cuerpo (esas regiones) que toca el rayo origen + d·x, viniendo de lejos."""
    origen = np.asarray(origen, float); d = _n(d)
    prims = [p for p in E.prims if p.region in regiones and p.op == "union"]
    xs = np.arange(-lejos, lejos, paso)
    P = origen[None, :] + xs[:, None]*d[None, :]
    D = np.min([p.dist(P) for p in prims], 0)
    i = np.argmax(D <= 0)
    return P[i]

def antibalas(E, J, tag="antibalas", s=1.0, t=0.028, bolsas=True):
    """Chaleco antibalas negro ajustado: placas al frente y atrás, faja, hombreras, tiras MOLLE y portacargadores."""
    ci, cu, pe = (np.array(J[k]) for k in ("cintura", "cuello", "pecho"))
    hx = abs(J["hombro_L"][0])
    ztop = pe[2] + 0.1*s; zbot = ci[2] - 0.04*s
    anch = hx*0.66
    lados = [((anch, 0, 0), (1, 0, 0)), ((-anch, 0, 0), (-1, 0, 0))]
    alto = [((0, 0, zbot), (0, 0, -1)), ((0, 0, ztop), (0, 0, 1))]
    E.capa({"torso", "pelvis"}, t, tag, k=0.005, cortes=alto + lados + [((0, 0.0, 0), (0, 1, 0))], prioridad=0.012)       # placa de frente
    E.capa({"torso", "pelvis"}, t, tag, k=0.005, cortes=alto + lados + [((0, 0.0, 0), (0, -1, 0))], prioridad=0.012)      # placa de atrás
    E.capa({"torso", "pelvis"}, t*0.7, tag, k=0.004, cortes=[((0, 0, zbot), (0, 0, -1)), ((0, 0, zbot + 0.13*s), (0, 0, 1))], prioridad=0.011)  # faja
    for sx in (1, -1):   # hombreras sobre el trapecio
        x0, x1 = sx*hx*0.32, sx*hx*0.62
        E.capa({"torso"}, t*0.75, tag, k=0.004, cortes=[((x0, 0, 0), (-sx, 0, 0)), ((x1, 0, 0), (sx, 0, 0)), ((0, 0, ztop - 0.03*s), (0, 0, -1))], prioridad=0.011)
    for j in range(4):   # tiras MOLLE al frente
        z = zbot + 0.035*s + 0.045*j*s
        E.capa({"torso", "pelvis"}, t + 0.0045*s, "correa", k=0.002,
               cortes=lados + [((0, 0.0, 0), (0, 1, 0)), ((0, 0, z), (0, 0, -1)), ((0, 0, z + 0.016*s), (0, 0, 1))], prioridad=0.014)
    if bolsas:           # tres portacargadores y un parche de velcro
        for x in (-0.07, 0.0, 0.07):
            sup = _superficie(E, {"torso", "pelvis"}, np.array([x*s*hx/0.18, 0, zbot + 0.07*s]), (0, 1, 0))
            c = sup + np.array([0, -(t + 0.022*s), 0])
            E.caja(c, (0.055*s, 0.04*s, 0.1*s), tag=tag, k=0.004, redondeo=0.008, prioridad=0.016)
            E.caja(c + np.array([0, -0.004*s, 0.045*s]), (0.058*s, 0.044*s, 0.016*s), tag="correa", k=0.002, redondeo=0.004, prioridad=0.017)
        sup = _superficie(E, {"torso"}, np.array([0.0, 0, ztop - 0.05*s]), (0, 1, 0))
        E.caja(sup + np.array([0, -(t + 0.004*s), 0]), (0.11*s, 0.01*s, 0.05*s), tag="velcro", k=0.002, redondeo=0.003, prioridad=0.018)

def protectores(E, J, tag="protector", s=1.0):
    """Protección negra de antebrazos con correas y coderas."""
    for lado in ("L", "R"):
        h, co, mu = (np.array(J[x + "_" + lado]) for x in ("hombro", "codo", "muneca"))
        fa = _n(mu - co); L = np.linalg.norm(mu - co)
        E.capa({"antebrazo_" + lado}, 0.022*s, tag, k=0.004,
               cortes=[(co + fa*L*0.2, -fa), (co + fa*L*0.86, fa)], prioridad=0.014)
        for u in (0.32, 0.72):      # correas
            E.capa({"antebrazo_" + lado}, 0.026*s, "correa", k=0.002,
                   cortes=[(co + fa*L*u, -fa), (co + fa*L*(u + 0.07), fa)], prioridad=0.016)
        ua = _n(co - h); atras = _n(np.array([0, 1.0, 0]) - ua*ua[1])
        E.elip(co + atras*0.03*s + ua*0.005*s, (0.046*s, 0.034*s, 0.046*s), tag=tag, k=0.006, prioridad=0.016)          # codera
        E.capa({"brazo_" + lado}, 0.02*s, "correa", k=0.002, cortes=[(co - ua*0.04*s, ua), (co - ua*0.065*s, -ua)], prioridad=0.016)

# ------------------------------------------------------------------ pelo por mechones
def _fib(n):
    i = np.arange(n) + 0.5
    phi = np.arccos(1 - 2*i/n); th = np.pi*(1 + 5**0.5)*i
    return np.stack([np.cos(th)*np.sin(phi), np.sin(th)*np.sin(phi), np.cos(phi)], 1)

def _rot(v, eje, ang):
    eje = _n(eje); return v*np.cos(ang) + np.cross(eje, v)*np.sin(ang) + eje*(eje @ v)*(1 - np.cos(ang))

def _mechon(E, pts, r0, r1, tag, prioridad=0.006, k=0.0022):
    n = len(pts) - 1
    for i in range(n):
        ra = r0 + (r1 - r0)*i/n; rb = r0 + (r1 - r0)*(i + 1)/n
        E.cono(pts[i], pts[i + 1], ra, rb, tag=tag, k=k, prioridad=prioridad)

def pelo(E, J, estilo, s=1.0, tag="pelo", rnd=None):
    ca = np.array(J["cabeza"]); cu = np.array(J["cuello"])
    rnd = rnd or np.random.default_rng(1)
    C = ca + V(0, 0.012*s, 0.025*s); Rv = V(0.077, 0.096, 0.098)*s
    frente = (ca + V(0, -0.07*s, 0.055*s), _n(V(0, -1, -0.75)))      # línea del nacimiento
    nuca = (ca + V(0, 0.07*s, -0.075*s), _n(V(0, 0.35, -1)))
    patilla = [(ca + V(sx*0.07*s, -0.035*s, -0.035*s), _n(V(sx*0.1, -1, -0.8))) for sx in (1, -1)]
    if estilo == "calvo": return
    cortes = [frente, nuca] + patilla
    def dentro(p, extra=()):
        return all((p - np.asarray(q)) @ np.asarray(n) < 0 for q, n in list(cortes) + list(extra))
    if estilo == "rapado":
        E.capa({"craneo"}, 0.0035*s, "rapado" if tag == "pelo" else tag, k=0.012, cortes=cortes, prioridad=0.004); return
    if estilo == "coronilla":   # calvo de la coronilla (Ortega): solo los lados y la nuca
        corona = (ca + V(0, 0, 0.055*s), (0, 0, 1))
        E.capa({"craneo"}, 0.005*s, tag, k=0.01, cortes=[frente, corona], prioridad=0.004)
        raices = [u for u in _fib(160) if dentro(C + u*Rv, [corona])]
        for u in raices:
            _mechon(E, _camino(C, Rv, u, lambda u_, p_: V(0, 0.4, -1), 3, 0.16, 0.007*s, 0.004*s), 0.007*s, 0.003*s, tag)
        return
    # base fina debajo de los mechones
    E.capa({"craneo"}, 0.006*s, tag, k=0.012, cortes=cortes, prioridad=0.004)
    corona = C + V(0, 0.035*s, 0.09*s)
    if estilo in ("corto", "desgrenado", "fleco"):
        n = {"corto": 150, "desgrenado": 120, "fleco": 150}[estilo]
        for u in _fib(n):
            p0 = C + u*Rv
            if not dentro(p0) and not (estilo == "fleco" and u[1] < -0.3 and u[2] > -0.1): continue
            def flujo(u_, p_, u0=u):
                d = _n(p_ - corona); d = d + V(0, 0, -0.25)
                return _rot(d, u0, rnd.normal(0, 0.35 if estilo != "desgrenado" else 0.9))
            pasos = 4 if estilo == "corto" else 5
            if estilo == "fleco" and u[1] < -0.3: pasos = 8
            h1 = (0.015 if estilo == "desgrenado" else 0.009)*s
            pts = _camino(C, Rv, u, flujo, pasos, rnd.uniform(0.14, 0.2), 0.011*s, h1)
            if estilo == "desgrenado":   # puntas paradas
                pts.append(pts[-1] + _n(pts[-1] - C)*0.025*s)
            _mechon(E, pts, rnd.uniform(0.0095, 0.012)*s, 0.003*s, tag)
        return
    if estilo == "lacio":       # lacio corto, peinado hacia el frente y un lado, pegado al cráneo (Josh)
        for u in _fib(190):
            p0 = C + u*Rv
            if not dentro(p0): continue
            def flujo(u_, p_, u0=u):
                d = _n(p_ - corona); d = d + V(0.25, -0.35, -0.35)
                return _rot(d, u0, rnd.normal(0, 0.08))
            pts = _camino(C, Rv, u, flujo, 5, rnd.uniform(0.15, 0.19), 0.004*s, 0.003*s)
            _mechon(E, pts, rnd.uniform(0.0085, 0.01)*s, 0.003*s, tag, k=0.006)
        return
    if estilo == "emo":         # lacio negro, largo de arriba y con el fleco tapándole la cara (Iván)
        for u in _fib(200):
            p0 = C + u*Rv
            frente_ = u[1] < -0.25 and u[2] > -0.05
            if not dentro(p0) and not frente_: continue
            def flujo(u_, p_, u0=u):
                d = _n(p_ - corona) + V(0.15, -0.5 if u0[1] < 0 else 0.1, -0.6)
                return _rot(d, u0, rnd.normal(0, 0.06))
            pasos = 9 if frente_ else 6
            pts = _camino(C, Rv, u, flujo, pasos, rnd.uniform(0.15, 0.19), 0.005*s, 0.008*s)
            if frente_:   # cae por delante de los ojos sin meterse en la cara
                q = pts[-1].copy()
                for _ in range(3):
                    q = q + V(0, -0.004, -0.022)*s
                    if q[1] > ca[1] - 0.105*s: q[1] = ca[1] - 0.105*s
                    pts.append(q.copy())
            _mechon(E, pts, rnd.uniform(0.009, 0.011)*s, 0.0035*s, tag, k=0.005)
        return
    if estilo == "coleta_larga":   # coleta lisa, larga y frondosa a media cabeza (Vale)
        base = ca + V(0, 0.092, 0.02)*s
        for u in _fib(170):
            p0 = C + u*Rv
            if not dentro(p0): continue
            def flujo(u_, p_): return _n(base - p_)
            pts = _camino(C, Rv, u, flujo, 9, 0.17, 0.004*s, 0.004*s, parar=lambda p_: np.linalg.norm(p_ - base) < 0.03*s)
            _mechon(E, pts, 0.009*s, 0.006*s, tag, k=0.006)
        E.toro(base, 0.019*s, 0.008*s, tag="liga", k=0.004, M=Mz(V(0, 1, 0.1)), prioridad=0.01)
        eje = [base, base + V(0, 0.035, -0.04)*s, base + V(0, 0.05, -0.12)*s, base + V(0, 0.05, -0.22)*s,
               base + V(0, 0.042, -0.32)*s, base + V(0, 0.03, -0.4)*s]
        for j in range(12):
            a0 = 2*np.pi*j/12
            pts = []
            for i, q in enumerate(eje):
                a = a0 + 0.08*i; rr = (0.02 + 0.006*np.sin(np.pi*i/5) - 0.002*i)*s
                pts.append(q + V(np.cos(a)*rr, np.sin(a)*rr*0.55, 0) + rnd.normal(0, 0.0012, 3)*s)
            _mechon(E, pts, 0.012*s, 0.0035*s, tag, k=0.005)
        return
    if estilo in ("coleta", "trenza", "chongo"):
        base = ca + (V(0, 0.075, 0.07) if estilo == "coleta" else V(0, 0.09, -0.04))*s
        for u in _fib(150):
            p0 = C + u*Rv
            if not dentro(p0): continue
            def flujo(u_, p_): return _n(base - p_)
            pts = _camino(C, Rv, u, flujo, 9, 0.17, 0.009*s, 0.006*s, parar=lambda p_: np.linalg.norm(p_ - base) < 0.03*s)
            _mechon(E, pts, 0.0095*s, 0.006*s, tag)
        if estilo == "coleta":       # coleta alta (Elena) hecha de mechones
            E.toro(base, 0.018*s, 0.008*s, tag="liga", k=0.004, M=Mz(V(0, 1, 0.4)), prioridad=0.01)
            eje = [base, base + V(0, 0.05, -0.02)*s, base + V(0, 0.075, -0.1)*s, base + V(0, 0.07, -0.2)*s, base + V(0, 0.055, -0.28)*s]
            for j in range(9):
                a0 = 2*np.pi*j/9
                pts = []
                for i, q in enumerate(eje):
                    a = a0 + 0.5*i; rr = (0.016 - 0.0025*i)*s
                    pts.append(q + V(np.cos(a)*rr, 0, np.sin(a)*rr*0.6) + rnd.normal(0, 0.002, 3)*s)
                _mechon(E, pts, 0.011*s, 0.003*s, tag)
        if estilo == "trenza":       # trenza larga (Vale)
            for i in range(13):
                lado = 1 if i % 2 else -1
                p = base + V(lado*0.009*s, 0.012*s - 0.004*i*s, -0.034*i*s)
                E.elip(p, ((0.022 - 0.0008*i)*s, (0.018 - 0.0006*i)*s, 0.024*s), tag=tag, k=0.004,
                       M=eje_a_matriz(V(1, 0, lado*0.5)), prioridad=0.005)
            fin = base + V(0, -0.04*s, -0.47*s)
            E.toro(fin + V(0, 0, 0.03*s), 0.012*s, 0.005*s, tag="liga", k=0.003, prioridad=0.01)
            for j in range(5):
                a = 2*np.pi*j/5
                E.cono(fin + V(0, 0, 0.025*s), fin + V(np.cos(a)*0.008, np.sin(a)*0.008, -0.055)*s, 0.006*s, 0.002*s, tag=tag, k=0.003, prioridad=0.005)
        return
    if estilo in ("suelto", "largo_negro"):
        zfin = cu[2] + (-0.03 if estilo == "suelto" else -0.2)*s
        for u in _fib(170):
            p0 = C + u*Rv
            if not dentro(p0): continue
            sx = 1.0 if u[0] >= 0 else -1.0
            def flujo(u_, p_, sx=sx): return _n(V(sx*0.8, 0.35, -1.0))
            pts = _camino(C, Rv, u, flujo, 6, 0.2, 0.01*s, 0.009*s)
            # cae libre hasta los hombros, por fuera de la cara y del cuello
            p = pts[-1].copy()
            largo = zfin + rnd.uniform(-0.03, 0.03)*s
            while p[2] > largo:
                q = p + V(0, 0, -0.03*s)
                rh = np.hypot(q[0] - C[0], q[1] - C[1])
                rmin = (0.085 if q[2] > ca[2] - 0.1*s else 0.075)*s
                if rh < rmin:
                    d = _n(V(q[0] - C[0], max(q[1] - C[1], 0.02), 0)); q[:2] = C[:2] + d[:2]*rmin
                if q[1] < ca[1] - 0.02*s and q[2] < ca[2] - 0.02*s: q[1] = ca[1] - 0.02*s   # no tapa la cara
                pts.append(q); p = q
            _mechon(E, pts, rnd.uniform(0.0095, 0.0125)*s, 0.004*s, tag)
        return

def _camino(C, Rv, u0, flujo, pasos, paso, h0, h1, parar=None):
    """Puntos de un mechón que sigue la forma del cráneo en la dirección del peinado."""
    u = _n(u0); pts = []
    for i in range(pasos + 1):
        h = h0 + (h1 - h0)*i/max(pasos, 1)
        p = C + u*Rv + u*h
        pts.append(p)
        if parar is not None and parar(p): break
        F = np.asarray(flujo(u, p), float)
        tg = F - (F @ u)*u
        if np.linalg.norm(tg) < 1e-6: break
        u = _n(u + _n(tg)*paso)
    return pts
