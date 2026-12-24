"""Lo que deja la Colmena: el quiste que late y guarda una jeringa infectada."""
import math
from mathutils import Matrix, Vector, noise
import geometria as G
from geometria import M
from taller import Objeto


class Quiste(Objeto):
    nombre = 'quiste'; u = .8; tapadas = False        # la carne ya sale fundida: no hay nada escondido que quitar

    def modelar(s):
        r = s.r; tau = 2*math.pi
        def raiz(a, L, g, sem, sube=.0):
            """raíz que serpentea sobre el piso y se adelgaza"""
            p = []; x, y = .20*math.cos(a), .20*math.sin(a); n = 9; b = a
            for k in range(n+1):
                t = k/n; z = max(g*(1-t)*.62+.004, .150*(1-t*3.2)**2 if t < .31 else 0)+sube*math.sin(t*9)*.02*(1-t); p.append((x, y, z)); b += r.uniform(-.34, .34)+(a-b)*.25; x += L/n*math.cos(b); y += L/n*math.sin(b)
            return p, [max(.0125, g*(1-.86*(k/n)**.8)*r.uniform(.86, 1.14)) for k in range(n+1)]
        with s.nodo('raices'):
            bs = [G.esfera(.36, 24, 12, (1, 1, .26))]; bs[0].transform(Matrix.Translation((0, 0, .030))); rr = []
            for k in range(11):
                a = tau*k/11+r.uniform(-.18, .18); L = (1.12, .70, .95, .58, 1.22, .80, .66, 1.05, .62, .88, .74)[k]; g = r.uniform(.050, .078); p, q = raiz(a, L, g, k); rr.append((p, q)); bs.append(G.tubo(p, q, 9, 2))
                j = r.randint(3, 5); a2 = a+r.choice((-1, 1))*r.uniform(.6, 1.0); x, y, z = p[j]; m = 5; pp = [(x, y, z)]
                for i in range(1, m+1): x += L*.10*math.cos(a2); y += L*.10*math.sin(a2); a2 += r.uniform(-.3, .3); pp.append((x, y, max(.004, z*(1-i/m))))
                bs.append(G.tubo(pp, [max(.0120, q[j]*.72*(1-.82*i/m)) for i in range(m+1)], 7, 2))
            for k in range(26): a = r.uniform(0, tau); d = r.uniform(.18, .36); t = r.uniform(.020, .052); e = G.esfera(t, 10, 7, (1, 1, .75)); e.transform(Matrix.Translation((d*math.cos(a), d*math.sin(a), .085-.14*max(0, d-.20)))); bs.append(e)
            s.pon(G.fundir(bs, .0105, 9600, .012, 7, 4), 'carne', ang=180)
            with s.parte('huevos', (0, 0, .090)): s.huevos()
            for k in range(22): a = r.uniform(0, tau); d = r.uniform(.20, .36); L = r.uniform(.030, .062); s.pon(G.torno([(.0150, -.014), (.0100, L*.30), (.0045, L*.72), (0, L)], 8), 'hueso', (d*math.cos(a), d*math.sin(a), .085-.20*max(0, d-.24)), (0, r.uniform(20, 55), math.degrees(a)), ang=60)
        A, B = .300, .420
        def piel(a, f, h=0.0):
            """punto sobre el saco: a = vuelta, f de -1 (abajo) a 1 (arriba)"""
            t = math.pi/2*f; k = 1+.075*math.sin(3*a+1)*math.cos(t)+.045*math.sin(5*a+2.2+2*f); return Vector(((A*k+h)*math.cos(t)*math.cos(a), (A*k+h)*math.cos(t)*math.sin(a), .045+(B+h)*math.sin(t)))
        with s.nodo('saco', (0, 0, .550)):
            n, m = 34, 20; secs = [[piel(tau*i/n, -.93+1.76*j/m) for i in range(n)] for j in range(m+1)]; s.pon(G.loft(secs), 'membrana', ang=180)
            # costillas de carne que lo abrazan; al frente queda una ventana por donde se ve la jeringa
            bs = []; vent = -.80
            for k in range(9):
                a0 = vent+.62+(tau-1.24)*k/8; p, q = [], []
                for j in range(12): f = -1.02+2.00*j/11; a = a0+.20*math.sin(f*2.2+k)+.10*math.sin(f*5+k*2); p.append(piel(a, max(-1, min(.985, f)), .004)); q.append((.074-.040*(j/11))*(1+.20*math.sin(j*1.9+k))*(1.25 if j < 2 else 1))
                bs.append(G.tubo(p, q, 9, 2))
            for (f, a0, a1) in ((-.36, .3, 2.5), (.22, 1.6, 4.1), (-.08, 3.4, 5.4), (.58, .2, 6.0), (-.62, -.9, .5)): p = [piel(vent+.3+a0+(a1-a0)*j/8, f+.10*math.sin(j*1.3), 0) for j in range(9)]; bs.append(G.tubo(p, [.034*(1-.5*abs(j/8-.5)*2)*r.uniform(.8, 1.2)+.006 for j in range(9)], 8, 2))
            c = G.esfera(.125, 14, 9, (1, 1, .60)); c.transform(Matrix.Translation(piel(0, 1, -.015))); bs.append(c); c = G.esfera(.240, 18, 9, (1, 1, .55)); c.transform(Matrix.Translation((0, 0, -.385))); bs.append(c)
            for k in range(20): f = r.uniform(-.7, .9); a = r.uniform(vent+.7, vent+tau-.7); t = r.uniform(.016, .040); e = G.esfera(t, 9, 6); e.transform(Matrix.Translation(piel(a, f, .008))); bs.append(e)
            s.pon(G.fundir(bs, .0100, 9800, .010, 9, 3), 'carne', ang=180)
            for k in range(26):     # espinas de hueso que salen de las costillas
                f = r.uniform(-.72, .80); a = r.uniform(vent+.75, vent+tau-.75); p0 = piel(a, f, .010); nn = Vector((p0.x, p0.y, (p0.z-.045)*.55)).normalized(); L = r.uniform(.030, .070); s.pon(G.torno([(.0190, -.018), (.0120, L*.28), (.0052, L*.70), (0, L)], 8), 'hueso', p0, tuple(math.degrees(q) for q in (nn+Vector((0, 0, r.uniform(-.1, .5)))).to_track_quat('Z', 'Y').to_euler()), ang=60)
            for k in range(9):      # hilos de baba que cuelgan en la ventana
                a = vent+r.uniform(-.55, .55); f = r.uniform(.45, .85); p = piel(a, f, .006); L = r.uniform(.07, .20); s.tubo('vena', [p, p+Vector((0, 0, -L*.4))+Vector((p.x, p.y, 0))*.05, p+Vector((0, 0, -L))+Vector((p.x, p.y, 0))*.08], [.0055, .0022, .0038], 6, 3, ang=180)
            # venas sobre la ventana de membrana
            for k in range(8):
                f = -.72+.10*k; a = vent-.62+.05*k if k % 2 else vent+.62-.04*k; d = 1 if k % 2 else -1; p = [piel(a, f, .003)]
                for j in range(5): a += d*r.uniform(.10, .17); f += r.uniform(-.02, .17); p.append(piel(a, min(f, .9), .002))
                s.tubo('vena', p, [.0115*(1-.8*j/5) for j in range(6)], 6, 3, ang=180)
            # adentro: líquido que brilla y la jeringa clavada
            s.pon(G.loft([[Vector((.66*v.x, .66*v.y, -.31+.44*j/7)) for v in [piel(tau*i/18, -.80+1.45*j/7, 0) for i in range(18)]] for j in range(8)]), 'nucleo', ang=180)
            with s.parte('jeringa', (.176, -.181, .040)), s.en((.176, -.181, .040), (14, -12, -44), esc=(1.22, 1.22, 1.22)):
                s.cil('vidrio', .030, .170, b=.003, lados=18); s.cil('suero_infecto', .0255, .130, (0, 0, -.014), b=.002, lados=16); s.cil('plastico_gris', .0335, .016, (0, 0, .088), b=.003, lados=18); s.pon(G.torno([(0, -.118), (.006, -.118), (.012, -.104), (.033, -.096), (.0335, -.084), (.030, -.082)], 18), 'plastico_gris'); s.cil('plastico_gris', .0090, .070, (0, 0, .130), lados=10); s.cil('plastico_gris', .026, .008, (0, 0, .168), b=.002, lados=18); s.cil('goma', .0255, .018, (0, 0, .062), b=.002, lados=16)

    def huevos(s):
        r = s.r
        for a, d, t in ((.55, .33, .036), (1.0, .30, .022), (-.62, .31, .042), (-1.15, .33, .026), (2.4, .31, .038), (3.5, .33, .030), (-2.1, .30, .024)): s.pon(G.esfera(t, 14, 9, (1, 1, .85)), 'nucleo', (d*math.cos(a), d*math.sin(a), .098+t*.25))
        # racimos de huevecillos y espinas
        for a, d in ((.20, .34), (1.7, .33), (-1.55, .35), (2.95, .35), (4.0, .34)):
            for k in range(7): b = a+r.uniform(-.13, .13); q = d+r.uniform(-.04, .05); t = r.uniform(.009, .019); s.pon(G.esfera(t, 10, 7, (1, 1, .9)), 'nucleo', (q*math.cos(b), q*math.sin(b), .094-.42*max(0, q-.32)+t*.3))
