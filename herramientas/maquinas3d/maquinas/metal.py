"""Pintura del Arañoide: acero gastado, hule, cromo, mugre en los rincones y la luz roja de los ojos."""
import numpy as np, cv2
from .horneado import fbm, paso, rayones, rellena, srgb, normal_de_altura

#            color lineal            metal rugoso  orilla  mugre  veteado
METALES = dict(acero=((.160, .159, .151), 1., .47, 1., 1., 1.), claro=((.235, .234, .223), 1., .44, .8, .7, 1.), hondo=((.046, .044, .039), .85, .68, .32, 1.2, .6), hondo2=((.082, .079, .071), .95, .64, .5, 1.3, .8), acero2=((.078, .077, .072), 1., .56, .55, 1.1, .8),
    oscuro=((.022, .022, .023), .9, .32, .5, .5, .4), hule=((.016, .0158, .0152), .0, .50, .35, .5, .3), cromo=((.31, .312, .315), 1., .28, .1, .25, .15), tornillo=((.18, .18, .174), 1., .38, .8, .8, .5), ojo=((.30, .01, .008), .0, .25, 0., 0., 0.), vidrio=((.10, .004, .003), .0, .14, 0., .1, 0.), interior=((.088, .076, .071), .85, .50, 1., .9, .35), aro_ojo=((.085, .070, .067), 1., .34, .9, .6, .4))


def pinta(d, clave, ruta, N, detalle=None):
    """d = lo que guardó el horno; escribe ruta_color.png, _orm.png, _normal.png (y _luz.png en el cuerpo)"""
    ide, S, P, n = d['ide'], np.clip(d['S'].astype(np.float32), 0, 1), d['pos'], d['nor'].astype(np.float32); k = ide < 255; px = d['pxmm']; Q = (P + d['pie'][..., None].astype(np.float32) * 377.)[k]; nn = n[k]
    ancha, rincon, orilla = S[..., 0][k], S[..., 1][k], S[..., 2][k]; tab = np.array([list(METALES[m][0]) + list(METALES[m][1:]) for m in d['mats']], np.float32); T = tab[ide[k]]; col, met, rug, gor, gmu, gve = T[:, :3].copy(), T[:, 3].copy(), T[:, 4].copy(), T[:, 5], T[:, 6], T[:, 7]; liso = np.minimum(gve, 1)
    # lo que enseña la imagen: rayas, orillas peladas, tornillos y mugre de verdad (dt = qué tan claro, dw = cuánta confianza)
    dt, dw = (detalle[0][k], detalle[1][k]) if detalle is not None else (np.zeros(len(Q), np.float32), np.zeros(len(Q), np.float32)); solo = 1 - .72 * dw
    g1, g2, g3, ve, ve2, man = fbm(Q, 260, 4, 1), fbm(Q, 60, 4, 2), fbm(Q, 14, 3, 3), fbm(Q, (240, 9, 9), 3, 4), fbm(Q, (9, 9, 170), 3, 5), fbm(Q, 120, 5, 6)
    col *= (1 + solo * gve * ((g1 - .5) * .34 + (g2 - .5) * .22 + (g3 - .5) * .24 + (np.where(np.abs(nn[:, 2]) > .6, ve, ve2) - .5) * .40))[:, None]; rug += solo * gve * ((g2 - .5) * .20 + (g3 - .5) * .12); manchas = paso(man, .56, .72) * gve * solo; col *= (1 - .14 * manchas)[:, None]; rug += .10 * manchas
    # rayones: pocos, cortos y delgados
    r = rayones(Q, None, 5, 11, 75, 44, .5 / px) * liso * paso(g2, .42, .66) * (liso > .6) * (1 - dw); col += (np.array([.34, .34, .33]) - col) * (.38 * r)[:, None]; rug -= .06 * r
    # orillas peladas
    e = paso(1 - orilla, .16, .62); roto = paso(fbm(Q, 26, 4, 8) + .55 * e, .50, .80); e = e * (.50 + .50 * roto) * gor * (.30 + .70 * ancha) * (1 - .75 * dw); brillo = np.array([.46, .458, .44]) * (.80 + .40 * g3)[:, None]; clara = np.where((T[:, 3] > .4)[:, None], brillo, col * 2.2); col += (clara - col) * (.80 * e)[:, None]; rug += (.32 - rug) * (.6 * e)
    # mugre en los rincones y óxido leve
    sucio = np.clip((1 - rincon) * 1.15 + (1 - ancha) * .35 - .10, 0, 1) * gmu * (.35 + 1.05 * fbm(Q, 34, 4, 9)); sucio = np.clip(sucio, 0, 1) * (1 - e) * (1 - .55 * dw); col += (np.array([.020, .0172, .0128]) - col) * (.74 * sucio)[:, None]; rug += (.80 - rug) * (.75 * sucio); met -= .5 * sucio * met
    ox = paso(fbm(Q, 48, 4, 10), .57, .72) * np.clip(sucio * 1.5, 0, 1) * (np.abs(gmu - 1) < .35); col += (np.array([.080, .040, .018]) - col) * (.42 * ox)[:, None]; met -= .3 * ox * met
    escurre = paso(fbm(Q, (30, 30, 260), 3, 12), .6, .74) * (np.abs(nn[:, 2]) < .5) * gve; col *= (1 - .20 * escurre)[:, None]; emi = np.zeros_like(col); viva = np.isin(ide[k], [i for i, m in enumerate(d['mats']) if m in ('ojo', 'vidrio', 'interior')]); dt = np.where(viva, 0, dt); col *= np.exp(.92 * dt * dw)[:, None]; rug -= .08 * np.clip(dt, 0, 1) * dw; rug += .10 * np.clip(-dt, 0, 1) * dw
    if clave == 'pata': col *= np.where(viva, 1, .74)[:, None]                  # en la imagen las patas van más oscuras que la tapa
    if clave == 'cuerpo':
        id_ = {m: i for i, m in enumerate(d['mats'])}; q0 = P[k]; ii = ide[k]; y0 = np.abs(q0[:, 1]); di = np.hypot(y0 - 148, q0[:, 2] - 936)
        s = ii == id_['ojo']; u = np.clip(np.hypot(y0 - 148 + np.sign(q0[:, 1]) * 3., q0[:, 2] - 946) / 33, 0, 1.3); emi[s] = (np.array([1., .026, .020]) * (.145 + .07 * np.exp(-(u / .70) ** 2))[:, None] + np.array([.38, .32, .29]) * np.exp(-(u / .20) ** 2)[:, None] + np.array([.10, .034, .030]) * np.exp(-(u / .42) ** 2)[:, None])[s]
        s = ii == id_['vidrio']; emi[s] = (np.array([.175, .0042, .0032]) * (.24 + .76 * np.exp(-np.abs(di - 40) / 9))[:, None])[s]; aro = (ii == id_['aro_ojo']) & (di < 70); emi[aro] = (np.array([.050, .0024, .002]) * np.exp(-np.maximum(di - 49, 0) / 8)[:, None])[aro]
        s = (ii == id_['interior']) | ((ii == id_['aro_ojo']) & ~aro); emi[s] = (np.array([.026, .0010, .0009]) * (.06 + .94 * np.exp(-np.maximum(di - 58, 0) / 22))[:, None] * (.35 + .65 * rincon)[:, None])[s]
    h = np.zeros(k.shape, np.float32); h[k] = .16 * np.clip(dt, -.8, .8) * dw + gve * (.065 * (fbm(Q, 22, 3, 20) - .5) + .050 * (fbm(Q, 8, 2, 21) - .5)) - .08 * r - .20 * e * fbm(Q, 12, 2, 22) + .10 * sucio * (g3 - .5)
    def lleno(x): A = np.zeros(k.shape + (3,), np.float32); A[k] = x; return A
    C, R, E = lleno(srgb(np.clip(col, 0, 1))), lleno(np.stack([np.clip(.12 + .88 * ancha ** .8, 0, 1) * np.clip(.35 + .65 * rincon, 0, 1), np.clip(rug, .08, .95), np.clip(met, 0, 1)], 1)), lleno(srgb(np.clip(emi, 0, 1))); NM = normal_de_altura(h, k, px, 4.5); C, R, E = rellena(C, k, 12), rellena(R, k, 12), rellena(E, k, 6); NM = rellena(np.where(k[..., None], NM, 0), k, 8); NM[NM.sum(2) == 0] = (.5, .5, 1.)
    for nom, I in (('color', C), ('orm', R), ('normal', NM)) + ((('luz', E),) if clave == 'cuerpo' else ()): cv2.imwrite(f'{ruta}_{nom}.png', (np.clip(I[::-1], 0, 1) * 255 + .5).astype(np.uint8)[..., ::-1])
