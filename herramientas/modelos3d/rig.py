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

# el costado del pecho casi no sigue al brazo (que no se hunda la axila); el deltoide se apoya en el torso
FACTOR = {("torso", "UpperArm"): 0.3, ("brazo", "UpperTorso"): 2.0, ("pelvis", "UpperLeg"): 0.35, ("torso", "LowerTorso"): 1.5}

def dist_segmento(P, a, b):
    ab = b - a; t = np.clip(((P - a) @ ab) / (ab @ ab), 0, 1)
    return np.linalg.norm(P - (a + np.outer(t, ab)), axis=1)

def pesos(P, regiones, huesos, potencia=7.0, maximo=4, suelto=None):
    """P: (n,3) vértices. huesos: {nombre: (cabeza, cola)}. Devuelve {hueso: array de pesos}."""
    nombres = [h for h in huesos if h != "HumanoidRootPart"]
    D = np.stack([dist_segmento(P, np.array(huesos[h][0]), np.array(huesos[h][1])) for h in nombres], 1)
    W = 1.0 / np.maximum(D, 0.004) ** potencia
    # piernas y brazos no jalan lo que queda 'antes' de su articulación (la cintura no se dobla con el muslo)
    for j, h in enumerate(nombres):
        if not (h.endswith("UpperLeg") or h.endswith("UpperArm")): continue
        a_, b_ = np.array(huesos[h][0]), np.array(huesos[h][1]); ab = b_ - a_
        antes = np.clip(-((P - a_) @ ab) / np.linalg.norm(ab), 0, None)
        W[:, j] *= np.exp(-(antes / 0.045) ** 2)
    mask = np.zeros_like(W)
    # lo de 'brazo' que queda hacia adentro del hombro (axila, espalda) se pesa como torso: sin pliegues al bajar los brazos
    regiones = list(regiones)
    for lado, X in (("L", "Left"), ("R", "Right")):
        if X + "UpperArm" not in huesos: continue
        hx = abs(huesos[X + "UpperArm"][0][0])
        for i, r in enumerate(regiones):
            if r == "brazo_" + lado and abs(P[i, 0]) < hx - 0.015: regiones[i] = "torso"
    for i, r in enumerate(regiones):
        if r.startswith("dedo_"):
            X = "Left" if r[5] == "L" else "Right"
            dedo = f"{X}Dedo{r[6]}"
            cand = [dedo, X + "Hand"] if dedo in nombres else [X + "Hand", X + "LowerArm"]
        else:
            cand = CAND.get(r, nombres)
        for h in cand:
            if h in nombres: mask[i, nombres.index(h)] = FACTOR.get((r.split('_')[0], 'UpperArm' if h.endswith('UpperArm') else 'UpperLeg' if h.endswith('UpperLeg') else h), 1.0)
    W *= mask
    # en el torso, el brazo solo jala cerca del hombro (axila limpia, sin bulto en las costillas)
    reg_arr = np.array(regiones, dtype=object)
    for j, h in enumerate(nombres):
        if not h.endswith("UpperArm"): continue
        dh = np.linalg.norm(P - np.array(huesos[h][0]), axis=1)
        W[:, j] = np.where(reg_arr == "torso", W[:, j] * np.exp(-(dh / 0.08) ** 2), W[:, j])
    W[W.sum(1) == 0] = 1.0 / np.maximum(D[W.sum(1) == 0], 0.004) ** potencia
    # tela suelta (faldón de bata): sigue a la cadera y a las dos piernas a la vez, no a un solo muslo
    # (si no, la bata se parte en dos piezas al caminar)
    if suelto is not None and "LeftUpperLeg" in nombres and "RightUpperLeg" in nombres and "LowerTorso" in nombres:
        jL, jR, jT = nombres.index("LeftUpperLeg"), nombres.index("RightUpperLeg"), nombres.index("LowerTorso")
        m = np.asarray(suelto, bool) & np.array([str(r).startswith(("muslo_", "pierna_", "pelvis")) for r in regiones])
        if m.any():
            Wn = W / np.maximum(W.sum(1, keepdims=True), 1e-12)
            # cada lado de la bata sigue a su pierna, y más mientras más abajo: la rodilla ya no la atraviesa al caminar
            Pm = P[m]
            zc = 0.5*(huesos["LeftUpperLeg"][0][2] + huesos["RightUpperLeg"][0][2])
            xL = huesos["LeftUpperLeg"][0][0]
            abajo = np.clip((zc + 0.04 - Pm[:, 2])/0.3, 0, 1)
            lado = np.clip(0.5 + 0.5*Pm[:, 0]/max(abs(xL), 0.05), 0, 1)       # 1 = lado de la pierna izquierda
            pierna = 0.3 + 0.55*abajo
            mezcla_ = np.zeros((m.sum(), W.shape[1]))
            mezcla_[:, jT] = 1 - pierna; mezcla_[:, jL] = pierna*lado; mezcla_[:, jR] = pierna*(1 - lado)
            Wn[m] = 0.15 * Wn[m] + 0.85 * mezcla_
            W = Wn
    # quedarse con los 'maximo' más grandes
    orden = np.argsort(-W, 1)
    keep = np.zeros_like(W, bool)
    np.put_along_axis(keep, orden[:, :maximo], True, 1)
    W = np.where(keep, W, 0)
    W /= W.sum(1, keepdims=True)
    W[W < 0.01] = 0
    W /= W.sum(1, keepdims=True)
    return {h: W[:, i] for i, h in enumerate(nombres)}
