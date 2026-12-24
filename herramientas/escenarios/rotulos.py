"""Letreros, hojas, pantallas, carteles y manchas dibujados con PIL (van a un solo atlas por escenario)."""
import math, random
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

I = "/usr/share/fonts/opentype/inter/"
FU = {"normal": I + "Inter-SemiBold.otf", "negra": I + "Inter-Black.otf", "fina": I + "Inter-Regular.otf", "mano": I + "InterDisplay-MediumItalic.otf",
      "maquina": "/usr/share/fonts/truetype/liberation/LiberationMono-Bold.ttf", "maquina2": "/usr/share/fonts/truetype/liberation/LiberationMono-Regular.ttf"}


def fuente(t, px): return ImageFont.truetype(FU[t], max(6, int(px)))


def rgb(h): return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4)) if isinstance(h, str) else h


def usar(im, sem=0, fuerza=1.0):
    """le quita lo nuevo: manchas suaves, orillas sucias y rayitas."""
    r = np.random.default_rng(sem); w, h = im.size; a = np.asarray(im.convert("RGB"), float)
    m = Image.fromarray((r.random((max(3, h//24), max(3, w//24)))*255).astype(np.uint8)).resize((w, h), Image.BICUBIC); m = np.asarray(m, float)/255
    y, x = np.mgrid[0:h, 0:w]; b = np.minimum(np.minimum(x, w - 1 - x)/w, np.minimum(y, h - 1 - y)/h); o = np.exp(-b*22)
    a = a*(1 - fuerza*(.13*np.clip(m*1.6 - .6, 0, 1) + .14*o*m)[..., None]); q = Image.fromarray(a.clip(0, 255).astype(np.uint8)); d = ImageDraw.Draw(q)
    for _ in range(int(6*fuerza)):
        x, y = r.random()*w, r.random()*h; L = r.random()*w*.25; g = r.random()*6.3; c = q.getpixel((min(w - 1, int(x)), min(h - 1, int(y)))); d.line((x, y, x + L*math.cos(g), y + L*math.sin(g)), fill=tuple(min(255, int(v*1.12 + 12)) for v in c))
    return q


def centrado(d, caja, txt, f, fill, inter=1.12):
    x0, y0, x1, y1 = caja; ls = txt.split("\n"); a, b = f.getmetrics(); H = (a + b)*inter; y = (y0 + y1)/2 - H*len(ls)/2
    for l in ls: d.text(((x0 + x1)/2, y + H/2), l, font=f, fill=fill, anchor="mm"); y += H


def cabe(txt, tipo, w, h):
    p = h; ls = txt.split("\n")
    while p > 6:
        f = fuente(tipo, p)
        if max(f.getlength(l) for l in ls) <= w and p*1.2*len(ls) <= h*1.15: return f
        p -= 1 if p < 40 else 3
    return fuente(tipo, 6)


def letrero(txt, w, h, fondo="1f4f8f", letra="f2f2ee", tipo="normal", marco=None, icono=None, margen=.12):
    """w, h en pixeles"""
    im = Image.new("RGB", (w, h), rgb(fondo)); d = ImageDraw.Draw(im); m = int(h*margen); x = m*1.4
    if marco: d.rectangle((2, 2, w - 3, h - 3), outline=rgb(marco), width=max(1, h//26))
    if icono: icono(d, (m, m, h - m, h - m), rgb(letra)); x = h
    f = cabe(txt, tipo, w - x - m*1.4, h - 2*m); centrado(d, (x, 0, w - m, h), txt, f, rgb(letra)); return usar(im, len(txt))


def corredor(d, c, col):
    x0, y0, x1, y1 = c; u = (x1 - x0)/10; p = lambda a, b: (x0 + a*u, y0 + b*u); g = max(1, int(u*1.1))
    d.ellipse((*p(5.4, .3), *p(7.2, 2.1)), fill=col); d.line([p(5.6, 2.6), p(4.4, 5.6)], fill=col, width=int(g*1.6)); d.line([p(4.4, 5.6), p(6.2, 7.2), p(5.8, 9.6)], fill=col, width=g); d.line([p(4.4, 5.6), p(3.2, 7.8), p(.8, 7.9)], fill=col, width=g)
    d.line([p(5.6, 2.8), p(7.4, 4.4), p(9.0, 3.7)], fill=col, width=g); d.line([p(5.4, 2.8), p(3.2, 3.2), p(2.2, 5)], fill=col, width=g)


def salida(): return letrero("SALIDA", 200, 84, "0d8a3c", "ffffff", "negra", icono=corredor)


def a_mano(d, x, y, txt, px, col, sem=0, inter=1.25):
    """letra «a mano»: cada letra un poco chueca"""
    r = random.Random(sem); f = fuente("mano", px); x0 = x
    for l in txt.split("\n"):
        x = x0; dy = 0
        for ch in l:
            if ch != " ":
                g = Image.new("L", (int(px*1.6), int(px*1.7)), 0); ImageDraw.Draw(g).text((px*.3, px*.15), ch, font=f, fill=255); g = g.rotate(r.uniform(-7, 7), resample=Image.BICUBIC); dy = dy*.6 + r.uniform(-.05, .05)*px; d._image.paste(col, (int(x - px*.3), int(y + dy - px*.15)), g)
            x += f.getlength(ch)*r.uniform(.96, 1.06)
        y += px*inter


def hoja(sem=0, tipo=None, w=108, h=140):
    r = random.Random(sem); tipo = tipo or r.choice(["texto", "texto", "cuadros", "examen", "grafica", "raya"]); im = Image.new("RGB", (w, h), (243, 240, 231)); d = ImageDraw.Draw(im)
    if tipo == "cuadros":
        for x in range(0, w, 7): d.line((x, 0, x, h), fill=(197, 211, 226))
        for y in range(0, h, 7): d.line((0, y, w, y), fill=(197, 211, 226))
    if tipo == "raya":
        for y in range(16, h, 9): d.line((0, y, w, y), fill=(180, 200, 222))
        d.line((14, 0, 14, h), fill=(224, 150, 150))
    if tipo in ("texto", "examen"):
        d.rectangle((14, 12, w*.7, 17), fill=(60, 60, 66)); y = 26
        while y < h - 14:
            d.line((14, y, 14 + (w - 28)*(1 if r.random() < .75 else r.uniform(.3, .8)), y), fill=(128, 128, 132), width=2); y += 7 if r.random() < .85 else 13
        if tipo == "examen": a_mano(d, w*.70, 6, r.choice(["7.5", "5", "8", "6.2"]), 22, (190, 30, 30), sem)
    elif tipo == "grafica":
        d.line((20, 20, 20, h - 34), fill=(50, 50, 60), width=2); d.line((20, h - 34, w - 12, h - 34), fill=(50, 50, 60), width=2)
        d.line([(20 + i*3, h - 40 - 60*(1/(1 + math.exp(-(i - 13)/3)))) for i in range(26)], fill=(40, 80, 170), width=2)
    else:
        y = 20
        while y < h - 12:
            x = 18; 
            while x < w*r.uniform(.5, .95): L = r.uniform(5, 16); d.line([(x + k*2, y + r.uniform(-2.2, 2.2)) for k in range(int(L/2) + 1)], fill=(44, 56, 120)); x += L + 4
            y += 9
    return usar(im, sem, .9)


def cartel(titulo, sub="", fondo="d9691e", letra="fff7ea", sem=0, w=170, h=230):
    r = random.Random(sem); im = Image.new("RGB", (w, h), rgb(fondo)); d = ImageDraw.Draw(im); c = np.array(rgb(fondo))
    for k in range(5): q = tuple(int(v) for v in np.clip(c*r.uniform(.6, 1.35), 0, 255)); a = r.uniform(.2, .75)*w; x, y = r.uniform(-20, w), r.uniform(h*.35, h); d.ellipse((x - a/2, y - a/2, x + a/2, y + a/2), fill=q)
    d.rectangle((0, 0, w, h*.40), fill=rgb(fondo)); f = cabe(titulo, "negra", w*.86, h*.32); centrado(d, (0, h*.03, w, h*.38), titulo, f, rgb(letra))
    if sub: d.rectangle((0, h*.84, w, h), fill=(24, 26, 30)); centrado(d, (0, h*.84, w, h), sub, cabe(sub, "normal", w*.9, h*.11), (240, 240, 236))
    return usar(im, sem)


def reloj(h=10, m=9, px=150):
    im = Image.new("RGB", (px, px), (238, 237, 230)); d = ImageDraw.Draw(im); c = px/2
    for k in range(60): a = k*math.pi/30; r1 = c*(.90 if k % 5 else .82); d.line((c + r1*math.sin(a), c - r1*math.cos(a), c + c*.94*math.sin(a), c - c*.94*math.cos(a)), fill=(40, 40, 44), width=1 if k % 5 else 3)
    for k in range(1, 13): a = k*math.pi/6; d.text((c + c*.68*math.sin(a), c - c*.68*math.cos(a)), str(k), font=fuente("normal", px*.115), fill=(30, 30, 34), anchor="mm")
    for a, L, g in ((2*math.pi*((h % 12) + m/60)/12, .46, 6), (2*math.pi*m/60, .72, 4)): d.line((c, c, c + c*L*math.sin(a), c - c*L*math.cos(a)), fill=(20, 20, 22), width=g)
    d.line((c, c, c + c*.7*math.sin(3.6), c - c*.7*math.cos(3.6)), fill=(180, 30, 26), width=2); d.ellipse((c - 5, c - 5, c + 5, c + 5), fill=(20, 20, 22)); return im


def pizarron(tipo="503", w=960, h=290):
    """pizarrón blanco borrado a medias; el 503 lleva las flechas de Ortega."""
    r = random.Random(7); im = Image.new("RGB", (w, h), (238, 241, 242)); g = Image.new("RGB", (w, h), (238, 241, 242)); d = ImageDraw.Draw(g)
    for _ in range(26): x, y = r.uniform(0, w), r.uniform(0, h); c = r.choice([(120, 140, 200), (190, 130, 130), (130, 160, 140)]); d.line([(x + k*9, y + r.uniform(-9, 9)) for k in range(int(r.uniform(4, 16)))], fill=c, width=4)
    im = Image.blend(im, g.filter(ImageFilter.GaussianBlur(9)), .75); d = ImageDraw.Draw(im); az, ro, ne = (28, 52, 140), (178, 30, 34), (32, 34, 38)
    def flecha(x0, y0, x1, y1, c, g=4):
        d.line((x0, y0, x1, y1), fill=c, width=g); a = math.atan2(y1 - y0, x1 - x0)
        for s in (-.45, .45): d.line((x1, y1, x1 - 16*math.cos(a + s), y1 - 16*math.sin(a + s)), fill=c, width=g)
    if tipo == "503":                       # Ecuaciones Diferenciales: cualquier cosa se entiende con suficientes flechas
        a_mano(d, 34, 20, "Ecuaciones Diferenciales", 30, az, 1); a_mano(d, 40, 76, "dy/dx = ky", 44, ne, 2); flecha(285, 104, 372, 104, ro); a_mano(d, 392, 76, "y = Ce^(kx)", 44, ne, 3)
        flecha(150, 128, 120, 186, az); flecha(190, 128, 250, 186, az); a_mano(d, 60, 192, "dy/y", 38, ne, 5); flecha(158, 214, 218, 214, ro); a_mano(d, 232, 192, "k dx", 38, ne, 6); flecha(330, 214, 420, 160, ro); flecha(470, 200, 480, 134, az); a_mano(d, 410, 206, "ln y = kx + c", 34, az, 7)
        x0, y0 = 690, 250; flecha(x0, y0, x0, 40, ne); flecha(x0, y0, 930, y0, ne); d.line([(x0 + 6 + i*3, y0 - 6 - 180*(math.exp(i/22) - 1)/(math.exp(70/22) - 1)) for i in range(71)], fill=ro, width=5)
        for k in range(5): flecha(712 + k*40, 60 + k*6, 734 + k*36, 112 + k*17, az, 3)
    elif tipo == "407":
        a_mano(d, 40, 26, "Cálculo · repaso", 36, az, 21); a_mano(d, 50, 92, "∂f/∂x = 2Ax + Dy", 34, ne, 22); a_mano(d, 50, 146, "∂f/∂y = 2By + Dx", 34, ne, 23); a_mano(d, 560, 60, "NO ABRIR\nLA PUERTA", 52, ro, 24); d.line((556, 200, 860, 192), fill=ro, width=6)
    elif tipo == "lab":
        a_mano(d, 40, 24, "Lote AV-7", 40, ro, 31); a_mano(d, 330, 40, "C6H12O6 + 6O2 → 6CO2 + 6H2O", 32, az, 33); flecha(340, 200, 520, 200, ne); a_mano(d, 540, 176, "asentar 10 min", 32, ro, 34); [d.ellipse((620 + k*70, 100, 660 + k*70, 140), outline=az, width=4) for k in range(4)]
    else:
        a_mano(d, 40, 30, r.choice(["Entrega: lunes", "Equipos de 4", "Tarea p. 118"]), 44, az, 41); a_mano(d, 60, 110, "1. Introducción\n2. Marco teórico\n3. Conclusiones", 32, ne, 42)
    return im


def monitor(tipo="escritorio", w=200, h=124):
    im = Image.new("RGB", (w, h), (10, 24, 38)); d = ImageDraw.Draw(im)
    if tipo == "error": d.rectangle((0, 0, w, h), fill=(16, 60, 150)); a_mano(d, 16, 20, ":(", 30, (230, 236, 250), 1); [d.line((18, 66 + k*10, 18 + 120 - k*22, 66 + k*10), fill=(200, 214, 240), width=3) for k in range(4)]
    elif tipo == "tabla":
        d.rectangle((0, 0, w, 14), fill=(34, 86, 138))
        for k in range(8): d.line((6, 24 + k*12, w - 6, 24 + k*12), fill=(60, 92, 120)); [d.line((10 + j*40, 30 + k*12, 10 + j*40 + 10 + (k*7 + j*13) % 22, 30 + k*12), fill=(170, 200, 214), width=3) for j in range(5)]
    elif tipo == "camaras":
        for k in range(4): x, y = (k % 2)*w/2, (k//2)*h/2; d.rectangle((x + 2, y + 2, x + w/2 - 3, y + h/2 - 3), fill=((20, 30, 28), (44, 50, 46), (34, 38, 38), (8, 8, 8))[k]); d.polygon([(x + 8, y + h/2 - 6), (x + w*.2, y + h*.18), (x + w*.3, y + h*.18), (x + w/2 - 8, y + h/2 - 6)], fill=((60, 74, 66), (82, 88, 80), (70, 72, 70), (14, 14, 14))[k])
        d.text((w*.75, h*.75), "SIN SEÑAL", font=fuente("maquina", 11), fill=(190, 60, 50), anchor="mm")
    elif tipo == "verde":
        d.rectangle((0, 0, w, h), fill=(6, 34, 18)); d.line([(6 + i*4, h*.6 - 30*math.exp(-((i - 24)/5)**2) - 14*math.exp(-((i - 36)/3)**2)) for i in range(47)], fill=(90, 255, 140), width=3); d.text((10, 8), "AV-7", font=fuente("maquina", 18), fill=(110, 255, 150))
    else:
        for y in range(h): d.line((0, y, w, y), fill=(18 + y//6, 60 + y//3, 104 + y//3))
        d.rectangle((0, h - 12, w, h), fill=(16, 20, 28)); [d.rectangle((8, 8 + k*22, 20, 20 + k*22), fill=(210, 190, 90)) for k in range(4)]
    return im


# ------------------------------------------------------------------ calcas con transparencia
def _campo(sem, w, h, b=2.2, fmax=60):
    r = np.random.default_rng(sem); F = np.fft.fft2(r.standard_normal((h, w))); fy, fx = np.fft.fftfreq(h)*h, np.fft.fftfreq(w)*w; f = np.sqrt(fx[None]**2 + fy[:, None]**2); f[0, 0] = 1; x = np.real(np.fft.ifft2(F/f**(b/2)*np.exp(-(f/fmax)**2))); a, c = np.percentile(x, (1, 99)); return np.clip((x - a)/(c - a), 0, 1)


def _rgba(col, al):
    h, w = al.shape; o = np.empty((h, w, 4)); o[..., :3] = col if np.ndim(col) == 3 else np.array(col); o[..., 3] = al*255; return Image.fromarray(o.clip(0, 255).astype(np.uint8), "RGBA")


def sangre(sem=0, tipo="charco", w=256, h=256):
    """charco | arrastre | salpicadura | mano (sangre media, seca en las orillas, sin gore)"""
    r = random.Random(sem); S = 2; im = Image.new("L", (w*S, h*S), 0); d = ImageDraw.Draw(im); W, H = w*S, h*S
    def gota(x, y, a): d.ellipse((x - a, y - a, x + a, y + a), fill=255)
    if tipo == "charco":
        for _ in range(16): g = r.uniform(0, 6.3); q = r.uniform(0, .20)*W; gota(W/2 + q*math.cos(g), H/2 + q*math.sin(g)*.8, r.uniform(.06, .16)*W)
        for _ in range(34): g = r.uniform(0, 6.3); q = r.uniform(.26, .47)*W; gota(W/2 + q*math.cos(g), H/2 + q*math.sin(g), r.uniform(.003, .018)*W)
    elif tipo == "arrastre":
        for k in range(26): y = H*(.30 + .4*k/26) + r.uniform(-8, 8); x0 = W*r.uniform(.03, .16); x1 = W*r.uniform(.55, .98); d.line([(x0 + (x1 - x0)*t/12, y + math.sin(t/3 + k*.05)*H*.05) for t in range(13)], fill=r.randint(110, 255), width=int(r.uniform(3, H*.035)))
        for _ in range(9): gota(W*.12 + r.uniform(-.05, .09)*W, H*r.uniform(.32, .68), r.uniform(.02, .06)*W)
    elif tipo == "mano":
        gota(W*.45, H*.62, W*.13)
        for k, (g, L) in enumerate(((-2.6, .22), (-2.0, .33), (-1.6, .36), (-1.2, .33), (-.45, .26))): d.line((W*.45, H*.62, W*.45 + math.cos(g)*L*W, H*.62 + math.sin(g)*L*H), fill=240, width=int(W*.062)); gota(W*.45 + math.cos(g)*L*W, H*.62 + math.sin(g)*L*H, W*.034)
        for k in range(5): x = W*(.33 + .06*k); d.line((x, H*.7, x + 4, H*r.uniform(.78, .98)), fill=190, width=5)
    else:
        g0 = r.uniform(0, 6.3)
        for _ in range(90): q = abs(r.gauss(0, .24))*W; g = g0 + r.gauss(0, .5); x, y = W*.25 + q*math.cos(g)*1.4, H*.5 + q*math.sin(g); a = r.uniform(.003, .022)*W; d.ellipse((x - a*2, y - a, x + a*2, y + a), fill=255)
    a = np.asarray(im.filter(ImageFilter.GaussianBlur(3)).resize((w, h), Image.LANCZOS), float)/255; n = _campo(sem, w, h, 1.6, 90); a = np.clip((a + (n - .5)*.5 - .30)*4.5, 0, 1)
    gr = np.asarray(Image.fromarray((a*255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(5)), float)/255; c = np.array((98, 4, 3))[None, None]*(1 - .55*gr[..., None]) + np.array((30, 3, 3))*(.4*gr[..., None]) + n[..., None]*14
    return _rgba(c, a*(.86 + .12*gr))


def mugre(sem=0, tipo="mancha", w=256, h=256, col=(58, 50, 40), fuerza=.55):
    n = _campo(sem, w, h, 2.0, 70); y, x = np.mgrid[0:h, 0:w]; u, v = x/w, y/h; b = np.minimum(np.minimum(u, 1 - u), np.minimum(v, 1 - v))
    if tipo == "chorreo":
        r = np.random.default_rng(sem); p = np.interp(np.arange(w), np.linspace(0, w, 40), r.random(40)); q = np.interp(np.arange(w), np.linspace(0, w, 90), r.random(90)); L = .25 + .75*p*q; a = np.clip(1 - v/L[None], 0, 1)**1.2*(.45 + .55*n)*np.clip(b*12, 0, 1)**.3*(v > .004); a *= np.clip(np.minimum(u, 1 - u)*8, 0, 1)
    elif tipo == "llanta":
        a = np.exp(-((u - .5 - .05*np.sin(v*5))/.16)**4)*(.5 + .5*(np.sin(v*h*.9) > -.3))*(.35 + .65*n)*np.clip(np.minimum(v, 1 - v)*5, 0, 1)
    elif tipo == "polvo":
        g = ((u - .5)/.42)**2 + ((v - .5)/.40)**2; a = np.clip(1.15 - g + (n - .5)*.9, 0, 1)**1.3
    else:
        g = ((u - .5)/.40)**2 + ((v - .5)/.40)**2; a = np.clip((1.05 - g + (n - .5)*1.3)*1.6, 0, 1)
    return _rgba(col, np.clip(a, 0, 1)*fuerza)


def grieta(sem=0, w=256, h=256):
    r = random.Random(sem); im = Image.new("L", (w*2, h*2), 0); d = ImageDraw.Draw(im)
    def rama(x, y, g, L, a):
        while L > 0: nx, ny = x + math.cos(g)*14, y + math.sin(g)*14; d.line((x, y, nx, ny), fill=255, width=max(1, int(a))); x, y = nx, ny; g += r.gauss(0, .38); L -= 14; a *= .985; (r.random() < .09 and a > 1.6) and rama(x, y, g + r.choice((-1, 1))*r.uniform(.5, 1.1), L*.5, a*.7)
    rama(w*.1, h*r.uniform(.6, 1.4), r.uniform(-.2, .2), w*1.7, 5); return _rgba((24, 22, 20), np.asarray(im.resize((w, h), Image.LANCZOS), float)/255*.85)


def hojarasca(sem=0, w=256, h=256):
    r = random.Random(sem); im = Image.new("RGBA", (w*2, h*2), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    for _ in range(70):
        x, y = r.gauss(w, w*.36), r.gauss(h, h*.36); g = r.uniform(0, 6.3); L = r.uniform(9, 19); e = (math.cos(g)*L, math.sin(g)*L); t = (-e[1]*.38, e[0]*.38); c = r.choice([(126, 84, 38), (150, 108, 52), (96, 66, 34), (120, 112, 52)]); d.polygon([(x - e[0], y - e[1]), (x + t[0], y + t[1]), (x + e[0], y + e[1]), (x - t[0], y - t[1])], fill=c + (255,)); d.line((x - e[0], y - e[1], x + e[0], y + e[1]), fill=(70, 48, 26, 255), width=1)
    return im.resize((w, h), Image.LANCZOS)
