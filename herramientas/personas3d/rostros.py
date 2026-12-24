"""Los rostros del elenco. Todos salen de la cara promedio (natural) de MakeHuman, que es CC0, y cada persona la mueve POQUITO: dosis de .1 a .45.
Regla para que nadie parezca un cráneo con piel: nunca se sube el pómulo ni se hunde el cachete; lo que distingue a cada quien son ojos, nariz, boca y contorno.

    class CaraVale(RostroMujer):
        rasgos = {"nose/nose-point-up": .28}          # solo lo que cambia; lo demás se hereda

`#` = los dos lados. Los nombres son los de MakeHuman (makehuman/data/targets)."""
from cabeza import Cabeza

def mezcla(blanca, asiatica, africana): return (("caucasian", blanca), ("asian", asiatica), ("african", africana))

# =========================================================================== los dos rostros base
class RostroMujer(Cabeza):
    """óvalo suave, mejilla llena, frente lisa sin hueso de ceja, ojos un poco más grandes, nariz chica y barbilla fina"""
    genero, etnia, peso, musculo, ancho, alto_cabeza = "female", mezcla(.60, .30, .10), .57, .35, 1., .212
    redondea = .045
    rasgos = {"head/head-oval": .32, "eyebrows/eyebrows-trans-backward": .38, "eyes/#-eye-scale-incr": .36, "eyes/#-eye-bag-decr": .45,
              "nose/nose-scale-horiz-decr": .36, "nose/nose-scale-vert-decr": .20, "nose/nose-volume-decr": .28, "nose/nose-point-up": .15,
              "mouth/mouth-angles-up": .22, "mouth/mouth-upperlip-volume-incr": .16, "mouth/mouth-lowerlip-volume-incr": .14, "chin/chin-width-decr": .25, "chin/chin-triangle": .15, "chin/chin-height-decr": .15, "neck/neck-scale-horiz-decr": .8}

class RostroHombre(Cabeza):
    """mandíbula firme pero con carne, ceja recta, nariz recta mediana"""
    genero, etnia, peso, musculo, ancho, alto_cabeza = "male", mezcla(.60, .30, .10), .51, .54, 1., .224
    redondea = .030
    rasgos = {"head/head-square": -.12, "eyebrows/eyebrows-trans-backward": .10, "eyes/#-eye-scale-incr": .28, "eyes/#-eye-bag-decr": .45,
              "nose/nose-scale-horiz-decr": .28, "nose/nose-volume-decr": .25, "nose/nose-scale-vert-decr": .13,
              "mouth/mouth-angles-up": .22, "mouth/mouth-lowerlip-volume-incr": .12, "chin/chin-bones-incr": .20, "chin/chin-prominent-incr": .10}

# =========================================================================== los cinco principales
class CaraVale(RostroMujer):
    """atlética: ojos de gato, nariz respingada, barbilla en punta suave"""
    etnia, peso, musculo, alto_cabeza, ancho = mezcla(.84, .13, .03), .52, .42, .213, .972
    rasgos = {"eyes/#-eye-corner2-up": .30, "eyes/#-eye-scale-incr": .46, "nose/nose-scale-horiz-decr": .42, "nose/nose-point-up": .28, "nose/nose-curve-concave": .15, "chin/chin-triangle": .24, "mouth/mouth-upperlip-volume-incr": .26, "mouth/mouth-lowerlip-volume-incr": .20, "mouth/mouth-cupidsbow-incr": .20}
class CaraElena(RostroMujer):
    """cálida: ojos grandes, labios llenos, mejilla redondita"""
    etnia, peso = mezcla(.50, .28, .22), .56
    rasgos = {"head/head-oval": .36, "eyes/#-eye-scale-incr": .48, "eyes/#-eye-corner2-up": .12, "nose/nose-scale-horiz-decr": .36, "mouth/mouth-upperlip-volume-incr": .34, "mouth/mouth-lowerlip-volume-incr": .28, "mouth/mouth-upperlip-height-incr": .06, "chin/chin-width-decr": .26}
class CaraSofia(RostroMujer):
    """dulce: cara de corazón, ojos muy grandes, nariz y boca chiquitas"""
    etnia, peso, alto_cabeza = mezcla(.48, .47, .05), .61, .210
    rasgos = {"head/head-invertedtriangular": .14, "head/head-oval": .26, "eyes/#-eye-scale-incr": .54, "eyes/#-eye-height2-incr": .15, "nose/nose-scale-horiz-decr": .44, "nose/nose-scale-vert-decr": .32, "nose/nose-volume-decr": .36, "nose/nose-point-up": .24, "mouth/mouth-scale-horiz-decr": .15, "mouth/mouth-upperlip-volume-incr": .30, "mouth/mouth-lowerlip-volume-incr": .24, "chin/chin-triangle": .30, "chin/chin-width-decr": .32, "chin/chin-height-decr": .24, "cheek/#-cheek-volume-incr": .16}
class CaraJosh(RostroHombre):
    """joven: quijada definida pero fina, nariz recta, ojos grandes y mirada tranquila"""
    etnia, alto_cabeza, peso, musculo, suave, ancho = mezcla(.72, .22, .06), .220, .42, .56, .34, .946
    rasgos = {"head/head-oval": .48, "head/head-square": -.22, "chin/chin-bones-incr": .16, "chin/chin-prominent-incr": .12, "chin/chin-width-decr": .20, "chin/chin-height-decr": .25, "eyes/#-eye-scale-incr": .56, "eyes/#-eye-height2-incr": .14, "nose/nose-scale-horiz-decr": .40, "nose/nose-volume-decr": .34, "nose/nose-scale-vert-decr": .18, "mouth/mouth-scale-horiz-decr": .24, "mouth/mouth-angles-up": .28, "mouth/mouth-upperlip-volume-incr": .24, "mouth/mouth-lowerlip-volume-incr": .24, "neck/neck-scale-horiz-decr": .22}
class CaraMateo(RostroHombre):
    """grandote: quijada ancha, cuello grueso, nariz que ya se rompió una vez"""
    etnia, peso, musculo, alto_cabeza = mezcla(.45, .30, .25), .53, .80, .228
    rasgos = {"head/head-square": .32, "chin/chin-bones-incr": .38, "chin/chin-width-incr": .24, "chin/chin-prominent-incr": .20, "eyes/#-eye-scale-incr": .34, "eyes/#-eye-height2-incr": .10, "nose/nose-scale-horiz-decr": .32, "nose/nose-point-width-decr": .20, "nose/nose-hump-incr": .12, "asym/asym-nose-1-l": .15, "mouth/mouth-upperlip-volume-incr": .20, "mouth/mouth-lowerlip-volume-incr": .24, "neck/neck-scale-horiz-incr": .5}

# =========================================================================== los demás
class CaraIvan(RostroHombre):
    """flaco y desvelado"""
    etnia, peso, musculo, suave, ancho = mezcla(.78, .17, .05), .36, .42, .18, .960
    rasgos = {"head/head-oval": .26, "chin/chin-width-decr": .16, "chin/chin-bones-incr": .05, "eyes/#-eye-bag-decr": 0., "eyes/#-eye-bag-incr": .15, "eyes/#-eye-scale-incr": .20, "nose/nose-scale-vert-decr": 0.}
class CaraFernanda(RostroMujer):
    """la más chica del grupo (18): carita suave, ojos grandes y redondos, nariz de botón, boca chica con las comisuras hacia arriba"""
    etnia, peso, alto_cabeza, ancho = mezcla(.62, .34, .04), .46, .210, .965
    rasgos = {"head/head-age-decr": .38, "head/head-oval": .34, "head/head-round": .06, "eyes/#-eye-scale-incr": .72, "eyes/#-eye-height2-incr": .20, "eyes/#-eye-corner2-up": .08, "nose/nose-scale-horiz-decr": .46, "nose/nose-scale-vert-decr": .34, "nose/nose-volume-decr": .40, "nose/nose-point-up": .30, "nose/nose-curve-concave": .14,
              "mouth/mouth-scale-horiz-decr": .10, "mouth/mouth-angles-up": .70, "mouth/mouth-lowerlip-ext-up": .36, "mouth/mouth-upperlip-volume-incr": .28, "mouth/mouth-lowerlip-volume-incr": .12, "mouth/mouth-cupidsbow-incr": .18, "chin/chin-width-decr": .36, "chin/chin-triangle": .26, "chin/chin-height-decr": .24, "chin/chin-jaw-drop-decr": .28, "cheek/#-cheek-volume-incr": .08, "neck/neck-scale-horiz-decr": .85}
class CaraMauricio(RostroHombre):
    """hermano de Fernanda: la misma cara redondita, más larga y con ceja de preocupado"""
    etnia, peso, musculo, alto_cabeza, suave = mezcla(.52, .40, .08), .54, .46, .221, .34
    rasgos = {"head/head-round": .16, "head/head-oval": .14, "chin/chin-bones-incr": .08, "eyes/#-eye-scale-incr": .34, "nose/nose-scale-horiz-decr": .20, "nose/nose-scale-vert-decr": .24, "mouth/mouth-lowerlip-volume-incr": .20, "cheek/#-cheek-volume-incr": .08}
class CaraZet(RostroHombre):
    viejo, etnia, peso, musculo, alto_cabeza = .70, mezcla(.75, .15, .10), .56, .42, .222
    rasgos = {"nose/nose-volume-decr": 0., "nose/nose-volume-incr": .22, "nose/nose-scale-horiz-decr": .08, "ears/#-ear-scale-incr": .22, "eyes/#-eye-bag-decr": 0., "chin/chin-bones-incr": .10}
class CaraEstudiante(RostroHombre):
    etnia, peso, musculo, alto_cabeza, suave = mezcla(.45, .37, .18), .52, .48, .221, .15
    rasgos = {"head/head-oval": .15, "nose/nose-scale-horiz-decr": .14, "nose/nose-scale-vert-decr": .20, "mouth/mouth-upperlip-volume-incr": .18}
class CaraSaul(RostroHombre):
    """delgado, nariz con caballete"""
    etnia, peso, musculo, suave, ancho = mezcla(.58, .32, .10), .40, .42, .12, .97
    rasgos = {"head/head-rectangular": .22, "nose/nose-hump-incr": .22, "nose/nose-scale-vert-decr": 0., "chin/chin-width-decr": .10, "eyes/#-eye-scale-incr": .22}
class CaraCamila(RostroMujer):
    """óvalo largo, ojos rasgados"""
    etnia, peso, alto_cabeza = mezcla(.42, .33, .25), .53, .214
    rasgos = {"head/head-oval": .42, "eyes/#-eye-corner2-up": .26, "eyes/#-eye-scale-incr": .30, "nose/nose-scale-horiz-decr": .26, "nose/nose-scale-vert-decr": .10, "mouth/mouth-upperlip-volume-incr": .26, "mouth/mouth-lowerlip-volume-incr": .24}
class CaraOrtega(RostroHombre):
    viejo, etnia, peso, musculo = .55, mezcla(.50, .32, .18), .74, .45
    rasgos = {"head/head-round": .18, "nose/nose-volume-decr": 0., "nose/nose-volume-incr": .18, "nose/nose-scale-horiz-decr": .05, "neck/neck-double-incr": .35, "eyes/#-eye-bag-decr": 0., "eyes/#-eye-bag-incr": .10, "eyes/#-eye-scale-incr": .18}

# --------------------------------------------------------------------------- los que se infectan (cómo eran antes)
class CaraDiego(RostroHombre):
    etnia, peso, musculo, alto_cabeza, suave = mezcla(.50, .34, .16), .48, .48, .221, .22
    rasgos = {"head/head-oval": .20, "nose/nose-scale-horiz-decr": .22, "eyes/#-eye-scale-incr": .30, "mouth/mouth-scale-horiz-decr": .10}
class CaraDaniela(RostroMujer):
    etnia, peso, musculo = mezcla(.42, .33, .25), .52, .48
    rasgos = {"head/head-oval": .20, "head/head-square": .10, "nose/nose-scale-horiz-decr": .24, "eyes/#-eye-scale-incr": .32, "chin/chin-triangle": .05, "mouth/mouth-lowerlip-volume-incr": .22}
class CaraParedes(RostroMujer):
    """doctora, unos cuarenta"""
    viejo, etnia, peso = .22, mezcla(.70, .22, .08), .53
    rasgos = {"head/head-oval": .24, "head/head-rectangular": .14, "eyes/#-eye-scale-incr": .28, "nose/nose-point-up": 0., "nose/nose-scale-vert-decr": .05, "mouth/mouth-upperlip-volume-incr": .05, "mouth/mouth-lowerlip-volume-incr": .08}
class CaraRamiro(RostroHombre):
    viejo, etnia, peso, musculo, alto_cabeza = .30, mezcla(.46, .36, .18), .60, .70, .226
    rasgos = {"head/head-square": .30, "chin/chin-bones-incr": .32, "chin/chin-width-incr": .18, "nose/nose-scale-horiz-decr": .08, "nose/nose-volume-decr": .08}
class CaraEco(RostroMujer):
    etnia, peso, alto_cabeza = mezcla(.56, .37, .07), .46, .206
    rasgos = {"eyes/#-eye-scale-incr": .46, "mouth/mouth-scale-horiz-decr": .18, "nose/nose-scale-horiz-decr": .40, "chin/chin-triangle": .20}
class CaraCaminante(RostroHombre):
    etnia, peso, musculo, alto_cabeza = mezcla(.44, .32, .24), .68, .48, .226
    rasgos = {"head/head-round": .20, "nose/nose-scale-horiz-decr": .08, "nose/nose-volume-decr": .08, "mouth/mouth-lowerlip-volume-incr": .22}
class CaraGancho(RostroHombre):
    etnia, peso, musculo = mezcla(.72, .20, .08), .34, .42
    rasgos = {"head/head-rectangular": .24, "chin/chin-width-decr": .12, "nose/nose-scale-vert-decr": 0., "eyes/#-eye-scale-incr": .24}
class CaraGanchoInfectado(CaraGancho):
    """la boca se le abrió de más y se quedó en los huesos (aquí sí, es un monstruo)"""
    peso, alto_cabeza = .20, .234; rasgos = {"mouth/mouth-scale-horiz-incr": .60, "chin/chin-height-incr": .40, "mouth/mouth-upperlip-volume-decr": .30, "mouth/mouth-lowerlip-volume-decr": .30, "eyes/#-eye-scale-incr": .36}
class CaraCrisol(RostroHombre):
    viejo, etnia, peso, musculo, alto_cabeza = .22, mezcla(.44, .30, .26), .74, .55, .226
    rasgos = {"head/head-square": .24, "nose/nose-scale-horiz-decr": .06, "nose/nose-volume-decr": .05, "neck/neck-double-incr": .20}
class CaraAlfa(RostroHombre):
    etnia, peso, musculo, alto_cabeza, suave, ancho = mezcla(.72, .20, .08), .40, .42, .221, .12, .97
    rasgos = {"head/head-rectangular": .20, "chin/chin-bones-incr": .28, "nose/nose-scale-horiz-decr": .34, "mouth/mouth-scale-vert-decr": .15}
