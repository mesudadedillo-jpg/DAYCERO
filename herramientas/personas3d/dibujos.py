"""Estampados propios (RGBA) para la ropa."""
import numpy as np, cv2
def _lienzo(w, h): return np.zeros((h, w, 4), np.uint8)
def _gasta(im, semilla=3, cuanto=.30):
    """tinta cuarteada por las lavadas"""
    rg = np.random.default_rng(semilla); n = cv2.GaussianBlur(rg.random(im.shape[:2]).astype(np.float32), (0, 0), 1.3); m = cv2.GaussianBlur(rg.random(im.shape[:2]).astype(np.float32), (0, 0), 18); n = (n - n.min())/np.ptp(n) + .6*((m - m.min())/np.ptp(m) - .5); im[..., 3] = (im[..., 3]*np.clip((n - cuanto)*9, .0, 1)).astype(np.uint8); return im
def calavera(tinta=(232, 230, 220)):
    """calavera de banda de rock: cráneo, cuencas, dientes y dos rayos detrás"""
    W = 700; im = _lienzo(W, 760); B, N = tinta + (255,), (0, 0, 0, 0); cx = W//2
    for s in (1, -1): cv2.fillPoly(im, [np.array([(cx + s*x, y) for x, y in ((190, 90), (330, 40), (262, 190), (338, 178), (205, 420), (238, 262), (168, 282))], np.int32)], (178, 32, 30, 255), cv2.LINE_AA)
    cv2.ellipse(im, (cx, 270), (212, 215), 0, 0, 360, (10, 10, 12, 255), -1, cv2.LINE_AA); cv2.ellipse(im, (cx, 270), (196, 200), 0, 0, 360, B, -1, cv2.LINE_AA); cv2.fillPoly(im, [np.array([(cx - 150, 400), (cx + 150, 400), (cx + 128, 560), (cx + 84, 640), (cx - 84, 640), (cx - 128, 560)], np.int32)], (10, 10, 12, 255), cv2.LINE_AA); cv2.fillPoly(im, [np.array([(cx - 138, 390), (cx + 138, 390), (cx + 114, 552), (cx + 76, 628), (cx - 76, 628), (cx - 114, 552)], np.int32)], B, cv2.LINE_AA)
    for s in (1, -1): cv2.ellipse(im, (cx + s*88, 318), (62, 70), s*14, 0, 360, (12, 12, 14, 255), -1, cv2.LINE_AA); cv2.circle(im, (cx + s*84, 326), 11, (196, 40, 34, 255), -1, cv2.LINE_AA); cv2.fillPoly(im, [np.array([(cx + s*150, 428), (cx + s*112, 470), (cx + s*128, 540), (cx + s*168, 470)], np.int32)], (12, 12, 14, 255), cv2.LINE_AA)
    cv2.fillPoly(im, [np.array([(cx, 382), (cx + 32, 448), (cx + 8, 440), (cx, 452), (cx - 8, 440), (cx - 32, 448)], np.int32)], (12, 12, 14, 255), cv2.LINE_AA); cv2.line(im, (cx - 92, 540), (cx + 92, 540), (12, 12, 14, 255), 7, cv2.LINE_AA); [cv2.line(im, (cx + x, 492), (cx + x, 590), (12, 12, 14, 255), 6, cv2.LINE_AA) for x in range(-84, 85, 28)]; cv2.polylines(im, [np.array([(cx + 30, 74), (cx + 52, 120), (cx + 34, 152), (cx + 66, 200), (cx + 58, 226)], np.int32)], False, (12, 12, 14, 255), 6, cv2.LINE_AA); return _gasta(im)
def gato(tinta=(24, 24, 27)):
    """gato negro sentado, de frente, con la cola alrededor"""
    W, H = 520, 700; im = _lienzo(W, H); K = tinta + (255,); cx = 250; cv2.ellipse(im, (cx, 500), (128, 176), 0, 0, 360, K, -1, cv2.LINE_AA); cv2.ellipse(im, (cx, 372), (92, 130), 0, 0, 360, K, -1, cv2.LINE_AA); cv2.ellipse(im, (cx, 226), (112, 94), 0, 0, 360, K, -1, cv2.LINE_AA)
    for s in (1, -1): cv2.fillConvexPoly(im, np.array([(cx + s*104, 70), (cx + s*24, 158), (cx + s*108, 212)], np.int32), K, cv2.LINE_AA); cv2.fillConvexPoly(im, np.array([(cx + s*92, 104), (cx + s*50, 158), (cx + s*94, 184)], np.int32), (196, 104, 118, 255), cv2.LINE_AA); cv2.ellipse(im, (cx + s*46, 222), (27, 24), 0, 0, 360, (238, 204, 72, 255), -1, cv2.LINE_AA); cv2.ellipse(im, (cx + s*46, 222), (7, 20), 0, 0, 360, K, -1, cv2.LINE_AA); cv2.ellipse(im, (cx + s*44, 655), (50, 27), 0, 0, 360, K, -1, cv2.LINE_AA); [cv2.line(im, (cx + s*30, 262 + 9*k), (cx + s*150, 246 + 22*k), (150, 150, 156, 255), 3, cv2.LINE_AA) for k in range(3)]
    cv2.fillConvexPoly(im, np.array([(cx - 11, 250), (cx + 11, 250), (cx, 264)], np.int32), (214, 120, 132, 255), cv2.LINE_AA); t = np.linspace(0, 1, 40); q = np.stack([cx + 100 + 118*np.sin(t*2.6), 640 - 330*t + 40*np.sin(t*6)], 1).astype(np.int32); cv2.polylines(im, [q], False, K, 38, cv2.LINE_AA); return im
def texto(t, color=(235, 235, 230), tam=3., grueso=9, fuente=cv2.FONT_HERSHEY_DUPLEX, fondo=None, margen=24, gasta=.0):
    (w, h), b = cv2.getTextSize(t, fuente, tam, grueso); im = _lienzo(w + 2*margen, h + b + 2*margen)
    if fondo: im[...] = fondo + (255,)
    cv2.putText(im, t, (margen, h + margen), fuente, tam, color + (255,), grueso, cv2.LINE_AA); return _gasta(im, 5, gasta) if gasta else im
