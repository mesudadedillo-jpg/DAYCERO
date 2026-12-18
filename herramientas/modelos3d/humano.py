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
    rot = {"abierta": (22, 28, 16), "relajada": (30, 40, 26), "puno": (88, 95, 70), "agarre": (80, 88, 60), "garra": (35, 55, 40), "telefono": (50, 50, 30)}[tipo]
    for i, off in enumerate((-0.027, -0.009, 0.009, 0.026)):
        E.region = f"dedo_{lado}{i}"
        base = palma_c + u * 0.047*escala + w * off * escala * g
        J[f"dedo_{lado}{i}_a"] = base.copy()
        dirn = u.copy(); p = base.copy(); Ls = np.array([0.45, 0.3, 0.25]) * largos[i] * escala
        if tipo in ("abierta", "relajada"): dirn = (u + w * off * 0.9); dirn /= np.linalg.norm(dirn)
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
    n0 = len(E.prims)
    c, ci, pe, cu, ca = (np.array(J[k]) for k in ("cadera", "cintura", "pecho", "cuello", "cabeza"))
    m = g * (1 - 0.15 * flaco)
    mp = 1 + (m - 1) * 0.35          # la cadera crece menos que el torso en gente grande
    cad_w = 1 + 0.12 * fem
    hom_w = 1 - 0.12 * fem
    af = 1 - 0.18*fem                 # brazos y cuello más finos en mujer
    lf = 1 - 0.08*fem                 # piernas (bajo el muslo alto) más esbeltas en mujer
    ma = 1 - fem                      # 1 = hombre: hombros, brazos y piernas más fuertes (forma de V)
    am = 1 - 0.06*ma
    mb = P.get("gb", m)                # grosor de brazos (por defecto el del cuerpo)
    mpi = P.get("gp", m)               # grosor de piernas
    E.region = "pelvis"
    panza = P.get("panza", 0)
    # tronco bajo hecho de una sola pieza: secciones elípticas que cambian con curvas suaves (sin bultos sueltos)
    zc = float(J["cad_L"][2]); zp = float(c[2]); zi = float(ci[2]); zt = float(pe[2]) - 0.02*s
    alt = np.array([zc - 0.07*s, zc - 0.045*s, zc, zp, zp + 0.05*s, zi, float(pe[2]) - 0.1*s, zt, zt + 0.09*s])
    if fem:
        RXk = np.array([0.07, 0.12, 0.148, 0.145, 0.117, 0.105, 0.112, 0.118, 0.07]); RYk = np.array([0.045, 0.072, 0.097, 0.097, 0.086, 0.08, 0.084, 0.088, 0.055])
        CYk = np.array([0.006, 0.008, 0.015, 0.014, 0.006, -0.002, 0.002, 0.004, 0.006])
    else:
        RXk = np.array([0.07, 0.128, 0.147, 0.147, 0.146, 0.142, 0.146, 0.15, 0.09]); RYk = np.array([0.045, 0.072, 0.095, 0.097, 0.093, 0.09, 0.092, 0.094, 0.06])
        CYk = np.array([0.004, 0.005, 0.012, 0.012, 0.006, 0.0, 0.004, 0.006, 0.008])
    RXk = RXk * np.array([mp]*6 + [m, m, m]); RYk = RYk * np.array([mp]*6 + [m, m, m])
    RXk[4:6] += 0.045*panza; RYk[4:6] += 0.06*panza; CYk[4:6] -= 0.035*panza
    from scipy.interpolate import PchipInterpolator as _pc
    zz = np.linspace(alt[0], alt[-1], 48)
    Ptr = np.stack([np.zeros_like(zz), _pc(alt, CYk*s)(zz), zz], 1)
    E.tubo(Ptr, _pc(alt, RXk*s)(zz), _pc(alt, RYk*s)(zz), np.tile([1.0, 0, 0], (len(zz), 1)), tag=piel, k=0.07)
    # tamaño de glúteo: el maniquí base usa el de la referencia; los personajes vestidos, uno más discreto
    gl = P.get("gluteo", 1.0 if P.get("sin_rasgos") else 0.84)
    # glúteos: volúmenes redondos que nacen suaves de la espalda baja, sin pliegues tallados
    for sx in (1, -1):
        if fem:
            E.elip(V(sx*0.07*mp, 0.068*mp*gl, 0)*s + V(0, 0, zc + 0.012*s), (0.088*mp*gl*s, 0.09*mp*gl*s, 0.092*gl*s), tag=piel, k=0.08)        # glúteo mayor
        else:
            E.elip(V(sx*0.058, 0.064*gl, 0)*s + V(0, 0, zc + 0.004*s), (0.062*gl*s, 0.066*gl*s, 0.074*gl*s), tag=piel, k=0.07)                # glúteo mayor
    yb = (0.068 + 0.09)*mp*gl - 0.004 if fem else (0.064 + 0.066)*gl - 0.004
    E.elip(V(0, yb, 0)*s + V(0, 0, zc - 0.02*s), (0.004*s, 0.012*s, 0.06*s), tag=piel, k=0.03, op="resta")       # separación suave entre glúteos
    E.region = "torso"
    E.elip(pe + V(0, 0.006, -0.025) * s, ((0.152 - 0.038*fem)*m*s, (0.09 - 0.006*fem)*m*s, 0.175*s), tag=piel, k=0.07)                   # caja torácica
    if not fem:
        for sx in (1, -1):
            a_ = np.radians(22); Md = np.stack([V(np.cos(a_), 0, -sx*np.sin(a_)), V(0, 1, 0), V(sx*np.sin(a_), 0, np.cos(a_))], 1)
            E.elip(pe + V(sx*0.088, 0.022, 0.0) * s, (0.056*m*s, 0.044*m*s, 0.16*s), tag=piel, k=0.1, M=Md)                                  # dorsales: la V
    E.elip(pe + V(0, 0.0, 0.08) * s, ((0.148 - 0.028*fem)*m*s, (0.074 - 0.014*fem)*m*s, 0.08*s), tag=piel, k=0.08)   # parte alta del pecho y espalda
    for sx in (1, -1):
        h = np.array(J["hombro_" + ("L" if sx > 0 else "R")])
        E.cono(cu + V(sx*0.025, -0.02, -0.05) * s, h + V(-sx*0.045, -0.012, 0.018) * s, 0.024*s, 0.02*s, tag=piel, k=0.03)   # clavícula
        if fem:
            E.elip(pe + V(sx*0.066, -0.07, 0.05) * s, (0.054*s, 0.064*s*fem, 0.056*s), tag=piel, k=0.03)                        # busto
        else:
            E.elip(pe + V(sx*0.064, -0.056, 0.05) * s, (0.072*m*s, 0.036*min(m, 1.05)*s, 0.056*s), tag=piel, k=0.045)              # pectoral
        E.elip(pe + V(sx*0.07, 0.036, 0.07) * s, (0.052*m*s, 0.028*s, 0.06*s), tag=piel, k=0.08)                                # omóplato
        E.cono(cu + V(sx*0.015, 0.02, -0.01) * s, h + V(-sx*0.06, 0.012, -0.024) * s, (0.036 - 0.002*fem)*m*s, (0.021 - 0.001*fem)*m*s, tag=piel, k=0.045)   # trapecio
        E.region = "brazo_" + ("L" if sx > 0 else "R")     # el deltoide se mueve con el brazo
        E.elip(h + V(sx*(0.0 - 0.008*fem), 0.0, -0.044) * s, ((0.05 - 0.004*ma)*mb*hom_w*s, (0.052 + 0.002*ma)*mb*af*s, (0.058 - 0.004*ma)*s), tag=piel, k=0.09)      # deltoide
        E.region = "torso"
    E.region = "cuello"
    E.cono(cu + V(0, 0.012, -0.05) * s, cu + V(0, -0.005, 0.085) * s, (0.068 - 0.014*fem)*min(m, 1.2)*s, (0.054 - 0.01*fem)*s, tag=piel, k=0.035)
    E.region = "craneo"
    ce = P.get("cab_escala", 1)
    E.elip(ca + V(0, 0.012, 0.028*ce) * s, (0.072*P.get("cab_ancho", 1)*ce*s, 0.094*ce*s, 0.102*ce*s), tag=piel, k=0.03)                # cráneo
    E.region = "cara"
    E.elip(ca + V(0, -0.024*ce, -0.036*ce) * s, (0.05*P.get("cab_ancho", 1)**1.5*ce*s, 0.058*ce*s, 0.066*ce*s), tag=piel, k=0.03)            # mandíbula (más angosta que el cráneo)
    if not P.get("sin_rasgos"): E.elip(ca + V(0, -0.054, -0.086) * s, (0.022*s, 0.021*s, 0.019*s), tag=piel, k=0.025)             # barbilla
    for sx in ((1, -1) if not P.get("sin_rasgos") else ()):
        E.elip(ca + V(sx*0.07, 0.012, -0.008) * s, (0.0075*s, 0.015*s, 0.023*s), tag=piel, k=0.01)      # orejas
        E.elip(ca + V(sx*0.043, -0.052, -0.012) * s, (0.017*s, 0.018*s, 0.014*s), tag=piel, k=0.018)    # pómulos discretos
    # brazos
    for lado, sx in (("L", 1), ("R", -1)):
        h, co, mu = (np.array(J[k + "_" + lado]) for k in ("hombro", "codo", "muneca"))
        ua = co - h; ua /= np.linalg.norm(ua); Mu = eje_a_matriz(ua, V(0, -1, 0))
        E.region = "brazo_" + lado
        E.cono(h + ua*0.01, co, 0.045*mb*af*am*s, 0.034*mb*af*am*s, tag=piel, k=0.035)
        E.elip(h + (co - h)*0.55 + V(0, -0.014, 0)*s, (0.08*s, 0.04*mb*af*am*s, 0.038*mb*af*am*s), tag=piel, k=0.035, M=Mu)   # bíceps
        E.elip(h + (co - h)*0.42 + V(0, 0.016, 0)*s, (0.09*s, 0.036*mb*af*am*s, 0.04*mb*af*am*s), tag=piel, k=0.035, M=Mu)     # tríceps
        fa = mu - co; fa /= np.linalg.norm(fa); Mf = eje_a_matriz(fa, V(0, -1, 0))
        E.region = "antebrazo_" + lado
        E.cono(co, mu, 0.04*mb*af*am*s, 0.026*mb*af*am*s, tag=piel, k=0.03)
        E.elip(co + (mu - co)*0.28, (0.08*s, 0.044*mb*af*am*s, 0.035*mb*af*am*s), tag=piel, k=0.035, M=Mf)                     # antebrazo
    # piernas: cada una en dos tramos de sección suave (muslo y pantorrilla), sin piezas sueltas en la rodilla
    from scipy.interpolate import PchipInterpolator as _pc
    for lado, sx in (("L", 1), ("R", -1)):
        cd, ro, tb = (np.array(J[k + "_" + lado]) for k in ("cad", "rod", "tob"))
        E.region = "muslo_" + lado
        A = cd + V(-sx*0.006, 0.0, 0.035)*s
        dk = (ro - A) / np.linalg.norm(ro - A); ro_m = ro + dk*0.035*s
        tt = np.array([0, 0.1, 0.3, 0.6, 0.85, 1.0])
        if fem: rx = [0.072, 0.094, 0.098, 0.086, 0.064, 0.053]; ry = [0.07, 0.094, 0.112, 0.097, 0.07, 0.055]
        else:   rx = [0.066, 0.08, 0.09, 0.082, 0.062, 0.054]; ry = [0.068, 0.09, 0.108, 0.094, 0.068, 0.055]
        cyk = np.array([0.006, 0.004, -0.008, -0.014, -0.006, -0.006])
        u = np.linspace(0, 1, 40)
        Pm = A + np.outer(u, ro_m - A); Pm[:, 1] += _pc(tt, cyk*s)(u)
        E.tubo(Pm, _pc(tt, np.array(rx)*mpi*s)(u), _pc(tt, np.array(ry)*mpi*s)(u), np.tile([sx, 0, 0], (len(u), 1)), tag=piel, k=0.05)
        E.region = "pierna_" + lado
        B = tb + V(0, 0, -0.012)*s
        tt = np.array([0, 0.08, 0.3, 0.55, 0.85, 1.0])
        rx = np.array([0.053, 0.054, 0.064 + 0.004*ma, 0.054, 0.036, 0.03])*mpi*lf; ry = np.array([0.055, 0.056, 0.076 + 0.004*ma, 0.058, 0.037, 0.031])*mpi*lf
        cyk = np.array([-0.006, -0.004, 0.012, 0.008, 0.002, 0.0])
        ds_ = (B - ro) / np.linalg.norm(B - ro); ro_p = ro - ds_*0.035*s
        Pp = ro_p + np.outer(u, B - ro_p); Pp[:, 1] += _pc(tt, cyk*s)(u)
        E.tubo(Pp, _pc(tt, rx*s)(u), _pc(tt, ry*s)(u), np.tile([sx, 0, 0], (len(u), 1)), tag=piel, k=0.04)

def pie_descalzo(E, J, lado, s=1, tag="piel"):
    """Pie largo y plano: una sola pieza de talón a dedos con sección suave, planta plana en el piso."""
    from scipy.interpolate import PchipInterpolator as _pc
    E.region = "pie_" + lado
    tb, pu = np.array(J["tob_" + lado]), np.array(J["punta_" + lado])
    d = pu - tb; d[2] = 0; d /= np.linalg.norm(d)
    lv = np.cross(d, V(0, 0, 1)); lv /= np.linalg.norm(lv)
    H = tb.copy(); H[2] = 0; H = H - d*0.05*s
    T = pu.copy(); T[2] = 0; T = T + d*0.012*s
    tt = np.array([0, 0.15, 0.45, 0.72, 0.9, 1.0])
    rx = np.array([0.026, 0.031, 0.035, 0.043, 0.04, 0.03])*s
    ry = np.array([0.03, 0.04, 0.034, 0.021, 0.016, 0.012])*s
    u = np.linspace(0, 1, 18)
    P_ = H + np.outer(u, T - H); P_[:, 2] = _pc(tt, ry)(u)
    E.tubo(P_, _pc(tt, rx)(u), _pc(tt, ry)(u), np.tile(lv, (len(u), 1)), tag=tag, k=0.02)
    E.elip(tb + V(0, 0.004, -0.012)*s, (0.028*s, 0.032*s, 0.04*s), tag=tag, k=0.03)                      # tobillo que une pierna y pie
    base = (H + T) / 2; base[2] = -0.03*s
    E.caja(base, (0.14*s, 0.4*s, 0.064*s), tag=tag, k=0.004, redondeo=0.0, op="resta")                     # planta plana sobre el piso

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
