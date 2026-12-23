"""Texturas procedurales que se repiten sin costura (tileables) para los escenarios: color y relieve (mapa normal).

Todo sale de ruido con espectro 1/f (filtrado en Fourier, así es periódico por construcción) y de patrones
(losetas, tablas, paneles, lámina acanalada). Cada textura cubre `escala` metros del mundo: los UV de las
caras se proyectan en caja en coordenadas del mundo (ver base.py), así una loseta mide lo mismo en todos lados.
uso: texturas.generar(carpeta) -> {nombre: (ruta_color, ruta_normal, escala_m)}
"""
import os
import numpy as np
from PIL import Image

N = 512


def ruido(n=N, beta=2.0, sem=0, fmin=1.0):
    r = np.random.default_rng(sem)
    w = r.standard_normal((n, n))
    F = np.fft.fft2(w)
    fx = np.fft.fftfreq(n) * n
    f = np.sqrt(fx[None, :] ** 2 + fx[:, None] ** 2)
    f[0, 0] = 1
    F *= 1 / np.maximum(f, fmin) ** (beta / 2)
    F[0, 0] = 0
    x = np.real(np.fft.ifft2(F))
    x = (x - x.min()) / (x.max() - x.min() + 1e-9)
    return x


def lineas(n, cada, ancho, eje=0):
    """1 en las juntas (periódicas), 0 en el resto."""
    i = np.arange(n)
    m = ((i % cada) < ancho).astype(float)
    return np.tile(m[:, None], (1, n)) if eje == 0 else np.tile(m[None, :], (n, 1))


def suave(a, k=1):
    for _ in range(k):
        a = (a + np.roll(a, 1, 0) + np.roll(a, -1, 0) + np.roll(a, 1, 1) + np.roll(a, -1, 1)) / 5
    return a


def normal_de(h, fuerza=2.0):
    dx = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) * fuerza
    dy = (np.roll(h, -1, 0) - np.roll(h, 1, 0)) * fuerza
    nz = np.ones_like(h)
    L = np.sqrt(dx * dx + dy * dy + nz * nz)
    nx, ny, nz = -dx / L, dy / L, nz / L
    return np.stack([nx * 0.5 + 0.5, ny * 0.5 + 0.5, nz * 0.5 + 0.5], -1)


def mezcla(c1, c2, t):
    t = np.clip(t, 0, 1)[..., None]
    return np.array(c1)[None, None] * (1 - t) + np.array(c2)[None, None] * t


def celdas(n, nx, ny, sem):
    """valor aleatorio por celda (para variar el tono de cada loseta o tabla)."""
    r = np.random.default_rng(sem)
    v = r.random((ny, nx))
    yy = (np.arange(n) * ny // n)
    xx = (np.arange(n) * nx // n)
    return v[yy[:, None], xx[None, :]]


# ---------- cada material: devuelve (color HxWx3 en 0..1 sRGB, altura HxW) ----------
def t_loseta(base=(0.74, 0.72, 0.66), junta=(0.45, 0.43, 0.4), sem=1):
    n = N; k = 4                                   # 4x4 losetas de 50 cm en 2 m
    J = np.maximum(lineas(n, n // k, 3, 0), lineas(n, n // k, 3, 1))
    var = celdas(n, k, k, sem) * 0.08 - 0.04
    motas = (ruido(n, 0.4, sem + 1) > 0.78).astype(float) * 0.12          # granito del terrazo
    sucio = ruido(n, 2.2, sem + 2)
    c = mezcla(base, junta, J) + var[..., None] - motas[..., None] * 0.5 - (sucio[..., None] - 0.5) * 0.08
    h = 1 - J * 0.6 - motas * 0.05
    return c, suave(h)


def t_pared(base=(0.8, 0.79, 0.74), sem=3):
    n = N
    r = ruido(n, 2.6, sem) - 0.5
    fino = ruido(n, 0.8, sem + 1) - 0.5
    c = np.array(base)[None, None] + r[..., None] * 0.05 + fino[..., None] * 0.03
    return c, fino * 0.4 + r * 0.6


def t_paneles(base=(0.5, 0.52, 0.53), sem=5):
    """paneles acústicos grises del salón: tela con costuras cada 1.2 m (textura de 2.4 m)."""
    n = N
    J = lineas(n, n // 2, 3, 1)
    tela = ruido(n, 0.3, sem) - 0.5
    trama = (np.sin(np.arange(n) * 2.1)[None, :] * np.sin(np.arange(n) * 2.3)[:, None]) * 0.02
    c = np.array(base)[None, None] + tela[..., None] * 0.06 + trama[..., None] - J[..., None] * 0.18
    return c, tela * 0.3 - J * 0.8


def t_concreto(base=(0.52, 0.51, 0.48), sem=7, oscuro=0.0):
    n = N
    g = ruido(n, 2.4, sem); f = ruido(n, 0.6, sem + 1)
    man = ruido(n, 3.0, sem + 2)
    grieta = np.abs(ruido(n, 2.8, sem + 3) - 0.5) < 0.006
    c = np.array(base)[None, None] * (1 - oscuro) + (g[..., None] - 0.5) * 0.12 + (f[..., None] - 0.5) * 0.06 \
        - (man[..., None] > 0.7) * 0.05 - grieta[..., None] * 0.15
    h = g * 0.5 + f * 0.4 - grieta * 0.8
    return c, h


def t_asfalto(sem=9):
    n = N
    f = ruido(n, 0.2, sem); g = ruido(n, 2.0, sem + 1)
    piedras = (f > 0.7).astype(float)
    c = np.array((0.13, 0.13, 0.14))[None, None] + piedras[..., None] * 0.06 + (g[..., None] - 0.5) * 0.06
    return c, f * 0.7 + g * 0.3


def t_madera(base=(0.47, 0.3, 0.17), sem=11, tablas=5):
    """tablas a lo largo de X; la veta corre a lo largo de cada tabla."""
    n = N
    y = np.arange(n)[:, None] / n
    w = ruido(n, 2.6, sem)
    fino = ruido(n, 0.6, sem + 1)
    desf = celdas(n, 1, tablas, sem + 2)
    x = np.arange(n)[None, :] / n
    veta = np.sin((y * 34 + w * 1.2 + desf * 7 + np.sin(x * 2 * np.pi) * 0.15) * 2 * np.pi) * 0.5 + 0.5
    veta = veta ** 3
    J = lineas(n, n // tablas, 2, 0)
    var = celdas(n, 1, tablas, sem) * 0.12 - 0.06
    c = np.array(base)[None, None] * (1.05 - 0.3 * veta[..., None]) + var[..., None] + (fino[..., None] - 0.5) * 0.05 \
        - J[..., None] * 0.18
    return c, (1 - veta) * 0.25 - J * 0.7 + fino * 0.1


def t_lamina(base=(0.55, 0.57, 0.59), sem=13, oxido=0.0):
    n = N
    x = np.arange(n)[None, :] / n
    onda = np.sin(x * 2 * np.pi * 8) * 0.5 + 0.5                       # 8 canales por metro
    onda = np.tile(onda, (n, 1))
    ox = ruido(n, 2.2, sem); man = ruido(n, 1.2, sem + 1)
    c = np.array(base)[None, None] * (0.85 + 0.2 * onda[..., None]) + (man[..., None] - 0.5) * 0.05
    if oxido:
        t = np.clip((ox - (1 - oxido)) * 4, 0, 1)
        c = c * (1 - t[..., None]) + mezcla((0.45, 0.24, 0.12), (0.3, 0.15, 0.07), man) * t[..., None]
    return c, onda


def t_techo(sem=15):
    """plafón de 60 cm (textura de 1.2 m: 2x2 placas) con perforaciones."""
    n = N
    J = np.maximum(lineas(n, n // 2, 4, 0), lineas(n, n // 2, 4, 1))
    p = ruido(n, 0.1, sem) > 0.86
    c = np.array((0.84, 0.84, 0.81))[None, None] - p[..., None] * 0.08 - J[..., None] * 0.25
    return c, 1 - J - p * 0.3


def t_pasto(sem=17):
    n = N
    a = ruido(n, 0.5, sem); b = ruido(n, 2.5, sem + 1)
    c = mezcla((0.2, 0.3, 0.1), (0.36, 0.42, 0.18), a * 0.6 + b * 0.4)
    seco = ruido(n, 2.8, sem + 2) > 0.68
    c = c * (1 - seco[..., None] * 0.4) + np.array((0.45, 0.38, 0.22)) * seco[..., None] * 0.4
    return c, a


def t_tierra(sem=19):
    n = N
    a = ruido(n, 1.0, sem); b = ruido(n, 2.6, sem + 1)
    c = mezcla((0.27, 0.2, 0.13), (0.42, 0.33, 0.23), a * 0.5 + b * 0.5)
    return c, a * 0.6 + b * 0.4


def t_ladrillo(sem=21):
    n = N; filas = 16; cols = 6                                      # 2 m: ladrillo de 33 x 6.5 cm + junta
    y = np.arange(n)[:, None]; x = np.arange(n)[None, :]
    fila = y * filas // n
    xs = (x + (fila % 2) * (n // cols // 2)) % n
    J = (((y % (n // filas)) < 3) | ((xs % (n // cols)) < 3)).astype(float)
    r = np.random.default_rng(sem).random((filas, cols + 1))
    var = r[fila, xs * cols // n]
    c = mezcla((0.55, 0.26, 0.17), (0.68, 0.38, 0.26), var) * (1 - J[..., None]) + np.array((0.7, 0.68, 0.62)) * J[..., None]
    c += (ruido(n, 1.0, sem + 1)[..., None] - 0.5) * 0.06
    return c, 1 - J * 0.8


def t_azulejo(sem=23):
    n = N; k = 10                                                   # 20 cm en 2 m
    J = np.maximum(lineas(n, n // k, 2, 0), lineas(n, n // k, 2, 1))
    c = np.array((0.86, 0.88, 0.88))[None, None] - J[..., None] * 0.2 + (celdas(n, k, k, sem)[..., None] - 0.5) * 0.03
    return c, 1 - J * 0.7


def t_epoxico(sem=25):
    n = N
    a = ruido(n, 2.0, sem)
    c = np.array((0.035, 0.035, 0.04))[None, None] + (a[..., None] - 0.5) * 0.02
    return c, a * 0.2


def t_metal_pintado(base=(0.42, 0.45, 0.47), sem=27):
    n = N
    a = ruido(n, 2.4, sem); ray = ruido(n, 0.2, sem + 1)
    golpes = ruido(n, 1.5, sem + 2)
    c = np.array(base)[None, None] + (a[..., None] - 0.5) * 0.05 - (ray[..., None] > 0.85) * 0.05
    return c, golpes * 0.4


TEXTURAS = {
    #  nombre del material: (función, escala en metros)
    "loseta": (lambda: t_loseta(), 2.0),
    "loseta_oscura": (lambda: t_loseta((0.34, 0.35, 0.36), (0.2, 0.2, 0.21), 31), 2.0),
    "pared": (lambda: t_pared(), 2.0),
    "pared_gris": (lambda: t_paneles(), 2.4),
    "pared_azul": (lambda: t_pared((0.12, 0.2, 0.36), 33), 2.0),
    "concreto": (lambda: t_concreto(), 3.0),
    "concreto_oscuro": (lambda: t_concreto((0.33, 0.33, 0.31), 35), 3.0),
    "asfalto": (lambda: t_asfalto(), 2.0),
    "madera": (lambda: t_madera(), 1.0),
    "madera_clara": (lambda: t_madera((0.72, 0.55, 0.36), 37), 1.0),
    "lamina": (lambda: t_lamina(), 1.0),
    "lamina_oxido": (lambda: t_lamina((0.5, 0.48, 0.45), 39, oxido=0.55), 1.0),
    "techo": (lambda: t_techo(), 1.2),
    "pasto": (lambda: t_pasto(), 2.0),
    "tierra": (lambda: t_tierra(), 2.0),
    "ladrillo": (lambda: t_ladrillo(), 2.0),
    "azulejo": (lambda: t_azulejo(), 2.0),
    "cubierta_negra": (lambda: t_epoxico(), 1.0),
    "metal_casillero": (lambda: t_metal_pintado(), 1.0),
}


# fuerza del relieve por material (las paredes pintadas casi lisas)
FUERZA = {"pared": 0.7, "pared_azul": 0.7, "pared_gris": 1.5, "techo": 1.5, "loseta": 2.0, "loseta_oscura": 2.0,
          "concreto": 2.0, "concreto_oscuro": 2.0, "cubierta_negra": 0.5, "metal_casillero": 0.8, "azulejo": 2.0}


def srgb8(c):
    return (np.clip(c, 0, 1) * 255 + 0.5).astype(np.uint8)


def generar(carpeta, solo=None):
    os.makedirs(carpeta, exist_ok=True)
    salida = {}
    for nombre, (fn, esc) in TEXTURAS.items():
        if solo and nombre not in solo: continue
        rc, rn = f"{carpeta}/{nombre}_c.png", f"{carpeta}/{nombre}_n.png"
        if not (os.path.exists(rc) and os.path.exists(rn)):
            c, h = fn()
            Image.fromarray(srgb8(c)).save(rc)
            Image.fromarray(srgb8(normal_de(h, FUERZA.get(nombre, 3.0)))).save(rn)
        salida[nombre] = (rc, rn, esc)
    return salida


if __name__ == "__main__":
    import sys
    r = generar(sys.argv[1] if len(sys.argv) > 1 else "/home/claude/out/tex_esc")
    print(len(r), "texturas")
