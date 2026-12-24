"""Escribe ../andares.npz: los ciclos de caminar y correr que usa andares.py. Necesita las capturas en .bvh (CMU=carpeta que tiene data/).

    CMU=/donde/esten python3 guarda.py ../andares.npz"""
import numpy as np, sys
from ciclo import ciclo, resumen, enteros
from scipy.spatial.transform import Rotation as Q
PAREJOS = {  # nombre: (tomas de la misma persona, ondas que se quedan). Se promedian todos los medios pasos: queda simétrico
 "camina_h": ([f"35_0{i}" for i in range(1, 9)], 9),                     # hombre
 "camina_m": (["113_25"], 7),                                            # mujer
 "trota": (["16_35", "16_36", "16_45", "16_46"], 8),
 "corre": ([f"35_{i}" for i in range(17, 23)], 9),
}
CHUECOS = dict(zombi2="120_22", zombi3="104_42", herida="91_24")         # disparejos: ciclos enteros, sin espejo
if __name__ == "__main__":
    o = {}
    for n, (t, k) in list(PAREJOS.items()) + [(n, (t, 0)) for n, t in CHUECOS.items()]:
        C, T, v, m = ciclo(t, k) if k else enteros(t); resumen(n, C, T, v, m); o[n + "/T"] = np.float32(T); o[n + "/v"] = np.float32(v)
        for q, A in C.items(): q = q if isinstance(q, str) else "_".join(q); o[f"{n}/{q}"] = (A if A.ndim == 2 else Q.from_matrix(A).as_quat()).astype(np.float32)
    np.savez_compressed(sys.argv[1], **o)
