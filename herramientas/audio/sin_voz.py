"""Quita la voz de una canción con herramientas gratuitas (librosa): REPET-SIM sobre el canal central
(donde va la voz) y deja intacto lo que suena a los lados. Uso: sin_voz.py entrada salida.wav"""
import sys, numpy as np, librosa, soundfile as sf
ent, sal = sys.argv[1], sys.argv[2]
y, sr = librosa.load(ent, sr=44100, mono=False)
if y.ndim == 1: y = np.stack([y, y])
mid, side = (y[0] + y[1]) / 2, (y[0] - y[1]) / 2
S_full, fase = librosa.magphase(librosa.stft(mid, n_fft=4096, hop_length=1024))
# fondo: lo que se repite en la canción (acompañamiento); la voz cambia y no se repite igual
S_fondo = librosa.decompose.nn_filter(S_full, aggregate=np.median, metric="cosine",
                                      width=int(librosa.time_to_frames(2, sr=sr, hop_length=1024)))
S_fondo = np.minimum(S_full, S_fondo)
m_voz = librosa.util.softmask(S_full - S_fondo, 10 * S_fondo, power=2)
m_fondo = librosa.util.softmask(S_fondo, 2 * (S_full - S_fondo), power=2)
# los graves (bajo, bombo) se quedan siempre: la voz casi no baja de 150 Hz
f = librosa.fft_frequencies(sr=sr, n_fft=4096)
m_fondo[f < 150, :] = 1.0
mid_fondo = librosa.istft(m_fondo * S_full * fase, hop_length=1024, length=len(mid))
L, R = mid_fondo + side, mid_fondo - side
out = np.stack([L, R], 1)
out /= max(1.0, np.abs(out).max() / 0.98)
sf.write(sal, out, sr)
print("listo", sal, round(len(mid) / sr, 1), "s")
