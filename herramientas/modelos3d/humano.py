"""Anatomía base sin cara (humanos e infectados) sobre una Escultura."""
import numpy as np
from sdf import Escultura, eje_a_matriz

V = lambda *a: np.array(a, float)

def marco_mano(J, lado):
    sx = 1 if lado == "L" else -1
    w0, d0 = np.array(J["muneca_" + lado]), np.array(J["dedos_" + lado])
    u = d0 - w0; u /= np.linalg.norm(u)
    afuera = V(sx, 0, 0); n = -(afuera - u * (afuera @ u)); n /= np.linalg.norm(n)   # palma hacia el muslo
    w = np.cross(u, n)
    if w[1] > 0: w = -w                                                             # pulgar al frente (-Y)
    return w0, u, n, w

def mano(E, J, lado, tipo="abierta", tag="piel", g=1.0, garras=None, dedos_tag=None, escala=1.0):
    """tipo: abierta | puno | agarre (cerrada alrededor de un mango) | garra."""
    E.region = "mano_" + lado
    w0, u, n, w = marco_mano(J, lado)
    e = 0.0105 * g * escala
    L = 0.17 * np.linalg.norm(np.array(J["dedos_" + lado]) - w0) / 0.17
    palma_c = w0 + u * 0.05 * escala + n * 0.003
    M = np.stack([u, w, n], 1)
    E.elip(palma_c, (0.052*escala, 0.041*escala*g, 0.017*escala*g), tag=tag, k=0.012, M=M)
    E.elip(w0 + u * 0.012, (0.025, 0.03*g, 0.017*g), tag=tag, k=0.015, M=M)        # muñeca
    largos = [0.078, 0.085, 0.08, 0.064]
    rot = {"abierta": (22, 28, 16), "puno": (88, 95, 70), "agarre": (80, 88, 60), "garra": (35, 55, 40), "telefono": (50, 50, 30)}[tipo]
    for i, off in enumerate((-0.027, -0.009, 0.009, 0.026)):
        E.region = f"dedo_{lado}{i}"
        base = palma_c + u * 0.047*escala + w * off * escala * g
        J[f"dedo_{lado}{i}_a"] = base.copy()
        dirn = u.copy(); p = base.copy(); Ls = np.array([0.45, 0.3, 0.25]) * largos[i] * escala
        if tipo == "abierta": dirn = (u + w * off * 0.9); dirn /= np.linalg.norm(dirn)
        for s in range(3):
            ang = np.radians(rot[s])
            d = dirn * np.cos(ang) + n * np.sin(ang) if s == 0 else d * np.cos(ang) + np.cross(np.cross(d, n), d) * 0 + n * np.sin(ang) if False else None
            # giro acumulado sobre el eje w (flexión hacia la palma)
            acum = np.radians(sum(rot[:s+1]))
            d = dirn * np.cos(acum) + n * np.sin(acum)
            q = p + d * Ls[s]
            r0 = e * (1.0 - 0.1*s); r1 = e * (0.9 - 0.1*s)
            E.cono(p, q, r0, r1, tag=(dedos_tag or tag), k=0.004)
            p = q
        J[f"dedo_{lado}{i}_b"] = p.copy()
        if garras:
            E.cono(p, p + d * 0.03 * escala, e*0.6, 0.0015, tag=garras, k=0.003)
    # pulgar
    E.region = f"dedo_{lado}4"
    tb = w0 + u * 0.028 + w * 0.032 * g * escala + n * 0.012
    tdir = (u * 0.6 + w * 0.6 + n * (0.5 if tipo in ("puno", "agarre") else 0.15)); tdir /= np.linalg.norm(tdir)
    t1 = tb + tdir * 0.038 * escala
    tdir2 = tdir + n * (0.9 if tipo in ("puno", "agarre") else 0.2) - w * (0.4 if tipo in ("puno", "agarre") else 0); tdir2 /= np.linalg.norm(tdir2)
    t2 = t1 + tdir2 * 0.032 * escala
    E.cono(tb, t1, e*1.25, e*1.05, tag=(dedos_tag or tag), k=0.008)
    E.cono(t1, t2, e*1.05, e*0.9, tag=(dedos_tag or tag), k=0.004)
    J[f"dedo_{lado}4_a"] = tb.copy(); J[f"dedo_{lado}4_b"] = t2.copy()
    if garras:
        E.cono(t2, t2 + tdir2 * 0.025, e*0.6, 0.0015, tag=garras, k=0.003)

def cuerpo(E, J, P):
    """Cuerpo desnudo de base (todo con la etiqueta de piel)."""
    s = P.get("s", 1); g = P.get("g", 1); an = P.get("an", 1); fem = P.get("fem", 0); flaco = P.get("flaco", 0)
    piel = "piel"
    c, ci, pe, cu, ca = (np.array(J[k]) for k in ("cadera", "cintura", "pecho", "cuello", "cabeza"))
    m = g * (1 - 0.15 * flaco)
    mp = 1 + (m - 1) * 0.35          # la cadera crece menos que el torso en gente grande
    cad_w = 1 + 0.12 * fem
    hom_w = 1 - 0.12 * fem
    E.region = "pelvis"
    # pelvis y glúteos: cadera más ancha que la cintura, glúteos redondos por detrás
    E.elip(c + V(0, 0.008, -0.008) * s, (0.128*mp*cad_w*s, 0.09*mp*s, 0.09*s), tag=piel, k=0.045)
    for sx in (1, -1):
        E.elip(c + V(sx*0.056*cad_w, 0.058, -0.052) * s, (0.07*mp*cad_w*s, (0.062 + 0.012*fem)*mp*s, 0.08*s), tag=piel, k=0.035)   # glúteo
        E.elip(c + V(sx*(0.085 + 0.015*fem)*cad_w, 0.0, -0.035) * s, ((0.04 + 0.01*fem)*mp*cad_w*s, 0.055*mp*s, 0.07*s), tag=piel, k=0.035)   # costado de la cadera
    E.region = "torso"
    panza = P.get("panza", 0)
    # cintura angosta: el torso forma una V (hombre) o un reloj de arena (mujer)
    cint = (0.112 - 0.012*fem + 0.045*panza) * mp
    E.elip(ci + V(0, -0.006 - 0.035*panza, -0.015) * s, (cint*s, (0.082 + 0.06*panza)*m*s, 0.11*s), tag=piel, k=0.05)
    E.elip(ci + V(0, -0.03 - 0.03*panza, 0.035) * s, ((0.085 + 0.03*panza)*m*s, (0.05 + 0.04*panza)*m*s, 0.12*s), tag=piel, k=0.04)   # abdomen
    E.elip(pe + V(0, 0.006, -0.005) * s, ((0.128 - 0.01*fem)*m*s, 0.094*m*s, 0.145*s), tag=piel, k=0.06)                              # caja torácica
    if not fem:
        for sx in (1, -1):
            E.elip(pe + V(sx*0.095, 0.03, -0.015) * s, (0.05*m*s, 0.055*m*s, 0.115*s), tag=piel, k=0.04)                                # dorsales
    for sx in (1, -1):
        E.elip(ci + V(sx*0.075, 0.0, -0.01) * s, (0.04*mp*s, 0.06*mp*s, 0.085*s), tag=piel, k=0.045)   # oblicuos
    for sx in (1, -1):   # clavículas: hombros rectos en lugar de caídos
        h = np.array(J["hombro_" + ("L" if sx > 0 else "R")])
        E.cono(cu + V(sx*0.025, -0.02, -0.05) * s, h + V(-sx*0.02, -0.012, 0.022) * s, 0.024*s, 0.022*s, tag=piel, k=0.02)
    E.elip(pe + V(0, -0.002, 0.085) * s, (0.16*m*hom_w*s, 0.088*m*s, 0.075*s), tag=piel, k=0.05)
    for sx in (1, -1):
        if fem:
            E.elip(pe + V(sx*0.06, -0.06, 0.035) * s, (0.055*s, 0.045*s*fem, 0.05*s), tag=piel, k=0.03)
        else:
            E.elip(pe + V(sx*0.068, -0.058, 0.07) * s, (0.068*m*s, 0.026*min(m, 1.05)*s, 0.045*s), tag=piel, k=0.035)
        E.elip(pe + V(sx*0.075, 0.07, 0.07) * s, (0.06*m*s, 0.028*s, 0.075*s), tag=piel, k=0.04)   # omóplatos
        h = np.array(J["hombro_" + ("L" if sx > 0 else "R")])
        E.cono(cu + V(sx*0.02, 0.018, -0.02) * s, h + V(-sx*0.035, 0.01, 0.025) * s, 0.048*m*s, 0.038*m*s, tag=piel, k=0.035)  # trapecio
        E.elip(h + V(sx*0.01, 0.0, -0.022) * s, (0.054*m*hom_w*s, 0.056*m*s, 0.066*s), tag=piel, k=0.03)            # deltoide
    E.region = "cuello"
    E.cono(cu + V(0, 0.01, -0.045) * s, cu + V(0, -0.005, 0.085) * s, 0.056*min(m, 1.2)*s, 0.047*s, tag=piel, k=0.03)
    E.region = "craneo"
    E.elip(ca + V(0, 0.012, 0.025) * s, (0.077*s, 0.096*s, 0.098*s), tag=piel, k=0.03)                # cráneo
    E.region = "cara"
    E.elip(ca + V(0, -0.024, -0.034) * s, (0.053*s, 0.058*s, 0.064*s), tag=piel, k=0.03)            # mandíbula (más angosta que el cráneo)
    E.elip(ca + V(0, -0.054, -0.086) * s, (0.022*s, 0.021*s, 0.019*s), tag=piel, k=0.025)             # barbilla
    for sx in (1, -1):
        E.elip(ca + V(sx*0.077, 0.012, -0.005) * s, (0.01*s, 0.022*s, 0.031*s), tag=piel, k=0.008)      # orejas
        E.elip(ca + V(sx*0.043, -0.052, -0.012) * s, (0.017*s, 0.018*s, 0.014*s), tag=piel, k=0.018)    # pómulos discretos
    # brazos
    for lado, sx in (("L", 1), ("R", -1)):
        h, co, mu = (np.array(J[k + "_" + lado]) for k in ("hombro", "codo", "muneca"))
        ua = co - h; ua /= np.linalg.norm(ua); Mu = eje_a_matriz(ua, V(0, -1, 0))
        E.region = "brazo_" + lado
        E.cono(h + ua*0.01, co, 0.046*m*s, 0.034*m*s, tag=piel, k=0.03)
        E.elip(h + (co - h)*0.55 + V(0, -0.012, 0)*s, (0.07*s, 0.034*m*s, 0.032*m*s), tag=piel, k=0.03, M=Mu)   # bíceps
        E.elip(h + (co - h)*0.45 + V(0, 0.014, 0)*s, (0.08*s, 0.03*m*s, 0.034*m*s), tag=piel, k=0.03, M=Mu)     # tríceps
        fa = mu - co; fa /= np.linalg.norm(fa); Mf = eje_a_matriz(fa, V(0, -1, 0))
        E.region = "antebrazo_" + lado
        E.cono(co, mu, 0.036*m*s, 0.024*m*s, tag=piel, k=0.025)
        E.elip(co + (mu - co)*0.28, (0.07*s, 0.036*m*s, 0.03*m*s), tag=piel, k=0.03, M=Mf)                       # antebrazo
    # piernas
    for lado, sx in (("L", 1), ("R", -1)):
        cd, ro, tb = (np.array(J[k + "_" + lado]) for k in ("cad", "rod", "tob"))
        E.region = "muslo_" + lado
        E.cono(cd + V(sx*0.004, 0, 0.02)*s, ro + V(0, 0, 0.03)*s, 0.074*m*cad_w*s, 0.052*m*s, tag=piel, k=0.05)
        th = ro - cd; th /= np.linalg.norm(th); Mt = eje_a_matriz(th, V(0, -1, 0))
        E.elip(cd + (ro - cd)*0.42 + V(0, -0.02, 0)*s, (0.15*s, 0.055*m*s, 0.06*m*s), tag=piel, k=0.04, M=Mt)       # cuádriceps
        E.elip(cd + (ro - cd)*0.38 + V(-sx*0.012, 0.015, 0)*s, (0.12*s, 0.042*m*s, 0.045*m*s), tag=piel, k=0.04, M=Mt)  # aductores
        E.elip(cd + (ro - cd)*0.8 + V(-sx*0.012, -0.012, 0)*s, (0.075*s, 0.04*m*s, 0.042*m*s), tag=piel, k=0.035, M=Mt)  # vasto interno, sobre la rodilla
        E.region = "pierna_" + lado
        E.elip(ro + V(0, -0.014, 0.008)*s, (0.036*m*s, 0.03*m*s, 0.04*s), tag=piel, k=0.03)                         # rodilla
        E.cono(ro + V(0, 0, 0.02)*s, tb + V(0, 0, 0.01)*s, 0.046*m*s, 0.025*m*s, tag=piel, k=0.035)
        E.elip(ro + (tb - ro)*0.27 + V(0, 0.02, 0)*s, (0.045*m*s, 0.044*m*s, 0.105*s), tag=piel, k=0.045)         # pantorrilla
        E.elip(tb + V(0, 0, 0.005)*s, (0.03*s, 0.035*s, 0.03*s), tag=piel, k=0.02)                               # tobillo

def pie_descalzo(E, J, lado, s=1, tag="piel"):
    E.region = "pie_" + lado
    tb, pu = np.array(J["tob_" + lado]), np.array(J["punta_" + lado])
    E.elip(tb + V(0, 0.015, -0.045)*s, (0.033*s, 0.04*s, 0.03*s), tag=tag, k=0.02)
    E.cono(tb + V(0, 0.0, -0.05)*s, pu + V(0, 0.02, 0.0)*s, 0.03*s, 0.025*s, tag=tag, k=0.03)

def zapato(E, J, lado, s=1, tag="zapato", suela="suela", alto=False, tenis=True):
    E.region = "pie_" + lado
    tb, pu = np.array(J["tob_" + lado]), np.array(J["punta_" + lado])
    talon = tb + V(0, 0.045, -0.05)*s
    E.elip(talon, (0.042*s, 0.045*s, 0.04*s), tag=tag, k=0.03)
    E.cono(talon + V(0, -0.02, 0.005)*s, pu + V(0, 0.025, 0.012)*s, 0.044*s, 0.038*s, tag=tag, k=0.035)
    E.elip(pu + V(0, 0.02, 0.012)*s, (0.046*s, 0.055*s, 0.032*s), tag=tag, k=0.03)
    E.cono(tb + V(0, 0.01, -0.03)*s, tb + V(0, 0.0, (0.06 if alto else 0.02))*s, 0.042*s, 0.04*s, tag=tag, k=0.03)   # caña / lengüeta
    largo = np.linalg.norm((pu - talon)[:2]) + 0.06*s
    centro = (talon + pu)/2 + V(0, 0.0, 0)*s; centro[2] = 0.011*s
    d = pu - talon; d[2] = 0; d /= np.linalg.norm(d)
    lado_v = np.cross(d, V(0, 0, 1)); E.caja(centro, (0.095*s, largo, 0.026*s), tag=suela, k=0.006, redondeo=0.011, M=np.stack([lado_v, d, V(0, 0, 1)], 1))
    if tenis:
        for i in range(4):  # agujetas en relieve
            pc = tb + V(0, -0.03 - 0.022*i, -0.004 - 0.006*i)*s + V(0, 0, 0.012)*s
            E.cono(pc + V(-0.018, 0, 0)*s, pc + V(0.018, 0, 0)*s, 0.0035*s, 0.0035*s, tag="agujeta", k=0.002)


def _con_reset(f):
    def g(E, *a, **k):
        try: return f(E, *a, **k)
        finally: E.region = None
    g.__name__ = f.__name__
    return g

mano = _con_reset(mano); cuerpo = _con_reset(cuerpo); zapato = _con_reset(zapato); pie_descalzo = _con_reset(pie_descalzo)
