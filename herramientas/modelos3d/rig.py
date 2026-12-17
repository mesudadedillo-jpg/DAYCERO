"""Pesos de piel por distancia a los huesos, restringidos por región del cuerpo."""
import numpy as np

CAND = {
    "pelvis": ["LowerTorso", "LeftUpperLeg", "RightUpperLeg", "UpperTorso"],
    "torso": ["UpperTorso", "LowerTorso", "LeftUpperArm", "RightUpperArm", "Head"],
    "cuello": ["Head", "UpperTorso"],
    "craneo": ["Head"], "cara": ["Head"],
}
for L, X in (("L", "Left"), ("R", "Right")):
    CAND["brazo_" + L] = [X + "UpperArm", "UpperTorso", X + "LowerArm"]
    CAND["antebrazo_" + L] = [X + "LowerArm", X + "UpperArm", X + "Hand"]
    CAND["mano_" + L] = [X + "Hand", X + "LowerArm"]
    CAND["muslo_" + L] = [X + "UpperLeg", "LowerTorso", X + "LowerLeg"]
    CAND["pierna_" + L] = [X + "LowerLeg", X + "UpperLeg", X + "Foot"]
    CAND["pie_" + L] = [X + "Foot", X + "LowerLeg"]

def dist_segmento(P, a, b):
    ab = b - a; t = np.clip(((P - a) @ ab) / (ab @ ab), 0, 1)
    return np.linalg.norm(P - (a + np.outer(t, ab)), axis=1)

def pesos(P, regiones, huesos, potencia=7.0, maximo=4):
    """P: (n,3) vértices. huesos: {nombre: (cabeza, cola)}. Devuelve {hueso: array de pesos}."""
    nombres = [h for h in huesos if h != "HumanoidRootPart"]
    D = np.stack([dist_segmento(P, np.array(huesos[h][0]), np.array(huesos[h][1])) for h in nombres], 1)
    W = 1.0 / np.maximum(D, 0.004) ** potencia
    mask = np.zeros_like(W)
    for i, r in enumerate(regiones):
        if r.startswith("dedo_"):
            X = "Left" if r[5] == "L" else "Right"
            dedo = f"{X}Dedo{r[6]}"
            cand = [dedo, X + "Hand"] if dedo in nombres else [X + "Hand", X + "LowerArm"]
        else:
            cand = CAND.get(r, nombres)
        for h in cand:
            if h in nombres: mask[i, nombres.index(h)] = 1
    W *= mask
    W[W.sum(1) == 0] = 1.0 / np.maximum(D[W.sum(1) == 0], 0.004) ** potencia
    # quedarse con los 'maximo' más grandes
    orden = np.argsort(-W, 1)
    keep = np.zeros_like(W, bool)
    np.put_along_axis(keep, orden[:, :maximo], True, 1)
    W = np.where(keep, W, 0)
    W /= W.sum(1, keepdims=True)
    W[W < 0.01] = 0
    W /= W.sum(1, keepdims=True)
    return {h: W[:, i] for i, h in enumerate(nombres)}
