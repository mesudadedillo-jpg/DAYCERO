"""Malla libre de MakeHuman (CC0): se usa solo para la cabeza (cara, orejas, ojos, dientes). Blender: Z arriba, mira a -Y, su izquierda es +X, metros."""
import functools, os
import numpy as np
AQUI = os.path.dirname(os.path.abspath(__file__))
D = os.environ.get("MAKEHUMAN", "")                    # carpeta data de MakeHuman, por si se quiere usar un control que no venga en makehuman.npz

@functools.lru_cache(None)
def _datos(): return np.load(os.path.join(AQUI, "makehuman.npz"))

@functools.lru_cache(None)
def base():
    if not D: q = _datos(); li = lambda A: [[int(x) for x in f if x >= 0] for f in A]; return q["V"].astype(float), li(q["F"]), q["T"].astype(float), li(q["FT"]), q["grupos"][q["G"]]
    V, T, F, FT, G = [], [], [], [], []; g = None
    for ln in open(D + "/3dobjs/base.obj"):
        if ln.startswith("v "): V.append([float(x) for x in ln.split()[1:4]])
        elif ln.startswith("vt "): T.append([float(x) for x in ln.split()[1:3]])
        elif ln.startswith("g "): g = ln.split()[1]
        elif ln.startswith("f "): p = [t.split("/") for t in ln.split()[1:]]; F.append([int(a[0]) - 1 for a in p]); FT.append([int(a[1]) - 1 for a in p]); G.append(g)
    V = np.array(V); V = np.stack([V[:, 0], -V[:, 2], V[:, 1]], 1)*.1; return V, F, np.array(T), FT, np.array(G)

@functools.lru_cache(None)
def objetivo(ruta):
    n = len(base()[0]); d = np.zeros((n, 3))
    if "i:" + ruta in _datos(): q = _datos(); d[q["i:" + ruta]] = q["d:" + ruta]; return d
    for ln in open(f"{D}/targets/{ruta}.target"):
        if ln.startswith("#") or not ln.strip(): continue
        p = ln.split(); d[int(p[0])] = [float(p[1]), -float(p[3]), float(p[2])]
    return d*.1

def forma(genero="male", edad="young", etnia=(("caucasian", .5), ("asian", .35), ("african", .15)), musculo=.5, peso=.5, viejo=0., objetivos={}):
    """vértices con la mezcla pedida. viejo: 0 = joven, 1 = anciano; peso y músculo: 0..1; objetivos = {ruta: cuánto}"""
    V = base()[0].copy(); ed = (("young", 1 - viejo), ("old", viejo))
    for e, w in ed:
        if w <= 0: continue
        for et, k in etnia: V += w*k*objetivo(f"macrodetails/{et}-{genero}-{e}")
        for m, wm in (("minmuscle", max(0, 1 - 2*musculo)), ("averagemuscle", 1 - abs(2*musculo - 1)), ("maxmuscle", max(0, 2*musculo - 1))):
            for p, wp in (("minweight", max(0, 1 - 2*peso)), ("averageweight", 1 - abs(2*peso - 1)), ("maxweight", max(0, 2*peso - 1))):
                if wm*wp > 0: V += w*wm*wp*objetivo(f"macrodetails/universal-{genero}-{e}-{m}-{p}")
    for r, w in objetivos.items(): V += w*objetivo(r)
    return V
