# Día Cero: Carne y Acero

La casa de la historia en internet: el libro completo por capítulos, gratis, con banda sonora, personajes, donaciones, créditos y redes.

*Escrito por Josh. Registrado por BARK.* — © 2026 JoshdaBark

## Qué tiene

- **Lector por capítulos:** guarda en qué parte y en qué línea se quedó cada lector, con letra ajustable y fondo noche, sepia o claro.
- **Ambiente que cambia mientras lees:** el fondo cambia de color según la escena y puede llevar imágenes y cambiar de canción.
- **Banda sonora:** un reproductor que sigue sonando aunque cambies de sección.
- **Personajes:** tarjetas que se desbloquean al avanzar, con espacio para un retrato y un modelo 3D.
- **Apoyar, créditos y redes:** los botones salen como «Próximamente» hasta que pongas tus enlaces.

Es una página estática (HTML, CSS y JavaScript), sin servidor ni base de datos.

## Publicarla gratis con GitHub Pages

1. En GitHub, abre el repositorio → **Settings** → **Pages**.
2. En **Source** elige **Deploy from a branch**, rama `main` y carpeta `/ (root)`. Guarda.
3. En un par de minutos queda en `https://mesudadedillo-jpg.github.io/DAYCERO/`.

## Cómo editarla

Todo lo que vas a cambiar seguido está en la carpeta `datos/`. Son archivos de texto: se editan desde GitHub con el lápiz ✏️.

| Quiero… | Edito… |
| --- | --- |
| Poner mis redes, donaciones, Play Libros o Roblox | `datos/config.js` |
| Agregar o cambiar canciones | `datos/musica.js` (y los .mp3 en `musica/`) |
| Agregar retratos o modelos 3D de personajes | `datos/personajes.js` (y las imágenes en `img/personajes/`) |
| Cambiar el fondo, las imágenes o la canción de una escena | `datos/escenas.js` (y las imágenes en `img/escenas/`) |
| Poner a quienes donaron en Créditos | `agradecimientos` en `datos/config.js` |

### Subir un capítulo nuevo

1. Crea la carpeta `contenido/capitulo-2/` con un `capitulo.json`, igual que el del capítulo 1.
2. Pon cada parte en su archivo: `2-1.md`, `2-2.md`… Cada archivo empieza con `# 2.1 Título`.
3. Corre `python3 herramientas/construir_historia.py`, que regenera `datos/historia.js`.
4. Agrega en `datos/escenas.js` las escenas y la canción de cada parte nueva.

En los `.md`, los bloques entre tres comillas invertidas (```) se muestran como documentos: `REGISTRO DE SISTEMA`, `REGISTRO INTERNO`, `LIBRETA` o `ARCHIVO`, según la primera línea del bloque.

## Estructura

```
index.html                  la página
css/estilos.css             colores, letras y diseño
js/app.js                   el lector, las secciones y el reproductor
datos/                      configuración, historia, personajes, música y escenas
contenido/capitulo-1/       el texto original de cada parte (.md)
herramientas/               script que convierte /contenido en datos/historia.js
img/  musica/  modelos/     imágenes, canciones y modelos 3D
```

Para probarla en tu computadora, abre `index.html` con doble clic, o corre `python3 -m http.server` en esta carpeta y entra a `http://localhost:8000`.
