"""Mutaciones de los infectados esculpidas sobre el cuerpo y la ropa: tumores, pústulas y huesos salidos.
Inspiradas en la idea de los infectados especiales de los juegos de zombis, con diseño propio del libro."""
import numpy as np
from ropa import _superficie, _n

V = lambda *a: np.array(a, float)

def _todas(E):
    return {p.region for p in E.prims if p.region and p.op == "union"}

def _base(d):
    d = _n(np.asarray(d, float))
    a = _n(np.cross(d, V(0, 0, 1)) if abs(d[2]) < 0.9 else np.cross(d, V(1, 0, 0)))
    return d, a, np.cross(d, a)

def brotes(E, region, centro, hacia, n=8, r=(0.012, 0.035), radio=0.07, tag="tumor", seed=1, alargar=1.0):
    """Racimo de bultos pegados a la superficie. centro: punto de referencia; hacia: del exterior al cuerpo."""
    rng = np.random.default_rng(seed); d, a, b = _base(hacia)
    regs = _todas(E); E.region = region
    for _ in range(n):
        ang = rng.uniform(0, 2*np.pi); rr = radio*np.sqrt(rng.uniform())
        o = np.asarray(centro, float) + (a*np.cos(ang) + b*np.sin(ang))*rr
        p = _superficie(E, regs, o, d)
        rad = rng.uniform(*r)
        E.elip(p - d*rad*0.3, (rad*rng.uniform(0.85, 1.15), rad*rng.uniform(0.85, 1.15), rad*alargar*rng.uniform(0.9, 1.3)),
               tag=tag, k=0.007, prioridad=0.02)
    E.region = None

def espolones(E, region, a0, a1, hacia, n=3, largo=(0.03, 0.06), r=0.011, tag="hueso_exp", seed=2, inclinar=(0, 0, 0.5)):
    """Astillas de hueso que salen por la piel/ropa a lo largo del tramo a0-a1."""
    rng = np.random.default_rng(seed); d, _, _ = _base(hacia)
    regs = _todas(E); E.region = region
    a0, a1 = np.asarray(a0, float), np.asarray(a1, float)
    for i in range(n):
        t = (i + 0.5)/n + rng.uniform(-0.08, 0.08)
        p = _superficie(E, regs, a0 + (a1 - a0)*t, d)
        sal = _n(-d + np.asarray(inclinar) + rng.normal(0, 0.15, 3))
        L = rng.uniform(*largo)
        E.cono(p + d*0.01, p - d*0.002 + sal*L, r, 0.0015, tag=tag, k=0.004, prioridad=0.03)
        E.elip(p, (r*1.9, r*1.9, r*1.6), tag="herida", k=0.006, prioridad=0.025)       # carne abierta alrededor
    E.region = None

def herida(E, region, centro, hacia, tam=0.03, seed=3):
    rng = np.random.default_rng(seed); d, a, b = _base(hacia)
    p = _superficie(E, _todas(E), centro, d); E.region = region
    for _ in range(4):
        o = p + (a*rng.uniform(-1, 1) + b*rng.uniform(-1, 1))*tam*0.5
        E.elip(o - d*0.004, (tam*rng.uniform(0.4, 0.7), tam*rng.uniform(0.4, 0.7), tam*rng.uniform(0.4, 0.7)), tag="herida", k=0.006, prioridad=0.02)
    E.region = None

def mordida(E, region, centro, hacia, tam=0.05, seed=4):
    """Mordida: dos arcos de marcas de dientes sobre un moretón, encima de la piel o de la ropa rota."""
    rng = np.random.default_rng(seed); d, a, b = _base(hacia)
    giro = rng.uniform(0, np.pi); a, b = a*np.cos(giro) + b*np.sin(giro), -a*np.sin(giro) + b*np.cos(giro)
    p = _superficie(E, _todas(E), centro, d); E.region = region
    E.elip(p - d*0.003, (tam*0.62, tam*0.5, 0.006), tag="moreton", k=0.004, prioridad=0.015, M=np.stack([a, b, d], 1))
    for lado in (1, -1):                      # arco de arriba y de abajo
        for i in range(6):
            u = (i - 2.5)/2.5
            o = p + a*u*tam*0.42 + b*lado*tam*0.26*(1 - 0.45*u*u)
            o = _superficie(E, _todas(E), o + d*-0.03, d)
            r = 0.0042 + 0.0012*rng.uniform()
            E.elip(o - d*0.0015, (r, r*0.8, r), tag="herida", k=0.002, prioridad=0.03)
    E.region = None

def escritura(E, region, a0, a1, hacia, renglones=4, tag="tinta", seed=5, ancho=0.022):
    """Renglones escritos a mano sobre la piel (las horas que Sofía se anota en el antebrazo)."""
    rng = np.random.default_rng(seed); d, _, _ = _base(hacia)
    a0, a1 = np.asarray(a0, float), np.asarray(a1, float)
    eje = _n(a1 - a0); lat = _n(np.cross(d, eje))
    regs = {region}; E.region = region          # solo la piel del antebrazo (no la bata que cuelga delante)
    L = np.linalg.norm(a1 - a0)
    for r in range(renglones):
        y = (r - (renglones - 1)/2)*0.0085
        x = 0.0
        while x < L*rng.uniform(0.7, 1.0):
            w = rng.uniform(0.004, 0.011)              # una "palabra" o un número
            c = a0 + eje*(x + w/2) + lat*y
            p = _superficie(E, regs, c, d)
            M = np.stack([eje, lat, d], 1)
            E.elip(p - d*0.0012, (w/2, 0.0014, 0.0016), tag=tag, k=0.0008, prioridad=0.035, M=M)
            x += w + rng.uniform(0.002, 0.005)
    E.region = None
