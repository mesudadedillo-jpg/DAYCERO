"""Lo que hizo Josh para BARK: el maletín, el dron de carga y la cápsula médica."""
import math
from mathutils import Matrix, Vector
import geometria as G, letreros as Le
from geometria import M, rrect
from taller import Objeto


class Maletin(Objeto):
    """Aluminio negro, tamaño laptop gruesa, asa cuadrada y el anillo de luz azul que late cuando piensa."""
    nombre = 'maletin_bark'; u = .42

    def modelar(s):
        s.imagen('bark', Le.simple('BARK', 'b', (178, 182, 188, 255), 120)); s.imagen('v40', Le.simple('4.0', 'm', (150, 154, 160, 255), 64))
        i, d = Le.lienzo(360, 150, (24, 25, 27, 255)); d.rectangle((4, 4, 355, 145), outline=(150, 152, 156, 255), width=3); Le.texto(d, (18, 34), 'UNIDAD BARK', 'b', 34, (200, 202, 206, 255), 'lm'); Le.texto(d, (18, 74), '19 V  8.4 A   2.5 KG', 'm', 24, (170, 172, 176, 255), 'lm'); Le.codigo(d, 18, 98, 250, 34); s.imagen('ficha', i)
        s.imagen('halo', Le.resplandor(256, .60, .12, fuerza=.42))
        s.imagen('escala', Le.aro(1280, .905, [(180, 'NÚCLEO DE VOZ')], (150, 154, 160, 255), 120, 34, r0=.985, r1=1.0)); s.imagen('digitos', Le.tira_digitos())
        i, d = Le.lienzo(300, 300, (222, 220, 210, 255)); rr = __import__('random').Random(4)
        for x in range(21):
            for y in range(21):
                q = [(a, c) for a, c in ((0, 0), (14, 0), (0, 14)) if a <= x < a+7 and c <= y < c+7]; on = (max(abs(x-q[0][0]-3), abs(y-q[0][1]-3)) != 2) if q else rr.random() < .5
                if on: d.rectangle((24+x*12, 24+y*12, 35+x*12, 35+y*12), fill=(20, 20, 22, 255))
        s.imagen('qr', i); i, d = Le.lienzo(420, 130, (212, 150, 18, 255)); d.rectangle((5, 5, 414, 124), outline=(20, 20, 20, 255), width=4); Le.texto(d, (62, 66), '!', 'b', 96, (20, 20, 20, 255)); Le.texto(d, (112, 42), 'NO ABRIR ENCENDIDO', 'b', 30, (20, 20, 20, 255), 'lm', 290); Le.texto(d, (112, 86), 'BATERÍA DE LITIO', 'm', 24, (20, 20, 20, 255), 'lm', 290); s.imagen('litio', i)
        A, B, R = .322, .424, .030      # fondo, ancho y radio de las esquinas
        with s.nodo('cuerpo'):
            s.pon(G.prisma(rrect(A, B, R, 6), .040, .005, 2), 'aluminio_negro', (0, 0, .029)); s.pon(G.prisma(rrect(A, B, R, 6), .033, .005, 2), 'aluminio_negro', (0, 0, .0695))
            s.pon(G.marco(rrect(A-.010, B-.010, R-.005, 6), .008, .010), 'goma', (0, 0, .051))                                         # empaque entre las dos mitades
            for z in (.0465, .0555): s.pon(G.marco(rrect(A-.003, B-.003, R-.0015, 6), .006, .004), 'aluminio', (0, 0, z))            # filo de aluminio de cada tapa
            for y in (-1, 1):                                                                                                      # refuerzos de la tapa, a los lados del anillo
                s.pon(G.prisma(rrect(.262, .088, .012, 3), .0050, .0014), 'aluminio_negro', (0, y*.142, .0875))
                for k in range(3): s.pon(G.prisma(rrect(.222, .0085, .0042, 3), .0036, .0012), 'aluminio_negro', (0, y*(.118+.024*k), .0912))
            # nido del anillo: aro torneado, canal, y al centro un vidrio oscuro con la cámara
            s.pon(G.torno([(.094, .0855), (.0935, .0900), (.0905, .0925), (.0785, .0925), (.0765, .0905), (.0760, .0880), (.0610, .0880), (.0605, .0915), (.0585, .0935), (.0530, .0935), (.0515, .0915), (.0515, .0890)], 56), 'aluminio')
            s.pon(G.torno([(.0520, .0893), (.0300, .0912), (.0190, .0918), (.0185, .0906), (.0140, .0903), (.0138, .0912), (.0110, .0912), (.0106, .0900), (.0060, .0903), (0, .0912)], 40), 'lente'); s.pon(G.torno([(.0205, .0916), (.0203, .0926), (.0190, .0926), (.0186, .0912)], 36), 'cromo'); s.cil('luz_roja', .0014, .0012, (.0330, .0100, .0916), b=.0003, lados=8)
            with s.molde('diente', [Matrix.Rotation(math.radians(360/36*k), 4, 'Z') for k in range(36)]): s.caja('plastico_negro', (.0045, .0024, .0022), (.0845, 0, .0932), b=.0004, dens=.6)
            for a in (45, 135, 225, 315): s.tornillo((.0855*math.cos(math.radians(a+5)), .0855*math.sin(math.radians(a+5)), .0925), 'z', .0035, 'cromo', .0014)
            # cantoneras de acero en las ocho esquinas
            cen = [(A/2-R, B/2-R, 0), (-A/2+R, B/2-R, 90), (-A/2+R, -B/2+R, 180), (A/2-R, -B/2+R, 270)]
            copias = [M((x, y, 0), (0, 0, g)) for x, y, g in cen]
            with s.molde('cantonera', copias):
                def cinta(r0, r1, l): a = [math.radians(90*i/6) for i in range(7)]; return [(r1, -l)]+[(r1*math.cos(t), r1*math.sin(t)) for t in a]+[(-l, r1), (-l, r0)]+[(r0*math.cos(t), r0*math.sin(t)) for t in a[::-1]]+[(r0, -l)]
                for z0, z1, zp in ((.0585, .0845, .0868), (.0135, .0440, .0088)):
                    s.pon(G.prisma(cinta(R-.004, R+.0028, .014), z1-z0, .0008), 'acero', (0, 0, (z0+z1)/2))
                    a = [math.radians(90*i/6) for i in range(7)]; s.pon(G.prisma([(-.014, -.014), (R+.0028, -.014)]+[((R+.0028)*math.cos(t), (R+.0028)*math.sin(t)) for t in a]+[(-.014, R+.0028)], .0030, .0009), 'acero', (0, 0, zp))
                    s.tornillo((.006, .006, zp+(.0015 if zp > .05 else -.0015)), 'z' if zp > .05 else '-z', .0042, 'cromo', .0018)
                    s.tornillo((R+.0028, -.006, (z0+z1)/2), 'x', .0036, 'cromo', .0016); s.tornillo((-.006, R+.0028, (z0+z1)/2), '-y', .0036, 'cromo', .0016)
            # segunda pasada: remaches, cerradura de combinación, ventilador, placa y escala grabada
            s.remaches('remache', [((A/2, y, .0800), 'x') for y in (-.170, -.090, -.060, .060, .090, .170)]+[((A/2, y, .0160), 'x') for y in (-.170, -.100, -.045, -.015, .015, .045, .100, .170)]+[((x, B/2, z), 'y') for x in (-.110, -.070, -.030, .010, .050, .090, .114) for z in (.0800,)]+[((x, -B/2, .0800), '-y') for x in (-.112, -.082, -.052, -.022, .006)]+[((-A/2, y, z), '-x') for y in (-.165, -.085, -.045, .045, .085, .165) for z in (.0800, .0160)], .0030, 'acero')
            s.tornillos('tor_ref', [((x, y*(.142+q*.034), .0900), 'z') for x in (-.120, .120) for y in (-1, 1) for q in (-1, 1)], .0030, 'cromo', .0014)
            s.calca('aluminio_negro', 'escala', .226, .226, (0, 0, .0860), fondo=.0014)
            s.caja('acero', (.0030, .066, .0215), (A/2+.0016, 0, .0690), b=.0011); s.caja('hueco', (.0010, .040, .0125), (A/2+.0030, -.006, .0690), b=0)
            for k in range(3):
                with s.parte(f'rueda_{k+1}', (A/2-.0008, -.0190+.0130*k, .0690)), s.en((A/2-.0008, -.0190+.0130*k, .0690), (0, 36*(3, 7, 5)[k]+18, 0), 'y'): s.calca_cil('plastico_negro', 'digitos', .0068, 0, 360, -.0045, .0045, 30, dens=2.6); s.pon(G.torno([(.0068, -.0045), (.0055, -.0052), (0, -.0052)][::-1], 20), 'plastico_negro'); s.pon(G.torno([(.0068, .0045), (.0055, .0052), (0, .0052)], 20), 'plastico_negro')
            s.caja('cromo', (.0040, .0100, .0060), (A/2+.0045, .0235, .0690), b=.0012); s.caja('hueco', (.0010, .0140, .0072), (A/2+.0031, .0235, .0690), b=0)
            for y in (-.0305, .0305):
                for z in (.0615, .0765): s.tornillo((A/2+.0031, y, z), 'x', .0018, 'cromo', .0010)
            Yb = B/2          # lado izquierdo: ventilador con rejilla, botón de encendido, antena y código
            with s.en((-.070, Yb, .0290), eje='y'):
                s.pon(G.torno([(.0185, .0002), (.0185, .0022), (.0172, .0030), (.0155, .0030), (.0150, .0006)][::-1], 28), 'aluminio'); s.pon(G.torno([(.0156, .0004), (0, .0004)], 24), 'hueco')
                for r_ in (.0118, .0080, .0042): s.pon(G.anillo(r_, .0006, 20, 5), 'acero', (0, 0, .0022))
                for g in (0, 60, 120): s.caja('acero', (.0310, .0012, .0010), (0, 0, .0016), (0, 0, g), b=0)
                with s.parte('ventilador', (0, 0, .0010)), s.molde('aspa', [Matrix.Rotation(math.radians(51.4*k), 4, 'Z') for k in range(7)]): s.caja('plastico_gris', (.0110, .0060, .0006), (.0088, 0, .0010), (28, 0, 0), b=0, dens=.7)
            with s.en((-.020, Yb, .0290), eje='y'): s.pon(G.torno([(.0088, 0), (.0088, .0020), (.0074, .0028), (.0066, .0020), (.0060, .0026), (0, .0028)][::-1], 22), 'acero'); s.pon(G.anillo(.0068, .0006, 22, 5), 'luz_azul', (0, 0, .0024))
            with s.en((.014, Yb, .0290), eje='y'): s.pon(G.prisma([(.0062*math.cos(math.radians(60*k)), .0062*math.sin(math.radians(60*k))) for k in range(6)], .0030, .0005), 'laton', (0, 0, .0015)); s.cil('laton', .0036, .0100, (0, 0, .0050), b=.0004, lados=14); s.pon(G.torno([(0, .0180), (.0040, .0175), (.0046, .0150), (.0046, .0090), (.0040, .0085)][::-1], 14), 'goma')
            s.calca('papel', 'litio', .062, .0192, (.074, Yb+.0004, .0290), (0, 180, 0), 'y', dens=1.8); s.calca('papel', 'qr', .0250, .0250, (.070, Yb+.0004, .0705), (0, 180, 0), 'y', dens=1.8)
            # broches
            with s.molde('broche', [M((A/2, y, 0)) for y in (-.128, .128)]):
                s.caja('acero', (.003, .046, .024), (.0020, 0, .0325), b=.0010); s.caja('acero', (.003, .046, .018), (.0020, 0, .0690), b=.0010)
                s.cil('acero', .0032, .038, (.0065, 0, .0610), 'y', .0006, 10); s.caja('cromo', (.0035, .024, .012), (.0055, 0, .0660), b=.0009)
                for y in (-.0185, .0185): s.tornillo((.0035, y, .0270), 'x', .0026, 'cromo', .0012); s.tornillo((.0035, y, .0735), 'x', .0026, 'cromo', .0012)
            s.nodos['broche_a'] = Vector((A/2+.0065, -.128, .0610)); s.nodos['broche_b'] = Vector((A/2+.0065, .128, .0610))
            with s.molde('palanca', {n: M((-.0065, 0, -.0610)) for n in ('broche_a', 'broche_b')}):       # la palanca del broche se levanta
                s.pon(G.prisma([(0, 0), (.0085, .002), (.0105, .010), (.0090, .030), (.0040, .034), (0, .034)], .032, .0012), 'cromo', (.003, 0, .0270), (90, 0, 0)); s.pon(G.torno([(.0048, 0), (.0048, .0010), (.0040, .0016), (0, .0014)][::-1], 16), 'laton', (.0125, 0, .0400), eje='x'); s.caja('hueco', (.0004, .0010, .0050), (.0141, 0, .0400), b=0)
            # asa cuadrada
            for y in (-1, 1):
                s.caja('acero', (.0035, .034, .030), (A/2+.0018, y*.072, .0320), b=.0012); s.pon(G.prisma(rrect(.020, .018, .005, 3), .016, .0015), 'aluminio_negro', (A/2+.010, y*.072, .0320), (0, 90, 0))
                for z in (.0225, .0415): s.tornillo((A/2+.0035, y*.0835, z), 'x', .0030, 'cromo', .0014)
            q = [(-1, -1), (1, -1), (1, 1), (-1, 1)]; oct_ = [(.62, -1), (1, -.62), (1, .62), (.62, 1), (-.62, 1), (-1, .62), (-1, -.62), (-.62, -1)]; X = A/2
            s.tubo('aluminio_negro', [(X+.006, -.072, .032), (X+.036, -.072, .032), (X+.046, -.067, .032), (X+.050, -.056, .032), (X+.050, .056, .032), (X+.046, .067, .032), (X+.036, .072, .032), (X+.006, .072, .032)], .0072, seccion=oct_)
            s.tubo('goma', [(X+.050, -.047, .032), (X+.050, .047, .032)], .0098, seccion=oct_)
            with s.molde('nervio', [M((X+.050, -.042+.0120*k, .032)) for k in range(8)]): s.tubo('goma', [(0, -.0022, 0), (0, .0022, 0)], .0108, seccion=oct_, dens=.7)
            # lado derecho (el que se ve): rejilla de aire y puertos
            Y = -B/2
            s.caja('hueco', (.118, .003, .026), (-.052, Y-.0004, .0285), b=0); s.pon(G.tubo([(-.112, Y-.001, .0145), (.008, Y-.001, .0145), (.008, Y-.001, .0425), (-.112, Y-.001, .0425)], .0022, 6, cerrado=True), 'aluminio')
            with s.molde('aleta', [M((-.105+.0088*k, Y-.0018, .0285), (0, 0, 24)) for k in range(13)]): s.caja('aluminio_negro', (.0016, .0052, .027), b=.0004, dens=.7)
            s.caja('plastico_negro', (.088, .0032, .024), (.067, Y-.0008, .0285), b=.0010)
            for x, w, h in ((.036, .0135, .0065), (.053, .0135, .0065), (.0705, .0095, .0042)): s.caja('acero', (w, .0040, h), (x, Y-.0014, .0305), b=.0006, dens=.8); s.caja('hueco', (w-.003, .0044, h-.0026), (x, Y-.0016, .0305), b=0); s.caja('plastico_gris', (w-.0045, .0036, .0013), (x, Y-.0022, .0305), b=0, dens=.6)
            s.pon(G.torno([(.0085, 0), (.0085, .0030), (.0070, .0042), (.0050, .0042), (.0050, .0005), (0, .0005)], 18), 'acero', (.094, Y-.0018, .0290), eje='-y'); s.cil('laton', .0014, .004, (.094, Y-.003, .0290), 'y', .0003, 8)
            s.calca('aluminio_negro', 'ficha', .072, .030, (.062, Y-.0005, .0705), eje='-y', rot=(0, 0, 0), dens=1.7)
            # atrás bisagras, abajo patas de hule
            for y in (-.13, 0, .13): s.cil('acero', .0052, .046, (-A/2-.0035, y, .051), 'y', .0010, 12); s.caja('acero', (.003, .044, .030), (-A/2-.0010, y, .051), b=.0008)
            for x in (-1, 1):
                for y in (-1, 1): s.cil('goma', .013, .010, (x*.105, y*.155, .0052), b=.0025, lados=18)
            # luces de estado y grabado láser
            s.caja('plastico_negro', (.012, .050, .0024), (.143, -.150, .0872), b=.0008)
            for k, c in enumerate(('luz_azul', 'luz_azul', 'luz_azul', 'luz_ambar')):
                with s.parte(f'led_{k+1}', (.143, -.168+.012*k, .0880)): s.cil(c, .0021, .0016, (.143, -.168+.012*k, .0888), b=.0005, lados=10)
            s.calca('aluminio_negro', 'bark', .082, .0265, (.1325, .000, .08625), (0, 0, 90), dens=2.4); s.calca('aluminio_negro', 'v40', .022, .0115, (.1325, .066, .08625), (0, 0, 90), dens=2.4)
        with s.nodo('anillo', (0, 0, .0905)): s.pon(G.anillo(.0687, .0056, 56, 10, .75), 'luz_azul_fuerte')
        with s.nodo('fx_halo', (0, 0, .0950)): s.pon(G.placa(.230, .230), 'resplandor|halo')
        s.imagen('onda', Le.resplandor(256, .82, .045, fuerza=.75))
        for k in range(3):        # ondas de voz: escondidas hasta que BARK habla
            with s.nodo(f'fx_onda_{k+1}', (0, 0, .0965+.001*k)): s.pon(G.placa(.230, .230), 'resplandor|onda')


class Dron(Objeto):
    """Dron de carga: 1.20 m de punta a punta (de aspa a aspa en diagonal) con las cinco cajas de armadura colgadas."""
    nombre = 'dron_mensajero'; u = .75

    def modelar(s):
        s.imagen('bark', Le.simple('BARK', 'b', (26, 28, 32, 255), 110))
        s.imagen('peligro', Le.rayas(1024, 48, paso=52)); s.imagen('halo', Le.resplandor(128, .55, .16, fuerza=.55))
        i, d = Le.lienzo(420, 110, (214, 212, 204, 255)); d.rectangle((0, 0, 92, 110), fill=(196, 128, 12, 255)); Le.texto(d, (46, 56), '!', 'b', 84, (20, 20, 20, 255)); Le.texto(d, (106, 34), 'ARMADURA LIGERA', 'b', 34, (22, 22, 24, 255), 'lm', 300); Le.texto(d, (106, 78), 'PLACA  ·  3.1 KG', 'm', 26, (50, 50, 52, 255), 'lm', 300); s.imagen('caja', i)
        i, d = Le.lienzo(256, 128, (222, 170, 20, 255)); Le.texto(d, (128, 40), 'LiPo 6S', 'b', 44, (20, 20, 20, 255)); Le.texto(d, (128, 90), '22 000 mAh', 'm', 32, (20, 20, 20, 255)); s.imagen('lipo', i)
        L_ = [[(.0, .5), (.20, .5)], [(.60, .5), (1, .5)], [(.865, .06), (.865, .94)], [(.13, .1), (.13, .9)], [(.52, .0), (.52, .30), (.50, .34), (.50, .66), (.52, .70), (.52, 1)], [(.72, .5), (.74, .28), (.865, .28)], [(.72, .5), (.74, .72), (.865, .72)]]
        i = Le.lineas(1320, 720, L_, grosor=4); d = __import__('PIL.ImageDraw', fromlist=['x']).Draw(i); Le.texto(d, (1020, 160), 'NO PISAR', 'b', 34, (176, 24, 18, 255)); Le.texto(d, (1020, 560), 'NO PISAR', 'b', 34, (176, 24, 18, 255)); Le.texto(d, (1040, 330), 'MX-01', 'm', 40, (40, 42, 48, 255)); Le.texto(d, (1040, 392), 'FRENTE  >', 'm', 26, (40, 42, 48, 255)); s.imagen('juntas', i)
        s.imagen('aspas', Le.simple('PELIGRO  ASPAS', 'b', (236, 232, 220, 255), 60))
        BR, ZA = .300, .590
        with s.nodo('cuerpo'):
            # carcasa: dos mitades de plástico sobre un chasis de fibra de carbono
            def sec(x, w, h0, h1, n=28, e=2.6):
                o = []
                for k in range(n):
                    a = 2*math.pi*k/n; c, q = math.cos(a), math.sin(a); o.append((x, w*math.copysign(abs(c)**(2/e), c), .575+(h1 if q > 0 else h0)*math.copysign(abs(q)**(2/e), q)))
                return o
            X = [(-.215, .030, .012, .014), (-.205, .062, .024, .030), (-.17, .092, .032, .050), (-.09, .112, .036, .066), (.02, .116, .036, .072), (.11, .104, .034, .064), (.18, .078, .028, .044), (.212, .046, .018, .022), (.220, .022, .009, .010)]; X = [tuple(max(.006, v) if k else v for k, v in enumerate(q)) for q in G.suaviza(X, 3)]
            s.pon(G.loft([sec(*q) for q in X]), 'plastico_blanco', ang=60, az=.5, dens=1.5); s.calca('plastico_blanco', 'juntas', .440, .240, (.0025, 0, .625), fondo=.055)
            s.pon(G.loft([sec(x, w+.0016, h0+.0005, .0035) for x, w, h0, _ in X[1:-1]]), 'plastico_gris', ang=60)          # faja oscura que cierra la panza
            s.pon(G.prisma(rrect(.300, .200, .045, 4), .005, .0012), 'carbono', (0, 0, .531)); s.pon(G.prisma(rrect(.270, .170, .040, 4), .005, .0012), 'carbono', (0, 0, .503))
            with s.molde('separador', [M((x, y, .517)) for x in (-.11, .11) for y in (-.065, .065)]): s.cil('aluminio', .0055, .024, b=.001, lados=8)
            # tapa de la batería, rejillas, tornillos y aro de BARK
            s.pon(G.prisma(rrect(.120, .110, .022, 4), .006, .002), 'plastico_blanco', (-.105, 0, .6385), (0, -4.5, 0)); s.caja('plastico_naranja', (.012, .040, .005), (-.158, 0, .6385), (0, -5, 0), b=.0015)
            for y in (-1, 1):
                s.caja('hueco', (.066, .0030, .022), (-.050, y*.1105, .590), (y*-14, 0, 0), b=0)
                with s.molde(f'persiana{y}', [M((-.078+.0112*k, y*.1118, .590), (y*-14, 0, 0)) for k in range(6)]): s.caja('plastico_gris', (.0040, .0050, .024), rot=(0, 0, 28), b=.0008, dens=.6)
            s.pon(G.torno([(.060, .640), (.060, .6510), (.056, .6545), (.049, .6545), (.047, .6510), (.040, .6510), (.039, .6550), (.036, .6570), (.0, .6595)], 36), 'aluminio_negro', (.045, 0, 0))
            s.pon(G.anillo(.0435, .0042, 40, 8, .8), 'luz_azul_fuerte', (.045, 0, .6530)); s.cil('lente', .017, .003, (.045, 0, .6600), b=.001, lados=18)
            for y, g in ((-1, 0), (1, 180)): s.calca('plastico_blanco', 'bark', .082, .027, (.030, y*.1168, .588), (0, 0, g), eje='-y', dens=1.6, az=.5)
            # segunda pasada: tornillos de la carcasa, sensores y luces al frente, placa de datos
            ws = lambda x: next(a[1]+(c[1]-a[1])*(x-a[0])/(c[0]-a[0]) for a, c in zip(X, X[1:]) if a[0] <= x <= c[0])
            s.tornillos('tor_casco', [((x, y*(ws(x)+.0006), .5835), 'y' if y > 0 else '-y') for x in (-.165, -.115, .125, .165) for y in (-1, 1)], .0036, 'acero', .0018)
            s.pon(G.prisma(rrect(.030, .064, .010, 4), .012, .003), 'plastico_negro', (.213, 0, .5835), (0, 90, 0))
            for y in (-.020, .020): s.cil('lente', .0075, .004, (.2200, y, .5835), 'x', .001, 16); s.pon(G.anillo(.0082, .0009, 16, 5), 'acero', (.2205, y, .5835), eje='x')
            s.cil('luz_blanca', .0036, .003, (.2200, 0, .5835), 'x', .0006, 10)
            for y in (-1, 1): s.pon(G.torno([(0, .004), (.0070, .003), (.0085, 0)][::-1], 14), 'luz_blanca', (.199, y*.0585, .5935), (0, 0, y*48), 'x'); s.pon(G.anillo(.0092, .0013, 16, 5), 'plastico_negro', (.199, y*.0585, .5935), (0, 0, y*48), 'x')
            for y in (-.030, .030): s.tornillo((-.060, y, .6440), 'z', .0034, 'acero', .0016)
            with s.molde('ranura_tapa', [M((-.128+.0085*k, 0, .6410), (0, -4.5, 0)) for k in range(5)]): s.caja('hueco', (.0030, .060, .0014), b=0, dens=.5)
            # brazos: tubo de carbono, bisagra, cables y motor
            dg = math.hypot(BR, BR)
            with s.molde('brazo', [M((0, 0, 0), (0, 0, g)) for g in (45, 135, 225, 315)]):
                s.pon(G.cil(.0135, dg-.105, 0, 14), 'carbono', ((dg+.105)/2, 0, .565), eje='x')
                s.pon(G.prisma(rrect(.080, .040, .010, 3), .040, .004), 'aluminio_negro', (.128, 0, .563)); s.cil('acero', .0085, .050, (.146, 0, .563), b=.0015, lados=12); s.cil('plastico_naranja', .012, .010, (.146, 0, .592), b=.003, lados=14)
                s.pon(G.torno([(.0165, -.012), (.0185, -.010), (.0185, .010), (.0165, .012)], 14), 'aluminio_negro', (.190, 0, .565), eje='x')
                s.pon(G.torno([(.0143, -.02), (.0143, .02)], 14), 'pintura_amarilla|peligro', (.300, 0, .565), eje='x', dens=1.3)
                s.tubo('cable_rojo', [(.095, .010, .582), (.170, .012, .583), (.260, .008, .5815), (.350, .009, .5815), (.395, .004, .578)], .0027, 5, 2); s.tubo('cable', [(.095, -.004, .584), (.175, .002, .5835), (.260, 0, .5835), (.350, -.001, .584), (.395, 0, .580)], .0027, 5, 2); s.tubo('cable_azul', [(.095, -.013, .582), (.170, -.009, .582), (.260, -.0085, .5815), (.350, -.009, .5815), (.395, -.004, .578)], .0027, 5, 2)
                for x in (.235, .345): s.pon(G.marco(rrect(.033, .036, .012, 3), .0016, .0050), 'plastico_negro', (x, 0, .5695), (0, 90, 0), dens=.7)
                with s.en((.232, 0, .5440)): s.caja('aluminio_negro', (.050, .028, .012), b=.0015); [s.caja('aluminio_negro', (.050, .0014, .008), (0, -.0112+.0045*k, -.0095), b=0, dens=.6) for k in range(6)]; s.pon(G.marco(rrect(.044, .030, .004, 2), .0014, .0050), 'plastico_negro', (0, 0, .010), (0, 90, 0), dens=.6)
                with s.molde('tor_motor', [M((dg+x, y, .5805)) for x in (-.020, .020) for y in (-.017, .017)]): s.tornillo((0, 0, 0), 'z', .0030, 'acero', .0018)
                s.pon(G.torno([(.0137, -.006), (.0150, -.005), (.0150, .005), (.0137, .006)], 14), 'plastico_naranja', (.268, 0, .565), eje='x'); s.tornillo((.190, -.0186, .565), '-y', .0040, 'acero', .0030)
                # motor sin escobillas: base, bobinas de cobre a la vista y campana con ventanas
                s.pon(G.prisma(rrect(.052, .046, .014, 3), .030, .003), 'aluminio_negro', (dg, 0, .565)); s.pon(G.torno([(.0, .578), (.0290, .578), (.0300, .580), (.0300, .586), (.022, .589)], 26), 'aluminio', (dg, 0, 0)); s.cil('hueco', .0170, .014, (dg, 0, .594), b=0, lados=12); s.pon(G.torno([(.0285, .5905), (.0285, .5925)], 20), 'cobre', (dg, 0, 0))
                with s.molde('bobina', [M((dg, 0, .5945), (0, 0, 30*k)) for k in range(12)]): s.caja('cobre', (.0110, .0088, .0125), (.0215, 0, 0), b=.0022, dens=.8)
                s.pon(G.torno([(.0245, .599), (.0315, .599), (.0320, .601), (.0320, .622), (.0300, .6265), (.0190, .6290), (.0180, .6330), (.0080, .6330), (.0080, .652), (0, .652)], 26), 'aluminio_negro', (dg, 0, 0))
                with s.molde('ventana', [M((dg, 0, .6278), (0, 0, 45*k)) for k in range(8)]): s.caja('hueco', (.0080, .0062, .0030), (.0245, 0, 0), b=0, dens=.5)
                s.cil('plastico_gris', .010, .008, (dg, 0, .546), b=.002, lados=12)
            for x in (-1, 1):
                for y in (-1, 1): s.pon(G.esfera(.0085, 12, 6, (1, 1, .75)), 'luz_verde' if x > 0 else 'luz_roja', (x*BR, y*BR, .5415))
            # tren de aterrizaje
            for y in (-1, 1):
                for x in (-.125, .125): s.tubo('aluminio_negro', [(x*.72, y*.082, .530), (x*.80, y*.110, .500), (x*1.05, y*.222, .080), (x*1.08, y*.232, .018)], .0085, 9, 3); s.pon(G.cil(.0125, .030, .002, 12), 'plastico_negro', (x*1.08, y*.2315, .030))
                s.tubo('aluminio_negro', [(-.225, y*.232, .030), (-.205, y*.232, .014), (.205, y*.232, .014), (.225, y*.232, .030)], .0080, 9, 1)
                for x in (-.175, .175): s.cil('espuma', .0145, .062, (x, y*.232, .0145), 'x', .003, 12)
                s.tubo('aluminio_negro', [(-.105, y*.168, .285), (.105, y*.168, .285)], .0055, 7)
            # cámara con estabilizador, sirena y antena
            s.cil('aluminio_negro', .022, .014, (.196, 0, .512), b=.003)
            with s.parte('camara', (.200, 0, .480)): s.tubo('aluminio_negro', [(.196, 0, .506), (.196, .036, .497), (.200, .038, .470)], .0058, 7, 3); s.pon(G.esfera(.030, 20, 12, (1.05, 1, 1)), 'plastico_gris', (.202, 0, .466)); s.cil('plastico_negro', .0205, .022, (.226, 0, .466), 'x', .003, 20); s.cil('lente', .0165, .003, (.2375, 0, .466), 'x', .001, 20); s.cil('plastico_negro', .010, .016, (.202, .0335, .466), 'y', .002, 12)
            s.pon(G.torno([(.012, -.040), (.0145, -.036), (.0150, -.012), (.0190, .002), (.0290, .020), (.0470, .036), (.0500, .037), (.0500, .034), (.0450, .032), (.0260, .016), (.0120, -.006), (0, -.008)], 24), 'pintura_roja', (.085, -.118, .478), (0, 18, -38), eje='x'); s.tubo('aluminio', [(.074, -.105, .505), (.072, -.108, .490)], .0045, 6)
            s.cil('aluminio', .0038, .055, (-.060, .055, .660), lados=8); s.pon(G.torno([(0, 0), (.019, 0), (.0205, .003), (.0205, .008), (.0165, .0125), (0, .0145)], 20), 'plastico_blanco', (-.060, .055, .687))
            for y in (-.045, .045): s.tubo('cable', [(-.190, y*.7, .600), (-.232, y, .625), (-.258, y*1.25, .672)], .0028, 6, 3); s.cil('goma', .0045, .012, (-.198, y*.75, .606), 'x', .001, 8)
            # batería con cinta y cables
            s.pon(G.prisma(rrect(.160, .078, .010, 3), .044, .005), 'plastico_azul', (-.028, 0, .478)); s.calca('plastico_azul', 'lipo', .070, .035, (-.030, -.0397, .478), eje='-y', dens=1.5)
            for x in (-.075, .022): s.pon(G.marco(rrect(.050, .083, .010, 3), .0018, .018), 'correa_negra', (x, 0, .4795), (0, 90, 0))
            s.tubo('cable_rojo', [(-.106, .014, .482), (-.136, .018, .490), (-.140, .022, .515), (-.120, .024, .530)], .0036, 6, 3); s.tubo('cable', [(-.106, -.002, .482), (-.140, .004, .487), (-.147, .010, .515), (-.122, .012, .531)], .0036, 6, 3)
            # charola con las cinco cajas de armadura, correas de trinquete
            with s.parte('carga', (0, 0, .063)): s.carga()
            for y in (-1, 1):
                for x in (-.125, .125): s.pon(G.torno([(.0088, -.010), (.0112, -.009), (.0112, .009), (.0088, .010)], 12), 'aluminio', (x*.925, y*.168, .285), (y*-14, 0, 0)); s.tornillo((x*.925+(.0112 if x > 0 else -.0112), y*.168, .285), 'x' if x > 0 else '-x', .0032, 'cromo', .0026)
            for x in (-.105, .105):
                for y in (-.108, .108): s.cil('acero', .0036, .420, (x*1.38, y*1.16, .289), lados=7); s.cil('aluminio', .0075, .010, (x*1.38, y*1.16, .088), b=.001, lados=8)
            for y in (-.1253, .1253): s.caja('aluminio_negro', (.315, .012, .006), (0, y, .4990), b=.0015)
            for x in (-.1449, .1449): s.caja('aluminio_negro', (.012, .262, .006), (x, 0, .4990), b=.0015)
        with s.molde('helice', {f'helice_{k}': Matrix.Identity(4) for k in range(4)}):
            s.pon(G.torno([(0, -.010), (.0120, -.010), (.0125, -.008), (.0125, .004), (.0105, .007), (.0075, .0085), (.0070, .014), (0, .016)], 16), 'aluminio')
            for g in (0, 180):
                def pala(r0, r1, n):
                    o = []
                    for i in range(n+1):
                        t = r0+(r1-r0)*i/n; f = t/.1757; c = .0125+.021*math.sin(math.pi*min(1, max(0, (f-.05)/.62))**.8) if f < .6 else .0335-.0185*((f-.6)/.4)**1.6
                        a = math.radians(24-17*f); e = .0034*(1-.65*f)+.0006; P = [(-.42, 0), (-.30, .8), (.02, 1), (.36, .45), (.58, 0), (.34, -.25), (.0, -.35), (-.30, -.45)]
                        o.append([(t, c*(x*math.cos(a)-0)-e*y*math.sin(a), c*x*math.sin(a)+e*y*math.cos(a)) for x, y in P])
                    return o
                s.pon(G.loft(pala(.009, .150, 8)), 'carbono', (0, 0, -.001), (0, 0, g), ang=50); s.pon(G.loft(pala(.150, .1757, 2)), 'plastico_amarillo', (0, 0, -.001), (0, 0, g), ang=50)
        for k, (x, y) in enumerate(((1, 1), (1, -1), (-1, 1), (-1, -1))): s.nodos[f'helice_{k}'] = Matrix.Translation((x*BR, y*BR, .6440)).translation
        with s.nodo('fx_halo', (.045, 0, .6625)): s.pon(G.placa(.155, .155), 'resplandor|halo')

    def carga(s):
        """charola con las cinco cajas de armadura y sus correas"""
        s.pon(G.prisma(rrect(.330, .270, .018, 3), .006, .0015), 'aluminio', (0, 0, .066))
        for y in (-1, 1): s.caja('aluminio', (.330, .004, .022), (0, y*.134, .076), b=.0012)
        with s.molde('placa', [M((dx, dy, .100+.0605*k), (0, 0, g)) for k, (dx, dy, g) in enumerate(((0, 0, 0), (.003, -.002, .9), (-.002, .002, -1.2), (.002, 0, .5), (-.001, -.002, -1.8)))]):
            s.pon(G.prisma(rrect(.305, .248, .020, 3), .029, .0045), 'plastico_negro', (0, 0, -.0145)); s.pon(G.prisma(rrect(.305, .248, .020, 3), .027, .0045), 'plastico_negro', (0, 0, .0150)); s.pon(G.marco(rrect(.302, .245, .019, 3), .003, .003), 'goma', (0, 0, .0008))
            for y in (-.07, .07): s.caja('acero', (.006, .032, .024), (.1530, y, .002), b=.0015); s.caja('aluminio_negro', (.005, .020, .012), (.1565, y, .006), b=.0012)
            s.tubo('plastico_gris', [(.1515, -.034, -.010), (.166, -.030, -.010), (.166, .030, -.010), (.1515, .034, -.010)], .0045, 6)
            with s.molde('esquina', [M((x*.1445, y*.116, z)) for x in (-1, 1) for y in (-1, 1) for z in (-.024, .025)]): s.caja('plastico_gris', (.022, .022, .0085), b=.0030, dens=.8)
            for k in (-1, 0, 1): s.caja('plastico_negro', (.150, .0060, .0030), (0, k*.050, .0292), b=.0010)
            s.calca('papel', 'caja', .118, .0265, (.010, -.1246, .0145), eje='-y', dens=1.7)
            for x in (-.115, .115): s.caja('plastico_negro', (.018, .252, .046), (x, 0, 0), b=.003)
        for x in (-.070, .078):
            s.pon(G.marco(rrect(.318, .262, .012, 3), .0020, .030), 'correa', (x, 0, .2215), (0, 90, 0)); s.caja('acero', (.042, .012, .034), (x, -.1365, .285), b=.002); s.caja('fierro', (.030, .010, .046), (x, -.1450, .292), (12, 0, 0), b=.002); s.cil('cromo', .0055, .040, (x, -.1465, .277), 'x', .001, 12); s.pon(G.torno([(.0090, -.003), (.0105, -.002), (.0105, .002), (.0090, .003)], 10), 'acero', (x-.0165, -.1465, .277), eje='x'); s.caja('correa', (.028, .0020, .070), (x+.002, -.1400, .238), (3, 0, 0), b=0)
        s.tornillos('hoyo_ch', [((x, y*.1362, .078), 'y' if y > 0 else '-y') for x in (-.145, -.105, -.035, .035, .105, .145) for y in (-1, 1)], .0042, 'acero_usado', .0020)
        s.pon(G.marco(rrect(.326, .266, .017, 3), .004, .010), 'aluminio', (0, 0, .073))


class Capsula(Objeto):
    """Dispensador de BARK: torre blanca con vitrina, tres dosis y faro."""
    nombre = 'capsula_medica'; u = 1.1

    def modelar(s):
        s.imagen('peligro', Le.rayas(2048, 40, paso=46)); s.imagen('titulo', Le.simple('CÁPSULA MÉDICA', 'b', (30, 62, 112, 255), 120).rotate(90, expand=True)); s.imagen('bark', Le.simple('BARK', 'b', (28, 30, 34, 255), 120))
        i, d = Le.lienzo(128, 128); d.rectangle((44, 8, 84, 120), fill=(24, 92, 178, 255)); d.rectangle((8, 44, 120, 84), fill=(24, 92, 178, 255)); s.imagen('cruz', i)
        i, d = Le.lienzo(256, 144, (3, 12, 24, 255)); Le.texto(d, (14, 24), 'BARK MED', 'm', 28, (120, 215, 255, 255), 'lm'); d.line((14, 44, 242, 44), fill=(40, 120, 190, 255), width=2); Le.texto(d, (14, 72), 'DOSIS 3/3', 'm', 34, (200, 240, 255, 255), 'lm'); [d.rectangle((14+44*k, 100, 48+44*k, 128), fill=(60, 180, 255, 255)) for k in range(3)]; Le.texto(d, (242, 116), '4 °C', 'm', 26, (120, 215, 255, 255), 'rm'); s.imagen('menu', i)
        s.imagen('aviso', Le.ficha(260, 170, ['1. Abre la puerta', '2. Toma una dosis', '3. Aplica en el brazo'], titulo='USO'))
        R = .345
        s.imagen('placa', Le.ficha(420, 260, ['MODELO  CM-3', 'SERIE  0412-B', '127 V  60 Hz  310 W', 'REFRIGERADO 2-8 °C', 'HECHO POR JOSH'], fondo=(196, 198, 200, 255), titulo='BARK MED', tcolor=(24, 40, 70, 255)))
        i, d = Le.lienzo(620, 120); Le.texto(d, (310, 36), 'USO DE EMERGENCIA', 'b', 50, (240, 240, 236, 255), ancho=600); Le.texto(d, (310, 90), 'TOMA SOLO UNA DOSIS', 'n', 36, (240, 240, 236, 255), ancho=600); s.imagen('vidrio', i)
        i, d = Le.lienzo(200, 180, (218, 158, 20, 255)); d.polygon([(100, 14), (186, 164), (14, 164)], fill=(18, 18, 18, 255)); d.polygon([(108, 50), (74, 108), (98, 108), (86, 152), (128, 92), (104, 92)], fill=(218, 158, 20, 255)); s.imagen('rayo', i)
        with s.nodo('cuerpo'):
            pol = lambda g, r_, z: ((r_*math.cos(math.radians(g)), r_*math.sin(math.radians(g)), z), (0, 0, g))
            s.remaches('rem_t', [M(*pol(g, R, z), 'x') for z in (.156, .572, .628, 1.272, 1.330, 1.574) for g in range(50, 311, 20) if not (z in (.156, .572) and g in (290,) )], .0060, 'acero')
            s.tornillos('tor_base', [M(*pol(g, .450, .1010), 'z') for g in range(15, 361, 30)], .0100, 'acero_usado', .0060)
            s.tornillos('tor_tapa', [M(*pol(g, R+.028, 1.624), 'x') for g in range(0, 360, 24)], .0060, 'acero', .0030)
            with s.en(*pol(-46, R, 1.450)):         # bocina
                s.pon(G.prisma(rrect(.110, .110, .016, 4), .016, .004), 'plastico_negro', (.002, 0, 0), (0, 90, 0))
                with s.molde('hoyo_b', [M((.0105, -.030+.015*a, -.030+.015*c), eje='x') for a in range(5) for c in range(5)]): s.cil('hueco', .0042, .001, b=0, lados=8, dens=.4)
            for z in (.300, .800, 1.150):
                for g in (150, 210): s.tornillo(tuple((R+.047)*v for v in (math.cos(math.radians(g)), math.sin(math.radians(g))))+(z,), '-x', .0060, 'acero', .004)
            s.calca_cil('papel', 'placa', R+.0010, 98, 118, .80, .872, dens=1.6); s.calca_cil('papel', 'rayo', R+.0072, 66, 78, .36, .425, dens=1.6)
            for y in (-1, 1): s.tubo('acero', [(0, y*.215, 1.830), (0, y*.222, 1.895), (0, y*.180, 1.915), (0, y*.150, 1.880)], .0085, 8, 3); s.cil('aluminio_negro', .020, .012, (0, y*.215, 1.838), b=.003, lados=14)
            s.pon(G.prisma(rrect(.120, .300, .014, 3), .010, .003), 'acero', (.390, 0, .592)); s.pon(G.marco(rrect(.120, .300, .014, 3), .005, .016), 'acero', (.390, 0, .600)); s.tornillos('tor_v', [((.367, y, z), 'x') for y in (-.223, .223) for z in (.640, .830, 1.070, 1.260)], .0055, 'acero', .003)
            s.pon(G.torno([(.0125, -.012), (.0165, -.010), (.0165, .010), (.0125, .012)], 12), 'acero', (-.352, .018, .152), eje='x'); s.pon(G.torno([(.0225, -.008), (.0255, -.006), (.0255, .006), (.0225, .008)], 14), 'acero', (-.402, .118, .141), (0, 50, 0), 'x')
            # base con patas niveladoras
            s.pon(G.torno([(0, .050), (.500, .050), (.512, .058), (.512, .082), (.500, .092), (.405, .108), (.395, .116), (.395, .128), (0, .128)], 48), 'pintura_gris'); s.pon(G.torno([(.4965, .0935), (.4085, .1085)], 48), 'pintura_amarilla|peligro', (0, 0, .0004), dens=1.2)
            with s.molde('pata', [M((0, 0, 0), (0, 0, 60*k+30)) for k in range(6)]): s.pon(G.prisma(rrect(.110, .090, .020, 3), .022, .005), 'aluminio_negro', (.490, 0, .066)); s.cil('acero', .011, .070, (.505, 0, .050), lados=10); s.cil('goma', .034, .018, (.505, 0, .009), b=.004, lados=16); s.pon(G.prisma([(.020*math.cos(math.radians(60*k)), .020*math.sin(math.radians(60*k))) for k in range(6)], .012, .002), 'acero', (.505, 0, .083))
            # torre por tramos, con junta oscura entre tramo y tramo
            s.pon(G.torno([(.352, .128), (R, .136), (R, .590), (R-.008, .598)], 44), 'pintura_blanca'); s.pon(G.torno([(R-.008, 1.302), (R, 1.310), (R, 1.590), (R-.012, 1.602)], 44), 'pintura_blanca'); s.pon(G.torno([(R-.008, .606), (R, .614), (R, 1.286), (R-.008, 1.294)], 36, 42, 318), 'pintura_blanca')
            for z in (.602, 1.298): s.pon(G.torno([(R-.014, z-.012), (R-.014, z+.012)], 44), 'goma')
            for z in (.590, 1.310): s.pon(G.torno([(R-.002, z-.007), (R+.006, z-.004), (R+.006, z+.004), (R-.002, z+.007)], 44), 'aluminio')
            # vitrina que sale al frente
            W, H, Z = .420, .640, .950; x0, x1 = .245, .366
            for y in (-1, 1): s.caja('aluminio_negro', (x1-x0, .026, H+.052), ((x0+x1)/2, y*(W/2+.013), Z), b=.005)
            for z in (-1, 1): s.caja('aluminio_negro', (x1-x0, W+.052, .026), ((x0+x1)/2, 0, Z+z*(H/2+.013)), b=.005)
            for y in (-1, 1): s.caja('plastico_gris', (.215, .012, H), (.165, y*(W/2-.004), Z), b=0)
            s.caja('acero', (.012, W, H), (.060, 0, Z), b=0); s.caja('acero', (.300, W, .012), (.205, 0, Z-H/2+.004), b=0); s.caja('plastico_gris', (.300, W, .012), (.205, 0, Z+H/2-.004), b=0)
            for y in (-1, 1): s.caja('luz_blanca', (.014, .010, H-.10), (.235, y*(W/2-.018), Z), b=.002); s.caja('aluminio', (.022, .006, H-.08), (.235, y*(W/2-.010), Z), b=.001)
            s.pon(G.marco(rrect(H+.012, W+.012, .016, 3), .008, .010), 'goma', (x1+.002, 0, Z), (0, 90, 0))
            # tres jeringas en su soporte
            for z in (-.165, .130): s.caja('aluminio_negro', (.034, .350, .026), (.150, 0, Z+z), b=.004); s.caja('plastico_blanco', (.052, .330, .010), (.170, 0, Z+z+.018), b=.002)
            for k, y in enumerate((-.112, 0, .112)): s.nodos[f'dosis_{k+1}'] = Vector((.172, y, Z))
            with s.molde('soporte', [M((.172, y, Z)) for y in (-.112, 0, .112)]):
                for z in (-.165, .130): s.pon(G.torno([(.0315, -.012), (.0350, -.010), (.0350, .010), (.0315, .012)], 14, 60, 300), 'acero', (0, 0, z), dens=.7)
            with s.molde('dosis', {f'dosis_{k}': Matrix.Identity(4) for k in (1, 2, 3)}):
                s.cil('vidrio', .0300, .250, (0, 0, -.005), b=.004, lados=16); s.cil('suero_milagro', .0252, .190, (0, 0, -.030), b=.002, lados=14); s.cil('goma', .0252, .022, (0, 0, .076), b=.003, lados=14); s.cil('plastico_blanco', .0075, .120, (0, 0, .145), lados=8); s.cil('plastico_blanco', .0300, .010, (0, 0, .207), b=.003, lados=16)
                s.pon(G.prisma(rrect(.052, .094, .016, 3), .010, .003), 'plastico_blanco', (0, 0, .120)); s.pon(G.torno([(.030, -.128), (.030, -.140), (.012, -.150), (.009, -.180), (0, -.180)][::-1], 14), 'plastico_azul'); s.cil('cromo', .0022, .060, (0, 0, -.208), lados=6)
            # pantalla y botones arriba
            s.pon(G.prisma(rrect(.170, .330, .018, 3), .050, .006), 'plastico_negro', (R-.004, 0, 1.450), (0, 90, 0)); s.pon(G.placa(.226, .128), 'pantalla|menu', (R+.0222, -.035, 1.450), (90, 0, 90)); s.cil('plastico_naranja', .020, .016, (R+.026, .125, 1.482), 'x', .004, 18); s.cil('acero', .026, .006, (R+.022, .125, 1.482), 'x', .0015, 20)
            for z in (1.402, 1.424): s.cil('luz_verde' if z > 1.41 else 'luz_ambar', .0060, .006, (R+.022, .125, z), 'x', .001, 10)
            # cofre: tapa, aro de luz, domo
            s.pon(G.torno([(R-.012, 1.602), (R+.022, 1.604), (R+.028, 1.612), (R+.028, 1.636), (R+.018, 1.646), (R-.020, 1.648)], 48), 'aluminio_negro'); s.pon(G.torno([(R-.020, 1.648), (R-.010, 1.650), (R-.010, 1.676), (R-.020, 1.678)], 48), 'luz_azul_fuerte'); s.pon(G.torno([(R-.018, 1.678), (R+.012, 1.680), (R+.018, 1.688), (R+.010, 1.706), (.300, 1.772), (.210, 1.838), (.150, 1.862), (.140, 1.868), (0, 1.868)], 44), 'pintura_blanca')
            with s.molde('costilla', [M((0, 0, 0), (0, 0, 45*k+22.5)) for k in range(8)]): s.tubo('aluminio_negro', [(.340, 0, 1.712), (.300, 0, 1.776), (.212, 0, 1.842), (.158, 0, 1.866)], .009, 6, 2)
            s.pon(G.torno([(.145, 1.862), (.145, 1.884), (.135, 1.892), (0, 1.892)], 28), 'aluminio_negro')
            # costados: rejillas, registro atornillado, tubería y letreros
            def lado(g, z, **k): return M((R*math.cos(math.radians(g)), R*math.sin(math.radians(g)), z), (0, 0, g))
            with s.en(rot=(0, 0, -72)):
                s.caja('hueco', (.030, .172, .252), (R-.0140, 0, .330), b=0); s.pon(G.marco(rrect(.274, .194, .012, 3), .014, .040), 'aluminio', (R-.004, 0, .330), (0, 90, 0)); [s.tornillo((R+.0165, y, z), 'x', .0050, 'acero', .0025) for y in (-.097, .097) for z in (.200, .460)]
                with s.molde('persiana', [M((R+.006, 0, .222+.018*k), (0, 38, 0)) for k in range(13)]): s.caja('pintura_gris', (.018, .184, .0022), b=.0008)
                s.calca_cil('pintura_blanca', 'cruz', R+.0012, -9, 9, 1.130, 1.238); s.calca_cil('pintura_blanca', 'titulo', R+.0012, -7, 7, .640, 1.095)
            with s.en(rot=(0, 0, 72)):
                s.pon(G.torno([(R-.002, .185), (R+.006, .188), (R+.006, .532), (R-.002, .535)], 8, -22, 22), 'pintura_gris'); [s.tornillo(((R+.006)*math.cos(math.radians(g)), (R+.006)*math.sin(math.radians(g)), z), 'x', .008, 'acero', .004) for g in (-18, 18) for z in (.215, .505)]; s.calca_cil('pintura_blanca', 'aviso', R+.0012, -13, 13, 1.07, 1.172)
                for g in (-23, 23): s.caja('pintura_gris', (.008, .008, .346), ((R+.002)*math.cos(math.radians(g)), (R+.002)*math.sin(math.radians(g)), .360), (0, 0, g), b=.002)
            for g in (150, 210): c, q = math.cos(math.radians(g)), math.sin(math.radians(g)); s.tubo('acero', [((R+.035)*c, (R+.035)*q, .150), ((R+.035)*c, (R+.035)*q, 1.480), ((R+.030)*c, (R+.030)*q, 1.530), ((R-.020)*c, (R-.020)*q, 1.545)], .016, 10, 2); [s.caja('aluminio_negro', (.070, .050, .022), ((R+.012)*c, (R+.012)*q, z), (0, 0, g), b=.003) for z in (.30, .80, 1.25)]
            # cables al piso
            s.tubo('goma', [(-.360, .10, .150), (-.440, .13, .120), (-.560, .17, .030), (-.760, .12, .022), (-.900, .20, .022), (-1.100, .16, .022)], .022, 10, 4); s.tubo('cable', [(-.370, .02, .150), (-.450, .0, .110), (-.580, -.04, .016), (-.760, .03, .014), (-.930, -.02, .014), (-1.060, -.10, .014)], .013, 8, 4); s.cil('aluminio', .030, .060, (-1.085, .163, .0300), 'x', .004, 14)
            s.pon(G.torno([(.030, 0), (.034, .010), (.034, .036), (.026, .040)], 14), 'aluminio', (-.345, .095, .155), eje='-x')
        with s.nodo('puerta', (.370, -.220, .950)):
            s.pon(G.marco([(-.300, .423), (-.300, .017), (.300, .017), (.300, .423)], .034, .020), 'aluminio', (.012, 0, 0), (0, 90, 0)); s.caja('vidrio', (.006, .376, .570), (.011, .220, 0), b=0)
            for z in (-.24, .24): s.cil('acero', .011, .070, (.004, -.002, z), b=.002, lados=12)
            s.tubo('cromo', [(.020, .412, -.090), (.052, .412, -.082), (.052, .412, .082), (.020, .412, .090)], .0085, 9, 1); s.caja('luz_verde', (.004, .010, .024), (.0235, .423, .135), b=.001); s.pon(G.placa(.250, .0484), 'calcomania|vidrio', (.0148, .220, .235), (90, 0, 90)); s.pon(G.prisma(rrect(.060, .030, .005, 3), .010, .002), 'cromo', (.024, .423, -.150), (0, 90, 0)); s.cil('laton', .0070, .006, (.031, .423, -.150), 'x', .001, 14); s.caja('hueco', (.0006, .0016, .0080), (.0343, .423, -.150), b=0); s.tornillos('tor_p', [((.0225, y, z), 'x') for y in (.017, .423) for z in (-.300, .300)], .0050, 'acero', .0025)
        s.imagen('halo', Le.resplandor(128, .0, .42, fuerza=.80))
        with s.nodo('fx_destello', (0, 0, 1.945)):
            for g in (0, 60, 120): s.pon(G.placa(.44, .44), 'resplandor|halo', rot=(90, 0, g))
        with s.nodo('faro', (0, 0, 1.920)): s.pon(G.torno([(0, -.030), (.080, -.030), (.080, .006), (.066, .024), (.034, .034), (0, .036)], 24), 'luz_azul'); s.pon(G.torno([(.095, -.030), (.095, -.016), (.082, -.014)], 24), 'aluminio')
