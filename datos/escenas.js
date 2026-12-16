/*
  AMBIENTE DE LECTURA — cambia el fondo (y si quieres, la imagen y la canción)
  según lo que se está leyendo.

  Por cada parte:
    cancion:   id de la canción sugerida (ver datos/musica.js)
    escenas:   lista de momentos. Cada uno se activa cuando el lector llega al párrafo
               que contiene el texto de "desde" (copia unas palabras exactas del texto).
      ambiente: rutina | bark | sangre | pasillo | laboratorio | explanada | acero | silencio | camion
      imagen:   ruta opcional, por ejemplo "img/escenas/1-1-salon.jpg" (se ve de fondo, tenue)
      cancion:  opcional; si el lector activó "Música automática", cambia a esta canción

  Para agregar una imagen: súbela a img/escenas/ y escribe su ruta en "imagen".
*/
window.DC_ESCENAS = {
  "prologo": {
    cancion: "1107",
    escenas: [{ desde: "", ambiente: "bark", imagen: "" }]
  },
  "1.1": {
    cancion: "tema",
    escenas: [
      { desde: "", ambiente: "rutina", imagen: "img/escenas/salon-503.jpg" },
      { desde: "auricular se encendió solo", ambiente: "bark", imagen: "img/escenas/auricular.jpg", cancion: "1107" },
      { desde: "primer grito", ambiente: "sangre", imagen: "", cancion: "adrenaline" }
    ]
  },
  "1.2": {
    cancion: "cold",
    escenas: [
      { desde: "", ambiente: "pasillo", imagen: "" },
      { desde: "Entonces escuché la radio", ambiente: "sangre", imagen: "" },
      { desde: "Llegas tarde, Josh", ambiente: "pasillo", imagen: "", cancion: "cold" },
      { desde: "Perdí la cámara cuatro", ambiente: "explanada", imagen: "img/escenas/explanada-asta.jpg", cancion: "hungry" }
    ]
  },
  "1.3": {
    cancion: "heartbeat",
    escenas: [
      { desde: "", ambiente: "pasillo", imagen: "" },
      { desde: "Escuché el dron", ambiente: "bark", imagen: "" },
      { desde: "Después se lanzó contra Mateo", ambiente: "laboratorio", imagen: "img/escenas/laboratorio.jpg", cancion: "heartbeat" },
      { desde: "Y entonces la vi.", ambiente: "explanada", imagen: "" }
    ]
  },
  "1.4": {
    cancion: "bang",
    escenas: [
      { desde: "", ambiente: "explanada", imagen: "", cancion: "bang" },
      { desde: "Elena abrió la puerta. Salí", ambiente: "sangre", imagen: "" },
      { desde: "Tenía todo bajo control", ambiente: "rutina", imagen: "" }
    ]
  },
  "1.5": {
    cancion: "heartbeat",
    escenas: [
      { desde: "", ambiente: "laboratorio", imagen: "img/escenas/laboratorio.jpg", cancion: "heartbeat" },
      { desde: "Al segundo minuto empezó a temblar", ambiente: "sangre", imagen: "" },
      { desde: "Está dormido", ambiente: "laboratorio", imagen: "img/escenas/laboratorio.jpg" }
    ]
  },
  "1.6": {
    cancion: "tema",
    escenas: [
      { desde: "", ambiente: "acero", imagen: "img/escenas/aranoide-explanada.jpg", cancion: "tema" },
      { desde: "¡ALTO!", ambiente: "sangre", imagen: "" },
      { desde: "Entonces llegaron los del estadio", ambiente: "explanada", imagen: "", cancion: "bang" },
      { desde: "Una lengua", ambiente: "sangre", imagen: "img/escenas/techo-cafeteria.jpg" }
    ]
  },
  "1.7": {
    cancion: "survive",
    escenas: [
      { desde: "", ambiente: "acero", imagen: "img/escenas/aranoide-explanada.jpg", cancion: "hungry" },
      { desde: "Registrado: Alfa", ambiente: "explanada", imagen: "img/escenas/explanada-asta.jpg" },
      { desde: "Ya me queda poco", ambiente: "laboratorio", imagen: "img/escenas/laboratorio.jpg", cancion: "survive" },
      { desde: "Cruzó la explanada sin correr", ambiente: "explanada", imagen: "" },
      { desde: "Después, de golpe, silencio", ambiente: "silencio", imagen: "" }
    ]
  },
  "1.8": {
    cancion: "heartbeat",
    escenas: [
      { desde: "", ambiente: "silencio", imagen: "", cancion: "heartbeat" },
      { desde: "Es él.", ambiente: "laboratorio", imagen: "" },
      { desde: "Fue el celular de Camila", ambiente: "rutina", imagen: "" },
      { desde: "la puerta del laboratorio estaba abierta", ambiente: "sangre", imagen: "" }
    ]
  },
  "1.9": {
    cancion: "justdata",
    escenas: [
      { desde: "", ambiente: "sangre", imagen: "", cancion: "hungry" },
      { desde: "Camión listo", ambiente: "acero", imagen: "img/escenas/camion-armadillo.jpg", cancion: "tema" },
      { desde: "Ya estábamos todos arriba", ambiente: "explanada", imagen: "" },
      { desde: "Una lengua con una especie de anzuelo", ambiente: "sangre", imagen: "img/escenas/nube-amarilla.jpg" },
      { desde: "El camión arrancó", ambiente: "camion", imagen: "img/escenas/camion-armadillo.jpg" },
      { desde: "Tu familia llegó a la base", ambiente: "bark", imagen: "", cancion: "justdata" }
    ]
  }
};
