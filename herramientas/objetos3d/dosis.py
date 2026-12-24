"""Las dosis: jeringa milagrosa, jeringa infectada (misma base, otra historia) y los frascos de la doctora Paredes."""
import math
from mathutils import Matrix, Vector
import geometria as G, letreros as Le
from geometria import M, rrect
from taller import Objeto


class Jeringa(Objeto):
    """Autoinyector de vidrio con jaula de metal. Las hijas cambian materiales, líquido y lo que trae encima."""
    u = .24; suero = 'suero_milagro'; casco = 'plastico_blanco'; jaula = 'aluminio'; tinta = (32, 74, 130, 255); torcida = 0
    franja = (24, 78, 150, 255); rotulo = ('DOSIS ÚNICA  10 ml', 'INTRAMUSCULAR', 'AGITAR Y APLICAR', 'LOTE CM-3 / 0412')

    def modelar(s):
        i, d = Le.lienzo(420, 110, (*s.tinta[:3], 0))
        for k in range(21): x = 14+k*19.6; d.line((x, 6, x, 58 if k % 5 == 0 else 34), fill=s.tinta, width=5)
        for k in range(5): Le.texto(d, (14+k*98+(6 if k == 0 else 0), 84), str(k*5), 'b', 38, s.tinta, 'lm' if k == 0 else 'rm' if k == 4 else 'mm')
        s.imagen('escala_v', i.rotate(90, expand=True))
        i, dd = Le.lienzo(560, 210, (232, 230, 222, 255)); dd.rectangle((0, 0, 560, 50), fill=s.franja); Le.texto(dd, (16, 26), s.rotulo[0], 'b', 34, (250, 250, 246, 255), 'lm', 520); [Le.texto(dd, (16, 80+k*36), t, 'm', 26, (30, 32, 38, 255), 'lm', 330) for k, t in enumerate(s.rotulo[1:])]; Le.codigo(dd, 390, 72, 150, 110); s.imagen('rotulo_v', i.rotate(90, expand=True))
        with s.nodo('cuerpo'):
            with s.en(eje='x'):         # aquí adentro Z es el eje de la jeringa, con la punta hacia +Z
                s.pon(G.torno([(.0262, -.092), (.0300, -.090), (.0300, .104), (.0262, .108)], 28), 'vidrio')
                s.pon(G.torno([(.0295, .098), (.0335, .100), (.0340, .104), (.0340, .114), (.0315, .118), (.0240, .121), (.0165, .131), (.0125, .134), (.0125, .138), (0, .138)], 28), s.casco)
                s.pon(G.torno([(.0290, -.080), (.0330, -.082), (.0340, -.086), (.0340, -.098), (.0325, -.102), (.0090, -.102), (.0090, -.096), (0, -.096)][::-1], 28), s.casco)
                s.pon(G.prisma(rrect(.044, .100, .018, 5), .009, .0028, 2), s.casco, (0, 0, -.1045)); [s.caja(s.casco, (.030, .0030, .0110), (0, y, -.1045), b=.0010) for y in (-.044, -.038, -.032, .032, .038, .044)]
                for g in (60, 180, 300): a = math.radians(g); s.tubo(s.jaula, [(.0322*math.cos(a), .0322*math.sin(a), -.086), (.0332*math.cos(a), .0332*math.sin(a), -.070), (.0332*math.cos(a), .0332*math.sin(a), .090), (.0322*math.cos(a), .0322*math.sin(a), .106)], .0024, 6)
                for z in (-.030, .050): s.pon(G.torno([(.0318, z-.0020), (.0345, z-.0016), (.0345, z+.0016), (.0318, z+.0020)], 28), s.jaula)
                with s.parte('embolo', (0, 0, -.079)):
                  s.pon(G.torno([(0, -.070), (.0200, -.070), (.0258, -.074), (.0262, -.076), (.0262, -.079), (.0250, -.081), (.0262, -.083), (.0262, -.087), (.0240, -.089), (0, -.089)][::-1], 22), 'goma')
                  for g in (0, 90): s.caja(s.casco, (.0165, .0030, .104), (0, 0, -.1400), (0, 0, g), b=.0008)
                  s.pon(G.torno([(0, -.2100), (.0220, -.2100), (.0255, -.2085), (.0260, -.2060), (.0260, -.2025), (.0240, -.2000), (.0100, -.1965), (0, -.1965)], 26), s.casco); s.pon(G.anillo(.0165, .0014, 24, 6), s.casco, (0, 0, -.2100))
                # segunda pasada: resorte del émbolo, estrías, tornillos de la jaula, seguro y etiqueta
                with s.parte('resorte', (0, 0, -.1130)): s.pon(G.muelle(.0125, .080, 8, .0013, 5, 12), 'acero_usado' if s.torcida else 'acero', (0, 0, -.1930))
                with s.molde('estria', [M((0, 0, 0), (0, 0, 12*k)) for k in range(30)]): s.caja(s.casco, (.0016, .0028, .0088), (.0343, 0, .1080), b=.0006, dens=.7)
                with s.molde('tor_j', [M((.0338*math.cos(math.radians(g)), .0338*math.sin(math.radians(g)), z), (0, 0, g), 'x') for g in (60, 180, 300) for z in (-.030, .050)]): s.tornillo((0, 0, .0010), 'z', .0026, 'cromo', .0013)
                s.pon(G.prisma(rrect(.020, .012, .003, 3), .006, .0015), s.casco, (.0345, 0, -.092), (0, 90, 0)); s.caja('plastico_naranja', (.0060, .0085, .0100), (.0375, 0, -.092), b=.0016)
                with s.parte('embolo', None): [s.caja(s.casco, (.0190, .0190, .0020), (0, 0, z), b=.0006) for z in (-.158, -.168, -.178)]
                with s.parte('embolo', None), s.molde('raya_p', [M((0, 0, 0), (0, 0, 24*k)) for k in range(15)]): s.caja(s.casco, (.0016, .0036, .0060), (.0258, 0, -.2042), b=.0006, dens=.6)
                # punta: rosca, casquillo y aguja cortada en bisel
                s.pon(G.torno([(.0100, .136), (.0110, .138), (.0110, .146), (.0085, .149), (.0068, .163), (.0040, .167), (0, .167)], 16), s.casco if s.torcida else 'plastico_azul'); [s.caja(s.casco if s.torcida else 'plastico_azul', (.0022, .0018, .012), (.0105*math.cos(a), .0105*math.sin(a), .143), (0, 0, math.degrees(a)), b=.0005) for a in [math.pi/4*k for k in range(8)]]
                n = 8; r = .00165; P = lambda z, x0, corte=0: [(x0+r*math.cos(2*math.pi*k/n), r*math.sin(2*math.pi*k/n), z+corte*math.cos(2*math.pi*k/n)) for k in range(n)]; t = s.torcida
                s.pon(G.loft([P(.165, 0), P(.190, 0), P(.212, t*.4), P(.2305, t, .0052)]), 'acero_usado' if t else 'cromo'); s.calca_suelta(); s.etiqueta(); s.extras()
        with s.nodo('brillo', (.0150, 0, 0)): s.pon(G.torno([(0, -.084), (.0245, -.084), (.0254, -.082), (.0254, .084), (.0235, .088), (0, .088)], 24), s.suero, eje='x')

    def etiqueta(s): s.pon(G.torno([(.03045, -.064), (.03045, .044)], 9, 168, 236), 'papel|rotulo_v', dens=2.0)
    def calca_suelta(s): s.pon(G.torno([(.0303, -.062), (.0303, .0905)], 6, -140, -100), 'calcomania|escala_v')
    def extras(s): pass


class Milagrosa(Jeringa):
    nombre = 'jeringa_milagrosa'

    def calca_suelta(s):
        s.pon(G.torno([(.0303, -.062), (.0303, .0905)], 6, -140, -100), 'calcomania|escala_v'); s.pon(G.torno([(.0303, -.062), (.0303, .0905)], 6, 20, 60), 'calcomania|escala_v')

    def extras(s):
        s.pon(G.torno([(.0338, -.0945), (.0349, -.0940), (.0349, -.0895), (.0338, -.0890)], 30), 'luz_azul_fuerte'); s.pon(G.torno([(.0344, .1055), (.0346, .1060), (.0346, .1120), (.0344, .1125)], 30), 'plastico_azul')


class Infectada(Jeringa):
    nombre = 'jeringa_infectada'; suero = 'suero_infecto'; casco = 'plastico_gris'; jaula = 'acero_usado'; tinta = (190, 176, 160, 255); torcida = .0028
    franja = (96, 14, 14, 255); rotulo = ('NO APLICAR', 'MUESTRA VIVA', 'CONTENIDO SIN FIRMA', 'LOTE ????')

    def extras(s):
        r = s.r; bs = []       # costra que nace atrás y se come la jaula
        def sup(a, z, h=0): return Vector(((.0305+h)*math.cos(a), (.0305+h)*math.sin(a), z))
        for k in range(46): a = r.uniform(-2.7, 1.9); z = -.098+abs(r.gauss(0, .040)); t = r.uniform(.0065, .0135)*(1-.45*(z+.09)/.1); bs.append(G.esfera(max(.0035, t), 10, 7, (1, 1, .8))); bs[-1].transform(Matrix.Translation(sup(a, z, -.0005)))
        for k in range(6): a = r.uniform(1.2, 4.6); z = .100+r.uniform(-.008, .012); bs.append(G.esfera(r.uniform(.0045, .0080), 10, 7)); bs[-1].transform(Matrix.Translation(sup(a, z, .001)))
        with s.parte('costra', (0, 0, -.060)): s.pon(G.fundir(bs, .0014, 2200, .0012, 170, 3), 'biomasa', ang=180)
        s.imagen('grieta', Le.estrella(256, 11)); s.pon(G.torno([(.0305, .030), (.0305, .078)], 6, -196, -106), 'calcomania|grieta')
        for k in range(13):       # venas que avanzan sobre el vidrio hacia la aguja
            a = -2.4+.38*k+r.uniform(-.12, .12); z = -.080; p = []; n = r.randint(5, 8)
            for j in range(n): p.append(sup(a, z, .0006)); z += r.uniform(.018, .027); a += r.uniform(-.26, .26); z = min(z, .100)
            s.tubo('vena', p, [.0030*(1-j/n)+.0007 for j in range(n)], 6, 3, ang=180)
            if n > 6: j = 3; q = p[j]; a2 = math.atan2(q.y, q.x)+r.choice((-1, 1))*.30; s.tubo('vena', [q, sup(a2, q.z+.014, .0005), sup(a2+r.uniform(-.1, .1), q.z+.030, .0004)], [.0015, .0011, .0005], 5, 2, ang=180)
        for k in range(4): a = r.uniform(-.5, .5); z = r.uniform(-.088, -.04); q = sup(a, z, .006); L = r.uniform(.006, .016); s.pon(G.torno([(0, -L-.0050), (.0022, -L-.0040), (.0026, -L-.0022), (.0010, -L+.001), (.0006, -L*.4), (.0014, .002)], 8), 'vena', q, eje='x', ang=180)
        for k in range(9): a = r.uniform(-2.4, .6); s.pon(G.esfera(r.uniform(.0018, .0038), 9, 6), 'suero_infecto', sup(a, r.uniform(-.075, -.02), .0065))


class Frascos(Objeto):
    """Tres frascos iguales, azules. Al asentarse, el 1 se pone rojo (el malo) y el 2 blanco (el bueno); el tercero sigue sin asentar."""
    nombre = 'frascos_dosis'; u = .16

    def modelar(s):
        for k, t in (('1', '1'), ('2', '2'), ('q', '?')):
            i, d = Le.lienzo(300, 170, (222, 217, 200, 255)); d.rectangle((0, 0, 300, 30), fill=(38, 74, 120, 255)); Le.texto(d, (12, 16), 'INVESTIGACIÓN · LAB 203', 'n', 18, (235, 235, 230, 255), 'lm'); Le.texto(d, (12, 52), 'AV-7', 'b', 34, (28, 28, 30, 255), 'lm'); [d.line((12, y, 178, y), fill=(120, 116, 106, 255), width=2) for y in (92, 118, 144)]; Le.texto(d, (14, 82), '10 ml', 'n', 18, (40, 40, 44, 255), 'lm'); Le.plumon(i, t, (188, 38, 292, 164), grosor=13, sem=4); Le.texto(d, (178, 82), 'exp. 24 h', 'n', 16, (110, 20, 18, 255), 'rm'); Le.texto(d, (18, 107), 'D. Paredes', 'mano', 20, (24, 34, 96, 255), 'lm'); Le.texto(d, (18, 133), 'no agitar', 'mano', 20, (24, 34, 96, 255), 'lm'); s.imagen('et'+k, i)
        i, d = Le.lienzo(560, 220, (226, 222, 206, 255)); d.rectangle((6, 6, 553, 213), outline=(160, 20, 20, 255), width=6); Le.texto(d, (280, 58), 'PAREDES', 'b', 60, (28, 28, 30, 255)); Le.texto(d, (280, 118), 'AV-7', 'b', 52, (28, 28, 30, 255)); Le.texto(d, (280, 174), 'NO TOCAR', 'b', 50, (170, 18, 18, 255)); s.imagen('caja', i)
        i, d = Le.lienzo(300, 130, (222, 158, 20, 255)); d.polygon([(66, 14), (120, 114), (12, 114)], fill=(18, 18, 18, 255)); Le.texto(d, (66, 84), '!', 'b', 58, (222, 158, 20, 255)); Le.texto(d, (132, 46), 'MATERIAL', 'b', 32, (18, 18, 18, 255), 'lm', 160); Le.texto(d, (132, 88), 'BIOLÓGICO', 'b', 32, (18, 18, 18, 255), 'lm', 160); s.imagen('bio', i)
        i, d = Le.lienzo(220, 160, (228, 232, 238, 255)); d.rectangle((0, 0, 220, 44), fill=(30, 110, 170, 255)); Le.texto(d, (110, 23), 'TOALLITA', 'b', 28, (250, 250, 250, 255)); Le.texto(d, (110, 82), 'ALCOHOL 70%', 'b', 24, (30, 60, 110, 255), ancho=200); Le.texto(d, (110, 122), 'un solo uso', 'n', 20, (60, 70, 90, 255)); s.imagen('alcohol', i)
        with s.nodo('caja'):
            A, B = .130, .232
            for y in (-.100, -.088, -.030, .030, .088, .100): s.caja('plastico_gris', (.0032, .0050, .024), (A/2+.0006, y, .0175), b=.0012)
            for x in (-.040, -.020, 0, .020, .040): [s.caja('plastico_gris', (.0070, .0032, .024), (x, y*(B/2+.0006), .0175), b=.0012) for y in (-1, 1)]
            s.pon(G.marco(rrect(A+.0030, B+.0030, .013, 4), .0030, .0034), 'plastico_gris', (0, 0, .0335)); s.calca('papel', 'bio', .0480, .0208, (A/2+.0026, .0, .0175), (90, 0, 90), dens=2.2)
            for y in (-.052, .052): s.cil('acero', .0016, .026, (A/2+.0062, y, .0315), 'y', .0003, 8); [s.caja('plastico_negro', (.0012, .016, .0012), (A/2+.0056, y, .0185+.0030*k), b=.0003) for k in range(3)]
            for k, (x, y, g) in enumerate(((-.040, .076, 12), (-.041, .080, -9))): s.pon(G.hoja(.034, .025, 4, 3, .0008, lambda x, y, k=k: .0010*math.sin(x*170+k)), 'papel|alcohol', (x, y, .0392+.0014*k), (0, 0, 90+g), dens=2.0, ang=80)
            for x, y in ((-A/2+.012, -B/2+.012), (-A/2+.012, B/2-.012), (A/2-.012, -B/2+.012), (A/2-.012, B/2-.012)): s.cil('goma', .0060, .0030, (x, y, .0012), b=.0008, lados=12)
            s.pon(G.prisma(rrect(A, B, .012, 4), .034, .003, 2), 'plastico_gris', (0, 0, .0185)); s.pon(G.marco(rrect(A-.002, B-.002, .011, 4), .006, .005), 'plastico_gris', (0, 0, .0375)); s.pon(G.prisma(rrect(A-.010, B-.010, .008, 3), .008, .001), 'espuma', (0, 0, .0340))
            for y in (-.068, 0, .068): s.pon(G.torno([(.0225, .0382), (.0212, .0395), (.0190, .0392), (.0186, .0370)], 24), 'espuma', (.012, y, 0))
            for y in (-.052, .052): s.pon(G.prisma(rrect(.022, .030, .004, 3), .006, .0015), 'plastico_negro', (A/2+.002, y, .024), (0, 90, 0)); s.caja('plastico_negro', (.007, .022, .005), (A/2+.0055, y, .036), b=.0012)
            for y in (-.075, .075): s.cil('acero', .0032, .034, (-A/2-.003, y, .0385), 'y', .0006, 10)
            with s.en((-A/2-.003, 0, .0385), (0, 12, 0)):      # tapa abierta con su etiqueta
                with s.en((0, 0, A/2+.002), (0, 90, 0)):
                    s.pon(G.prisma(rrect(A, B, .012, 4), .014, .003, 2), 'plastico_gris', (0, 0, -.004)); s.pon(G.prisma(rrect(A-.012, B-.012, .008, 3), .004, .001), 'espuma', (0, 0, .0040)); s.calca('papel', 'caja', .140, .055, (-.004, 0, .0066), (0, 0, 90), dens=1.5)
            # jeringa con tapa acostada en la espuma y un algodón
            s.cil('vidrio', .0062, .070, (-.043, -.030, .0440), 'y', .001, 12); s.cil('plastico_blanco', .0050, .050, (-.043, -.074, .0440), 'y', .001, 8); s.cil('plastico_blanco', .0095, .0025, (-.043, -.0995, .0440), 'y', .0006, 14); s.caja('plastico_blanco', (.024, .0025, .008), (-.043, -.0650, .0440), b=.0008); s.cil('goma', .0056, .006, (-.043, -.050, .0440), 'y', .001, 10); s.pon(G.torno([(.0062, 0), (.0030, .004), (.0030, .010), (.0040, .011), (.0032, .044), (0, .045)], 12), 'plastico_naranja', (-.043, .005, .0440), eje='y')
        with s.molde('vidrio', {k: Matrix.Identity(4) for k in ('frasco_azul', 'frasco_rojo', 'frasco_blanco')}):
            s.pon(G.torno([(0, .0008), (.0160, .0008), (.0178, .0028), (.0180, .0050), (.0180, .0505), (.0165, .0560), (.0118, .0605), (.0095, .0625), (.0092, .0680), (.0110, .0690)], 28), 'vidrio')
            s.pon(G.torno([(.0104, .0672), (.0114, .0676), (.0116, .0690), (.0116, .0765), (.0108, .0775), (.0070, .0775), (.0070, .0768), (0, .0768)], 26), 'aluminio'); s.pon(G.torno([(.0092, .0776), (.0124, .0780), (.0128, .0790), (.0128, .0815), (.0118, .0828), (0, .0830)], 26), 'plastico_azul'); s.cil('goma', .0090, .008, (0, 0, .0645), b=.001, lados=16)
            with s.molde('muesca', [M((0, 0, 0), (0, 0, 15*k)) for k in range(24)]): s.caja('aluminio', (.0008, .0014, .0070), (.0117, 0, .0725), b=.0002, dens=.5)
        with s.molde('fondo', {k: Matrix.Identity(4) for k in ('asentado_rojo',)}): s._suero('suero_rojo')
        with s.molde('fondo_b', {'asentado_blanco': Matrix.Identity(4)}): s._suero('suero_blanco')
        with s.molde('arriba', {k: Matrix.Identity(4) for k in ('sin_asentar_azul', 'sin_asentar_rojo', 'sin_asentar_blanco')}): s.pon(G.torno([(0, -.0430), (.0148, -.0430), (.0164, -.0415), (.0166, -.0395), (.0166, -.0006), (.0160, 0), (0, -.0005)], 24), 'suero_azul')
        for c, y, e in (('azul', .068, 'q'), ('rojo', -.068, '1'), ('blanco', 0, '2')):
            p = Vector((.012, y, .0290)); s.nodos['frasco_'+c] = p; s.nodos['sin_asentar_'+c] = p+Vector((0, 0, .0455))
            if c != 'azul': s.nodos['asentado_'+c] = p+Vector((0, 0, .0025))
            with s.nodo('etiqueta_'+c, p): s.calca_cil('papel', 'et'+e, .0182, -115, 21, .0130, .0445, 12, dens=2.2)

    def _suero(s, m): s.pon(G.torno([(0, 0), (.0148, 0), (.0163, .0015), (.0165, .0035), (.0165, .0418), (.0158, .0426), (0, .0422)], 24), m)
