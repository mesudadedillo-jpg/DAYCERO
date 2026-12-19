"""Cinemática inversa para poses de brazos: busca los ángulos de Cuerpo.brazo() que llevan un punto de la mano
(o de lo que lleva en ella) a un lugar dado, con una orientación dada. Se usa al diseñar gestos: los ángulos que
salen se escriben en movimientos.py / elenco.py (así la animación no depende de esto en tiempo de construcción)."""
import math
import numpy as np
from mathutils import Vector
from scipy.optimize import least_squares

PARAMS = ("adelante", "abrir", "giro", "codo", "muneca", "mano_giro", "torcer")
LIMITES = {"adelante": (-40, 170), "abrir": (-45, 120), "giro": (-70, 70), "codo": (0, 150),
           "muneca": (-75, 75), "mano_giro": (-90, 90), "torcer": (-90, 110)}
MANO = {"L": "LeftHand", "R": "RightHand"}

def posado(rig, hueso, x):
    """Lugar de un punto de reposo x (pegado a ese hueso) en la última pose resuelta."""
    pos, G, _ = rig.ult
    return pos[hueso] + G[hueso] @ (Vector(x) - rig.cab[hueso])

def girado(rig, hueso, v):
    pos, G, _ = rig.ult
    return G[hueso] @ Vector(v)

def en_torso(rig, off, hueso="UpperTorso"):
    """Punto a off (metros, ejes del torso en reposo: X izquierda, -Y al frente, Z arriba) del torso ya posado."""
    pos, G, _ = rig.ult
    return pos[hueso] + G[hueso] @ Vector(off)

def resolver(rig, base, lado, metas, x0=None, fijos=None, reg=0.0004):
    """base(C) arma el resto de la pose (torso, cabeza, el otro brazo...).
    metas: lista de (tipo, dato_reposo, objetivo(rig)->Vector, peso):
      ("p", punto de reposo en la mano, objetivo) lleva ese punto ahí;
      ("d", vector de reposo de la mano, dirección objetivo) lo alinea.
    Devuelve dict de ángulos para Cuerpo.brazo."""
    import movimientos as mv
    fijos = fijos or {}
    libres = [p for p in PARAMS if p not in fijos]
    x0 = np.array([(x0 or {}).get(p, {"codo": 60, "adelante": 30}.get(p, 3.0)) for p in libres], float)
    lo = np.array([LIMITES[p][0] for p in libres], float); hi = np.array([LIMITES[p][1] for p in libres], float)
    x0 = np.where(np.abs(x0) < 0.5, 1.0, x0)          # en 0 exacto la derivada numérica no arranca
    x0 = np.clip(x0, lo + 1e-3, hi - 1e-3)
    h = MANO[lado]
    def pose(x):
        C = mv.Cuerpo(rig, base.E)
        base(C)
        C.soltar(lado)
        C.brazo(lado, **{**fijos, **dict(zip(libres, x))})
        rig.resolver(C.pose())
    def res(x):
        pose(x)
        r = []
        for tipo, dato, obj, w in metas:
            o = obj(rig)
            if tipo == "p": r.extend(list((posado(rig, h, dato) - o) * w))
            else: r.extend(list((girado(rig, h, dato).normalized() - o.normalized()) * w))
        r.extend(list((x - x0) * reg))            # entre soluciones iguales, la más cercana a la inicial
        return np.array(r)
    sol = least_squares(res, x0, bounds=(lo, hi), diff_step=0.02, max_nfev=600, x_scale=20.0)
    pose(sol.x)
    out = {**fijos, **{p: round(float(v), 1) for p, v in zip(libres, sol.x)}}
    return out, float(np.sqrt(np.mean(sol.fun[:-len(libres)]**2)))
