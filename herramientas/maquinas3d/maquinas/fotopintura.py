"""Pintura del camión con la propia imagen: cada textura se llena preguntando qué color tiene ese punto en la foto.
Lo que tapan las cadenas se rellena con lo que hay al lado, se le quita la luz de la toma y lo que la imagen no enseña se pinta con ruido."""
import numpy as np, cv2, os
from .horneado import fbm, paso, rellena, srgb, normal_de_altura, _h


# ---------------------------------------------------------------- rasterizado
def rasteriza(P, T, W, H, holgura=0., prof=None):
    """P = puntos 2D en pixeles, T = triángulos. Regresa índice de triángulo por pixel y los tres pesos. prof = profundidad por punto (gana el más cercano)."""
    idx = np.full((H, W), -1, np.int32); wa = np.zeros((H, W), np.float32); wb = np.zeros((H, W), np.float32); Z = np.full((H, W), np.inf, np.float32) if prof is not None else None; A = P[T]; lo = np.floor(A.min(1) - holgura).astype(int); hi = np.ceil(A.max(1) + holgura).astype(int); lo = np.maximum(lo, 0); hi[:, 0] = np.minimum(hi[:, 0], W - 1); hi[:, 1] = np.minimum(hi[:, 1], H - 1)
    den = (A[:, 1, 0] - A[:, 0, 0]) * (A[:, 2, 1] - A[:, 0, 1]) - (A[:, 1, 1] - A[:, 0, 1]) * (A[:, 2, 0] - A[:, 0, 0]); X_ = np.arange(W, dtype=np.float64); Y_ = np.arange(H, dtype=np.float64)[:, None]; mej = np.full((H, W), -np.inf, np.float32) if holgura else None
    for i in np.where((np.abs(den) > 1e-9) & (hi >= lo).all(1))[0]:
        (x0, y0), (x1, y1) = lo[i], hi[i]; a, b, c = A[i]; X, Y = X_[x0:x1 + 1], Y_[y0:y1 + 1]; w1 = ((X - a[0]) * (c[1] - a[1]) - (Y - a[1]) * (c[0] - a[0])) / den[i]; w2 = ((b[0] - a[0]) * (Y - a[1]) - (b[1] - a[1]) * (X - a[0])) / den[i]; w0 = 1 - w1 - w2; mn = np.minimum(np.minimum(w0, w1), w2); s = (slice(y0, y1 + 1), slice(x0, x1 + 1))
        if holgura:
            e = holgura / max(np.sqrt(abs(den[i])), .5); q = (mn > -e) & (np.minimum(mn, 0) > mej[s]); mej[s][q] = np.minimum(mn, 0)[q]
        else:
            q = mn >= -1e-6
            if prof is not None: z = 1 / (w0 / prof[T[i, 0]] + w1 / prof[T[i, 1]] + w2 / prof[T[i, 2]]); q &= z < Z[s]; Z[s][q] = z[q]
        idx[s][q] = i; wa[s][q] = w1[q]; wb[s][q] = w2[q]
    return idx, wa, wb, Z


def tapa_hoyos(I, ok, detalle=True):
    """rellena lo que no es válido: el tono sale de una pirámide y el grano se copia de un pedazo vecino"""
    I = I.astype(np.float32); w = ok.astype(np.float32); pir = [(I * w[..., None], w)]
    while min(pir[-1][1].shape) > 2: a, b = pir[-1]; pir.append((cv2.pyrDown(a), cv2.pyrDown(b)))
    F = pir[-1][0] / np.maximum(pir[-1][1], 1e-6)[..., None]
    for a, b in pir[-2::-1]: up = cv2.pyrUp(F, dstsize=(b.shape[1], b.shape[0])); k = np.clip(b * 1.0, 0, 1)[..., None]; F = a / np.maximum(b, 1e-6)[..., None] * k + up * (1 - k)
    out = np.where(ok[..., None], I, F)
    if detalle and ok.sum() > 400:
        L = I.mean(2); w4 = np.maximum(cv2.GaussianBlur(w, (0, 0), 4), .02); alto = np.where(ok, np.clip(L - cv2.GaussianBlur(L * w, (0, 0), 4) / w4, -.09, .09), 0); fuerza = np.sqrt(cv2.GaussianBlur(alto ** 2 * w, (0, 0), 26) / np.maximum(cv2.GaussianBlur(w, (0, 0), 26), 1e-3))
        r = np.random.default_rng(5).normal(size=ok.shape).astype(np.float32); g = sum(k * x / x.std() for k, x in ((.75, cv2.GaussianBlur(r, (0, 0), 1.1)), (.65, cv2.GaussianBlur(r, (0, 0), 3.4)))); out = np.where(ok[..., None], out, out * (1 + (g * np.minimum(fuerza, .05) / np.maximum(F.mean(2), .05))[..., None] * .35))
    return out


lineal = lambda x: np.where(x <= .04045, x / 12.92, ((x + .055) / 1.055) ** 2.4)


class Fotopintura:
    """escena = lista de (V mm, T, capa por triángulo) con todo en su lugar; capas = nombres. La primera colocación de cada pieza es la que se ve en la imagen."""
    # colores lineales de respaldo, por si la imagen no enseña nada de ese material: color, rugosidad, metal
    TABLA = dict(amarillo=((.56, .27, .028), .70, 0.), negro=((.021, .021, .022), .62, 0.), negro_mate=((.013, .0125, .012), .85, 0.), moldura=((.03, .03, .031), .62, 0.), goma=((.017, .016, .016), .75, 0.), oxido=((.085, .052, .038), .88, .08), hierro=((.052, .042, .036), .8, .2), vidrio=((.011, .0145, .0165), .08, 0.), herraje=((.075, .058, .047), .7, .4), lamina=((.12, .12, .12), .70, .05), lamina_techo=((.118, .117, .115), .88, 0.), cromo=((.42, .42, .41), .25, .95), claro_metal=((.56, .56, .55), .5, .2), espejo=((.55, .57, .6), .06, 1.), hueco=((.004, .004, .004), .95, 0.),
        rojo_luz=((.22, .010, .010), .34, 0.), ambar=((.52, .15, .012), .34, 0.), ambar_rojo=((.30, .055, .012), .34, 0.), faro=((.55, .56, .55), .14, .3), lona_azul=((.030, .062, .112), .88, 0.), costal=((.235, .200, .150), .95, 0.), hule=((.020, .020, .021), .6, 0.), tubo_gris=((.17, .16, .145), .6, .2), cuerda=((.28, .22, .14), .95, 0.), llanta=((.040, .0385, .037), .9, 0.), rin=((.10, .075, .058), .75, .3), asiento=((.03, .035, .05), .8, 0.), interior_c=((.085, .085, .070), .9, 0.), cadena=((.092, .060, .047), .52, .45), perno=((.150, .130, .112), .46, .45))
    SIN_FOTO = {'hierro', 'hueco', 'espejo', 'llanta', 'rin', 'asiento', 'interior_c', 'cuerda', 'cadena', 'perno'}
    DE_TABLA = {'negro', 'negro_mate', 'goma', 'moldura', 'hierro', 'hueco', 'llanta', 'rin', 'cadena', 'espejo', 'cuerda', 'asiento', 'interior_c', 'vidrio', 'claro_metal', 'perno'}        # su respaldo es el de la tabla, no el de la imagen
    # la franja cromada de abajo del parabrisas: altura (mm) y color medido en la imagen, igual a todo lo ancho
    FRANJA = np.array([(1772, 60, 44, 34), (1768, 30, 20, 12), (1763, 26, 16, 8), (1758, 34, 19, 4), (1754, 54, 31, 6), (1750, 98, 68, 35), (1745, 128, 93, 55), (1741, 155, 120, 88), (1736, 176, 152, 132), (1733, 190, 176, 158), (1730, 170, 155, 143), (1726, 82, 71, 61), (1721, 42, 35, 28), (1718, 95, 88, 80), (1716, 114, 107, 100), (1711, 119, 110, 98), (1708, 92, 76, 55), (1706, 65, 45, 21), (1703, 100, 70, 28), (1700, 150, 108, 52), (1696, 185, 130, 50)], float)[::-1]
    ENCIMA = ('espejos', 'espejo_lejano', 'limpiadores', 'pala')              # lo que va por delante: de su orilla no se toma color para lo de atrás
    OSCURO = {'negro', 'goma', 'moldura', 'negro_mate'}                       # lo negro no lleva tinte: sus brillos los pone la luz
    LEJOS = {'vidrio_ventana_chofer', 'laminas_techo', 'limpiadores', 'trasera', 'bastidor', 'interior', 'rueda', 'rueda_doble', 'eslabon', 'ventana_chofer', 'canastilla', 'carga', 'tolva', 'escalon'}         # no salen (o salen muy chicas) en la imagen

    SUELTAS = {'rojo_luz', 'ambar', 'ambar_rojo', 'faro', 'vidrio', 'cromo', 'claro_metal', 'espejo'}        # si no hay buena vista de ellas, mejor el respaldo que el color de lo de junto

    def __init__(self, foto, imagen, escena, capas, ets, cadena='eslabon'):
        self.foto, self.capas, self.num, self.nue = foto, list(capas), {c: i for i, c in enumerate(capas)}, {e: i for i, e in enumerate(ets)}; I = cv2.imread(imagen).astype(np.float32) / 255; self.cruda = I[..., ::-1].copy(); I = np.clip(I + .55 * (I - cv2.GaussianBlur(I, (0, 0), 1.3)), 0, 1)[..., ::-1]; self.H, self.W = I.shape[:2]
        V, T, C, E, k = [], [], [], [], 0
        for v, t, c, e in escena: V.append(v); T.append(t + k); C.append(c); E.append(e); k += len(v)
        V, T, C, E = np.vstack(V), np.vstack(T), np.concatenate(C), np.concatenate(E); P, z = foto.proyecta(V); ok = (z[T] > 100).all(1); T, C, E = T[ok], C[ok], E[ok]; i, _, _, Z = rasteriza(P, T, self.W, self.H, prof=z); self.C = np.where(i >= 0, C[np.maximum(i, 0)], -1); self.E = np.where(i >= 0, E[np.maximum(i, 0)], -1); self.Z = Z
        self.I = I; self._cuadra(); self.cad = self.C == self.num[cadena]
        # la cadena y su sombra: todo lo que quede a menos de 21 mm de un eslabón
        if self.cad.any():
            d, et = cv2.distanceTransformWithLabels((~self.cad).astype(np.uint8), cv2.DIST_L2, 5, labelType=cv2.DIST_LABEL_PIXEL); zs = np.zeros(et.max() + 1, np.float32); zs[et[self.cad]] = self.Z[self.cad]; self.cad_ancha = d * zs[et] / foto.f < 21
        else: self.cad_ancha = self.cad
        self.cad_ancha = self.cad_ancha | (cv2.dilate(self.cad_ancha.astype(np.uint8), np.ones((11, 3), np.uint8), anchor=(1, 10)) > 0)          # la sombra cae hacia abajo
        e = [self.num[k] for k in self.ENCIMA if k in self.num]; self.encima = cv2.dilate(np.isin(self.C, e).astype(np.uint8), np.ones((9, 9), np.uint8)) > 0; self.placas = {}

    def _cuadra(self):
        """la esquina izquierda del camión sale unos pixeles más angosta en la imagen que en el modelo: lo que cae fuera no cuenta (se toma del lado derecho, en espejo)"""
        ys = np.array([200, 219, 235, 249, 270, 290, 325, 370, 400, 528, 608, 625, 745, 800, 885, 940]); foto = np.array([2109, 2131, 2152, 2168, 2181, 2187, 2190, 2192, 2199, 2207, 2212, 2204, 2199, 2199, 2215, 2215]); M = np.isin(self.C, [self.num[c] for c in ('copete', 'frente', 'jaula', 'cara', 'vidrio_frente') if c in self.num])
        for y in range(200, 940): x = int(np.interp(y, ys, foto)) - 2; q = M[y, x:].copy(); self.C[y, x:][q] = self.num['_copia']; self.E[y, x:][q] = -1

    # ------------------------------------------------------------ placa limpia de cada capa
    def placa(self, c, V=None, T=None, quita=None):
        """imagen donde solo está esa capa (o ese material de una capa: 'negro@copete'): sin cadenas ni nada encima, y extendida un poco más allá de su orilla"""
        if c in self.placas: return self.placas[c]
        if V is None: return None
        P, z = self.foto.proyecta(V); q = (z[T] > 100).all(1); x0, y0 = np.maximum(np.floor(P.min(0)).astype(int) - 22, 0); x1, y1 = np.minimum(np.ceil(P.max(0)).astype(int) + 22, [self.W, self.H]); s = (slice(y0, y1), slice(x0, x1)); vis = self.E[s] == self.nue[c] if '@' in c else self.C[s] == self.num[c]; elip = lambda k: cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (k, k)); ok = cv2.erode(vis.astype(np.uint8), elip(9 if c.startswith('letrero') else 5), borderValue=0) > 0; ok &= ~self.cad_ancha[s]
        if c.split('@')[-1] not in self.ENCIMA: ok &= ~self.encima[s]
        fondo = (self.C[s] < 0).astype(np.uint8)
        for k in (21, 15, 9):                                                    # junto a la silueta se cuela el pasto y la pared: se tira una franja, lo más ancha que se pueda
            q = ok & (cv2.dilate(fondo, elip(k)) == 0)
            if q.sum() > .62 * ok.sum(): ok = q; break
        I = self.I[s]
        if c.startswith('vidrio'):                                               # sin los alambres de la reja (esos ya están modelados): se cierran las rayas delgadas y oscuras, primero las paradas y luego las acostadas
            vis |= np.isin(self.E[s], [i for e_, i in self.nue.items() if e_.startswith('hierro@')]); ok = cv2.erode(vis.astype(np.uint8), elip(5), borderValue=0) > 0
            if ok.sum() < 90: self.placas[c] = None; return None
            I = self.cruda[s]; I = cv2.morphologyEx(cv2.morphologyEx(I, cv2.MORPH_CLOSE, np.ones((1, 7), np.uint8)), cv2.MORPH_CLOSE, np.ones((7, 1), np.uint8)); I = cv2.morphologyEx(cv2.morphologyEx(I, cv2.MORPH_OPEN, np.ones((1, 6), np.uint8)), cv2.MORPH_OPEN, np.ones((6, 1), np.uint8)); I = cv2.GaussianBlur(tapa_hoyos(I, ok, False), (0, 0), .9); self.placas[c] = (np.clip(I, 0, 1), x0, y0, vis, cv2.distanceTransform((~vis).astype(np.uint8), cv2.DIST_L2, 5)); return self.placas[c]
        if quita is not None: ok &= ~quita(I, ok)
        if ok.sum() < 90: self.placas[c] = None; return None
        self.placas[c] = (np.clip(tapa_hoyos(I, ok), 0, 1), x0, y0, ok, cv2.distanceTransform((~ok).astype(np.uint8), cv2.DIST_L2, 5)); return self.placas[c]

    def toma(self, c, X):
        """color (lineal) de los puntos X en la placa de la capa c; qué tan lejos (px) quedan de un pixel bueno; y si nada los tapa"""
        I, x0, y0, ok, lejos = self.placas[c]; P, z = self.foto.proyecta(X); p = (P - (x0, y0)).astype(np.float32); n = len(p); w = 4096; m = np.zeros((-(-n // w), w, 2), np.float32); m.reshape(-1, 2)[:n] = p; saca = lambda A, modo: cv2.remap(A, m[..., 0], m[..., 1], modo, borderMode=cv2.BORDER_REPLICATE).reshape(-1, *A.shape[2:])[:n]
        r = saca(I, cv2.INTER_CUBIC); d = saca(lejos, cv2.INTER_LINEAR); fuera = (p[:, 0] < 0) | (p[:, 1] < 0) | (p[:, 0] > I.shape[1] - 1) | (p[:, 1] > I.shape[0] - 1); d[fuera] = 99; q = np.clip(np.round(P).astype(int), 0, [self.W - 1, self.H - 1]); return lineal(np.clip(r, 0, 1)), d, z < self.Z[q[:, 1], q[:, 0]] + 45

    @staticmethod
    def luz(n):
        """cuánta luz de cielo nublado le toca a una cara, comparada con una pared (1)"""
        return np.clip((.5 * (1 + n[:, 2]) + .125 * (1 - n[:, 2])) / .625, .62, 1.6)


# ---------------------------------------------------------------- pintura de una hoja
SIMETRICAS = {'vidrio_frente', 'copete', 'visera', 'frente', 'cara', 'jaula', 'espejos', 'techo', 'pala', 'laminas_techo'}
ESPEJO = dict(pared_izq='pared', rieles_izq='rieles')
OXIDO = np.array([[.052, .027, .017], [.105, .046, .022], [.17, .078, .034], [.030, .021, .017]], np.float32)

def quita_letras(I, ok):
    """marca las letras oscuras de los letreros para borrarlas: se vuelven a rotular nítidas"""
    L = I @ np.array([.3, .59, .11], np.float32); m = np.median(L[ok]) if ok.any() else .5; return cv2.dilate((L < .80 * m).astype(np.uint8), np.ones((9, 9), np.uint8)) > 0


class Hoja:
    def __init__(self, d, foto):
        self.d, self.f = d, foto; self.n = len(d['pos']); self.mat = np.array([e.split('@')[0] for e in d['et']]); self.capa = np.array([e.split('@')[1] for e in d['et']]); self.col = np.zeros((self.n, 3), np.float32); self.w = np.zeros(self.n, np.float32)

    def de_la_foto(self, geo):
        """geo(capa) -> (V, T) de la capa donde se ve en la imagen"""
        d, f = self.d, self.f
        for i, (m_, c) in enumerate(zip(self.mat, self.capa)):
            src = ESPEJO.get(c, c); s = np.where(d['mat'] == i)[0]
            if src in f.LEJOS or (m_ in f.SIN_FOTO and (m_, c) != ('espejo', 'espejo_lejano')) or not len(s): continue
            if m_ == 'amarillo' and src == 'rieles': s = s[d['pos'][s][:, 2] > 1400]                              # las costillas: el color parejo y las sombras de su forma
            clave = f'{m_}@{src}'; junta = src.startswith(('letrero', 'vidrio')) or (f.E == f.nue.get(clave, -9)).sum() < 220
            if not junta and f.placa(clave, *geo(src)) is None: junta = True
            if junta:
                if m_ in f.SUELTAS and not src.startswith('vidrio'): continue
                clave = src
                if f.placa(src, *geo(src), quita_letras if src.startswith('letrero') else None) is None: continue
            minimo = .32 if c == 'carga' else .10; X, N = d['pos'][s], d['nor'][s]; hecho = np.zeros(len(s), bool); modos = [m for m in (1, -1) if (m > 0 and c not in ESPEJO) or (m < 0 and (c in SIMETRICAS or c in ESPEJO))]; V = {}; lado = d['pos'][s][:, 1]
            for m in modos: x = X * (1, m, 1); v = f.foto.C - x; V[m] = x, np.sum(N * (1, m, 1) * v, 1) / np.linalg.norm(v, axis=1)
            for ronda in (0, 1) if c != 'carga' else (0,):                                                   # primero lo que de veras se ve; luego lo rellenado, si queda cerca
                for m in modos:
                    x, nv = V[m]; q = np.where(~hecho & (nv > (minimo if ronda == 0 else -.4)) & ((c != 'espejos') | (m * lado < 0)))[0]          # los espejos se toman siempre del lado derecho
                    if not len(q): continue
                    r, lejos, libre = f.toma(clave, x[q]); w = ((lejos < .6) & libre).astype(np.float32) if ronda == 0 else 1 - paso(lejos, 14, 30); si = w > (.5 if ronda == 0 else .02); self.col[s[q[si]]] = r[si] / f.luz(N[q[si]])[:, None]; self.w[s[q[si]]] = w[si] * (paso(nv[q[si]], .30, .62) if c == 'carga' else 1); hecho[q[si]] = True

    def medianas(self, junta):
        for i, (m, c) in enumerate(zip(self.mat, self.capa)):
            q = (self.d['mat'] == i) & (self.w > .9)
            if q.sum() > 150: junta.setdefault(m, []).append((q.sum(), np.median(self.col[q], 0))); junta[(m, c)] = np.median(self.col[q], 0)

    def termina(self, base, ruta, N, letreros, ajuste={}):
        d, f = self.d, self.f; hay, pos, n, S, mi = d['hay'], d['pos'], d['nor'], np.clip(d['S'].astype(np.float32), 0, 1), d['mat']; esc = d['esc'][d['pie']].astype(np.float32); Q = pos + d['pie'][:, None].astype(np.float32) * 377.; S[(self.capa == 'eslabon')[mi]] = 1; ancha, rincon, orilla = S.T; tb = lambda m: f.TABLA.get(m, f.TABLA['lamina']); TB = np.array([(*(tb(m)[0] if m in f.DE_TABLA else base.get((m, c), base.get(m, tb(m)[0]))), *tb(m)[1:]) for m, c in zip(self.mat, self.capa)], np.float32)[mi]; es = lambda *k: np.isin(self.mat, k)[mi]; TB[es('claro_metal') & np.isin(self.capa, ['interior', 'escalon'])[mi], :3] *= .34          # adentro no le da el sol
        g1, g2, g3 = fbm(Q, 420, 4, 1), fbm(Q, 95, 4, 2), fbm(Q, 21, 3, 3); chorro = fbm(Q, (70, 70, 620), 3, 5); arriba = np.clip(n[:, 2], 0, 1)
        # lo que no enseña la imagen
        gr = np.where(es('llanta'), .10, np.where(es('vidrio', 'negro', 'goma', 'moldura'), .22, 1.)); c = TB[:, :3] * (1 + gr * ((g1 - .5) * .50 + (g2 - .5) * .50 + (g3 - .5) * .42))[:, None]; pintada = es('amarillo', 'lamina', 'lamina_techo') | np.char.startswith(self.mat, 'cofre')[mi]; e = paso(1 - orilla, .12, .55); lejos = np.isin(self.capa, list(f.LEJOS))[mi]; pared_ = (es('amarillo') & (arriba < .6)) * np.where(lejos | np.isin(self.capa, ['frente', 'copete', 'cara'])[mi], 1.35, np.where((self.capa == 'techo')[mi], .25, .55)); man = paso(fbm(Q, 64, 5, 7) + .34 * e + .22 * (1 - rincon) + .16 * (chorro - .5) + .10 * (g1 - .5) - .045 * pared_, .66, .80); ox = np.where(pintada, man * np.where(es('amarillo'), np.where(lejos, .95, .55), .85), 0); fierro = es('oxido', 'hierro', 'herraje', 'cadena', 'rin', 'claro_metal'); ox = np.where(fierro, .35 + .65 * paso(g2, .36, .66), ox)
        k = np.clip(fbm(Q, 36, 4, 9) * 3.2 - .55, 0, 2.999); i0 = k.astype(int); col_ox = OXIDO[i0] + (OXIDO[(i0 + 1) % 4] - OXIDO[i0]) * (k - i0)[:, None]; col_ox = np.where(fierro[:, None], TB[:, :3] * (.45 + 1.1 * col_ox / OXIDO.mean(0)), col_ox); c += (col_ox - c) * (ox * np.where(fierro, .75, .9))[:, None]
        sucio = np.clip((1 - rincon) * .95 + (1 - ancha) * .45 - .06 + .5 * paso(chorro, .52, .72) * (arriba < .5) * .6, 0, 1) * (.35 + .9 * g2); sucio *= ~es('hueco', 'espejo', 'faro', 'vidrio') * np.where(es('amarillo'), np.where(lejos, 1.35, np.where(np.isin(self.capa, ['frente', 'copete', 'cara', 'techo', 'rieles'])[mi], .34, .62)), np.where(es('llanta'), .35, 1.)); c += (np.array([.034, .027, .020]) - c) * (.62 * np.clip(sucio, 0, 1))[:, None]; polvo = paso(arriba, .35, .95) * paso(g2, .30, .70) * .45 * np.where(es('negro', 'goma', 'moldura', 'negro_mate'), .25, 1) + es('llanta') * .03 * g2; c += (np.array([.125, .105, .080]) - c) * (polvo * ~es('hueco', 'espejo', 'faro', 'rojo_luz', 'ambar', 'vidrio'))[:, None] * .8
        raya = paso(fbm(Q, (34, 34, 900), 4, 41), .50, .78) * (.35 + .65 * g2) + .55 * paso(fbm(Q, (15, 15, 420), 3, 43), .60, .82); bajo = 1 - paso(pos[:, 2], 700, 1500); c *= (1 - pared_ * np.clip(.40 * raya + .20 * (g1 - .3), 0, .62))[:, None]; c += (np.array([.120, .078, .040]) - c) * (pared_ * np.clip(.62 * bajo * (.45 + .9 * g2) + .10 * raya, 0, .8))[:, None]
        tela_ = es('costal', 'lona_azul', 'hule') & (self.capa == 'carga')[mi]; c *= (1 - tela_ * .34 * (1 - paso(np.abs(fbm(Q, (150, 90, 90), 3, 51) - .5), .0, .16)) - tela_ * .75 * (g1 - .5) - tela_ * .35 * (g2 - .5))[:, None]
        cad = (self.capa == 'eslabon')[mi]
        if cad.any():                                                             # arriba (hacia afuera) pulido por el roce, abajo negro de grasa; la variante dice cómo quedó acostado
            v = np.array([int(n_[-1]) if n_.startswith('eslabon') else 0 for n_ in d['nombres']])[d['pie']][cad]; from_ = np.radians(np.array([38., -52., 38., -52.])[v]); k = n[cad, 1] * np.sin(from_) - n[cad, 2] * np.cos(from_); q = pos[cad] + v[:, None] * 91.; r1, r2 = fbm(q, 14, 3, 61), fbm(q, 5, 2, 62); luz = .16 + .84 * paso(k, -.75, .55); pul = paso(k + .5 * (r1 - .5), .45, 1.) * (.35 + .65 * r2); t = np.where((v > 1)[:, None], [.062, .040, .032], [.090, .052, .037]); t = t * (.55 + .9 * r1)[:, None]; t += (np.array([.235, .172, .142]) - t) * (.52 * pul)[:, None]; c[cad] = t * luz[:, None]
        w = self.w[:, None]; tn = lambda m, k: ajuste.get(f'{m}@{k}', ajuste.get(f'{m}@{ESPEJO.get(k, k)}', ajuste.get('*@' + k, ajuste.get(m + '@*', ajuste.get('*', (1, 1, 1)))))) if m not in f.OSCURO or k == 'limpiadores' else (.8, .8, .82); tono = np.array([tn(m, k) for m, k in zip(self.mat, self.capa)], np.float32)[mi]; tabla = np.isin(self.mat, list(f.DE_TABLA))[mi][:, None]; oscuro = es('negro', 'goma', 'moldura', 'negro_mate'); foto_ = np.where(w > 0, self.col, 0) * tono; lu = foto_ @ np.array([.2126, .7152, .0722], np.float32); foto_ = np.where(oscuro[:, None], foto_ * (np.minimum(lu, .055 + .25 * np.maximum(lu - .055, 0)) / np.maximum(lu, 1e-5))[:, None], foto_); lu = foto_ @ np.array([.2126, .7152, .0722], np.float32); foto_ = np.where(oscuro[:, None], foto_ * .3 + .7 * lu[:, None] * np.array([.96, 1., 1.07], np.float32), foto_); w = np.where(oscuro[:, None], w * .72, w)          # lo negro es negro: los brillos que traiga la imagen se apagan
        col = foto_ * w + c * (1 - w) * np.where(tabla, 1, tono)
        fr = np.where((self.capa == 'frente')[mi] & es('cromo', 'amarillo') & (pos[:, 2] > 1697) & (pos[:, 2] < 1771) & (n[:, 0] + np.abs(n[:, 1]) > .3))[0]
        if len(fr): col[fr] = np.stack([lineal(np.interp(pos[fr, 2], f.FRANJA[:, 0], f.FRANJA[:, k]) / 255) for k in (1, 2, 3)], 1) / f.luz(n[fr])[:, None] * np.array(tn('amarillo', 'frente')) * (.74 + .16 * g2[fr])[:, None]; self.w[fr] = 1
        # letreros
        for c_, (M, (u0, z1, kk)) in letreros.items():
            s = np.where((self.capa[mi] == 'letrero_' + c_) & (n[:, 1 if c_ == 'banda' else 0] * (-1 if c_ == 'banda' else 1) > .5))[0]
            if not len(s): continue
            u = pos[s, 0 if c_ == 'banda' else 1]; m = np.zeros((-(-len(s) // 4096), 4096, 2), np.float32); m.reshape(-1, 2)[:len(s)] = np.stack([(u - u0) * kk, (z1 - pos[s, 2]) * kk], 1) - .5; a = cv2.remap(M.astype(np.float32) / 255, m[..., 0], m[..., 1], cv2.INTER_LINEAR).reshape(-1)[:len(s)]; a = a * (1 - .14 * paso(fbm(Q[s], 26, 4, 31), .60, .74)) * .99; t = np.array([.0105, .0080, .0065]) * (.8 + .6 * g3[s])[:, None]; col[s] += (t - col[s]) * a[:, None]; self.letra = getattr(self, 'letra', np.zeros(self.n, np.float32)); self.letra[s] = a
        letra = np.zeros(self.n, np.float32) if not hasattr(self, 'letra') else self.letra
        # rugosidad y metal: el óxido se reconoce por su color
        L = col @ np.array([.2126, .7152, .0722]); suma = col.sum(1) + 1e-4; rb = (col[:, 0] - col[:, 2]) / suma; amar = es('amarillo', 'ambar', 'rojo_luz', 'ambar_rojo') | np.isin(self.capa, ['cofre3', 'cofre9', 'puerta_roja', 'roja_f', 'bajo_rojo', 'bajo_rojo2'])[mi]; herr = np.where(amar, paso(.13 - L, .0, .07) * paso(rb, .12, .3), paso(rb, .09, .24) * paso(.40 - L, .0, .15)); herr = np.where(self.w > .5, herr, np.maximum(herr * .6, ox)); rug = TB[:, 3] + (.90 - TB[:, 3]) * herr + (g3 - .5) * .14 + (g2 - .5) * .10 + .25 * np.clip(sucio, 0, 1) * (self.w < .5); met = TB[:, 4] * (1 - .8 * herr); lisa = es('faro', 'rojo_luz', 'ambar', 'ambar_rojo', 'espejo'); rug = np.where(lisa, TB[:, 3] + (g2 - .5) * .06, rug)
        if cad.any(): rug[cad] = .66 - .30 * pul + .10 * (r2 - .5); met[cad] = .25 + .60 * pul
        if len(fr): met[fr] = .15; rug[fr] = .5
        vis = (self.capa == 'visera')[mi]; rug[vis] = .93; col[vis] *= .75; le = es('espejo') & (self.capa == 'espejo_lejano')[mi]; met[le] = .25; rug[le] = .22
        ao = np.clip(.10 + .90 * ancha ** .9, 0, 1) * np.clip(.40 + .60 * rincon, 0, 1); ao = (1 - (1 - ao) * (1 - .55 * self.w)) * (1 - .55 * letra); rug = rug + (.95 - rug) * letra
        lleno = lambda x: self._lleno(x, hay); Lf = lleno(np.log(L + .015)); H = hay.astype(np.float32); bl = lambda A, s_: cv2.GaussianBlur(A * H, (0, 0), s_) / np.maximum(cv2.GaussianBlur(H, (0, 0), s_), .02); fino = np.clip((Lf - bl(Lf, 2.6))[hay], -.7, .7); medio = np.clip((bl(Lf, 2.) - bl(Lf, 8.))[hay], -.5, .5)
        h = esc * np.where(self.w > .5, .30 * fino + .55 * medio, .12 * (g3 - .5) * ~es('llanta', 'negro', 'goma', 'moldura', 'vidrio', 'hule')) + esc * herr * .22 * (fbm(Q, 8, 2, 22) - .5) - esc * .15 * e * (self.w < .5) * g3 + esc * tela_ * 1.3 * paso(np.abs(fbm(Q, (150, 90, 90), 3, 51) - .5), .0, .18); NM = normal_de_altura(lleno(h.astype(np.float32)), hay, d['px'], 5.)
        C, R = lleno(srgb(np.clip(col, 0, 1))), lleno(np.stack([ao, np.clip(rug, .06, .97), np.clip(met, 0, 1)], 1)); C, R = rellena(C, hay, 10), rellena(R, hay, 10)
        for nom, I in (('color', C), ('orm', R), ('normal', NM)): cv2.imwrite(f'{ruta}_{nom}.png', (np.clip(I[::-1], 0, 1) * 255 + .5).astype(np.uint8)[..., ::-1])

    @staticmethod
    def _lleno(x, hay): A = np.zeros(hay.shape + x.shape[1:], np.float32); A[hay] = x; return A
