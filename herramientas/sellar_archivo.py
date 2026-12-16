#!/usr/bin/env python3
"""
Sella el «Archivo 12:58»: la historia extra y los modelos secretos, cifrados con una llave
que sale del código que se reparte en Morse en los comentarios de los videos.

Sin el código, lo que queda en el repositorio es ruido: el texto y los modelos van cifrados
con AES-256-GCM y la llave se deriva del código con PBKDF2 (SHA-256). El código NO se guarda
en ningún lado del repositorio.

Uso (desde la carpeta del repositorio):
    pip install cryptography
    python3 herramientas/sellar_archivo.py --codigo "TU CODIGO" \
        --historia /fuera/del/repo/extra.md \
        --catalogo /fuera/del/repo/entradas.json \
        --modelo sofia_entre=/fuera/del/repo/sofia_entre.glb \
        --modelo mateo_entre=/fuera/del/repo/mateo_entre.glb

Escribe datos/sellado.js y modelos/sellado/*.bin (borra los anteriores).
IMPORTANTE: nunca subas el .md ni los .glb originales al repositorio.

El código se normaliza igual que en la página: mayúsculas, sin acentos, solo letras y números.
"DESPUES SOFI 38", "Después, Sofi: 38" y "despuessofi38" son la misma llave.
"""
import argparse
import base64
import hashlib
import json
import os
import secrets
import shutil
import sys
import unicodedata
from pathlib import Path

from cryptography.hazmat.primitives.ciphers.aead import AESGCM

RAIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ / "herramientas"))
from construir_historia import convertir  # noqa: E402

ITER = 250_000


def normalizar(codigo: str) -> str:
    t = unicodedata.normalize("NFD", codigo.upper())
    return "".join(c for c in t if c.isascii() and c.isalnum())


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--codigo", required=True)
    ap.add_argument("--historia", required=True)
    ap.add_argument("--catalogo", required=True, help="JSON con las entradas del Taller de los modelos secretos")
    ap.add_argument("--modelo", action="append", default=[], help="id=ruta.glb")
    a = ap.parse_args()

    llave_txt = normalizar(a.codigo)
    if len(llave_txt) < 6:
        sys.exit("El código es demasiado corto.")
    sal = secrets.token_bytes(16)
    llave = hashlib.pbkdf2_hmac("sha256", llave_txt.encode(), sal, ITER, 32)
    aes = AESGCM(llave)

    titulo, cuerpo, palabras = convertir(Path(a.historia).read_text(encoding="utf-8"))
    cuerpo = cuerpo.replace('<figure class="doc doc-libreta"><figcaption>Libreta de Sofía</figcaption><pre>LIBRETA DE SOFÍA — antebrazo izquierdo',
                            '<figure class="doc doc-libreta"><figcaption>Notas de Sofía · antebrazo izquierdo</figcaption><pre>NOTAS DE SOFÍA — antebrazo izquierdo')

    salida_bin = RAIZ / "modelos" / "sellado"
    shutil.rmtree(salida_bin, ignore_errors=True)
    salida_bin.mkdir(parents=True)
    entradas = json.loads(Path(a.catalogo).read_text(encoding="utf-8"))
    archivos = {}
    for par in a.modelo:
        ident, ruta = par.split("=", 1)
        nombre = secrets.token_hex(10) + ".bin"
        iv = secrets.token_bytes(12)
        (salida_bin / nombre).write_bytes(iv + aes.encrypt(iv, Path(ruta).read_bytes(), None))
        archivos[ident] = "modelos/sellado/" + nombre
    for e in entradas:
        e["archivo"] = archivos.get(e["id"], e.get("archivo"))

    carga = json.dumps({"titulo": titulo, "html": cuerpo, "palabras": palabras,
                        "minutos": max(1, round(palabras / 230)), "modelos": entradas}, ensure_ascii=False).encode()
    iv = secrets.token_bytes(12)
    datos = aes.encrypt(iv, carga, None)
    # comprobador: para saber si la llave es correcta sin intentar descifrar todo
    iv2 = secrets.token_bytes(12)
    prueba = aes.encrypt(iv2, b"BARK", None)
    b64 = lambda b: base64.b64encode(b).decode()
    js = ("/* Archivo sellado (generado por herramientas/sellar_archivo.py). Va cifrado: sin la llave no se puede leer. */\n"
          "window.DC_SELLADO = " + json.dumps({"iter": ITER, "sal": b64(sal), "prueba": b64(iv2 + prueba), "datos": b64(iv + datos)}) + ";\n")
    (RAIZ / "datos" / "sellado.js").write_text(js, encoding="utf-8")
    print(f"Listo: datos/sellado.js ({len(datos) // 1024} KB) y {len(archivos)} modelos en modelos/sellado/")
    print(f"Llave normalizada: {len(llave_txt)} caracteres (no se guarda en el repositorio).")


if __name__ == "__main__":
    main()
