"""Lo que ya estaba en la universidad (o se armó con lo que había): cámara, casilleros, máquina de botanas, extintor, barricada y trampa."""
import math
from mathutils import Matrix, Vector
import geometria as G, letreros as Le
from geometria import M, rrect
from taller import Objeto

rad = math.radians


class Camara(Objeto):
    nombre = 'camara_seguridad'; u = .32

    def modelar(s):
        s.imagen('serie', Le.ficha(260, 120, ['CAM 05-N  PASILLO 5', 'IP66   12 V  1.2 A'], fondo=(206, 206, 200, 255)))
        i, d = Le.lienzo(560, 120); Le.texto(d, (280, 36), 'CIRCUITO CERRADO', 'b', 48, (36, 38, 44, 255), ancho=540); Le.texto(d, (280, 90), 'EDIFICIO ACADÉMICO  05-N', 'm', 32, (60, 62, 68, 255), ancho=540); s.imagen('modelo', i)
        i, d = Le.lienzo(200, 180, (218, 158, 20, 255)); d.polygon([(100, 14), (186, 164), (14, 164)], fill=(18, 18, 18, 255)); d.polygon([(108, 50), (74, 108), (98, 108), (86, 152), (128, 92), (104, 92)], fill=(218, 158, 20, 255)); s.imagen('rayo', i)
        with s.nodo('cabeza', (.150, 0, 0)):
            for y in (-1, 1): s.calca('plastico_blanco', 'modelo', .092, .0198, (.060, y*.0385, -.0590), (0, 0, 0 if y < 0 else 180), '-y', fondo=.014)
            with s.en((0, 0, -.046), eje='x'):
                for z in (-.022, .098): s.pon(G.torno([(.0394, z-.0011), (.0402, z-.0006), (.0402, z+.0006), (.0394, z+.0011)], 32), 'plastico_gris')
                with s.molde('estria', [M((0, 0, 0), (0, 0, 15*k)) for k in range(24)]): s.caja('plastico_blanco', (.0022, .0032, .0180), (.0428, 0, .1535), b=.0007, dens=.7)
                s.pon(G.anillo(.0312, .0007, 30, 5), 'plastico_gris', (0, 0, .1602)); s.pon(G.anillo(.0125, .0006, 24, 5), 'cromo', (0, 0, .1600))
                with s.molde('tor_cara', [M((.0338*math.cos(rad(a)), .0338*math.sin(rad(a)), .1604)) for a in (15, 105, 195, 285)]): s.tornillo((0, 0, 0), 'z', .0017, 'acero', .0008)
                for z in (-.0535, -.0565, -.0595): s.pon(G.anillo(.0118, .0010, 16, 5), 'goma', (0, -.012, z))
            # carcasa a lo largo de X; el eje queda un poco abajo de la rótula
            Z = -.046
            with s.en((0, 0, Z), eje='x'):
                s.pon(G.torno([(0, -.052), (.030, -.052), (.0375, -.047), (.0395, -.040), (.0395, .020), (.0405, .021), (.0405, .027), (.0395, .028), (.0395, .138), (.0425, .141), (.0425, .166), (.0410, .1685)], 32), 'plastico_blanco')
                s.pon(G.torno([(.0410, .1685), (.0385, .1690), (.0370, .1650), (.0355, .1600), (.0200, .1600), (.0195, .1625), (.0175, .1630), (.0165, .1560), (0, .1560)], 32), 'plastico_negro')
                s.pon(G.torno([(.0163, .1565), (.0120, .1600), (.0060, .1622), (0, .1628)], 24), 'lente'); s.pon(G.anillo(.0182, .0009, 28, 6), 'acero', (0, 0, .1630))
                with s.parte('leds', (0, 0, .1600)):
                    with s.molde('led', [M((0, 0, 0), (0, 0, 30*k)) for k in range(12)]): s.pon(G.esfera(.0031, 8, 5, (1, 1, .6)), 'luz_roja', (.0275, 0, .1605))
                with s.molde('aro_led', [M((0, 0, 0), (0, 0, 30*k)) for k in range(12)]): s.pon(G.anillo(.0036, .0008, 10, 5), 'acero', (.0275, 0, .1602))
                s.pon(G.torno([(.012, -.050), (.012, -.060), (.009, -.063), (.009, -.072), (.0055, -.074)], 14), 'plastico_negro', (0, -.012, 0))
                for a in (45, 135, 225, 315): s.tornillo((.0330*math.cos(rad(a)), .0330*math.sin(rad(a)), -.0520), '-z', .0032, 'acero', .0015)
            # visera de lámina
            s.pon(G.torno([(.0465, -.030), (.0465, .196), (.0480, .197), (.0480, -.031), (.0465, -.030)][::-1], 16, 102, 258), 'pintura_blanca', (0, 0, Z+.004), (0, 90, 0), ang=25)
            for y in (-1, 1): s.caja('pintura_blanca', (.227, .0022, .012), (.0835, y*.0466, Z+.0085), b=.0008); [s.tornillo((x, y*.0478, Z+.009), 'y' if y > 0 else '-y', .0034, 'acero', .0018) for x in (-.010, .100)]

            s.pon(G.prisma(rrect(.050, .030, .006, 3), .012, .003), 'plastico_blanco', (.030, 0, -.0035)); s.pon(G.torno([(.012, -.004), (.0125, .004), (.010, .008), (0, .008)], 16), 'aluminio', (.004, 0, 0))
            for y in (-1, 1): s.caja('aluminio', (.026, .005, .030), (.004, y*.0135, .004), b=.0018); s.tornillo((.004, y*.016, .008), 'y' if y > 0 else '-y', .0058, 'acero', .004)
        with s.nodo('soporte'):
            s.pon(G.marco(rrect(.192, .132, .015, 4), .003, .005), 'goma', (-.0030, 0, 0), (0, 90, 0)); s.pon(G.prisma(rrect(.160, .100, .010, 4), .002, .0007), 'pintura_blanca', (.0055, 0, 0), (0, 90, 0))
            with s.en((.143, 0, .0205)): s.cil('acero', .0042, .014, lados=10); s.pon(G.torno([(0, .020), (.0085, .019), (.0100, .016), (.0100, .009), (.0085, .006), (0, .006)][::-1], 18), 'plastico_negro'); [s.caja('plastico_negro', (.030, .0055, .0085), (0, 0, .0125), (0, 0, g), b=.0020) for g in (0, 60, 120)]
            for z, y in ((-.075, .0125), (-.118, -.003)): s.pon(G.marco(rrect(.0125, .0125, .005, 3), .0012, .0040), 'plastico_negro', ({-.075: .046, -.118: .0255}[z], y-.001, z), (0, 18, 0), dens=.7)
            s.calca('papel', 'rayo', .0200, .0180, (.0302, -.042, -.186), (90, 0, 90), dens=1.8); s.pon(G.prisma([(-.030, -.0030), (.030, -.0030), (.030, .0030), (-.030, .0030)], .003, .0008), 'plastico_gris', (.0300, -.020, -.236), (90, 0, 90))
            for y in (-1, 1): s.cil('plastico_negro', .0105, .006, (.010, -.020+y*.0390, -.208), 'y', .0015, 14); s.cil('hueco', .0050, .0072, (.010, -.020+y*.0390, -.208), 'y', 0, 10)
            s.pon(G.torno([(.0088, -.016), (.0118, -.015), (.0118, -.002), (.0106, 0), (.0118, .002), (.0118, .015), (.0088, .016)], 14), 'acero', (.010, -.020, -.470)); s.tornillo((.0222, -.020, -.461), 'x', .0026, 'cromo', .0025); s.tornillo((.0222, -.020, -.479), 'x', .0026, 'cromo', .0025)
            s.pon(G.prisma(rrect(.190, .130, .014, 4), .010, .0030), 'pintura_blanca', (.000, 0, 0), (0, 90, 0)); [s.tornillo((.005, y, z), 'x', .0060, 'acero_usado', .0035) for y in (-.050, .050) for z in (-.080, .080)]
            s.pon(G.torno([(.031, .003), (.030, .009), (.021, .013), (.0145, .024), (.0135, .032)], 22), 'pintura_blanca', eje='x'); s.tubo('pintura_blanca', [(.028, 0, 0), (.085, 0, 0), (.112, 0, .003), (.128, 0, .004)], .0125, 14, 2); s.pon(G.torno([(.0155, -.006), (.0170, -.004), (.0170, .004), (.0155, .006)], 18), 'aluminio', (.092, 0, .0005), eje='x'); s.tornillo((.092, -.0170, 0), '-y', .0050, 'acero', .006)
            s.pon(G.esfera(.0165, 18, 12), 'aluminio', (.143, 0, .004))
            # cable de la cámara a la pared, tubo y caja de registro
            with s.parte('cable_cabeza', (.014, -.020, -.165)): s.tubo('cable', [(.086, .012, -.046), (.062, .016, -.052), (.040, .010, -.085), (.022, -.006, -.130), (.014, -.020, -.165)], .0048, 8, 4)
            s.pon(G.prisma(rrect(.086, .074, .008, 3), .030, .003), 'plastico_gris', (.0100, -.020, -.208), (0, 90, 0)); s.pon(G.prisma(rrect(.090, .078, .010, 3), .006, .002), 'plastico_gris', (.0270, -.020, -.208), (0, 90, 0)); [s.tornillo((.030, -.020+y, -.208+z), 'x', .0034, 'acero', .0018) for y in (-.030, .030) for z in (-.036, .036)]
            s.calca('plastico_gris', 'serie', .050, .023, (.0306, -.020, -.208), (90, 0, 90), dens=1.6)
            for z in (-.258, -.420): s.cil('acero', .0120, .018, (.010, -.020, z), b=.002, lados=12)
            s.cil('aluminio', .0088, .346, (.010, -.020, -.427), lados=12)
            for z in (-.330, -.530): s.pon(G.prisma([(-.024, 0), (.024, 0), (.024, .002), (.0115, .002), (.0085, .0195), (-.0085, .0195), (-.0115, .002), (-.024, .002)], .012, .0006), 'acero', (0, -.020, z), (180, 0, 90)); [s.tornillo((.003, -.020+y, z), 'x', .0034, 'acero_usado', .002) for y in (-.0185, .0185)]
            s.pon(G.torno([(.0088, .0), (.0110, .001), (.0110, .012), (.0088, .013)], 12), 'acero', (.010, -.020, -.600))


class Lockers(Objeto):
    nombre = 'lockers'; u = 1.0

    def modelar(s):
        for n in (101, 102, 103): i, d = Le.lienzo(120, 56, (196, 192, 178, 255)); d.rectangle((2, 2, 117, 53), outline=(30, 30, 30, 255), width=3); Le.texto(d, (60, 29), str(n), 'b', 42, (24, 24, 26, 255)); s.imagen(str(n), i)
        ma = Le.lienzo(348, 1760, (62, 5, 4, 0))[0]; ma.alpha_composite(Le.mancha(190, 430, 11), (90, 470)); s.imagen('mano', ma); i, d = Le.lienzo(190, 150, (238, 214, 92, 255)); Le.texto(d, (95, 40), 'CURSO', 'b', 38, (30, 30, 30, 255)); Le.texto(d, (95, 80), 'SABATINO', 'b', 34, (30, 30, 30, 255)); Le.texto(d, (95, 118), 'salón 503', 'n', 26, (30, 30, 30, 255)); s.imagen('aviso', i)
        i, d = Le.lienzo(160, 160); d.ellipse((4, 4, 156, 156), fill=(24, 26, 32, 255)); Le.texto(d, (80, 66), 'ROCK', 'b', 40, (220, 40, 36, 255)); Le.texto(d, (80, 106), 'en vivo', 'n', 24, (230, 230, 226, 255)); s.imagen('pega', i)
        i, d = Le.lienzo(520, 700); c = (176, 182, 190, 255); Le.texto(d, (170, 110), 'M + S', 'mano', 92, c); d.line((60, 170, 300, 158), fill=c, width=11); d.line((330, 330, 380, 260, 430, 330, 330, 330), fill=c, width=9); [d.line((90+k*26, 480, 84+k*26, 560), fill=c, width=11) for k in range(4)]; d.line((72, 545, 190, 492), fill=c, width=11); d.line((280, 640, 500, 590), fill=c, width=8); d.line((260, 655, 470, 622), fill=c, width=6); s.imagen('rayon', i)
        i, d = Le.lienzo(300, 400, (236, 234, 226, 255)); Le.texto(d, (150, 50), 'CLASES DE', 'b', 40, (24, 24, 30, 255)); Le.texto(d, (150, 104), 'GUITARRA', 'b', 50, (160, 26, 22, 255), ancho=270); d.ellipse((96, 190, 170, 270), fill=(120, 66, 26, 255)); d.ellipse((112, 150, 160, 206), fill=(120, 66, 26, 255)); d.line((140, 206, 216, 128), fill=(60, 34, 16, 255), width=12); d.ellipse((124, 200, 146, 222), fill=(20, 12, 8, 255)); Le.texto(d, (150, 296), 'sábados, salón 207', 'n', 24, (40, 40, 46, 255)); [d.line((k*50, 330, k*50, 400), fill=(90, 90, 94, 255), width=2) for k in range(1, 6)]; [Le.texto(d, (25+k*50, 365), 'info', 'n', 18, (40, 40, 46, 255)) for k in range(6)]; s.imagen('volante', i)
        P, F, W, Z0, H = 'pintura_locker', .218, .360, .100, 1.780
        with s.nodo('cuerpo'):
            s.dens = .62
            s.caja('pintura_gris', (.420, 1.120, .090), (-.002, 0, .045), b=.004); s.caja('pintura_locker', (.446, 1.160, .024), (.001, 0, Z0+H+.030), b=.005); s.caja('pintura_gris', (.440, 1.150, .012), (0, 0, Z0-.004), b=.003)
            for y in (-1, 1): s.caja('pintura_locker', (.436, .012, H+.020), (0, y*.569, Z0+H/2+.006), b=.003)
            s.caja('pintura_locker', (.010, 1.140, H+.020), (-.213, 0, Z0+H/2+.006), b=.002)
            for y in (-.180, .180): s.caja('pintura_locker', (.420, .008, H+.010), (-.004, y, Z0+H/2), b=0)
            for y in (-.561, -.181, .181, .561): s.caja(P, (.016, .020 if abs(y) < .5 else .022, H+.014), (.212, y, Z0+H/2), b=.003)
            for z in (Z0+.010, Z0+H-.004): s.caja(P, (.016, 1.120, .024), (.212, 0, z), b=.003)
            for y in (-1, 1):
                for x in (-.110, .090): s.caja('pintura_locker', (.034, .006, H-.200), (x, y*.5755, Z0+H/2), b=.0025)
                s.remaches('rem_l'+('a' if y > 0 else 'b'), [((x, y*.5750, z), 'y' if y > 0 else '-y') for x in (-.195, .195) for z in (.150, .500, .850, 1.200, 1.550, 1.840)], .0065, 'acero_usado')
            s.tornillos('tor_z', [((.2085, y, .045), 'x') for y in (-.500, -.180, .180, .500)], .0075, 'acero_usado', .0030)
            for x in (-.170, .180):
                for y in (-.500, .500): s.cil('plastico_negro', .024, .010, (x, y, .003), b=.002, lados=14)
            s.tornillos('tor_t', [((.2240, y, Z0+H+.030), 'x') for y in (-.540, -.180, .180, .540)], .0060, 'acero_usado', .0025)
            [s.pon(G.placa(.042, .017), 'cinta_canela', (.2308, y, z), (90, g, 90)) for y, z, g in ((.334, 1.375, 40), (.440, 1.379, -38))]
            # adentro del 102: repisa, gancho, mochila, chamarra, libros, termo
            s.caja('pintura_gris', (.400, .350, .008), (-.008, 0, 1.560), b=.002); s.caja('pintura_gris', (.400, .350, .008), (-.008, 0, Z0+.012), b=0)
            s.tubo('acero', [(-.20, 0, 1.500), (-.10, 0, 1.505), (-.085, 0, 1.480), (-.10, 0, 1.462), (-.115, 0, 1.470)], .004, 6, 2)
            for k, (m, e, w, g) in enumerate((('pasta_verde', .040, .200, 3), ('pasta_roja', .028, .215, -6), ('papel', .034, .190, 8), ('plastico_azul', .022, .205, 0))): z = 1.564+sum((.040, .028, .034, .022)[:k])+e/2; s.caja(m, (.150, w, e), (.040, -.045, z), (0, 0, g), b=.002); s.caja('papel', (.146, w-.004, e-.007), (.0455, -.045, z), (0, 0, g), b=0) if m != 'papel' else None
            s.pon(G.torno([(0, 0), (.032, 0), (.034, .004), (.034, .150), (.028, .165), (.020, .170), (.020, .178), (.024, .180), (.024, .200), (.020, .204), (0, .204)], 18), 'plastico_naranja', (.080, .110, 1.564))
            def cha(z, w, d, k): return [(-.085+d*math.sin(a)*(1+.10*math.sin(5*a+k)), w*math.cos(a)*(1+.05*math.sin(4*a+k*2)), z+.006*math.sin(3*a+k)) for a in [2*math.pi*j/18 for j in range(18)]]
            with s.parte('chamarra', (-.100, 0, 1.500)): s.pon(G.loft([cha(.780, .130, .070, 0), cha(.880, .138, .075, .5), cha(1.080, .132, .070, 1.2), cha(1.260, .140, .066, 1.9), cha(1.380, .128, .058, 2.5), cha(1.450, .060, .046, 3), cha(1.480, .030, .030, 3.3)]), 'mezclilla', ang=70); [s.tubo('mezclilla', [(-.075, y*.120, 1.395), (-.050, y*.142, 1.250), (-.045, y*.138, 1.050), (-.050, y*.130, .900)], [.042, .040, .036, .034], 10, 3, ang=70) for y in (-1, 1)]
            def mo(z, w, d, o=0): return [(o+d*math.copysign(abs(math.cos(a))**.7, math.cos(a)), w*math.copysign(abs(math.sin(a))**.7, math.sin(a)), z) for a in [2*math.pi*j/18 for j in range(18)]]
            with s.parte('mochila', (.090, .006, .116)), s.en((.020, .006, .116), (0, -7, 6)):
                s.pon(G.loft([mo(0, .125, .075), mo(.020, .140, .092), mo(.180, .145, .098), mo(.330, .138, .088, -.004), mo(.410, .110, .062, -.012), mo(.440, .060, .030, -.018)]), 'tela_roja', ang=70); s.pon(G.loft([mo(.050, .095, .030, .092), mo(.070, .105, .038, .094), mo(.200, .102, .036, .092), mo(.235, .085, .020, .086)]), 'tela_negra', ang=70)
                s.tubo('tela_negra', [(-.030, -.030, .430), (-.028, -.020, .475), (-.028, .020, .475), (-.030, .030, .430)], .007, 6, 2); s.tubo('acero', [(.128, -.080, .236), (.130, .080, .236)], .0022, 5); s.tubo('tela_negra', [(-.080, .060, .390), (-.110, .085, .250), (-.095, .090, .060)], .013, 6, 3)
            s.calca('papel', 'aviso', .120, .095, (.2300, .386, 1.330), (90, 4, 90), dens=1.9)
        s.dens = 1
        def puerta(num, abolla):
            """puerta con la bisagra en y=0; se extiende hacia +Y. Lámina con abolladuras de verdad"""
            f = lambda x, y: sum(-h*math.exp(-(((x-a)/w1)**2+((y-b)/w2)**2)) for a, b, w1, w2, h in abolla)
            w, h = W-.012, H-.020
            s.pon(G.hoja(w, h, 12, 30, .0030, f), P+('|mano' if num == '101' else ''), (.0135, W/2, H/2), (90, 0, 90), ang=60, dens=1.25)
            for y in (.012, W-.012): s.caja(P, (.018, .012, h), (.0030, y, H/2), b=.002)
            for z in (.016, H-.016): s.caja(P, (.018, w, .012), (.0030, W/2, z), b=.002)
            for z0 in (.120, 1.500):
                for k in range(6): z = z0+.028*k; s.caja('hueco', (.0020, .190, .0085), (.0150+f(0, z-H/2)*.9, W/2, z), b=0, dens=.4); s.pon(G.prisma([(0, 0), (.0105, -.0125), (.0088, -.0135), (0, -.0030)], .200, 0), P, (.0148+f(0, z-H/2)*.9, W/2, z+.0085), (90, 0, 0))
            y = W-.062; s.pon(G.prisma(rrect(.150, .052, .010, 3), .0030, .0010), 'acero', (.0155, y, .905), (0, 90, 0)); s.caja('hueco', (.0015, .034, .100), (.0172, y, .912), b=0); s.caja('acero', (.016, .012, .062), (.0220, y, .905), b=.0025); s.caja('acero', (.012, .030, .012), (.0240, y, .868), b=.0025)
            s.pon(G.prisma(rrect(.042, .080, .004, 2), .0020, .0006), 'aluminio', (.0156, W/2, 1.405), (0, 90, 0)); s.calca('papel', num, .066, .031, (.0169, W/2, 1.405), (90, 0, 90), dens=2.6)
            for z in (.200, .890, 1.580):
                s.cil('acero', .0060, .070, (.0125, .000, z), b=.001, lados=10)
                for q in (-.012, .012): s.pon(G.torno([(.0061, -.0008), (.0066, 0), (.0061, .0008)], 10), 'hueco', (.0125, 0, z+q), dens=.5)
                s.caja('acero', (.0016, .024, .058), (.0148, .014, z), b=.0006); [s.tornillo((.0156, .018, z+q), 'x', .0030, 'acero_usado', .0012) for q in (-.018, .018)]
            s.tornillos('tor_j'+num, [((.0168, W-.062, z), 'x') for z in (.838, .972)], .0032, 'cromo', .0012); s.remaches('rem_n'+num, [((.0164, W/2+q, 1.405), 'x') for q in (-.036, .036)], .0022, 'acero')
            for z in (.110, 1.490): s.caja(P, (.0030, .215, .0050), (.0155, W/2, z-.010), b=.0010); s.caja(P, (.0030, .215, .0050), (.0155, W/2, z+.170), b=.0010)
            if num == '103': s.calca(P, 'rayon', .230, .310, (.0140, .150, 1.000), (90, 0, 90), fondo=.03)
            if num == '101': s.calca('papel', 'volante', .118, .157, (.0175, .150, .560), (90, -3, 90), dens=1.7); s.pon(G.placa(.038, .016), 'cinta_gris', (.0180, .150, .637), (90, 6, 90))
            if num == '102': s.calca('papel', 'pega', .062, .062, (.0168, .098, 1.250), (90, 14, 90), dens=1.6)
        def candado(): s.pon(G.prisma(rrect(.036, .040, .007, 3), .017, .003), 'laton', (.0330, W-.062, .826), (0, 90, 0)); s.tubo('cromo', [(.0330, W-.074, .842), (.0330, W-.074, .862), (.0330, W-.069, .870), (.0330, W-.055, .870), (.0330, W-.050, .862), (.0330, W-.050, .842)], .0032, 7, 1); s.cil('hueco', .0035, .001, (.0418, W-.062, .822), 'x', lados=8)
        with s.nodo('puerta_101', (.2125, -.540, Z0)):
            with s.en(rot=(0, 0, -7)):
                puerta('101', [(.030, .240, .110, .17, .016), (-.060, -.350, .075, .11, .012), (.10, .62, .07, .12, .010)])
        with s.nodo('puertas_fijas'):
            with s.en((.2125, .180, Z0)):
                puerta('103', [(-.020, -.180, .13, .20, .011), (.07, .40, .06, .08, .007)])
                with s.parte('candado', (.0330, W-.062, .868)): candado()
                s.calca(P, 'pega', .070, .070, (.0162, .110, .640), (90, -12, 90), dens=1.5)
        with s.nodo('puerta_102', (.225, -.180, .100)):
            with s.en((-.0125, 0, 0)):
                puerta('102', [(.050, -.200, .10, .15, .010), (-.05, .28, .08, .10, .006)]); s.caja('cromo', (.0030, .110, .160), (-.0010, W/2, 1.420), b=.0008); s.calca('papel', 'aviso', .105, .083, (-.0012, .150, 1.180), (90, 6, -90), dens=1.0); s.calca('papel', 'pega', .075, .075, (-.0014, .235, 1.060), (90, -8, -90), dens=1.0)


class Expendedora(Objeto):
    nombre = 'expendedora'; u = 1.0

    def modelar(s):
        B = {'Zambú': ((196, 30, 24), (120, 14, 14), 'papas con chile'), 'Crujos': ((240, 150, 16), (196, 86, 10), 'maíz con queso'), 'Totopín': ((26, 110, 60), (14, 66, 36), 'limón y sal'), 'Nubes': ((70, 40, 130), (40, 20, 86), 'palomitas'), 'Galé': ((24, 84, 160), (14, 44, 100), 'galletas'), 'Churrín': ((232, 196, 40), (190, 40, 30), 'churritos')}
        for k, (n, (a, b, t)) in enumerate(B.items()): s.imagen(f'b{k}', Le.bolsa(n, a, b, t, k))
        for k, (n, a, b) in enumerate((('CUMBRE', (170, 20, 24), (240, 236, 224)), ('LIMA 7', (22, 120, 60), (228, 210, 60)), ('BRISA', (20, 70, 150), (150, 200, 230)))): s.imagen(f'l{k}', Le.lata(n, a, b))
        i, d = Le.lienzo(512, 112, (150, 12, 14, 255)); d.rectangle((0, 92, 512, 112), fill=(236, 170, 30, 255)); Le.texto(d, (256, 46), 'BOTANAS', 'b', 78, (255, 246, 222, 255), ancho=440); s.imagen('titulo', i)
        i, d = Le.lienzo(256, 80, (2, 16, 8, 255)); Le.texto(d, (12, 26), 'ELIJA PRODUCTO', 'm', 24, (90, 255, 140, 255), 'lm'); Le.texto(d, (12, 58), 'CREDITO $0.00', 'm', 24, (90, 255, 140, 255), 'lm'); s.imagen('display', i); i, d = Le.lienzo(256, 80, (2, 16, 8, 255)); Le.texto(d, (128, 26), 'C3   $20.00', 'm', 26, (90, 255, 140, 255)); Le.texto(d, (128, 58), 'GRACIAS', 'm', 26, (90, 255, 140, 255)); s.imagen('gracias', i)
        i, d = Le.lienzo(600, 28, (232, 230, 222, 255))
        for k in range(5): d.rectangle((k*120+3, 2, k*120+116, 25), outline=(150, 20, 20, 255), width=2); Le.texto(d, (k*120+34, 14), 'ABCDE'[k]+str(k+1), 'b', 20, (150, 20, 20, 255)); Le.texto(d, (k*120+84, 14), ('$18', '$16', '$20', '$15', '$22')[k], 'b', 20, (24, 24, 24, 255))
        s.imagen('precios', i)
        i, d = Le.lienzo(480, 900); d.rectangle((0, 250, 480, 560), fill=(236, 170, 30, 255)); d.rectangle((0, 572, 480, 604), fill=(244, 238, 220, 255)); d.rectangle((0, 616, 480, 628), fill=(236, 170, 30, 255)); Le.texto(d, (240, 350), '¿HAMBRE?', 'b', 92, (150, 12, 14, 255), ancho=430); Le.texto(d, (240, 452), 'botanas las 24 horas', 'b', 40, (60, 14, 14, 255), ancho=420); Le.texto(d, (240, 514), 'Máquina 07 · Edificio académico', 'n', 24, (60, 14, 14, 255), ancho=420); s.imagen('costado', i)
        i, d = Le.lienzo(230, 150, (236, 232, 214, 255)); [Le.texto(d, (115, y), t, 'n', 32, (24, 30, 90, 255), ancho=210) for y, t in ((36, 'NO DA'), (76, 'CAMBIO'), (116, 'gracias'))]; s.imagen('nota', i); s.imagen('grieta', Le.estrella(256, 8))
        i, d = Le.lienzo(260, 60); Le.texto(d, (130, 30), 'EMPUJE', 'b', 46, (226, 226, 220, 255)); s.imagen('empuje', i); s.imagen('sucio', Le.mancha(200, 300, 21))
        i, d = Le.lienzo(330, 400)
        for k, t in enumerate('123456789*0#'): x, y = 55+110*(k % 3), 50+100*(k//3); Le.texto(d, (x, y-8), t, 'b', 54, (30, 32, 36, 255)); Le.texto(d, (x, y+30), ('', 'ABC', 'DEF', 'GHI', 'JKL', 'MNO', 'PQR', 'STU', 'VWX', '', 'YZ', '')[k], 'n', 18, (60, 62, 66, 255))
        s.imagen('teclas', i); i, d = Le.lienzo(300, 130, (238, 236, 228, 255)); d.rectangle((0, 0, 300, 40), fill=(24, 70, 140, 255)); Le.texto(d, (150, 21), 'SOLO MONEDAS', 'b', 30, (250, 250, 246, 255)); [d.ellipse((28+88*k, 54, 94+88*k, 120), fill=(196, 170, 90, 255) if k else (190, 192, 196, 255), outline=(110, 92, 40, 255), width=4) for k in range(3)]; [Le.texto(d, (61+88*k, 88), t, 'b', 26, (60, 48, 20, 255)) for k, t in enumerate(('$1', '$5', '$10'))]; s.imagen('monedas', i)
        s.imagen('datos', Le.ficha(420, 220, ['MOD. BT-40   SERIE 07-1183', '127 V  60 Hz   450 W', 'NO GOLPEAR NI INCLINAR'], fondo=(198, 198, 196, 255), titulo='SERVICIO', tcolor=(40, 42, 46, 255)))
        Q = 'pintura_roja'; X = .400; yc, W, z0, z1 = -.080, .580, .560, 1.660
        with s.nodo('cuerpo'):
            for y in (-1, 1): s.caja(Q, (.780, .020, 1.830), (-.010, y*.440, .975), b=.008, az=.5)
            s.caja(Q, (.780, .880, .030), (-.010, 0, 1.875), b=.008); s.caja('fierro', (.700, .840, .040), (-.020, 0, .055), b=.004); s.caja('plastico_negro', (.020, .860, 1.800), (-.392, 0, .975), b=.002); [s.cil('goma', .026, .040, (x, y, .020), b=.005, lados=14) for x in (-.34, .32) for y in (-.37, .37)]
            # frente: marco alrededor de la vitrina
            ya, yb = yc-W/2, yc+W/2
            s.caja(Q, (.040, .900, .500), (X, 0, .310), b=.010, seg=2, az=.5); s.caja(Q, (.040, .900, .225), (X, 0, 1.7775), b=.010, seg=2); s.caja(Q, (.040, ya+.450, z1-z0+.02), (X, (ya-.450)/2, (z0+z1)/2), b=.008); s.caja(Q, (.040, .450-yb, z1-z0+.02), (X, (yb+.450)/2, (z0+z1)/2), b=.008)
            s.pon(G.marco(rrect(z1-z0+.010, W+.010, .020, 4), .018, .022), 'aluminio', (X+.018, yc, (z0+z1)/2), (0, 90, 0)); s.caja('vidrio', (.006, W, z1-z0), (X+.012, yc, (z0+z1)/2), b=0)
            s.caja('plastico_negro', (.002, .700, .153), (X+.0200, -.040, 1.778), b=0)
            with s.parte('luz_titulo', (X+.0215, -.040, 1.778)): s.pon(G.placa(.700, .153), 'pantalla|titulo', (X+.0215, -.040, 1.778), (90, 0, 90)); s.pon(G.marco(rrect(.166, .713, .010, 3), .012, .008), 'plastico_negro', (X+.022, -.040, 1.778), (0, 90, 0))
            # adentro
            s.caja('blanco_sucio', (.010, W+.06, z1-z0+.06), (-.120, yc, (z0+z1)/2), b=0); [s.caja('blanco_sucio', (.500, .010, z1-z0+.06), (.130, y, (z0+z1)/2), b=0) for y in (ya-.012, yb+.012)]; s.caja('plastico_negro', (.500, W+.02, .010), (.130, yc, z0-.012), b=0); s.caja('blanco_sucio', (.500, W+.02, .010), (.130, yc, z1+.012), b=0); s.caja('plastico_gris', (.034, W-.05, .006), (.350, yc, z1+.004), b=.001)
            with s.parte('luz_tubo', (.350, yc, z1-.006)): s.caja('luz_blanca', (.030, W-.06, .016), (.350, yc, z1-.006), b=.003)
            filas = [z0+.012+.212*k for k in range(5)]; cols = [ya+.058+.116*k for k in range(5)]
            with s.molde('charola', [M((0, yc, z)) for z in filas]):
                s.caja('acero', (.440, W-.006, .006), (.140, 0, 0), b=0); s.caja('plastico_gris', (.012, W-.006, .030), (.366, 0, .004), b=.002); s.calca('blanco_sucio', 'precios', W-.010, .026, (.3726, 0, .004), (90, 0, 90), dens=2.4); [s.caja('acero', (.420, .003, .028), (.140, y, .016), b=0) for y in [-.174+.116*k for k in range(4)]]
            with s.molde('resorte', [M((0, y, z)) for z in filas[1:] for y in cols if (z, y) != (filas[3], cols[2])]): s.pon(G.muelle(.040, .250, 4.5, .0026, 3, 8), 'cromo', (.100, 0, .048), eje='x', dens=.5)
            s.nodos['resorte_c3'] = Vector((.100, cols[2], filas[3]+.048)); s.copia('resorte', 'resorte_c3', M((0, cols[2], filas[3])))
            r = s.r; pon = {k: [] for k in range(6)}; lat = {k: [] for k in range(3)}
            for f, z in enumerate(filas[1:]):
                for c, y in enumerate(cols):
                    t = (f*2+c+(f*c) % 3) % 6
                    if (f, c) in ((1, 3), (3, 1), (2, 4), (2, 2)): continue      # la 2, 2 es la que se vende: va en sus propios nodos
                    for x in ((.335, .215) if (f+c) % 2 == 0 else (.335,)): pon[t].append(M((x+r.uniform(-.006, .006), y+r.uniform(-.004, .004), z+.078), (0, r.uniform(-8, 2), r.uniform(-5, 5))))
            for c, y in enumerate(cols):
                for j, x in enumerate((.330, .255)):
                    if (c, j) != (3, 0): lat[c % 3].append(M((x, y, filas[0]+.004), (0, 0, r.uniform(0, 300))))
            def bolsa(u, v):
                x = (u-.5)*.098*(1-.05*math.sin(math.pi*v)); return (x, (v-.5)*.145)
            for k, cs in pon.items():
                if not cs: continue
                pr = lambda x, y: .021*max(0, math.cos(math.pi*x/.104))**.6*max(0, math.cos(math.pi*y/.139) if abs(y) < .0695 else 0)**.55+.0010*math.sin(x*230+k)*math.cos(y*90)
                with s.molde(f'bolsa{k}', cs):
                    s.pon(G.placa(.098, .145, 6, 8, pr), f'plastico_blanco|b{k}', (0, 0, 0), (90, 0, 90), dens=1.75, ang=80); s.pon(G.placa(.098, .145, 4, 5, pr), 'aluminio', (0, 0, 0), (90, 0, -90), dens=.4, ang=80)
            for k, x in enumerate((.335, .215, .095)): n = f'producto_{k+1}'; s.nodos[n] = Vector((x, cols[2], filas[3]+.078)); s.copia('bolsa1', n, M(tuple(s.nodos[n]), (0, -4, 0)))
            for k, cs in lat.items():
                with s.molde(f'lata{k}', cs): s.pon(G.torno([(.0315, .008), (.0330, .012), (.0330, .108), (.0315, .112)], 16), f'aluminio|l{k}', dens=1.1); s.pon(G.torno([(.0315, .112), (.0265, .120), (.0270, .122), (.0245, .1215), (.0240, .119), (0, .119)], 16), 'aluminio', dens=.6)
            s.pon(G.placa(.150, .150), 'calcomania|grieta', (X+.0155, ya+.115, 1.500), (90, 20, 90))
            # tablero de cobro
            yk = (yb+.450)/2+.002; s.pon(G.prisma(rrect(.720, .176, .012, 3), .014, .004), 'plastico_negro', (X+.022, yk, 1.180), (0, 90, 0)); s.pon(G.placa(.130, .041), 'pantalla|display', (X+.0296, yk, 1.490), (90, 0, 90))
            tec = lambda f, c: M((X+.029, yk-.040+.040*c, 1.420-.036*f))
            with s.molde('tecla', [tec(f, c) for f in range(4) for c in range(3) if (f, c) not in ((0, 2), (1, 1))]): s.pon(G.prisma(rrect(.026, .030, .005, 2), .010, .0025), 'aluminio', rot=(0, 90, 0), dens=.8)
            for n, q in (('tecla_a', (0, 2)), ('tecla_b', (1, 1))): s.nodos[n] = tec(*q).translation; s.copia('tecla', n, tec(*q))
            with s.parte('aviso', (X+.0296, yk, 1.490)): s.pon(G.placa(.130, .041), 'pantalla|gracias', (X+.0304, yk, 1.490), (90, 0, 90))
            s.pon(G.prisma(rrect(.090, .110, .008, 3), .010, .003), 'acero', (X+.031, yk, 1.210), (0, 90, 0)); s.caja('hueco', (.004, .078, .009), (X+.0350, yk, 1.222), b=0); s.caja('luz_verde', (.004, .060, .004), (X+.0355, yk, 1.240), b=0)
            s.pon(G.prisma(rrect(.060, .048, .006, 3), .010, .003), 'cromo', (X+.031, yk-.026, 1.110), (0, 90, 0)); s.caja('hueco', (.004, .004, .034), (X+.0350, yk-.026, 1.112), b=0); s.cil('cromo', .017, .012, (X+.034, yk+.040, 1.110), 'x', .003, 16); s.pon(G.marco(rrect(.076, .100, .010, 3), .010, .014), 'acero', (X+.031, yk, .940), (0, 90, 0)); s.caja('hueco', (.004, .092, .068), (X+.0296, yk, .940), b=0)
            s.calca('papel', 'nota', .098, .064, (X+.0300, yk, 1.030), (90, 5, 90), dens=1.3)
            s.pon(G.placa(.120, .1455), 'calcomania|teclas', (X+.0346, yk, 1.366), (90, 0, 90)); s.calca('papel', 'monedas', .092, .040, (X+.0298, yk, .868), (90, 0, 90), dens=1.8)
            s.tornillos('tor_tab', [((X+.0290, yk+y, z), 'x') for y in (-.078, .078) for z in (.832, 1.180, 1.528)], .0045, 'acero', .0020); s.tornillos('tor_tit', [((X+.0262, y, z), 'x') for y in (-.390, -.040, .310) for z in (1.698, 1.858)], .0040, 'acero', .0018)
            s.remaches('rem_c', [((x, y*.4500, z), 'y' if y > 0 else '-y') for y in (-1, 1) for x in (-.375, .345) for z in (.120, .400, .680, .960, 1.240, 1.520, 1.800)], .0070, 'acero_usado'); s.tornillos('tor_f', [((X+.0200, y, z), 'x') for y in (-.425, .425) for z in (.095, .500, 1.860)], .0060, 'acero', .0030)
            for z in (.260, 1.000, 1.700): s.cil('acero', .0085, .120, (X-.006, -.4545, z), b=.0015, lados=12); [s.pon(G.torno([(.0086, -.0010), (.0092, 0), (.0086, .0010)], 12), 'hueco', (X-.006, -.4545, z+q), dens=.5) for q in (-.022, .022)]
            s.pon(G.torno([(.024, 0), (.024, .003), (.021, .005), (.0150, .005)][::-1], 20), 'acero', (X+.0195, .330, .450), eje='x'); s.caja('hueco', (.0010, .0030, .0120), (X+.0295, .330, .450), b=0)
            s.calca('papel', 'datos', .150, .0786, (X+.0206, .300, .240), (90, 0, 90), dens=1.7)
            for y in (-1, 1):       # rejillas del motor en los costados
                with s.molde('per'+('a' if y > 0 else 'b'), [M((-.250+.050*k, y*.4500, .240)) for k in range(9)]): s.caja('hueco', (.012, .0020, .130), b=0, dens=.4); s.caja(Q, (.004, .0050, .134), (-.0085, y*.0010, 0), b=.001, dens=.6)
            s.tubo('cable', [(-.400, .250, .160), (-.450, .262, .120), (-.480, .300, .030), (-.470, .400, .012), (-.440, .480, .010), (-.360, .520, .010)], .0065, 8, 4); s.caja('plastico_negro', (.045, .026, .020), (-.335, .528, .011), (0, 0, 18), b=.005); [s.caja('laton', (.020, .0015, .0065), (-.302, .538+q, .011), (0, 0, 18), b=0) for q in (-.006, .006)]
            # salida del producto y rejilla
            s.pon(G.marco(rrect(.196, .560, .014, 3), .020, .018), 'acero', (X+.020, yc, .390), (0, 90, 0)); s.caja('hueco', (.004, .550, .186), (X+.0190, yc, .390), b=0); 
            with s.parte('trampilla', (X+.0240, yc, .466)): s.pon(G.prisma(rrect(.168, .532, .008, 3), .010, .003), 'plastico_gris', (X+.026, yc, .384), (0, 83, 0)); s.calca('plastico_gris', 'empuje', .150, .034, (X+.0318, yc, .392), (90, 0, 90), dens=1.2)
            with s.molde('ranura', [M((X+.0205, yc-.200+.040*k, .160)) for k in range(11)]): s.caja('hueco', (.0020, .012, .090), b=0, dens=.3)
            s.cil('cromo', .014, .010, (X+.024, .330, .450), 'x', .003, 14); s.calca(Q, 'costado', .700, 1.312, (-.010, -.4506, 1.100), eje='-y', dens=.85, az=.5); s.calca(Q, 'sucio', .170, .250, (X+.0207, -.300, .420), (90, 14, 90), dens=.7, az=.5)


class Extintor(Objeto):
    nombre = 'extintor_pared'; u = .6

    def modelar(s):
        i, d = Le.lienzo(560, 230, (176, 14, 14, 255)); d.rectangle((8, 8, 551, 221), outline=(245, 242, 232, 255), width=6); Le.texto(d, (350, 116), 'EXTINTOR', 'b', 74, (245, 242, 232, 255), ancho=370); d.rounded_rectangle((52, 78, 100, 196), 16, fill=(245, 242, 232, 255)); d.rectangle((66, 52, 86, 80), fill=(245, 242, 232, 255)); d.line((86, 58, 124, 46), fill=(245, 242, 232, 255), width=9); d.line((66, 62, 40, 92, 40, 150), fill=(245, 242, 232, 255), width=9); s.imagen('senal', i)
        i, d = Le.lienzo(520, 330, (228, 224, 208, 255)); d.rectangle((0, 0, 520, 62), fill=(24, 60, 130, 255)); Le.texto(d, (260, 32), 'PQS  ABC   6 KG', 'b', 40, (245, 242, 232, 255)); [Le.texto(d, (20, 92+k*36), t, 'n', 25, (30, 30, 34, 255), 'lm') for k, t in enumerate(('1. Quite el seguro', '2. Apunte a la base', '3. Apriete la palanca', '4. Mueva de lado a lado'))]; d.rectangle((330, 84, 500, 220), outline=(30, 30, 34, 255), width=3); [Le.texto(d, (415, 106+k*30), t, 'm', 20, (30, 30, 34, 255)) for k, t in enumerate(('RECARGA', 'ENE FEB MAR', '2025 2026', 'ZAMBURGO'))]; Le.codigo(d, 330, 240, 160, 50); Le.texto(d, (20, 262), 'ÁREA: PASILLO 5', 'b', 26, (150, 14, 14, 255), 'lm'); s.imagen('pqs', i)
        i, d = Le.lienzo(330, 150); Le.texto(d, (165, 42), 'ROMPA', 'b', 62, (244, 242, 236, 255)); Le.texto(d, (165, 106), 'EL VIDRIO', 'b', 56, (244, 242, 236, 255)); s.imagen('rompa', i); s.imagen('polvo', Le.nube(128))
        i, d = Le.lienzo(128, 128, (232, 230, 222, 255)); d.pieslice((14, 14, 114, 114), 200, 250, fill=(190, 24, 20, 255)); d.pieslice((14, 14, 114, 114), 250, 310, fill=(30, 140, 50, 255)); d.pieslice((14, 14, 114, 114), 310, 345, fill=(224, 180, 30, 255)); d.ellipse((34, 34, 94, 94), fill=(232, 230, 222, 255)); d.line((64, 70, 74, 22), fill=(20, 20, 20, 255), width=5); s.imagen('reloj', i)
        i, d = Le.lienzo(220, 360, (232, 222, 170, 255)); d.rectangle((6, 6, 213, 353), outline=(40, 40, 40, 255), width=3); d.ellipse((96, 14, 124, 42), fill=(30, 28, 26, 255)); Le.texto(d, (110, 72), 'REVISIÓN', 'b', 34, (150, 14, 14, 255), ancho=190)
        for k, t in enumerate(('ENE', 'FEB', 'MAR', 'ABR', 'MAY')): d.line((14, 130+k*42, 206, 130+k*42), fill=(70, 70, 70, 255), width=2); Le.texto(d, (20, 112+k*42), t, 'n', 24, (40, 40, 44, 255), 'lm'); (k < 3) and d.line((130, 112+k*42, 146, 122+k*42, 184, 98+k*42), fill=(20, 40, 120, 255), width=5)
        s.imagen('tarjeta', i); s.imagen('inv', Le.ficha(300, 120, ['INVENTARIO 0503-E', 'PISO 5  PASILLO NORTE'], fondo=(206, 206, 200, 255)))
        Q = 'pintura_roja'; A, B, z0, z1 = .220, .330, .020, .780; zc = (z0+z1)/2; H = z1-z0
        with s.nodo('cuerpo'):
            for y in (-1, 1): s.caja(Q, (A, .008, H), (-.010, y*(B/2-.004), zc), b=.003)
            for z in (z0+.004, z1-.004): s.caja(Q, (A, B, .008), (-.010, 0, z), b=.003)
            s.caja('pintura_gris', (.006, B-.010, H-.010), (-.114, 0, zc), b=0)
            F = .104
            for z in (.180, .620): s.cil('acero', .0060, .060, (F, B/2+.003, z), b=.001, lados=10)
            s.remaches('rem_x', [((x, y*(B/2), z), 'y' if y > 0 else '-y') for x in (-.095, .070) for y in (-1, 1) for z in (.060, .280, .520, .740)], .0052, 'acero_usado')
            s.calca('papel', 'inv', .070, .028, (-.040, -B/2-.0006, .150), eje='-y', dens=1.7)
            for z in (.180, .620): [s.pon(G.torno([(.0061, -.0008), (.0066, 0), (.0061, .0008)], 10), 'hueco', (F, B/2+.003, z+q), dens=.5) for q in (-.010, .010)]
            with s.parte('puerta', (F, B/2+.003, .400)):
                s.pon(G.marco([(-H/2+.020, -B/2+.018), (H/2-.020, -B/2+.018), (H/2-.020, B/2-.018), (-H/2+.020, B/2-.018)], .038, .018), Q, (F, 0, zc), (0, 90, 0)); s.pon(G.marco(rrect(H-.074, B-.070, .010, 3), .008, .010), 'goma', (F+.006, 0, zc), (0, 90, 0)); s.caja('vidrio', (.004, B-.072, H-.076), (F+.004, 0, zc), b=0); s.pon(G.placa(.150, .068), 'calcomania|rompa', (F+.0068, 0, .130), (90, 0, 90))
                s.pon(G.prisma(rrect(.044, .026, .005, 3), .008, .002), 'cromo', (F+.012, -B/2+.018, .420), (0, 90, 0)); s.cil('cromo', .0075, .010, (F+.018, -B/2+.018, .427), 'x', .002, 14); s.caja('hueco', (.001, .002, .008), (F+.0232, -B/2+.018, .427), b=0)
                s.tornillos('tor_m', [((F+.0090, y*(B/2-.018), z), 'x') for y in (-1, 1) for z in (z0+.020, zc-.180, zc+.180, z1-.020)], .0050, 'acero', .0025); s.pon(G.anillo(.0095, .0006, 14, 5), 'plastico_amarillo', (F+.020, -B/2+.018, .405), (0, 90, 0))
            # el extintor
            with s.parte('extintor', (-.016, .010, .034)), s.en((-.016, .010, .034)):
                with s.parte('tarjeta', (.030, -.0330, .520)): s.tubo('acero', [(.030, -.0330, .520), (.056, -.0360, .495), (.0790, -.0330, .455)], .0009, 5, 3); s.pon(G.hoja(.052, .085, 2, 4, .0008, lambda x, y: .004*math.sin(y*40)), 'papel|tarjeta', (.0800, -.0330, .412), (90, 6, 74), dens=1.8, ang=80)
                for z in (.095, .345): s.pon(G.torno([(.0672, z-.0090), (.0688, z-.0080), (.0688, z+.0080), (.0672, z+.0090)], 32), 'acero' if z < .2 else 'plastico_negro')
                s.caja('acero', (.010, .020, .014), (.0700, 0, .095), b=.002); s.tornillo((.0750, 0, .095), 'x', .0038, 'cromo', .0025); s.pon(G.torno([(.0480, .4500), (.0490, .4520), (.0470, .4530)], 28), 'pintura_roja')
                s.pon(G.torno([(0, .004), (.060, .004), (.066, 0), (.0685, .004), (.0690, .030), (.0670, .034), (.0670, .400), (.0640, .424), (.0540, .446), (.0370, .460), (.0220, .466), (.0215, .474), (0, .474)], 32), Q); s.pon(G.torno([(.0225, .466), (.0240, .468), (.0240, .488), (.0180, .492), (.0180, .505), (0, .505)], 18), 'laton'); s.calca_cil(Q, 'pqs', .0674, -80, 50, .130, .270, 14, dens=1.5)
                s.pon(G.prisma([(-.026, -.012), (.030, -.012), (.036, .006), (.028, .018), (-.020, .018), (-.028, .008)], .026, .003), 'cromo', (0, 0, .512), (90, 0, 0))
                for z, t in ((.540, 13), (.508, -3)):
                    with (s.parte('palanca', (-.024, 0, .532)) if z > .52 else s.en()): s.pon(G.prisma([(-.030, -.0110), (.066, -.0110), (.080, -.0070), (.080, .0070), (.066, .0110), (-.030, .0110)], .0035, .001), 'plastico_negro' if z > .52 else 'acero', (.004, 0, z), (0, -t, 0)); [s.caja('plastico_negro' if z > .52 else 'acero', (.096, .0025, .012), (.024, y, z-.006 if z > .52 else z+.006), (0, -t, 0), b=.0008) for y in (-.0105, .0105)]
                s.cil('acero', .0022, .042, (.004, 0, .526), 'y', lados=8); s.pon(G.anillo(.0120, .0017, 18, 6), 'acero', (.004, -.0330, .526), eje='x'); s.caja('plastico_amarillo', (.003, .016, .040), (.012, -.030, .504), (14, 0, 0), b=.001)
                s.cil('laton', .0145, .012, (.004, .0180, .512), 'y', .002, 18); s.pon(G.torno([(.0155, 0), (.0155, .010), (.0135, .011), (0, .0105)], 20), 'acero', (.034, 0, .500), eje='x'); s.calca('blanco_sucio', 'reloj', .024, .024, (.0451, 0, .500), (90, 0, 90), dens=2)
                with s.parte('manguera', (-.024, .004, .512)):
                    s.tubo('goma', [(-.024, .004, .512), (-.050, .020, .520), (-.066, .050, .490), (-.050, .076, .420), (-.018, .0860, .340), (.004, .0870, .250), (.010, .0830, .180)], .0092, 9, 4); s.pon(G.torno([(.0105, 0), (.0110, .006), (.0095, .020), (.0110, .060), (.0165, .096), (.0150, .096), (.0100, .062), (0, .050)], 16), 'plastico_negro', (.010, .0830, .186), (184, 0, 0));
                    for q in (0, .010, .020, .030): s.pon(G.anillo(.0094+.0012, .0009, 12, 5), 'goma', (.010, .0830, .214+q), dens=.6)
                s.pon(G.marco(rrect(.142, .142, .070, 8), .0025, .016), 'plastico_negro', (0, 0, .300))
                s.pon(G.prisma(rrect(.050, .026, .006, 3), .010, .002), 'plastico_negro', (.006, .0730, .300), (90, 0, 0))
            for k in range(7):       # nubecitas del chorro: escondidas hasta que se usa; planos cruzados para que tengan cuerpo desde cualquier lado
                with s.nodo(f'fx_polvo_{k}', (.40, 0, .30)):
                    for g in ((20*k, 0, 0), (60+20*k, 0, 0), (120+20*k, 0, 0), (0, 90, 0)): s.pon(G.placa(.34, .30), 'resplandor|polvo', rot=g)
            # martillo con cadena a un lado
            y = -B/2-.012; s.caja('acero', (.050, .006, .030), (.040, -B/2-.003, .610), b=.001); s.tubo(Q, [(.040, y, .455), (.040, y, .600)], .0065, 8); s.cil('acero_usado', .0125, .060, (.040, y, .606), 'x', .003, 14); s.pon(G.torno([(.0125, 0), (.0040, .016), (0, .017)], 14), 'acero_usado', (.070, y, .606), eje='x'); s.tubo('acero', [(.040, -B/2, .480), (.040, y-.010, .480), (.030, y-.010, .480), (.030, -B/2, .480)], .0022, 6)
            es = [(.040, y-.002, .450), (.046, y-.006, .420), (.056, y-.006, .392), (.070, y-.004, .372), (.086, y, .366), (.098, y+.006, .376)]; q = G.suaviza(es, 3)
            with s.molde('eslabon', [Matrix.Translation(a) @ (b-a).to_track_quat('X', 'Z').to_matrix().to_4x4() @ Matrix.Rotation(rad(90*(k % 2)), 4, 'X') for k, (a, b) in enumerate(zip(q, q[1:]))]): s.tubo('cromo', [(-.0075, 0, 0), (-.0050, .0034, 0), (.0050, .0034, 0), (.0075, 0, 0), (.0050, -.0034, 0), (-.0050, -.0034, 0)], .0011, 4, cerrado=True)
            # letrero
            s.pon(G.prisma(rrect(.115, .280, .008, 3), .004, .001), 'pintura_roja', (.060, 0, .868), (0, 90, 0)); s.calca('pintura_roja', 'senal', .270, .111, (.0624, 0, .868), (90, 0, 90), dens=1.4); [s.caja('acero', (.090, .012, .003), (.020, y, z1+.001), b=.0008) for y in (-.09, .09)]; [s.caja('acero', (.003, .012, .090), (.0565, y, z1+.044), b=.0008) for y in (-.09, .09)]


class Barricada(Objeto):
    nombre = 'barricada'; u = 1.0

    def modelar(s):
        s.imagen('mano', Le.mancha(220, 460, 9)); s.imagen('paleta', self_grafiti()); i, d = Le.lienzo(500, 200); d.rectangle((6, 6, 493, 193), outline=(226, 220, 204, 255), width=7); Le.texto(d, (250, 64), 'SALÓN 503', 'b', 68, (226, 220, 204, 255), ancho=450); Le.texto(d, (250, 142), 'INVENTARIO 014', 'm', 42, (226, 220, 204, 255), ancho=450); s.imagen('inv', i)
        T = 'fierro'
        with s.nodo('cuerpo'):
            # mesa del profesor volteada: la cubierta mira a los infectados
            with s.en((0, .020, .420), (0, -5, 1.5)):
                s.caja('formaica', (.032, 1.560, .780), b=.003, az=.5); s.pon(G.marco([(-.391, -.781), (.391, -.781), (.391, .781), (-.391, .781)], .006, .034), 'plastico_negro', rot=(0, 90, 0))
                for y in (-.70, .70):
                    for z in (-.330, .330): s.caja(T, (.700, .036, .036), (-.366, y, z), b=.004); s.cil('goma', .024, .022, (-.722, y, z), 'x', .004, 12)
                    s.caja(T, (.030, .026, .640), (-.040, y, 0), b=.003); s.caja(T, (.026, .026, .640), (-.560, y, 0), b=.003)
                s.caja(T, (.030, 1.380, .026), (-.040, 0, .330), b=.003); s.caja('lamina_oxidada', (.420, 1.380, .006), (-.260, 0, -.330), b=.001)
            # butacas de paleta: una parada, una caída y dos volteadas, enganchadas del respaldo en el filo de la mesa
            C = [M((.420, -.520, 0), (0, 0, 158)), M((.400, .700, 0), (76.7, 0, 66)), M((.030, -.190, 1.262), (176, 3, 187)), M((-.090, .400, 1.268), (184, -4, 12))]
            for n in 'abcd': s.nodos['butaca_'+n] = Vector()
            with s.molde('butaca', {'butaca_'+n: m for n, m in zip('abcd', C)}): s.butaca()
            s.al_piso('butaca', (0, 1)); s.centra(['butaca_'+n for n in 'abcd'], (0, 0, .45))
            with s.en((0, .020, .420), (0, -5, 1.5)):       # todo lo clavado va en el mismo plano que la mesa
                def tabla(p0, p1, w, x, giro=0, m='pino'):
                    a, b = Vector((x, *p0)), Vector((x, *p1)); L = (b-a).length; g = math.degrees(math.atan2(b.z-a.z, b.y-a.y))
                    with s.en((a+b)/2, (g, giro, 0)):
                        n = 5; r = s.r; pol = [(-L/2+r.uniform(0, .02), -w/2), (L/2-r.uniform(0, .03), -w/2)]+[(L/2-r.uniform(0, .035), -w/2+w*(k+.5)/n) for k in range(n)]+[(L/2-r.uniform(0, .02), w/2), (-L/2+r.uniform(0, .02), w/2)]
                        s.pon(G.prisma(pol, .024, .002), m, rot=(90, 0, 90)); [s.tornillo((.0118, y, z), 'x', .0065, 'acero_usado', .003) for y in (-L/2+.12, L/2-.14) for z in (-w*.26, w*.24)]
                tabla((-.640, -.408), (-.610, 1.010), .095, .029); tabla((.700, -.408), (.668, .960), .105, .029)
                TB = dict(a=(.054, 0, .135), b=(.054, .05, .515), c=(.055, .01, .810), d=(.079, -.24, -.155)); pt_ = lambda n: s.parte('tabla_'+n, TB[n])
                with pt_('a'): tabla((-.880, .060), (.850, .210), .130, .054)
                with pt_('b'): tabla((-.830, .560), (.930, .470), .115, .054)
                with pt_('c'): tabla((-.780, .720), (.800, .900), .120, .055)
                with pt_('d'): tabla((-.900, -.330), (.420, .020), .100, .079, 0, 'triplay')
                # cinta canela: vueltas completas a la mesa y tiras cruzadas
                for y, g in ((-.440, 2), (.330, -3), (.392, -1)):
                    with s.en((.020, y, 0), (g, 0, 0)): s.pon(G.marco([(-.042, -.399), (.050, -.399), (.050, .399), (-.042, .399)], .0014, .048), 'cinta_canela', rot=(90, 0, 0))
                for (y0, a0), (y1, a1), x in (((-.30, -.06), (.02, .22), .0675), ((-.02, -.10), (-.34, .20), .0685), ((.52, .36), (.80, .60), .0680), ((.80, .36), (.54, .62), .0690)):
                    L = math.hypot(y1-y0, a1-a0)
                    with pt_('a' if y0 < .1 else 'b'): s.pon(G.placa(L, .048, 6, 1, lambda x, y: .0012*math.sin(x*40)), 'cinta_canela', (x, (y0+y1)/2, (a0+a1)/2), (90, -math.degrees(math.atan2(a1-a0, y1-y0)), 90), ang=80)
            with s.parte('rollo', (.560, -.080, .024)): s.pon(G.torno([(.030, -.024), (.052, -.024), (.052, .024), (.030, .024), (.030, -.024)], 22), 'cinta_canela', (.560, -.080, .024))
            with s.en((0, .020, .420), (0, -5, 1.5)):
                # clavos doblados, cinta gris, sello del inventario y una cadena con candado que cruza las tablas
                r = s.r; cual = lambda z: 'd' if z < .05 else 'a' if z < .3 else 'b' if z < .65 else 'c'
                for y, z, x in ((-.560, .110, .066), (-.700, .070, .066), (.590, .200, .066), (.700, .485, .066), (-.600, .590, .066), (.540, .870, .067), (-.655, .745, .067), (.330, .000, .091)):
                    a = r.uniform(0, 6.28)
                    with pt_(cual(z)): s.tubo('acero_usado', [(x-.006, y, z), (x+.012, y, z), (x+.022, y+.010*math.cos(a), z+.010*math.sin(a)), (x+.026, y+.026*math.cos(a), z+.026*math.sin(a))], .0024, 6, 2); s.pon(G.torno([(0, .0016), (.0052, .0012), (.0052, 0)][::-1], 8), 'acero_usado', (x+.026, y+.026*math.cos(a), z+.026*math.sin(a)), (0, 0, math.degrees(a)), 'y')
                for y, z, g in ((-.625, .135, 4), (.630, .520, -8), (.625, .860, 12)):
                    with pt_(cual(z)): s.pon(G.placa(.200, .050, 6, 1, lambda x, y: .0010*math.sin(x*50)), 'cinta_gris', (.0675 if z < .6 else .0685, y, z), (90, g, 90), ang=80)
                q = G.suaviza([(.074, -.780, .720), (.084, -.560, .560), (.090, -.250, .400), (.092, .060, .345), (.090, .380, .390), (.080, .640, .520), (.072, .800, .690)], 30); lon = [0]
                for a, b in zip(q, q[1:]): lon.append(lon[-1]+(b-a).length)
                n = round(lon[-1]/.034); pt = [next(q[i] for i in range(len(q)) if lon[i] >= lon[-1]*k/n-1e-9) for k in range(n+1)]
                with s.parte('cadena', (.080, 0, .560)), s.molde('eslabon', [Matrix.Translation((a+b)/2) @ (b-a).to_track_quat('X', 'Z').to_matrix().to_4x4() @ Matrix.Rotation(rad(40+90*(k % 2)), 4, 'X') for k, (a, b) in enumerate(zip(pt, pt[1:]))]): s.tubo('acero_usado', [(-.0235, 0, 0), (-.0185, .0092, 0), (.0185, .0092, 0), (.0235, 0, 0), (.0185, -.0092, 0), (-.0185, -.0092, 0)], .0040, 5, cerrado=True)
                with s.parte('candado', (.098, .060, .346)): s.pon(G.prisma(rrect(.052, .056, .009, 3), .024, .004), 'laton', (.098, .060, .285), (0, 90, 0)); s.tubo('cromo', [(.098, .042, .308), (.098, .042, .336), (.098, .050, .350), (.098, .070, .350), (.098, .078, .336), (.098, .078, .308)], .0045, 8, 1); s.cil('hueco', .0045, .0012, (.1102, .060, .278), 'x', 0, 8)
                s.calca('formaica', 'inv', .140, .056, (.0166, .160, .300), (90, 0, 90), fondo=.004)
                # cuerda amarrada al poste izquierdo
                for k in range(5): s.tubo('cuerda', [(.006, -.690, .300+.016*k), (.044, -.695, .302+.016*k), (.047, -.640, .306+.016*k), (.044, -.580, .308+.016*k), (.006, -.585, .306+.016*k)], .0070, 7, 2)
                s.tubo('cuerda', [(.050, -.640, .330), (.066, -.620, .322), (.062, -.600, .270), (.068, -.610, .180), (.064, -.590, .100), (.070, -.600, .050)], .0065, 7, 3)
            # libros regados
            for k, (x, y, z, g, w, l_, e_, mt) in enumerate(((.780, .180, .017, 24, .160, .225, .034, 'pasta_roja'), (.790, .172, .048, -12, .150, .210, .028, 'pasta_verde'), (.640, -.420, .014, 70, .145, .205, .028, 'plastico_azul'))):
                with s.parte(f'libro_{k+1}', (x, y, z)), s.en((x, y, z), (0, 0, g)): s.caja('papel', (w-.006, l_-.010, e_-.008), (-.002, 0, 0), b=0); [s.caja(mt, (w, l_, .0035), (0, 0, q*(e_/2-.0018)), b=.001) for q in (-1, 1)]; s.caja(mt, (.0040, l_, e_-.003), (w/2-.002, 0, 0), b=.0015); [s.caja('laton', (.0044, .0030, e_-.004), (w/2-.0018, q*l_*.36, 0), b=0) for q in (-1, 1)]
            # bote de basura metálico
            with s.parte('bote', (.900, -.130, .153)), s.en((.900, -.130, .153), (0, 85, -28)):
                s.pon(G.torno([(0, -.200), (.118, -.200), (.122, -.196), (.150, .190), (.156, .196), (.156, .206), (.148, .208), (.142, .190), (.116, -.186), (0, -.188)], 26), 'lamina_oxidada'); [s.pon(G.anillo(.122+.028*(z+.196)/.386+.001, .004, 26, 6), 'lamina_oxidada', (0, 0, z)) for z in (-.08, .06)]
            for k, (x, y, g) in enumerate(((1.080, .200, 20), (1.130, .330, -35), (.930, -.080, 60), (.760, -.260, 10))):
                with s.parte(f'hoja_{k+1}', (x, y, .004)): s.pon(G.hoja(.215, .160, 5, 4, .0012, lambda x, y, k=k: .010*math.sin(x*16+k)*math.cos(y*13+k)+.010), 'papel', (x, y, .004), (0, 0, g), ang=80)
            with s.en((0, .020, .420), (0, -5, 1.5)): s.calca('formaica', 'mano', .175, .366, (.0166, -.200, .060), (90, 0, 90), dens=1.0, az=.5)

    def butaca(s):
        """butaca de paleta, sentada en el piso, viendo a +X"""
        T = 'fierro'; P = 'butaca_amarilla'
        s.pon(G.hoja(.400, .400, 7, 7, .007, lambda x, y: .012*(2*x/.4)**2-.026*max(0, 1-(2*y/.4)**2)*max(0, 1-(2*(x+.03)/.4)**2)-(.030*max(0, (x-.14)/.06)**2)), P, (.010, 0, .455), (0, -3, 0), ang=60)
        s.pon(G.hoja(.400, .300, 7, 6, .007, lambda x, y: .040*(2*x/.4)**2, lambda u, v: ((u-.5)*.400*(1-.10*v**3), (v-.5)*.300)), P, (-.215, 0, .690), (80, 0, 90), ang=60)
        for y in (-1, 1):
            s.tubo(T, [(-.265, y*.178, .820), (-.218, y*.180, .640), (-.190, y*.182, .470), (-.150, y*.184, .436), (.170, y*.184, .436), (.200, y*.186, .405), (.230, y*.205, .012)], .0105, 8, 2); s.tubo(T, [(-.150, y*.184, .430), (-.180, y*.190, .330), (-.235, y*.208, .012)], .0105, 8, 1); [s.cil('goma', .0145, .028, (x, y*.2065, .014), b=.003, lados=10) for x in (-.235, .230)]
        for x, z in ((-.130, .432), (.130, .432)): s.tubo(T, [(x, -.184, z), (x, .184, z)], .0090, 7)
        [s.tubo('acero', [(x, -.190, .200), (x, .190, .200)], .0040, 5) for x in (-.160, -.050, .060, .160)]; [s.tubo(T, [(-.205, y*.198, .200), (.216, y*.196, .200)], .0060, 6) for y in (-1, 1)]
        s.remaches('rem_b', [((x, y, .4660+.012*(2*x/.4)**2-.026*max(0, 1-(2*y/.4)**2)*max(0, 1-(2*(x+.03)/.4)**2)-.004), 'z') for x in (-.120, .130) for y in (-.150, .150)]+[M((-.1890+.040*(2*y/.4)**2-.030, y, z), (0, 0, 0), 'x') for y in (-.165, .165) for z in (.640, .740)], .0075, 'acero')
        for y in (-1, 1): s.pon(G.torno([(.0108, -.006), (.0125, -.004), (.0125, .004), (.0108, .006)], 8), 'acero_usado', (-.196, y*.182, .470), dens=.7)
        # paleta para escribir
        s.pon(G.prisma([(-.180, -.045), (.020, -.045), (.100, -.150), (.330, -.150), (.352, -.128), (.352, .035), (.330, .057), (-.160, .057), (-.180, .037)], .016, .003), 'triplay', (.090, -.215, .672)); s.calca('triplay', 'paleta', .200, .150, (.320, -.262, .6806), dens=1.0)
        s.tubo(T, [(.150, -.184, .436), (.156, -.196, .520), (.150, -.205, .640), (.080, -.210, .660), (-.080, -.210, .660)], .0095, 8, 2); [s.tornillo((x, y, .6796), 'z', .0055, 'acero', .002) for x, y in ((-.060, -.210), (.060, -.210))]


def self_grafiti():
    i, d = Le.lienzo(260, 190); c = (26, 34, 90, 255)
    Le.texto(d, (70, 40), 'IVÁN', 'n', 34, c); Le.texto(d, (180, 84), 'F + R', 'n', 28, c); d.line((30, 130, 60, 104, 90, 134, 120, 104, 150, 134), fill=c, width=4); d.rectangle((176, 120, 226, 168), outline=c, width=3); d.line((176, 120, 226, 168), fill=c, width=3); return i


class Trampa(Objeto):
    nombre = 'trampa_piso'; u = .6

    def modelar(s):
        F, A = 'lamina_oxidada', 'acero_trampa'
        with s.nodo('base'):
            s.caja(F, (.860, .046, .008), (0, 0, .006), b=.0015); s.caja(F, (.050, .560, .008), (0, 0, .0125), b=.0015)
            for x in (-1, 1):       # postes, pernos y muelles de lámina doblada
                s.pon(G.prisma([(-.024, 0), (.024, 0), (.020, .046), (.008, .058), (-.008, .058), (-.020, .046)], .010, .002), F, (x*.302, 0, .008), (90, 0, 90)); s.cil('acero_usado', .0085, .040, (x*.304, 0, .0300), 'x', .002, 12); s.pon(G.prisma([(.0135*math.cos(rad(60*k)), .0135*math.sin(rad(60*k))) for k in range(6)], .010, .002), 'acero_usado', (x*.324, 0, .0300), eje='x')
                P = [(.330, .014), (.400, .012), (.440, .020), (.452, .040), (.440, .060), (.405, .064), (.345, .050), (.296, .038)]; sec = [(-.0215, -.0026), (.0215, -.0026), (.0215, .0026), (-.0215, .0026)]
                with s.parte('muelle_a' if x > 0 else 'muelle_b', (x*.448, 0, .030)): s.tubo(A, [(x*a, 0, b) for a, b in P], 1, suave=3, seccion=sec); s.tubo(A, [(x*a, 0, b) for a, b in ((.340, .0195), (.396, .0180), (.430, .0240), (.4430, .0400), (.4320, .0540), (.402, .0570), (.360, .0480))], 1, suave=3, seccion=[(-.0150, -.0016), (.0150, -.0016), (.0150, .0016), (-.0150, .0016)])
                [s.pon(G.esfera(r, 8, 5, (1.2, .8, .6)), 'acero_usado', (x*q, y, .013)) for q, y, r in ((.288, .018, .007), (.300, .021, .0065), (.312, .018, .006), (.290, -.018, .0065), (.304, -.021, .007))]
            for y in (-1, 1): [s.pon(G.esfera(.0065, 8, 5, (1, 1, .6)), 'acero_usado', (q, y*.022, .0135)) for q in (-.018, -.006, .008, .019)]
            # plato de disparo, gatillo y amarres de alambre
            with s.parte('plato', (0, 0, .0140)): s.pon(G.torno([(0, .0390), (.070, .0390), (.082, .0420), (.090, .0420), (.090, .0385), (.082, .0365), (0, .0345)][::-1], 30), F); [s.cil('hueco', .010, .0010, (.052*math.cos(rad(72*k)), .052*math.sin(rad(72*k)), .0394), lados=12, dens=.4) for k in range(5)]; s.cil('acero_usado', .012, .024, (0, 0, .0260), b=.002, lados=12)
            s.tubo('acero_usado', [(.050, 0, .036), (.120, .010, .034), (.190, .060, .034), (.215, .150, .040)], .0042, 6, 3); s.caja(F, (.020, .046, .014), (.212, .150, .030), (0, 0, 24), b=.002)
            with s.molde('alambre', [M((x, 0, .010)) for x in (-.200, -.188, .196)]): s.pon(G.marco(rrect(.056, .020, .006, 2), .0024, .0024), 'cobre', rot=(90, 0, 90))
            i, d = Le.lienzo(420, 420); Le.texto(d, (210, 214), 'No. 4', 'b', 62, (24, 14, 10, 255)); d.ellipse((50, 50, 370, 370), outline=(24, 14, 10, 255), width=6); s.imagen('marca', i)
            with s.parte('plato', None):
              s.calca(F, 'marca', .110, .110, (0, 0, .0390), (0, 0, 40), fondo=.002)
              for g in (36, 108, 180, 252, 324): s.pon(G.prisma([(-.030, -.0030), (.030, -.0030), (.030, .0030), (-.030, .0030)], .0030, .0010), F, (.0520*math.cos(rad(g)), .0520*math.sin(rad(g)), .0400), (0, 0, g))
            s.remaches('rem_t', [((x, y, .0100), 'z') for x in (-.390, -.250, -.150, .150, .250, .390) for y in (-.012, .012)]+[((x, y, .0165), 'z') for x in (-.014, .014) for y in (-.250, -.130, .130, .250)], .0062, 'acero_usado')
            for x in (-1, 1):
                s.pon(G.prisma([(.0105*math.cos(rad(60*k)), .0105*math.sin(rad(60*k))) for k in range(6)], .0080, .0016), 'acero_usado', (x*.415, 0, .0200)); s.cil('acero_usado', .0050, .020, (x*.415, 0, .0240), b=.001, lados=8)
                s.pon(G.torno([(.0085, -.004), (.0150, -.003), (.0150, .003), (.0085, .004)], 14), 'acero_usado', (x*.2920, 0, .0300), eje='x')
            s.pon(G.muelle(.0085, .046, 7, .0016, 5, 10), 'acero', (.205, .118, .022), (0, 0, 24), 'y')
            s.pon(G.torno([(.0060, -.016), (.0110, -.014), (.0120, -.004), (.0080, 0), (.0120, .004), (.0110, .014), (.0060, .016)], 14), 'acero_usado', (0, .284, .016), eje='y')
            # cadena y varilla clavada al piso
            q = G.suaviza([(0, .286, .016), (.020, .340, .010), (-.016, .420, .009), (-.034, .500, .009), (.006, .580, .009), (.018, .650, .010), (0, .722, .040)], 40); lon = [0]
            for a, b in zip(q, q[1:]): lon.append(lon[-1]+(b-a).length)
            n = round(lon[-1]/.0300); pts = [next(q[i] for i in range(len(q)) if lon[i] >= lon[-1]*k/n-1e-9) for k in range(n+1)]
            with s.parte('cadena', (0, .740, .009)), s.molde('eslabon', [Matrix.Translation((a+b)/2) @ (b-a).to_track_quat('X', 'Z').to_matrix().to_4x4() @ Matrix.Rotation(rad(28+90*(k % 2)), 4, 'X') for k, (a, b) in enumerate(zip(pts, pts[1:]))]): s.tubo('acero_usado', [(-.0205, 0, 0), (-.0165, .0082, 0), (.0165, .0082, 0), (.0205, 0, 0), (.0165, -.0082, 0), (-.0165, -.0082, 0)], .0036, 6, cerrado=True)
            with s.parte('cadena', None): s.tubo(F, [(0, .740, .0005), (.004, .738, .118)], .0095, 8); [s.pon(G.anillo(.0098, .0016, 10, 5), F, (0, .740, z)) for z in (.020, .040, .060, .080, .100)]; s.cil(F, .0175, .014, (.0045, .738, .120), b=.004, lados=12); s.pon(G.anillo(.0150, .0045, 14, 6), 'acero_usado', (.002, .739, .044), (8, 10, 0))
        def quijada(d):
            R = .285; n = 18; a = [math.pi*k/n for k in range(n+1)]; sec = [(-.0050, -.0130), (.0050, -.0130), (.0050, .0130), (-.0050, .0130)]
            s.tubo(A, [(R*math.cos(t), d*R*math.sin(t), 0) for t in a], 1, seccion=sec); [s.pon(G.torno([(.0085, -.010), (.0175, -.010), (.0190, -.007), (.0190, .007), (.0175, .010), (.0085, .010)], 14), A, (x*R, 0, 0), eje='x') for x in (-1, 1)]
            with s.molde('diente'+('a' if d > 0 else 'b'), [Matrix.Rotation(d*math.pi*(k+.5+(.25 if d > 0 else -.25))/11, 4, 'Z') for k in range(11)]):
                s.pon(G.loft([[(R-.0045, -.0150, .008), (R+.0045, -.0150, .008), (R+.0045, .0150, .008), (R-.0045, .0150, .008)], [(R-.0035, -.0080, .032), (R+.0035, -.0080, .032), (R+.0035, .0080, .032), (R-.0035, .0080, .032)], [(R-.0006, -.0008, .056), (R+.0006, -.0008, .056), (R+.0006, .0008, .056), (R-.0006, .0008, .056)]]), A)
            t_ = 'a' if d > 0 else 'b'
            with s.molde('dientito'+t_, [Matrix.Rotation(d*math.pi*(k+1+(.25 if d > 0 else -.25))/11, 4, 'Z') for k in range(10)]): s.pon(G.loft([[(R-.0040, -.0070, .010), (R+.0040, -.0070, .010), (R+.0040, .0070, .010), (R-.0040, .0070, .010)], [(R-.0006, -.0008, .030), (R+.0006, -.0008, .030), (R+.0006, .0008, .030), (R-.0006, .0008, .030)]]), A, dens=1.1)
            s.remaches('rem_q'+t_, [Matrix.Rotation(d*math.pi*(k+.5+(.25 if d > 0 else -.25))/11, 4, 'Z') @ M((R+.0050, 0, z), eje='x') for k in range(11) for z in (-.0055, .0045)], .0042, 'acero_usado')
        with s.nodo('quijada_a', (0, 0, .030)): quijada(1)
        with s.nodo('quijada_b', (0, 0, .030)): quijada(-1)
