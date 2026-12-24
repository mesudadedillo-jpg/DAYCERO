"""python movimiento.py   →  animaciones.json

Las animaciones de los objetos, escritas como funciones del tiempo: cada clip devuelve, para el segundo t, cuánto se movió, giró o creció cada nodo
respecto a su pose quieta. Aquí se muestrean a 30 cuadros, se quitan las llaves que sobran y se guardan en coordenadas de glTF.

- Medidas en metros y grados, ejes de Blender: X al frente, Y a la izquierda, Z arriba.
- GRUPOS son nodos vacíos que mueven a varios a la vez; OCULTOS son efectos que solo aparecen dentro de un clip.
- Todos los clips empiezan y terminan igual (la página los repite). `util` marca hasta dónde llega la acción si se toca una sola vez (Roblox).
"""
import json, math, os
import numpy as np
from mathutils import Euler, Matrix, Quaternion, Vector

AQUI = os.path.dirname(os.path.abspath(__file__)); FPS = 30; NADA = 1e-4
CLIPS, GRUPOS, OCULTOS = {}, {}, {}
sen, pi = math.sin, math.pi


# ---- herramientas de tiempo
def lim(x, a=0., b=1.): return max(a, min(b, x))
def suave(x): x = lim(x); return x*x*x*(x*(6*x-15)+10)
def kf(t, *k):
    """llaves (tiempo, valor[, modo]): el modo dice cómo se llega a esa llave. s suave, l parejo, a acelera, d frena"""
    if t <= k[0][0]: return k[0][1]
    for a, b in zip(k, k[1:]):
        if t <= b[0]:
            u = (t-a[0])/max(1e-9, b[0]-a[0]); m = b[2] if len(b) > 2 else 's'; u = {'s': suave, 'l': lambda x: x, 'a': lambda x: x*x, 'd': lambda x: 1-(1-x)**2, 'q': lambda x: 1-(1-x)**4}[m](u)
            return a[1]+(b[1]-a[1])*u if not isinstance(a[1], tuple) else tuple(p+(q-p)*u for p, q in zip(a[1], b[1]))
    return k[-1][1]
def golpe(t, t0, amp=1., f=6., d=6.):
    """sacudida que se apaga sola"""
    return 0. if t < t0 else amp*math.exp(-d*(t-t0))*sen(2*pi*f*(t-t0))
def rebote(t, t0, amp=1., f=5., d=5.):
    """como golpe, pero siempre para el mismo lado (algo que pega contra su tope)"""
    return abs(golpe(t, t0, amp, f/2, d))
def llega(t, t0, dur, a, b, pasa=.06, f=2.2, d=4.5):
    """va de a hasta b, se pasa tantito y se acomoda: peso de verdad"""
    if t <= t0: return a
    u = (t-t0)/dur
    if u < 1: return a+(b-a)*(1+pasa)*(suave(u*.5+.0)*2 if u < 0 else (3*u*u-2*u**3))
    v = t-t0-dur; return b+(b-a)*pasa*math.exp(-d*v)*math.cos(2*pi*f*v)
def ruido(t, T, sem=0, n=5, bajo=1):
    """temblor que se repite cada T segundos"""
    r = np.random.default_rng(sem); return sum(sen(2*pi*(bajo+k)*t/T+r.uniform(0, 6.28))*r.uniform(.5, 1) for k in range(n))/n**.5
def entre(t, a, b, e=.12): return suave((t-a)/e)*(1-suave((t-b)/e))
def sale(x): return max(NADA, x)


def clip(obj, nombre, dur, util=None):
    def d(f): CLIPS.setdefault(obj, {})[nombre] = (dur, util or dur, f); return f
    return d


# ---- cámara de seguridad
def _cam(giro, baja, led=1., tz=0):
    g = math.radians(giro); dy = -.064*sen(g)+.012*(math.cos(g)-1); dx = -.064*(math.cos(g)-1)-.012*sen(g)       # el cable sigue a la cabeza
    return {'cabeza': dict(r=(0, baja, giro)), 'leds': dict(s=sale(led)), 'cable_cabeza': dict(r=(-math.degrees(dy/.119), math.degrees(dx/.119)+baja*.35, 0))}
GRUPOS['camara_seguridad'] = {'leds': 'cabeza'}

@clip('camara_seguridad', 'vigilar', 10)
def _(t):
    def motor(t0, dur, a, b):          # motor: arranca, va parejo y frena con un temblorcito
        if t < t0: return 0
        u = (t-t0)/dur
        if u >= 1: return b-a+golpe(t, t0+dur, .9 if b > a else -.9, 5, 9)
        e = .14; v = 1/(1-e); return (b-a)*(v*u*u/(2*e) if u < e else v*(u-e/2) if u < 1-e else 1-v*(1-u)**2/(2*e))
    g = motor(.5, 1.7, 0, 38)+motor(3.6, 3.0, 38, -38)+motor(8.0, 1.6, -38, 0); b = kf(t, (2.4, 0), (2.8, 6), (3.3, 6), (3.7, 1), (6.8, 1), (7.1, 7), (7.7, 7), (8.1, 0))+golpe(t, 2.8, .5, 7, 9)+golpe(t, 7.1, .5, 7, 9)
    return _cam(g, b, .35 if (t % 2.5) > 2.35 else 1)

@clip('camara_seguridad', 'detectar', 7, 4.6)
def _(t):
    g = kf(t, (0, -24), (1.0, -16), (1.0, -16))+(llega(t, 1.0, .26, 0, 48, .10, 4, 7))+kf(t, (1.9, 0), (3.6, -30), (4.6, -36), (5.1, -36), (6.8, -56)); b = llega(t, 1.04, .24, 0, 9, .15, 5, 8)-kf(t, (1.9, 0), (3.6, 3), (5.1, 3), (6.6, 9))
    if 1.9 < t < 4.6: g += 1.1*sen((t-1.9)*9)*entre(t, 2, 4.4, .3)*(.5+.5*sen(t*2.3))      # va corrigiendo mientras sigue a alguien
    return _cam(g, b, (1.35 if (t*6) % 1 < .5 else .25) if 1.05 < t < 2.4 else 1.25 if 2.4 < t < 4.8 else 1)

@clip('camara_seguridad', 'hackeada', 7, 5)
def _(t):
    tic = golpe(t, .5, 5, 9, 7)-golpe(t, .85, 7, 11, 8)+golpe(t, 1.15, 4, 12, 9); cae = kf(t, (1.35, 0), (1.72, 26, 'a'), (3.4, 26), (4.3, -4), (4.7, 2), (5.0, 0))+golpe(t, 1.72, -5, 3, 4)
    led = (0 if (t*13) % 1 < .5 else 1.2) if .5 < t < 1.35 else 0 if 1.35 <= t < 3.1 else (0 if (t*7) % 1 < .5 else 1) if 3.1 <= t < 3.9 else 1
    return _cam(tic+kf(t, (1.35, 0), (1.8, 9), (3.4, 9), (4.4, -10), (5.2, 0)), cae+tic*.25, led)


# ---- casilleros
@clip('lockers', 'abrir', 7.5, 3.2)
def _(t):
    p = -2.2*rebote(t, .30, 1, 9, 8)-2.6*rebote(t, .62, 1, 9, 8)+kf(t, (.95, 0), (1.15, -9, 'a'), (1.35, -11, 'd'))        # se atora y luego cede
    if t > 1.35: p = llega(t, 1.35, 1.15, -11, -104, .05, 1.1, 2.6)-1.1*sen(t*31)*entre(t, 1.5, 2.2, .2)
    if t > 5.0: p = kf(t, (5.0, -104), (5.25, -100), (5.80, 0, 'a'))-9*rebote(t, 5.80, 1, 3.6, 5.5)
    m = kf(t, (2.0, 0), (2.35, 7, 'a'), (5.2, 7), (5.75, 0))+golpe(t, 2.35, -1.6, 3, 5); gz = golpe(t, 5.80, 1, 7, 6)
    return {'puerta_102': dict(r=(0, 0, p)), 'mochila': dict(r=(0, m, 0)), 'chamarra': dict(r=(golpe(t, 1.5, 3, .9, .9)+golpe(t, 5.8, 4, 1.4, 2.4), golpe(t, 1.6, 4, .8, .8)*(1-suave((t-6.2)/1.2))+golpe(t, 5.8, 3, 1.1, 2.4), 0)),
            'puerta_101': dict(r=(0, 0, 3*golpe(t, .3, 1, 6, 6)+4.5*gz)), 'candado': dict(r=(golpe(t, .62, 9, 2.6, 2.6)+golpe(t, 5.80, 24, 2.6, 2.8)*(1-suave((t-7)/.5)), 0, 0)), 'conjunto': dict(t=(-.004*gz, 0, 0))}

@clip('lockers', 'golpes', 7, 4.2)
def _(t):
    G = ((.5, .8), (.74, 1), (.98, .7), (2.2, 1.3), (3.0, .9), (3.16, 1), (3.32, 1.1), (3.52, 1.5)); p = -sum(9*a*rebote(t, q, 1, 9, 9) for q, a in G); k = sum(golpe(t, q, a, 8, 7) for q, a in G)
    p += kf(t, (4.2, 0), (5.3, -17), (5.7, -17), (6.4, 0))-.8*sen(t*24)*entre(t, 4.3, 5.2, .3)                       # al final se abre sola, rechinando
    return {'puerta_102': dict(r=(0, 0, p)), 'puerta_101': dict(r=(0, 0, 3.2*k)), 'candado': dict(r=(sum(golpe(t, q, 17*a, 2.6, 2.6) for q, a in G)*(1-suave((t-6)/.8)), 0, 0)), 'mochila': dict(r=(0, .8*abs(k), 0)),
            'chamarra': dict(r=(2*k, 2*k, 0)), 'conjunto': dict(t=(-.0055*k, 0, 0), r=(0, -.22*k, 0))}
GRUPOS['lockers'] = {'conjunto': (0, 0, 0), **{n: 'conjunto' for n in ('cuerpo', 'puertas_fijas', 'puerta_101', 'puerta_102', 'candado', 'mochila', 'chamarra')}}


# ---- máquina de botanas
GRUPOS['expendedora'] = {'conjunto': (0, 0, 0), **{n: 'conjunto' for n in ('cuerpo', 'luz_titulo', 'luz_tubo', 'resorte_c3', 'producto_1', 'producto_2', 'producto_3', 'tecla_a', 'tecla_b', 'aviso', 'trampilla')}}
OCULTOS['expendedora'] = ['aviso']

@clip('expendedora', 'vender', 8.5, 5.6)
def _(t):
    tec = lambda q: dict(t=(-.0055*entre(t, q, q+.13, .06), 0, 0)); av = kf(t, (1.5, 0), (3.2, 1, 'l')); av = av*.7+.3*suave(av); dx = .12*av; T0 = 2.86; g = t-T0
    x, z, gi, s = min(dx, .036), 0., kf(t, (2.3, 0), (T0, 13, 'a')), 1.
    if g > 0:                            # cae pegada al vidrio
        z = -4.9*g*g; x = .036+.012*lim(g/.12); gi = 13+70*g
        if z < -.72: s = 0
    ap = T0+.52
    if t > ap:                           # aparece en la salida, empuja la trampilla; luego alguien la toma
        v = t-ap; x = kf(v, (0, .066), (.16, .122, 'd'), (1.75, .122), (2.5, .300)); z = kf(v, (0, -.905), (.16, -.930, 'a'), (1.75, -.930), (2.5, -.80))+.010*rebote(v, .16, 1, 5, 9); gi = kf(v, (0, 40), (.16, 74), (1.75, 74), (2.5, 20)); s = kf(v, (0, 1), (2.15, 1), (2.5, 0))
    f = kf(t, (ap-.03, 0), (ap+.10, -52, 'd'), (ap+.24, -40), (ap+1.75, -40), (ap+2.05, -58), (ap+2.45, 0, 'a'))-14*rebote(t, ap+2.45, 1, 3.2, 4.5); gol = golpe(t, T0+.40, 1, 9, 9)
    return {'tecla_a': tec(.45), 'tecla_b': tec(.95), 'aviso': dict(s=1. if 1.05 < t < 7.6 else NADA), 'resorte_c3': dict(r=(-720*av, 0, 0)), 'producto_1': dict(t=(x, 0, z), r=(0, gi, 0), s=sale(s)), 'producto_2': dict(t=(dx, 0, .0012*sen(av*50)), r=(0, 1.5*sen(av*40)*(av < 1), 0)),
            'producto_3': dict(t=(dx, 0, 0)), 'trampilla': dict(r=(0, f, 0)), 'conjunto': dict(t=(.0015*gol, 0, 0), r=(0, .10*gol, 0))}

@clip('expendedora', 'parpadear', 7)
def _(t):
    on = lambda P: not any(a <= t < b for a, b in P); A = on(((.6, .68), (.76, .80), (1.9, 1.97), (2.03, 2.16), (2.24, 2.28), (3.3, 4.5), (4.58, 4.66), (4.80, 4.86))); B = on(((.66, .72), (1.95, 2.2), (3.3, 4.75), (4.84, 4.92), (5.05, 5.1)))
    m = .0011*entre(t, 0, 3.25, .02)*(1 if t > .03 else 1)+.0011*entre(t, 5.2, 7.2, .3); tos = golpe(t, 3.3, 1, 7, 5)+.8*golpe(t, 5.2, 1, 7, 5)          # el compresor se apaga y vuelve a arrancar
    return {'luz_titulo': dict(s=1. if A else NADA), 'luz_tubo': dict(s=1. if B else NADA), 'conjunto': dict(t=(.004*tos, m*sen(2*pi*10*t), 0), r=(0, .28*tos, 0)), 'trampilla': dict(r=(0, -5*abs(tos), 0)), 'producto_1': dict(r=(0, 3*tos, 0)), 'producto_2': dict(r=(0, 2*tos, 0))}


# ---- extintor
GRUPOS['extintor_pared'] = {n: 'extintor' for n in ('tarjeta', 'palanca', 'manguera')}
OCULTOS['extintor_pared'] = [f'fx_polvo_{k}' for k in range(7)]

@clip('extintor_pared', 'abrir', 6.5, 2.6)
def _(t):
    p = 2.0*rebote(t, .30, 1, 9, 9)
    if t > .6: p = llega(t, .6, 1.15, 0, 112, .05, 1.2, 2.8)
    if t > 4.2: p = kf(t, (4.2, 112), (4.45, 108), (5.05, 0, 'a'))+8*rebote(t, 5.05, 1, 3.8, 6)
    b = golpe(t, 5.05, 1, 7, 7); w = golpe(t, .8, 16, 1.5, 1.3)*(1-suave((t-3.8)/1))+golpe(t, 5.05, 18, 1.8, 2.6)*(1-suave((t-6)/.5))
    return {'puerta': dict(r=(0, 0, p)), 'tarjeta': dict(r=(w, w*.4, w*.8)), 'extintor': dict(r=(1.2*b, .8*b, 0)), 'manguera': dict(r=(2*b, 0, 0))}

@clip('extintor_pared', 'usar', 11, 9.8)
def _(t):
    p = llega(t, .3, .9, 0, 118, .04, 1.3, 3.5)
    if t > 9.2: p = kf(t, (9.2, 118), (9.95, 0, 'a'))+7*rebote(t, 9.95, 1, 3.8, 6)
    k = kf(t, (1.2, 0), (2.4, 1), (7.6, 1), (8.9, 0)); al = .035*suave((t-1.0)/.4)*(1-suave((t-8.6)/.45)); br = kf(t, (2.35, 0), (2.95, 1), (7.1, 1), (7.6, 0)); ch = entre(t, 3.25, 6.55, .12); lado = 17*sen((t-3.3)*2*pi/1.65)*entre(t, 3.4, 6.4, .4)
    ex = dict(t=(.235*k, 0, al+.004*sen(t*3)*k-.003*ch), r=(.4*ruido(t, 11, 3, 6, 9)*ch, 4*k-3*ch, lado)); mg = dict(r=(4*ch*ruido(t, 11, 5, 6, 14), -82*br+golpe(t, 2.95, 6, 2.5, 4), 0))
    E = Matrix.Translation(Vector((-.016, .010, .034))+Vector(ex['t'])) @ giro(ex['r']); H = E @ Matrix.Translation((-.024, .004, .512)) @ giro(mg['r']); boca = H @ Vector((.034, .079, -.418)); dr = (H.to_3x3() @ Vector((.05, 0, -1))).normalized(); o = {}
    for i in range(7):                   # nubecitas en fila: nacen en la boca, crecen y se deshacen
        L = .80; v = (t-3.25-L*i/7) % L; u = v/L; viva = 3.25+L*i/7 <= t-v+1e-6 and t-v < 6.55; q = boca+dr*(-.005+.50*(1-(1-u)**1.15))+Vector((0, .02*sen(i*2+t), .05*u*u)); o[f'fx_polvo_{i}'] = dict(t=tuple(q-Vector((.40, 0, .30))), s=sale((.16+1.35*u**.75)*(1-suave((u-.70)/.30))) if viva else NADA, r=(0, 0, 0))
    return {'puerta': dict(r=(0, 0, p)), 'extintor': ex, 'manguera': mg, 'palanca': dict(r=(0, 10*entre(t, 3.12, 6.5, .10), 0)), 'tarjeta': dict(r=(golpe(t, 1.3, 14, 1.4, 1)*(1-suave((t-8)/1))+4*ch*sen(t*21), 0, 10*golpe(t, 8.9, 1, 1.8, 3)*(1-suave((t-10.4)/.5)))), **o}


# ---- barricada (la que se rompe viene de fisica.json)
PIEZAS_BAR = ['tabla_a', 'tabla_b', 'tabla_c', 'tabla_d', 'cadena', 'candado', 'butaca_c', 'butaca_d']
GRUPOS['barricada'] = {'conjunto': (-.20, .02, 0), 'cuerpo': 'conjunto', **{n: 'conjunto' for n in PIEZAS_BAR}}

def _embate(t, G):
    """la empujan desde el frente: se ladea hacia atrás y cada pieza brinca a su modo"""
    e = sum(a*math.exp(-5.5*(t-q))*sen(min(1, (t-q)/.07)*pi/2)*math.cos(2*pi*2.6*max(0, t-q-.07)) for q, a in G if t >= q); f = lambda fr, d, re=0.: sum(golpe(t, q+re, a, fr, d) for q, a in G)
    o = {'conjunto': dict(r=(.25*f(5, 6), -2.6*e, .5*f(3.5, 5)), t=(-.012*e, 0, 0))}
    for n, k, fr in (('a', 1, 8), ('b', 1.3, 9), ('c', 1.7, 7.5), ('d', 1.2, 10)): o['tabla_'+n] = dict(r=(.55*k*f(fr, 7, .03), .9*k*f(fr*1.1, 7, .02), .35*k*f(fr*.9, 6)), t=(.004*k*abs(f(fr, 7, .02)), 0, 0))
    o['butaca_c'] = dict(r=(1.5*f(3.6, 4, .05), 3.4*f(2.9, 3.6, .04), 1.2*f(3.1, 4, .06))); o['butaca_d'] = dict(r=(-1.7*f(3.3, 4, .04), 3.0*f(3.2, 3.6, .05), -1.4*f(2.8, 4, .05)))
    o['butaca_a'] = dict(t=(.006*f(5, 6, .03), 0, .010*abs(f(3, 6, .03))), r=(.6*f(5, 6, .03), 1.0*f(4, 6, .03), 0)); o['butaca_b'] = dict(r=(.8*f(4, 6, .05), 0, .5*f(4, 6, .05)))
    o['cadena'] = dict(r=(0, 6*f(2.1, 2.6, .02), 0)); o['candado'] = dict(r=(9*f(2.4, 2.4, .02), 14*f(2.6, 2.4, .04), 0))
    ro = 9*f(.9, 1.7, .06); o['bote'] = dict(r=(0, 0, .5*ro), t=(0, .0026*ro, 0)); o['rollo'] = dict(t=(0, 0, .010*abs(f(3, 7, .04))), r=(2*f(4, 7, .04), 0, 6*f(2, 5, .04)))
    for i in range(1, 5): o[f'hoja_{i}'] = dict(t=(0, 0, .012*abs(f(2, 4, .05+.02*i))), r=(3*f(2.2, 4, .05+.02*i), 0, 1.5*f(1.5, 3, .05)))
    o['libro_2'] = dict(r=(0, 0, 1.2*f(4, 7, .03))); return o

@clip('barricada', 'golpes', 6)
def _(t): return _embate(t, ((.4, .75), (1.35, .8), (1.62, 1.0), (2.9, .9), (3.15, 1.05), (3.42, 1.35)))

@clip('barricada', 'romper', 9, 5)
def _(t):
    F = fisica('barricada'); u = 1.15
    if t < u: return _embate(t, ((.25, .9), (.80, 1.1)))
    dur = (len(next(iter(F.values())))-1)/FPS; v = t-u if t < u+dur else dur; r = kf(t, (6.0, 1), (8.6, 0)); a = _embate(u, ((.25, .9), (.80, 1.1))); o = {}
    for n, P in F.items():               # al final se vuelve a armar, para poder verla otra vez
        i = min(len(P)-1, v*FPS*1.); j = int(i); A, B = P[j], P[min(j+1, len(P)-1)]; w = i-j; T = Vector(A[:3]).lerp(Vector(B[:3]), w); Q = Quaternion(A[3:]).slerp(Quaternion(B[3:]), w)
        if r < 1: T = T*r+Vector((0, 0, .10*sen(pi*r)*(1 if T.length > .08 else 0))); Q = Quaternion().slerp(Q, r)
        o[n] = dict(t=tuple(T), q=Q)
    if t < u+.12:                        # empalma la sacudida con la física
        m = suave((t-u)/.12); [o.__setitem__(n, dict(t=tuple(Vector(p.get('t', (0, 0, 0)))*(1-m)+Vector(o.get(n, {}).get('t', (0, 0, 0)))*m), q=giro(p.get('r', (0, 0, 0))).to_quaternion().slerp(o.get(n, {}).get('q', Quaternion()), m))) for n, p in a.items()]
    return o


# ---- trampa de piso
GRUPOS['trampa_piso'] = {'conjunto': (0, 0, 0), **{n: 'conjunto' for n in ('base', 'plato', 'quijada_a', 'quijada_b', 'muelle_a', 'muelle_b')}}

@clip('trampa_piso', 'cerrar', 6, 2.4)
def _(t):
    c = 1.02; pl = kf(t, (.86, 0), (c-.02, 1, 'a'), (3.4, 1), (4.0, 0)); q = 88*lim((t-c)/.075)**1.7-7*rebote(t, c+.075, 1, 11, 10)
    if t > 3.2:                          # la vuelven a armar a jalones, trabada en cada diente
        q = 88
        for i in range(5): q -= (88/5)*(suave((t-3.35-.42*i)/.24))-1.6*golpe(t, 3.35+.42*i+.24, 1, 5, 12)
        q = max(0, q)
    h = t-c-.075; b = golpe(t, c+.075, 1, 7, 6); salta = max(0, .95*h-4.9*h*h) if h > 0 else 0; h2 = h-.95/4.9; salta += max(0, .32*h2-4.9*h2*h2) if h2 > 0 else 0; mu = 10*suave(q/88); z = kf(t, (c, 0), (c+.3, 5, 'd'), (3.4, 5), (5.2, 0))
    return {'plato': dict(t=(0, 0, -.009*pl), r=(3*pl, -4*pl, 0)), 'quijada_a': dict(r=(q, 0, 0)), 'quijada_b': dict(r=(-q, 0, 0)), 'muelle_a': dict(r=(0, mu+2*b, 0)), 'muelle_b': dict(r=(0, -mu+2*b, 0)),
            'conjunto': dict(t=(0, 0, salta), r=(2.2*b, 3.2*b, z)), 'cadena': dict(r=(-5*rebote(t, c+.09, 1, 5, 6), 0, 1.6*golpe(t, c+.09, 1, 4, 4)))}

@clip('trampa_piso', 'forcejeo', 5)
def _(t):
    e = entre(t, .5, 1.5, .15)+entre(t, 2.4, 4.0, .15); j = e*abs(sen(2*pi*2*t)); n = lambda s: ruido(t, 5, s, 6, 6)*e; q = 88-6*j
    return {'plato': dict(t=(0, 0, -.009), r=(3, -4, 0)), 'quijada_a': dict(r=(q+1.5*n(1), 0, 0)), 'quijada_b': dict(r=(-q+1.5*n(1), 0, 0)), 'muelle_a': dict(r=(0, 10-2*j, 0)), 'muelle_b': dict(r=(0, -10+2*j, 0)),
            'conjunto': dict(t=(.010*n(2), -.014*j+.004*n(3), .008*j), r=(3.5*n(4), 3*n(5), 5+5*n(6))), 'cadena': dict(r=(-2.5*j, 0, 1.4*n(7)))}


# ---- quiste
GRUPOS['quiste'] = {'jeringa': 'saco'}
def lat(x, T=1.2):
    """dos golpes, como un corazón: uno fuerte y otro más corto"""
    x = x % T; return sum(a*math.exp(-((x-c)/w)**2) for c, a, w in ((.14, 1, .075), (.42, .55, .09), (.14+T, 1, .075), (.42-T, .55, .09)))

@clip('quiste', 'latir', 2.4)
def _(t):
    b, r, h = lat(t), lat(t-.10), lat(t-.17); return {'saco': dict(s=(1+.085*b, 1+.085*b, 1-.035*b+.040*lat(t-.07)), r=(.5*sen(2*pi*t/2.4), 0, .8*b)), 'raices': dict(s=(1+.014*r, 1+.014*r, 1+.110*r)), 'huevos': dict(s=(1+.030*h, 1+.030*h, 1+.13*h)), 'jeringa': dict(t=(0, 0, .010*sen(2*pi*t/2.4)), r=(3*sen(2*pi*t/2.4+1), 2.5*b, 0))}

@clip('quiste', 'alterado', 6)
def _(t):
    e = kf(t, (0, 0), (3.6, 1), (4.1, 1), (4.7, 0, 'd')); f = sum(math.exp(-((t-c)/.06)**2) for c in (.3, 1.0, 1.6, 2.1, 2.5, 2.82, 3.08, 3.30, 3.50, 3.68, 3.86, 4.04)); n = lambda s: ruido(t, 6, s, 6, 26)*e**2
    s = 1+.060*f*(.6+.4*e)+.085*e; return {'saco': dict(s=(s, s, 1+.05*e-.02*f), r=(1.7*n(1), 1.7*n(2), 2*f*e+3*e)), 'raices': dict(s=(1+.012*f+.012*e, 1+.012*f+.012*e, 1+.10*f+.18*e)), 'huevos': dict(s=(1+.03*f, 1+.03*f, 1+.12*f+.25*e)), 'jeringa': dict(t=(.006*n(3), .006*n(4), .02*e), r=(5*n(5), 5*n(6), 0))}


# ---- maletín de BARK
OCULTOS['maletin_bark'] = [f'fx_onda_{k}' for k in (1, 2, 3)]
def _leds(*v): return {f'led_{k+1}': dict(s=sale(x)) for k, x in enumerate(v)}

@clip('maletin_bark', 'pensar', 3.2)
def _(t):
    b = lat(t, 1.6); r = .5-.5*math.cos(2*pi*t/3.2); k = int(t/.4) % 4
    return {'anillo': dict(s=(1+.055*b+.012*r,)*2+(1+.30*b,)), 'fx_halo': dict(s=1.05+.62*b+.10*r), 'ventilador': dict(r=(0, 3*360*t/3.2, 0)), **_leds(*[1.25 if i == (k if k < 3 else 1) else .55 for i in range(3)], 1 if t % .8 < .4 else .3)}

SILABAS = ((.25, .9), (.43, .6), (.66, 1), (.86, .5), (1.30, .8), (1.48, 1), (1.68, .6), (1.86, .9), (2.10, .5), (2.75, 1), (2.95, .7), (3.20, 1.1), (3.45, .5))
@clip('maletin_bark', 'hablar', 4.6)
def _(t):
    v = sum(a*math.exp(-((t-c)/(.055 if t < c else .095))**2) for c, a in SILABAS); o = {}
    for k in range(3):
        q = [c for c, a in SILABAS if a >= .9][k::3]; u = min([(t-c)/.62 for c in q if t >= c] or [2]); o[f'fx_onda_{k+1}'] = dict(s=.80+1.15*(1-(1-u)**2) if u < 1 else NADA)
    return {'anillo': dict(s=(1+.075*v, 1+.075*v, 1+.55*v)), 'fx_halo': dict(s=1+.95*v), 'ventilador': dict(r=(0, 6*360*t/4.6, 0)), **_leds(*[1.2 if v > h else NADA for h in (.12, .45, .80)], 1), **o}

@clip('maletin_bark', 'encender', 6.4, 3)
def _(t):
    v = kf(t, (.9, 0), (2.4, 1), (5.0, 1), (6.2, 0)); n = 8*360*(max(0, min(t, 2.4)-.9)**2/3+max(0, min(t, 5)-2.4)+max(0, 1.2-max(0, 1.2-(t-5)/1.0))*(t > 5)*.5)/5; f = kf(t, (1.5, NADA), (1.95, 1.09, 'd'), (2.15, .985), (2.35, 1), (5.1, 1), (5.45, NADA, 'a'))
    on = lambda c, i: 1 if c <= t < 5.75-.12*i else NADA; pi_ = rebote(t, 1.95, 1, 9, 9)
    return {'anillo': dict(s=sale(f)), 'fx_halo': dict(s=sale(kf(t, (1.5, 0), (1.98, 2.0, 'd'), (2.6, 1.05), (3.4, 1.35), (4.2, 1.05), (5.1, 1.1), (5.4, 0)))), 'ventilador': dict(r=(0, round(n/51.43)*51.43 if t >= 6.3 else n, 0)), 'conjunto': dict(t=(0, 0, .0012*pi_)), **_leds(on(.4, 0), on(.75, 1), on(1.1, 2), 1 if (t % .5 < .25 and t < 2) or 2 <= t < 5.4 else NADA)}
GRUPOS['maletin_bark'] = {'conjunto': (0, 0, 0), **{n: 'conjunto' for n in ('cuerpo', 'anillo', 'fx_halo', 'ventilador', 'rueda_1', 'rueda_2', 'rueda_3', 'broche_a', 'broche_b', 'led_1', 'led_2', 'led_3', 'led_4', 'fx_onda_1', 'fx_onda_2', 'fx_onda_3')}}

@clip('maletin_bark', 'seguros', 6.5, 3.4)
def _(t):
    def rueda(t0, n, t1):                # avanza número por número, con su clic
        return 36*(sum(suave((t-t0-.13*i)/.09) for i in range(abs(n)))*(1 if n > 0 else -1)-n*suave((t-t1)/.5))
    br = lambda q: kf(t, (q, 0), (q+.13, -118, 'a'), (5.0, -104), (5.0, -104), (5.22, 0, 'a'))+(golpe(t, q+.13, -13, 5, 6) if t < 5 else -8*rebote(t, 5.22, 1, 8, 11)); b = golpe(t, 2.45, 1, 9, 9)+golpe(t, 2.70, 1, 9, 9)+golpe(t, 5.22, 1, 9, 9)
    return {'rueda_1': dict(r=(0, rueda(.3, 4, 5.5), 0)), 'rueda_2': dict(r=(0, rueda(.95, -3, 5.6), 0)), 'rueda_3': dict(r=(0, rueda(1.5, 5, 5.7), 0)), 'broche_a': dict(r=(0, br(2.45), 0)), 'broche_b': dict(r=(0, br(2.70), 0)), 'conjunto': dict(t=(0, 0, .0010*abs(b)), r=(0, .12*b, 0)),
            'anillo': dict(s=1+.05*entre(t, 2.75, 3.1, .2)), 'fx_halo': dict(s=1+.5*entre(t, 2.75, 3.1, .2)), 'ventilador': dict(r=(0, 4*360*t/6.5, 0))}


# ---- dron
HEL = [f'helice_{k}' for k in range(4)]; GRUPOS['dron_mensajero'] = {'vuelo': (0, 0, .56), **{n: 'vuelo' for n in ['cuerpo', 'camara', 'carga', 'fx_halo']+HEL}}
def _hel(vueltas): return {n: dict(r=(0, 0, (1 if k in (0, 3) else -1)*360*vueltas)) for k, n in enumerate(HEL)}

@clip('dron_mensajero', 'volar', 6)
def _(t):
    w = 2*pi*t/6; x, y = .045*sen(w), .035*sen(2*w+.6); vx, vy = -.045*sen(w), -.14*sen(2*w+.6); z = .16+.022*sen(2*w)+.008*sen(3*w+1); r = (-vy*17+.5*ruido(t, 6, 1, 4, 5), vx*60+.5*ruido(t, 6, 2, 4, 5), 2.5*sen(w+.8))
    return {'vuelo': dict(t=(x, y, z), r=r), 'camara': dict(r=(-r[0], -r[1]+kf(t, (0, 0), (1.2, 0), (1.8, 14), (3.4, 14), (4.0, 0)), 22*sen(w))), 'fx_halo': dict(s=1.1+.30*lat(t, 1.5)), **_hel(12*t)}

@clip('dron_mensajero', 'entregar', 10, 5.2)
def _(t):
    z = kf(t, (0, .22), (.6, .22), (2.2, .012), (2.45, 0, 'a'), (3.5, 0), (3.62, .02, 'a'), (4.7, .46), (6.1, .46), (7.5, .012), (7.75, 0, 'a'), (8.5, 0), (9.8, .22))+.010*sen(2*pi*t/2.5)*(1-entre(t, 1.9, 3.5, .5))*(1-entre(t, 7.2, 8.5, .5))*suave(t/.4)*(1-suave((t-9.6)/.4))
    cae = kf(t, (2.85, 0), (2.96, -.060, 'a'), (8.05, -.060), (8.40, 0))+.010*rebote(t, 2.96, 1, 7, 10)*(t < 5); sola = 2.85 < t < 8.05; lig = entre(t, 3.6, 7.0, .5); r = (1.2*ruido(t, 10, 4, 5, 8)*lig+1.6*golpe(t, 2.45, 1, 4, 6)+1.2*golpe(t, 7.75, 1, 4, 6), 7*golpe(t, 3.6, 1, .8, 1.6)*(t < 6.5)-3*entre(t, 6.2, 7.0, .3), 20*entre(t, 4.4, 6.0, .7))
    vu = dict(t=(0, 0, z), r=r if not (2.45 < t < 3.5 or 7.75 < t < 8.5) else (r[0]*.4, 0, 0)); ca = dict(t=(0, 0, cae))
    if sola: ca = respecto(vu, (0, 0, .56), (0, 0, .063), (0, 0, cae))           # la carga se queda en el piso aunque el dron se vaya
    vel = lambda x: 12*(1-.45*entre(x, 2.3, 3.2, .3)-.45*entre(x, 7.6, 8.3, .3)); n, tot = _vueltas(vel, t), _vueltas(vel, 10)
    return {'vuelo': vu, 'carga': ca, 'camara': dict(r=(0, kf(t, (.5, 0), (1.1, 38), (3.4, 38), (4.6, 20), (5.2, 0), (6.0, 38), (8.4, 38), (9.6, 0)), 0)), 'fx_halo': dict(s=1.1+.8*entre(t, 2.8, 3.1, .15)+.8*entre(t, 8.1, 8.4, .15)), **_hel(n*round(tot*2)/2/tot)}
_tot = []
def _vueltas(vel, t):
    """cuántas vueltas lleva la hélice en t, si vel dice las vueltas por segundo"""
    if not _tot: _tot.extend(np.concatenate([[0], np.cumsum([vel(i/300)/300 for i in range(3000)])]))
    return _tot[min(3000, round(t*300))]

@clip('dron_mensajero', 'derribado', 9, 4.6)
def _(t):
    F = fisica('dron_mensajero')['vuelo']; h = .9; f = lambda x: tuple(F[min(len(F)-1, int(x))][:3]); y0 = F[0]
    if t < h: P = (Vector((0, 0, .42+.012*sen(t*4)*(1-t/h))), Quaternion()); rot = 12*t
    else:
        i = min(len(F)-1, (t-h)*FPS); j = int(i); A, B = F[j], F[min(j+1, len(F)-1)]; P = (Vector(A[:3]).lerp(Vector(B[:3]), i-j), Quaternion(A[3:]).slerp(Quaternion(B[3:]), i-j)); rot = 12*h+12*(1-math.exp(-1.3*(t-h)))/1.3
    if t > 6.2:                          # vuelve a levantarse para repetir
        r = kf(t, (6.2, 0), (8.4, 1)); P = (P[0].lerp(Vector((0, 0, .42)), r)+Vector((0, 0, .16*sen(pi*r))), P[1].slerp(Quaternion(), suave(r*1.15)))
        b = 12*h+12*(1-math.exp(-1.3*(6.2-h)))/1.3; v = t-6.2; rot = b+12*(v*v/2.4 if v < 1.2 else v-.6)
    tot = 12*h+12*(1-math.exp(-1.3*(6.2-h)))/1.3+12*(2.8-.6); rot *= round(tot*2)/2/tot; H = _hel(rot); ro = suave((t-h)/.02)*(1-suave((t-6.0)/.3))
    if t >= h: q = 4 if t < 6.2 else max(0, 4-(t-6.2)*2); H['helice_0'] = dict(r=(0, 0, 360*(12*h)*round(tot*2)/2/tot+170*(1-math.exp(-3*(t-h)))+(360*round(tot*2)/2-(360*12*h*round(tot*2)/2/tot+170))*suave((t-6.2)/2.6)))      # esa hélice se traba con el golpe
    return {'vuelo': dict(t=tuple(P[0]), q=P[1]), 'camara': dict(r=(0, kf(t, (h, 0), (1.6, 40, 'a'), (6.4, 40), (8, 0))+golpe(t, 1.6, 12, 2.4, 2), golpe(t, h, 20, 3, 2)*(1-suave((t-6)/.5)))), 'fx_halo': dict(s=sale((1.1 if t < h or t > 7.6 else 0) if not (h <= t < 2.2) else (1.6 if (t*11) % 1 < .5 else 0))), **H}


# ---- cápsula médica
OCULTOS['capsula_medica'] = ['fx_destello']
def _puerta(t, a, c):
    p = -1.5*rebote(t, a-.22, 1, 9, 10)
    if t > a: p = llega(t, a, 1.0, 0, -106, .045, 1.2, 3)
    if t > c: p = kf(t, (c, -106), (c+.3, -101), (c+1.05, -3, 'a'), (c+1.35, 0, 'd'))         # freno al final: el empaque la jala
    return p
def _faro(t, T, k=1.): b = lat(t, T); return {'faro': dict(s=(1+.06*b, 1+.06*b, 1+.10*b)), 'fx_destello': dict(s=.55+k*b, r=(0, 0, 0))}

@clip('capsula_medica', 'abrir', 6, 2.2)
def _(t): p = _puerta(t, .6, 4.0); return {'puerta': dict(r=(0, 0, p)), **{f'dosis_{k}': dict(r=(0, golpe(t, 5.05, 1.2, 6, 7), 0)) for k in (1, 2, 3)}, **_faro(t, 1.5, .5)}

@clip('capsula_medica', 'dispensar', 9.5, 7.4)
def _(t):
    k = kf(t, (1.7, 0), (2.9, 1), (6.0, 1), (7.1, 0)); al = kf(t, (2.5, 0), (3.2, 1), (5.7, 1), (6.4, 0)); fl = al*.010*sen((t-3)*2.6)
    return {'puerta': dict(r=(0, 0, _puerta(t, .6, 7.4))), 'dosis_2': dict(t=(.335*k, 0, .030*suave((t-1.55)/.3)*(1-suave((t-7.05)/.25))+.035*al+fl), r=(0, 0, 360*kf(t, (3.0, 0), (5.8, 1)))), 'dosis_1': dict(r=(0, golpe(t, 8.45, 1.2, 6, 7), 0)), 'dosis_3': dict(r=(0, golpe(t, 8.45, 1.2, 6, 7), 0)), **_faro(t, 9.5/9 if 1 else 1, .7)}

@clip('capsula_medica', 'activa', 2)
def _(t): return _faro(t, 1.0, 1.25)


# ---- jeringas
JER = {'cuerpo': 'conjunto', 'embolo': 'conjunto', 'resorte': 'conjunto', 'brillo': 'conjunto'}
GRUPOS['jeringa_milagrosa'] = {'conjunto': (0, 0, 0), **JER}; GRUPOS['jeringa_infectada'] = {'conjunto': (0, 0, 0), **JER, 'costra': 'conjunto'}
def _empuja(k):
    """k de 0 a 1: el émbolo entra 7 cm, el líquido baja y el resorte se comprime"""
    d = .070*k; f = 1-d/.172; return {'embolo': dict(t=(d, 0, 0)), 'resorte': dict(s=(1-d/.080, 1, 1)), 'brillo': dict(t=(.088*(1-f), 0, 0), s=(f, 1, 1))}

@clip('jeringa_milagrosa', 'brillar', 2.8)
def _(t): b = .5-.5*math.cos(2*pi*t/1.4); c = .5-.5*math.cos(2*pi*t/2.8); return {'brillo': dict(s=(1, 1+.075*b+.03*c, 1+.075*b+.03*c)), 'embolo': dict(t=(-.0012*b, 0, 0))}

@clip('jeringa_infectada', 'brillar', 2.4)
def _(t):
    b, c = lat(t), lat(t-.09); n = lambda s: ruido(t, 2.4, s, 5, 8)*b
    return {'brillo': dict(s=(1, 1+.11*b, 1+.11*b)), 'costra': dict(s=(1+.030*c, 1+.075*c, 1+.075*c)), 'conjunto': dict(r=(1.3*n(1), .5*n(2), 1.0*n(3))), 'embolo': dict(t=(-.0022*b, 0, 0))}

for _o in ('jeringa_milagrosa', 'jeringa_infectada'):
    @clip(_o, 'aplicar', 6, 3.2)
    def _(t, inf=_o.endswith('infectada')):
        a = kf(t, (.2, 0), (1.1, 1), (4.3, 1), (5.4, 0)); av = kf(t, (1.2, 0), (1.42, .055, 'a'), (3.1, .055), (3.6, 0)); p = kf(t, (1.65, 0), (1.80, .06), (2.55, 1), (4.2, 1), (5.2, 0)); c = math.radians(38); tb = golpe(t, 1.42, 1, 8, 8)
        o = {'conjunto': dict(t=(av*math.cos(c), 0, .140*a-av*sen(c)+.004*sen(t*3)*a), r=((ruido(t, 6, 7, 5, 20)*1.2 if inf else 0)*a, 38*a+1.2*tb, 0)), **_empuja(p)}; b = lat(t) if inf else 0
        if inf: o['costra'] = dict(s=(1+.03*b, 1+.07*b+.05*entre(t, 1.8, 2.6, .2), 1+.07*b+.05*entre(t, 1.8, 2.6, .2)))
        return o
    @clip(_o, 'flotar', 4)
    def _(t, inf=_o.endswith('infectada')):
        w = 2*pi*t/4; b = lat(t, 1.0) if inf else .5-.5*math.cos(2*w); return {'conjunto': dict(t=(0, 0, .085+.012*sen(w)), r=euler(giro((0, 0, 90*t)) @ giro((0, -18, 0)))), 'brillo': dict(s=(1, 1+.09*b, 1+.09*b)), **({'costra': dict(s=(1+.02*b, 1+.06*b, 1+.06*b))} if inf else {})}


# ---- frascos de dosis
GRUPOS['frascos_dosis'] = {f'grupo_{c}': (.012, y, .029) for c, y in (('azul', .068), ('rojo', -.068), ('blanco', 0))}
for c in ('azul', 'rojo', 'blanco'): GRUPOS['frascos_dosis'].update({f'{n}_{c}': f'grupo_{c}' for n in ('frasco', 'etiqueta', 'sin_asentar')+(() if c == 'azul' else ('asentado',))})
OCULTOS['frascos_dosis'] = ['sin_asentar_rojo', 'sin_asentar_blanco']         # en la pose quieta ya están asentados
def _liq(k):
    """k: qué tanto se asentó. El azul se encoge hacia arriba y el color sube desde el fondo"""
    o = {}
    for c in ('rojo', 'blanco'): o['asentado_'+c] = dict(s=NADA if k <= 0 else (1, 1, sale(k))); o['sin_asentar_'+c] = dict(s=NADA if k >= 1 else (1, 1, sale(1-k)))
    return o
def _agita(t, t0, i, dur=1.15):
    e = entre(t, t0+.28, t0+dur, .14); v = t-t0; al = .052*suave(v/.32)*(1-suave((v-dur-.10)/.34)); return dict(t=(0, .004*e*sen(v*23+i), al+.011*e*abs(sen(v*17+i))-.0016*rebote(t, t0+dur+.44, 1, 7, 12)*0), r=(17*e*sen(v*25+i*2), 11*e*sen(v*21+i), 0))

@clip('frascos_dosis', 'asentar', 10.5)
def _(t):
    k = 1-suave((t-.95)/.75) if t < 2 else lim((t-3.0)/5.0); k = k if t < 2 else k+.012*sen(k*pi)*sen(t*5); return {**_liq(k), **{'grupo_'+c: _agita(t, .5+.07*i, i) for i, c in enumerate(('rojo', 'blanco', 'azul'))}}
@clip('frascos_dosis', 'agitar', 4.5, 4)
def _(t): return {**_liq(0), **{'grupo_'+c: _agita(t, .2+1.25*i, i, .95) for i, c in enumerate(('rojo', 'blanco', 'azul'))}}
@clip('frascos_dosis', 'azules', 1)
def _(t): return _liq(0)
@clip('frascos_dosis', 'asentados', 1)
def _(t): return _liq(1)


# ---- de función a llaves
def giro(r): return Euler([math.radians(a) for a in r]).to_matrix().to_4x4()
def euler(m): return tuple(math.degrees(a) for a in m.to_euler())
def respecto(padre, pp, ph, t):
    """pose que hay que darle al hijo para que se quede quieto en t aunque su padre se mueva"""
    P = Matrix.Translation(Vector(pp)+Vector(padre.get('t', (0, 0, 0)))) @ giro(padre.get('r', (0, 0, 0))) @ Matrix.Translation(-Vector(pp)); m = P.inverted() @ Matrix.Translation(Vector(ph)+Vector(t)); return dict(t=tuple(m.translation-Vector(ph)), q=m.to_quaternion())
_fis = {}
def fisica(o):
    if not _fis: _fis.update(json.load(open(os.path.join(AQUI, 'fisica.json'))))
    return _fis[o]


def muestrea(obj, nombre):
    """→ {(nodo, ruta): matriz [cuadros × n]} en ejes de Blender"""
    dur, _, f = CLIPS[obj][nombre]; N = round(dur*FPS); tt = [i/FPS for i in range(N+1)]; ps = [f(t) for t in tt]; can = {}
    for n in dict.fromkeys(n for p in ps for n in p):
        q = [p.get(n, {}) for p in ps]
        if any('t' in x for x in q): can[n, 't'] = np.array([x.get('t', (0, 0, 0)) for x in q], float)
        if any('r' in x or 'q' in x for x in q):
            Q = [x['q'] if 'q' in x else giro(x.get('r', (0, 0, 0))).to_quaternion() for x in q]
            if len({type(x.get('r')) for x in q}) and all('q' not in x for x in q):       # giros de más de una vuelta: el cuaternión sigue el camino largo
                Q = [Quaternion((0, 0, 1), math.radians(x.get('r', (0, 0, 0))[2])) @ Quaternion((0, 1, 0), math.radians(x.get('r', (0, 0, 0))[1])) @ Quaternion((1, 0, 0), math.radians(x.get('r', (0, 0, 0))[0])) for x in q]
            a = np.array([[c for c in z] for z in Q]); a /= np.linalg.norm(a, axis=1)[:, None]
            for i in range(1, len(a)):
                if a[i] @ a[i-1] < 0: a[i] = -a[i]
            can[n, 'r'] = a
        if any('s' in x for x in q): can[n, 's'] = np.array([x['s'] if isinstance(x.get('s', 1.), tuple) else (x.get('s', 1.),)*3 for x in q], float)
    return tt, {k: v for k, v in can.items() if np.ptp(v, axis=0).max() > 1e-7 or abs(v[0]-({'t': 0, 's': 1}.get(k[1]) if k[1] != 'r' else np.array([1, 0, 0, 0]))).max() > 1e-6}


def reduce_(tt, v, tol, giro_=False):
    """quita las llaves que una línea recta ya explica"""
    v = np.asarray(v); ok = {0, len(v)-1}; pila = [(0, len(v)-1)]
    while pila:
        a, b = pila.pop()
        if b-a < 2: continue
        u = (np.arange(a, b+1)-a)/(b-a); r = v[a]+(v[b]-v[a])*u[:, None]
        if giro_:
            d = lim(v[a] @ v[b], -1, 1)
            if d < .80: e = np.zeros(b-a+1); e[(b-a)//2] = 9
            else: r /= np.linalg.norm(r, axis=1)[:, None]; e = 2*np.arccos(np.clip(np.abs((r*v[a:b+1]).sum(1)), 0, 1))
        else: e = np.abs(r-v[a:b+1]).max(1)
        e[0] = e[-1] = 0; i = int(e.argmax())
        if e[i] > tol: ok.add(a+i); pila += [(a, a+i), (a+i, b)]
    return sorted(ok)


def construir():
    G = lambda p: [round(x, 6) for x in (p[0], p[2], -p[1])]; sal = {}
    for o, cl in CLIPS.items():
        g = GRUPOS.get(o, {}); u = {'dron_mensajero': .8, 'maletin_bark': .4, 'frascos_dosis': .2, 'jeringa_milagrosa': .3, 'jeringa_infectada': .3, 'camara_seguridad': .4}.get(o, 1.2)
        S = sal[o] = dict(grupos={n: G(p) for n, p in g.items() if not isinstance(p, str)}, padres={n: p for n, p in g.items() if isinstance(p, str)}, ocultos=OCULTOS.get(o, []), clips={})
        for c, (dur, util, _) in cl.items():
            tt, can = muestrea(o, c); S['clips'][c] = dict(dura=dur, util=util, canales=[])
            for (n, r), v in can.items():
                i = reduce_(tt, v, {'t': u*3e-4, 'r': math.radians(.12), 's': .0015}[r], r == 'r'); w = v[i]
                w = {'t': lambda: w[:, [0, 2, 1]]*[1, 1, -1], 'r': lambda: w[:, [1, 3, 2, 0]]*[1, 1, -1, 1], 's': lambda: w[:, [0, 2, 1]]}[r]()
                S['clips'][c]['canales'].append(dict(nodo=n, ruta={'t': 'translation', 'r': 'rotation', 's': 'scale'}[r], t=[round(tt[k], 4) for k in i], v=[round(float(x)+0., 5 if r == 't' else 4) for x in w.ravel()]))
    return sal


if __name__ == '__main__':
    S = construir(); p = os.path.join(AQUI, 'animaciones.json')
    with open(p, 'w') as f: f.write('{\n'+',\n'.join(f'{json.dumps(o)}: {json.dumps(d, ensure_ascii=False, separators=(",", ":"))}' for o, d in S.items())+'\n}\n')
    for o, d in S.items(): print(o, {c: (x['dura'], sum(len(k['t']) for k in x['canales'])) for c, x in d['clips'].items()})
    print(os.path.getsize(p)//1024, 'KB')
