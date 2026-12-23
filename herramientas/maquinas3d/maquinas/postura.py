"""De ángulos a matrices: pone cada tramo de una pata en su lugar (y apunta los pistones)."""
import numpy as np
from .piezas import marco, T
from .pata import LF, LT, LE, OREJA, BASE, PIN_A, PIN_B, EJE_A, EJE_B, PT0, PT1
RC, ZC = 1029., 635.               # radio y altura del círculo de las caderas
REL = 20.                          # doblez del tobillo con el que se midió el pistón
def _r(g): a = np.radians(g); return np.array([[np.cos(a), -np.sin(a)], [np.sin(a), np.cos(a)]])
P1L = _r(REL) @ (np.array(PT1) - (LT, 0))      # punta del pistón del tobillo, en el marco del eslabón

def tramo(M0, o, g):
    """matriz de un tramo dentro del plano de la pata: origen o=(x, y), girado g grados"""
    c, s = np.cos(np.radians(g)), np.sin(np.radians(g)); return M0 @ marco((o[0], o[1], 0), (c, s, 0), (-s, c, 0))

def pata(cadera, azimut, femur, tibia, tobillo, pinza, dedo_a=0., dedo_b=0.):
    """cadera = (x, y, z) mm; azimut hacia donde sale; los demás ángulos son contra el horizonte (grados). Regresa dict nombre -> matriz 4x4 (mm)"""
    a = np.radians(azimut); M0 = marco(cadera, (np.cos(a), np.sin(a), 0), (0, 0, 1)); d = lambda g: np.array([np.cos(np.radians(g)), np.sin(np.radians(g))]); en = lambda o, g, p: o + _r(g) @ np.array(p, float)
    H = np.zeros(2); K = H + d(femur) * LF; A = K + d(tibia) * LT; G = A + d(tobillo) * LE; o = dict(coxa=M0, femur=tramo(M0, H, femur), tibia=tramo(M0, K, tibia), eslabon=tramo(M0, A, tobillo), dedo_a=tramo(M0, G, pinza + dedo_a), dedo_b=tramo(M0, G, pinza + dedo_b))
    def mira(n1, n2, p, q): v = q - p; g = np.degrees(np.arctan2(v[1], v[0])); o[n1] = tramo(M0, p, g); o[n2] = tramo(M0, q, g + 180)
    mira('camisa', 'vastago', np.array(BASE), en(K, tibia, OREJA)); mira('camisa_tobillo', 'vastago_tobillo', en(K, tibia, PT0), en(A, tobillo, P1L))
    for n, pin, eje, g in (('vastago_a', PIN_A, EJE_A, pinza + dedo_a), ('vastago_b', PIN_B, EJE_B, pinza + dedo_b)): p, q = en(G, g, pin), en(A, tobillo, eje); v = q - p; o[n] = tramo(M0, p, np.degrees(np.arctan2(v[1], v[0])))
    return o
