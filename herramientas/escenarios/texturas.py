"""Texturas repetibles (sin costura) hechas por código para los escenarios: color, relieve y brillo/desgaste.

Todo sale de ruido periódico (filtrado en Fourier) y de patrones (losetas, tablas, paneles, lámina…). Cada función
devuelve color (sRGB 0..1), altura (para el relieve) y rugosidad. `ESCALA` dice cuántos metros cubre cada textura.
Las que empiezan con «neutro» son casi blancas: el color lo pone el material (así todos los plásticos, metales
pintados o telas comparten una sola imagen y ninguno queda de color plano).
uso: texturas.obtener("loseta") -> dict(c=Image, n=Image, r=Image, medio=(r,g,b) lineal, escala=metros)
"""
import numpy as np
from PIL import Image

N = 512


def ruido(beta=2.0, sem=0, fmin=1.0, fmax=None, ax=1.0, ay=1.0, n=N):
    """ruido periódico 1/f^beta en 0..1; ax/ay menores que 1 alargan las manchas en ese eje (vetas, chorretes); fmin/fmax recortan frecuencias."""
    w = np.random.default_rng(sem).standard_normal((n, n))
    F = np.fft.fft2(w)
    fx = np.fft.fftfreq(n)*n
    f = np.sqrt((fx[None, :]/ax)**2 + (fx[:, None]/ay)**2)
    f[0, 0] = 1
    G = 1/np.maximum(f, 1e-3)**(beta/2)
    G[f < fmin] *= 0.15
    if fmax: G *= np.exp(-(f/fmax)**2)
    F *= G; F[0, 0] = 0
    x = np.real(np.fft.ifft2(F))
    a, b = np.percentile(x, (0.5, 99.5))
    return np.clip((x - a)/(b - a), 0, 1)


def paso(x, a, b):
    t = np.clip((x - a)/(b - a), 0, 1)
    return t*t*(3 - 2*t)


def malla(n=N):
    y, x = np.mgrid[0:n, 0:n]/n
    return x, 1 - y          # v hacia arriba


def juntas(u, k, ancho):
    """distancia suave a la junta de una retícula de k celdas; ancho en fracción de celda. 1 = junta."""
    f = np.abs((u*k) % 1.0 - 0.5)
    return paso(f, 0.5 - ancho, 0.5 - ancho*0.45)


def celda(u, v, ku, kv, sem):
    r = np.random.default_rng(sem).random((kv, ku))
    return r[(np.floor(v*kv).astype(int)) % kv, (np.floor(u*ku).astype(int)) % ku]


def grises(x):
    return np.repeat(x[..., None], 3, -1)


def mez(a, b, t):
    t = np.clip(t, 0, 1)[..., None]
    a = np.asarray(a, float); b = np.asarray(b, float)
    return a*(1 - t) + b*t


def rayones(sem, cuantos=60, largo=0.18, n=N, ang=None, fuerza=1.0):
    """rayitas finas en cualquier dirección (periódicas)."""
    from PIL import ImageDraw
    r = np.random.default_rng(sem)
    S = 2
    im = Image.new("L", (n*S, n*S), 0); d = ImageDraw.Draw(im)
    for _ in range(cuantos):
        x, y = r.random(2)*n*S; a = (r.random()*np.pi if ang is None else ang + r.normal()*0.15); L = r.exponential(largo)*n*S
        dx, dy = np.cos(a)*L, np.sin(a)*L
        v = int(90 + 165*r.random())
        for ox in (-n*S, 0, n*S):
            for oy in (-n*S, 0, n*S):
                d.line((x + ox, y + oy, x + dx + ox, y + dy + oy), fill=v, width=1 if r.random() < .8 else 2)
    return np.asarray(im.resize((n, n), Image.LANCZOS), float)/255*fuerza


# ------------------------------------------------------------------ pisos
def loseta(base=(0.775, 0.77, 0.74), otra=(0.725, 0.72, 0.69), junta=(0.40, 0.39, 0.36), sem=1, k=4):
    """piso blanco de cuadros: loseta vinílica de 50 cm con vetas suaves, dos tonos y juntas percudidas."""
    u, v = malla()
    J = np.maximum(juntas(u, k, 0.014), juntas(v, k, 0.014))
    dama = ((np.floor(u*k) + np.floor(v*k)) % 2)
    tono = celda(u, v, k, k, sem)*0.05 - 0.025
    # cada loseta trae su propio pedazo de veta
    o = (celda(u, v, k, k, sem + 5)*N).astype(int)
    yy, xx = np.mgrid[0:N, 0:N]
    veta = ruido(2.4, sem + 1, fmax=70, ax=0.6)[(yy + o*3) % N, (xx + o) % N]
    mota = ruido(0.6, sem + 2, fmin=20, fmax=110)
    sucio = ruido(2.6, sem + 3, fmax=30)
    c = mez(base, otra, dama*0.75) + tono[..., None] + (veta[..., None] - 0.5)*0.075 - paso(mota, 0.74, 0.95)[..., None]*0.045
    c *= 1 - paso(sucio, 0.6, 1.0)[..., None]*0.09
    borde = np.maximum(juntas(u, k, 0.06), juntas(v, k, 0.06))*0.5
    c *= 1 - borde[..., None]*0.10*paso(sucio, 0.2, .8)[..., None]
    c = mez(c, junta, J*0.9)
    ray = rayones(sem + 9, 70, 0.12)
    c -= ray[..., None]*0.05
    tacon = rayones(sem + 21, 16, 0.035, fuerza=1.0); c *= 1 - paso(tacon, .25, .9)[..., None]*0.30        # marcas negras de zapato
    pisado = paso(ruido(2.1, sem + 23, fmin=2, fmax=26), .62, .98); c *= 1 - pisado[..., None]*np.array((.04, .046, .058))
    h = -J*1.0 + celda(u, v, k, k, sem + 8)*0.12
    r = 0.40 + sucio*0.24 + pisado*.12 + J*0.4 + ray*0.15
    return c, h, r


def adoquin(sem=61):
    """andador de la explanada: adoquín de concreto de 20 x 10 cm a hueso trabado."""
    u, v = malla(); kv = 16; ku = 8
    fila = np.floor(v*kv)
    uu = (u + (fila % 2)*0.5/ku) % 1
    J = np.maximum(juntas(uu, ku, 0.045), juntas(v, kv, 0.09))
    tono = celda(uu, v, ku, kv, sem)
    g = ruido(1.2, sem + 1, fmin=4, fmax=120); m = ruido(2.6, sem + 2, fmax=16)
    c = mez((0.50, 0.49, 0.47), (0.66, 0.64, 0.60), tono) + (g[..., None] - .5)*0.10
    c *= 1 - paso(m, .5, 1)[..., None]*0.16
    c = mez(c, (0.27, 0.26, 0.22), J*.9)
    return c, -J*1.2 + tono*0.2 + g*0.15, 0.85 + J*0.1 - tono*.08


def concreto(base=(0.60, 0.59, 0.56), sem=7, contraste=1.0):
    g = ruido(2.3, sem, fmax=60); f = ruido(0.9, sem + 1, fmin=12, fmax=130); m = ruido(3.0, sem + 2, fmax=14)
    esc = ruido(2.0, sem + 5, ax=3.0, ay=0.5, fmax=40)
    q = np.abs(ruido(2.7, sem + 3, fmin=2) - 0.5); grieta = (1 - paso(q, 0.0, 0.007))*paso(ruido(3, sem + 4, fmax=6), 0.5, 0.75)
    poro = paso(ruido(0.4, sem + 6, fmin=25, fmax=90), 0.9, 1.0)
    c = np.array(base)*(1 + contraste*((g[..., None] - .5)*0.20 + (f[..., None] - .5)*0.09 - paso(m, .55, .95)[..., None]*0.13 + (esc[..., None] - .5)*0.06))
    c -= grieta[..., None]*0.22 + poro[..., None]*0.09
    return c, g*0.35 + f*0.3 - grieta*1.4 - poro*0.35, 0.82 + g*0.12


def asfalto(sem=9):
    f = ruido(0.35, sem, fmin=18, fmax=170); g = ruido(2.4, sem + 1, fmax=20)
    pied = paso(f, 0.62, 0.95)
    q = np.abs(ruido(2.5, sem + 3, fmin=2) - 0.5); grieta = (1 - paso(q, 0, 0.006))*paso(ruido(3, sem + 4, fmax=6), 0.55, 0.75)
    c = np.array((0.235, 0.235, 0.24)) + pied[..., None]*0.13 + (g[..., None] - .5)*0.075 - grieta[..., None]*0.12
    return c, f*0.8 - grieta*1.2, 0.88 - pied*0.1


def duela(sem=71):
    """duela de gimnasio: tablillas de 7 cm, barniz gastado."""
    return madera((0.80, 0.60, 0.36), sem, tablas=14, trozos=2, fuerza=0.55, brillo=0.28)


def madera(base=(0.50, 0.32, 0.19), sem=11, tablas=4, trozos=1, fuerza=1.0, brillo=0.5, liso=False):
    """tablas a lo largo de U con veta. liso=True: chapa/melamina sin juntas."""
    u, v = malla()
    t = np.floor(v*tablas)
    corr = np.random.default_rng(sem).random(tablas)[t.astype(int) % tablas]
    uu = (u + corr) % 1
    id_ = celda(uu, v, trozos, tablas, sem + 2)
    o = (id_*N).astype(int); yy, xx = np.mgrid[0:N, 0:N]
    larga = ruido(2.2, sem + 3, ax=0.10, ay=1.0, fmin=1, fmax=70)[(yy*1 + o*7) % N, (xx + o*3) % N]
    ond = ruido(2.8, sem + 4, ax=.5, fmax=10)[(yy + o*5) % N, (xx + o) % N]
    anillo = 0.5 + 0.5*np.sin((v*tablas*3.0 + ond*3.2 + id_*9)*2*np.pi)
    poro = paso(ruido(0.8, sem + 6, ax=0.06, ay=1.0, fmin=10, fmax=150), 0.68, 0.95)
    J = np.zeros((N, N)) if liso else np.maximum(juntas(v, tablas, 0.02), juntas(uu, trozos, 0.004) if trozos > 1 else 0)
    c = np.array(base)*(1 + fuerza*((larga[..., None] - .5)*0.38 + (anillo[..., None] - .5)*0.13 - poro[..., None]*0.17))
    if not liso: c *= 0.93 + id_[..., None]*0.16
    c = mez(c, np.array(base)*0.32, J*0.85)
    ray = rayones(sem + 9, 40, 0.15)
    c = c + ray[..., None]*0.05
    return c, -J*1.2 - poro*0.35*fuerza + larga*0.15, brillo + poro*0.2 + ray*0.15 + J*.2


def pared(base=(0.885, 0.865, 0.80), sem=3):
    """aplanado pintado: rodillo fino, manchas leves."""
    r = ruido(2.6, sem, fmax=16); f = ruido(0.7, sem + 1, fmin=14, fmax=90)
    esc = ruido(2.2, sem + 2, ax=4.0, ay=0.35, fmax=30)
    c = np.array(base)*(1 + (r[..., None] - .5)*0.055 + (f[..., None] - .5)*0.03 - paso(esc, .62, 1)[..., None]*0.05)
    return c, f*0.45 + r*0.2, 0.86 + r*0.08


def paneles(sem=5):
    """paneles acústicos grises del salón: cuñas suaves en damero de 60 cm (la textura mide 1.2 m)."""
    u, v = malla()
    J = np.maximum(juntas(u, 2, 0.012), juntas(v, 2, 0.012))
    cu = np.floor(u*2) + np.floor(v*2)
    w = np.where(cu % 2 == 0, (u*2) % 1, (v*2) % 1)
    onda = 0.5 - 0.5*np.cos(w*2*np.pi*6)                         # 6 costillas por panel
    tela = ruido(0.5, sem, fmin=30, fmax=120); m = ruido(2.6, sem + 1, fmax=14)
    tono = celda(u, v, 2, 2, sem)*0.05
    c = np.array((0.71, 0.725, 0.74))*(0.84 + 0.18*onda[..., None]) + tono[..., None] + (tela[..., None] - .5)*0.05
    c *= 1 - paso(m, .55, 1)[..., None]*0.10
    c = mez(c, (0.20, 0.21, 0.22), J*.85)
    return c, onda*0.8 - J*0.6 + tela*0.1, 0.95 + 0*u


def ladrillo(sem=21, a=(0.52, 0.22, 0.16), b=(0.66, 0.34, 0.25), jun=(0.63, 0.60, 0.55)):
    u, v = malla(); kv, ku = 16, 5
    fila = np.floor(v*kv); uu = (u + (fila % 2)*0.5/ku) % 1
    J = np.maximum(juntas(uu, ku, 0.028), juntas(v, kv, 0.075))
    t = celda(uu, v, ku, kv, sem); f = ruido(0.9, sem + 1, fmin=8, fmax=120); m = ruido(2.6, sem + 2, fmax=14)
    c = mez(a, b, t) + (f[..., None] - .5)*0.10
    c = mez(c, np.array(jun) + (f[..., None] - .5)*.08, J)
    c *= 1 - paso(m, .5, 1)[..., None]*0.17
    return c, -J*1.1 + f*0.25 + t*.12, 0.9 + 0*u


def block_rojo(sem=23):
    """muro de block pintado de rojo (talleres): pintura descarapelada en las orillas y tizne."""
    u, v = malla(); kv, ku = 10, 5
    fila = np.floor(v*kv); uu = (u + (fila % 2)*0.5/ku) % 1
    J = np.maximum(juntas(uu, ku, 0.02), juntas(v, kv, 0.04))
    f = ruido(1.0, sem + 1, fmin=8, fmax=100); m = ruido(2.5, sem + 2, fmax=14); d = ruido(1.9, sem + 3, fmin=2, fmax=90)
    c = np.array((0.64, 0.235, 0.19)) + (f[..., None] - .5)*0.07 + (celda(uu, v, ku, kv, sem)[..., None] - .5)*0.04
    desc = paso(d + J*0.12, 0.80, 0.86)
    c = mez(c, np.array((0.60, 0.585, 0.55)) + (f[..., None] - .5)*.12, desc)
    c = c*(1 - J[..., None]*0.28)*(1 - paso(m, .5, 1)[..., None]*0.22)
    return c, -J*0.9 + f*0.2 - desc*0.35, 0.72 + desc*0.2 + J*.1


def azulejo(sem=25):
    u, v = malla(); k = 10
    J = np.maximum(juntas(u, k, 0.028), juntas(v, k, 0.028))
    t = celda(u, v, k, k, sem); m = ruido(2.6, sem + 2, fmax=12); s = ruido(2.0, sem + 3, ax=3, ay=.4, fmax=30)
    c = np.array((0.87, 0.885, 0.87)) + (t[..., None] - .5)*0.045
    c *= 1 - paso(s, .6, 1)[..., None]*0.07
    c = mez(c, mez((0.55, 0.54, 0.49), (0.33, 0.31, 0.25), m), J*.9)
    q = np.abs(ruido(2.5, sem + 5, fmin=2) - 0.5); g = (1 - paso(q, 0, .004))*paso(ruido(3, sem + 6, fmax=6), .6, .75)
    c -= g[..., None]*.3
    return c, -J*1.0 + t*.10, 0.16 + J*0.6 + paso(m, .5, 1)*.12


def plafon(sem=15):
    """plafón blanco de 60 cm (textura de 2.4 m): retícula de aluminio, fisuras finas y dos placas con mancha de gotera."""
    u, v = malla(); k = 4
    T = np.maximum(juntas(u, k, 0.030), juntas(v, k, 0.030)); orilla = np.maximum(juntas(u, k, 0.062), juntas(v, k, 0.062))*(1 - T)
    p = paso(ruido(0.5, sem, fmin=20, fmax=120, ax=.7), .86, .97); t = celda(u, v, k, k, sem)
    q = ruido(3, sem + 1, fmax=9); cual = celda(u, v, k, k, 3) > .93; m = paso(q, .42, .56)*cual; aro = m*(1 - paso(q, .56, .66))
    c = np.array((0.90, 0.895, 0.87)) + (t[..., None] - .5)*.05 - p[..., None]*0.10
    c = mez(c, (0.82, 0.74, 0.60), m*.30); c = mez(c, (0.60, 0.46, 0.28), aro*.38)
    c = c*(1 - orilla[..., None]*.30); c = mez(c, (0.95, 0.95, 0.94), T*.95)
    return c, T*.9 - orilla*.5 - p*.5 + t*.1, 0.93 + 0*u


def exterior(sem=95):
    """lo que se ve por las ventanas: sábado nublado, copas de árboles y techos lejanos, todo fuera de foco (8 m; el horizonte a 1.5 m)"""
    from PIL import ImageFilter
    u, v = malla(); z = v*8
    nube = ruido(2.7, sem, ax=.4, ay=1.3, fmax=20)
    c = mez((0.80, 0.83, 0.86), (0.66, 0.71, 0.77), paso(z, 1.2, 5.5)) + (nube[..., None] - .5)*.13
    def perfil(k, base, alto, ex):
        q = np.random.default_rng(sem + k).standard_normal(N); F = np.fft.rfft(q); f = np.arange(len(F)); F = F/np.maximum(f, 1)**ex*(f < 60); F[0] = 0; y = np.fft.irfft(F, N); y = (y - y.min())/np.ptp(y); return base + alto*y
    lejos = perfil(1, 1.25, .45, .9)[None, :]; c = mez(c, (0.55, 0.60, 0.63), paso(lejos - z, -.05, .12)*.75)
    casa = np.repeat(np.random.default_rng(sem + 5).uniform(1.0, 1.75, 16), N//16)[None, :]; c = mez(c, (0.62, 0.61, 0.58), paso(casa - z, -.02, .05)*(np.repeat(np.random.default_rng(sem + 6).random(16) > .5, N//16)[None, :])*.8)
    cerca = perfil(3, .75, 1.15, .75)[None, :]; hoja = ruido(1.5, sem + 7, fmin=5, fmax=60)
    c = mez(c, mez((0.17, 0.23, 0.13), (0.36, 0.43, 0.25), hoja), paso(cerca + (hoja - .5)*.35 - z, -.05, .16)*.95)
    im = Image.fromarray((np.clip(np.concatenate([c]*3, 1), 0, 1)*255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(2.6))
    return np.asarray(im, float)[:, N:2*N]/255, 0*u, 0.95 + 0*u


def reflejo(sem=97):
    """vidrio de fachada en día nublado: refleja nubes, oscuro por dentro"""
    n1 = ruido(2.6, sem, ax=.5, fmax=14); n2 = ruido(2.2, sem + 1, ax=2.4, ay=.5, fmax=24); m = ruido(1.2, sem + 2, fmin=6, fmax=80)
    c = mez((0.13, 0.155, 0.175), (0.47, 0.53, 0.58), paso(n1*.75 + n2*.35, .30, .95)) + (m[..., None] - .5)*.03
    return c, 0*n1, 0.16 + m*.08


def lamina(sem=13, base=(0.66, 0.68, 0.70), oxido=0.0):
    """lámina acanalada: 6 canales por metro, chorretes y, si se pide, óxido."""
    u, v = malla()
    w = (u*6) % 1; onda = paso(w, .08, .26)*(1 - paso(w, .52, .70))
    ch = ruido(2.0, sem, ax=4.0, ay=0.3, fmax=60); f = ruido(1.2, sem + 1, fmin=6, fmax=100)
    c = np.array(base)*(0.80 + 0.24*onda[..., None]) + (f[..., None] - .5)*0.05
    c *= 1 - paso(ch, .55, 1)[..., None]*0.16
    r = 0.42 + f*.12
    if oxido:
        o = ruido(2.0, sem + 2, ay=.5, fmax=90)
        t = paso(o + (1 - onda)*.10, 1 - oxido, 1 - oxido + .16)
        c = mez(c, mez((0.44, 0.23, 0.12), (0.27, 0.14, 0.08), f), t); r = r + t*.4
    return c, onda*2.2 + f*.08, r


# ------------------------------------------------------------------ exterior
def pasto(sem=17):
    a = ruido(0.9, sem, fmin=8, fmax=150, ay=.55); b = ruido(2.5, sem + 1, fmax=12); s = ruido(2.7, sem + 2, fmax=16)
    c = mez((0.17, 0.25, 0.09), (0.38, 0.47, 0.19), a*.75 + b*.25)
    c = mez(c, (0.52, 0.47, 0.27), paso(s, .6, .95)*(.35 + a*.4))
    c = mez(c, (0.30, 0.235, 0.16), paso(ruido(2.6, sem + 4, fmax=20), .86, .95)*.8)
    return c, a, 0.95 + 0*a


def tierra(sem=19):
    a = ruido(1.2, sem, fmin=4, fmax=120); b = ruido(2.6, sem + 1, fmax=14)
    c = mez((0.33, 0.25, 0.17), (0.52, 0.42, 0.30), a*.5 + b*.5)
    return c, a*.8 + b*.4, 0.95 + 0*a


def malla_ciclonica(px=512, n=14):
    """malla ciclónica: rombos de alambre con transparencia (1 m x 1 m)"""
    from PIL import ImageDraw
    S = 2; im = Image.new("L", (px*S, px*S), 0); d = ImageDraw.Draw(im); p = px*S/n
    for k in range(-n, 2*n + 1): d.line((k*p, 0, k*p + px*S, px*S), fill=255, width=int(p*.13)); d.line((k*p, 0, k*p - px*S, px*S), fill=255, width=int(p*.13))
    im = im.resize((px, px), Image.LANCZOS); return Image.merge("RGBA", [Image.new("L", (px, px), v) for v in (168, 171, 172)] + [im])


def corteza(sem=31):
    a = ruido(1.8, sem, ax=2.2, ay=.35, fmin=2, fmax=90); g = paso(a, .3, .55)
    c = mez((0.17, 0.13, 0.10), (0.43, 0.36, 0.29), g*.7 + ruido(1, sem + 1, fmin=6)*.3)
    return c, g, 0.95 + 0*a


# ------------------------------------------------------------------ neutros (el color lo da el material)
def neutro_plastico(sem=41):
    m = ruido(2.5, sem, fmax=16); f = ruido(0.7, sem + 1, fmin=20, fmax=110)
    ray = rayones(sem + 2, 90, 0.10); sucio = paso(ruido(2.3, sem + 3, fmin=2, fmax=60), .60, .95)
    c = grises(0.93 + (m - .5)*0.06 - sucio*0.15) + ray[..., None]*0.07
    c -= sucio[..., None]*np.array((0, .012, .04))
    return c, f*.25 - ray*.5, 0.44 + m*.12 + sucio*.25 + ray*.2


def neutro_metal(sem=43):
    """acero/aluminio cepillado con huellas y rayones."""
    cep = ruido(0.9, sem, ax=0.05, ay=1, fmin=8, fmax=170); m = ruido(2.4, sem + 1, fmax=20); ray = rayones(sem + 2, 110, 0.14)
    c = grises(0.90 + (cep - .5)*0.10 + (m - .5)*0.08) - ray[..., None]*0.10
    return c, cep*.25 - ray*.4, 0.30 + m*.16 + cep*.08 + ray*.2


def neutro_pintado(sem=45):
    """metal pintado: golpes, rayones que dejan ver el fierro y mugre hacia las orillas."""
    m = ruido(2.5, sem, fmax=14); g = ruido(1.6, sem + 1, fmin=2, fmax=26); ray = rayones(sem + 2, 60, 0.16)
    desp = paso(ruido(1.9, sem + 3, fmin=3, fmax=70), .982, .996)          # pocos golpes: con más parecía picado
    ch = paso(ruido(2.0, sem + 4, ax=3.5, ay=.3, fmax=40), .6, 1)
    c = grises(0.92 + (m - .5)*0.08 - ch*0.13) + ray[..., None]*0.14
    c = mez(c, (0.60, 0.52, 0.46), desp*.8)
    return c, g*.45 - ray*.25 - desp*.25, 0.42 + m*.14 + desp*.35 + ch*.15


def neutro_tela(sem=47):
    u, v = malla(); k = 64
    trama = (np.sin(u*k*2*np.pi)*np.sin(v*k*2*np.pi))*.5 + .5
    m = ruido(2.4, sem, fmax=20); f = ruido(.7, sem + 1, fmin=20, fmax=120)
    c = grises(0.86 + (trama - .5)*0.13 + (m - .5)*0.12 + (f - .5)*.06)
    return c, trama*.6 + f*.3, 0.95 + 0*u


def corcho(sem=49):
    f = ruido(0.9, sem, fmin=14, fmax=120); m = paso(ruido(.8, sem + 1, fmin=18, fmax=70), .8, .95)
    c = mez((0.62, 0.44, 0.27), (0.78, 0.60, 0.40), f) - m[..., None]*.22
    return c, f*.5, 0.95 + 0*f


def hojas(sem=51):
    """ramillete de hojas con transparencia (se recorta): 4 variantes en la imagen."""
    from PIL import ImageDraw
    S = 2; n = N*S
    im = Image.new("RGBA", (n, n), (70, 92, 42, 0)); d = ImageDraw.Draw(im)
    r = np.random.default_rng(sem)
    for q in range(4):
        ox, oy = (q % 2)*n/2, (q//2)*n/2; c0 = np.array((ox + n/4, oy + n/4))
        for capa in range(5):
            for _ in range(112):
                a = r.random()*2*np.pi; rad = n*.205*np.sqrt(r.random()); p = c0 + rad*np.array((np.cos(a), np.sin(a)))
                L = n*r.uniform(.019, .032); g = a + r.normal()*.9
                e = np.array((np.cos(g), np.sin(g))); t = np.array((-e[1], e[0]))
                luz = .50 + capa*.13 + r.normal()*.06 + (-(p[1] - c0[1])/(n*.2))*.12
                col = tuple(int(np.clip(x*luz, 0, 1)*255) for x in np.array((.41, .52, .25)) + r.normal(size=3)*np.array((.028, .026, .014)))
                pts = [p - e*L, p - e*L*.3 + t*L*.36, p + e*L*.35 + t*L*.30, p + e*L, p + e*L*.35 - t*L*.30, p - e*L*.3 - t*L*.36]
                d.polygon([tuple(x) for x in pts], fill=col + (255,))
                d.line([tuple(p - e*L), tuple(p + e*L)], fill=tuple(int(x*.82) for x in col) + (255,), width=2)
    return im.resize((N, N), Image.LANCZOS)


# nombre: (función, metros que cubre, fuerza del relieve)
TABLA = {
    "loseta": (loseta, 2.0, 1.6), "loseta_oscura": (lambda: loseta((0.43, 0.45, 0.47), (0.37, 0.39, 0.41), (0.20, 0.20, 0.20), 81), 2.0, 1.6),
    "adoquin": (adoquin, 1.6, 2.2), "concreto": (concreto, 3.0, .6), "concreto_oscuro": (lambda: concreto((0.42, 0.415, 0.40), 35, 1.2), 3.0, .7),
    "asfalto": (asfalto, 2.2, 2.0), "duela": (duela, 1.0, .8), "madera": (lambda: madera((0.43, 0.27, 0.165), 11, tablas=2), 0.9, 1.0),
    "madera_piso": (lambda: madera((0.47, 0.31, 0.19), 91, tablas=7, trozos=1, fuerza=.8, brillo=.42), 1.2, 1.4),
    "melamina": (lambda: madera((0.78, 0.63, 0.45), 37, tablas=1, liso=True, fuerza=.55, brillo=.42), 0.9, .4),
    "pared": (pared, 2.4, .28), "paneles": (paneles, 1.2, 1.1), "ladrillo": (ladrillo, 1.6, 2.0), "block_rojo": (block_rojo, 2.0, 1.8),
    "azulejo": (azulejo, 2.0, 1.5), "plafon": (plafon, 2.4, 1.2), "exterior": (exterior, 8.0, 0), "reflejo": (reflejo, 7.0, .1), "lamina": (lamina, 1.0, 1.5),
    "lamina_oxido": (lambda: lamina(39, (0.58, 0.56, 0.53), .52), 1.0, 1.5), "pasto": (pasto, 2.4, 2.4), "tierra": (tierra, 2.0, 2.0),
    "corteza": (corteza, .8, 3.0), "corcho": (corcho, .5, 1.0),
    "neutro_plastico": (neutro_plastico, .9, .28), "neutro_metal": (neutro_metal, .7, .4), "neutro_pintado": (neutro_pintado, 1.1, .32), "neutro_tela": (neutro_tela, .35, 1.2),
}

_cache = {}


def a_lineal(c):
    c = np.asarray(c, float)
    return np.where(c <= .04045, c/12.92, ((c + .055)/1.055)**2.4)


def obtener(nombre):
    if nombre in _cache: return _cache[nombre]
    if nombre == "hojas":
        im = hojas(); a = np.asarray(im, float)/255; m = a[..., 3] > .5
        _cache[nombre] = dict(c=im, n=None, r=None, medio=tuple(a_lineal(a[m][:, :3]).mean(0)), escala=1.0); return _cache[nombre]
    if nombre == "malla": _cache[nombre] = dict(c=malla_ciclonica(), n=None, r=None, medio=(.45, .46, .47), escala=1.0); return _cache[nombre]
    fn, esc, fz = TABLA[nombre]
    c, h, r = fn()
    c = np.clip(c, 0, 1)
    k = fz*2.2
    dx = (np.roll(h, -1, 1) - np.roll(h, 1, 1))*k; dy = (np.roll(h, -1, 0) - np.roll(h, 1, 0))*k
    L = np.sqrt(dx*dx + dy*dy + 1)
    nor = np.stack([-dx/L, dy/L, 1/L], -1)*.5 + .5
    i8 = lambda x: Image.fromarray((np.clip(x, 0, 1)*255 + .5).astype(np.uint8))
    _cache[nombre] = dict(c=i8(c), n=i8(nor), r=i8(r), medio=tuple(a_lineal(c).reshape(-1, 3).mean(0)), escala=esc)
    return _cache[nombre]


if __name__ == "__main__":
    import sys
    ks = list(TABLA) + ["hojas"]; S = Image.new("RGB", (7*256, 2*4*256))
    for i, k in enumerate(ks):
        t = obtener(k); x, y = (i % 7)*256, (i//7)*512
        S.paste(t["c"].convert("RGB").resize((256, 256)), (x, y))
        if t["n"]: S.paste(t["n"].resize((256, 256)), (x, y + 256))
        import io
        b = io.BytesIO(); t["c"].save(b, "WEBP", quality=78); b2 = io.BytesIO(); (t["n"] or t["c"]).save(b2, "WEBP", quality=70)
        print(k, len(b.getvalue())//1024, len(b2.getvalue())//1024, "KB")
    S.save(sys.argv[1])
