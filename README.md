# Día Cero: Carne y Acero

La casa de la historia en internet: el libro completo por capítulos, gratis, con banda sonora, personajes, donaciones, créditos y redes.

*Escrito por Josh. Registrado por BARK.* — © 2026 JoshdaBark

## Qué tiene

- **Lector por capítulos:** guarda en qué parte y en qué línea se quedó cada lector, con letra ajustable y fondo noche, sepia o claro.
- **Ambiente que cambia mientras lees:** el fondo cambia de color según la escena y puede llevar imágenes y cambiar de canción.
- **Banda sonora:** un reproductor que sigue sonando aunque cambies de sección.
- **Personajes:** tarjetas con su retrato oficial que se desbloquean al avanzar, con espacio para un modelo 3D.
- **Apoyar, créditos y redes:** solo se muestran las opciones que ya tienen enlace.

Es una página estática (HTML, CSS y JavaScript), sin servidor ni base de datos.

## Dónde está publicada

En **https://daycero.vercel.app** (Vercel). Cada vez que se sube un cambio a la rama `main`, Vercel la vuelve a publicar sola en uno o dos minutos.

## Donaciones: cómo activarlas

La página no cobra por sí misma: manda a quien dona a un servicio que cobra y te deposita a ti. Solo aparecen las opciones que ya tienen enlace en `datos/config.js`.

1. **Mercado Pago (recomendado en México):** en la app de Mercado Pago entra a *Cobrar* → *Link de pago*, elige que la persona escriba el monto y copia el enlace. Pégalo en `url` de Mercado Pago. El dinero llega a tu cuenta de Mercado Pago y de ahí lo pasas a tu banco.
2. **Ko-fi (para gente de otros países):** crea tu página en ko-fi.com, conecta Stripe para recibir pagos y pega el enlace de tu página en `url` de Ko-fi.
3. **Transferencia SPEI (opcional):** si quieres mostrar tus datos bancarios, escríbelos tú en `transferencia` dentro de `datos/config.js`. Si la CLABE está vacía, esa tarjeta no aparece.

## Cómo editarla

Todo lo que vas a cambiar seguido está en la carpeta `datos/`. Son archivos de texto: se editan desde GitHub con el lápiz ✏️.

| Quiero… | Edito… |
| --- | --- |
| Poner mis redes, donaciones, transferencia, Play Libros o Roblox | `datos/config.js` |
| Agregar o cambiar canciones | `datos/musica.js` (y los .mp3 en `musica/`) |
| Cambiar la frase, la tarjeta, el retrato o el modelo 3D de un personaje | `datos/personajes.js` (y las imágenes en `img/personajes/`) |
| Cambiar la biografía, los datos clínicos o el estado actual de un personaje | `datos/expedientes.js` |
| Cambiar qué suena en cada momento de la lectura | `datos/sonidos.js` (y los .mp3 en `sonidos/`); revísalo con `node herramientas/revisar_sonidos.js` |
| Cambiar el fondo, las imágenes o la canción de una escena | `datos/escenas.js` (y las imágenes en `img/escenas/`) |
| Cambiar vida, daño y ataques de la práctica 3D | `juego/reglas.json` (ver `juego/LEEME.md`) |
| Poner a quienes donaron en Créditos | `agradecimientos` en `datos/config.js` |

### Subir un capítulo nuevo

1. Crea la carpeta `contenido/capitulo-2/` con un `capitulo.json`, igual que el del capítulo 1.
2. Pon cada parte en su archivo: `2-1.md`, `2-2.md`… Cada archivo empieza con `# 2.1 Título`.
3. Corre `python3 herramientas/construir_historia.py`, que regenera `datos/historia.js`.
4. Agrega en `datos/escenas.js` las escenas y la canción de cada parte nueva, y en `datos/sonidos.js` sus efectos.

En los `.md`, los bloques entre tres comillas invertidas (```) se muestran como documentos: `REGISTRO DE SISTEMA`, `REGISTRO INTERNO`, `LIBRETA` o `ARCHIVO`, según la primera línea del bloque.

## Estructura

```
index.html                  la página
css/estilos.css             colores, letras y diseño
js/app.js                   el lector, las secciones y el reproductor
js/sonidos.js               los efectos de sonido del lector
datos/                      configuración, historia, personajes, expedientes, música, escenas y sonidos
contenido/capitulo-1/       el texto original de cada parte (.md)
herramientas/               script que convierte /contenido en datos/historia.js
js/juego/  juego/           la práctica dentro de los escenarios: el programa y sus reglas
img/  musica/  sonidos/  modelos/     imágenes, canciones, efectos y modelos 3D
```

Para probarla en tu computadora, abre `index.html` con doble clic, o corre `python3 -m http.server` en esta carpeta y entra a `http://localhost:8000`.
