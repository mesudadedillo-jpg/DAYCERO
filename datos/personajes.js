/*
  PERSONAJES — tarjetas de la sección "Personajes". El expediente completo de cada uno está en datos/expedientes.js
  aparece:  id de la parte donde se desbloquea la tarjeta (el lector debe haber llegado a ella).
  rol:      la frase de la viñeta: algo que diría el personaje, o lo que dirían de él.
  oculto / hasta: nombre que se muestra mientras el lector no termina esa parte (para no adelantar el nombre real).
  imagen:   ruta opcional, por ejemplo "img/personajes/josh.jpg" (formato vertical 3:4). Sin imagen sale la inicial.
            Las de Josh, BARK, Iván, Elena, Mateo, Sofía, Vale, Zet, el Alfa, el Gancho y el Caminante son las imágenes
            oficiales de los videos de TikTok. Las demás son fotos de su modelo 3D actual (herramientas/modelos3d).
  modelo3d: ruta opcional a su modelo en el Taller.
  grupo:    "grupo" | "secundario" | "lista" (la lista de Elena) | "maquina" | "infectado"
*/
window.DC_PERSONAJES = [
  {
    id: "josh", nombre: "Josh", grupo: "grupo", aparece: "prologo", color: "#3da5ff",
    rol: "Si lo puedo contar, lo puedo aguantar", edad: "20 años · Ingeniería",
    frase: "Cuando tengo miedo, cuento.",
    descripcion: "Inventor de BARK. Sudadera azul, lentes plateados redondos y un auricular con un led azul en la oreja derecha. Cuenta escalones, segundos y pasos para no pensar en otras cosas.",
    arma: "Pata de butaca y hoja de guillotina con mango de cinta de aislar",
    imagen: "img/personajes/josh.jpg", modelo3d: "#/taller/josh"
  },
  {
    id: "ivan", nombre: "Iván", grupo: "grupo", aparece: "1.1", color: "#9aa4ae",
    rol: "No hablo mucho. Cuando hablo, háganme caso", edad: "19 años · Ingeniería",
    frase: "Hoy nada funciona como debería.",
    descripcion: "Flaco, encorvado, con el pelo tapándole la cara y una sudadera de una banda de rock. Seis sábados sin que nadie le oyera la voz.",
    arma: "Hacha de mano",
    imagen: "img/personajes/ivan.jpg", modelo3d: "#/taller/ivan"
  },
  {
    id: "elena", nombre: "Elena", grupo: "grupo", aparece: "1.2", color: "#b9d6e8",
    rol: "Yo no discuto: yo abro la puerta", edad: "20 años · Ciencias",
    frase: "Lo mismo que acabas de hacer, pero mejor.",
    descripcion: "Becaria de servicios escolares. Coleta alta, lentes de armazón negro y un llavero con más llaves de las que una persona normal debería cargar. No pierde el tiempo discutiendo.",
    arma: "Extintor y llaves maestras",
    imagen: "img/personajes/elena.jpg", modelo3d: "#/taller/elena"
  },
  {
    id: "mateo", nombre: "Mateo", grupo: "grupo", aparece: "1.2", color: "#a0522d",
    rol: "Detrás de mí. Lo demás, después", edad: "21 años · Medicina",
    frase: "¿Son de los nuestros?",
    descripcion: "Uno noventa y seis, exboxeador, con las manos vendadas como para entrenar y una cicatriz que le parte la ceja. Habla poco y bajito.",
    arma: "Puños vendados y una barreta",
    imagen: "img/personajes/mateo.jpg", modelo3d: "#/taller/mateo"
  },
  {
    id: "sofia", nombre: "Sofía", grupo: "grupo", aparece: "1.2", color: "#ff8fa3",
    rol: "Primero anoto la hora. Luego lloro", edad: "19 años · Medicina",
    frase: "¿A qué hora te mordieron?",
    descripcion: "Prodigio de Medicina con acceso a los laboratorios. Libreta de pasta roja, un reloj demasiado grande para su muñeca y la costumbre de anotar la hora de todo.",
    arma: "Botiquín, libreta y laboratorio",
    imagen: "img/personajes/sofia.jpg", modelo3d: "#/taller/sofia"
  },
  {
    id: "vale", nombre: "Valeria «Vale»", grupo: "grupo", aparece: "1.4", color: "#f5a623",
    rol: "Cuarenta y tres zancadas. Ni una más", edad: "19 años · Ciencias del Deporte",
    frase: "Necesitaré un sacapuntas.",
    descripcion: "Estudiante de intercambio, vive en Canadá y su papá es de aquí. Trenza larga, pecas y ojos gris verdoso. Tira con arco desde los doce.",
    arma: "La ballesta de Josh, cargada con lápices",
    imagen: "img/personajes/vale.jpg", modelo3d: "#/taller/vale"
  },
  {
    id: "fernanda", nombre: "Fernanda", grupo: "secundario", aparece: "1.2", color: "#c9a0dc",
    rol: "No sé usarlo, pero no lo voy a soltar", edad: "18 años · Salón 104",
    frase: "Mi hermano confió en ti para encontrarme.",
    descripcion: "Sudadera de la universidad dos tallas más grande y un celular apagado en la mano, apretado como si fuera algo vivo.",
    arma: "Un cuchillo que no sabe usar",
    imagen: "img/personajes/fernanda.jpg", modelo3d: "#/taller/fernanda"
  },
  {
    id: "zet", nombre: "Zet", grupo: "secundario", aparece: "1.9", color: "#8b929b",
    rol: "Yo nada más vine a trapear, mijo", edad: "60 años",
    frase: "Yo no sé manejar camión.",
    descripcion: "Bigote canoso, gorra gris y un manojo de llaves al cinturón. Pasó la mañana encerrado en el cuarto de limpieza, mirando por la rejilla.",
    arma: "Un trapeador que no suelta",
    imagen: "img/personajes/zet.jpg", modelo3d: "#/taller/zet"
  },
  {
    id: "bark", nombre: "BARK", grupo: "maquina", aparece: "prologo", color: "#3da5ff",
    rol: "Solo es un dato. El miedo lo pones tú", edad: "Versión 3.9 / 4.0",
    frase: "Josh. Interrumpí la actualización.",
    descripcion: "No tiene cuerpo: su núcleo vive en un maletín de aluminio negro con un anillo de luz azul. Ve por las cámaras, calcula probabilidades y nunca rompe una instrucción. Casi nunca.",
    arma: "Cámaras, dron de carga y el Arañoide",
    imagen: "img/personajes/bark.jpg", modelo3d: "#/taller/maletin_bark"
  },
  {
    id: "aranoide", nombre: "Arañoide V1", grupo: "maquina", aparece: "1.6", color: "#6b8e23",
    rol: "Denme medio segundo para no equivocarme", edad: "Robot agrícola",
    frase: "Aquí 3.9. Comienzo despeje.",
    descripcion: "Domo de acero verde con ocho patas, diseñado para caminar entre cultivos sin pisar una mata. Lo maneja BARK 3.9, con la voz de hace un año.",
    arma: "Dos guadañas encadenadas y lo que encuentra en el camino",
    imagen: "img/personajes/aranoide.jpg", modelo3d: "#/taller/aranoide"
  },
  {
    id: "dron", nombre: "El dron", grupo: "maquina", aparece: "1.3", color: "#7d8a99",
    rol: "Yo cargo. Ustedes corran", edad: "Dron de carga · 1.20 m",
    frase: "Un zumbido grave que hacía vibrar los vidrios.",
    descripcion: "Cuatro rotores y un arnés. Lo armé para mover equipo pesado en el taller de mi casa. Ese día le pedí cosas mucho más raras.",
    arma: "Una sirena para espantar pájaros",
    imagen: "img/vistas/objetos/dron_mensajero.webp", modelo3d: "#/taller/dron_mensajero"
  },
  {
    id: "camion", nombre: "El camión", grupo: "maquina", aparece: "1.9", color: "#2f6fd6",
    rol: "Nadie quiso subirse. Qué suerte", edad: "Camión de la universidad · 42 asientos",
    frase: "Camión listo.",
    descripcion: "El camión azul que llevaba a los equipos a los torneos. Se quedó porque tenía descompuesto el aire. El Arañoide lo blindó con puertas de carro amarradas con cadena: un Tsuru rojo, una camioneta blanca y dos puertas de un taxi.",
    arma: "Su propio peso",
    imagen: "img/escenas/camion-armadillo.jpg", modelo3d: "#/taller/autobus"
  },
  {
    id: "camila", nombre: "Camila", oculto: "La chica de al lado", hasta: "1.1", grupo: "lista", aparece: "1.1", color: "#e7a6c4",
    rol: "Llego a comer a las tres, ma", edad: "19 años · Salón 503",
    frase: "¿Qué haces?",
    descripcion: "Lentes redondos, cabello largo y negro y un celular con la funda llena de stickers de gatos. Se sentaba a mi izquierda. Ella me prestaba pluma y yo le pasaba la foto del pizarrón.",
    arma: "—",
    imagen: "img/vistas/personajes/camila_1.webp", modelo3d: "#/taller/camila"
  },
  {
    id: "ortega", nombre: "Profesor Ortega", grupo: "lista", aparece: "1.1", color: "#c9b27c",
    rol: "Todo se entiende si le pones suficientes flechas", edad: "56 años · Ecuaciones Diferenciales",
    frase: "Tranquilos. Seguro es una broma.",
    descripcion: "Calvo de la coronilla, bigote gris y unos lentes que se subía a la frente y después buscaba por todo el escritorio. En la mochila cargaba herramienta para apretar las butacas flojas.",
    arma: "Un estuche de desarmadores",
    imagen: "img/vistas/personajes/ortega_1.webp", modelo3d: "#/taller/ortega"
  },
  {
    id: "mauricio", nombre: "Mauricio", grupo: "lista", aparece: "1.1", color: "#7fb069",
    rol: "Primero mi hermana. Luego vemos", edad: "19 años · Salón 503",
    frase: "Es mi hermana. ¿Le puede marcar?",
    descripcion: "Gorra siempre al revés, menos ese día, que la traía hecha bolita en la mano. Habla rápido, como si mientras más dijera, más segura fuera a estar ella.",
    arma: "—",
    imagen: "img/vistas/personajes/mauricio.webp", modelo3d: "#/taller/mauricio"
  },
  {
    id: "ramiro", nombre: "Don Ramiro", grupo: "lista", aparece: "1.1", color: "#b08d57",
    rol: "¿Ya arreglaste el mundo con tus computadoras?", edad: "40 años · Caseta uno",
    frase: "¿Ya arreglaste el mundo?",
    descripcion: "El guardia de la caseta uno. Radio en la mano, gorra del uniforme y una taza de café que nunca se terminaba. Saludaba a todos y no firmaba nada.",
    arma: "Una radio y buena memoria para las caras",
    imagen: "img/vistas/personajes/guardia_antes.webp", modelo3d: "#/taller/guardia_antes"
  },
  {
    id: "diego", nombre: "Diego", oculto: "El que tocó la puerta", hasta: "1.1", grupo: "lista", aparece: "1.1", color: "#8fa3b8",
    rol: "Perdón, profe, ¿todavía puedo pasar?", edad: "20 años · Salón 503",
    frase: "Ortega alcanzó a decir su nombre.",
    descripcion: "La credencial girando en su cordón, con la foto boca arriba: un muchacho sonriendo con el pelo recién cortado. Fue el primero que vimos.",
    arma: "—",
    imagen: "img/vistas/personajes/comun_antes.webp", modelo3d: "#/taller/comun_antes"
  },
  {
    id: "saul", nombre: "Saúl", grupo: "lista", aparece: "1.2", color: "#6d7f99",
    rol: "Estoy bien. En serio, estoy bien", edad: "20 años · curso de Estadística",
    frase: "La capucha puesta, aunque hacía calor.",
    descripcion: "Flaco, callado y con la sudadera cerrada hasta arriba. Era el único del 407 que no se la quitaba, y a todos se nos hizo normal.",
    arma: "—",
    imagen: "img/vistas/personajes/saul_1.webp", modelo3d: "#/taller/saul"
  },
  {
    id: "brenda", nombre: "Brenda", grupo: "lista", aparece: "1.2", color: "#f2789f",
    rol: "Espérame, estoy escribiendo", edad: "19 años · Mercadotecnia",
    frase: "¿Y cómo vamos a saber que eres tú?",
    descripcion: "Los dos pulgares sobre la pantalla, escribiendo, borrando y volviendo a escribir. Le escribía a alguien. Nunca nos dijo a quién.",
    arma: "Su celular"
  },
  {
    id: "tono", nombre: "Toño", grupo: "lista", aparece: "1.2", color: "#d98e4a",
    rol: "De aquí abajo no me saca nadie", edad: "18 años · Administración",
    frase: "Como si fuera un búnker.",
    descripcion: "Pasó la mañana metido debajo del escritorio del profesor del 407, como si fuera un búnker. No era mala idea. Era la única que había.",
    arma: "Un escritorio encima"
  },
  {
    id: "lalo", nombre: "Lalo", grupo: "lista", aparece: "1.2", color: "#cfa36b",
    rol: "Si Toño se queda, yo me quedo", edad: "18 años · Administración",
    frase: "Metidos debajo del escritorio del profesor.",
    descripcion: "El otro de abajo del escritorio. Siempre a medio metro de Toño, desde la primaria.",
    arma: "Toño"
  },
  {
    id: "paredes", nombre: "La doctora Paredes", grupo: "lista", aparece: "1.3", color: "#dfe6ea",
    rol: "NO TOCAR. Lo digo en serio", edad: "44 años · Laboratorio 203",
    frase: "PAREDES · AV-7 · NO TOCAR",
    descripcion: "La asesora de Sofía. Investigadora del segundo piso, con un antiviral a medio probar y una taza de té que se le enfriaba todos los días.",
    arma: "Una letra de molde que se respeta sola",
    imagen: "img/vistas/personajes/bata_antes.webp", modelo3d: "#/taller/bata_antes"
  },
  {
    id: "ruben", nombre: "Rubén", grupo: "lista", aparece: "1.3", color: "#5fa8a0",
    rol: "Mi casa queda aquí cerquita", edad: "21 años · Contabilidad",
    frase: "Yo quiero ir con mi familia.",
    descripcion: "Todavía traía puesta la camisa de la farmacia donde trabajaba los sábados en la mañana. Fue el primero en levantarse y el primero en salir.",
    arma: "Prisa"
  },
  {
    id: "chica_lentes", nombre: "La chica de lentes", grupo: "lista", aparece: "1.6", color: "#a7c4a0",
    rol: "Nadie los persiguió. Los estaban esperando", edad: "Estudiante",
    frase: "¿Tú eres la de la lista?",
    descripcion: "Se levantó detrás de Rubén. Es una de los cuatro que volvieron, y la que le dio a Elena los nombres que le faltaban.",
    arma: "Lo que vio"
  },
  {
    id: "quince", nombre: "Los quince", grupo: "lista", aparece: "1.6", color: "#a0a8b0",
    rol: "Nosotros no dijimos nada. Solo corrimos", edad: "Biblioteca, cafetería y cuatro del 407",
    frase: "Quince adentro.",
    descripcion: "Salieron agachados y en fila mientras Vale hacía ruido del otro lado. BARK los contó en voz alta, uno por uno, hasta que dejaron de ser un número.",
    arma: "Hacer caso"
  },
  {
    id: "daniela", nombre: "Daniela", grupo: "lista", aparece: "1.6", color: "#4f86e8",
    rol: "Te doy ventaja y aun así te gano", edad: "19 años · Atletismo",
    frase: "Siempre ganaba en los cien metros.",
    descripcion: "Uniforme azul, número de competidora en el pecho y una trenza parecida a la de Vale. Entrenaban juntas en las mañanas.",
    arma: "Cien metros",
    imagen: "img/vistas/personajes/corredor_antes.webp", modelo3d: "#/taller/corredor_antes"
  },
  {
    id: "pablo", nombre: "Pablo", grupo: "lista", aparece: "1.6", color: "#9c8fc4",
    rol: "Nada más acabo esta página y voy", edad: "22 años · Biblioteca",
    frase: "Un libro abrazado contra el pecho.",
    descripcion: "Lentes, y un libro de la biblioteca abrazado contra el pecho. Podía haberlo soltado para correr mejor.",
    arma: "Un libro que tenía que devolver"
  },
  {
    id: "telefono", cuantos: "×5", nombre: "Los del otro lado del teléfono", grupo: "lista", aparece: "1.1", color: "#6fb3d9",
    rol: "Contéstame aunque sea con un punto", edad: "Mamás, papás y uno que no contesta",
    frase: "Mamá, contesta.",
    descripcion: "No salen en ninguna escena. Salen en las pantallas: llamadas perdidas, mensajes a medias y tres puntitos que aparecen y se borran.",
    arma: "Volver a marcar"
  },
  {
    id: "sin_nombre", cuantos: "×7", nombre: "Los que no tenían nombre", grupo: "lista", aparece: "1.2", color: "#b56d6d",
    rol: "Yo también venía nada más por hoy", edad: "Siete renglones de la lista",
    frase: "Alguien tiene que saber quiénes eran.",
    descripcion: "Los que en el libro son una sudadera, unos audífonos o un chaleco naranja. Elena me pidió que les buscara el renglón completo. BARK se tardó tres noches.",
    arma: "—"
  },
  {
    id: "comun", nombre: "Infectado común", grupo: "infectado", aparece: "1.1", color: "#8a3b3b",
    rol: "Ya se le olvidó para qué sirve una perilla", edad: "Infectado · la mayoría",
    frase: "Eran golpes con todo el cuerpo, sin ritmo.",
    descripcion: "Los ojos demasiado abiertos y la boca moviéndose sola, masticando aire. Persigue el ruido, se amontona y se vuelve a levantar.",
    arma: "—",
    imagen: "img/vistas/personajes/comun.webp", modelo3d: "#/taller/comun"
  },
  {
    id: "alfa", nombre: "El Alfa", grupo: "infectado", aparece: "1.2", color: "#c8102e",
    rol: "No corre. Para eso tiene a los demás", edad: "Infectado · sin identificar",
    frase: "Movía los dedos despacio, uno por uno, como si contara.",
    descripcion: "Más bajo y flaco que los demás. No persigue el ruido. Los otros se apartan de él como el agua alrededor de una piedra, y rompe las cámaras que lo miran.",
    arma: "Los demás",
    imagen: "img/personajes/alfa.jpg", modelo3d: "#/taller/alfa"
  },
  {
    id: "guardia", nombre: "Guardia Fracturado", oculto: "Guardia Fracturado", hasta: "1.2", grupo: "infectado", aparece: "1.2", color: "#7a5c3a",
    rol: "Sigue dando su ronda, aunque ya no sepa cuál", edad: "Infectado · el de la radio",
    frase: "Caseta uno, reporte.",
    descripcion: "Huesos rotos que no le impiden seguir subiendo escaleras. Su radio sigue pidiendo reporte.",
    arma: "—",
    imagen: "img/personajes/guardia.jpg", modelo3d: "#/taller/guardia"
  },
  {
    id: "bata", nombre: "Bata Rota", oculto: "Bata Rota", hasta: "1.3", grupo: "infectado", aparece: "1.3", color: "#e8e8e8",
    rol: "No muerde. No le hace falta", edad: "Infectada · la del cuarto frío",
    frase: "No mordía. Desgarraba.",
    descripcion: "Investigadores de los laboratorios del segundo piso, con las batas hechas tiras.",
    arma: "—",
    imagen: "img/personajes/bata.jpg", modelo3d: "#/taller/bata"
  },
  {
    id: "corredor", nombre: "Corredor de Campus", grupo: "infectado", aparece: "1.6", color: "#2a6fdb",
    rol: "Entrenó toda la vida para alcanzarte", edad: "Infectados · los del estadio",
    frase: "Corrían como alguien que entrenó toda la vida para eso.",
    descripcion: "Atletas del estadio, todavía con el número de competidor prendido en el pecho. Rápidos y contagiosos.",
    arma: "—",
    imagen: "img/personajes/corredor.jpg", modelo3d: "#/taller/corredor"
  },
  {
    id: "gancho", nombre: "Cazador de Gancho", grupo: "infectado", aparece: "1.6", color: "#5f6b73",
    rol: "No baja por ti. Te sube", edad: "Infectado · especial",
    frase: "Lengua prensil. Alcance: seis metros.",
    descripcion: "Brazos y piernas demasiado largos. Vive colgado de techos y cornisas, con una lengua que termina en un anzuelo de hueso.",
    arma: "—",
    imagen: "img/personajes/gancho.jpg", modelo3d: "#/taller/gancho"
  },
  {
    id: "crisol", nombre: "El Crisol", grupo: "infectado", aparece: "1.7", color: "#b5c934",
    rol: "Primero huele a vinagre. Luego ya es tarde", edad: "Infectado · especial",
    frase: "Ácido, parecido al del estómago, pero mucho más fuerte.",
    descripcion: "Panza hinchada y translúcida donde burbujea un ácido amarillo verdoso. Escupe desde la sombra.",
    arma: "—",
    imagen: "img/personajes/crisol.jpg", modelo3d: "#/taller/crisol"
  },
  {
    id: "eco", nombre: "El Eco", grupo: "infectado", aparece: "1.8", color: "#d9d9d9",
    rol: "Si grita dos veces igual, no es él", edad: "Infectado · especial",
    frase: "Las grabaciones gritan así.",
    descripcion: "Silueta bajita, garganta inflamada como una bolsa. Copia voces y las repite, exactamente igual, para atraer gente.",
    arma: "—",
    imagen: "img/personajes/eco.jpg", modelo3d: "#/taller/eco"
  },
  {
    id: "caminante", nombre: "Caminante Lacrimógeno", grupo: "infectado", aparece: "1.9", color: "#d4c24a",
    rol: "No te persigue. Espera a que respires", edad: "Infectado · especial",
    frase: "Transforma en segundos.",
    descripcion: "Camina lento entre los demás y suelta una nube amarillenta. Quien la respira tose, escupe espuma y deja de ser quien era.",
    arma: "—",
    imagen: "img/personajes/caminante.jpg", modelo3d: "#/taller/caminante"
  }
];
