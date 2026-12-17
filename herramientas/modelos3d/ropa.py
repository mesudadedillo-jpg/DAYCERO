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
    zcorte = {"cintura": ci[2] - 0.02*s, "cadera": ca[2] - 0.035*s, "muslo": ca[2] - 0.11*s}[hasta]
    zc = cu[2] + (0.05 if cuello == "alto" else 0.012 if cuello == "redondo" else -0.02)*s
    cortes = [((0, 0, zcorte), (0, 0, -1)), ((0, 0, zc), (0, 0, 1))]
    E.capa({"torso", "pelvis", "cuello"}, t + holgura, tag, k=k, cortes=cortes)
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

def pantalon(E, J, tag, t=0.01, largo="largo", s=1.0, holgura=0.0, cinturon=None, k=0.012, bastilla=True):
    ci = np.array(J["cintura"])
    ztop = ci[2] - 0.035*s
    regiones = {"pelvis", "muslo_L", "muslo_R"}
    cortes_base = [((0, 0, ztop), (0, 0, 1))]
    if largo == "largo":
        regiones |= {"pierna_L", "pierna_R"}
    E.capa({"pelvis"}, t + holgura, tag, k=k, cortes=cortes_base)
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
        E.capa({"pelvis", "torso"}, t + holgura + 0.006*s, cinturon, k=0.004,
               cortes=[((0, 0, ztop + 0.008*s), (0, 0, 1)), ((0, 0, ztop - 0.03*s), (0, 0, -1))], prioridad=0.004)
        E.caja((0, -0.115*s - t, ztop - 0.012*s), (0.055*s, 0.012*s, 0.038*s), tag="metal", k=0.003, redondeo=0.004, prioridad=0.01)

def capucha_caida(E, J, tag, s=1.0, t=0.012):
    cu = np.array(J["cuello"])
    E.toro(cu + V(0, 0.05*s, -0.02*s), 0.075*s, 0.03*s, tag=tag, k=0.02, M=Mz(V(0, 0.6, 1)))
    E.elip(cu + V(0, 0.095*s, -0.06*s), (0.1*s, 0.035*s, 0.075*s), tag=tag, k=0.025)

def capucha_puesta(E, J, tag, s=1.0, sombra="hueco"):
    ca = np.array(J["cabeza"])
    E.capa({"craneo", "cara"}, 0.03*s, tag, k=0.02, cortes=[(ca + V(0, -0.05*s, 0), (0, -1, 0.35))])
    E.elip(ca + V(0, 0.03*s, -0.1*s), (0.1*s, 0.1*s, 0.06*s), tag=tag, k=0.03)
    E.elip(ca + V(0, -0.025*s, -0.005*s), (0.062*s, 0.06*s, 0.085*s), tag=sombra, k=0.004, prioridad=0.02)

def bolsa_canguro(E, J, tag, s=1.0, t=0.012):
    ci = np.array(J["cintura"])
    M = base(V(1, 0, 0), V(0, -1, -0.12), V(0, -0.12, 1))
    E.caja(ci + V(0, -0.1*s - t, 0.0*s), (0.2*s, 0.014*s, 0.12*s), tag=tag, k=0.014, redondeo=0.007, M=M, prioridad=0.004)

def cordones(E, J, s=1.0, tag="cordon"):
    cu = np.array(J["cuello"])
    for sx in (1, -1):
        a = cu + V(sx*0.03*s, -0.06*s, 0.0*s); b = a + V(sx*0.004, -0.03*s, -0.15*s)
        E.cono(a, b, 0.0045*s, 0.004*s, tag=tag, k=0.002, prioridad=0.01)
        E.elip(b, 0.008*s, tag="metal", k=0.002, prioridad=0.01)

def pelo(E, J, estilo, s=1.0, tag="pelo", rnd=None):
    ca = np.array(J["cabeza"]); cu = np.array(J["cuello"])
    rnd = rnd or np.random.default_rng(1)
    frente = (ca + V(0, -0.07*s, 0.055*s), _n(V(0, -1, -0.75)))      # línea del nacimiento
    nuca = (ca + V(0, 0.07*s, -0.075*s), _n(V(0, 0.35, -1)))
    patilla = [(ca + V(sx*0.07*s, -0.035*s, -0.035*s), _n(V(sx*0.1, -1, -0.8))) for sx in (1, -1)]
    if estilo == "calvo": return
    grosor = {"rapado": 0.004, "corto": 0.014, "desgrenado": 0.018}.get(estilo, 0.012)
    if estilo == "coronilla":   # calvo de la coronilla (Ortega): solo los lados y la nuca
        E.capa({"craneo"}, 0.008*s, tag, k=0.01, cortes=[frente, (ca + V(0, 0, 0.055*s), (0, 0, 1))], prioridad=0.004)
        return
    E.capa({"craneo"}, grosor*s, tag, k=0.012, cortes=[frente, nuca] + patilla, prioridad=0.004)
    if estilo == "corto":
        for i in range(9):  # mechones en la parte de arriba
            a = rnd.uniform(-0.6, 0.6); b = rnd.uniform(0.1, 0.9)
            p = ca + V(np.sin(a)*0.06*s, -0.03*s + 0.08*s*b, 0.095*s - 0.04*b*s)
            E.elip(p, (0.022*s, 0.04*s, 0.014*s), tag=tag, k=0.012, M=eje_a_matriz(V(0.3*a, -1, 0.3)), prioridad=0.004)
    if estilo == "desgrenado":
        for i in range(22):
            a = rnd.uniform(0, 2*np.pi); b = rnd.uniform(0.15, 1.3)
            dirn = V(np.cos(a)*np.sin(b)*0.8, np.sin(a)*np.sin(b), np.cos(b))
            if dirn[1] < -0.45 and dirn[2] < 0.6: continue
            p = ca + V(0, 0.012*s, 0.02*s) + dirn*V(0.085, 0.1, 0.105)*s
            E.cono(p, p + _n(dirn + V(0, 0.3, -0.6))*0.05*s, 0.013*s, 0.003*s, tag=tag, k=0.01, prioridad=0.004)
    if estilo == "fleco":        # Iván: el pelo le tapa la cara
        for i in range(11):
            x = -0.06 + 0.012*i
            p = ca + V(x*s, -0.07*s, 0.07*s)
            q = ca + V((x*1.15)*s, -0.1*s, (-0.03 - 0.02*np.cos(i))*s)
            E.cono(p, q, 0.013*s, 0.006*s, tag=tag, k=0.012, prioridad=0.006)
        for sx in (1, -1):
            E.cono(ca + V(sx*0.075*s, -0.02*s, 0.04*s), ca + V(sx*0.085*s, -0.03*s, -0.07*s), 0.015*s, 0.006*s, tag=tag, k=0.012, prioridad=0.006)
    if estilo in ("coleta", "trenza", "suelto", "chongo"):
        for i in range(10):     # raya en medio y mechones peinados hacia atrás
            x = (-0.055 + 0.012*i)*s
            E.cono(ca + V(x, -0.07*s, 0.06*s), ca + V(x*1.1, 0.06*s, 0.06*s), 0.012*s, 0.012*s, tag=tag, k=0.012, prioridad=0.005)
    if estilo == "coleta":       # coleta alta (Elena)
        base = ca + V(0, 0.075*s, 0.07*s)
        E.toro(base, 0.018*s, 0.008*s, tag="liga", k=0.004, M=Mz(V(0, 1, 0.4)), prioridad=0.01)
        pts = [base, base + V(0, 0.05, -0.02)*s, base + V(0, 0.075, -0.1)*s, base + V(0, 0.07, -0.2)*s, base + V(0, 0.055, -0.27)*s]
        rr = [0.026, 0.03, 0.026, 0.018, 0.006]
        for a, b, r1, r2 in zip(pts, pts[1:], rr, rr[1:]):
            E.cono(a, b, r1*s, r2*s, tag=tag, k=0.012, prioridad=0.005)
    if estilo == "trenza":       # trenza larga (Vale)
        base = ca + V(0, 0.09*s, -0.04*s)
        for i in range(13):
            lado = 1 if i % 2 else -1
            p = base + V(lado*0.009*s, 0.012*s - 0.004*i*s, -0.034*i*s)
            E.elip(p, ((0.022 - 0.0008*i)*s, (0.018 - 0.0006*i)*s, 0.024*s), tag=tag, k=0.008,
                   M=eje_a_matriz(V(1, 0, lado*0.5)), prioridad=0.005)
        fin = base + V(0, -0.04*s, -0.47*s)
        E.toro(fin + V(0, 0, 0.03*s), 0.012*s, 0.005*s, tag="liga", k=0.003, prioridad=0.01)
        E.cono(fin + V(0, 0, 0.025*s), fin - V(0, 0, 0.04*s), 0.012*s, 0.004*s, tag=tag, k=0.006, prioridad=0.005)
    if estilo == "suelto":       # largo y suelto hasta los hombros
        E.elip(ca + V(0, 0.05*s, -0.08*s), (0.095*s, 0.06*s, 0.14*s), tag=tag, k=0.03, cortes=[(ca + V(0, 0, -0.22*s), (0, 0, -1))], prioridad=0.005)
        for sx in (1, -1):
            E.cono(ca + V(sx*0.07*s, -0.01*s, 0.03*s), ca + V(sx*0.085*s, 0.02*s, -0.17*s), 0.022*s, 0.016*s, tag=tag, k=0.02, prioridad=0.005)
    if estilo == "largo_negro":  # Camila: largo, liso
        E.elip(ca + V(0, 0.055*s, -0.13*s), (0.1*s, 0.055*s, 0.2*s), tag=tag, k=0.03, cortes=[(ca + V(0, 0, -0.34*s), (0, 0, -1))], prioridad=0.005)
        for sx in (1, -1):
            E.cono(ca + V(sx*0.072*s, -0.012*s, 0.03*s), ca + V(sx*0.1*s, 0.01*s, -0.3*s), 0.022*s, 0.014*s, tag=tag, k=0.02, prioridad=0.005)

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
            off = V(sx*np.cos(a)*0.11, np.sin(a)*0.11, 0)*s
            if ang == -60: off = V(sx*0.07, -0.1, 0)*s
            L = largo*s*(1 - rota*rnd.uniform(0, 0.6))
            c = cd + off + th*(L/2 - 0.02*s)
            nrm = _n(V(off[0], off[1], 0))
            tan = np.cross(V(0, 0, 1), nrm)
            M = np.stack([tan, nrm, -th], 1)
            E.caja(c, (0.12*s, 0.012*s, L), tag=tag, k=0.012, redondeo=0.005, M=M, prioridad=0.006)
