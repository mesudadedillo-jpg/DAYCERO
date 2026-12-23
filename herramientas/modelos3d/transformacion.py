"""Contagio y transformación (sección «Transformaciones» de la página y el juego de Roblox).

- «contagio» (versión humana): la mordida en el cuello, el tambaleo, se dobla, cae en cuclillas y convulsiona.
- «despertar» (versión infectada): empieza donde termina el contagio, se sacude, se levanta y ruge.

La página reproduce las dos seguidas con un fundido en el momento en que el cuerpo queda agachado.
Los dos movimientos se registran en movimientos.ATAQUES como cualquier otro ataque (accion con claves).
"""
import movimientos as mv

# postura de pie relajada (sin la guardia de combate de los ataques)
DE_PIE = dict(pieL=-0.06, pieR=0.08, rx=0.0, ry=0.0, rz=-0.02, pel_ax=0, pel_az=0, adelante=2, lado=0, giro=0,
              Ladel=6, Labrir=6, Lgiro=0, Lcodo=15, Lmun=0, Ltor=0, Lmg=0,
              Radel=6, Rabrir=6, Rgiro=0, Rcodo=15, Rmun=0, Rtor=0, Rmg=0,
              cab=0, cab_giro=0, cab_lado=0, pitchL=0, pitchR=0, altoL=0, altoR=0)

def _claves(*pares):
    """Cada clave parte de la anterior y solo escribe lo que cambia (la interpolación necesita claves completas)."""
    out, act = [], dict(DE_PIE)
    for t, d in pares:
        act = {**act, **d}
        out.append((t, dict(act)))
    return out

AGACHADO = dict(rz=-0.5, adelante=55, cab=30, pieL=-0.2, pieR=0.25, Ladel=14, Radel=14, Lcodo=25, Rcodo=25, Labrir=8, Rabrir=8, giro=0)

CONTAGIO = _claves(
    (0.0, {}),
    # la mordida: la mano derecha al cuello, la cabeza se aparta y da un paso atrás
    (0.08, dict(Radel=95, Rabrir=-55, Rcodo=140, cab_lado=-25, adelante=8, giro=-15, ry=0.06, Ladel=25, Labrir=30, Lcodo=40)),
    (0.22, dict(rz=-0.08, ry=0.1, pieR=0.2, cab=-10)),
    # se dobla del dolor, las dos manos al estómago
    (0.36, dict(adelante=40, rz=-0.25, Ladel=45, Lcodo=110, Labrir=-35, Radel=45, Rcodo=110, Rabrir=-35, cab=25, cab_lado=0, giro=0, ry=0.04)),
    # cae en cuclillas
    (0.5, dict(AGACHADO, ry=0.0)),
    # convulsiones
    (0.62, dict(adelante=30, cab=-30, Labrir=50, Rabrir=50, Ladel=40, Radel=40, giro=15)),
    (0.68, dict(adelante=60, cab=35, Labrir=10, Rabrir=10, giro=-15)),
    (0.74, dict(adelante=25, cab=-40, Labrir=60, Rabrir=55, giro=10)),
    (0.8, dict(adelante=58, cab=30, giro=-10)),
    (0.86, dict(adelante=35, cab=-20, Labrir=45, Rabrir=45, giro=6)),
    (0.93, dict(AGACHADO, adelante=60, cab=40, Ladel=10, Radel=10, Lcodo=20, Rcodo=20)),
    (1.0, dict(AGACHADO, adelante=60, cab=40, Ladel=10, Radel=10, Lcodo=20, Rcodo=20)),
)

def despertar_claves(joroba=0.0):
    """El infectado ya trae su joroba sumada (accion la agrega): se descuenta para que empiece igual de agachado."""
    a = 60 - joroba
    return _claves(
        (0.0, dict(AGACHADO, adelante=a, cab=40, Ladel=10, Radel=10, Lcodo=20, Rcodo=20)),
        (0.12, dict(cab=-12, Ladel=16)),                                   # un tirón de la cabeza
        (0.22, dict(cab=35, Ladel=10)),
        (0.34, dict(Ladel=60, Radel=60, Lcodo=10, Rcodo=10, adelante=a - 8)),     # apoya las manos
        (0.55, dict(rz=-0.25, adelante=25 - joroba*0.5, cab=10, Ladel=50, Radel=45, Lcodo=12, Rcodo=14, pieL=-0.12, pieR=0.14)),
        # de pie: ruge con los brazos abiertos
        (0.7, dict(rz=-0.06, adelante=-10 - joroba, cab=-35, Labrir=50, Rabrir=50, Ladel=30, Radel=30, Lcodo=30, Rcodo=30, pieL=-0.06, pieR=0.08)),
        (0.85, dict(cab=-38, Labrir=55, Rabrir=55)),
        (1.0, dict(rz=-0.04, adelante=0, cab=0, Labrir=6, Rabrir=6, Ladel=40, Radel=36, Lcodo=12, Rcodo=14)),
    )

mv.ATAQUES["contagio"] = (CONTAGIO, 4.0)
mv.ATAQUES["despertar"] = (despertar_claves(), 3.0)

_ataque_original = mv.ataque
def _ataque(E, rig, nombre, extra=None):
    if nombre == "despertar":
        return mv.accion(E, rig, despertar_claves(E.joroba), 3.0, base=extra)
    return _ataque_original(E, rig, nombre, extra)
mv.ataque = _ataque
