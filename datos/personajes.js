/*
  PERSONAJES — tarjetas de la sección "Personajes".
  aparece:  id de la parte donde se desbloquea la tarjeta (el lector debe haberla leído).
  imagen:   ruta opcional, por ejemplo "img/personajes/josh.jpg" (formato vertical 3:4).
            Las de Josh, BARK, Iván, Elena, Mateo, Sofía, Vale, Zet, el Alfa, el Gancho y el Caminante son las imágenes
            oficiales de los videos de TikTok. Las de Fernanda y los infectados que no tenían imagen son fotos de su
            modelo 3D actual (herramientas/modelos3d: se vuelven a sacar cuando cambia el modelo).
  modelo3d: ruta opcional a un modelo .glb (para cuando tengas los modelos 3D).
  grupo:    "grupo" | "secundario" | "maquina" | "infectado"
*/
window.DC_PERSONAJES = [
  {
    id: "josh", nombre: "Josh", grupo: "grupo", aparece: "prologo", color: "#3da5ff",
    rol: "El narrador", edad: "20 años · Ingeniería",
    frase: "Cuando tengo miedo, cuento.",
    descripcion: "Inventor de BARK. Sudadera azul, lentes plateados redondos y un auricular con un led azul en la oreja derecha. Cuenta escalones, segundos y pasos para no pensar en otras cosas.",
    arma: "Pata de butaca y hoja de guillotina con mango de cinta de aislar",
    imagen: "img/personajes/josh.jpg", modelo3d: "#/taller/josh"
  },
  {
    id: "bark", nombre: "BARK", grupo: "maquina", aparece: "prologo", color: "#3da5ff",
    rol: "La IA de Josh", edad: "Versión 3.9 / 4.0",
    frase: "Josh. Interrumpí la actualización.",
    descripcion: "No tiene cuerpo: su núcleo vive en un maletín de aluminio negro con un anillo de luz azul. Ve por las cámaras, calcula probabilidades y nunca rompe una instrucción. Casi nunca.",
    arma: "Cámaras, dron de carga y el Arañoide",
    imagen: "img/personajes/bark.jpg", modelo3d: "#/taller/maletin_bark"
  },
  {
    id: "ivan", nombre: "Iván", grupo: "grupo", aparece: "1.1", color: "#9aa4ae",
    rol: "El callado del 503", edad: "19 años · Ingeniería",
    frase: "Hoy nada funciona como debería.",
    descripcion: "Flaco, encorvado, con el pelo tapándole la cara y una sudadera de una banda de rock. Seis sábados sin que nadie le oyera la voz.",
    arma: "Hacha de mano",
    imagen: "img/personajes/ivan.jpg", modelo3d: "#/taller/ivan"
  },
  {
    id: "elena", nombre: "Elena", grupo: "grupo", aparece: "1.2", color: "#b9d6e8",
    rol: "La de las llaves", edad: "20 años · Ciencias",
    frase: "Lo mismo que acabas de hacer, pero mejor.",
    descripcion: "Becaria de servicios escolares. Coleta alta, lentes de armazón negro y un llavero con más llaves de las que una persona normal debería cargar. No pierde el tiempo discutiendo.",
    arma: "Extintor y llaves maestras",
    imagen: "img/personajes/elena.jpg", modelo3d: "#/taller/elena"
  },
  {
    id: "mateo", nombre: "Mateo", grupo: "grupo", aparece: "1.2", color: "#a0522d",
    rol: "El muro", edad: "21 años · Medicina",
    frase: "¿Son de los nuestros?",
    descripcion: "Uno noventa y seis, exboxeador, con las manos vendadas como para entrenar y una cicatriz que le parte la ceja. Habla poco y bajito.",
    arma: "Puños vendados y una barreta",
    imagen: "img/personajes/mateo.jpg", modelo3d: "#/taller/mateo"
  },
  {
    id: "sofia", nombre: "Sofía", grupo: "grupo", aparece: "1.2", color: "#ff8fa3",
    rol: "La médica", edad: "20 años · Medicina",
    frase: "¿A qué hora te mordieron?",
    descripcion: "Prodigio de Medicina con acceso a los laboratorios. Libreta de pasta roja, un reloj demasiado grande para su muñeca y la costumbre de anotar la hora de todo.",
    arma: "Botiquín, libreta y laboratorio",
    imagen: "img/personajes/sofia.jpg", modelo3d: "#/taller/sofia"
  },
  {
    id: "fernanda", nombre: "Fernanda", grupo: "secundario", aparece: "1.2", color: "#c9a0dc",
    rol: "La hermana de Mauricio", edad: "Estudiante",
    frase: "Mi hermano confió en ti para encontrarme.",
    descripcion: "Sudadera de la universidad dos tallas más grande y un celular apagado en la mano, apretado como si fuera algo vivo.",
    arma: "Un cuchillo que no sabe usar",
    imagen: "img/personajes/fernanda.jpg", modelo3d: "#/taller/fernanda"
  },
  {
    id: "vale", nombre: "Valeria «Vale»", grupo: "grupo", aparece: "1.4", color: "#f5a623",
    rol: "La más rápida", edad: "20 años · Ciencias del Deporte",
    frase: "Necesitaré un sacapuntas.",
    descripcion: "Estudiante de intercambio, vive en Canadá y su papá es de aquí. Trenza larga, pecas y ojos gris verdoso. Tira con arco desde los doce.",
    arma: "La ballesta de Josh, cargada con lápices",
    imagen: "img/personajes/vale.jpg", modelo3d: "#/taller/vale"
  },
  {
    id: "aranoide", nombre: "Arañoide V1", grupo: "maquina", aparece: "1.6", color: "#6b8e23",
    rol: "El rescate", edad: "Robot agrícola",
    frase: "Aquí 3.9. Comienzo despeje.",
    descripcion: "Domo de acero verde con ocho patas, diseñado para caminar entre cultivos sin pisar una mata. Lo maneja BARK 3.9, con la voz de hace un año.",
    arma: "Dos guadañas encadenadas y lo que encuentra en el camino",
    imagen: "img/personajes/aranoide.jpg", modelo3d: "#/taller/aranoide"
  },
  {
    id: "camion", nombre: "El camión", grupo: "maquina", aparece: "1.9", color: "#2f6fd6",
    rol: "La salida", edad: "Camión de la universidad · 42 asientos",
    frase: "Camión listo.",
    descripcion: "El camión azul que llevaba a los equipos a los torneos. Se quedó porque tenía descompuesto el aire. El Arañoide lo blindó con puertas de carro amarradas con cadena: un Tsuru rojo, una camioneta blanca y dos puertas de un taxi.",
    arma: "Su propio peso",
    imagen: "img/escenas/camion-armadillo.jpg", modelo3d: "#/taller/autobus"
  },
  {
    id: "zet", nombre: "Zet", grupo: "secundario", aparece: "1.9", color: "#8b929b",
    rol: "El conserje", edad: "60 años",
    frase: "Yo no sé manejar camión.",
    descripcion: "Bigote canoso, gorra gris y un manojo de llaves al cinturón. Pasó la mañana encerrado en el cuarto de limpieza, mirando por la rejilla.",
    arma: "Un trapeador que no suelta",
    imagen: "img/personajes/zet.jpg", modelo3d: "#/taller/zet"
  },
  {
    id: "alfa", nombre: "El Alfa", grupo: "infectado", aparece: "1.2", color: "#c8102e",
    rol: "El que no corría", edad: "Infectado",
    frase: "Movía los dedos despacio, uno por uno, como si contara.",
    descripcion: "Más bajo y flaco que los demás. No persigue el ruido. Los otros se apartan de él como el agua alrededor de una piedra, y rompe las cámaras que lo miran.",
    arma: "Los demás",
    imagen: "img/personajes/alfa.jpg", modelo3d: "#/taller/alfa"
  },
  {
    id: "guardia", nombre: "Guardia Fracturado", grupo: "infectado", aparece: "1.2", color: "#7a5c3a",
    rol: "Exclusivo del libro", edad: "Infectado",
    frase: "Caseta uno, reporte.",
    descripcion: "Huesos rotos que no le impiden seguir subiendo escaleras. Su radio sigue pidiendo reporte.",
    arma: "—", imagen: "img/personajes/guardia.jpg", modelo3d: "#/taller/guardia"
  },
  {
    id: "bata", nombre: "Bata Rota", grupo: "infectado", aparece: "1.3", color: "#e8e8e8",
    rol: "Exclusivo del libro", edad: "Infectado",
    frase: "No mordía. Desgarraba.",
    descripcion: "Investigadores de los laboratorios del segundo piso, con las batas hechas tiras.",
    arma: "—", imagen: "img/personajes/bata.jpg", modelo3d: "#/taller/bata"
  },
  {
    id: "corredor", nombre: "Corredor de Campus", grupo: "infectado", aparece: "1.6", color: "#2a6fdb",
    rol: "Exclusivo del libro", edad: "Infectado",
    frase: "Corrían como alguien que entrenó toda la vida para eso.",
    descripcion: "Atletas del estadio, todavía con el número de competidor prendido en el pecho. Rápidos y contagiosos.",
    arma: "—", imagen: "img/personajes/corredor.jpg", modelo3d: "#/taller/corredor"
  },
  {
    id: "gancho", nombre: "Cazador de Gancho", grupo: "infectado", aparece: "1.6", color: "#5f6b73",
    rol: "Especial", edad: "Infectado",
    frase: "Lengua prensil. Alcance: seis metros.",
    descripcion: "Brazos y piernas demasiado largos. Vive colgado de techos y cornisas, con una lengua que termina en un anzuelo de hueso.",
    arma: "—", imagen: "img/personajes/gancho.jpg", modelo3d: "#/taller/gancho"
  },
  {
    id: "crisol", nombre: "El Crisol", grupo: "infectado", aparece: "1.7", color: "#b5c934",
    rol: "Especial", edad: "Infectado",
    frase: "Ácido, parecido al del estómago, pero mucho más fuerte.",
    descripcion: "Panza hinchada y translúcida donde burbujea un ácido amarillo verdoso. Escupe desde la sombra.",
    arma: "—", imagen: "img/personajes/crisol.jpg", modelo3d: "#/taller/crisol"
  },
  {
    id: "eco", nombre: "El Eco", grupo: "infectado", aparece: "1.8", color: "#d9d9d9",
    rol: "Especial", edad: "Infectado",
    frase: "Las grabaciones gritan así.",
    descripcion: "Silueta bajita, garganta inflamada como una bolsa. Copia voces y las repite, exactamente igual, para atraer gente.",
    arma: "—", imagen: "img/personajes/eco.jpg", modelo3d: "#/taller/eco"
  },
  {
    id: "caminante", nombre: "Caminante Lacrimógeno", grupo: "infectado", aparece: "1.9", color: "#d4c24a",
    rol: "Especial", edad: "Infectado",
    frase: "Transforma en segundos.",
    descripcion: "Camina lento entre los demás y suelta una nube amarillenta. Quien la respira tose, escupe espuma y deja de ser quien era.",
    arma: "—", imagen: "img/personajes/caminante.jpg", modelo3d: "#/taller/caminante"
  }
];
