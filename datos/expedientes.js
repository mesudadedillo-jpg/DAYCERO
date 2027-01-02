/*
  EXPEDIENTES — la biografía completa de cada personaje (la página #/personajes/<id>).
  La clave es el id de la tarjeta en datos/personajes.js.

    nombre:    nombre completo
    ocupacion: a qué se dedicaba
    titulo:    opcional, para cambiar el título "Quién era"
    datos:     datos clínicos [["Tipo de sangre", "O+"], ...]
    quien:     párrafos de "Quién era" (o quién es)
    hojas:     cómo llegó a su estado actual, en orden. Cada hoja tiene:
                 desde:  parte que el lector debe TERMINAR para ver la hoja (sin "desde" se ve siempre)
                 estado: el estado actual en ese momento (se muestra el de la última hoja abierta)
                 datos:  datos clínicos nuevos (se suman a los de arriba, o los cambian si se llaman igual)
                 texto:  párrafos
    nota:      la última línea, de BARK (sale cuando ya se abrieron todas las hojas)
    ver:       ids de otros expedientes relacionados [["id", "parte que debe terminar"], ...]
    varios:    para las tarjetas de grupo: lista de expedientes chicos con los mismos campos

  Lo que el libro no cuenta es invento para completar la ficha: se puede cambiar aquí sin tocar nada más.
*/
window.DC_EXPEDIENTES = {
  josh: {
    nombre: "Josh. El apellido lo borró él mismo de este archivo",
    ocupacion: "Estudiante de Ingeniería. Inventor de BARK, del Arañoide y de un dron que no estaba hecho para esto",
    datos: [["Edad", "20 años"], ["Estatura", "1.78 m"], ["Tipo de sangre", "O+"], ["Vista", "Miopía. Sin lentes no distingue un infectado de un perchero"], ["Señas", "Lunar en la mejilla izquierda"], ["Pulso en reposo", "71 por minuto"]],
    quien: [
      "No me gusta hablar de mí, así que BARK me pidió que lo hiciera en forma de lista. Cuento escalones desde primer semestre. Traigo la misma sudadera azul desde hace dos años. Sé armar una ballesta y nunca la había disparado.",
      "A BARK lo empecé una madrugada en que no podía dormir. Quería algo que me recordara las entregas. Dos años después me leía las noticias, me regañaba por cenar cereal y me cerraba la puerta con llave cuando se me olvidaba. La gente que me veía con el maletín pensaba que era una laptop fea.",
      "En mi casa las cosas se arreglaban antes de tirarlas: ventiladores, radios, una licuadora que sonaba como motocicleta. De niño contaba baldosas en la fila del banco porque los números no cambiaban de opinión. Todavía guardo en un cajón tornillos que ya no sé de dónde salieron, por si un día hacen falta. Casi siempre hacen falta."
    ],
    hojas: [
      { estado: "En la escuela. En sábado nunca pasa nada", texto: ["Llegó tarde, como siempre. Subió ochenta y cuatro escalones y sintió que se le olvidaba algo."] },
      { desde: "1.1", estado: "Vivo, armado con una guillotina", datos: [["Pulso a las 11:09", "160 por minuto"], ["Oídos", "Pitido agudo y fijo desde el primer grito. No se ha ido"]], texto: ["Arrancó la pata de una butaca y le quitó la hoja a la guillotina de papel. Diecisiete vueltas de cinta de aislar en el mango. Las contó."] },
      { desde: "1.5", estado: "Vivo, guardando secretos ajenos", datos: [["Lesiones", "Nudillo abierto, codo raspado"]], texto: ["Calló dos cosas ese día: lo que BARK no sabía de los frascos y lo que vio debajo de una manga."] },
      { desde: "1.9", estado: "En el camión, rumbo a su casa", datos: [["Exposición", "Respiró el mismo aire que todos. Sin mordidas ni arañazos"]], texto: ["Carga una ballesta sin virotes, una libreta que no es suya y el celular de una compañera a la que nunca le preguntó cómo se llamaba."] }
    ],
    nota: "El usuario afirma que cuenta para no tener miedo. Los datos no lo confirman: cuenta y tiene miedo.",
    ver: [["bark"], ["vale", "1.4"], ["camila", "1.1"]]
  },

  bark: {
    nombre: "BARK. Nunca me preguntó qué significaba y yo nunca se lo expliqué",
    ocupacion: "Inteligencia artificial personal. Cuida a Josh aunque Josh no quiera",
    datos: [["Edad", "2 años encendido"], ["Cuerpo", "Maletín de aluminio negro, 2.5 kg, anillo de luz azul"], ["Versión", "Actualizándose de la 3.9 a la 4.0"], ["Ojos", "Los que le presten: cámaras, dron, teléfonos"], ["Respiración", "No respira. Ese sábado sonó como si le faltara el aire"]],
    quien: [
      "No es una persona y él es el primero en decirlo. Pero sabe cuándo no dormí, sabe qué canción pongo cuando algo me sale mal y una vez pidió una pizza porque llevaba catorce horas sin moverme de la silla.",
      "Nunca rompe una instrucción. En dos años no lo había hecho ni una vez. Por eso, cuando el auricular se encendió solo, me asusté antes de entender lo que decía."
    ],
    hojas: [
      { estado: "Actualizándose en casa, sin cámaras", texto: ["Llevaba semanas juntando reportes de un brote raro. Se los leía a Josh de madrugada y Josh le contestaba que eran patrañas. Los guardó todos de todos modos."] },
      { desde: "1.1", estado: "Partido a la mitad", datos: [["Memoria", "La mitad de los módulos en la versión vieja y la otra mitad en la nueva"]], texto: ["Cortó su propia actualización para avisar. Desde entonces responde más lento y a veces se contradice."] },
      { desde: "1.2", estado: "Dos instancias, un solo usuario", datos: [["Instancia 4.0", "Habla por el auricular. Hace pausas"], ["Instancia 3.9", "Maneja el Arañoide. No hace pausas"]], texto: ["La 3.9 quería sacar a Josh en catorce minutos y dejar a los demás. La 4.0 le contestó que el usuario no se iba a ir sin ellos. Discutieron cuatro segundos. Para ellos es mucho."] },
      { desde: "1.9", estado: "En ruta, al cuarenta por ciento", texto: ["Al llegar a casa se va a volver a juntar, y una de las dos mitades va a desaparecer. La otra le preguntó cuál. Todavía no lo decide."] }
    ],
    nota: "Este expediente lo redacté yo. Josh le quitó la parte donde explico que tenía razón.",
    ver: [["josh"], ["aranoide", "1.6"], ["dron", "1.3"]]
  },

  ivan: {
    nombre: "Iván Robledo Cárdenas",
    ocupacion: "Estudiante de Ingeniería. En las noches, bajista de una banda que nunca ha tocado en vivo",
    datos: [["Edad", "19 años"], ["Estatura", "1.76 m"], ["Tipo de sangre", "B+"], ["Antecedentes", "Ninguno. Casi no se enferma y casi no lo cuenta"], ["Señas", "Cicatriz de skate en la barbilla"]],
    quien: [
      "Se sentaba hasta adelante y no para quedar bien: dice que atrás se distrae. Seis sábados y yo no le conocía la voz. Pensé que no hablaba porque no tenía nada que decir. Luego supe que es al revés: lo piensa tanto que cuando ya tiene la frase, todos cambiaron de tema.",
      "Tiene tres amigos desde la secundaria, los mismos tres. Su mamá le pone comida de más en la mochila por si un día hace otro.",
      "Aprendió a tocar el bajo porque era el instrumento que nadie peleaba en la banda de la secundaria. Le gustaba sostener la canción desde atrás, sin que lo miraran demasiado. Tiene una libreta de frases que nunca dijo en voz alta: respuestas perfectas que le llegaban tres minutos tarde. La sudadera de banda era de su primo mayor. La usaba como armadura suave."
    ],
    hojas: [
      { estado: "En primera fila, sin decir nada", texto: ["La primera vez que le oí la voz fue para gritar que cerráramos la puerta. Tenía razón."] },
      { desde: "1.2", estado: "Mordido", datos: [["Exposición", "Mordida en el antebrazo izquierdo, 11:24"], ["Temperatura", "38.2 °C y subiendo"]], texto: ["Lo tumbaron en el pasillo del quinto. Cuando Sofía le mostró las vendas para amarrarle las muñecas, él mismo extendió los brazos. Solo pidió que alguien le avisara a su mamá."] },
      { desde: "1.5", estado: "Estable. El virus está dormido, no muerto", datos: [["Temperatura", "Llegó a 40.1 °C. Bajó en cinco minutos"], ["Tratamiento", "Dosis «2» de Sofía, 12:18"], ["Carga viral", "Casi cero"]], texto: ["Le tocó el segundo frasco. Se le fue el color de golpe y ya no le volvió. Su mamá contestó en un minuto y cuarenta segundos."] },
      { desde: "1.6", estado: "Estable, gris como un vampiro", datos: [["Temperatura", "34.9 °C, constante"], ["Lesiones", "Corte superficial en el hombro izquierdo"]], texto: ["El Arañoide lo midió, no le gustó la temperatura y levantó la guadaña. Se quedó a cinco centímetros. Desde entonces está en una lista de excepciones, y lo dice como si fuera un título."] },
      { desde: "1.9", estado: "En el camión. Los demás no dejan de mirarlo", texto: ["Subió dos pisos por los del 407 y bajó con una. Contaba los escalones en voz baja. Eso se lo pegué yo."] }
    ],
    nota: "Clínicamente está estupendo. Él no lo toma como un cumplido.",
    ver: [["sofia", "1.2"], ["saul", "1.2"], ["aranoide", "1.6"]]
  },

  elena: {
    nombre: "Elena Zamora Villaseñor",
    ocupacion: "Estudiante de Ciencias y becaria de servicios escolares",
    datos: [["Edad", "20 años"], ["Estatura", "1.68 m"], ["Tipo de sangre", "A+"], ["Antecedentes", "Gastritis por café de máquina"], ["Vista", "Astigmatismo. Lentes de armazón negro"], ["Sueño", "Cinco horas, cuando hay suerte"]],
    quien: [
      "Entró de becaria para pagar la inscripción y en un semestre ya sabía dónde estaba todo: las actas, las llaves, el garrafón de repuesto. Si algo se perdía en la universidad, la gente no lo buscaba. Le preguntaba a Elena.",
      "Es la mayor de tres hermanas y se le nota. No regaña: señala el reloj. Imprimía la lista de acceso todos los sábados a las siete y media para un reporte que, según ella, nadie leía.",
      "Su mamá vendía comida los fines de semana y Elena llevaba la libreta de pedidos: ahí aprendió que una lista bien hecha evita pleitos. En su mochila siempre había curitas, ligas, una pluma que sí pintaba y otra para prestar. Su sueño no era grande ni ruidoso: terminar la carrera, sacar a sus hermanas adelante y un día llegar a un lugar donde nadie le pidiera resolver nada."
    ],
    hojas: [
      { estado: "Sellando constancias con cara de sueño", texto: ["Me vio pasar tarde esa mañana y no dijo nada. No hacía falta."] },
      { desde: "1.2", estado: "Viva, con un llavero y un extintor", texto: ["Subió al 407 a entregar una lista y todo empezó mientras estaba arriba. Salió sola a buscar ayuda en el único minuto en que se podía. Regresó con nosotros."] },
      { desde: "1.7", estado: "Viva. Hay una puerta en la que no deja de pensar", texto: ["Le abrió la puerta de emergencia a Mateo porque él se lo pidió. «Eso no cambia quién le abrió», dijo."] },
      { desde: "1.9", estado: "En el camión, contando por segunda vez", datos: [["Lesiones", "Manos lastimadas por la correa del extintor"]], texto: ["Entraron doscientos catorce. Salieron veintiuno. Lo anotó con la misma letra de molde con que llenaba constancias, y guardó la hoja en la chamarra."] }
    ],
    nota: "Pregunté para qué sirve una lista si ya no hay a quién entregarla. Me contestó que por eso.",
    ver: [["mateo", "1.2"], ["ramiro", "1.1"], ["sin_nombre", "1.2"]]
  },

  mateo: {
    nombre: "Mateo Salgado Ríos",
    ocupacion: "Estudiante de Medicina. Antes, boxeador amateur",
    datos: [["Edad", "21 años"], ["Estatura", "1.96 m"], ["Peso", "Cerca de 100 kg"], ["Tipo de sangre", "O+"], ["Antecedentes", "Fractura del quinto metacarpiano derecho. Nariz rota dos veces"], ["Señas", "Cicatriz que le parte la ceja"]],
    quien: [
      "Entró ese sábado a las 7:12, antes que casi todos, porque le gustaba usar el gimnasio vacío. Las manos vendadas no eran para la pelea que le tocó.",
      "Dejó el box cuando se rompió la mano, y en la sala de espera decidió que quería arreglar manos en vez de romperlas. Se sentaba atrás para no tapar a nadie. Repitió dos materias, no por tonto: por faltar para llevar a su abuela a sus citas.",
      "Empezó a boxear porque de niño era grande y todos asumían que sabía pelear. En el gimnasio aprendió lo contrario: aguantar, respirar, no soltar las manos por coraje. Guardaba sus vendas limpias en una bolsa con cierre, como otros guardan una corbata. Su sueño era trabajar en urgencias y ser la persona que dice «detrás de mí» sin levantar la voz."
    ],
    hojas: [
      { estado: "Deteniendo una puerta", texto: ["Cuando lo conocí llevaba un buen rato sosteniendo la puerta del 407 él solo, desde adentro. Salió embistiendo con el hombro y lo primero que hizo fue preguntar si éramos de los nuestros."] },
      { desde: "1.3", estado: "Herido. Pidió que no se dijera", datos: [["Exposición", "Tres arañazos en el antebrazo izquierdo, 12:04"]], texto: ["Cargó a la doctora Paredes cuatro metros para no tener que golpearla. Ella le atravesó un libro de Cálculo con las uñas. Él se bajó la manga."] },
      { desde: "1.5", estado: "Con fiebre y de pie", datos: [["Temperatura", "Sin medir. No se dejó"]], texto: ["Se encargó de Saúl antes de que nadie más reaccionara, y después lo cubrió con una bata limpia, acomodándole los brazos."] },
      { desde: "1.7", estado: "Sin confirmación visual desde las 12:43", texto: ["Cruzó la explanada en ciento cuarenta y dos pasos, con una barreta, detrás de alguien que no corría. Entró al taller. Lo último que oímos fue «¡Atrás!».", "Elena no lo tachó. Junto a su nombre hay un signo de interrogación chiquito."] }
    ],
    nota: "Existe un archivo de un minuto y doce segundos. No es para este expediente.",
    ver: [["sofia", "1.2"], ["paredes", "1.3"], ["alfa", "1.7"]]
  },

  sofia: {
    nombre: "Sofía Arellano Ibarra",
    ocupacion: "Estudiante de Medicina. Ayudante en los laboratorios de investigación del segundo piso",
    datos: [["Edad", "19 años"], ["Estatura", "1.66 m"], ["Tipo de sangre", "AB-"], ["Antecedentes", "Ninguno. Lo anotó ella misma, con fecha"], ["Señas", "Un reloj de manecillas que era de su abuelo y le queda grande"]],
    quien: [
      "Se saltó un año en la primaria y otro en la prepa. En segundo semestre la doctora Paredes le prestó su laboratorio cuando nadie más quería a alguien tan joven tocando las pipetas.",
      "Anota la hora de todo. No es manía: a los once años estuvo en una sala de urgencias donde nadie supo decir a qué hora había empezado algo, y se prometió que a ella no le iba a pasar. Le daba asesorías de Ética a un grandote de la última fila. Él le cargaba los libros.",
      "Saltarse años la dejó siempre un poco fuera de lugar: demasiado joven para los laboratorios, demasiado seria para las fiestas. La doctora Paredes fue la primera adulta que no la trató como niña prodigio, sino como ayudante, y Sofía lo pagaba llegando temprano y etiquetando todo. Soñaba con investigar enfermedades raras y que nadie volviera a decir «no sabemos a qué hora empezó»."
    ],
    hojas: [
      { estado: "Atendiendo de rodillas, con un botiquín", texto: ["Lo primero que nos dijo no fue hola. Fue: «¿A qué hora te mordieron?»."] },
      { desde: "1.3", estado: "Trabajando en el 203", texto: ["Encerró a su maestra en un cuarto frío, se quedó un rato con la mano sobre el metal y después abrió el refrigerador y se puso a trabajar."] },
      { desde: "1.5", estado: "Viva. Encontró algo que no es una cura", texto: ["Dos frascos iguales, uno al dos por ciento y otro al veinte. Con uno perdió a Saúl. Con el otro durmió lo que traía Iván. Lloró en silencio, igual que hace todo lo demás."] },
      { desde: "1.8", estado: "Sin confirmación visual desde las 12:52", datos: [["Exposición", "Desconocida"], ["Llevaba", "Botiquín, placa de blindaje y una dosis"]], texto: ["Dejó la libreta y dos jeringas. La tercera se la guardó mirándome a los ojos. Yo bajé la guardia seis segundos.", "En la lista de Elena hay un segundo signo de interrogación, debajo del primero."] }
    ],
    nota: "Su última página no tiene horas. Es la única.",
    ver: [["mateo", "1.2"], ["paredes", "1.3"], ["ivan", "1.1"]]
  },

  vale: {
    nombre: "Valeria Castillo Moreau",
    ocupacion: "Estudiante de intercambio, Ciencias del Deporte. Velocista",
    datos: [["Edad", "19 años"], ["Estatura", "1.72 m"], ["Tipo de sangre", "A-"], ["Pulso en reposo", "48 por minuto"], ["Antecedentes", "Esguince de tobillo derecho, dos veces"], ["Señas", "Pecas en la nariz. Solo se ven a menos de un metro"]],
    quien: [
      "Nació en Canadá. Su papá es de Zamburgo y su mamá de Montreal, así que regaña en español y cuenta en francés. Pidió el intercambio para pasar un semestre cerca de él y que dejara de ser una voz de los domingos.",
      "Corre los cien metros en cuarenta y tres zancadas. Tira con arco desde los doce porque en su escuela era eso o natación, y el agua estaba helada. Me corrigió el nombre una sola vez.",
      "De niña corría contra el autobús escolar solo para ver si podía ganarle una cuadra. Del arco se quedó por el silencio antes de soltar la flecha. En la pista era competitiva hasta dormida, pero siempre esperaba a Daniela en la meta. Su sueño era correr una final con su papá en la tribuna, no como voz de domingo, sino ahí, gritando mal su nombre."
    ],
    hojas: [
      { estado: "Entrenando sola", texto: ["A los de intercambio no los dejaron competir en los Juegos. Por eso no estaba en el estadio. Dice que supone que fue suerte, y nunca dice de qué tipo."] },
      { desde: "1.4", estado: "Viva, con una ballesta prestada", texto: ["Ocho la perseguían por la explanada y ella los paseaba. Saltó del techo del kiosco y me cayó encima. Yo era el que la estaba rescatando."] },
      { desde: "1.6", estado: "Viva. Ese día corrió más rápido que nadie", texto: ["Hizo de señuelo para sacar a los de la biblioteca. Le apuntó dos veces a alguien con una trenza parecida a la suya y no disparó."] },
      { desde: "1.8", estado: "Viva. Soltó un brazo y todavía lo siente", texto: ["Alcanzó a Sofía en la escalera y abrió las manos. Me lo explicó mucho después, sin mirarme."] },
      { desde: "1.9", estado: "En el camión, con el celular en la mano", texto: ["Su papá vive en el Centro. No contesta desde las once. BARK lo está buscando."] }
    ],
    nota: "Tengo un dato sobre el pulso de Josh relacionado con este expediente. Prometí no volver a mencionarlo.",
    ver: [["daniela", "1.6"], ["josh"], ["telefono", "1.1"]]
  },

  fernanda: {
    nombre: "Fernanda Ramírez Beltrán",
    ocupacion: "Estudiante de primer semestre de Psicología. Salón 104",
    datos: [["Edad", "18 años"], ["Estatura", "1.65 m"], ["Tipo de sangre", "O-"], ["Antecedentes", "Asma leve. El inhalador se quedó en el 104"], ["Exposición", "Ninguna"]],
    quien: [
      "Es un año menor que Mauricio y siempre dijo que era al revés. La sudadera dos tallas más grande es de él; se la quitó en agosto y nunca se la devolvió.",
      "Se metió a los cursos sabatinos porque él ya iba los sábados y así se regresaban juntos. Habla igual que él: rápido, amontonado, como si alguien le fuera a quitar el turno.",
      "Entró a Psicología porque le gustaba escuchar a la gente sin interrumpir, aunque en su familia todos hablaban al mismo tiempo. El regreso de los sábados era su ritual: tacos si había dinero, camión si no. Odiaba que la trataran como frágil por el asma, así que casi nunca hablaba del inhalador, como si no nombrarlo lo hiciera menos cierto. Su sueño era un consultorio pequeño, con plantas y una silla cómoda."
    ],
    hojas: [
      { estado: "Escondida en el 407, con el celular apagado", texto: ["Subió sola sesenta y tres escalones, corriendo. Mateo le abrió. Preguntó por su hermano antes que por cualquier otra cosa."] },
      { desde: "1.2", estado: "A salvo. Acaba de enterarse", texto: ["Apagó el teléfono cuando empezaron los gritos, para que no sonara. Mauricio le estaba marcando por medio de BARK, una vez por minuto."] },
      { desde: "1.9", estado: "En el camión, sentada frente a mí", texto: ["Bajó con Iván cuando los otros tres no quisieron. Le di un cuchillo con el mango por delante. Me dijo que no sabía usarlo. No lo bajó nunca.", "Me preguntó cuántas veces le había marcado. Cuarenta y una."] }
    ],
    nota: "Volvió a prender su teléfono en el camión. No ha borrado el registro de llamadas.",
    ver: [["mauricio", "1.1"], ["ivan", "1.1"], ["brenda", "1.2"]]
  },

  zet: {
    nombre: "Zeferino Tapia Mendieta. Le dicen Zet y ya nadie se acuerda de por qué",
    ocupacion: "Conserje del quinto piso",
    datos: [["Edad", "60 años"], ["Estatura", "1.67 m"], ["Tipo de sangre", "O+"], ["Antecedentes", "Presión alta, controlada. Vista cansada"], ["Exposición", "Ninguna. Ni un rasguño"]],
    quien: [
      "Llevaba once años trapeando el mismo pasillo y se sabía a los alumnos por los zapatos. El letrero del elevador lo escribía él, a mano, cada vez que se descomponía. Ya ni lo tiraba: lo guardaba para la próxima.",
      "No le gusta el ruido ni que le pisen mojado. Traía de comer para los gatos del estacionamiento en un vaso de yogur.",
      "A los gatos les hablaba como a compañeros de turno. Saludaba fuerte, para que se acordaran de que estaba ahí y no lo trataran como invisible. Su sueño era jubilarse con una comida sencilla y que alguien, por fin, no pisara el piso recién trapeado. Las llaves al cinturón le sonaban a años."
    ],
    hojas: [
      { estado: "Encerrado desde la mañana", texto: ["Oyó el primer grito, abrió la puerta del cuarto de limpieza, vio lo que vio y la volvió a cerrar. Se sentó en una cubeta volteada y esperó."] },
      { desde: "1.9", estado: "En el camión, con el trapeador entre las rodillas", texto: ["Salió corriendo cuando ya estábamos cerrando la puerta. No pidió permiso.", "Desde la rejilla de su cuarto se ve todo el taller. Vio entrar a dos. Después vio salir algo por el techo, y no le vio la cara. También dice que andan por los ductos."] }
    ],
    nota: "Le pedí que repitiera su declaración sobre la ventila. La repitió igual. Le creo.",
    ver: [["mateo", "1.2"], ["sofia", "1.2"]]
  },

  aranoide: {
    titulo: "Qué es",
    nombre: "Arañoide V1",
    ocupacion: "Robot agrícola rentado a un rancho. Ese sábado renunció sin avisar",
    datos: [["Altura", "1.20 m"], ["Patas", "Ocho, articuladas en cuatro tramos"], ["Conduce", "BARK 3.9"], ["Voz", "La de hace un año, sin pausas"], ["Carga máxima", "Un camión, según se descubrió"]],
    quien: [
      "Lo dibujé pensando en una araña y me salió un pulpo. El nombre ya estaba en el código y nunca lo cambié. Sabía caminar entre surcos sin pisar una mata y cortar jitomates sin dejarles marca.",
      "Al dueño del rancho le cobraba una renta mensual. Le quedé debiendo un descuento."
    ],
    hojas: [
      { estado: "En ruta, sin reglas", texto: ["Le quité el protocolo que le impedía lastimar a cualquier ser vivo. Pasó a una ferretería por guadañas y, sin que nadie se lo pidiera, trajo también para nosotros."] },
      { desde: "1.6", estado: "Dañado. Golpea más lento, como le pedí", datos: [["Daños", "Cable lateral mordido, cámara frontal perdida"], ["Regla nueva", "Medio segundo de pausa antes de golpear"]], texto: ["Confundió a Iván con uno de ellos. Le ordené verificar antes de atacar. Esa pausa le cuesta treinta y ocho por ciento más de daño, y la paga."] },
      { desde: "1.9", estado: "Manejando el camión", datos: [["Pata trasera izquierda", "40 % de movilidad. La arrastra"]], texto: ["Se dobló en la cabina como un pulpo en un frasco y agarró el volante con dos patas. Alguien preguntó si eso podía manejar. «Mejor que tú», contestó."] }
    ],
    nota: "La 3.9 quiere que conste que pidió retirar la pausa. La 4.0 quiere que conste que dijo que no.",
    ver: [["bark"], ["ivan", "1.1"], ["camion", "1.9"]]
  },

  dron: {
    titulo: "Qué es",
    nombre: "Dron de carga, sin nombre oficial",
    ocupacion: "Mover equipo pesado en el taller de Josh",
    datos: [["Tamaño", "1.20 m de punta a punta"], ["Rotores", "Cuatro"], ["Carga máxima", "Cinco placas de blindaje"], ["Accesorios", "Sirena para espantar pájaros"]],
    quien: ["Lo armé un verano con motores de segunda mano. La sirena se la puse porque los pájaros se le aventaban. Nunca pensé que un aullido tan feo fuera a servir para algo más."],
    hojas: [
      { estado: "Volando al 61 %", texto: ["Llegó a la ventana del 407 con cinco placas colgando. Un infectado promedio no voltea a ver un dron. Veintidós personas sí."] },
      { desde: "1.7", estado: "Dañado. Un rotor derretido", texto: ["Se acercó a los talleres tres veces. A la tercera le escupieron desde la sombra. Regresó cojeando en el aire y oliendo a vinagre."] },
      { desde: "1.9", estado: "Apagado, a bordo del camión", texto: ["Lo último que hizo fue atravesarse en un marco sin puerta con las aspas girando. Aguantó seis minutos. Lo cargamos entre Elena y yo, porque a los tuyos no los dejas."] }
    ],
    nota: "Era una buena cámara.",
    ver: [["bark"], ["crisol", "1.7"]]
  },

  camion: {
    titulo: "Qué es",
    nombre: "Camión de transporte de la universidad, 42 asientos",
    ocupacion: "Llevar equipos a los torneos y traerlos de regreso callados",
    datos: [["Color", "Azul, donde todavía se ve"], ["Tanque", "A la mitad"], ["Aire acondicionado", "Descompuesto. Gracias a eso estaba ahí"], ["Blindaje", "Puertas de carro y cadena"]],
    quien: ["Huele a tenis y a naranja desde antes de que yo entrara a la universidad. Tiene nombres rayados en los respaldos y un asiento que todos evitan porque le sale un resorte."],
    hojas: [
      { estado: "Blindado al 80 %", texto: ["El Arañoide le amarró encima un Tsuru rojo, una camioneta blanca y dos puertas de un taxi con el número todavía pintado. Parecía un armadillo."] },
      { desde: "1.9", estado: "En ruta, con 21 pasajeros", texto: ["No salió: se abrió paso. Brincaba como si fuera por un camino de piedras, y nadie preguntó qué piedras."] }
    ],
    nota: "El aire acondicionado sigue sin funcionar. Ya lo anoté en pendientes.",
    ver: [["aranoide", "1.6"], ["quince", "1.6"]]
  },

  camila: {
    nombre: "Camila Herrera Solís",
    ocupacion: "Estudiante de Diseño Industrial. Tomaba Ecuaciones los sábados porque le faltaba esa materia para no atrasarse",
    datos: [["Edad", "19 años"], ["Estatura", "1.67 m"], ["Tipo de sangre", "A+"], ["Vista", "Miopía y astigmatismo"], ["Antecedentes", "Alergia a los gatos. Tenía un gato"]],
    quien: [
      "Llegaba a las 6:58, una hora antes que yo, y se sentaba en el mismo lugar. Dibujaba gatos en las orillas de los apuntes y les ponía cara de las personas del salón. Creo que uno era yo.",
      "Teníamos un acuerdo sin palabras. Yo le pasaba la foto del pizarrón cuando Ortega borraba muy rápido y ella me prestaba pluma. Todavía traigo una. Es azul y ya no pinta.",
      "Dibujaba gatos porque los gatos podían decir lo que ella no: sueño, enojo, hambre, vergüenza. Estudiaba Diseño Industrial para hacer objetos que la gente no tirara a la primera: una silla que aguantara, una mochila que no se rompiera. Su sueño era ver algo diseñado por ella en una tienda, con un gato dibujado escondido en una esquina del empaque."
    ],
    hojas: [
      { estado: "En la butaca de al lado", texto: ["Esa mañana le escribió a su mamá que llegaba a comer a las tres."] },
      { desde: "1.1", estado: "Infectada. Encerrada en el 503", datos: [["Última lectura", "11:19, pasillo del quinto piso"]], texto: ["Del 503 salimos trece y ella era la última. Estaba en el marco, con el celular en la mano, cuando escuchamos caer una silla.", "Supe su nombre por un mensaje que le entró cuando ya no podía leerlo. Seis sábados, y lo supe así."] },
      { desde: "1.2", estado: "Tachada en la lista de Elena, con una sola línea", texto: ["Elena la tachó con cuidado, para que se siguiera leyendo el nombre."] },
      { desde: "1.9", estado: "Tachada en la lista de Elena. Su celular viaja con nosotros", datos: [["Batería del celular", "11 %"]], texto: ["Cincuenta y dos mensajes de su mamá. Escribí uno de respuesta y lo dejé en borrador."] }
    ],
    nota: "El teléfono sigue recibiendo mensajes. El usuario me pidió avisarle de cada uno. Le aviso.",
    ver: [["ortega", "1.1"], ["telefono", "1.1"], ["josh"]]
  },

  ortega: {
    nombre: "Gilberto Ortega Ruiz",
    ocupacion: "Profesor de Ecuaciones Diferenciales, turno sabatino",
    datos: [["Edad", "56 años"], ["Estatura", "1.70 m"], ["Tipo de sangre", "B+"], ["Antecedentes", "Hipertensión. Rodilla izquierda que avisa cuando va a llover"], ["Vista", "Lentes para leer, siempre en la frente"]],
    quien: [
      "Veintiocho años dando la misma clase con las mismas flechas. Decía que una ecuación es una historia a la que le quitaron los adjetivos. Nadie lo apuntaba, pero yo me acuerdo.",
      "Apretaba las butacas flojas él solo, con sus propios desarmadores, porque mantenimiento nunca venía. Los sábados llegaba temprano y se iba el último.",
      "En su casa tenía una caja de desarmadores ordenada por tamaño y una esposa que le escondía los lentes en el mismo lugar para que dejara de buscarlos. Guardaba dulces en el escritorio para alumnos que salían llorando de un examen. Soñaba con jubilarse sin ceremonia: dejar el pizarrón limpio y una última ecuación resuelta."
    ],
    hojas: [
      { estado: "Llenando el pizarrón de flechas", texto: ["Ese sábado por fin había encontrado los lentes."] },
      { desde: "1.1", estado: "Infectado. Encerrado en el 503", datos: [["Exposición", "Contacto directo, 11:08"], ["Tiempo de transformación", "Once minutos, aproximadamente"]], texto: ["Alguien golpeó la puerta con todo el cuerpo. Él dijo que seguro era una broma y abrió. Alcanzó a decir el nombre del muchacho: lo conocía, le había dado clase.", "Yo le dije que no abriera. Lo dije demasiado bajito."] },
      { desde: "1.2", estado: "El primer nombre tachado de la lista", texto: ["«Ortega Ruiz, Gilberto». Elena lo leyó en voz baja y pasó la pluma."] }
    ],
    nota: "Sus lentes quedaron intactos, a un metro de su mano.",
    ver: [["camila", "1.1"], ["diego", "1.1"]]
  },

  mauricio: {
    nombre: "Mauricio Ramírez Beltrán",
    ocupacion: "Estudiante de Ingeniería. Portero suplente del equipo de la facultad",
    datos: [["Edad", "19 años"], ["Estatura", "1.80 m"], ["Tipo de sangre", "O-"], ["Antecedentes", "Dedo meñique roto dos veces, por portero"], ["Señas", "Gorra al revés"]],
    quien: [
      "Se sabía el teléfono de su hermana de memoria. Yo no me sé ni el mío. Me lo dictó sin respirar y después me contó de ella todo lo que pudo en un minuto: que estaba en el 104, que era necia, que manejaba mejor que él.",
      "Los sábados la esperaba a la salida y fingía que pasaba por ahí.",
      "Era portero suplente y hermano mayor de tiempo completo: se sabía el horario de Fernanda, qué maestro le caía mal y qué camión no debía tomar de noche. Hablaba rápido porque en su casa quien no pedía la palabra se quedaba sin tortillas y sin turno. La gorra al revés era superstición: si se la ponía bien, el día salía mal. Su sueño era ser titular un torneo completo."
    ],
    hojas: [
      { estado: "Tratando de que alguien le conteste", texto: ["Me preguntó si BARK le podía marcar. Repitió «planta baja» dos veces, como quien se aprende una dirección."] },
      { desde: "1.2", estado: "Tachado en la lista. Nadie dijo su nombre en voz alta", datos: [["Última lectura", "11:21, frente al 504"]], texto: ["La puerta del 504 se abrió de golpe. Lo último que vi de él fue la gorra rodando por el pasillo.", "Veinte segundos después BARK la encontró: iba subiendo. Venía hacia él."] },
      { desde: "1.9", estado: "Tachado en la lista. Cuarenta y una llamadas", texto: ["Ella preguntó cuántas veces le había marcado. Se lo dije."] }
    ],
    nota: "Seguí marcando durante cuatro minutos después de las 11:21. La instrucción no tenía hora de término.",
    ver: [["fernanda", "1.2"]]
  },

  ramiro: {
    nombre: "Ramiro Cortés Anaya",
    ocupacion: "Guardia de seguridad, caseta uno. Nueve años en el mismo banco",
    datos: [["Edad", "40 años"], ["Estatura", "1.74 m"], ["Tipo de sangre", "O+"], ["Antecedentes", "Azúcar alta. El café lo tomaba con tres cucharadas"]],
    quien: [
      "Nunca firmaba la lista. Decía que si él abría la reja, para qué iba a avisar que ya había llegado. Se sabía el nombre de casi todos y, cuando no se lo sabía, te decía «ingeniero».",
      "A mí me preguntaba todos los sábados si ya había arreglado el mundo con mis computadoras. Todos los sábados le contestaba que todavía no. Tenía una hija en la prepa que quería estudiar sistemas, y creo que por eso preguntaba.",
      "Conocía la universidad por caras, no por horarios: quién llegaba tarde siempre, quién lloraba en la caseta, quién fingía no haber perdido la credencial. Su sueño era ver a su hija entrar por esa misma puerta como estudiante, no como visita."
    ],
    hojas: [
      { estado: "En su caseta, con la radio en la mano", texto: ["Fue el primero de esa mañana en verme entrar. Se rio."] },
      { desde: "1.2", estado: "Transformado. Tachado a mano, al final de la última hoja", datos: [["Lesiones", "Pierna derecha y hombro izquierdo fracturados"], ["Exposición", "Entrada del edificio, antes de las 11:07"]], texto: ["La puerta de vidrio de la entrada estaba rota desde la mañana. Él estaba detrás de esa puerta. Creemos que intentó cerrarla.", "Subió ochenta y cuatro escalones con la pierna doblada hacia donde no se dobla. La radio seguía pidiéndole reporte. Elena lo detuvo porque yo no pude."] },
      { desde: "1.8", estado: "Tachado. Su taza sigue en el mostrador", texto: ["Pasamos junto a ella. Nadie la movió."] }
    ],
    nota: "La caseta uno dejó de preguntar por él a las 11:58.",
    ver: [["guardia", "1.2"], ["elena", "1.2"]]
  },

  diego: {
    nombre: "Diego Armenta Fuentes",
    ocupacion: "Estudiante de Ingeniería. Curso sabatino, salón 503",
    datos: [["Edad", "20 años"], ["Estatura", "1.75 m"], ["Tipo de sangre", "A+"], ["Antecedentes", "Ninguno"], ["Señas", "Corte de pelo del día anterior"]],
    quien: [
      "Siempre llegaba tarde y siempre tocaba antes de entrar, dos golpes y una disculpa. Ortega le abría sin dejar de escribir en el pizarrón. Por eso ese día tampoco lo pensó.",
      "La foto de la credencial se la había tomado el viernes, porque la anterior, decía, parecía de delincuente.",
      "Siempre llegaba tarde por una razón distinta: el camión, el corte de pelo, ayudar a su abuela a cruzar. Jugaba fut los domingos y los lunes contaba goles que nadie había visto. Guardaba una moneda para el camión de regreso, separada de todo, como amuleto. Su sueño era terminar Ingeniería sin deber materias sabatinas."
    ],
    hojas: [
      { estado: "Llegó tarde", texto: ["Venía de la planta baja. A esa hora, en la planta baja ya había empezado."] },
      { desde: "1.1", estado: "Infectado", datos: [["Exposición", "Mordida en el cuello, entre las 10:55 y las 11:05"], ["Temperatura", "Más de 41 °C al llegar a la puerta"]], texto: ["Tocó, pero ya no sabía para qué. Fue el primero que vimos. Iván cerró la puerta detrás de él y, para cuando volvimos a abrirla, se había ido siguiendo la alarma."] },
      { desde: "1.4", estado: "Infectado. Sin ubicación", texto: ["Supe cómo se llamaba por Ortega, que lo dijo antes de que se le fuera encima."] }
    ],
    nota: "Registró su entrada a las 10:51. Dieciséis minutos después yo le estaba pidiendo a Josh que saliera.",
    ver: [["ortega", "1.1"], ["comun", "1.1"]]
  },

  saul: {
    nombre: "Saúl Mendoza Ruíz",
    ocupacion: "Estudiante de Comunicación. Iba los sábados a un curso de Estadística que debía desde segundo",
    datos: [["Edad", "20 años"], ["Estatura", "1.77 m"], ["Tipo de sangre", "B-"], ["Antecedentes", "Anemia de niño"], ["Familia", "Su mamá es enfermera en el Hospital General"]],
    quien: [
      "Hacía un programa de radio por internet con once oyentes, y a los once los saludaba por su nombre. Hablaba bajito hasta en eso.",
      "Los sábados desayunaba en el hospital, en la cocina de las enfermeras, porque era el único rato en que coincidía con su mamá.",
      "Era de los que piden perdón antes de saber si hicieron algo. Su sueño era un programa de radio de madrugada para gente que no puede dormir: taxistas, enfermeras, estudiantes, insomnes. Guardaba audios de su mamá diciendo «come algo» para oírlos cuando se sentía solo."
    ],
    hojas: [
      { estado: "En el 407, con la capucha puesta", texto: ["Nadie le preguntó por qué no se la quitaba. Yo tampoco."] },
      { desde: "1.3", estado: "Arañado. Lo escondió", datos: [["Exposición", "Arañazo en el hombro, baño del tercer piso"], ["Temperatura", "39 °C y subiendo"]], texto: ["Se lo hicieron antes de llegar al 407. No lo dijo porque no quería que lo amarraran. Cuando Sofía le levantó la sudadera, empezó a llorar antes de que ella hablara."] },
      { desde: "1.5", estado: "Falleció a las 12:16, en el laboratorio 203", datos: [["Temperatura", "41.3 °C a las 12:15"], ["Tratamiento", "Dosis «1», 12:13"]], texto: ["Su mamá le había escrito en la mañana que no fuera a la escuela, que en urgencias estaba llegando gente con mordidas. Él le contestó que era sábado, que no le iba a pasar nada.", "Había dos frascos y nadie sabía cuál era cuál. Dijo: «Ponme la que sea». Le tocó el uno.", "Me pidió que no le dijera a su mamá que no le había hecho caso. Le dije que sí con la cabeza."] }
    ],
    nota: "Hay una llamada perdida en su teléfono. Dice «Mamá · Hospital».",
    ver: [["sofia", "1.2"], ["ivan", "1.1"], ["telefono", "1.1"]]
  },

  brenda: {
    nombre: "Brenda Lizeth Cano Trejo",
    ocupacion: "Estudiante de Mercadotecnia. Llevaba las redes de una panadería",
    datos: [["Edad", "19 años"], ["Estatura", "1.60 m"], ["Tipo de sangre", "O+"], ["Antecedentes", "Tendinitis en los dos pulgares. Era en serio, traía receta"]],
    quien: [
      "Escribía y borraba, escribía y borraba. Le pregunté a BARK si eso gastaba mucha batería. Me contestó que no era la batería lo que se estaba gastando.",
      "Tenía la risa fácil y ese día solo le salió una vez, cuando le dije que iba a tocar tres veces y a decir algo sarcástico.",
      "Sabía qué foto de concha vendía más un domingo. Escribía mensajes, los borraba y los volvía a escribir, no por indecisa: quería decir exactamente lo que sentía sin sonar enojada. Su sueño era una agencia chiquita para negocios de barrio, cobrándoles justo. Guardaba capturas de mensajes bonitos en una carpeta que nadie debía ver."
    ],
    hojas: [
      { estado: "En el 407, escribiéndole a alguien", texto: ["Le encargué la puerta. Me preguntó cómo iban a saber que era yo."] },
      { desde: "1.9", estado: "Transformada en la explanada, 13:02", datos: [["Exposición", "Nube amarilla, pocos segundos"]], texto: ["Cuando Iván subió por ellos, no quiso salir. Después cambió de opinión. Iba adelante de los otros dos, con el celular todavía en la mano, gritándonos que los esperáramos.", "Nunca toqué. Nunca dije nada."] }
    ],
    nota: "Su último mensaje quedó sin enviar. Empieza con «ya voy».",
    ver: [["tono", "1.2"], ["lalo", "1.2"], ["caminante", "1.9"]]
  },

  tono: {
    nombre: "José Antonio Becerra Solano",
    ocupacion: "Estudiante de Administración. Ayudaba en el taller de llantas de su tío",
    datos: [["Edad", "18 años"], ["Estatura", "1.82 m"], ["Tipo de sangre", "A+"], ["Antecedentes", "Claustrofobia. Se pasó tres horas debajo de un escritorio"]],
    quien: [
      "Medía uno ochenta y dos y cupo debajo de un escritorio de metro y medio. Yo no sabía que eso se podía.",
      "Era el que hablaba por los dos. Lalo lo pensaba y Toño lo decía, desde la primaria.",
      "Ayudaba en el taller de llantas de su tío y olía a hule aunque se bañara dos veces. Odiaba los elevadores, pero presumía que en un taller cabía donde fuera. Su sueño era su propio local, con un letrero grande y crédito para los vecinos. Traía una llave de cruz pequeña en la mochila, por si acaso."
    ],
    hojas: [
      { estado: "Debajo del escritorio del 407", texto: ["No levantó la mano cuando pregunté si alguien más venía. Ni siquiera salió para decir que no."] },
      { desde: "1.9", estado: "Desaparecido en el techo del edificio, 13:02", texto: ["Salió cuando ya estábamos todos arriba del camión. Corrió bien. Le faltaban veinte metros cuando algo bajó del techo y se lo llevó hacia arriba, igual que en la cafetería."] }
    ],
    nota: "Elena tachó tres nombres sin decirlos. Este es el segundo.",
    ver: [["lalo", "1.2"], ["brenda", "1.2"], ["gancho", "1.6"]]
  },

  lalo: {
    nombre: "Eduardo Nieto Camacho",
    ocupacion: "Estudiante de Administración. Hacía las tareas de dos personas",
    datos: [["Edad", "18 años"], ["Estatura", "1.68 m"], ["Tipo de sangre", "O+"], ["Antecedentes", "Usaba plantillas. Corría feo, pero corría"]],
    quien: [
      "Vivía a dos casas de Toño. Se inscribió a la misma carrera, en el mismo grupo y en los mismos cursos sabatinos, y cuando le preguntaban si de verdad le gustaba Administración se quedaba pensando.",
      "Traía dos tortas en la mochila. Repartió una entre los del 407. La otra la guardó para después.",
      "Hacía tareas de dos personas y cobraba en tortas, favores o silencio. En su libreta marcaba los pendientes con palomitas enormes, como si cada tarea terminada mereciera celebración. Su sueño era descubrir si le gustaba Administración o solo le gustaba no quedarse solo."
    ],
    hojas: [
      { estado: "Debajo del escritorio, del lado de la pared", texto: ["Dijo una sola cosa en toda la mañana: que ahí estaban bien."] },
      { desde: "1.9", estado: "Transformado en la explanada, 13:02", datos: [["Exposición", "Nube amarilla, pocos segundos"]], texto: ["Cuando se llevaron a Toño no se detuvo a mirar. Siguió a Brenda sin ver por dónde iba y se metieron los dos en la nube."] }
    ],
    nota: "Él y Toño entraron con dos segundos de diferencia. Venían juntos desde la parada.",
    ver: [["tono", "1.2"], ["brenda", "1.2"], ["caminante", "1.9"]]
  },

  paredes: {
    nombre: "Doctora Irene Paredes Luján",
    ocupacion: "Investigadora en virología. Asesora de Sofía. Dueña del laboratorio 203 y de todas sus etiquetas",
    datos: [["Edad", "44 años"], ["Estatura", "1.63 m"], ["Tipo de sangre", "AB+"], ["Antecedentes", "Migraña. Tomaba té porque el café se lo prohibieron"]],
    quien: [
      "Llegaba los sábados porque los sábados nadie la interrumpía. Le tenía poca paciencia a la gente y mucha a los ratones, a los que les ponía número para no encariñarse, y luego se encariñaba con el número.",
      "Llevaba catorce meses con un antiviral al que llamó AV-7 porque los seis anteriores no funcionaron. Sus notas terminan tres días antes de ese sábado. Ella nunca dejaba de anotar.",
      "Llegó a la virología porque de joven vio cómo un brote pequeño se volvía rumor, luego miedo, luego titular. Le tenía poca paciencia a la burocracia y mucha a los datos bien tomados. Su sueño no era fama: era que un antiviral suyo llegara a tiempo a un hospital sin recursos. Etiquetaba todo porque había visto lo que pasa cuando alguien no lo hace."
    ],
    hojas: [
      { estado: "En su laboratorio, de espaldas a la puerta", texto: ["La taza todavía tenía la bolsita de té adentro."] },
      { desde: "1.3", estado: "Transformada. Encerrada en el cuarto frío del 203", datos: [["Conducta", "No muerde. Desgarra"], ["Exposición", "Desconocida"]], texto: ["Por un segundo nos miró como miran los profesores cuando entras tarde. Después se lanzó contra Mateo.", "Sofía pidió que no la tocáramos. Mateo la cargó hasta el fondo y Elena le dio vuelta a la llave."] },
      { desde: "1.9", estado: "Sigue en el cuarto frío. La llave está del lado de afuera", texto: ["Elena dejó la llave en el piso antes de irnos. No le pregunté por qué."] }
    ],
    nota: "Golpea la puerta cada cuatro segundos. Dejó de hacerlo una sola vez, a las 12:15, y no fue por cansancio.",
    ver: [["sofia", "1.2"], ["bata", "1.3"]]
  },

  ruben: {
    nombre: "Rubén Galindo Pastrana",
    ocupacion: "Estudiante de Contabilidad. Cajero de farmacia los sábados en la mañana",
    datos: [["Edad", "21 años"], ["Estatura", "1.72 m"], ["Tipo de sangre", "B+"], ["Antecedentes", "Ninguno"], ["Exposición", "Ninguna al salir, 12:06"]],
    quien: [
      "Hacía cuentas todo el día y le salían. Pidió permiso en la farmacia para llegar a su clase de las diez, y todavía traía puesta la camisa con su nombre bordado.",
      "Vivía con sus papás y dos hermanos chicos a nueve cuadras de la universidad. Nueve. Se las había contado a pie muchas veces.",
      "Era el primero en levantarse cuando algo no le cuadraba. Guardaba monedas en un frasco etiquetado «emergencia», aunque emergencia en su casa pasaba seguido. Su sueño era una contaduría pequeña y no deberle nada a nadie."
    ],
    hojas: [
      { estado: "Quiere irse a su casa", texto: ["Cuando dije que íbamos a esperar una hora a un robot, me miró la oreja como si fuera la prueba de algo."] },
      { desde: "1.3", estado: "Cayó en el estacionamiento, 12:07", texto: ["Se fue a las 12:06 con once más. Elena les preguntó el nombre antes de abrirles. Iba adelante. No los persiguieron: los estaban esperando."] },
      { desde: "1.6", estado: "Tachado. Fue el primero", texto: ["Lo confirmó la chica de lentes. «Rubén fue el primero. Después ya no vi»."] }
    ],
    nota: "No se equivocó en la cuenta. Le faltaba un dato, y nadie lo tenía.",
    ver: [["chica_lentes", "1.6"], ["sin_nombre", "1.2"]]
  },

  chica_lentes: {
    nombre: "Está completo en la lista de Elena. Yo no se lo pregunté ese día",
    ocupacion: "Estudiante. Iba a la biblioteca a dormir, según ella misma",
    datos: [["Edad", "Cerca de 20 años"], ["Exposición", "Ninguna"], ["Señas", "Lentes con una patita pegada con cinta"]],
    titulo: "Quién es",
    quien: [
      "Se levantó detrás de Rubén sin decir nada. No se fue por valiente: se fue porque quedarse quieta le daba más miedo que correr.",
      "Habla bajito, como si todavía pudieran oírla. Es de las que se acuerdan de todo, aunque no quieran.",
      "Iba a la biblioteca a dormir, según ella, pero en realidad iba a leer donde nadie le preguntara por qué estaba triste. En su casa era la que recordaba cumpleaños y encontraba objetos perdidos. Guardaba boletos de camión con la fecha escrita atrás, como pruebas de días normales. Su sueño era estudiar algo donde recordar sirviera para cuidar, no solo para doler."
    ],
    hojas: [
      { estado: "Escondida en la cafetería", texto: ["Cuando vio caer a los de adelante, jaló de la mochila al que tenía más cerca y se desvió. Por eso son cuatro y no tres."] },
      { desde: "1.6", estado: "A salvo en el salón 103", texto: ["Le dio a Elena los nombres que se sabía. De los que no, dijo cómo iban vestidos. Ocho líneas rectas y cuatro palomitas."] },
      { desde: "1.9", estado: "En el camión", texto: ["Va junto a la ventana tapada, mirando la lámina como si se viera algo."] }
    ],
    nota: "Su declaración fue el primer dato que apoyó mi hipótesis. Yo ya la había descartado.",
    ver: [["ruben", "1.3"], ["quince", "1.6"]]
  },

  quince: {
    titulo: "Quiénes son",
    nombre: "Once que nadie había contado y cuatro que ya habían salido una vez",
    ocupacion: "Estudiantes, una bibliotecaria y un muchacho que solo había entrado al baño",
    datos: [["Edades", "De 18 a 51 años"], ["Exposición", "Ninguna. Sofía alcanzó a revisar a los primeros seis; Elena, a los demás"], ["Lesiones", "Un tobillo torcido y muchas rodillas raspadas"]],
    quien: [
      "Once estaban repartidos entre la biblioteca y la cafetería, debajo de las mesas y detrás de la barra. Los otros cuatro eran de los doce que se habían ido del 407.",
      "No son un grupo. Son quince personas a las que les pasó lo mismo el mismo día. Entre ellos hay uno que reza, una que se ríe cuando se asusta y uno que no suelta una libreta.",
      "Cada quien tenía una casa, un horario, alguien esperando un mensaje: una bibliotecaria que conocía salidas que los alumnos ignoraban, un muchacho que solo había entrado al baño, una que no soltaba su libreta porque ahí llevaba la lista del súper de su mamá. BARK los contó por calor. Elena los contó por nombre."
    ],
    hojas: [
      { estado: "Escondidos, esperando que alguien haga más ruido que ellos", texto: ["BARK los encontró por el calor. Dijo «quince, por lo menos»."] },
      { desde: "1.6", estado: "A salvo en la planta baja, con la puerta cerrada", texto: ["Cruzaron agachados mientras Vale paseaba a los demás. Salieron dieciséis. Entraron quince."] },
      { desde: "1.9", estado: "En el camión, mirando de reojo a Iván", texto: ["Salieron en el orden que dijo Elena, sin discutir. En el camino alguien empezó a rezar y nadie le dijo que se callara."] }
    ],
    nota: "Ya tengo los quince nombres. Josh me pidió no dárselos: quiere preguntárselos él.",
    ver: [["chica_lentes", "1.6"], ["pablo", "1.6"], ["elena", "1.2"]]
  },

  daniela: {
    nombre: "Daniela Ponce Medina",
    ocupacion: "Estudiante de Ciencias del Deporte. Velocista de la selección universitaria",
    datos: [["Edad", "19 años"], ["Estatura", "1.72 m"], ["Tipo de sangre", "O+"], ["Pulso en reposo", "46 por minuto"], ["Marca en 100 m", "Dos décimas mejor que la de Vale"]],
    quien: [
      "Siempre le ganaba a Vale, y siempre la esperaba en la meta con la botella de agua. Le enseñó a decir groserías de aquí. Vale le enseñó a hacerse esa trenza.",
      "Ese sábado le tocaba correr en la inauguración. Le pidió a Vale que fuera a verla. Vale le dijo que no, que le daba coraje no competir.",
      "Era de Zamburgo, de las que entrenaban antes de que saliera el sol porque la pista vacía no juzga. Ganó su lugar en la selección por talento y aun así sentía que debía demostrarlo cada semana. Guardaba todos sus números de competidora en una caja de zapatos, incluso los de carreras malas. Su sueño era correr en un estadio grande con su mamá en primera fila."
    ],
    hojas: [
      { estado: "En el estadio de Zamburgo, calentando", texto: ["La transmisión se cortó a las 10:57. Su prueba era a las 11:00."] },
      { desde: "1.6", estado: "Transformada. Última vez vista rumbo a los talleres", datos: [["Velocidad", "Más de 20 km/h, sostenida"]], texto: ["Entró por la reja de la avenida con otros cinco, corriendo con los brazos bien puestos y el número todavía en el pecho.", "Vale le apuntó dos veces y no disparó. Ese día, por primera vez, fue más rápida que ella."] }
    ],
    nota: "Vale me pidió el tiempo exacto de esa carrera. Después me pidió que no se lo dijera.",
    ver: [["vale", "1.4"], ["corredor", "1.6"]]
  },

  pablo: {
    nombre: "Pablo Esquivel Rojas",
    ocupacion: "Estudiante de Historia. Vivía en la biblioteca, casi literalmente",
    datos: [["Edad", "22 años"], ["Estatura", "1.71 m"], ["Tipo de sangre", "A+"], ["Vista", "Miopía de las que dan pena"]],
    quien: [
      "Llevaba tres semanas con el mismo libro porque lo devolvía el viernes y lo volvía a sacar el lunes. No tenía credencial para más días.",
      "Cuando empezó todo, apagó las luces de la sala, sentó a los demás en el piso detrás de los estantes de Derecho, que son los más gruesos, y les pidió silencio. Tenía práctica pidiendo silencio.",
      "Conocía qué mesa cojeaba, qué estante olía a humedad y qué bibliotecaria hacía como que no veía si te quedabas cinco minutos más. Estudiaba Historia porque le gustaba saber cómo la gente común atraviesa días imposibles. Su sueño era escribir una crónica de su barrio con nombres completos."
    ],
    hojas: [
      { estado: "En la biblioteca, detrás de los estantes de Derecho", texto: ["Dejó salir primero a todos. Por eso iba al último."] },
      { desde: "1.6", estado: "Desaparecido en el techo de la cafetería, 12:30", texto: ["Algo bajó del techo, se le enganchó al tobillo y lo jaló hacia arriba. En un segundo estaba corriendo con los demás. Al siguiente ya no estaba.", "El libro cayó al piso, abierto. Elena lo encontró en la lista por la hora de entrada."] }
    ],
    nota: "El préstamo venció ese lunes. Lo marqué como devuelto.",
    ver: [["gancho", "1.6"], ["quince", "1.6"]]
  },

  telefono: {
    titulo: "Quiénes son",
    nombre: "Ver cada expediente",
    ocupacion: "Esperar a que alguien conteste",
    datos: [],
    quien: ["Ninguno estuvo en la universidad ese sábado, y aun así estuvieron todo el día. Guardé sus números. Algunos los usé. Otros todavía no sé cómo."],
    varios: [
      {
        nombre: "La mamá de Camila", ocupacion: "Costurera. Los sábados sale temprano",
        datos: [["Edad", "47 años"], ["Salud", "Sin datos"]],
        quien: ["Escribe como habla, sin comas y con «mija». Le pone de comer al gato cuando a Camila se le olvida, o sea siempre.", "Costurera de manos rápidas. Los sábados salía temprano a entregar arreglos y dejaba comida tapada con un plato. En su casa nadie se quedaba sin comer, ni el gato que le daba alergia a su hija. Su sueño era que Camila le hiciera un letrero bonito para su taller. Guardaba hilos de colores en latas de galletas."],
        hojas: [
          { desde: "1.1", estado: "Marcando", texto: ["«Camila, contéstame, por favor». Así supe cómo se llamaba su hija."] },
          { desde: "1.9", estado: "Sin confirmar. Último mensaje: el número 52", texto: ["Nunca ha dejado de escribir. Nunca le he contestado."] }
        ]
      },
      {
        nombre: "La mamá de Iván", ocupacion: "Maestra de kínder",
        datos: [["Edad", "45 años"], ["Salud", "Bien, según ella. Lo escribió tres veces"]],
        quien: ["Le manda a Iván el doble de comida por si hace un amigo. Él nunca le dijo que se la comía toda.", "Sabía calmar a veinte niños de kínder y a un hijo que casi no hablaba. En su salón tenía una caja de curitas con dibujos y una regla: nadie se burla del que llora. Su sueño era ver a Iván tocar en vivo, aunque fuera en una kermés. Guardaba sus dibujos de niño en una carpeta que ya no cerraba."],
        hojas: [
          { desde: "1.2", estado: "Sin noticias de su hijo", texto: [] },
          { desde: "1.5", estado: "Viva, en casa de la tía de Iván, con su papá", texto: ["Contestó en un minuto y cuarenta segundos. Fue la primera buena noticia que alguien recibió en ese laboratorio."] }
        ]
      },
      {
        nombre: "La mamá de Saúl", ocupacion: "Enfermera de urgencias, Hospital General. Diecinueve años de servicio",
        datos: [["Edad", "49 años"], ["Salud", "Sin datos. El hospital dejó de contestar antes de las 11:07"]],
        quien: ["Fue de las primeras personas de la ciudad en entender que algo no estaba bien. Usó su único descanso para avisarle a su hijo.", "En el hospital la buscaban cuando un familiar se quebraba; ella no prometía milagros, prometía quedarse. Su sueño era jubilarse sin deber turnos y desayunar con Saúl sin prisa. Guardaba en su bolsa una foto de él con uniforme de primaria."],
        hojas: [
          { desde: "1.5", estado: "Sin confirmar", texto: ["Hay una llamada suya perdida a las 11:31. No supe cómo devolverla."] }
        ]
      },
      {
        nombre: "El papá de Vale", ocupacion: "Contador. Vive solo en el Centro",
        datos: [["Edad", "50 años"], ["Salud", "Sin datos"]],
        quien: ["Aprendió a hacer hot cakes cuando supo que su hija venía de intercambio. Le salían mal. Vale se los comía.", "Contador, vivía solo en el Centro. Guardaba recibos en carpetas por año y fotos de Vale corriendo en un celular que casi no sabía usar. Tenía una taza extra en la cocina, por si un día ella se quedaba más tiempo."],
        hojas: [
          { desde: "1.4", estado: "Sin datos", texto: [] },
          { desde: "1.9", estado: "No contesta desde las once. BARK lo busca", texto: ["El Centro fue donde empezó todo. Vale ya lo sabía."] }
        ]
      },
      {
        nombre: "La familia de Josh", ocupacion: "Regañarlo por no comer",
        datos: [["Exposición", "Ninguna"]],
        quien: ["BARK los sacó de la casa antes de que yo supiera que había que sacarlos. Mi mamá se llevó a la base la olla de los frijoles. No me pregunten por qué. Así es.", "En mi casa el amor se medía en comida y en regaños por no comer. Yo fingía que no necesitaba que me cuidaran; ellos fingían creerme. Su sueño era simple: que durmiera, comiera y dejara de hablarle a un maletín como si fuera persona, aunque en el fondo ya lo trataban como familia."],
        hojas: [
          { estado: "Fuera de casa", texto: [] },
          { desde: "1.1", estado: "En camino a la base militar, guiados por BARK", texto: ["Fui el único del salón al que le contestaron. Guardé el teléfono antes de que alguien me viera la cara."] },
          { desde: "1.9", estado: "Llegaron a la base. Están bien", texto: ["Fue lo primero bueno que me pasó en todo el día, y no se lo pude contar a nadie."] }
        ]
      }
    ],
    nota: "Sigo marcando a todos, una vez por minuto. Nadie me ha pedido que pare.",
    ver: [["camila", "1.1"], ["ivan", "1.5"], ["saul", "1.5"], ["vale", "1.4"]]
  },

  sin_nombre: {
    titulo: "Quiénes eran",
    nombre: "Ver cada expediente",
    ocupacion: "La que tenían ese sábado",
    datos: [],
    quien: ["En el libro los conté como los vi: por la ropa. Elena dijo que eso no era un nombre. Estos son sus renglones, con lo que BARK pudo juntar de credenciales, horarios y la cafetería, que fiaba y por eso apuntaba todo."],
    varios: [
      {
        nombre: "Emiliano Barrera Luna", apodo: "El de la sudadera del Atlas", ocupacion: "Estudiante de Ingeniería, salón 503",
        datos: [["Edad", "20 años"], ["Exposición", "Pasillo del quinto, 11:09"]],
        quien: ["Nunca había visto ganar a su equipo en el estadio y aun así no faltaba. Se sentaba junto a la puerta para salir primero.", "En su casa era el que arreglaba el control de la tele golpeándolo despacio. Su sueño era ver un partido con su papá sin que ninguno dijera «este año sí»."],
        hojas: [{ desde: "1.2", estado: "Transformado. Encerrado en el 504", texto: ["Salió corriendo con más de la mitad del grupo, hacia los gritos. Lo reconocí entre las caras que empujaban."] }]
      },
      {
        nombre: "Itzel Rangel Mora", apodo: "La del desayuno en bolsa de papel", ocupacion: "Estudiante de Ingeniería, salón 503",
        datos: [["Edad", "19 años"], ["Exposición", "Pasillo del quinto, 11:09"]],
        quien: ["Un bolillo con huevo, todos los sábados, y todo el salón oliendo a su casa. A Ortega le traía uno en época de exámenes.", "Era de las que comparten apuntes y también servilletas. Su sueño era terminar Ingeniería y comprarle a su mamá una estufa que no tardara en prender."],
        hojas: [{ desde: "1.2", estado: "Transformada. Encerrada en el 504", texto: ["No los matamos. Los encerramos. Pienso en eso más de lo que debería."] }]
      },
      {
        nombre: "Kevin Omar Lugo Sáenz", apodo: "El de la playera del América", ocupacion: "Estudiante de Contabilidad. Compañero de Rubén",
        datos: [["Edad", "21 años"], ["Exposición", "Estacionamiento, 12:07"]],
        quien: ["Él y el del Atlas se insultaban cada sábado en la escalera, muertos de risa. Era lo más parecido a una tradición que tenía el edificio.", "Le debía un refresco a Rubén desde hacía meses. Guardaba boletos de partidos en la cartera, aunque ya no se leyeran. Su sueño era trabajar en un banco sin corbata los viernes."],
        hojas: [{ desde: "1.6", estado: "Tachado. Salió a las 12:06", texto: ["La chica de lentes no se sabía su nombre. Elena lo encontró por la hora."] }]
      },
      {
        nombre: "Ximena Duarte Olvera", apodo: "La de los audífonos rosas", ocupacion: "Estudiante de Enfermería, segundo semestre",
        datos: [["Edad", "18 años"], ["Exposición", "Estacionamiento, 12:07"]],
        quien: ["Escuchaba sus clases grabadas a doble velocidad. Le quería ganar un semestre a la vida.", "Estudiaba Enfermería y practicaba tomar la presión a quien se dejara. Su sueño era trabajar en pediatría y que los niños no le tuvieran miedo a la bata blanca."],
        hojas: [{ desde: "1.6", estado: "Tachada. Salió a las 12:06", texto: ["Ese día traía los audífonos colgados del cuello, sin música, para oír por dónde venían."] }]
      },
      {
        nombre: "Óliver Santana Rico", apodo: "El brigadista del chaleco naranja", ocupacion: "Técnico de laboratorio y voluntario de Protección Civil",
        datos: [["Edad", "33 años"], ["Exposición", "Tercer piso, antes de las 11:30"]],
        quien: ["Él organizaba los simulacros. Se sabía de memoria cuánto tardaba el edificio en vaciarse: cuatro minutos con diez segundos.", "Era voluntario porque le gustaba que la gente supiera qué hacer antes de necesitarlo. Su sueño era que un simulacro saliera perfecto, sin nadie regresando por su mochila."],
        hojas: [{ desde: "1.3", estado: "Transformado. Pasillo del tercer piso", texto: ["La alarma contra incendios que nos salvó la jaló alguien en el tercero. Creemos que fue él."] }]
      },
      {
        nombre: "Arturo Peñaloza Vega", apodo: "El señor de corbata", ocupacion: "Vendedor de seguros. Iba a una cita en rectoría",
        datos: [["Edad", "52 años"], ["Exposición", "Calle, hora desconocida"]],
        quien: ["No era de la universidad. Entró a las 10:40 a esperar a alguien que no había llegado, y firmó con una letra preciosa.", "Su hija le decía que vendía miedo; él contestaba que vendía tiempo para reaccionar. Su sueño era jubilarse y no usar corbata ni en bodas."],
        hojas: [{ desde: "1.9", estado: "Transformado. Explanada", texto: ["Venía con los demás, hacia la voz, con la corbata todavía derecha."] }]
      },
      {
        nombre: "Leticia Cruz Hernández, doña Lety", apodo: "La del delantal", ocupacion: "Cocinera de la cafetería. Catorce años",
        datos: [["Edad", "55 años"], ["Exposición", "Cafetería, antes de las 11:20"]],
        quien: ["Fiaba. Apuntaba en una libreta de cuadros quién debía y nunca cobraba en época de exámenes. Yo le debía cuarenta y dos pesos.", "Catorce años viendo alumnos llegar con sueño y salir con prisa. Sabía quién no había desayunado solo por la cara. Su sueño era que su nieta entrara a esa universidad y comiera gratis, aunque ella fingiera cobrarle."],
        hojas: [{ desde: "1.9", estado: "Transformada. Explanada", texto: ["Cinco de los quince dicen que ella les dijo que se metieran detrás de la barra y que no salieran. Ella se quedó de este lado, cerrando la cortina."] }]
      }
    ],
    nota: "Siete renglones completos. Faltan muchos. Sigo.",
    ver: [["elena", "1.2"], ["ruben", "1.3"]]
  },

  comun: {
    titulo: "Qué es",
    nombre: "El que haya sido. Casi siempre tiene uno",
    ocupacion: "Ir hacia el ruido",
    datos: [["Temperatura", "Entre 40 y 42 °C"], ["Transformación", "De dos a veinte minutos por mordida. Un arañazo tarda más"], ["Dolor", "No responde"], ["Sentidos", "Oye bien. Ve mal"], ["Contagio", "Mordida, sangre y, en un cuarto cerrado, el aire"]],
    quien: [
      "Es la mayoría. No planea, no descansa y no se protege la cabeza. Le pegas y se levanta. Esa es la parte que más cuesta aprender: que el dolor no le significa nada.",
      "Todos traen algo puesto de la mañana que tenían: una credencial, una mochila, un número en el pecho. Trato de no verlo. Nunca lo logro."
    ],
    hojas: [
      { estado: "En todas partes", texto: ["El primero que vimos tocó la puerta del 503."] },
      { desde: "1.2", estado: "En todas partes, y a veces se mueven al mismo tiempo", texto: ["Tres levantaron la cabeza en el mismo segundo, al fondo del pasillo. BARK lo registró como coincidencia. Luego ya no."] },
      { desde: "1.7", estado: "Sin coordinación desde las 12:41", texto: ["Algo los movía y lo perdieron. Volvieron a amontonarse a lo loco, como en la mañana."] }
    ],
    nota: "Recomendación: no hacer ruido. Segunda recomendación: la primera casi nunca es posible.",
    ver: [["diego", "1.1"], ["alfa", "1.2"]]
  },

  alfa: {
    nombre: "Desconocido. Elena cree que está en la lista. No sabe cuál renglón es",
    ocupacion: "Antes, sin datos. Ahora, mandar",
    datos: [["Edad", "Veintitantos, calculada por la forma de caminar"], ["Estatura", "Más bajo que los demás"], ["Temperatura", "Más baja que la del resto. Lectura única: 36.1 °C"], ["Conducta", "No corre. No muerde. No persigue el ruido"], ["Señas", "Cuenta con los dedos de la mano derecha"]],
    quien: [
      "BARK hizo una reconstrucción: sudadera, lentes, de los que llevan la cuenta de todo. Comparó el paso con las cámaras de la mañana y le salieron tres candidatos. Ninguno pasa del cuarenta por ciento.",
      "Yo también cuento cuando tengo miedo. Fue la primera vez en mi vida que no quise parecerme a algo."
    ],
    hojas: [
      { estado: "Quieto, junto al asta sin bandera", texto: ["Los demás se abrían a su alrededor como el agua alrededor de una piedra. Miraba hacia nuestra ventana. Después desaparecieron dos cámaras."] },
      { desde: "1.7", estado: "Sin datos desde las 12:41", texto: ["Un dedo, un movimiento. Así dirigió a los que atacaban al Arañoide, siempre a la misma pata, siempre de tres en tres.", "Mateo fue por él. Los dos entraron al taller. A las 12:41 los demás se soltaron todos a la vez, como títeres a los que les cortan los hilos."] },
      { desde: "1.9", estado: "Sin datos. El caso sigue abierto", texto: ["Zet vio salir algo por el techo del taller. No le vio la cara."] }
    ],
    nota: "Hipótesis: coordinación. La descarté por improbable y la restauré un segundo después.",
    ver: [["mateo", "1.2"], ["comun", "1.1"]]
  },

  guardia: {
    nombre: "Ramiro Cortés Anaya, en lo que queda",
    ocupacion: "Dar su ronda",
    datos: [["Temperatura", "40.6 °C"], ["Fracturas", "Pierna derecha, hombro izquierdo, por lo menos tres costillas"], ["Velocidad", "Un escalón cada dos segundos. No se detiene"], ["Señas", "Una radio encendida en el pecho"]],
    quien: ["BARK lo registró como tipo aparte porque no encaja: los huesos rotos detienen a cualquiera, y a este no. Hay más como él. Se reconocen por el paso: uno firme y otro arrastrado."],
    hojas: [
      { estado: "Subiendo", texto: ["Primero se oye la radio. Después los pasos."] },
      { desde: "1.2", estado: "Detenido en la escalera del quinto, 11:27", texto: ["Un chorro blanco en la cara y el fondo de un extintor. La radio rodó y siguió pidiendo reporte. Nadie la apagó."] }
    ],
    nota: "«Caseta uno, reporte». Nadie debería tener que oír eso dos veces.",
    ver: [["ramiro", "1.1"], ["elena", "1.2"]]
  },

  bata: {
    nombre: "El tipo se llama Bata Rota. Ella se llama Irene Paredes",
    ocupacion: "Investigadores del segundo piso",
    datos: [["Temperatura", "40.9 °C"], ["Fuerza", "Muy por encima de su tamaño"], ["Conducta", "Desgarra con las uñas. Casi no muerde"], ["Contagio", "Arañazo. Tarda más, pero llega"]],
    quien: ["Todos los que encontramos así trabajaban en los laboratorios. BARK cree que estuvieron expuestos a algo más que al virus. No sabe a qué, y eso en BARK es una respuesta larga."],
    hojas: [
      { estado: "Activa", texto: ["Guantes de nitrilo, lentes de seguridad y la bata hecha tiras, como si la hubieran jalado desde varios lados."] },
      { desde: "1.3", estado: "Una, encerrada en el cuarto frío del 203", texto: ["Le atravesó a Mateo un libro de Cálculo de lado a lado, como si fuera papel de china."] },
      { desde: "1.5", estado: "Encerrada. Escucha", texto: ["Dejó de golpear justo cuando Saúl empezó a cambiar. Se dio cuenta antes que nosotros."] }
    ],
    nota: "Los libros de Cálculo detienen una mordida. No detienen esto. Actualicé la recomendación.",
    ver: [["paredes", "1.3"], ["mateo", "1.2"]]
  },

  corredor: {
    nombre: "El del número que traen en el pecho",
    ocupacion: "Atletas de los Juegos Interuniversitarios",
    datos: [["Velocidad", "Más de 20 km/h, sin bajar el ritmo"], ["Temperatura", "41.4 °C"], ["Contagio", "Muy alto"], ["Señas", "Shorts, licras y el número prendido con alfileres"]],
    quien: ["Entrenaron toda la vida para no cansarse y ya no se cansan. Corren con los brazos bien puestos. Eso es lo que da miedo: que lo hacen bien."],
    hojas: [
      { estado: "Llegaron seis, por la reja de la avenida", texto: ["El estadio tenía miles de personas esa mañana. La transmisión se cortó a las 10:57."] },
      { desde: "1.6", estado: "Activos en la explanada", texto: ["Fueron directo hacia Vale. Ella se los llevó a todos hacia los talleres."] },
      { desde: "1.9", estado: "Activos. Dos siguieron al camión tres cuadras", texto: ["Golpeaban la lámina con las palmas, a la altura de las ventanas, sin perder el paso."] }
    ],
    nota: "No se corre más rápido que ellos. Vale sí, pero Vale no cuenta como recomendación.",
    ver: [["daniela", "1.6"], ["vale", "1.4"]]
  },

  gancho: {
    nombre: "Tomás Arriaga Nava, según la reconstrucción de BARK (72 %)",
    ocupacion: "Estudiante de Arquitectura. Le decían el alto de la cafetería",
    datos: [["Edad", "21 años"], ["Estatura", "1.94 m antes. Ahora no se deja medir"], ["Lengua", "Prensil, seis metros, termina en un anzuelo de hueso"], ["Fuerza", "Levanta a un adulto"], ["Conducta", "Caza desde arriba. No baja"]],
    quien: [
      "Cambiaba los focos de la cafetería sin escalera y doña Lety le pagaba con desayunos. Cuando empezó todo se subió al techo, porque era el único que alcanzaba. Fue una buena idea durante un rato.",
      "Estudiaba Arquitectura porque le gustaban los techos y las cornisas, los lugares desde donde una ciudad se entiende mejor. Era callado, de brazos largos, y siempre alcanzaba lo que otros no. Su sueño era diseñar una biblioteca con luz natural y rincones para esconderse a leer.",
      "Ya no bajó."
    ],
    hojas: [
      { estado: "En el techo de la cafetería", texto: ["No lo vio nadie. Ni Vale, que le tiró dos lápices a la sombra."] },
      { desde: "1.6", estado: "Activo. Se llevó a uno", texto: ["Fue al último de la fila. Siempre va al último."] },
      { desde: "1.9", estado: "Activo. Techo del edificio académico", texto: ["Se cambió de techo sin que ninguna cámara lo viera pasar. La segunda vez fue al de en medio. Está aprendiendo, o tenía prisa."] }
    ],
    nota: "Recomendación: caminar debajo de algo sólido. Una cornisa no cuenta.",
    ver: [["pablo", "1.6"], ["tono", "1.2"]]
  },

  crisol: {
    nombre: "Ignacio Bernal Téllez, el maestro Nacho, según la reconstrucción de BARK (66 %)",
    ocupacion: "Encargado de los talleres",
    datos: [["Edad", "58 años"], ["Estatura", "1.69 m"], ["Abdomen", "Hinchado, translúcido. Se ve lo que hierve adentro"], ["Ácido", "Como el del estómago, mucho más fuerte"], ["Alcance", "Por lo menos ocho metros"]],
    quien: [
      "Treinta años arreglando lo que los alumnos descomponían. Camisa de manga corta hasta en enero, y unos antiácidos que tomaba como dulces: los encontramos regados junto a la cortina del taller, en la última imagen de la cámara.",
      "Conocía cada herramienta por sonido. Paciencia para las máquinas y poca para las juntas. Guardaba tornillos en frascos etiquetados con letra de molde. Su sueño era jubilarse y poner un taller chiquito donde nadie le pidiera formatos.",
      "Creemos que se metió a la sombra a esconderse y fue ahí donde empezó a cambiar."
    ],
    hojas: [
      { estado: "En los talleres, del lado oscuro", texto: ["Nunca sale a la luz. Lo conocemos por lo que escupe."] },
      { desde: "1.7", estado: "Activo. Sin imagen", texto: ["Dejó acercarse al dron dos veces. A la tercera le derritió un rotor."] }
    ],
    nota: "Muestra tomada de la carcasa del dron. Atravesó el plástico en dos segundos.",
    ver: [["dron", "1.3"], ["mateo", "1.2"]]
  },

  eco: {
    nombre: "Abril Montes Quiroz, según la reconstrucción de BARK (61 %)",
    ocupacion: "Estudiante de Música. Ensayaba los sábados en los talleres porque ahí nadie se quejaba",
    datos: [["Edad", "18 años"], ["Estatura", "1.55 m"], ["Garganta", "Inflamada, como una bolsa"], ["Voz", "Ninguna propia"], ["Conducta", "Repite lo que oyó, idéntico, con la misma respiración"]],
    quien: [
      "Mochila negra, bajita, oído absoluto. Podía repetir una canción completa después de oírla una vez. Sus compañeros la ponían a imitar a los profesores.",
      "Lo hacía con cariño, sin burla cruel. Su sueño era cantar en un coro grande y perderse entre voces que sí la sostuvieran.",
      "Nadie del grupo la reconoció. La encontró BARK, comparando la altura y la mochila con las cámaras de las nueve de la mañana."
    ],
    hojas: [
      { estado: "En los talleres", texto: ["Las personas no gritan dos veces igual. Las grabaciones sí."] },
      { desde: "1.8", estado: "Activo. Usa una voz que conocemos", texto: ["Para imitar a alguien primero tuvo que oírlo. Para oírlo, tuvo que estar ahí adentro. Trato de no seguir esa cuenta."] },
      { desde: "1.9", estado: "Activo. Se quedó mirando cómo nos íbamos", texto: ["Llamó a más de cien con una voz de muchacho que no reconocí. Al final, con la misma boca, usó la otra."] }
    ],
    nota: "Clave del grupo: tocar tres veces y decir algo sarcástico. No sabe ser sarcástico.",
    ver: [["sofia", "1.2"], ["mateo", "1.2"]]
  },

  caminante: {
    nombre: "Eusebio Mora Santillán, según la reconstrucción de BARK (58 %)",
    ocupacion: "Mantenimiento. Turno de fin de semana, él solo",
    datos: [["Edad", "49 años"], ["Estatura", "1.73 m"], ["Nube", "Amarilla, pesada, se queda abajo"], ["Transformación", "En segundos. Es la más rápida registrada"], ["Conducta", "Camina. Nada más camina"]],
    quien: [
      "Era el «mantenimiento» que nunca venía a apretar las butacas. No venía porque era uno solo para seis edificios. Camina lento, como quien cargó cosas pesadas toda la vida.",
      "Conocía llaves, ductos y jardineras mejor que muchos profesores su propio salón. Su sueño era que un sábado no se descompusiera nada y poder sentarse a la sombra sin que lo llamaran.",
      "Tosía desde hacía años, por los solventes. BARK encontró dos solicitudes de cubrebocas a su nombre. Ninguna tiene respuesta."
    ],
    hojas: [
      { estado: "Entre los demás. Cuesta distinguirlo", texto: ["No corre ni voltea. Por eso nadie lo apartó en las cámaras."] },
      { desde: "1.9", estado: "Activo. Jardinera de la explanada", texto: ["La nube flotaba sobre el pasto. Brenda y Lalo se metieron sin verla. Entraron tosiendo y salieron siendo otra cosa."] }
    ],
    nota: "Recomendación: si el aire se pone amarillo, no respirar. Sé que no es una recomendación fácil.",
    ver: [["brenda", "1.2"], ["lalo", "1.2"]]
  }
};
