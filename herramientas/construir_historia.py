#!/usr/bin/env python3
"""
Convierte los capítulos de /contenido en datos/historia.js para la página.

Uso (desde la carpeta del repositorio):
    python3 herramientas/construir_historia.py

Cómo se organiza /contenido:
    contenido/capitulo-1/capitulo.json   -> número, título y sinopsis del capítulo
    contenido/capitulo-1/00-prologo.md   -> cada parte en su propio archivo .md
    contenido/capitulo-1/1-1.md          -> se ordenan por nombre de archivo

Dentro de cada .md:
    # Título de la parte            (la primera línea)
    Párrafos normales, *cursiva* y **negritas**.
    Bloques entre ``` se muestran como documentos:
        REGISTRO DE SISTEMA ...  -> registro de BARK
        REGISTRO INTERNO ...     -> registro interno de BARK
        LIBRETA ...              -> página de la libreta de Sofía
        ARCHIVO ...              -> archivo de investigación
No necesita instalar nada: solo Python 3.
"""
import html
import json
import re
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
CONTENIDO = RAIZ / "contenido"
SALIDA = RAIZ / "datos" / "historia.js"
PALABRAS_POR_MINUTO = 230


def en_linea(texto: str) -> str:
    t = html.escape(texto, quote=False)
    t = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", t)
    t = re.sub(r"(?<![\w*])\*(?!\s)(.+?)(?<!\s)\*(?![\w*])", r"<em>\1</em>", t)
    return t


def tipo_documento(texto: str) -> tuple[str, str]:
    primera = texto.strip().split("\n", 1)[0].upper()
    if "REGISTRO INTERNO" in primera:
        return "doc-interno", "Registro interno de BARK"
    if "REGISTRO" in primera:
        return "doc-registro", "Registro de sistema"
    if "LIBRETA" in primera:
        return "doc-libreta", "Libreta de Sofía"
    if "ARCHIVO" in primera:
        return "doc-archivo", "Archivo de investigación"
    return "doc-registro", "Documento"


def convertir(md: str) -> tuple[str, str, int]:
    lineas = md.replace("\r\n", "\n").split("\n")
    titulo = ""
    partes: list[str] = []
    parrafo: list[str] = []
    palabras = 0
    i = 0

    def cerrar_parrafo():
        nonlocal parrafo, palabras
        if parrafo:
            texto = " ".join(s.strip() for s in parrafo).strip()
            if texto:
                palabras += len(re.findall(r"\w+", texto))
                partes.append(f"<p>{en_linea(texto)}</p>")
            parrafo = []

    while i < len(lineas):
        linea = lineas[i]
        if linea.startswith("# ") and not titulo:
            titulo = linea[2:].strip()
        elif linea.startswith("```"):
            cerrar_parrafo()
            bloque = []
            i += 1
            while i < len(lineas) and not lineas[i].startswith("```"):
                bloque.append(lineas[i])
                i += 1
            texto = "\n".join(bloque)
            palabras += len(re.findall(r"[^\W\d_]+", texto))
            clase, etiqueta = tipo_documento(texto)
            partes.append(
                f'<figure class="doc {clase}"><figcaption>{etiqueta}</figcaption>'
                f"<pre>{html.escape(texto, quote=False)}</pre></figure>"
            )
        elif linea.startswith("## "):
            cerrar_parrafo()
            partes.append(f"<h3>{en_linea(linea[3:].strip())}</h3>")
        elif not linea.strip():
            cerrar_parrafo()
        else:
            parrafo.append(linea)
        i += 1
    cerrar_parrafo()
    return titulo, "\n".join(partes), palabras


def main():
    capitulos = []
    for carpeta in sorted(CONTENIDO.glob("capitulo-*"), key=lambda p: int(p.name.split("-")[1])):
        meta = json.loads((carpeta / "capitulo.json").read_text(encoding="utf-8"))
        partes = []
        for archivo in sorted(carpeta.glob("*.md")):
            titulo, cuerpo, palabras = convertir(archivo.read_text(encoding="utf-8"))
            ident = archivo.stem
            m = re.match(r"(\d+)-(\d+)$", ident)
            if m:
                ident = f"{m.group(1)}.{m.group(2)}"
                numero, _, nombre = titulo.partition(" ")
            else:
                ident = ident.split("-", 1)[-1]
                numero, _, nombre = titulo.partition(":")
                nombre = nombre.strip()
            partes.append({
                "id": ident,
                "numero": numero.strip(),
                "titulo": nombre.strip() or titulo,
                "palabras": palabras,
                "minutos": max(1, round(palabras / PALABRAS_POR_MINUTO)),
                "html": cuerpo,
            })
        capitulos.append({**meta, "partes": partes})
    datos = {"capitulos": capitulos}
    SALIDA.parent.mkdir(exist_ok=True)
    SALIDA.write_text(
        "/* Generado por herramientas/construir_historia.py. No lo edites a mano: "
        "edita /contenido y vuelve a correr el script. */\n"
        "window.DC_HISTORIA = " + json.dumps(datos, ensure_ascii=False, indent=1) + ";\n",
        encoding="utf-8",
    )
    total = sum(p["palabras"] for c in capitulos for p in c["partes"])
    for c in capitulos:
        for p in c["partes"]:
            print(f'  {p["id"]:>8}  {p["palabras"]:>5} palabras  {p["titulo"]}')
    print(f"Listo: {SALIDA.relative_to(RAIZ)} ({total} palabras)")


if __name__ == "__main__":
    main()
