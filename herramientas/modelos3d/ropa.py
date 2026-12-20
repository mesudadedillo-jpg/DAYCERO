"""Ropa y pelo como capas de la escultura."""
import numpy as np
from sdf import eje_a_matriz

def base(x, y, z):
    return np.stack([_n(x), _n(y), _n(z)], 1)

def Mz(d):
    return eje_a_matriz(d)[:, [1, 2, 0]]
V = lambda *a: np.array(a, float)

def _n(v): v = np.asarray(v, float); return v / np.linalg.norm(v)


# ------------------------------------------------------------------ tela suelta (no licra)
# La capa sigue cada curva del cuerpo (se ve como licra). Encima de ella va una "caída": un tubo que baja recto
# desde el pecho, los hombros o el muslo, con el ancho de la parte más ancha que cubre. Así la tela no se mete en la
# cintura ni marca el bíceps o la pantorrilla. El borde de abajo es una cáscara delgada (se ve el grueso real de la tela).
SUELTA = True

def _ropa_regiones(E):
    return {p.region for p in E.prims if p.region and (p.region.startswith("capa_") and not p.region.startswith(("capa_pelo", "capa_rapado")))} | {"torso", "pelvis", "cuello"}

def _medir_seccion(E, regiones, c, dirs, lejos):
    """Distancia desde c hasta la superficie más externa (de esas regiones) en cada dirección."""
    prims = [p for p in E.prims if p.region in regiones and p.op == "union"]
    out = []
    for d in dirs:
        d = _n(d); xs = np.arange(lejos, 0, -0.002)
        P = np.asarray(c, float)[None, :] + xs[:, None]*d[None, :]
        D = np.min([p.dist(P) for p in prims], 0)
        i = np.argmax(D <= 0); out.append(xs[i] if D[i] <= 0 else 0.0)
    return out

def _caida_torso(E, J, tag, z_arriba, z_abajo, holgura, s, labio=True):
    """holgura: grosor total de la prenda sobre el cuerpo (se mide el cuerpo, no las capas, para no tocar los brazos)."""
    from scipy.interpolate import PchipInterpolator as _pc
    regs = {"torso", "pelvis", "muslo_L", "muslo_R"}
    zs = np.linspace(z_arriba, z_abajo, 9)
    RX, RY, CY = [], [], []
    for z in zs:
        xp, xm, yp, ym = _medir_seccion(E, regs, V(0, 0, z), [V(1, 0, 0), V(-1, 0, 0), V(0, 1, 0), V(0, -1, 0)], 0.26*s)
        RX.append(min(max(xp, xm), 0.24*s)); RY.append((yp + ym)/2); CY.append((yp - ym)/2)
    RX = np.maximum.accumulate(np.array(RX)) + holgura          # de arriba hacia abajo nunca se angosta: cae recta
    RY = np.maximum.accumulate(np.array(RY)) + holgura*0.8
    CY = np.array(CY)
    zz = np.linspace(z_arriba, z_abajo, 24)
    f = lambda K: _pc(zs[::-1], np.asarray(K)[::-1])(zz)
    P = np.stack([np.zeros_like(zz), f(CY), zz], 1)
    X = np.tile([1.0, 0, 0], (len(zz), 1))
    E.tubo(P, f(RX), f(RY), X, tag=tag, k=0.02, cortes=[((0, 0, z_arriba), (0, 0, 1)), ((0, 0, z_abajo + (0.012*s if labio else 0)), (0, 0, -1))],
           prioridad=0.005, region="capa_" + tag)
    if labio:   # borde de la tela: cáscara delgada un poco más abajo, con hueco hacia el cuerpo
        zl = np.linspace(z_abajo + 0.04*s, z_abajo - 0.006*s, 5)
        fl = lambda K: _pc(zs[::-1], np.asarray(K)[::-1])(np.clip(zl, z_abajo, z_arriba))
        Pl = np.stack([np.zeros_like(zl), fl(CY), zl], 1)
        E.tubo(Pl, fl(RX) + 0.002*s, fl(RY) + 0.002*s, np.tile([1.0, 0, 0], (5, 1)), tag=tag, k=0.004,
               cortes=[((0, 0, z_abajo - 0.006*s), (0, 0, -1))], prioridad=0.006, hueco=0.0028*s, region="capa_" + tag)
    return zs, RX, RY, CY

def _caida_tramo(E, a, b, tag, regs, holgura, s, rmin=0.0, fin_labio=False, afuera=None, k=0.015, rmax=None, taper=None):
    """Tramo recto de manga o pierna de a a b, con el ancho de la parte más gruesa del tramo."""
    a, b = np.asarray(a, float), np.asarray(b, float); u = _n(b - a)
    ref = V(0, 0, 1) if abs(u[2]) < 0.8 else V(0, 1, 0)
    e1 = _n(np.cross(u, ref)); e2 = _n(np.cross(u, e1))
    dirs = [e2, -e2] + ([afuera] if afuera is not None else [e1, -e1])
    rs = []
    for t in (0.15, 0.35, 0.55, 0.75, 0.9):
        c = a + (b - a)*t
        m = _medir_seccion(E, regs, c, [_n(d - (d @ u)*u) for d in dirs], 0.13*s)
        rs.append(max(m))
    R = max(max(rs), rmin)
    if taper:   # sigue el adelgazamiento general del tramo (muslo a rodilla, rodilla a tobillo) sin meterse en cada curva
        ra = max(max(rs[:3]), rmin) + holgura; rb = max(max(rs[-2:]) + holgura, ra*taper)
    else:
        ra = R + holgura; rb = max(rs[-1] + holgura, R*0.9 + holgura)
    if rmax is not None: ra = min(ra, rmax[0]); rb = min(rb, rmax[1])   # no cruza al otro lado (piernas separadas)
    E.cono(a, b, ra, rb, tag=tag, k=k, prioridad=0.005, cortes=None)
    E.prims[-1].region = "capa_" + tag
    return ra, rb, u

def _pliegues_anillo(E, c, u, r, tag, n=2, sep=0.018, grosor=0.0035, s=1.0, seed=0):
    """Arrugas apiladas alrededor de una manga o pierna (tela que sobra)."""
    rnd = np.random.default_rng(seed)
    for i in range(n):
        q = c + u*sep*i*s
        inc = _n(u + rnd.normal(0, 0.18, 3))
        E.toro(q, r + grosor*0.4, grosor*s, tag=tag, k=0.006, M=Mz(inc), prioridad=0.004)
        E.prims[-1].region = "capa_" + tag

def torso(E, J, tag, t=0.012, hasta="cadera", cuello="redondo", s=1.0, k=0.012, holgura=0.0):
    """Prenda del torso. hasta: 'cintura' | 'cadera' | 'muslo'."""
    ci, ca, cu = np.array(J["cintura"]), np.array(J["cadera"]), np.array(J["cuello"])
    zcorte = {"cintura": ci[2] - 0.02*s, "cadera_alta": ca[2] + 0.005*s, "cadera": ca[2] - 0.035*s, "muslo": ca[2] - 0.11*s}[hasta]
    zc = cu[2] + (0.05 if cuello == "alto" else 0.012)*s
    cortes = [((0, 0, zcorte), (0, 0, -1)), ((0, 0, zc), (0, 0, 1))]
    if cuello == "v":     # escote en V solo al frente: los hombros y la espalda quedan cubiertos como en cuello redondo
        cortes.append((cu + V(0, -0.03*s, -0.01*s), tuple(_n(V(0, -1, 1.1)))))      # escote poco profundo
    pant = getattr(E, "_pantalon", None)
    if pant: holgura = max(holgura, pant["t"] + 0.005*s - t)    # la prenda de arriba siempre queda por encima del pantalón
    if SUELTA: t = t*0.8        # tela más delgada: el volumen lo da la caída (sin adelgazar tanto que el cuerpo se asome)
    previa = getattr(E, "_capa_torso", 0.0)          # la prenda de encima siempre queda por fuera de la de abajo
    if previa and t + holgura < previa + 0.004*s: holgura = previa + 0.004*s - t
    E._capa_torso = t + holgura
    prims = E.capa({"torso", "pelvis", "cuello", "muslo_L", "muslo_R"}, t + holgura, tag, k=k, cortes=cortes)
    if SUELTA:
        pe = np.array(J["pecho"])
        n0 = len(E.prims)
        grosor = t + holgura + 0.008*s + getattr(E, "_grosor_torso", 0.0)     # encima de lo que ya trae puesto
        _caida_torso(E, J, tag, pe[2] - 0.03*s, zcorte, grosor, s)
        E._grosor_torso = grosor
        prims = prims + E.prims[n0:]
    else:
        # dobladillo: una franja un poco más gruesa al borde de abajo, para que se vea dónde termina la prenda
        E.capa({"torso", "pelvis", "muslo_L", "muslo_R"}, t + holgura + 0.0055*s, tag, k=0.003,
               cortes=[((0, 0, zcorte), (0, 0, -1)), ((0, 0, zcorte + 0.024*s), (0, 0, 1))], prioridad=0.003)
    E._arriba = dict(prims=prims + [p for p in E.prims if p.region == "capa_" + tag and p not in prims and p.prioridad == 0.003], t=t + holgura, z=zcorte)
    if cuello in ("redondo", "alto"):   # cuello acanalado
        E.toro(cu + V(0, 0.005*s, zc - cu[2] - 0.006*s), 0.052*s + t*0.6, 0.0075*s, tag=tag, k=0.006, M=Mz(V(0, 0.25, 1)))
    return zcorte

def mangas(E, J, tag, largo="larga", t=0.012, s=1.0, puno=True, holgura=0.0, k=0.012, lados=("L", "R"), fin=1.0):
    """fin < 1: manga arremangada (termina en esa fracción del antebrazo)."""
    manga_abajo = getattr(E, "_capa_manga", 0.0)
    for lado in lados:
        h, co, mu = (np.array(J[x + "_" + lado]) for x in ("hombro", "codo", "muneca"))
        if fin < 1.0: mu = co + (mu - co)*fin
        if largo == "larga":
            fa = _n(mu - co)
            tt = t*0.8 if SUELTA else t
            previa = manga_abajo                         # por fuera de la manga de abajo (playera, camisa)
            if previa and tt + holgura < previa + 0.004*s: holgura = previa + 0.004*s - tt
            E._capa_manga = tt + holgura
            E.capa({"brazo_" + lado, "antebrazo_" + lado}, tt + holgura, tag, k=k,
                   cortes=[(mu - fa*0.012*s, fa)])
            if SUELTA:
                regs = {"brazo_" + lado, "antebrazo_" + lado}      # se mide el brazo (no el torso) y se suma el grosor de la tela
                ua = _n(co - h); afuera = V(1 if lado == "L" else -1, 0, 0)
                E.region = "brazo_" + lado
                ra, rb, _ = _caida_tramo(E, h + ua*0.06*s, co, tag, regs, tt + holgura + 0.006*s, s, afuera=afuera, taper=0.85)
                ra2, rb2, _ = _caida_tramo(E, co, mu - fa*0.022*s, tag, regs, tt + holgura + 0.007*s, s, rmin=rb - tt - holgura - 0.007*s, afuera=afuera, taper=0.8)
                _pliegues_anillo(E, mu - fa*0.07*s, fa, rb2*0.97, tag, n=2, sep=0.02, s=s, seed=3 if lado == "L" else 4)   # tela que se junta en el puño
                _pliegues_anillo(E, co - ua*0.01*s, ua, rb*0.95, tag, n=1, s=s, seed=5 if lado == "L" else 6)               # arruga del codo
                if puno:
                    E.cono(mu - fa*0.03*s, mu - fa*0.005*s, rb2 - 0.002*s, rb2 - 0.003*s, tag=tag, k=0.004, prioridad=0.006, hueco=0.0025*s) if False else None
                    E.toro(mu - fa*0.024*s, rb2 - 0.004*s, 0.0045*s, tag=tag, k=0.004, M=Mz(fa), prioridad=0.006)
                E.region = None
            else:
                if puno:
                    E.toro(mu - fa*0.025*s, 0.031*s + t, 0.009*s, tag=tag, k=0.006, M=Mz(fa))
                # pliegue en el codo
                E.toro(co + _n(co - h)*0.01*s, 0.036*s + t, 0.006*s, tag=tag, k=0.008, M=Mz(_n(co - h)))
        elif largo == "corta":
            ua = _n(co - h)
            corte = h + (co - h)*0.62
            gm = max(t + 0.006*s + holgura, manga_abajo + 0.004*s if manga_abajo else 0.0)
            E.capa({"brazo_" + lado}, gm, tag, k=k, cortes=[(corte, ua)])
            if lado == "R": E._capa_manga = gm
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
        E._capa_torso = max(getattr(E, "_capa_torso", 0.0), t + holgura + 0.009*s)    # lo que se ponga encima va por fuera de esto
    if not arriba or cinturon:
        E.capa({"pelvis", "torso"}, t + holgura + 0.004*s, tag, k=0.003,
               cortes=[((0, 0, ztop), (0, 0, 1)), ((0, 0, ztop - 0.035*s), (0, 0, -1))], prioridad=-0.003)   # pretina
    for lado in ("L", "R"):
        cd, ro, tb = (np.array(J[x + "_" + lado]) for x in ("cad", "rod", "tob"))
        if largo == "largo":
            tt = t*0.8 if SUELTA else t
            E.capa({"muslo_" + lado}, tt + holgura, tag, k=k, cortes=cortes_base)
            E.capa({"pierna_" + lado}, tt + holgura + 0.004*s, tag, k=k, cortes=[(tb + V(0, 0, 0.045*s), (0, 0, -1))])
            if SUELTA:
                regs = {"muslo_" + lado, "pierna_" + lado}          # se mide la pierna (no la cadera) y se suma el grosor de la tela
                afuera = V(1 if lado == "L" else -1, 0, 0)
                dm = _n(ro - cd)
                E.region = "muslo_" + lado
                a0 = cd + dm*0.12*s; fin = tb + V(0, 0, 0.035*s)
                ra, rb, _ = _caida_tramo(E, a0, ro, tag, regs, tt + holgura + 0.005*s, s, afuera=afuera, k=0.012,
                                         rmax=(abs(a0[0]) - 0.008*s, abs(ro[0]) - 0.006*s), taper=0.72)
                E.region = "pierna_" + lado
                ra2, rb2, up = _caida_tramo(E, ro, fin, tag, regs, tt + holgura + 0.006*s, s, rmin=rb - tt - holgura - 0.006*s, afuera=afuera,
                                            rmax=(rb + 0.002*s, rb), taper=0.82)
                # la bastilla: borde delgado y la tela que se junta arriba del zapato
                E.cono(fin + up*0.0, fin + up*0.03*s, rb2 + 0.002*s, rb2 + 0.004*s, tag=tag, k=0.003, prioridad=0.006, hueco=0.0028*s)
                E.prims[-1].region = "capa_" + tag
                _pliegues_anillo(E, fin - up*0.06*s, up, rb2*0.96, tag, n=2, sep=0.022, s=s, seed=7 if lado == "L" else 8)
                _pliegues_anillo(E, ro + V(0, 0.012, 0.0), up, rb*0.93, tag, n=1, s=s, seed=9 if lado == "L" else 10)   # detrás de la rodilla
                E.region = None
            else:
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
    if SUELTA and largo in ("largo", "rodilla", "short"):
        # entrepierna: una ranura entre las dos piernas para que el pantalón no se vea como vestido
        cdL, cdR = np.array(J["cad_L"]), np.array(J["cad_R"]); tbL = np.array(J["tob_L"])
        zt = (cdL[2] + cdR[2])/2 - 0.19*s; zb = tbL[2] + 0.04*s      # empieza a medio muslo: atrás no se ve la ranura
        cy = (cdL[1] + cdR[1])/2
        E.caja(V(0, cy, (zt + zb)/2), (0.009*s, 0.2*s, zt - zb), tag=tag, k=0.004, redondeo=0.004, op="resta")
        E.elip(V(0, cy, zt), (0.0045*s, 0.1*s, 0.02*s), tag=tag, k=0.006, op="resta")     # remate redondo arriba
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
    if sombra:      # cara en sombra dentro de la capucha (solo quien no debe mostrar el rostro)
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

def vendas(E, J, s=1.0, tag="vendas", antebrazo=0.0, herida=None):
    """Manos vendadas de boxeador (Mateo). antebrazo: fracción del antebrazo vendada desde la muñeca (sobre la
    manga). herida: lado con la mano herida (venda rota y sangre del lado de la palma, que es lo que esconde)."""
    import humano as _h
    for lado in ("L", "R"):
        w0 = np.array(J["muneca_" + lado]); d = _n(np.array(J["dedos_" + lado]) - w0)
        for i in range(5):
            if herida == lado and i == 3: continue                     # una vuelta rota
            p = w0 + d*(-0.035 + 0.02*i)*s
            E.toro(p, 0.028*s, 0.0075*s, tag=tag, k=0.004, M=Mz(d), prioridad=0.012)
        if antebrazo > 0:                                              # vendas por encima de la manga hasta media muñeca-codo
            co = np.array(J["codo_" + lado]); fa = _n(w0 - co); Lf = np.linalg.norm(w0 - co)
            def cerca(p):       # piezas del antebrazo y de su manga (no las del torso ni el muslo junto al brazo)
                if p.op != "union" or (p.region or "").startswith(("capa_pelo", "capa_rapado")): return False
                if p.region in ("antebrazo_" + lado, "mano_" + lado): return True
                if not (p.region or "").startswith("capa_") or p.tipo != "cono": return False
                return all(np.linalg.norm((np.asarray(q) - co) - fa*((np.asarray(q) - co) @ fa)) < 0.05*s for q in (p.kw["a"], p.kw["b"]))
            pr = [p for p in E.prims if cerca(p)]
            n_v = max(3, int(antebrazo*Lf/(0.017*s)))
            for i in range(n_v):
                u = 1 - (i + 0.5)/n_v*antebrazo
                c = co + fa*Lf*u; e1 = _perp(fa, V(0, 0, 1)); e2 = np.cross(fa, e1)
                r = 0.0
                for dd in (e1, -e1, e2, -e2):
                    xs = np.arange(0.08*s, 0, -0.0015); Pq = c[None, :] + xs[:, None]*dd[None, :]
                    D = np.min([p.dist(Pq) for p in pr], 0); k_ = np.argmax(D <= 0); r = max(r, xs[k_] if D[k_] <= 0 else 0.0)
                r += 0.002*s
                E.toro(c, r, 0.0062*s, tag=tag, k=0.004, M=Mz(_n(fa + e1*0.18*(1 if i % 2 else -1))), prioridad=0.013)
        if herida == lado:
            w_, u_, n_, ww = _h.marco_mano(J, lado)
            pal = np.asarray(w_) + np.asarray(u_)*0.05*s + np.asarray(n_)*0.018*s                     # palma
            E.elip(pal, (0.03*s, 0.028*s, 0.004*s), tag="sangre", k=0.003, prioridad=0.04, M=np.stack([_n(ww), _n(u_), _n(n_)], 1))
            for j, (du, dw) in enumerate(((0.01, 0.012), (0.03, -0.006), (-0.012, 0.004))):            # manchas en la venda
                c = w0 + d*(du - 0.01)*s + np.asarray(n_)*0.026*s + np.asarray(ww)*dw*s
                E.elip(c, (0.009*s, 0.012*s, 0.004*s), tag="sangre", k=0.002, prioridad=0.05, M=np.stack([_n(ww), _n(u_), _n(n_)], 1))
            # el cabo suelto de la venda rota, colgando del lado de la palma
            a = w0 + d*0.025*s + np.asarray(n_)*0.026*s
            E.caja(a + V(0, 0, -0.022*s), (0.008*s, 0.0025*s, 0.022*s), tag=tag, k=0.002, redondeo=0.002, prioridad=0.02, M=eje_a_matriz(np.asarray(n_)))

def chaleco(E, J, tag, s=1.0, t=0.03, bolsas=True):
    ci, cu = np.array(J["cintura"]), np.array(J["cuello"])
    E.capa({"torso", "pelvis"}, t, tag, k=0.01, cortes=[((0, 0, ci[2] - 0.08*s), (0, 0, -1)), ((0, 0, cu[2] - 0.05*s), (0, 0, 1))], prioridad=0.008)
    if bolsas:
        for sx in (1, -1):
            for zz in (0.0, 0.09):
                E.caja(ci + V(sx*0.07*s, -0.135*s, zz*s), (0.07*s, 0.03*s, 0.065*s), tag=tag, k=0.004, redondeo=0.006, prioridad=0.01)

def bata_suelta(E, J, tag, s=1.0, g=1.0, largo=0.4, abierta=0.03, rota=0.0, grosor=0.0055):
    """Bata que cae suelta desde el pecho, sin pegarse a la cintura ni a las piernas, como bata de dormir o capa.
    Es una cáscara de tela (no un bloque) abierta al frente, para que se vea la ropa de abajo al caminar.
    Se mide sobre lo que ya lleva puesto (pantalón incluido): ponerla después del pantalón."""
    from scipy.interpolate import PchipInterpolator as _pc
    pe, ca = np.array(J["pecho"]), np.array(J["cadera"])
    z0 = pe[2] - 0.05*s; zb = ca[2] - largo*s
    regs = {"torso", "pelvis", "muslo_L", "muslo_R"}           # el cuerpo (los brazos no cuentan); la ropa de abajo va en el margen
    zs = np.linspace(z0, zb, 8)
    RXm, RYm, CYm = [], [], []
    for z in zs:
        xp, xm, yp, ym = _medir_seccion(E, regs, V(0, 0, z), [V(1, 0, 0), V(-1, 0, 0), V(0, 1, 0), V(0, -1, 0)], 0.26*s)
        RXm.append(min(max(xp, xm), 0.24*s)); RYm.append((yp + ym)/2); CYm.append((yp - ym)/2)
    debajo = getattr(E, "_grosor_torso", 0.0) + getattr(E, "_pantalon", {}).get("t", 0.0) + 0.012*s
    arriba = getattr(E, "_grosor_torso", 0.0) + 0.006*s           # arriba sale justo de la tela del pecho, sin escalón
    arm = getattr(E, "_grosor_armadura", 0.0)
    if arm:                                                       # armadura debajo (Sofía): la bata cae por fuera, más holgada
        debajo = max(debajo, arm + 0.016*s); arriba = max(arriba, arm + 0.012*s)
    rampa = np.clip(np.linspace(0, 1.6, 8), 0, 1)
    RXk = np.maximum.accumulate(np.array(RXm)) + arriba + rampa*(debajo + 0.007*s - arriba) + np.linspace(0, 0.01, 8)*s      # cae recta, apenas abre abajo
    # al frente y atrás deja más aire que a los lados: el muslo se adelanta al caminar y la tela del frente abierto
    # no debe tocar la playera ni el pantalón (si los toca, se mezclan los colores en manchas)
    RYk = np.maximum.accumulate(np.array(RYm)) + arriba + rampa*(debajo + 0.009*s - arriba) + np.linspace(0, 0.008, 8)*s + (0.008 + 0.014*rampa)*s
    CYk = np.array(CYm)
    if rota: RXk[-1] *= 1 + 0.05*rota
    E._grosor_bata = debajo + 0.009*s
    zz = np.linspace(z0, zb, 30)
    f = lambda K: _pc(zs[::-1], np.asarray(K)[::-1])(zz)
    P = np.stack([np.zeros_like(zz), f(CYk), zz], 1)
    RX, RY = f(RXk), f(RYk)
    X = np.tile([1.0, 0, 0], (len(zz), 1))
    w = abierta*s
    corte_abajo = (V(0, 0, zb), V(0, 0, -1)); corte_arriba = (V(0, 0, z0 + 0.03*s), V(0, 0, 1))
    piezas = [[(V(0, -0.001, 0), V(0, -1, 0))],                                  # espalda y costados
              [(V(w, 0, 0), V(-1, 0, 0)), (V(0, 0.001, 0), V(0, 1, 0))],         # delantero izquierdo
              [(V(-w, 0, 0), V(1, 0, 0)), (V(0, 0.001, 0), V(0, 1, 0))]]         # delantero derecho
    for cortes in piezas:
        E.tubo(P, RX, RY, X, tag=tag, k=0.004, cortes=cortes + [corte_abajo, corte_arriba], prioridad=0.008, hueco=grosor, region="capa_" + tag)
    zh = np.linspace(zb, zb + 0.03*s, 4)
    fh = lambda K: _pc(zs[::-1], np.asarray(K)[::-1])(zh)
    Ph = np.stack([np.zeros_like(zh), fh(CYk), zh], 1)
    for cortes in piezas:      # dobladillo de abajo, un poco más grueso
        E.tubo(Ph, fh(RXk), fh(RYk), np.tile([1.0, 0, 0], (4, 1)), tag=tag, k=0.003,
               cortes=cortes + [corte_abajo, (V(0, 0, zb + 0.03*s), V(0, 0, 1))], prioridad=0.009, hueco=grosor + 0.002*s, region="capa_" + tag)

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
    """Chaleco antibalas negro: se mide sobre la ropa que ya lleva puesta (lo más externo) para que la cubra toda
    y nada lo atraviese. Cuerpo del chaleco que da la vuelta completa, placas al frente y atrás, hombreras,
    tiras MOLLE y portacargadores."""
    from scipy.interpolate import PchipInterpolator as _pc
    ci, cu, pe = (np.array(J[k]) for k in ("cintura", "cuello", "pecho"))
    hx = abs(J["hombro_L"][0])
    if not SUELTA: return _antibalas_viejo(E, J, tag, s, t, bolsas)
    ztop = pe[2] + 0.05*s; zbot = ci[2] - 0.05*s
    regs = {"torso", "pelvis"}                             # el cuerpo; lo que trae puesto se suma como margen
    zs = np.linspace(zbot, ztop, 8)
    RX, RY, CY = [], [], []
    for z in zs:
        xp, xm, yp, ym = _medir_seccion(E, regs, V(0, 0, z), [V(1, 0, 0), V(-1, 0, 0), V(0, 1, 0), V(0, -1, 0)], 0.25*s)
        RX.append(max(xp, xm)); RY.append((yp + ym)/2); CY.append((yp - ym)/2)
    debajo = max(getattr(E, "_grosor_torso", 0.0), getattr(E, "_grosor_bata", 0.0)) + 0.006*s
    RX = np.array(RX) + debajo; RY = np.array(RY) + debajo; CY = np.array(CY)
    RX[-2:] = np.minimum(RX[-2:], RX[-3]*1.02)            # arriba no se mete al brazo: se queda bajo la axila
    zz = np.linspace(zbot, ztop, 20); f = lambda K: _pc(zs, K)(zz)
    P = np.stack([np.zeros_like(zz), f(CY), zz], 1); X = np.tile([1.0, 0, 0], (len(zz), 1))
    tela = 0.012*s
    E.tubo(P, f(RX) + tela, f(RY) + tela, X, tag=tag, k=0.006, prioridad=0.012, region="capa_" + tag)            # el chaleco completo
    anch = hx*0.7
    for lado_y in (1, -1):                                 # placas rígidas al frente y atrás, más gruesas
        E.tubo(P, f(RX) + t, f(RY) + t, X, tag=tag, k=0.004, prioridad=0.013, region="capa_" + tag,
               cortes=[((anch, 0, 0), (1, 0, 0)), ((-anch, 0, 0), (-1, 0, 0)), ((0, 0, 0), (0, lado_y, 0)),
                       ((0, 0, zbot + 0.02*s), (0, 0, -1)), ((0, 0, ztop - 0.005*s), (0, 0, 1))])
    # hombreras: pasan por encima del hombro, del frente a la espalda
    for sx in (1, -1):
        x = sx*hx*0.5
        arriba = _medir_seccion(E, {"torso", "cuello"}, V(x, 0.0, pe[2]), [V(0, 0, 1)], 0.28*s)[0]
        zh = pe[2] + (arriba if arriba else 0.14*s) + debajo*0.45 + 0.012*s   # encima del hombro, ya con ropa (ahí solo hay la capa, no la caída)
        yf = f(CY)[-1] - f(RY)[-1] - t*0.6; yb = f(CY)[-1] + f(RY)[-1] + t*0.6
        pts = [V(x, yf, ztop - 0.01*s), V(x, yf*0.55, zh - 0.006*s), V(x, 0.0, zh), V(x, yb*0.55, zh - 0.006*s), V(x, yb, ztop - 0.01*s)]
        for a, b in zip(pts, pts[1:]):
            E.cono(a, b, 0.02*s, 0.02*s, tag=tag, k=0.006, prioridad=0.012); E.prims[-1].region = "capa_" + tag
    for j in range(4):   # tiras MOLLE al frente
        z = zbot + 0.04*s + 0.045*j*s
        E.tubo(P, f(RX) + t + 0.004*s, f(RY) + t + 0.004*s, X, tag="correa", k=0.002, prioridad=0.014, region="capa_correa",
               cortes=[((anch, 0, 0), (1, 0, 0)), ((-anch, 0, 0), (-1, 0, 0)), ((0, 0, 0), (0, 1, 0)), ((0, 0, z), (0, 0, -1)), ((0, 0, z + 0.016*s), (0, 0, 1))])
    if bolsas:           # tres portacargadores y un parche de velcro, sobre la placa del frente
        zb = zbot + 0.07*s; ryb = float(_pc(zs, RY)(zb)); cyb = float(_pc(zs, CY)(zb))
        for x in (-0.07, 0.0, 0.07):
            c = np.array([x*s*hx/0.18, cyb - ryb - t - 0.02*s, zb])
            E.caja(c, (0.055*s, 0.04*s, 0.1*s), tag=tag, k=0.004, redondeo=0.008, prioridad=0.016)
            E.caja(c + np.array([0, -0.004*s, 0.045*s]), (0.058*s, 0.044*s, 0.016*s), tag="correa", k=0.002, redondeo=0.004, prioridad=0.017)
        zv = ztop - 0.05*s; ryv = float(_pc(zs, RY)(zv)); cyv = float(_pc(zs, CY)(zv))
        E.caja(np.array([0, cyv - ryv - t - 0.002*s, zv]), (0.11*s, 0.01*s, 0.05*s), tag="velcro", k=0.002, redondeo=0.003, prioridad=0.018)

def _antibalas_viejo(E, J, tag="antibalas", s=1.0, t=0.028, bolsas=True):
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
    """Protección negra de antebrazos con correas y coderas, medida sobre la manga para que no la atraviese."""
    for lado in ("L", "R"):
        h, co, mu = (np.array(J[x + "_" + lado]) for x in ("hombro", "codo", "muneca"))
        fa = _n(mu - co); L = np.linalg.norm(mu - co)
        if SUELTA:
            regs = {p.region for p in E.prims if p.region and p.region.startswith("capa_")} | {"antebrazo_" + lado}
            regs.discard("capa_pelo")
            ref = V(0, 0, 1); e1 = _n(np.cross(fa, ref)); e2 = _n(np.cross(fa, e1))
            R = 0.0
            for u in (0.25, 0.5, 0.75):
                c = co + fa*L*u
                R = max(R, max(_medir_seccion(E, regs, c, [e1, -e1, e2, -e2], 0.085*s)))   # cerca: solo la manga
            a, b = co + fa*L*0.2, co + fa*L*0.86
            E.region = "antebrazo_" + lado
            E.cono(a, b, R + 0.005*s, R + 0.004*s, tag=tag, k=0.004, prioridad=0.014); E.prims[-1].region = "capa_" + tag
            for u in (0.32, 0.72):      # correas
                c = co + fa*L*u
                E.cono(c, c + fa*L*0.07, R + 0.008*s, R + 0.008*s, tag="correa", k=0.002, prioridad=0.016); E.prims[-1].region = "capa_correa"
            ua = _n(co - h); atras = _n(np.array([0, 1.0, 0]) - ua*ua[1])
            Rc = max(_medir_seccion(E, regs | {"brazo_" + lado}, co, [atras], 0.085*s)[0], 0.045*s)
            E.elip(co + atras*(Rc - 0.012*s) + ua*0.005*s, (0.048*s, 0.036*s, 0.048*s), tag=tag, k=0.006, prioridad=0.016)   # codera
            E.prims[-1].region = "capa_" + tag
            E.region = None
            continue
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

def _mechon(E, pts, r0, r1, tag, prioridad=0.006, k=0.0045):   # k más alto: los mechones se funden y el pelo fluye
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
    # base debajo de los mechones: con cuerpo, para que entre mechón y mechón no se vea el cuero cabelludo
    E.capa({"craneo"}, 0.011*s, tag, k=0.014, cortes=cortes, prioridad=0.004)
    corona = C + V(0, 0.035*s, 0.09*s)
    if estilo in ("corto", "desgrenado", "fleco"):
        n = {"corto": 220, "desgrenado": 200, "fleco": 220}[estilo]
        for u in _fib(n):
            p0 = C + u*Rv
            if not dentro(p0) and not (estilo == "fleco" and u[1] < -0.3 and u[2] > -0.1): continue
            def flujo(u_, p_, u0=u):
                d = _n(p_ - corona); d = d + V(0, 0, -0.25)
                return _rot(d, u0, rnd.normal(0, 0.15 if estilo != "desgrenado" else 0.3))
            pasos = 4 if estilo == "corto" else 5
            if estilo == "fleco" and u[1] < -0.3: pasos = 8
            h1 = (0.015 if estilo == "desgrenado" else 0.009)*s
            tope = ca[2] + (0.035 if estilo == "fleco" else 0.05)*s
            def libre(p_):   # la cara queda libre: el pelo no baja de las cejas ni tapa los cachetes
                return (p_[1] < ca[1] - 0.035*s and p_[2] < tope) or (p_[1] < ca[1] - 0.005*s and p_[2] < ca[2] - 0.015*s)
            pts = _camino(C, Rv, u, flujo, pasos, rnd.uniform(0.14, 0.2), 0.011*s, h1, parar=libre)
            if estilo == "desgrenado":   # puntas un poco levantadas, sin picos
                pts.append(pts[-1] + _n(pts[-1] - C)*0.008*s)
            _mechon(E, pts, rnd.uniform(0.011, 0.014)*s, 0.004*s, tag, k=0.006)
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
    if estilo == "coreano":     # corte coreano: lados cortos, volumen arriba y fleco texturizado que cae a las cejas (Josh)
        tope_z = ca[2] + 0.045*s         # el fleco termina arriba de las cejas
        cara_y = ca[1] - 0.098*s         # no se mete en la frente
        for u in _fib(360):
            p0 = C + u*Rv
            if not dentro(p0) or u[2] < 0.12:
                continue                 # solo la parte de arriba: los lados y la nuca quedan cortos (la base los cubre)
            frente_ = u[1] < -0.3
            def flujo(u_, p_, u0=u):
                d = _n(p_ - corona) + V(0.06*np.sign(u0[0] + 0.15), -0.75, -0.45)
                return _rot(d, u0, rnd.normal(0, 0.06))
            pasos = 6 if frente_ else 5
            pts = _camino(C, Rv, u, flujo, pasos, rnd.uniform(0.14, 0.17), 0.014*s, 0.003*s if frente_ else 0.008*s,
                          parar=lambda p_: p_[1] < ca[1] - 0.04*s and p_[2] < tope_z)     # el fleco no baja de las cejas y se pega a la frente
            if frente_:                  # cae sobre la frente y la punta se curva un poco hacia adentro
                q = pts[-1].copy()
                for i in range(3):
                    if q[2] <= tope_z: break
                    q = q + V(0, -0.002 + 0.004*i, -0.017)*s
                    q[1] = max(q[1], cara_y); q[2] = max(q[2], tope_z)
                    pts.append(q.copy())
            _mechon(E, pts, rnd.uniform(0.0075, 0.0095)*s, 0.003*s, tag, k=0.0065)
        return
    if estilo == "emo":         # negro y lacio, con volumen arriba y el fleco de lado que llega a las cejas sin tapar los ojos (Iván)
        tope_z = ca[2] + 0.035*s; cara_y = ca[1] - 0.1*s
        for u in _fib(380):
            p0 = C + u*Rv
            if not dentro(p0): continue
            frente_ = u[1] < -0.3 and u[2] > 0.05
            def flujo(u_, p_, u0=u):
                d = _n(p_ - corona)                                  # cae desde la coronilla
                if u0[1] < -0.1: d = d + V(-0.55, -0.5, -0.35)      # el frente se peina de lado
                else: d = d + V(0, 0.1, -0.6)                       # atrás y a los lados cae hacia abajo
                return _rot(d, u0, rnd.normal(0, 0.05))
            pasos = 7 if frente_ else 6
            pts = _camino(C, Rv, u, flujo, pasos, rnd.uniform(0.14, 0.17), 0.012*s, 0.003*s if frente_ else 0.007*s,
                          parar=lambda p_: p_[1] < ca[1] - 0.04*s and p_[2] < tope_z)     # el fleco no baja de las cejas y se pega a la frente
            _mechon(E, pts, rnd.uniform(0.0075, 0.0095)*s, 0.0022*s if frente_ else 0.003*s, tag, k=0.0065)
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
        if estilo == "trenza":       # trenza larga (corredora): cae separada de la espalda, como la coleta de Vale, sin tocar la playera
            for i in range(13):
                lado = 1 if i % 2 else -1
                p = base + V(lado*0.009*s, 0.016*s + 0.0042*i*s, -0.034*i*s)
                E.elip(p, ((0.022 - 0.0008*i)*s, (0.018 - 0.0006*i)*s, 0.024*s), tag=tag, k=0.004,
                       M=eje_a_matriz(V(1, 0, lado*0.5)), prioridad=0.005)
            fin = base + V(0, 0.066*s, -0.47*s)
            E.toro(fin + V(0, 0, 0.03*s), 0.012*s, 0.005*s, tag="liga", k=0.003, prioridad=0.01)
            for j in range(5):
                a = 2*np.pi*j/5
                E.cono(fin + V(0, 0, 0.025*s), fin + V(np.cos(a)*0.008, np.sin(a)*0.008, -0.055)*s, 0.006*s, 0.002*s, tag=tag, k=0.003, prioridad=0.005)
        return
    if estilo in ("suelto", "largo_negro"):
        zfin = cu[2] + (-0.03 if estilo == "suelto" else -0.2)*s
        for u in _fib(300):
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
            _mechon(E, pts, rnd.uniform(0.0105, 0.013)*s, 0.0055*s, tag, k=0.0075)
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

# ------------------------------------------------------------------ armadura por placas (los protas)
def _perp(d, v):
    v = np.asarray(v, float) - d*(np.asarray(v, float) @ d); return _n(v)

def armadura(E, J, s=1.0, tag="armadura", t=0.016, dano=0.0, falta=(), semilla=7):
    """Armadura negra de placas rígidas, solo en torso, hombros, brazos y antebrazos (piernas, manos y cabeza no).
    Todo se mide sobre lo que ya trae puesto, sección por sección, para que quede a la medida (pecho de mujer
    incluido) y nada la atraviese. Bajo las placas va un chaleco acolchado; entre placa y placa se ve la ranura."""
    from scipy.interpolate import PchipInterpolator as _pc
    import humano as _h
    falta = set(falta); pon = lambda nombre: nombre not in falta      # dano/falta: armadura dañada (versiones infectadas)
    ci, cu, pe = (np.array(J[k]) for k in ("cintura", "cuello", "pecho"))
    hx = abs(J["hombro_L"][0]); hz = float(J["hombro_L"][2])
    zhom = hz - 0.015*s                                   # hasta aquí el torso se mide entero; arriba sigue la curva del trapecio
    ztop = hz + 0.06*s; zbot = ci[2] - 0.075*s
    cuerpo = {"torso", "pelvis"}
    capucha = [p for p in E.prims if p.op == "union" and p.tipo in ("toro", "elip") and p.tag not in ("piel", "pelo", "rapado")
               and p.region not in cuerpo and np.linalg.norm(np.asarray(p.kw["c"]) - cu) < 0.16*s and p.kw["c"][1] > cu[1] + 0.03*s]
    E.prims = [p for p in E.prims if not any(p is q for q in capucha)]   # la capucha caída queda guardada bajo el espaldar
    ropa_ = {p.region for p in E.prims if p.region and p.region.startswith("capa_") and not p.region.startswith(("capa_pelo", "capa_rapado", "capa_" + tag))}   # la bata también: la armadura va encima
    debajo = max(getattr(E, "_grosor_torso", 0.0), getattr(E, "_grosor_bata", 0.0)) + 0.005*s
    zs = np.concatenate([np.linspace(zbot, zhom, 10), zhom + (ztop - zhom)*np.array([0.35, 0.7, 1.0])])
    RX, F, B = [], [], []
    for z in zs:
        xp, xm = _medir_seccion(E, cuerpo, V(0, 0, z), [V(1, 0, 0), V(-1, 0, 0)], 0.26*s)
        rx0 = max(xp, xm); rx = rx0 + debajo
        if z < pe[2]:                                     # abajo del pecho los brazos no estorban: se mide la ropa
            xr = max(_medir_seccion(E, ropa_ | cuerpo, V(0, 0, z), [V(1, 0, 0), V(-1, 0, 0)], 0.24*s))
            rx = min(max(rx, xr + 0.004*s), rx0 + 0.05*s)
        else: rx += 0.008*s                               # bajo la axila la tela sobresale un poco: que no asome
        f_, b_ = 0.0, 0.0
        for fx in (0.0, 0.3, -0.3, 0.55, -0.55):          # el frente se mide en varias columnas: cubre el pecho entero
            yb0, yf0 = _medir_seccion(E, cuerpo, V(fx*rx0, 0, z), [V(0, 1, 0), V(0, -1, 0)], 0.25*s)
            yb1, yf1 = _medir_seccion(E, ropa_ | cuerpo, V(fx*rx0, 0, z), [V(0, 1, 0), V(0, -1, 0)], 0.25*s)
            yf = min(max(yf0 + debajo, yf1 + 0.004*s), yf0 + 0.05*s)
            yb = min(max(yb0 + debajo, yb1 + 0.004*s), yb0 + 0.05*s)   # la espalda se mide con la ropa (la capucha ya no está)
            k = np.sqrt(max(1 - (fx/1.08)**2, 0.3))
            f_ = max(f_, yf/k); b_ = max(b_, yb/k)
        RX.append(rx); F.append(f_); B.append(b_)
    RX = np.array(RX); F = np.array(F); B = np.array(B)
    RX[-6:] = np.minimum(RX[-6:], RX[-7]*1.01)            # arriba no se mete al brazo
    for i in range(len(RX) - 2, len(RX)):                 # sobre los hombros la sección solo se angosta (curva del trapecio)
        RX[i] = min(RX[i], RX[i - 1]); F[i] = min(F[i], F[i - 1]); B[i] = min(B[i], B[i - 1])
    RY = (F + B)/2; CY = (B - F)/2
    zz = np.linspace(zbot, ztop, 24); f = lambda K: _pc(zs, K)(zz)
    P = np.stack([np.zeros_like(zz), f(CY), zz], 1); X = np.tile([1.0, 0, 0], (len(zz), 1))
    rxz, ryz = f(RX), f(RY)
    def tubo(extra, tag_, cortes, k=0.0016, prio=0.013):
        E.tubo(P, rxz + extra, ryz + extra, X, tag=tag_, k=k, prioridad=prio, region="capa_" + tag, cortes=cortes)
    pad = 0.007*s
    zcue = hz - 0.035*s
    for sx in (1, -1):        # chaleco acolchado, en dos mitades: el escote sube hacia los hombros
        tubo(pad, "acolchado", [((0, 0, zbot + 0.005*s), (0, 0, -1)), ((0, 0, 0), (-sx, 0, 0)),
                                ((0, 0, zcue - 0.005*s), _n(V(-sx*1.3, 0, 1)))], k=0.006, prio=0.011)
    anch = hx*0.86; zp0 = pe[2] - 0.075*s; ranura = 0.006*s
    FR = ((0, 0, 0), (0, 1, 0)); AT = ((0, 0, 0), (0, -1, 0))
    for sx in (1, -1):        # peto en dos mitades (ranura al centro), escotado en V hacia el cuello
        cuello = ((0, 0, zcue - 0.03*s), _n(V(-sx*1.3, 0, 1)))
        tubo(pad + t, tag, [FR, ((sx*ranura, 0, 0), (-sx, 0, 0)), ((sx*anch, 0, 0), (sx, 0, 0)),
                            ((0, 0, zp0), (0, 0, -1)), cuello])
        if pon("realce_" + ("L" if sx > 0 else "R")): tubo(pad + t + 0.005*s, tag, [FR, ((sx*(ranura + 0.028*s), 0, 0), (-sx, 0, 0)), ((sx*(anch - 0.03*s), 0, 0), (sx, 0, 0)),   # placa realzada
                                      ((0, 0, zp0 + 0.028*s), (0, 0, -1)), ((0, 0, zhom - 0.015*s), (0, 0, 1)),
                                      ((0, 0, zcue - 0.06*s), _n(V(-sx*1.3, 0, 1)))], prio=0.014)
    n_l = 3; z1 = zp0 - ranura; z0 = zbot + 0.012*s; h = (z1 - z0)/n_l
    for i in range(n_l):      # abdomen: tres placas horizontales escalonadas
        a = z0 + i*h; b = a + h - ranura
        ancho = hx*(0.6 + 0.06*i)
        if pon("lama_%d" % i): tubo(pad + t*(0.72 + 0.12*i), tag, [FR, ((ancho, 0, 0), (1, 0, 0)), ((-ancho, 0, 0), (-1, 0, 0)), ((0, 0, a), (0, 0, -1)), ((0, 0, b), (0, 0, 1))])
    for sx in (1, -1):        # espaldar en dos mitades: cubre la espalda alta y sube por el trapecio hasta el cuello
        tubo(pad + t, tag, [AT, ((0, 0, 0), (-sx, 0, 0)), ((sx*hx*1.05, 0, 0), (sx, 0, 0)),
                            ((0, 0, pe[2] - 0.11*s), (0, 0, -1)), ((0, 0, zcue + 0.02*s), _n(V(-sx*1.0, 0, 1)))])
    tubo(pad + t*0.8, tag, [AT, ((hx*0.62, 0, 0), (1, 0, 0)), ((-hx*0.62, 0, 0), (-1, 0, 0)),               # placa lumbar
                            ((0, 0, zbot + 0.015*s), (0, 0, -1)), ((0, 0, pe[2] - 0.11*s - ranura), (0, 0, 1))])
    for ic, zc in enumerate((zbot + 0.05*s, pe[2] - 0.02*s)):   # correas a los costados (unen peto y espaldar)
        if pon("correa_%d" % ic): tubo(pad + 0.005*s, "correa", [((0, 0, zc), (0, 0, -1)), ((0, 0, zc + 0.022*s), (0, 0, 1))], k=0.002, prio=0.015)
    # cinturón táctico con hebilla y dos bolsas
    zc = zbot - 0.004*s; rxc = float(_pc(zs, RX)(zbot)); ryc = float(_pc(zs, RY)(zbot)); cyc = float(_pc(zs, CY)(zbot))
    Pc = np.array([[0, cyc, zc - 0.018*s], [0, cyc, zc + 0.018*s]])
    E.tubo(Pc, np.array([rxc + pad + 0.006*s]*2), np.array([ryc + pad + 0.006*s]*2), np.tile([1.0, 0, 0], (2, 1)), tag="correa", k=0.002, prioridad=0.016, region="capa_" + tag)
    E.caja(np.array([0, cyc - ryc - pad - 0.012*s, zc]), (0.05*s, 0.012*s, 0.04*s), tag="metal", k=0.002, redondeo=0.004, prioridad=0.018)
    E.prims[-1].region = "capa_" + tag
    for sx in ((1, -1) if pon("bolsas") else ()):
        ang = np.radians(62); c = np.array([sx*np.sin(ang)*(rxc + pad + 0.02*s), cyc - np.cos(ang)*(ryc + pad + 0.02*s), zc - 0.02*s])
        E.caja(c, (0.055*s, 0.04*s, 0.07*s), tag="acolchado", k=0.004, redondeo=0.008, prioridad=0.017, M=eje_a_matriz(V(np.cos(ang), sx*np.sin(ang), 0)))
        E.prims[-1].region = "capa_" + tag
    E._grosor_armadura = debajo + pad + t
    E._armadura_sobre = t + 0.005*s                      # lo que sobresalen las placas sobre el chaleco acolchado
    E._capa_torso = max(getattr(E, "_capa_torso", 0.0), E._grosor_armadura + 0.008*s)   # si va algo encima (la bata de Sofía), por fuera
    # brazos: hombrera con una lámina abajo, placa del brazo, codera y brazal del antebrazo (las manos sin guantes)
    ropa_b = ropa_
    sup_brazo = []
    for lado in ("L", "R"):
        sx = 1 if lado == "L" else -1
        h_, co, mu = (np.array(J[x + "_" + lado]) for x in ("hombro", "codo", "muneca"))
        ua = _n(co - h_); Lu = np.linalg.norm(co - h_); fa = _n(mu - co); Lf = np.linalg.norm(mu - co)
        afuera = _perp(ua, V(sx, 0, 0.35)); adentro = -afuera
        def manga(c, eje):
            """Las piezas de ropa que siguen al brazo (la manga), no las que cuelgan del torso junto a él."""
            out = []
            for p in E.prims:
                if p.op != "union" or p.region not in ropa_b: continue
                if p.tipo == "cono": pts = [np.asarray(p.kw["a"]), np.asarray(p.kw["b"])]
                elif p.tipo == "elip": pts = [np.asarray(p.kw["c"])]
                else: continue
                if all(np.linalg.norm((q - c) - eje*((q - c) @ eje)) < 0.05*s for q in pts): out.append(p)
            return out
        def radio(c, eje, reg_cuerpo, tope=0.04):
            """Radio de la manga alrededor del eje (sin mirar hacia el torso), con tope sobre el cuerpo."""
            e1 = _perp(eje, V(sx, 0, 0)); e2 = np.cross(eje, e1)
            dirs = [e1, e2, -e2, _n(e1 + e2), _n(e1 - e2)]
            r0 = max(_medir_seccion(E, reg_cuerpo, c, dirs, 0.12*s))
            pr = [p for p in E.prims if p.region in reg_cuerpo and p.op == "union"] + manga(c, eje)
            r1 = 0.0
            for d in dirs:
                xs = np.arange(0.12*s, 0, -0.002); Pq = np.asarray(c, float)[None, :] + xs[:, None]*_n(d)[None, :]
                D = np.min([p.dist(Pq) for p in pr], 0); i = np.argmax(D <= 0); r1 = max(r1, xs[i] if D[i] <= 0 else 0.0)
            return min(max(r0 + 0.01*s, r1 + 0.004*s), r0 + tope*s)
        # hombrera: cáscara curva sobre el hombro
        rb = radio(h_ + ua*0.05*s, ua, {"brazo_" + lado})
        R0 = rb + 0.009*s                                  # pegada a la manga: lámina, no bola
        c0 = h_ + V(-sx*0.004*s, 0, -0.016*s)
        cort = [(h_ + ua*0.07*s, ua), (h_ + V(-sx*0.05*s, 0, 0), V(-sx, 0, 0))]
        if pon("hombrera_" + lado):
            E.elip(c0, (R0*1.02, R0*1.06, R0*0.86), tag=tag, k=0.004, prioridad=0.009, cortes=cort); E.prims[-1].hueco = 0.0045*s; E.prims[-1].region = "capa_" + tag
        a1 = h_ + ua*0.07*s; R1 = radio(a1 + ua*0.025*s, ua, {"brazo_" + lado}) + 0.01*s
        if pon("lamina_" + lado): E.cono(a1, a1 + ua*0.045*s, R1 + 0.005*s, R1 + 0.002*s, tag=tag, k=0.003, prioridad=0.009,
               cortes=[(a1, _n(adentro + V(0, 0, -0.2)))]); E.prims[-1].hueco = 0.0045*s; E.prims[-1].region = "capa_" + tag
        # placa del brazo (por fuera) y codera
        b0, b1 = h_ + ua*Lu*0.42, h_ + ua*Lu*0.8
        Rb = radio((b0 + b1)/2, ua, {"brazo_" + lado}) + 0.004*s
        import os as _os
        if _os.environ.get("DEBUG_ARM"): print("ARM", lado, "rb", round(rb, 3), "R0", round(R0, 3), "R1", round(R1, 3), "Rb", round(Rb, 3), "Lu", round(Lu, 3))
        w_ = np.cross(ua, afuera); m_ = (b0 + b1)/2; c30, s30 = np.cos(np.radians(28)), np.sin(np.radians(28))
        if pon("placa_" + lado): E.cono(b0, b1, Rb + 0.002*s, Rb, tag=tag, k=0.003, prioridad=0.009,                          # cubre solo lo de afuera (unos 125°)
               cortes=[(m_, -(afuera*c30 + w_*s30)), (m_, -(afuera*c30 - w_*s30))]); E.prims[-1].hueco = 0.0045*s; E.prims[-1].region = "capa_" + tag
        atras = _perp(ua, V(0, 1, 0))
        Rc = max(_medir_seccion(E, ropa_b | {"brazo_" + lado, "antebrazo_" + lado}, co, [atras], 0.1*s)[0], 0.04*s)
        if pon("codera_" + lado):
            E.elip(co + atras*(Rc - 0.01*s) + ua*0.004*s, (0.042*s, 0.03*s, 0.042*s), tag=tag, k=0.005, prioridad=0.009, M=eje_a_matriz(atras)[:, [1, 0, 2]])
            E.prims[-1].region = "capa_" + tag
        # brazal del antebrazo: cáscara con la placa de arriba realzada y dos correas
        f0, f1 = co + fa*Lf*0.22, co + fa*Lf*0.86
        Rf = max(radio(co + fa*Lf*u, fa, {"antebrazo_" + lado}, 0.04) for u in (0.3, 0.55, 0.8)) + 0.003*s
        if not pon("brazal_" + lado): continue
        E.cono(f0, f1, Rf + 0.004*s, Rf, tag=tag, k=0.003, prioridad=0.009); E.prims[-1].hueco = 0.004*s; E.prims[-1].region = "capa_" + tag
        if pon("brazal_realce_" + lado): E.cono(f0 + fa*0.02*s, f1 - fa*0.025*s, Rf + 0.009*s, Rf + 0.005*s, tag=tag, k=0.003, prioridad=0.009,
               cortes=[((f0 + f1)/2, _n(-_perp(fa, afuera)))]); E.prims[-1].hueco = 0.004*s; E.prims[-1].region = "capa_" + tag
        for u in (0.1, 0.62):
            c = co + fa*Lf*(0.22 + 0.64*u)
            E.cono(c, c + fa*0.02*s, Rf + 0.0065*s, Rf + 0.0065*s, tag="correa", k=0.002, prioridad=0.009); E.prims[-1].region = "capa_correa"
        sup_brazo.append((f0, f1, fa, Rf + 0.004*s, afuera))
    if dano > 0: _danar(E, dano, semilla, s, P, rxz, ryz, pad + t, zz, zbot, zhom, sup_brazo)


def _danar(E, dano, semilla, s, P, RX, RY, extra, zz, zbot, zhom, sup_brazo):
    """Golpes en la armadura: muescas y huecos arrancados (restas), rayones claros y grietas. dano de 0 a 1."""
    rng = np.random.default_rng(semilla)
    def punto_torso(frente=False):
        z = rng.uniform(zbot + 0.03*s, zhom); i = int(np.argmin(abs(zz - z)))
        ph = rng.uniform(np.pi*1.1, np.pi*1.9) if frente else rng.uniform(0, 2*np.pi)   # restas solo al frente: atrás el pelo no se toca
        rx, ry = RX[i] + extra, RY[i] + extra
        p = P[i] + V(rx*np.cos(ph), ry*np.sin(ph), 0)
        n = _n(V(np.cos(ph)/rx, np.sin(ph)/ry, 0))
        return p, n
    def punto_brazo():
        f0, f1, fa, R, afuera = sup_brazo[rng.integers(len(sup_brazo))]
        u = rng.uniform(0.1, 0.9); ang = rng.uniform(-1.6, 1.6)
        e2 = np.cross(fa, afuera); n = _n(afuera*np.cos(ang) + e2*np.sin(ang))
        return f0 + (f1 - f0)*u + n*R, n
    def tangente(n):
        a = _perp(n, V(0, 0, 1)); b = np.cross(n, a); th = rng.uniform(0, np.pi)
        return _n(a*np.cos(th) + b*np.sin(th))
    def sitio(frente=False): return punto_brazo() if (sup_brazo and rng.random() < 0.25) else punto_torso(frente)
    for _ in range(int(round(3 + 22*dano))):                 # muescas y bocados
        p, n = sitio(True); r = (0.006 + rng.uniform(0, 0.011)*dano)*s
        E.elip(p + n*r*0.3, r, tag="armadura", k=0.002, op="resta")
    for _ in range(int(round(4 + 16*dano))):                 # rayones claros sobre lo negro
        p, n = sitio(); a = tangente(n); L = rng.uniform(0.035, 0.09)*s
        M = np.stack([a, np.cross(n, a), n], 1)
        E.caja(p - n*0.0006*s, (L/2, 0.0013*s, 0.0016*s), tag="rayon", k=0.0008, redondeo=0.0008, prioridad=0.03, M=M)
        E.prims[-1].region = "capa_rayon"
    if dano >= 0.5:                                          # grietas: surcos quebrados de dos o tres tramos
        for _ in range(int(round(6*dano))):
            p, n = punto_torso(True); a = tangente(n)
            for _t in range(int(rng.integers(2, 4))):
                L = rng.uniform(0.025, 0.05)*s; M = np.stack([a, np.cross(n, a), n], 1)
                E.caja(p + a*L/2, (L/2, 0.0018*s, 0.007*s), tag="armadura", k=0.001, redondeo=0.001, M=M, op="resta")
                p = p + a*L; a = _n(a + np.cross(n, a)*rng.uniform(-0.9, 0.9))


def sobre_armadura(E, J, tag, t, s=1.0):
    """Tela por encima de la armadura (la bata de Sofía): el chaleco acolchado inflado lo que sobresalen las placas
    más la tela, en dos mitades con escote en V solo al frente. Así nada de la armadura atraviesa la bata."""
    from sdf import Prim
    pe = np.array(J["pecho"])
    extra = getattr(E, "_armadura_sobre", 0.02*s) + 0.004*s + t
    for p in [p for p in E.prims if p.tag == "acolchado" and p.tipo == "tubo" and p.region == "capa_armadura" and p.op == "union"]:
        kw = dict(p.kw); kw["RX"] = np.asarray(kw["RX"]) + extra; kw["RY"] = np.asarray(kw["RY"]) + extra
        sx = 1 if any(np.allclose(n_, (-1, 0, 0)) for _, n_ in p.cortes) else -1     # la mitad de este chaleco
        cortes = [((0, 0, 0), _n(V(-sx, -0.3, 0))), ((0, 0, pe[2] - 0.06*s), (0, 0, -1)),       # al frente queda abierta
                  ((0, 0, pe[2] + 0.12*s), _n(V(-sx*1.2, -0.8, 1)))]
        E.prims.append(Prim("tubo", tag, 0.006, cortes=cortes, region="capa_" + tag, prioridad=0.004, **kw))
