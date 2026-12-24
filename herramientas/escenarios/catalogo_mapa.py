import math
import base, kit, lugares, interiores
r = math.radians


def salon_503(E):
    with E.en(rz=180): lugares.salon(E, "503", "503", hoja_aparte=True)
    x = -(7.0 - 1.4); y = 5.0 + lugares.GRUESO/2          # la hoja que se mueve, en el muro del pasillo
    E.suelto("puerta_salon", lambda P: kit.hoja_puerta(P), origen=(x - .5, y, 0), anim=[("abrir", "rot", [(0, (0, 0, 0)), (.8, (0, 0, 0)), (1.8, (0, 0, r(-82))), (4.0, (0, 0, r(-82))), (5.2, (0, 0, 0))])])


def salon_407(E):
    with E.en(espejo=True): lugares.salon(E, "407", "407")


def laboratorio(E):
    interiores.laboratorio(E)          # la puerta del cuarto frío tiembla: «un golpe cada pocos segundos, como un reloj descompuesto»
    cl = []
    for i in range(9): t = i*.6; cl += [(t, (0, 0, r(-90))), (t + .06, (r(-.6), r(-.8), r(-89.3))), (t + .18, (0, 0, r(-90)))]
    E.suelto("puerta_cuarto_frio", lambda P: interiores.puerta_fria(P), origen=(7.0 - .13, 1.2 + .55, 0), anim=[("golpes", "rot", cl)])


LUGARES = {
    "salon_503": dict(fn=salon_503), "salon_407": dict(fn=salon_407),
    "pasillo": dict(fn=lugares.pasillo_quinto), "cuarto_zet": dict(fn=lugares.cuarto_limpieza), "bano_tercero": dict(fn=lugares.bano),
    "pasillo_labs": dict(fn=interiores.pasillo_laboratorios), "laboratorio": dict(fn=laboratorio), "vestibulo": dict(fn=interiores.vestibulo),
    "escaleras": dict(fn=interiores.escaleras), "biblioteca": dict(fn=interiores.biblioteca), "cafeteria": dict(fn=interiores.cafeteria),
}
import exteriores as X


def nublado(fn):
    def f(E): E.luz = dict(X.NUBLADO); E.paso = 2.4; fn(E)
    return f


def _talleres(E): E.luz = dict(X.NUBLADO, minimo=.52, lamparas=3.2, techo_pasa=.45); E.paso = 1.8; X.talleres(E)
def _gimnasio(E): E.luz = dict(X.NUBLADO, minimo=.36, lamparas=1.4, techo_pasa=.7, sol=.25); E.paso = 1.8; X.gimnasio(E)
def _quinto(E): E.paso = 1.2; E.luz = dict(cielo=1.2, lamparas=4.0, sol=0.0, techo_pasa=.25, minimo=.34); X.quinto_piso(E)


LUGARES.update({"fuente_asta": dict(fn=nublado(X.explanada)), "edificio": dict(fn=nublado(X.edificio)), "quinto_piso": dict(fn=_quinto), "talleres": dict(fn=_talleres), "gimnasio": dict(fn=_gimnasio),
                "estacionamiento": dict(fn=nublado(X.estacionamiento)), "entrada_estadio": dict(fn=nublado(X.entrada_estadio)), "campus": dict(fn=nublado(X.campus))})
