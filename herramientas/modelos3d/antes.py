"""Los infectados antes de la infección («así creemos que eran»).

Cada versión humana es hija de su infectado (hereda cuerpo, ropa y accesorios) y la clase Antes le quita la capa de
infección: piel sana, sin mordidas ni mutaciones, sin ojos rojos, ropa limpia y entera, y se mueve como persona.
Además lleva la animación «contagio» (transformacion.py); el infectado lleva «despertar».
"""
import numpy as np
import transformacion   # registra contagio y despertar
import personajes as P
import prendas as pr
import armas, ropa
from personajes import Personaje, ANIMS_BASE


class Antes:
    infectado = False
    estilo_antes = {}
    huesos_extra = ()
    calzado = {}

    def estilo_(self): return dict(self.estilo_antes)
    def animaciones(self): return {**ANIMS_BASE, "contagio": ("contagio",)}
    def detalles(self, E, J, P_): pass                               # sin mordidas ni mutaciones
    def piezas(self, J): return Personaje.piezas(self, J)            # sin ojos rojos


class ComunAntes(Antes, P.Comun):
    cid = "comun_antes"
    piel = "media"
    def pelo(self): return pr.Pelo("corto")
    def armas(self, J): return [armas.credencial(J), armas.mochila(J, color="gris")]

class CorredorAntes(Antes, P.Corredor):
    cid = "corredor_antes"
    piel = "media"
    estilo_antes = dict(v_caminar=1.4, v_correr=4.2, braceo=1.3)

class BataAntes(Antes, P.DoctoraBata):
    cid = "bata_antes"
    piel = "clara"
    def prendas(self):
        return [pr.Playera("quirurgico", "corta", 0.008), pr.Pantalon("quirurgico", t=0.012),
                pr.Bata("bata", t=0.018, manga="corta", t_manga=0.017, largo=0.36)]
    def pelo(self): return pr.Pelo("chongo")

class GuardiaAntes(Antes, P.Guardia):
    cid = "guardia_antes"
    piel = "morena"
    estilo_antes = dict(pesado=0.4)
    calzado = dict(alto=True)

class EcoAntes(Antes, P.Eco):
    cid = "eco_antes"
    piel = "media"
    def pelo(self): return pr.Pelo("fleco")
    def armas(self, J): return [armas.mochila(J, color="plastico_negro")]

class CaminanteAntes(Antes, P.Caminante):
    cid = "caminante_antes"
    piel = "morena"
    estilo_antes = dict(pesado=0.6, v_caminar=1.2)
    def pelo(self): return pr.Pelo("corto")
    def armas(self, J): return []

class GanchoAntes(Antes, P.Gancho):
    cid = "gancho_antes"
    piel = "clara"
    P = {"s": 1.05, "g": 0.8, "flaco": 1, "lb": 1.0, "ll": 1.06, "an": 0.95}
    def pelo(self): return pr.Pelo("corto")
    def armas(self, J): return []

class CrisolAntes(Antes, P.Crisol):
    cid = "crisol_antes"
    piel = "oscura"
    P = {"s": 1.02, "g": 1.15, "an": 1.06, "panza": 0.8}
    estilo_antes = dict(pesado=0.8, v_caminar=1.1)
    def vestir_ropa(self, E, J, P_):
        ropa.torso(E, J, "camisa", t=0.012, hasta="cadera", cuello="alto")
        ropa.mangas(E, J, "camisa", "corta", t=0.012)
        ropa.pantalon(E, J, "pants", t=0.016)
    def pelo(self): return pr.Pelo("rapado")
    def armas(self, J): return []

class AlfaAntes(Antes, P.Alfa):
    cid = "alfa_antes"
    piel = "clara"
    estilo_antes = dict(v_caminar=1.2, braceo=0.6)
    calzado = {}
    def prendas(self): return [pr.Sudadera("sudadera", cordones=True), pr.Pantalon("jeans", t=0.008)]
    def vestir_ropa(self, E, J, P_): Personaje.vestir_ropa(self, E, J, P_)
    def pelo(self): return pr.Pelo("lacio")
    def armas(self, J): return [armas.lentes(J, "plastico_negro")]


ANTES = [ComunAntes, CorredorAntes, BataAntes, GuardiaAntes, EcoAntes, CaminanteAntes, GanchoAntes, CrisolAntes, AlfaAntes]

# el infectado aprende a «despertar» (lo heredan todos los infectados especiales)
P.Infectado.anims = {**P.Infectado.anims, "despertar": ("despertar",)}
P.ELENCO.extend(ANTES)
