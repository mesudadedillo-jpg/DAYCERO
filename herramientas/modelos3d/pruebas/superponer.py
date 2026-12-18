# superponer.py salida.png : silueta de la referencia (rojo) vs la nuestra (cian), blanco = coinciden
import sys, numpy as np
from PIL import Image
from scipy import ndimage
ref = np.array(Image.open('/mnt/user-data/uploads/e019ab97-image.webp').convert('L')).astype(int)
mr = ref < 185
lab, n = ndimage.label(mr)
ventanas = [(0, 125), (110, 235), (230, 365), (360, 480)]
nuestros = [("f", "frente"), ("f", "espalda"), ("m", "espalda"), ("m", "frente")]
H = 640
def recorte(m, cx):
    ys, xs = np.nonzero(m); top, bot = ys.min(), ys.max()
    sub = m[top:bot+1]
    # centro: media de x en la fila de la cabeza (8% superior)
    hy = int(0.06*(bot-top)); hx = np.nonzero(sub[hy])[0]; cxh = hx.mean()
    return sub, cxh
def esc(sub, cx):
    s = H/sub.shape[0]; w = int(sub.shape[1]*s)
    im = Image.fromarray((sub*255).astype('uint8')).resize((max(w,1), H), Image.BILINEAR)
    return np.array(im) > 127, cx*s
filas = []
for (x0, x1), (n_, l_) in zip(ventanas, nuestros):
    cx = (x0+x1)//2
    # componente que contiene la cabeza (fila 40) más cerca del centro de la ventana
    ys, xs = np.nonzero(mr[:, x0:x1]); 
    cand = [lab[y, x0+x] for y, x in zip(ys, xs) if y < 60]
    cid = max(set(cand), key=cand.count)
    m = (lab == cid); m[:, :x0] = False; m[:, x1:] = False
    a, ca = esc(*recorte(m, cx))
    mo = np.array(Image.open(f"/tmp/_cmp_{n_}_{l_}.png").convert('RGBA'))[:, :, 3] > 128
    lo, no = ndimage.label(mo); mo = lo == np.argmax(np.bincount(lo.ravel())[1:]) + 1
    b, cb = esc(*recorte(mo, 0))
    W = 420; out = np.zeros((H, W, 3), int)
    for msk, c, col in ((a, ca, (255, 60, 60)), (b, cb, (60, 220, 255))):
        off = int(W/2 - c)
        for y in range(H):
            row = msk[y]; xs_ = np.nonzero(row)[0] + off; xs_ = xs_[(xs_ >= 0) & (xs_ < W)]
            for ch in range(3): out[y, xs_, ch] = np.maximum(out[y, xs_, ch], col[ch]) if col == (255,60,60) else out[y, xs_, ch] + col[ch]
    out = np.clip(out, 0, 255).astype('uint8')
    filas.append(out)
Image.fromarray(np.concatenate(filas, 1)).save(sys.argv[1]); print("ok")
