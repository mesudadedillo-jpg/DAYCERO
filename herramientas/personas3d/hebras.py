"""Textura de cabello hecha hebra por hebra: un atlas neutro (tono, opacidad y relieve) que cada peinado tiñe con su color.

Losetas (la raíz siempre arriba, la punta abajo):
  liso    mechón esculpido: macizo, sin transparencia, con sus surcos (casi todo el cabello usa esta)
  mechon  mechón que se cierra en punta (cabello corto y medio)
  suelto  mechón ralo, para la capa de encima
  fino    cuatro o cinco hebras volando
  rizo    tirabuzón: las hebras van en espiral, unas por delante y otras por detrás
  corto   cabello recortado: las hebras nacen y terminan a distintas alturas
  pestana pestañas de arriba"""
import nativo
import ctypes, functools, os
import numpy as np, cv2
from pintura import lin, srgb

LADO, SS = 1024, 3
#            x0   y0   ancho alto   (pixeles)
LOSETAS = {"liso": [(128*i, 0, 128, 1024) for i in range(4)],
           "rizo": [(512, 0, 128, 512), (640, 0, 128, 512)],
           "mechon": [(512 + 96*i, 512, 96, 512) for i in range(2)],
           "suelto": [(704, 512, 64, 512)],
           "fino": [(768 + 32*i, 0, 32, 512) for i in range(4)],
           "corto": [(896, 0, 128, 256), (896, 256, 128, 256)],
           "pestana": [(768, 512, 256, 128)],
           "barba": [(768, 640, 128, 192), (896, 640, 128, 192)]}
_C = nativo.carga("hebras"); _f = np.ctypeslib.ndpointer(np.float32, flags="C"); _C.hebras.argtypes = [_f, _f, _f, _f, ctypes.c_int, ctypes.c_int, ctypes.c_int, ctypes.c_int, _f, _f, _f]
def _s(x, a=0., b=1.): t = np.clip((x - a)/(b - a), 0, 1); return t*t*(3 - 2*t)

def _dibuja(X, R, Z, T, w, h):
    """X (n, m, 2) en 0..1 de la loseta; R radio en pixeles finales -> tono, opacidad, normal x, hondura"""
    W, H = w*SS, h*SS; P = (X*np.array([W, H], np.float32)).astype(np.float32); L, N, D = np.zeros((H, W), np.float32), np.zeros((H, W), np.float32), np.full((H, W), -9., np.float32); _C.hebras(np.ascontiguousarray(P), np.ascontiguousarray(R*SS, np.float32), np.ascontiguousarray(Z, np.float32), np.ascontiguousarray(T, np.float32), len(X), X.shape[1], W, H, L, N, D)
    A = (D > -8).astype(np.float32); D = np.where(A > 0, D, 0); s = 2.2*SS; m = cv2.GaussianBlur(A, (0, 0), s) + 1e-4; prom = cv2.GaussianBlur(D*A, (0, 0), s)/m; hondo = np.clip((prom - D)*1.5, -.25, .75)*A; L = L*(1 - .85*np.clip(hondo, 0, 1) + .30*np.clip(-hondo, 0, 1)); q = lambda I: cv2.resize(I, (w, h), interpolation=cv2.INTER_AREA); a = q(A); k = np.maximum(a, 1e-4); return q(L*A)/k, a, q(N*A)/k

def _hebras(rg, n, puntas, m=40, junta=.8, sale=(.30, 1.), abre=.46, fin=(.80, 1.), raiz=.05, grueso=(1.0, 1.9), ondea=.035, tono=(.50, 1.), sobra=.06):
    """n hebras que se juntan en `puntas` mechoncitos"""
    v = np.linspace(0, 1, m, dtype=np.float32); c = np.sort(rg.uniform(-abre*.8, abre*.8, puntas)) if puntas > 1 else np.zeros(1); fi = rg.uniform(*fin, puntas); fi[rg.integers(puntas)] = fin[1]; fa = rg.uniform(0, 6.28, (puntas, 2)); X, R, Z, T = [], [], [], []
    u0 = np.linspace(-abre, abre, n) + rg.normal(0, .02, n)
    for u in u0:
        j = int(np.argmin(np.abs(c - u) + rg.uniform(0, .10, puntas))); cj = c[j]*(1 - .25*v) + .045*np.sin(v*4.2 + fa[j, 0])*v; w = _s(v, *sale)**1.15*junta*rg.uniform(.80, 1.08); x = u*(1 - w) + cj*w + ondea*rg.uniform(.3, 1.)*np.sin(v*rg.uniform(2.5, 6) + rg.uniform(0, 6.28))*(.25 + v)*(1 - .5*v)
        if rg.random() < sobra: x = x + rg.normal(0, .10)*_s(v, .3, 1)
        b = fi[j] - rg.uniform(0, .16)*rg.random() - .10*abs(u - c[j])*rg.random(); a = raiz*rg.random()**1.6; g = rg.uniform(*grueso); r = g*np.clip((b - v)/(.42*b), 0, 1)**.62*(v >= a); r = np.where((v > b) | (r < .30), 0, r); x = np.clip(x, -.485, .485)
        z = rg.uniform(0, .75) + .35*(1 - (np.clip((u - c[j])/.2, -1, 1))**2); X.append(np.stack([x + .5, v], 1)); R.append(r); Z.append(np.full(m, z)); t = rg.uniform(*tono)*(.90 + .16*np.sin(v*rg.uniform(3, 9) + rg.uniform(0, 6.28))); T.append(t*(.62 + .38*_s(v, 0, .22)))
    return np.array(X, np.float32), np.array(R, np.float32), np.array(Z, np.float32), np.array(T, np.float32)

@functools.lru_cache(None)
def atlas(semilla=11):
    """(tono, opacidad, normal x) en LADO×LADO"""
    rg = np.random.default_rng(semilla); L, A, N = (np.zeros((LADO, LADO), np.float32) for _ in range(3))
    def pon(t, *h): x, y, w, a = t; l, o, n = _dibuja(*h, w, a); L[y:y + a, x:x + w], A[y:y + a, x:x + w], N[y:y + a, x:x + w] = l, o, n
    for i, t in enumerate(LOSETAS["liso"]):                                  # mechón macizo: hebras de lado a lado, sin huecos; se juntan en 3-4 gajos con surcos entre ellos
        X, R, Z, T = _hebras(rg, 190, (3, 4, 5, 4)[i], m=80, junta=.42, sale=(.0, 1.), abre=.52, fin=(1.6, 1.7), raiz=0., grueso=(1.0, 2.2), ondea=.040, tono=(.30, 1.05), sobra=.12); X[:, :, 0] = np.clip(X[:, :, 0], -.02, 1.02); x, y, w, a = t; l, o, n = _dibuja(X, R, Z, T, w, a); f = o > .5; l = np.where(f, l, 0); W = cv2.GaussianBlur(f.astype(np.float32), (0, 0), 2) + 1e-4; l = np.where(f, l, cv2.GaussianBlur(l, (0, 0), 2)/W*.7); L[y:y + a, x:x + w], A[y:y + a, x:x + w], N[y:y + a, x:x + w] = l, 1., np.where(f, n, 0)
    for i, t in enumerate(LOSETAS["mechon"]): pon(t, *_hebras(rg, 84, (2, 3)[i], junta=.93, sale=(.18, .98), abre=.44, fin=(.86, .99), grueso=(.8, 1.7), ondea=.035, sobra=.05))
    for i, t in enumerate(LOSETAS["suelto"]): pon(t, *_hebras(rg, 26, 3, junta=.90, sale=(.10, .95), abre=.42, fin=(.78, .99), grueso=(.7, 1.5), ondea=.05, sobra=.12))
    for i, t in enumerate(LOSETAS["fino"]): pon(t, *_hebras(rg, 5, 2, junta=.75, sale=(.1, 1.), abre=.30, fin=(.75, .99), grueso=(.7, 1.15), ondea=.10, tono=(.7, 1.)))
    for i, t in enumerate(LOSETAS["corto"] + LOSETAS["barba"]):
        n = 210 if i < 2 else 90; m = 14; lg = rg.uniform(.26, .40, n) if i < 2 else rg.uniform(.30, .55, n); v0 = (rg.beta(1.5, 1.3, n) if i < 2 else rg.uniform(0, 1, n))*(.985 - lg); u = np.clip(rg.normal(.5, .21, n), .05, .95) if i < 2 else rg.uniform(.05, .95, n); an = rg.normal(0, .07, n); s = np.linspace(0, 1, m); X = np.stack([np.clip(u[:, None] + an[:, None]*s + .03*np.sin(s*3 + rg.uniform(0, 6, (n, 1)))*s, .01, .99), v0[:, None] + lg[:, None]*s], -1); R = rg.uniform(.8, 1.5, n)[:, None]*np.clip((1 - s)/.6, 0, 1)**.7; pon(t, X.astype(np.float32), R.astype(np.float32), (rg.uniform(0, .5, (n, 1)) + v0[:, None]*.7 + 0*s).astype(np.float32), (rg.uniform(.55, 1., (n, 1))*(.7 + .3*s)).astype(np.float32))
    for i, t in enumerate(LOSETAS["rizo"]):                                  # espiral vista de lado; se angosta hacia la punta
        n, m, vu, nb, ds = (64, 112)[i], 150, (4.6, 6.2)[i], (1, 2)[i], (.40, .36)[i]; v = np.linspace(0, 1, m); X, R, Z, T = [], [], [], []
        for q in range(n):
            j = q % nb; de = rg.normal(0, ds); ra = (.335 + .03*rg.normal())*np.interp(v, [0, .12, .55, 1], [.55, 1., .92, .50]); th = 2*np.pi*vu*v*(1 + .05*np.sin(v*5 + j)) + de + np.pi*j*.95 + .25*np.sin(v*7 + j*2); x = .5 + ra*np.sin(th) + .02*np.sin(v*9 + rg.uniform(0, 6)); z = np.cos(th); fin = rg.uniform(.84, .995); g = rg.uniform(.9, 1.7)*np.clip((fin - v)/(.30*fin), 0, 1)**.6; X.append(np.stack([np.clip(x, .015, .985), np.clip(v + .012*rg.normal()*np.ones(m), 0, 1)], 1)); R.append(np.where((v > fin) | (g < .3), 0, g)); Z.append(z*.9 + rg.uniform(0, .5)); T.append(rg.uniform(.55, 1.)*(.60 + .40*(z*.5 + .5))*(.65 + .35*_s(v, 0, .15)))
        pon(t, *(np.array(a, np.float32) for a in (X, R, Z, T)))
    n, m = 58, 16; s = np.linspace(0, 1, m); u = np.linspace(.03, .97, n) + rg.normal(0, .004, n); g = np.round(u*17)/17; lg = np.interp(u, [0, .25, .7, 1], [.55, .80, .95, .70])*rg.uniform(.82, 1.02, n); X = np.stack([np.clip(u[:, None] + (g - u)[:, None]*.75*s**1.4 + (u - .35)[:, None]*.10*s, .005, .995), lg[:, None]*s], -1); pon(LOSETAS["pestana"][0], X.astype(np.float32), (rg.uniform(1.2, 1.7, n)[:, None]*(1 - s)**.75).astype(np.float32), rg.uniform(0, 1, (n, 1)).astype(np.float32) + np.zeros((1, m), np.float32), np.full((n, m), .5, np.float32))
    for k in ("mechon", "suelto", "fino", "rizo"):                  # sin pedacitos sueltos volando en las puntas
        for x, y, w, a in LOSETAS[k]:
            S = A[y:y + a, x:x + w]; n, lab, st, _ = cv2.connectedComponentsWithStats((S > .16).astype(np.uint8), connectivity=8); ch = np.nonzero((st[:, 4] < 90) | ((st[:, 3] < a*.10) & (st[:, 1] > a*.6)))[0]; S[np.isin(lab, ch[ch > 0])] = 0; S *= _s((np.linspace(1, 0, a)[:, None])/.03)
    return L, A, N

def _rellena(C, a, vueltas=8):
    """pinta el color de las hebras alrededor de ellas, para que en las orillas no asome un filo"""
    B = C*a[..., None]; W = a.copy(); s = .9
    for _ in range(vueltas): B2, W2 = cv2.GaussianBlur(B, (0, 0), s), cv2.GaussianBlur(W, (0, 0), s); f = W < .15; B = np.where(f[..., None], B2, B); W = np.where(f, W2, W); s *= 1.6
    return B/np.maximum(W, 1e-4)[..., None]

def tine(raiz, punta=None, corte=(.35, .75), contraste=1., brillo=1., tupido=1.35, canas=0., semilla=3):
    """color sRGB de la raíz y de la punta -> imagen RGBA (sRGB, 0..1) y mapa de normales"""
    L, A, N = atlas(); c0 = lin(raiz); c1 = lin(punta if punta is not None else raiz); T = np.clip(L, 0, 1.2); v = np.zeros((LADO, LADO), np.float32)
    for k, l in LOSETAS.items():
        for x, y, w, h in l: v[y:y + h, x:x + w] = np.linspace(0, 1, h)[:, None]
    c = c0 + (c1 - c0)*_s(v, *corte)[..., None]; t = np.clip((T - .25)/.70, 0, 1.15); C = c*(1 - .80*contraste + 1.95*contraste*t[..., None]**1.7) + .17*brillo*np.clip(t[..., None] - .66, 0, 1)*(.30 + c**.5)
    if canas: g = cv2.resize(np.random.default_rng(semilla).random((1, LADO), np.float32), (LADO, LADO), interpolation=cv2.INTER_NEAREST); C = C + (lin((.62, .61, .60))*np.clip(t, .3, 1)[..., None] - C)*(_s(g, 1 - canas, 1 - canas + .1)*.8)[..., None]
    x, y, w, h = LOSETAS["pestana"][0]; C[y:y + h, x:x + w] = lin((.10, .075, .065)); C = _rellena(C.astype(np.float32), A); a = np.clip(A*tupido, 0, 1); n = cv2.GaussianBlur(N, (0, 0), .6)*np.clip(A*1.5, 0, 1)*.75; nz = np.sqrt(np.clip(1 - n*n, .05, 1)); return np.dstack([srgb(C), a]).astype(np.float32), np.dstack([n*.5 + .5, np.full_like(n, .5), nz*.5 + .5]).astype(np.float32)

if __name__ == "__main__":
    import time; t = time.time(); L, A, N = atlas(); print("atlas", round(time.time() - t, 1), "s"); a = np.clip(A*1.35, 0, 1)[..., None]; I, M = tine((.36, .22, .14)); J, _ = tine((.17, .15, .145)); g = np.full((LADO, LADO, 3), .82, np.float32)
    f = lambda X: (np.clip(X[..., :3]*X[..., 3:] + g*(1 - X[..., 3:]), 0, 1)*255).astype(np.uint8)[..., ::-1]; cv2.imwrite("/tmp/heb.png", np.hstack([f(I), f(J)])); cv2.imwrite("/tmp/heb_n.png", (M[..., ::-1]*255).astype(np.uint8))
