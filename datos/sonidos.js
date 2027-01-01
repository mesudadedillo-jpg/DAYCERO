/*
  SONIDOS DEL LECTOR — qué se oye en cada momento del libro. Los archivos están en /sonidos (mp3 chicos).

  Por cada parte:
    fondo:   el ruido del lugar, en bucle. Cambia al llegar al párrafo que contiene el texto.
             ["texto exacto del libro", "archivo sin .mp3" (o "" para dejar silencio), volumen de 0 a 1]
             El primero lleva "" como texto: suena desde que empieza la parte.
    efectos: suenan una vez, cuando ese renglón llega a la altura de los ojos.
             ["texto exacto del libro", "archivo sin .mp3", volumen de 0 a 1]

  El texto tiene que estar dentro de un solo párrafo. Si cambias el libro y un texto ya no existe, ese sonido
  simplemente no suena; con  node herramientas/revisar_sonidos.js  salen los que hay que arreglar.
*/
window.DC_SONIDOS = {
  "prologo": {
    fondo: [["", "amb_servidor", 0.9]],
    efectos: [
      ["Primeros reportes", "analizador", 0.25],
      ["Primer caso sospechoso", "analizador", 0.25],
      ["Sin reportes nuevos en 31 horas", "pitido", 0.25],
      ["Fue el último registro", "corazon", 0.5]
    ]
  },
  "1.1": {
    fondo: [
      ["", "amb_aula", 0.35],
      ["El salón 503 era como todos", "amb_aula", 0.9],
      ["Los salones de ese edificio estaban aislados", "", 0],
      ["Ortega se había quedado de este lado", "amb_horda", 0.3],
      ["El pasillo se había quedado callado", "amb_pasillo", 0.8]
    ],
    efectos: [
      ["Don Ramiro me saludó desde la caseta", "radio", 0.25],
      ["el celular de alguien transmitía", "banda", 0.3],
      ["A las 11:07 el auricular se encendió solo", "bark", 0.8],
      ["Esto no es un atentado", "corazon", 0.5],
      ["entonces escuchamos el primer grito", "grito", 0.7],
      ["algo que se estrellaba contra los casilleros", "casilleros", 0.7],
      ["Alguien golpeó la puerta desde afuera", "puerta", 1],
      ["Luego se le fue encima", "grunido", 0.8],
      ["un pitido agudo y fijo", "pitido", 0.3],
      ["El salón explotó", "panico", 1],
      ["pateé la butaca de enfrente", "silla", 0.8],
      ["Lo empujé para ganar espacio", "puerta_uno", 0.6],
      ["Iván azotó la puerta", "portazo", 1],
      ["Ortega se había quedado de este lado", "puerta", 0.55],
      ["Una grabación repetía", "red_saturada", 0.4],
      ["—Se movió.", "corazon", 0.6],
      ["sonaba una alarma contra incendios", "alarma", 0.45],
      ["cuando escuchamos caer una silla", "silla", 1],
      ["Cerré la puerta del 503", "puerta_uno", 0.7],
      ["vibró contra mi espalda antes", "vibracion", 0.8]
    ]
  },
  "1.2": {
    fondo: [
      ["", "amb_pasillo", 0.9],
      ["Lo que siguió fue rápido y sucio", "amb_horda", 0.5],
      ["Entonces escuché la radio", "amb_pasillo", 0.8],
      ["No fue mejor. Fue peor", "amb_horda", 0.6],
      ["El 407 era igual que el 503", "amb_pasillo", 0.4],
      ["Abajo, la explanada era un hormiguero", "amb_explanada", 1],
      ["Y en medio de todo eso, junto al asta", "amb_explanada", 0.35]
    ],
    efectos: [
      ["El celular de Camila vibró en mi mochila", "vibracion", 1],
      ["La puerta se abrió de golpe hacia afuera", "puerta_uno", 1],
      ["Iván y yo nos echamos con el hombro", "casilleros", 0.8],
      ["La puerta golpeaba contra el casillero", "puerta", 0.7],
      ["los tres levantaron la cabeza al mismo tiempo", "grunido", 0.6],
      ["Uno tumbó a Iván de espaldas", "silla", 0.7],
      ["Entonces escuché la radio", "radio", 0.8],
      ["unos pasos disparejos", "pasos_arrastrados", 1],
      ["un chorro blanco le pegó en la cara", "extintor", 0.8],
      ["Pasamos junto a don Ramiro sin mirarlo", "radio", 0.25],
      ["Elena abría el 405 con su llave", "llaves", 0.7],
      ["Mateo salió embistiendo con el hombro", "casilleros", 1],
      ["Mateo y Elena atrancaron la puerta", "portazo", 0.5],
      ["El Arañoide.", "bark", 0.4],
      ["Los dedos de su mano derecha se movían", "corazon", 0.6],
      ["Perdí la cámara cuatro", "rele", 0.8],
      ["vibró otra vez, en silencio", "vibracion", 0.6],
      ["acaba de subir a ciento cuarenta", "corazon", 0.9]
    ]
  },
  "1.3": {
    fondo: [
      ["", "amb_pasillo", 0.5],
      ["Bajamos por la escalera de emergencia", "amb_pasillo", 1],
      ["El pasillo de los laboratorios no se parecía", "amb_laboratorio", 0.9],
      ["Me acerqué a la ventana", "amb_explanada", 0.8]
    ],
    efectos: [
      ["la radio de don Ramiro seguía pidiendo reporte", "radio", 0.3],
      ["Escuché el dron antes de verlo", "dron", 0.8],
      ["Mateo tuvo que botar el tope", "puerta_uno", 0.7],
      ["Mateo movió el archivero lo justo", "llaves", 0.4],
      ["uno salió del baño justo cuando pasábamos", "casilleros", 0.8],
      ["Sofía pasó su tarjeta por el lector", "rele", 0.8],
      ["Elena la abrió con la tercera llave", "llaves", 0.8],
      ["Después se lanzó contra Mateo", "grunido", 1],
      ["Elena cerró y giró la llave", "puerta_uno", 0.7],
      ["Sofía se quedó frente a la ventanita", "palmas", 0.9],
      ["Prendió la campana de extracción", "rele", 0.5],
      ["No llegaron. Los infectados no los persiguieron", "panico", 0.35]
    ]
  },
  "1.4": {
    fondo: [
      ["", "amb_explanada", 1],
      ["Detrás de mí, Sofía seguía con la cabeza metida", "amb_laboratorio", 0.6],
      ["Por la ventanilla de la puerta medí la distancia", "amb_explanada", 0.7],
      ["Elena abrió la puerta. Salí", "amb_horda", 0.8],
      ["Elena cerró la puerta detrás de nosotros", "amb_horda", 0.3],
      ["Tenía todo bajo control", "amb_pasillo", 0.35]
    ],
    efectos: [
      ["Ocho de ellos la perseguían", "correr", 0.7],
      ["el techo empezó a doblarse hacia el centro", "lamina", 0.9],
      ["Veintiún escalones del segundo a la planta baja", "correr", 0.6],
      ["Encontró la llave", "llaves", 0.7],
      ["soltó la sirena que le había instalado", "sirena", 0.45],
      ["Nunca había corrido tan rápido", "correr", 1],
      ["Otro me agarró la placa del pecho", "grunido", 0.9],
      ["—¡Salta!", "lamina", 0.6],
      ["La atrapé a medias y caímos los dos", "puerta_uno", 0.7],
      ["los golpes empezaron casi de inmediato", "puerta", 0.9],
      ["Las manos me temblaban tanto que la hoja", "corazon", 0.7],
      ["disparó contra el corcho", "ballesta", 1],
      ["Tu ritmo cardiaco subió", "corazon", 0.5],
      ["Sofía pide que subas", "bark", 0.5]
    ]
  },
  "1.5": {
    fondo: [
      ["", "amb_laboratorio", 1],
      ["Al segundo minuto empezó a temblar", "amb_laboratorio", 0.3],
      ["Mateo tomó una bata limpia del perchero", "", 0],
      ["Quedaba el dos.", "amb_laboratorio", 0.8]
    ],
    efectos: [
      ["seguía golpeando la puerta con las palmas abiertas", "palmas", 0.9],
      ["Separé el plasma en la centrífuga", "analizador", 0.4],
      ["la doctora golpeó otra vez", "palmas", 0.4],
      ["Al segundo minuto empezó a temblar", "corazon", 1],
      ["Abrió los ojos y ya no eran sus ojos", "grunido", 0.6],
      ["Se encargó antes de que nadie más reaccionara", "puerta_uno", 0.5],
      ["Tenía una llamada perdida en la pantalla", "vibracion", 0.4],
      ["Esperamos. Un minuto. Dos.", "corazon", 0.7],
      ["puso una gota de sangre en el analizador", "analizador", 0.7],
      ["La fiebre está bajando", "bark", 0.5],
      ["Tardó un minuto y cuarenta segundos", "vibracion", 0.8],
      ["algo grande saltó la reja", "aranoide", 1]
    ]
  },
  "1.6": {
    fondo: [
      ["", "amb_explanada", 0.8],
      ["Nos repartimos lo del bulto", "amb_pasillo", 0.5],
      ["Desde la ventana, Vale parecía otra persona", "amb_explanada", 0.8],
      ["Entonces llegaron los del estadio", "amb_horda", 0.7],
      ["Los cuatro del 407 se quedaron juntos", "amb_pasillo", 0.4],
      ["el Arañoide ya había empezado con el camión", "amb_explanada", 0.7]
    ],
    efectos: [
      ["lo vi caer del otro lado de la reja", "aranoide", 0.9],
      ["Aquí 3.9. Comienzo despeje", "bark", 0.7],
      ["Las guadañas giraban a la altura", "martillazos", 1],
      ["Cuando Elena abrió la puerta lateral", "llaves", 0.6],
      ["Oí el clic de un relé", "rele", 1],
      ["La guadaña bajó igual", "corazon", 1],
      ["Una pausa. Un relé otra vez", "rele", 0.9],
      ["Chiflaba con dos dedos", "chiflido", 0.7],
      ["Entraron por la reja de la avenida", "correr", 1],
      ["Una lengua larga y gris", "lengua", 1],
      ["Vale disparó dos lápices al techo", "ballesta", 0.7],
      ["Arrancaba las puertas de los carros", "arranca_puerta", 0.9],
      ["dos se le colgaban de una pata", "martillazos", 0.6],
      ["Cámara frontal perdida", "rele", 1]
    ]
  },
  "1.7": {
    fondo: [
      ["", "amb_explanada", 0.9],
      ["Llevaba un rato pegado a ella", "amb_laboratorio", 0.8],
      ["Cruzó la explanada sin correr", "amb_explanada", 0.5],
      ["Después, de golpe, silencio", "", 0],
      ["La cortina metálica del taller se quedó medio abierta", "amb_silencio", 0.9]
    ],
    efectos: [
      ["Ya no se le amontonaban encima", "martillazos", 0.8],
      ["Un dedo, un movimiento", "corazon", 0.6],
      ["El Arañoide arrastraba la pata trasera", "aranoide", 0.7],
      ["Se apretó las vendas de las manos", "palmas", 0.5],
      ["Archivo guardado", "bark", 0.6],
      ["Elena cerró con llave detrás de él", "llaves", 0.8],
      ["algo le escupía desde la sombra", "acido", 0.9],
      ["Desde la ventana escuchamos el ruido", "pelea_taller", 1],
      ["el pitido que me acompañaba desde la mañana", "pitido", 0.5],
      ["el Arañoide se sacudió el último de encima", "arranca_puerta", 0.5],
      ["Mateo no regresó.", "corazon", 0.5]
    ]
  },
  "1.8": {
    fondo: [
      ["", "amb_laboratorio", 0.9],
      ["Bajé detrás de ella. Veintiún escalones", "amb_pasillo", 0.9],
      ["Afuera, la explanada estaba llena de ellos", "amb_explanada", 0.8],
      ["Después dejó de gritarlo", "", 0],
      ["Subimos al laboratorio sin hablar", "amb_laboratorio", 0.5]
    ],
    efectos: [
      ["El laboratorio se llenó de ruidos", "palmas", 0.7],
      ["Cada vez que arrancaba una puerta de carro", "arranca_puerta", 0.6],
      ["Audio detectado en talleres", "bark", 0.6],
      ["Como una grabación", "pitido", 0.3],
      ["Vibró en la mochila, largo", "vibracion", 1],
      ["Salí al pasillo verde", "correr", 1],
      ["Vale la alcanzó en el descanso", "puerta_uno", 0.5],
      ["pisando los vidrios rotos", "vidrios", 0.8],
      ["Seis segundos. Los conté", "corazon", 1],
      ["Lo apagué. Fue lo único que pude hacer", "rele", 0.4]
    ]
  },
  "1.9": {
    fondo: [
      ["", "amb_horda", 0.9],
      ["Iván se ofreció a subir por los del 407", "amb_horda", 0.5],
      ["Abajo, la puerta de emergencia empezó a doblarse", "amb_horda", 1],
      ["Ya estábamos todos arriba cuando escuché gritos", "amb_explanada", 1],
      ["El camión arrancó, y no fue una salida", "amb_camion", 1],
      ["Por un rato nadie habló", "amb_camion", 0.6],
      ["Cerré los ojos. Fue lo primero bueno", "amb_camion", 0.35]
    ],
    efectos: [
      ["Rodearon el edificio y empezaron a golpear", "puerta", 0.8],
      ["Elena le quitó la llave al cuarto frío", "llaves", 0.6],
      ["Abajo, la puerta de emergencia empezó a doblarse", "lamina", 0.8],
      ["la puerta se vino abajo", "puerta_cae", 1],
      ["Bajó por el cubo de la escalera", "dron", 0.9],
      ["Vale disparaba por encima de mi hombro", "ballesta", 0.9],
      ["Elena gastó la última carga del extintor", "extintor", 0.7],
      ["Camión listo", "bark", 0.5],
      ["El Arañoide entró a la explanada arrastrando", "aranoide", 1],
      ["abrió los salones uno por uno", "correr", 0.9],
      ["pescó a Toño del pecho", "lengua", 1],
      ["Empezaron a toser", "tos", 0.8],
      ["con un manojo de llaves colgando", "llaves", 0.4],
      ["El camión arrancó, y no fue una salida", "camion_sale", 1],
      ["Manos golpeando la lámina", "puerta", 0.6],
      ["saqué el celular de Camila y lo prendí", "vibracion", 0.4],
      ["Tu familia llegó a la base militar", "bark", 0.7],
      ["Me reí. No sé por qué", "corazon", 0.35]
    ]
  }
};
