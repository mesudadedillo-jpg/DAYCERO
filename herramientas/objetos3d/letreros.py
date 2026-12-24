"""Letreros dibujados con PIL (RGBA). Las marcas y los nombres de productos son inventados."""
import glob, math, os, random
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

BUSCA = {'b': ['Inter-Black.otf', 'DejaVuSans-Bold.ttf'], 'n': ['Inter-SemiBold.otf', 'DejaVuSans.ttf'], 'm': ['JetBrainsMono-Bold.ttf', 'LiberationMono-Bold.ttf', 'DejaVuSansMono-Bold.ttf'], 'c': ['BebasNeue-Regular.ttf', 'Oswald-Bold.ttf', 'LiberationSansNarrow-Bold.ttf', 'Inter-Black.otf'],
         'mano': ['PermanentMarker-Regular.ttf', 'Caveat-Bold.ttf', 'ComicNeue-Bold.otf', 'Inter-BoldItalic.otf']}
_todas = None


def fuente(tipo, tam):
    global _todas
    if _todas is None: _todas = {os.path.basename(p): p for p in glob.glob('/usr/share/fonts/**/*.*', recursive=True)}
    for n in BUSCA[tipo]:
        if n in _todas: return ImageFont.truetype(_todas[n], tam)
    return ImageFont.load_default(tam)


def lienzo(w, h, fondo=(0, 0, 0, 0)): i = Image.new('RGBA', (w, h), fondo); return i, ImageDraw.Draw(i)


def texto(d, xy, t, tipo, tam, color, ancla='mm', ancho=None):
    f = fuente(tipo, tam)
    while ancho and d.textlength(t, font=f) > ancho: tam -= 2; f = fuente(tipo, tam)
    d.text(xy, t, font=f, fill=color, anchor=ancla)


def simple(t, tipo='b', color=(200, 203, 208, 255), h=96, fondo=(0, 0, 0, 0), pad=10):
    f = fuente(tipo, int(h*.78)); w = int(ImageDraw.Draw(Image.new('L', (4, 4))).textlength(t, font=f))+pad*2; i, d = lienzo(w, h, fondo)
    if fondo[3] == 0: i = Image.new('RGBA', (w, h), color[:3]+(0,)); d = ImageDraw.Draw(i)
    d.text((w/2, h/2), t, font=f, fill=color, anchor='mm'); return i


def rayas(w, h, a=(225, 160, 10, 255), b=(18, 18, 18, 255), paso=48):
    i, d = lienzo(w, h, a)
    for x in range(-h, w+h, paso): d.polygon([(x, h), (x+paso//2, h), (x+paso//2+h, 0), (x+h, 0)], fill=b)
    return i


def ficha(w, h, lineas, fondo=(228, 226, 216, 255), tinta=(25, 25, 28, 255), borde=None, titulo=None, tcolor=(178, 20, 20, 255)):
    i, d = lienzo(w, h, fondo); y = 0
    if titulo: d.rectangle((0, 0, w, h*.30), fill=tcolor); texto(d, (w/2, h*.155), titulo, 'b', int(h*.2), (245, 245, 240, 255), ancho=w*.92); y = h*.30
    n = len(lineas); paso = (h-y)/(n+.4)
    for k, t in enumerate(lineas): texto(d, (w*.06, y+paso*(k+.7)), t, 'n', int(paso*.72), tinta, 'lm', w*.88)
    if borde: d.rectangle((1, 1, w-2, h-2), outline=borde, width=max(2, h//60))
    return i


def resplandor(n=128, R=.5, ancho=.16, color=(20, 125, 255), fuerza=.85):
    """aro de luz difusa, para el brillo que late alrededor de una lámpara"""
    y, x = np.mgrid[0:n, 0:n]; r = np.hypot(x-n/2+.5, y-n/2+.5)/(n/2); a = np.exp(-((r-R)/ancho)**2)*np.clip((1-r)/.25, 0, 1)*fuerza
    return Image.fromarray(np.dstack([np.full_like(a, c) for c in color]+[a*255]).astype(np.uint8), 'RGBA')


def nube(n=128, color=(214, 218, 222), fuerza=.62, sem=3):
    """polvo o humo suave"""
    y, x = np.mgrid[0:n, 0:n]/n-.5; a = 0*x; r = random.Random(sem)
    for k in range(15): q = r.uniform(0, 6.283); d = r.uniform(0, .27); t = r.uniform(.07, .14); a = np.maximum(a, np.exp(-((x-d*math.cos(q))**2+(y-d*math.sin(q))**2)/(2*t*t))*r.uniform(.6, 1))
    a = a*np.clip((.5-np.hypot(x, y))/.16, 0, 1)*fuerza; return Image.fromarray(np.dstack([np.full_like(a, c) for c in color]+[a*255]).astype(np.uint8), 'RGBA')


def codigo(d, x, y, w, h, sem=1):
    r = random.Random(sem); c = x
    while c < x+w: k = r.choice((2, 2, 3, 5)); d.rectangle((c, y, c+k-1, y+h), fill=(20, 20, 20, 255)); c += k+r.choice((2, 3, 4))


TRAZOS = {'1': [[(.32, .30), (.52, .12), (.52, .88)]], '2': [[(.25, .30), (.35, .14), (.58, .13), (.70, .30), (.60, .50), (.28, .86), (.76, .85)]], '?': [[(.28, .30), (.40, .12), (.62, .14), (.70, .32), (.52, .50), (.50, .66)], [(.50, .84), (.51, .87)]],
          'x': [[(.2, .2), (.8, .8)], [(.8, .18), (.22, .82)]]}


def plumon(img, t, caja, color=(18, 20, 30, 255), grosor=9, sem=1):
    """números escritos a mano con plumón"""
    d = ImageDraw.Draw(img); x0, y0, x1, y1 = caja; r = random.Random(sem)
    for tr in TRAZOS[t]:
        p = [(x0+(x1-x0)*x+r.uniform(-1, 1), y0+(y1-y0)*y+r.uniform(-1, 1)) for x, y in tr]
        for a, b in zip(p, p[1:]):
            n = max(2, int(math.dist(a, b)))
            for k in range(n+1): x = a[0]+(b[0]-a[0])*k/n; y = a[1]+(b[1]-a[1])*k/n; g = grosor*(.85+.15*math.sin(k*.15)); d.ellipse((x-g/2, y-g/2, x+g/2, y+g/2), fill=color)
    return img


def mancha(w, h, sem=3, color=(62, 5, 4)):
    """mano que se arrastró: cuatro dedos y la palma, ya seca"""
    r = np.random.default_rng(sem); a = np.zeros((h, w)); yy = np.arange(h)/h
    for k in range(4):
        x = w*(.24+.15*k); g = w*r.uniform(.035, .055); l = r.uniform(.72, 1)
        cx = x+np.cumsum(r.normal(0, .25, h))+w*.10*yy; xx = np.arange(w)[None, :]; f = np.clip(1-yy/l, 0, 1)**.6*np.clip((yy-r.uniform(.0, .05))/.07, 0, 1); a = np.maximum(a, np.exp(-((xx-cx[:, None])/g)**2)*f[:, None])
    y, x = np.mgrid[0:h, 0:w]; a = np.maximum(a, np.exp(-(((x-w*.47)/(w*.24))**2+((y-h*.10)/(h*.10))**2)**2)); n = np.asarray(Image.fromarray((r.random((h//4+1, w//3+1))*255).astype(np.uint8)).resize((w, h), 3))/255
    a = np.clip((a*(.55+.8*n)-.32)*2.6, 0, .93); return Image.fromarray(np.dstack([np.full_like(a, c) for c in color]+[a*255]).astype(np.uint8), 'RGBA')


def estrella(n=256, sem=5):
    """vidrio estrellado: líneas claras sobre transparente"""
    i, d = lienzo(n, n, (225, 235, 240, 0)); r = random.Random(sem); c = (n*.52, n*.47); ang = [2*math.pi*k/13+r.uniform(-.16, .16) for k in range(13)]; pts = []
    for a in ang:
        q = [c]; R = 0; L = n*r.uniform(.25, .52)
        while R < L: R += n*.055; q.append((c[0]+R*math.cos(a+r.uniform(-.06, .06)), c[1]+R*math.sin(a+r.uniform(-.06, .06))))
        d.line(q, fill=(228, 238, 243, 255), width=2); pts.append(q)
    for k in range(13):
        for j in (1, 2, 4):
            a, b = pts[k], pts[(k+1) % 13]
            if j < len(a) and j < len(b) and r.random() < .8: d.line((a[j], b[j]), fill=(228, 238, 243, 255), width=2 if j < 3 else 1)
    return i


def bolsa(nombre, c1, c2, frase, sem=0):
    """frente de una bolsa de botana inventada"""
    w, h = 180, 240; i, d = lienzo(w, h, (*c1, 255)); r = random.Random(sem); d.ellipse((-40, 96, w+40, h+90), fill=(*c2, 255))
    for _ in range(9): x, y, t = r.uniform(20, w-20), r.uniform(140, 214), r.uniform(12, 20); d.ellipse((x-t, y-t*.7, x+t, y+t*.7), fill=(236, 186, 84, 255), outline=(170, 110, 30, 255), width=2)
    d.polygon([(8, 48), (w-8, 34), (w-8, 98), (8, 112)], fill=(250, 246, 232, 255)); texto(d, (w/2, 74), nombre, 'b', 44, (*[int(c*.55) for c in c1], 255), ancho=w-28); texto(d, (w/2, 124), frase, 'n', 17, (255, 255, 255, 255), ancho=w-20); texto(d, (w-10, h-12), '45 g', 'n', 14, (255, 255, 255, 255), 'rm'); d.rectangle((0, 0, w, 10), fill=(205, 208, 212, 255)); d.rectangle((0, h-8, w, h), fill=(205, 208, 212, 255)); return i


def lata(nombre, c1, c2):
    w, h = 360, 170; i, d = lienzo(w, h, (*c1, 255)); d.polygon([(0, 120), (w, 60), (w, 100), (0, 160)], fill=(*c2, 255)); [texto(d, (w*x, 70), nombre, 'b', 46, (250, 250, 245, 255), ancho=w*.42) for x in (.25, .75)]; [texto(d, (w*x, 112), 'refresco 355 ml', 'n', 15, (250, 250, 245, 255)) for x in (.25, .75)]; return i


def aro(n, R, textos, color=(38, 40, 44, 255), marcas=72, tam=20, tipo='m', r0=.93, r1=.985):
    """escala circular grabada: rayitas cada cierto ángulo y palabras que siguen el aro. textos: [(ángulo, texto)], R en fracción del radio"""
    i, d = lienzo(n, n, (*color[:3], 0)); c = n/2
    for k in range(marcas):
        a = 2*math.pi*k/marcas; b = r0-(.03 if k % 6 == 0 else 0); d.line((c+c*b*math.cos(a), c+c*b*math.sin(a), c+c*r1*math.cos(a), c+c*r1*math.sin(a)), fill=color, width=max(2, n//300))
    f = fuente(tipo, tam)
    for a0, t in textos:
        paso = 1.12*d.textlength('M', font=f)/(c*R); a = math.radians(a0)-paso*(len(t)-1)/2
        for ch in t:
            g = Image.new('RGBA', (tam*2, tam*2), (*color[:3], 0)); ImageDraw.Draw(g).text((tam, tam), ch, font=f, fill=color, anchor='mm'); g = g.rotate(-math.degrees(a)-90, resample=3); i.alpha_composite(g, (int(c+c*R*math.cos(a)-tam), int(c+c*R*math.sin(a)-tam))); a += paso
    return i


def tira_digitos(paso=40, alto=44):
    """los números de una rueda de combinación, acostados para enrollarlos"""
    i, d = lienzo(paso*10, alto, (16, 16, 18, 255))
    for k in range(10):
        g = Image.new('RGBA', (alto, paso), (16, 16, 18, 255)); texto(ImageDraw.Draw(g), (alto/2, paso/2), str(k), 'b', int(paso*.8), (226, 226, 222, 255)); i.paste(g.rotate(90, expand=True), (paso*k, 0)); d.line((paso*k, 0, paso*k, alto), fill=(70, 70, 74, 255), width=2)
    return i


def lineas(w, h, trazos, color=(20, 21, 24, 235), grosor=3):
    """juntas de panel: líneas finas sobre transparente. trazos en fracción de 0 a 1"""
    i, d = lienzo(w, h, (*color[:3], 0))
    for tr in trazos: d.line([(x*w, y*h) for x, y in tr], fill=color, width=grosor, joint='curve')
    return i
