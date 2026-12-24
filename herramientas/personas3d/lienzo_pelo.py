"""Textura del cabello: cada mechón es un rectángulo derecho dentro de la imagen, con más detalle a lo ancho que a lo largo.
Así los surcos caen justo sobre las columnas de pixeles y salen limpios (sin puntitos) aunque la imagen sea chica."""
import numpy as np
from pintura import Lienzo, rasteriza

def acomoda(w, h, N):
    """repisas: rectángulos de mayor a menor -> esquinas y altura usada"""
    o = np.argsort(-h, kind="stable"); P = np.zeros((len(w), 2)); x = y = r = 0.
    for i in o:
        if x + w[i] > N: y += r; x = r = 0.
        P[i] = x, y; x += w[i]; r = max(r, h[i])
    return P, y + r

class LienzoPelo(Lienzo):
    """una o varias piezas de cabello en la misma imagen (cabello, barba…): q = parte o lista de partes con `datos` y `peinado`"""
    def __init__(self, q, d=None, N=1024, largo=.42, pad=4, casco=None):
        Q = q if isinstance(q, list) else [q]; D = [p["datos"] for p in Q] if d is None else [d]; DC = [p["peinado"].detalle_casco for p in Q] if casco is None else [casco]; W, H, R = [], [], []
        for p, d, dc in zip(Q, D, DC):
            F, loc = p["F"], d["loc"]; i = np.round(loc[:, 2]).astype(int); fi = i[F[:, 0]]; pelo = fi >= 0; nt, no = d["nt"][F[:, 0]].astype(float), d["no"][F[:, 0]].astype(float); C = d["col"][F].astype(float); v = loc[:, 1][F]; an = np.ptp(v, axis=1) < 1e-6
            env = pelo & ~an & (np.ptp(C, axis=1) > nt/2); C[env] = np.where(C[env] < nt[env][:, None]/2, C[env] + nt[env][:, None], C[env]); x = np.where(C <= no[:, None] - 1, C/np.maximum(no[:, None] - 1, 1), 1 + (C - no[:, None] + 1)/np.maximum(nt - no + 1, 1)[:, None]*.22)/1.22
            m = max(int(i.max()) + 1, 0); A, L, hay = np.zeros(m), np.zeros(m), np.zeros(m, bool); b = i >= 0; np.maximum.at(A, i[b], d["med"][b]); np.maximum.at(L, i[b], d["lar"][b]); hay[fi[pelo]] = True; ids = np.nonzero(hay)[0]; inv = np.zeros(m + 1, int); inv[ids] = np.arange(len(ids)) + len(W); W += list(A[ids]*2000*1.10*1.22); H += list(L[ids]*1000*largo); U = d["mapa"][F]*1000; per = d.get("periodo", 0.)*1000; kc = None; c0 = 0
            if per: e = np.ptp(U[..., 0], axis=1) > per/2; U[e, :, 0] = np.where(U[e, :, 0] < 0, U[e, :, 0] + per, U[e, :, 0])
            if (~pelo).any(): c0 = U[~pelo].reshape(-1, 2).min(0); cw, ch = np.ptp(U[~pelo].reshape(-1, 2), axis=0); kc = len(W); W.append(cw*dc); H.append(ch*dc)
            R.append((pelo, inv[np.maximum(fi, 0)], x, v, U, c0, kc, dc))
        W, H = np.array(W), np.array(H); a, b = .15, 9.
        for _ in range(26): s = (a + b)/2; w, h = np.maximum(W*s, 5) + pad, np.maximum(H*s, 5) + pad; ok = w.max() <= N and acomoda(w, h, N)[1] <= N; a, b = (s, b) if ok else (a, s)
        s = a; w, h = np.maximum(W*s, 5), np.maximum(H*s, 5); P, _ = acomoda(w + pad, h + pad, N); ex = []
        for p, (pelo, j, x, v, U, c0, kc, dc) in zip(Q, R):
            UV = np.zeros((len(pelo), 3, 2)); UV[..., 0] = P[j, 0][:, None] + pad/2 + x*w[j][:, None]; UV[..., 1] = P[j, 1][:, None] + pad/2 + v*h[j][:, None]
            if (~pelo).any(): z = ~pelo; UV[z] = P[kc] + pad/2 + (U[z] - c0)*dc*s
            p["uvc"] = UV/N; ex.append(np.stack([np.where(pelo, s, s*dc), np.where(pelo, s*largo, s*dc)], 1))
        self.p, self.N, self.pxmm = Q, N, s; self.UV = np.concatenate([p["uvc"].reshape(-1, 2) for p in Q]); nt = len(self.UV)//3; idx, a_, b_ = rasteriza(self.UV*N - .5, np.arange(nt*3).reshape(-1, 3), N, N); self.hay = idx >= 0; self.t = idx[self.hay]; self.w = np.stack([1 - a_ - b_, a_, b_], -1)[self.hay].astype(np.float32); self.pie = np.concatenate([np.full(len(p["F"]), k) for k, p in enumerate(Q)])[self.t]; self.t0 = np.cumsum([0] + [len(p["F"]) for p in Q]); self.uso = self.hay.mean(); self.res = {}; self.px2 = np.concatenate(ex)[self.t].astype(np.float32); print("   cabello %d px, %.2f px/mm a lo ancho, uso %.0f%%, %d mechones" % (N, s, 100*self.uso, len(W)), flush=True)
