"""Rostros por medidas: se piden milímetros (ancho de mandíbula, nariz, boca, ojos…) y se calcula solo cuánto mover cada forma de MakeHuman.

    MUJER = dict(mandibula=48, nariz=15, ...)      # medios anchos y alturas en mm, ya en tamaño final
    pesos = calcula(base, medidas)                 # {forma: cuánto}

Las medidas de partida salen de tablas de antropometría de adultos jóvenes (Farkas), con los ojos un poco más grandes."""
import functools
import numpy as np
from scipy.optimize import lsq_linear
import mh

# vértices de la malla de MakeHuman (lado izquierdo de la persona)
IDX = dict(coronilla=881, glabela=169, nasion=134, puente=5063, punta=297, subnasal=5072, labio_a=455, boca=520, labio_b=492, surco=724, pogonion=5162, menton=5296,
           frente=244, craneo_a=7582, craneo_b=7674, craneo_c=7746, ojo_d=13365, ojo_f=13376, ala=7057, comisura=7164, gonion=7597, media=11834, barbilla=11779, pomulo=11791, cachete=11767)

@functools.lru_cache(None)
def _fijos():
    """los que se encuentran por posición: orillas de los párpados, ceja, sien y contorno de la cara"""
    V, F, T, FT, G = mh.base(); N = mh.forma("female", etnia=(("caucasian", .6), ("asian", .3), ("african", .1)), musculo=.4, peso=.45); cu = np.unique([i for f, g in zip(F, G) if g == "body" for i in f]); top = N[cu][:, 2].max(); P = (N[cu] - [0, 0, top])*1000
    def cerca(p): return int(cu[np.argmin(np.linalg.norm(P - p, axis=1))])
    def ancho(z, y0, y1): m = (np.abs(P[:, 2] - z) < 4) & (P[:, 1] > y0) & (P[:, 1] < y1) & (P[:, 0] > 0); i = np.nonzero(m)[0]; return int(cu[i[np.argmax(P[i, 0])]])
    pe = {n: np.unique([i for f, g in zip(F, G) if g == "helper-l-eyelashes-" + n for i in f]) for n in "12"}; q = {}
    for nom, ref in (("parpado_a", (28.7, -125.1, -100.9)), ("parpado_b", (28.4, -124.5, -109.1))): q[nom] = cerca(np.array(ref))
    d = np.linalg.norm(mh.objetivo("eyebrows/eyebrows-trans-forward"), axis=1); m = np.zeros(len(N), bool); m[cu] = True; i = np.nonzero(m & (N[:, 0] > .022) & (N[:, 0] < .034))[0]; q["arco"] = int(i[np.argmax(d[i])])
    q["sien"] = ancho(-78, -100, -62); q["cigoma"] = ancho(-124, -90, -55); q["lado_boca"] = ancho(-160, -110, -62); return {**IDX, **q}

# cada medida = combinación lineal de coordenadas (vértice, eje, factor), en mm finales
def _medidas():
    I = _fijos(); X, Y, Z = 0, 1, 2; d = lambda a, b, e: ((I[a], e, 1.), (I[b], e, -1.)); return dict(
        cabeza=d("coronilla", "menton", Z), frente_nariz=d("nasion", "subnasal", Z), nariz_boca=d("subnasal", "boca", Z), boca_menton=d("boca", "menton", Z), labio_sup=d("labio_a", "boca", Z), labio_inf=d("boca", "labio_b", Z),
        lagrimal=((I["ojo_d"], X, 1.),), ojo_ancho=d("ojo_f", "ojo_d", X), ojo_alto=d("parpado_a", "parpado_b", Z), ojo_sube=d("ojo_f", "ojo_d", Z), ojos_nasion=d("nasion", "ojo_d", Z),
        nariz=((I["ala"], X, 1.),), nariz_sale=d("subnasal", "punta", Y), punta_sube=d("punta", "subnasal", Z), boca=((I["comisura"], X, 1.),), comisura=d("comisura", "boca", Z),
        mandibula=((I["gonion"], X, 1.),), quijada_media=((I["media"], X, 1.),), barbilla=((I["barbilla"], X, 1.),), cigoma=((I["cigoma"], X, 1.),), pomulo=((I["pomulo"], X, 1.),), pomulo_sale=d("subnasal", "pomulo", Y), cachete=((I["cachete"], X, 1.),), lado_boca=((I["lado_boca"], X, 1.),), sien=((I["sien"], X, 1.),), craneo_a=((I["craneo_a"], X, 1.),), craneo_b=((I["craneo_b"], X, 1.),), craneo_c=((I["craneo_c"], X, 1.),), alto_a=d("coronilla", "craneo_a", Z), alto_c=d("coronilla", "craneo_c", Z), frente=d("nasion", "frente", Y),
        barbilla_sale=d("subnasal", "pogonion", Y), surco=d("surco", "pogonion", Y), labio_sale=d("subnasal", "labio_a", Y), labio_b_sale=d("subnasal", "labio_b", Y), arco=d("nasion", "arco", Y), glabela=d("nasion", "glabela", Y))

# qué tanto importa cada una (1/mm de tolerancia)
TOL = dict(cabeza=1.5, frente_nariz=1.2, nariz_boca=.8, boca_menton=1., labio_sup=.7, labio_inf=.7, lagrimal=.7, ojo_ancho=.7, ojo_alto=.5, ojo_sube=.6, ojos_nasion=1.5, nariz=.6, nariz_sale=1., punta_sube=.8, boca=.8, comisura=.35, mandibula=1.2, quijada_media=1.2, barbilla=1., cigoma=1.5, pomulo=1.5, pomulo_sale=2., cachete=1.5, lado_boca=1.5, sien=2., barbilla_sale=1., surco=.8, labio_sale=.8, labio_b_sale=.8, arco=.8, glabela=.8, craneo_a=1.2, craneo_b=1.2, craneo_c=1.5, alto_a=2., alto_c=1.5, frente=1.5)

GRUPOS = ("head/head-oval", "head/head-round", "head/head-rectangular", "head/head-square", "head/head-invertedtriangular", "head/head-diamond", "head/head-triangular", "head/head-fat-decr", "head/head-fat-incr", "head/head-scale-vert-decr", "head/head-scale-vert-incr", "head/head-scale-horiz-decr", "head/head-scale-horiz-incr",
          "forehead/forehead-scale-vert-decr", "forehead/forehead-scale-vert-incr", "forehead/forehead-temple-decr", "forehead/forehead-temple-incr", "forehead/forehead-trans-backward", "forehead/forehead-trans-forward", "forehead/forehead-nubian-decr", "forehead/forehead-nubian-incr",
          "eyebrows/eyebrows-trans-backward", "eyebrows/eyebrows-trans-forward", "eyebrows/eyebrows-trans-up", "eyebrows/eyebrows-trans-down",
          "eyes/#-eye-scale-incr", "eyes/#-eye-scale-decr", "eyes/#-eye-height2-incr", "eyes/#-eye-height2-decr", "eyes/#-eye-corner1-up", "eyes/#-eye-corner1-down", "eyes/#-eye-corner2-up", "eyes/#-eye-corner2-down", "eyes/#-eye-trans-in", "eyes/#-eye-trans-out", "eyes/#-eye-trans-up", "eyes/#-eye-trans-down", "eyes/#-eye-push1-in", "eyes/#-eye-push1-out", "eyes/#-eye-push2-in", "eyes/#-eye-push2-out",
          "nose/nose-scale-horiz-decr", "nose/nose-scale-horiz-incr", "nose/nose-scale-vert-decr", "nose/nose-scale-vert-incr", "nose/nose-scale-depth-decr", "nose/nose-scale-depth-incr", "nose/nose-trans-up", "nose/nose-trans-down", "nose/nose-trans-backward", "nose/nose-trans-forward", "nose/nose-point-up", "nose/nose-greek-decr", "nose/nose-greek-incr", "nose/nose-base-up", "nose/nose-base-down", "nose/nose-nostrils-width-decr", "nose/nose-nostrils-width-incr",
          "mouth/mouth-scale-horiz-decr", "mouth/mouth-scale-horiz-incr", "mouth/mouth-scale-vert-decr", "mouth/mouth-scale-vert-incr", "mouth/mouth-trans-up", "mouth/mouth-trans-down", "mouth/mouth-trans-forward", "mouth/mouth-trans-backward", "mouth/mouth-angles-up", "mouth/mouth-angles-down", "mouth/mouth-upperlip-height-decr", "mouth/mouth-upperlip-height-incr", "mouth/mouth-lowerlip-height-decr", "mouth/mouth-lowerlip-height-incr",
          "chin/chin-bones-decr", "chin/chin-bones-incr", "chin/chin-width-decr", "chin/chin-width-incr", "chin/chin-height-decr", "chin/chin-height-incr", "chin/chin-prominent-decr", "chin/chin-prominent-incr", "chin/chin-prognathism-decr", "chin/chin-prognathism-incr", "chin/chin-triangle", "chin/chin-jaw-drop-decr", "chin/chin-jaw-drop-incr",
          "cheek/#-cheek-bones-decr", "cheek/#-cheek-bones-incr", "cheek/#-cheek-volume-decr", "cheek/#-cheek-volume-incr", "cheek/#-cheek-inner-decr", "cheek/#-cheek-inner-incr")

def _lados(r): return [r.replace("#", s) for s in "lr"] if "#" in r else [r]

@functools.lru_cache(None)
def _jacobiano():
    M = _medidas(); J = np.zeros((len(M), len(GRUPOS)))
    for j, g in enumerate(GRUPOS):
        d = sum(mh.objetivo(r) for r in _lados(g))
        for i, c in enumerate(M.values()): J[i, j] = sum(f*d[v, e] for v, e, f in c)
    return J*1000

def mide(V, k=1., ancho=1.):
    """medidas (mm finales) de una malla de MakeHuman con escala k y ensanche `ancho`"""
    return {n: 1000*k*sum(f*V[v, e]*(ancho if e == 0 else 1.) for v, e, f in c) for n, c in _medidas().items()}

def calcula(V, pide, k=1.04, ancho=1., freno=.55, tope=.85, extra=()):
    """V = malla sin rasgos; pide = {medida: mm finales}. Regresa {forma: cuánto}; `freno` evita caricaturas (más = más parecido a la base)"""
    M = list(_medidas()); m0 = mide(V, k, ancho); J = _jacobiano().copy()*k; ej = np.array([[f[0][1] for f in [c]][0] == 0 for c in _medidas().values()]); J[ej] *= ancho; ii = [i for i, n in enumerate(M) if n in pide]; T = np.array([TOL[M[i]] for i in ii]); A = J[ii]/T[:, None]; b = np.array([pide[M[i]] - m0[M[i]] for i in ii])/T; n = len(GRUPOS)
    r = lsq_linear(np.vstack([A, np.eye(n)*freno*2.2]), np.r_[b, np.zeros(n)], bounds=(0, tope), max_iter=200); w = r.x; return {g: float(round(x, 4)) for g, x in zip(GRUPOS, w) if x > .012}

if __name__ == "__main__":
    V = mh.forma("female", etnia=(("caucasian", .6), ("asian", .3), ("african", .1)), musculo=.35, peso=.42); print("mujer base", {a: round(b, 1) for a, b in mide(V, 1.04).items()})
    V = mh.forma("male", etnia=(("caucasian", .6), ("asian", .3), ("african", .1)), musculo=.55, peso=.45); print("hombre base", {a: round(b, 1) for a, b in mide(V, 1.06).items()}); print(_fijos())
