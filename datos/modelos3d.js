// Catálogo del Taller 3D (generado)
window.DC_MODELOS3D = [
{
"id": "aranoide",
"familia": "aranoide",
"grupo": "maquinas",
"nombre": "Arañoide V1",
"version": "Con pinzas",
"aparece": "1.6",
"archivo": "modelos/aranoide.glb",
"zoom": 0.95,
"inicial": "caminar",
"velocidades": {
"caminar": 1.7,
"cojear": 0.7
},
"nombres": {
"caminar": "Caminar",
"cojear": "Cojear (arrastra la pata)",
"reposo": "Reposo",
"estocadas": "Estocadas",
"pisoton": "Pisotón",
"barrido": "Barrido"
},
"ficha": [
[
"Patas",
"8, articuladas en 4 tramos"
],
[
"Control",
"BARK 3.9"
],
[
"Origen",
"Robot agrícola"
]
],
"texto": "Lo diseñé para caminar entre surcos sin pisar una sola mata. Al cojear, la trasera izquierda ya no se mueve: la arrastra."
},
{
"id": "aranoide_guadanas",
"familia": "aranoide",
"grupo": "maquinas",
"nombre": "Arañoide V1",
"version": "Con las guadañas",
"aparece": "1.6",
"archivo": "modelos/aranoide_guadanas.glb",
"zoom": 0.95,
"inicial": "guadanas_tajos",
"velocidades": {
"caminar": 1.7,
"cojear": 0.7
},
"nombres": {
"caminar": "Caminar",
"cojear": "Cojear",
"reposo": "Reposo",
"estocadas": "Estocadas",
"pisoton": "Pisotón",
"barrido": "Barrido",
"guadanas_tajos": "Guadañas: tajos",
"guadanas_barrido": "Guadañas: barrido",
"guadanas_frenesi": "Guadañas: frenesí"
},
"ficha": [
[
"Armas",
"Dos guadañas encadenadas"
],
[
"Control",
"BARK 3.9"
]
],
"texto": "Dos guadañas encadenadas a las patas delanteras, como en el 1.6. Camina con las otras seis y las de enfrente siempre van en guardia."
},
{
"id": "autobus_blindado",
"familia": "autobus",
"grupo": "maquinas",
"nombre": "Autobús blindado",
"version": "Antes de escapar",
"aparece": "1.9",
"archivo": "modelos/autobus_blindado.glb",
"zoom": 0.92,
"inicial": "avanzar",
"velocidades": {
"avanzar": 3.3,
"maxima_marcha": 9.8
},
"nombres": {
"motor_apagado": "Motor apagado",
"motor_encendido": "Motor encendido",
"avanzar": "Avanzar",
"maxima_marcha": "Máxima marcha",
"abrir_puerta": "Abrir la puerta"
},
"ficha": [
[
"Conductor",
"Arañoide V1"
],
[
"Pasajeros",
"21"
],
[
"Blindaje",
"Puertas de coche y cadena"
]
],
"texto": "Autobús escolar fortificado: puertas de coche soldadas en varios colores, mallas en las ventanas, cadenas tensadas y una pala quitanieves de fierro oxidado. Arriba, en la canastilla, lo poco que juntaron."
},
{
"id": "autobus_atacado",
"familia": "autobus",
"grupo": "maquinas",
"nombre": "Autobús blindado",
"version": "Después del asalto",
"aparece": "1.9",
"archivo": "modelos/autobus_atacado.glb",
"zoom": 0.92,
"inicial": "balanceo",
"velocidades": {
"avanzar": 3.3,
"maxima_marcha": 9.8
},
"nombres": {
"motor_apagado": "Motor apagado",
"motor_encendido": "Motor encendido",
"avanzar": "Avanzar",
"maxima_marcha": "Máxima marcha",
"abrir_puerta": "Abrir la puerta",
"balanceo": "Puerta y cadena colgando"
},
"ficha": [
[
"Conductor",
"Arañoide V1"
],
[
"Pasajeros",
"21"
],
[
"Blindaje",
"Puertas de coche y cadena"
]
],
"texto": "El mismo autobús tras abrirse paso por la reja: lámina abollada y quemada, puertas arrancadas y una colgando, cadenas rotas, el parabrisas estrellado y biomasa oscura con huellas de manos sobre la pintura amarilla."
},
{
"id": "josh_1",
"familia": "josh",
"grupo": "humanos",
"nombre": "Josh",
"version": "1.1 · El tubo",
"aparece": "1.1",
"archivo": "modelos/personajes/josh_1.glb",
"inicial": "reposo",
"zoom": 1.12,
"velocidades": {
"caminar": 1.3,
"trotar": 2.6,
"correr": 3.3
},
"nombres": {
"reposo": "Reposo",
"caminar": "Caminar",
"trotar": "Trotar",
"correr": "Correr",
"ataque": "Golpe con el tubo",
"ataque_2": "Revés",
"especial": "Tocar el auricular",
"contar": "Contar con la mirada",
"respirar": "Respirar contando cuatro"
},
"ficha": [
[
"Momento",
"1.1 · El tubo"
],
[
"Edad",
"20 años"
],
[
"Estatura",
"1.78 m"
],
[
"Arma",
"Tubo de acero"
],
[
"Habilidad en el juego",
"BARK le avisa por el auricular de dónde viene el siguiente infectado"
]
],
"texto": "Medio metro de tubo de acero que le arrancó a la butaca que bailaba mucho. Se toca el auricular cuando BARK le habla."
},
{
"id": "josh_2",
"familia": "josh",
"grupo": "humanos",
"nombre": "Josh",
"version": "1.2 · Guillotina y tubo",
"aparece": "1.2",
"archivo": "modelos/personajes/josh_2.glb",
"inicial": "reposo",
"zoom": 1.12,
"velocidades": {
"caminar": 1.3,
"trotar": 2.6,
"correr": 3.3
},
"nombres": {
"reposo": "Reposo",
"caminar": "Caminar",
"trotar": "Trotar",
"correr": "Correr",
"ataque": "Tajo de guillotina",
"ataque_2": "Empujón y remate",
"especial": "Tocar el auricular",
"contar": "Contar con la mirada",
"respirar": "Respirar contando cuatro"
},
"ficha": [
[
"Momento",
"1.2 · Guillotina y tubo"
],
[
"Edad",
"20 años"
],
[
"Estatura",
"1.78 m"
],
[
"Arma",
"Hoja de guillotina con mango de cinta y Tubo de acero"
],
[
"Habilidad en el juego",
"BARK le avisa por el auricular de dónde viene el siguiente infectado"
]
],
"texto": "El tubo en la izquierda para empujar, la hoja de la guillotina en la derecha para terminar. Diecisiete vueltas de cinta en el mango."
},
{
"id": "josh_3",
"familia": "josh",
"grupo": "humanos",
"nombre": "Josh",
"version": "1.3 · Placa y brazos de libros",
"aparece": "1.3",
"archivo": "modelos/personajes/josh_3.glb",
"inicial": "reposo",
"zoom": 1.12,
"velocidades": {
"caminar": 1.3,
"trotar": 2.6,
"correr": 3.3
},
"nombres": {
"reposo": "Reposo",
"caminar": "Caminar",
"trotar": "Trotar",
"correr": "Correr",
"ataque": "Tajo de guillotina",
"ataque_2": "Empujón y remate",
"especial": "Tocar el auricular",
"contar": "Contar con la mirada",
"respirar": "Respirar contando cuatro"
},
"ficha": [
[
"Momento",
"1.3 · Brazos de libros"
],
[
"Edad",
"20 años"
],
[
"Estatura",
"1.78 m"
],
[
"Arma",
"Hoja de guillotina con mango de cinta y Tubo de acero"
],
[
"Habilidad en el juego",
"BARK le avisa por el auricular de dónde viene el siguiente infectado"
]
],
"texto": "Libros de Cálculo enrollados en los antebrazos con cinta de aislar y la placa de polietileno con las cuatro rayas de las uñas de la explanada."
},
{
"id": "vale_1",
"familia": "vale",
"grupo": "humanos",
"nombre": "Vale",
"version": "1.4 · Uniforme de entrenamiento",
"aparece": "1.4",
"archivo": "modelos/personajes/vale_1.glb",
"inicial": "reposo",
"zoom": 1.12,
"velocidades": {
"caminar": 1.3,
"trotar": 2.6,
"correr": 3.6
},
"nombres": {
"reposo": "Reposo",
"caminar": "Caminar",
"trotar": "Trotar",
"correr": "Correr",
"ataque": "Patada frontal",
"ataque_2": "Patada lateral",
"saltar": "Brincar la banca",
"cansada": "Cansada"
},
"ficha": [
[
"Momento",
"1.4 · Uniforme de entrenamiento"
],
[
"Edad",
"19 años"
],
[
"Estatura",
"1.72 m"
],
[
"Arma",
"Sus manos"
],
[
"Habilidad en el juego",
"La más rápida del grupo; con la ballesta tira lápices a distancia"
]
],
"texto": "Uniforme de entrenamiento y la coleta larga. Cuarenta y tres zancadas en los cien metros; si son cuarenta y cuatro, algo salió mal."
},
{
"id": "vale_2",
"familia": "vale",
"grupo": "humanos",
"nombre": "Vale",
"version": "1.6 · Ballesta, placa y varillas",
"aparece": "1.6",
"archivo": "modelos/personajes/vale_2.glb",
"inicial": "reposo",
"zoom": 1.12,
"velocidades": {
"caminar": 1.3,
"trotar": 2.6,
"correr": 3.6
},
"nombres": {
"reposo": "Reposo",
"caminar": "Caminar",
"trotar": "Trotar",
"correr": "Correr",
"ataque": "Disparar la ballesta",
"ataque_2": "Patada lateral",
"recargar": "Recargar la ballesta"
},
"ficha": [
[
"Momento",
"1.6 · Ballesta y lápices"
],
[
"Edad",
"19 años"
],
[
"Estatura",
"1.72 m"
],
[
"Arma",
"Ballesta plegable con lápices"
],
[
"Habilidad en el juego",
"La más rápida del grupo; con la ballesta tira lápices a distancia"
]
],
"texto": "La ballesta de Josh, lápices sin punta en la bolsa, nueve varillas de soldadura a la espalda y la quinta placa bien apretada."
},
{
"id": "elena_1",
"familia": "elena",
"grupo": "humanos",
"nombre": "Elena",
"version": "1.2 · Extintor y llaves",
"aparece": "1.2",
"archivo": "modelos/personajes/elena_1.glb",
"inicial": "reposo",
"zoom": 1.12,
"velocidades": {
"caminar": 1.3,
"trotar": 2.6,
"correr": 3.3
},
"nombres": {
"reposo": "Tachar nombres de la lista",
"caminar": "Caminar",
"trotar": "Trotar",
"correr": "Correr",
"ataque": "Chorro de extintor",
"ataque_2": "Golpe con el extintor",
"llaves": "Probar llaves"
},
"ficha": [
[
"Momento",
"1.2 · Extintor y llaves"
],
[
"Edad",
"20 años"
],
[
"Estatura",
"1.68 m"
],
[
"Arma",
"Extintor de 4.5 kg"
],
[
"Habilidad en el juego",
"Sus llaves maestras abren puertas cerradas; el extintor ciega a los infectados"
]
],
"texto": "El extintor rojo de cuatro kilos y medio, el llavero de llaves maestras y la lista de asistencia doblada en la chamarra."
},
{
"id": "elena_2",
"familia": "elena",
"grupo": "humanos",
"nombre": "Elena",
"version": "1.3 · Placa y libros",
"aparece": "1.3",
"archivo": "modelos/personajes/elena_2.glb",
"inicial": "reposo",
"zoom": 1.12,
"velocidades": {
"caminar": 1.3,
"trotar": 2.6,
"correr": 3.3
},
"nombres": {
"reposo": "Tachar nombres de la lista",
"caminar": "Caminar",
"trotar": "Trotar",
"correr": "Correr",
"ataque": "Chorro de extintor",
"ataque_2": "Golpe con el extintor",
"llaves": "Probar llaves"
},
"ficha": [
[
"Momento",
"1.3 · Brazos de libros"
],
[
"Edad",
"20 años"
],
[
"Estatura",
"1.68 m"
],
[
"Arma",
"Extintor de 4.5 kg"
],
[
"Habilidad en el juego",
"Sus llaves maestras abren puertas cerradas; el extintor ciega a los infectados"
]
],
"texto": "Placa al pecho y libros en los antebrazos con cinta canela."
},
{
"id": "elena_3",
"familia": "elena",
"grupo": "humanos",
"nombre": "Elena",
"version": "1.6 · Machete y extintor al hombro",
"aparece": "1.6",
"archivo": "modelos/personajes/elena_3.glb",
"inicial": "reposo",
"zoom": 1.12,
"velocidades": {
"caminar": 1.3,
"trotar": 2.6,
"correr": 3.3
},
"nombres": {
"reposo": "Tachar nombres de la lista",
"caminar": "Caminar",
"trotar": "Trotar",
"correr": "Correr",
"ataque": "Tajo de machete",
"ataque_2": "Revés con el machete",
"llaves": "Probar llaves"
},
"ficha": [
[
"Momento",
"1.3 · Brazos de libros"
],
[
"Edad",
"20 años"
],
[
"Estatura",
"1.68 m"
],
[
"Arma",
"Extintor de 4.5 kg"
],
[
"Habilidad en el juego",
"Sus llaves maestras abren puertas cerradas; el extintor ciega a los infectados"
]
],
"texto": "Machete de monte con la etiqueta del precio y el extintor colgado al hombro con una correa de mochila."
},
{
"id": "mateo_1",
"familia": "mateo",
"grupo": "humanos",
"nombre": "Mateo",
"version": "1.2 · El boxeador",
"aparece": "1.2",
"archivo": "modelos/personajes/mateo_1.glb",
"inicial": "reposo",
"zoom": 1.12,
"velocidades": {
"caminar": 1.3,
"trotar": 2.6,
"correr": 3.3
},
"nombres": {
"reposo": "Brazos cruzados",
"caminar": "Caminar",
"trotar": "Trotar",
"correr": "Correr",
"ataque": "Jab, recto y gancho",
"ataque_2": "Embestida con el hombro",
"agitado": "Agitado"
},
"ficha": [
[
"Momento",
"1.2 · El boxeador"
],
[
"Edad",
"21 años"
],
[
"Estatura",
"1.96 m"
],
[
"Arma",
"Sus manos"
],
[
"Habilidad en el juego",
"El muro: aguanta golpes y tumba infectados con el hombro"
]
],
"texto": "Uno noventa y seis, las manos vendadas para entrenar y la sudadera de box rota en un hombro. Cruza los brazos y respira como si hubiera cargado el edificio."
},
{
"id": "mateo_2",
"familia": "mateo",
"grupo": "humanos",
"nombre": "Mateo",
"version": "1.3 · Placa y libros con vendas",
"aparece": "1.3",
"archivo": "modelos/personajes/mateo_2.glb",
"inicial": "reposo",
"zoom": 1.12,
"velocidades": {
"caminar": 1.3,
"trotar": 2.6,
"correr": 3.3
},
"nombres": {
"reposo": "Brazos cruzados",
"caminar": "Caminar",
"trotar": "Trotar",
"correr": "Correr",
"ataque": "Jab, recto y gancho",
"ataque_2": "Embestida con el hombro",
"agitado": "Agitado"
},
"ficha": [
[
"Momento",
"1.3 · Libros y vendas"
],
[
"Edad",
"21 años"
],
[
"Estatura",
"1.96 m"
],
[
"Arma",
"Sus manos"
],
[
"Habilidad en el juego",
"El muro: aguanta golpes y tumba infectados con el hombro"
]
],
"texto": "Dos libros en los antebrazos, apretados con sus propias vendas, y la placa que él mismo le ajustó a Sofía con cuidado."
},
{
"id": "mateo_3",
"familia": "mateo",
"grupo": "humanos",
"nombre": "Mateo",
"version": "1.7 · La barreta",
"aparece": "1.7",
"archivo": "modelos/personajes/mateo_3.glb",
"inicial": "reposo",
"zoom": 1.12,
"velocidades": {
"caminar": 1.3,
"trotar": 2.6,
"correr": 3.3
},
"nombres": {
"reposo": "Reposo con la barreta",
"caminar": "Caminar",
"trotar": "Trotar",
"correr": "Correr",
"ataque": "Barretazo a dos manos",
"ataque_2": "Embestida con el hombro",
"agitado": "Agitado"
},
"ficha": [
[
"Momento",
"1.7 · El arañazo"
],
[
"Edad",
"21 años"
],
[
"Estatura",
"1.96 m"
],
[
"Arma",
"Sus manos"
],
[
"Habilidad en el juego",
"El muro: aguanta golpes y tumba infectados con el hombro"
]
],
"texto": "La barreta en la derecha. La izquierda pegada al estómago: el libro abierto en canal y, debajo, el arañazo que no dejó ver."
},
{
"id": "mateo_entre",
"familia": "mateo",
"grupo": "humanos",
"nombre": "Mateo",
"version": "Archivo sellado",
"aparece": "extra",
"secreto": true,
"archivo": null,
"inicial": "reposo",
"nombres": {},
"ficha": [
[
"Edad",
"21 años"
],
[
"Estatura",
"1.96 m"
]
],
"texto": ""
},
{
"id": "sofia_1",
"familia": "sofia",
"grupo": "humanos",
"nombre": "Sofía",
"version": "1.2 · La prodigio",
"aparece": "1.2",
"archivo": "modelos/personajes/sofia_1.glb",
"inicial": "reposo",
"zoom": 1.12,
"velocidades": {
"caminar": 1.3,
"trotar": 2.6,
"correr": 3.3
},
"nombres": {
"reposo": "Reposo",
"caminar": "Caminar",
"trotar": "Trotar",
"correr": "Correr",
"ataque": "Golpe con el botiquín",
"ataque_2": "Revés",
"especial": "Mirar el reloj",
"atender": "Atender a un herido"
},
"ficha": [
[
"Momento",
"1.2 · La prodigio"
],
[
"Edad",
"19 años"
],
[
"Estatura",
"1.66 m"
],
[
"Arma",
"Botiquín"
],
[
"Habilidad en el juego",
"Cura al grupo con el botiquín y anota la hora de todo"
]
],
"texto": "El botiquín, la libreta roja de letra apretada y un reloj de manecillas demasiado grande para su muñeca."
},
{
"id": "sofia_2",
"familia": "sofia",
"grupo": "humanos",
"nombre": "Sofía",
"version": "1.5 · Bata, placa y jeringa",
"aparece": "1.5",
"archivo": "modelos/personajes/sofia_2.glb",
"inicial": "reposo",
"zoom": 1.12,
"velocidades": {
"caminar": 1.3,
"trotar": 2.6,
"correr": 3.3
},
"nombres": {
"reposo": "Reposo",
"caminar": "Caminar",
"trotar": "Trotar",
"correr": "Correr",
"ataque": "Jeringa",
"ataque_2": "Golpe con el botiquín",
"especial": "Mirar el reloj",
"atender": "Atender a un herido"
},
"ficha": [
[
"Momento",
"1.5 · Bata de laboratorio"
],
[
"Edad",
"19 años"
],
[
"Estatura",
"1.66 m"
],
[
"Arma",
"Jeringa"
],
[
"Habilidad en el juego",
"Cura al grupo con el botiquín y anota la hora de todo"
]
],
"texto": "Bata, pantalón quirúrgico, la placa y una jeringa contra la luz. El botiquín en la otra mano."
},
{
"id": "sofia_entre",
"familia": "sofia",
"grupo": "humanos",
"nombre": "Sofía",
"version": "Archivo sellado",
"aparece": "extra",
"secreto": true,
"archivo": null,
"inicial": "reposo",
"nombres": {},
"ficha": [
[
"Edad",
"19 años"
],
[
"Estatura",
"1.66 m"
]
],
"texto": ""
},
{
"id": "ivan_0",
"familia": "ivan",
"grupo": "humanos",
"nombre": "Iván",
"version": "1.1 · El que nunca hablaba",
"aparece": "1.1",
"archivo": "modelos/personajes/ivan_0.glb",
"inicial": "reposo",
"zoom": 1.12,
"velocidades": {
"caminar": 1.3,
"trotar": 2.6,
"correr": 3.3
},
"nombres": {
"reposo": "Reposo",
"caminar": "Caminar",
"trotar": "Trotar",
"correr": "Correr",
"ataque": "Empujón",
"ataque_2": "Embestida",
"aguantar": "Aguantar la puerta"
},
"ficha": [
[
"Momento",
"1.1 · El que nunca hablaba"
],
[
"Edad",
"19 años"
],
[
"Estatura",
"1.76 m"
],
[
"Arma",
"Sus manos"
],
[
"Habilidad en el juego",
"Callado: se acerca sin que lo oigan"
]
],
"texto": "El de la primera fila. Seis sábados y nadie le había oído la voz, hasta que gritó que cerraran la puerta."
},
{
"id": "ivan_1",
"familia": "ivan",
"grupo": "humanos",
"nombre": "Iván",
"version": "1.2 · La mordida",
"aparece": "1.2",
"archivo": "modelos/personajes/ivan_1.glb",
"inicial": "reposo",
"zoom": 1.12,
"velocidades": {
"caminar": 1.3,
"trotar": 2.6,
"correr": 3.3
},
"nombres": {
"reposo": "Muñecas amarradas",
"caminar": "Caminar",
"trotar": "Trotar",
"correr": "Correr",
"ataque": "Empujón",
"ataque_2": "Embestida",
"fiebre": "Fiebre"
},
"ficha": [
[
"Momento",
"1.1 · La mordida"
],
[
"Edad",
"19 años"
],
[
"Estatura",
"1.76 m"
],
[
"Arma",
"Sus manos"
],
[
"Habilidad en el juego",
"Callado: se acerca sin que lo oigan"
]
],
"texto": "La mordida de las 11:24 en el antebrazo y las muñecas amarradas, por si acaso. Él mismo extendió los brazos."
},
{
"id": "ivan_2",
"familia": "ivan",
"grupo": "humanos",
"nombre": "Iván",
"version": "1.9 · Gris como un vampiro",
"aparece": "1.6",
"archivo": "modelos/personajes/ivan_2.glb",
"inicial": "reposo",
"zoom": 1.12,
"velocidades": {
"caminar": 1.3,
"trotar": 2.6,
"correr": 3.3
},
"nombres": {
"reposo": "Reposo",
"caminar": "Caminar",
"trotar": "Trotar",
"correr": "Correr",
"ataque": "Hachazo",
"ataque_2": "Revés con el hacha"
},
"ficha": [
[
"Momento",
"1.9 · Gris como un vampiro"
],
[
"Edad",
"19 años"
],
[
"Estatura",
"1.76 m"
],
[
"Arma",
"Hacha"
],
[
"Habilidad en el juego",
"Callado: se acerca sin que lo oigan"
]
],
"texto": ""
},
{
"id": "fernanda_1",
"familia": "fernanda",
"grupo": "humanos",
"nombre": "Fernanda",
"version": "1.2 · La sudadera grande",
"aparece": "1.2",
"archivo": "modelos/personajes/fernanda_1.glb",
"inicial": "reposo",
"zoom": 1.12,
"velocidades": {
"caminar": 1.3,
"trotar": 2.6,
"correr": 3.3
},
"nombres": {
"reposo": "Reposo",
"caminar": "Caminar",
"trotar": "Trotar",
"correr": "Correr",
"ataque": "Picar",
"ataque_2": "Empujón",
"esquina": "Encogida en la esquina"
},
"ficha": [
[
"Momento",
"1.2 · La sudadera grande"
],
[
"Edad",
"18 años"
],
[
"Estatura",
"1.65 m"
],
[
"Arma",
"Sus manos"
],
[
"Habilidad en el juego",
"Ataca rápido con el cuchillo, aunque no sabe usarlo"
]
],
"texto": ""
},
{
"id": "fernanda_2",
"familia": "fernanda",
"grupo": "humanos",
"nombre": "Fernanda",
"version": "1.9 · El cuchillo",
"aparece": "1.9",
"archivo": "modelos/personajes/fernanda_2.glb",
"inicial": "reposo",
"zoom": 1.12,
"velocidades": {
"caminar": 1.3,
"trotar": 2.6,
"correr": 3.3
},
"nombres": {
"reposo": "Reposo",
"caminar": "Caminar",
"trotar": "Trotar",
"correr": "Correr",
"ataque": "Estocada con el cuchillo",
"ataque_2": "Empujón"
},
"ficha": [
[
"Momento",
"1.9 · Arremangada"
],
[
"Edad",
"18 años"
],
[
"Estatura",
"1.65 m"
],
[
"Arma",
"Sus manos"
],
[
"Habilidad en el juego",
"Ataca rápido con el cuchillo, aunque no sabe usarlo"
]
],
"texto": "Arremangada, con el cuchillo cebollero que Josh le dio con el mango por delante. Le tiembla, pero no lo baja."
},
{
"id": "mauricio",
"familia": "mauricio",
"grupo": "humanos",
"nombre": "Mauricio",
"version": "1.1 · La gorra hecha bolita",
"aparece": "1.1",
"archivo": "modelos/personajes/mauricio.glb",
"inicial": "reposo",
"zoom": 1.12,
"velocidades": {
"caminar": 1.3,
"trotar": 2.6,
"correr": 3.3
},
"nombres": {
"reposo": "Estrujar la gorra",
"caminar": "Caminar",
"trotar": "Trotar",
"correr": "Correr",
"ataque": "Empujón",
"ataque_2": "Gorrazo",
"hablar": "Hablar rápido"
},
"ficha": [
[
"Momento",
"1.1 · La gorra hecha bolita"
],
[
"Edad",
"19 años"
],
[
"Estatura",
"1.80 m"
],
[
"Arma",
"Sus manos"
]
],
"texto": "Hermano de Fernanda. La gorra que siempre trae al revés la tiene hecha bolita en la mano, y habla rápido, como si mientras más se supiera de ella, más segura fuera a estar."
},
{
"id": "zet",
"familia": "zet",
"grupo": "humanos",
"nombre": "Zet",
"version": "1.9 · El conserje",
"aparece": "1.9",
"archivo": "modelos/personajes/zet.glb",
"inicial": "reposo",
"zoom": 1.12,
"velocidades": {
"caminar": 1.1,
"trotar": 2.5,
"correr": 3.3
},
"nombres": {
"reposo": "Reposo",
"caminar": "Caminar",
"trotar": "Trotar",
"correr": "Correr",
"ataque": "Trapeador",
"ataque_2": "Empujón"
},
"ficha": [
[
"Momento",
"1.9 · El conserje"
],
[
"Arma",
"Trapeador"
],
[
"Habilidad en el juego",
"Conoce cada cuarto de limpieza; el trapeador mantiene lejos a los infectados"
]
],
"texto": ""
},
{
"id": "saul_1",
"familia": "saul",
"grupo": "humanos",
"nombre": "Saúl",
"version": "1.2 · Con la capucha puesta",
"aparece": "1.2",
"archivo": "modelos/personajes/saul_1.glb",
"inicial": "reposo",
"zoom": 1.12,
"velocidades": {
"caminar": 1.3,
"trotar": 2.6,
"correr": 3.3
},
"nombres": {
"contagio": "Contagio",
"reposo": "Reposo",
"caminar": "Caminar",
"trotar": "Trotar",
"correr": "Correr",
"ataque": "Empujón",
"ataque_2": "Embestida",
"hombro": "Taparse el hombro"
},
"ficha": [
[
"Momento",
"1.2 · Con la capucha puesta"
],
[
"Edad",
"20 años"
],
[
"Estatura",
"1.77 m"
],
[
"Arma",
"Sus manos"
]
],
"texto": "Flaco, con la capucha puesta aunque hacía calor y las muñecas vendadas. El arañazo lo alcanzó en el 407.",
"infectado": "saul_2",
"contagio": "No lo mordieron: lo arañaron en el baño del tercer piso. Sofía le puso la dosis «1». Durante un minuto respiró mejor, y con él todo el laboratorio. Al segundo minuto empezó a temblar.",
"fases": {
"contagio": [
[
0,
"Un arañazo"
],
[
0.13,
"La dosis «1»"
],
[
0.215,
"Un minuto de alivio"
],
[
0.42,
"Al segundo minuto",
1
],
[
0.76,
"Convulsiones"
],
[
0.925,
"Muerte clínica"
]
],
"avance": [
[
0,
0.04
],
[
0.17,
0.2
],
[
0.42,
0.22
],
[
0.9,
1.12
]
]
}
},
{
"id": "saul_2",
"familia": "saul",
"grupo": "humanos",
"nombre": "Saúl",
"version": "1.5 · Transformado",
"aparece": "1.5",
"archivo": "modelos/personajes/saul_2.glb",
"inicial": "reposo",
"zoom": 1.12,
"velocidades": {
"caminar": 1.0,
"trotar": 2.45,
"correr": 3.3
},
"nombres": {
"reposo": "Reposo",
"caminar": "Caminar",
"trotar": "Trotar",
"correr": "Correr",
"ataque": "Zarpazo",
"ataque_2": "Mordida",
"golpe": "Recibir un golpe",
"morir": "Caer"
},
"ficha": [
[
"Momento",
"1.5 · Transformado"
],
[
"Edad",
"20 años"
],
[
"Estatura",
"1.77 m"
],
[
"Arma",
"Garras"
]
],
"texto": "Flaco, con la capucha puesta aunque hacía calor y las muñecas vendadas. El arañazo lo alcanzó en el 407."
},
{
"id": "camila_1",
"familia": "camila",
"grupo": "humanos",
"nombre": "Camila",
"version": "1.1 · La del 503",
"aparece": "1.1",
"archivo": "modelos/personajes/camila_1.glb",
"inicial": "reposo",
"zoom": 1.12,
"velocidades": {
"caminar": 1.3,
"trotar": 2.6,
"correr": 3.3
},
"nombres": {
"contagio": "Contagio",
"reposo": "Al teléfono",
"caminar": "Caminar",
"trotar": "Trotar",
"correr": "Correr",
"ataque": "Empujón",
"ataque_2": "Manotazo",
"lentes": "Acomodarse los lentes"
},
"ficha": [
[
"Momento",
"1.1 · La del 503"
],
[
"Edad",
"19 años"
],
[
"Estatura",
"1.67 m"
],
[
"Arma",
"Sus manos"
]
],
"texto": "La del asiento de junto en el 503: lentes redondos, cabello largo y negro, un celular con funda llena de stickers de gatos.",
"infectado": "camila_2",
"contagio": "La última en salir del 503. Estaba en el marco de la puerta, con el celular en la mano, cuando adentro se cayó una silla.",
"fases": {
"contagio": [
[
0,
"La última en salir"
],
[
0.065,
"Se cae una silla"
],
[
0.122,
"La mordida"
],
[
0.42,
"Mareo"
],
[
0.54,
"Fiebre"
],
[
0.76,
"Convulsiones"
],
[
0.925,
"Muerte clínica"
]
],
"despertar": [
[
0,
"Muerte clínica"
],
[
0.12,
"Algo se mueve"
],
[
0.31,
"Se levanta"
],
[
0.66,
"¿Quién llama?"
],
[
0.82,
"Despierta"
]
]
}
},
{
"id": "camila_2",
"familia": "camila",
"grupo": "humanos",
"nombre": "Camila",
"version": "1.4 · Infectada",
"aparece": "1.4",
"archivo": "modelos/personajes/camila_2.glb",
"inicial": "reposo",
"zoom": 1.12,
"velocidades": {
"caminar": 1.0,
"trotar": 2.45,
"correr": 3.3
},
"nombres": {
"reposo": "Reposo",
"caminar": "Caminar",
"trotar": "Trotar",
"correr": "Correr",
"ataque": "Zarpazo",
"ataque_2": "Mordida",
"golpe": "Recibir un golpe",
"morir": "Caer"
},
"ficha": [
[
"Momento",
"1.4 · Infectada"
],
[
"Edad",
"19 años"
],
[
"Estatura",
"1.67 m"
],
[
"Arma",
"Garras"
]
],
"texto": "La del asiento de junto en el 503: lentes redondos, cabello largo y negro, un celular con funda llena de stickers de gatos."
},
{
"id": "ortega_1",
"familia": "ortega",
"grupo": "humanos",
"nombre": "Profesor Ortega",
"version": "1.1 · Ecuaciones Diferenciales",
"aparece": "1.1",
"archivo": "modelos/personajes/ortega_1.glb",
"inicial": "reposo",
"zoom": 1.12,
"velocidades": {
"caminar": 1.3,
"trotar": 2.6,
"correr": 3.3
},
"nombres": {
"contagio": "Contagio",
"reposo": "Reposo",
"caminar": "Caminar",
"trotar": "Trotar",
"correr": "Correr",
"ataque": "Empujón",
"ataque_2": "Manotazo",
"pizarron": "Escribir en el pizarrón"
},
"ficha": [
[
"Momento",
"1.1 · Ecuaciones Diferenciales"
],
[
"Edad",
"56 años"
],
[
"Arma",
"Sus manos"
]
],
"texto": "Ecuaciones Diferenciales los sábados. Calvo de la coronilla, lentes que se sube a la frente y la teoría de que todo se entiende con suficientes flechas.",
"infectado": "ortega_2",
"contagio": "Le abrió la puerta a un alumno suyo y alcanzó a decir su nombre. Lo primero que volvió a moverse fueron los dedos de su mano derecha, abriéndose y cerrándose despacio.",
"fases": {
"contagio": [
[
0,
"Abre la puerta"
],
[
0.06,
"Lo reconoce"
],
[
0.115,
"La mordida"
],
[
0.42,
"Mareo"
],
[
0.54,
"Fiebre"
],
[
0.76,
"Convulsiones"
],
[
0.925,
"Muerte clínica"
]
],
"despertar": [
[
0,
"Muerte clínica"
],
[
0.03,
"Se mueven los dedos"
],
[
0.36,
"Se levanta"
],
[
0.7,
"La última flecha"
],
[
0.82,
"Despierta"
]
]
}
},
{
"id": "ortega_2",
"familia": "ortega",
"grupo": "humanos",
"nombre": "Profesor Ortega",
"version": "1.1 · Se levantó",
"aparece": "1.1",
"archivo": "modelos/personajes/ortega_2.glb",
"inicial": "reposo",
"zoom": 1.12,
"velocidades": {
"caminar": 1.0,
"trotar": 2.45,
"correr": 3.3
},
"nombres": {
"reposo": "Reposo",
"caminar": "Caminar",
"trotar": "Trotar",
"correr": "Correr",
"ataque": "Zarpazo",
"ataque_2": "Mordida",
"golpe": "Recibir un golpe",
"morir": "Caer"
},
"ficha": [
[
"Momento",
"1.1 · Se levantó"
],
[
"Edad",
"56 años"
],
[
"Arma",
"Garras"
]
],
"texto": "Ecuaciones Diferenciales los sábados. Calvo de la coronilla, lentes que se sube a la frente y la teoría de que todo se entiende con suficientes flechas."
},
{
"id": "estudiante",
"familia": "estudiante",
"grupo": "humanos",
"nombre": "Estudiante",
"version": "Base del Armario",
"aparece": "",
"archivo": "modelos/personajes/estudiante.glb",
"inicial": "reposo",
"zoom": 1.12,
"velocidades": {
"caminar": 1.3,
"trotar": 2.6,
"correr": 3.3
},
"nombres": {
"reposo": "Reposo",
"caminar": "Caminar",
"trotar": "Trotar",
"correr": "Correr",
"ataque": "Golpe con el tubo",
"ataque_2": "Revés"
},
"ficha": [
[
"Momento",
"Base del Armario"
],
[
"Arma",
"Tubo de acero"
]
],
"texto": "El estudiante base del juego: el que cada jugador viste a su manera en el Armario del Búnker."
},
{
"id": "comun",
"familia": "comun",
"grupo": "infectados",
"nombre": "Infectado común",
"version": "Diego, el primero",
"aparece": "prologo",
"archivo": "modelos/personajes/comun.glb",
"inicial": "reposo",
"zoom": 1.12,
"velocidades": {
"caminar": 1.0,
"trotar": 2.45,
"correr": 3.3
},
"nombres": {
"reposo": "Reposo",
"caminar": "Caminar",
"trotar": "Trotar",
"correr": "Correr",
"ataque": "Zarpazo",
"ataque_2": "Mordida",
"golpear_puerta": "Golpear la puerta con todo el cuerpo",
"agazapado": "Agazapado",
"levantarse": "Caerse y levantarse",
"golpe": "Recibir un golpe",
"morir": "Caer",
"despertar": "Despertar"
},
"ficha": [
[
"Momento",
"Diego, el primero"
],
[
"Arma",
"Garras"
],
[
"Habilidad en el juego",
"Su mordida contagia"
]
],
"texto": "Diego, el primero: la credencial girando en el cordón y la cabeza en un ángulo que un cuello no debería permitir. Mastica aire."
},
{
"id": "corredor",
"familia": "corredor",
"grupo": "infectados",
"nombre": "Corredor de Campus",
"version": "Daniela, la de los cien metros",
"aparece": "1.6",
"archivo": "modelos/personajes/corredor.glb",
"inicial": "reposo",
"zoom": 1.12,
"velocidades": {
"caminar": 1.3,
"trotar": 2.6,
"correr": 4.2
},
"nombres": {
"reposo": "Reposo",
"caminar": "Caminar",
"trotar": "Trotar",
"correr": "Correr",
"ataque": "Embestida",
"ataque_2": "Zarpazo",
"trepar": "Trepar la reja",
"desorientado": "Desorientada",
"golpe": "Recibir un golpe",
"morir": "Caer",
"despertar": "Despertar"
},
"ficha": [
[
"Momento",
"Daniela, la de los cien metros"
],
[
"Arma",
"Garras"
],
[
"Habilidad en el juego",
"Rápido y contagioso: embiste a toda velocidad"
]
],
"texto": "Corre como quien entrenó toda la vida: los brazos bien puestos y el número de competidor todavía en el pecho."
},
{
"id": "bata",
"familia": "bata",
"grupo": "infectados",
"nombre": "Bata Rota",
"version": "La doctora Paredes",
"aparece": "1.3",
"archivo": "modelos/personajes/bata.glb",
"inicial": "reposo",
"zoom": 1.12,
"velocidades": {
"caminar": 1.0,
"trotar": 2.45,
"correr": 3.3
},
"nombres": {
"reposo": "Golpear la puerta",
"caminar": "Caminar",
"trotar": "Trotar",
"correr": "Correr",
"ataque": "Desgarrar",
"ataque_2": "Embestida",
"golpe": "Recibir un golpe",
"morir": "Caer",
"despertar": "Despertar"
},
"ficha": [
[
"Momento",
"La doctora Paredes"
],
[
"Arma",
"Garras"
],
[
"Habilidad en el juego",
"Rompe puertas a golpes"
]
],
"texto": "La doctora Paredes. No mordía: desgarraba. En reposo golpea la puerta del cuarto frío con las palmas abiertas."
},
{
"id": "guardia",
"familia": "guardia",
"grupo": "infectados",
"nombre": "Guardia Fracturado",
"version": "Su radio sigue pidiendo reporte",
"aparece": "1.2",
"archivo": "modelos/personajes/guardia.glb",
"inicial": "reposo",
"zoom": 1.12,
"velocidades": {
"caminar": 0.55,
"trotar": 1.3,
"correr": 2.2
},
"nombres": {
"reposo": "Reposo",
"caminar": "Caminar arrastrando la pierna, con el brazo roto",
"trotar": "Trotar",
"correr": "Correr cojeando",
"ataque": "Embestida con el hombro",
"ataque_2": "Mordida",
"escalones": "Subir escalones",
"golpe": "Recibir un golpe",
"morir": "Caer",
"despertar": "Despertar"
},
"ficha": [
[
"Momento",
"Su radio sigue pidiendo reporte"
],
[
"Arma",
"Garras"
],
[
"Habilidad en el juego",
"No se cae: sigue subiendo con los huesos rotos"
]
],
"texto": "Don Ramiro: la pierna derecha doblada hacia donde no se dobla, un paso firme y otro arrastrado. La radio sigue pidiendo reporte."
},
{
"id": "eco",
"familia": "eco",
"grupo": "infectados",
"nombre": "Eco",
"version": "La voz repetida",
"aparece": "1.8",
"archivo": "modelos/personajes/eco.glb",
"inicial": "reposo",
"zoom": 1.12,
"velocidades": {
"caminar": 1.0,
"trotar": 2.45,
"correr": 3.3
},
"nombres": {
"reposo": "Reposo",
"caminar": "Caminar",
"trotar": "Trotar",
"correr": "Correr",
"ataque": "Grito",
"ataque_2": "Mordida",
"especial": "Llamar «¡ayuda!»",
"golpe": "Recibir un golpe",
"morir": "Caer",
"despertar": "Despertar"
},
"ficha": [
[
"Momento",
"La voz repetida"
],
[
"Arma",
"Garras"
],
[
"Habilidad en el juego",
"Copia voces para atraer a los humanos"
]
],
"texto": ""
},
{
"id": "caminante",
"familia": "caminante",
"grupo": "infectados",
"nombre": "Caminante Lacrimógeno",
"version": "La nube amarilla",
"aparece": "1.9",
"archivo": "modelos/personajes/caminante.glb",
"inicial": "reposo",
"zoom": 1.12,
"velocidades": {
"caminar": 0.6,
"trotar": 1.4,
"correr": 2.0
},
"nombres": {
"reposo": "Reposo",
"caminar": "Caminar",
"trotar": "Trotar",
"correr": "Correr",
"ataque": "Soltar humo amarillo",
"ataque_2": "Mordida",
"especial": "Nube amarilla",
"golpe": "Recibir un golpe",
"morir": "Caer",
"despertar": "Despertar"
},
"ficha": [
[
"Momento",
"La nube amarilla"
],
[
"Arma",
"Garras"
],
[
"Habilidad en el juego",
"Su nube amarilla contagia a quien la respira"
]
],
"texto": ""
},
{
"id": "gancho",
"familia": "gancho",
"grupo": "infectados",
"nombre": "Cazador de Gancho",
"version": "Colgado del techo",
"aparece": "1.6",
"archivo": "modelos/personajes/gancho.glb",
"inicial": "reposo",
"zoom": 1.12,
"velocidades": {
"caminar": 0.95,
"correr": 3.2
},
"nombres": {
"reposo": "Reposo",
"caminar": "Caminar",
"correr": "Correr",
"ataque": "Lanzar la lengua",
"ataque_2": "Zarpazo",
"especial": "Sacar la lengua",
"colgado": "Colgado del techo",
"golpe": "Recibir un golpe",
"morir": "Caer",
"despertar": "Despertar"
},
"ficha": [
[
"Momento",
"Colgado del techo"
],
[
"Arma",
"Garras"
],
[
"Habilidad en el juego",
"Lanza la lengua desde el techo y arrastra a su presa"
]
],
"texto": ""
},
{
"id": "crisol",
"familia": "crisol",
"grupo": "infectados",
"nombre": "Crisol",
"version": "El ácido",
"aparece": "1.7",
"archivo": "modelos/personajes/crisol.glb",
"inicial": "reposo",
"zoom": 1.12,
"velocidades": {
"caminar": 0.8,
"trotar": 2.35,
"correr": 3.3
},
"nombres": {
"reposo": "Reposo",
"caminar": "Caminar",
"trotar": "Trotar",
"correr": "Correr",
"ataque": "Escupir ácido",
"ataque_2": "Embestida",
"golpe": "Recibir un golpe",
"morir": "Caer",
"despertar": "Despertar"
},
"ficha": [
[
"Momento",
"El ácido"
],
[
"Arma",
"Garras"
],
[
"Habilidad en el juego",
"Escupe ácido desde la sombra"
]
],
"texto": ""
},
{
"id": "alfa",
"familia": "alfa",
"grupo": "infectados",
"nombre": "El Alfa",
"version": "El que no persigue el ruido",
"aparece": "1.2",
"archivo": "modelos/personajes/alfa.glb",
"inicial": "reposo",
"zoom": 1.12,
"velocidades": {
"caminar": 0.8,
"trotar": 2.35,
"correr": 3.3
},
"nombres": {
"reposo": "Acechar",
"caminar": "Caminar",
"trotar": "Trotar",
"correr": "Correr",
"ataque": "Ordenar",
"ataque_2": "Contar hasta cinco",
"especial": "Señalar",
"golpe": "Recibir un golpe",
"morir": "Caer",
"despertar": "Despertar"
},
"ficha": [
[
"Momento",
"El que no persigue el ruido"
],
[
"Edad",
"Veintitantos"
],
[
"Estatura",
"Más bajo que su horda"
],
[
"Arma",
"Garras"
],
[
"Habilidad en el juego",
"Manda a los demás y rompe las cámaras que lo miran"
]
],
"texto": "Más bajo que los demás. No persigue el ruido. Cuenta con los dedos de la mano derecha, uno por uno, y los demás obedecen."
},
{
"id": "comun_antes",
"familia": "comun_antes",
"grupo": "antes",
"nombre": "Diego",
"version": "Diego, antes",
"aparece": "prologo",
"archivo": "modelos/personajes/comun_antes.glb",
"inicial": "reposo",
"zoom": 1.12,
"velocidades": {
"caminar": 1.3,
"trotar": 2.6,
"correr": 3.3
},
"nombres": {
"reposo": "Reposo",
"caminar": "Caminar",
"trotar": "Trotar",
"correr": "Correr",
"contagio": "Contagio"
},
"ficha": [
[
"Antes de ser",
"Infectado común"
],
[
"Fuente",
"Reconstrucción de BARK"
]
],
"texto": "Iba en el salón 503 de los sábados, con la credencial colgada del cordón y la mochila gris al hombro. Ortega le abrió la puerta cuando tocó. Creemos que fue de los primeros en llegar tarde ese día, y el primero en cambiar.",
"infectado": "comun"
},
{
"id": "corredor_antes",
"familia": "corredor_antes",
"grupo": "antes",
"nombre": "Daniela",
"version": "Daniela, antes",
"aparece": "1.6",
"archivo": "modelos/personajes/corredor_antes.glb",
"inicial": "reposo",
"zoom": 1.12,
"velocidades": {
"caminar": 1.4,
"trotar": 2.6,
"correr": 4.2
},
"nombres": {
"reposo": "Reposo",
"caminar": "Caminar",
"trotar": "Trotar",
"correr": "Correr",
"contagio": "Contagio"
},
"ficha": [
[
"Antes de ser",
"Corredor de Campus"
],
[
"Fuente",
"Reconstrucción de BARK"
]
],
"texto": "Entrenaba con Vale en las mañanas y siempre le ganaba en los cien metros. Ese sábado llegó con el cabello suelto y el número de competidora en el pecho para la inauguración de los Juegos Interuniversitarios.",
"infectado": "corredor"
},
{
"id": "bata_antes",
"familia": "bata_antes",
"grupo": "antes",
"nombre": "La doctora Paredes",
"version": "La asesora de Sofía",
"aparece": "1.3",
"archivo": "modelos/personajes/bata_antes.glb",
"inicial": "reposo",
"zoom": 1.12,
"velocidades": {
"caminar": 1.3,
"trotar": 2.6,
"correr": 3.3
},
"nombres": {
"reposo": "Reposo",
"caminar": "Caminar",
"trotar": "Trotar",
"correr": "Correr",
"contagio": "Contagio"
},
"ficha": [
[
"Antes de ser",
"Bata Rota"
],
[
"Fuente",
"Reconstrucción de BARK"
]
],
"texto": "Investigadora del segundo piso y asesora de Sofía. Probaba con ratones un antiviral experimental en el 203. Bata limpia, cabello largo, guantes azules de nitrilo y lentes: la que te mira como miran los profesores cuando llegas tarde.",
"infectado": "bata"
},
{
"id": "guardia_antes",
"familia": "guardia_antes",
"grupo": "antes",
"nombre": "Don Ramiro",
"version": "Caseta uno",
"aparece": "1.2",
"archivo": "modelos/personajes/guardia_antes.glb",
"inicial": "reposo",
"zoom": 1.12,
"velocidades": {
"caminar": 1.3,
"trotar": 2.6,
"correr": 3.3
},
"nombres": {
"reposo": "Reposo",
"caminar": "Caminar",
"trotar": "Trotar",
"correr": "Correr",
"contagio": "Contagio"
},
"ficha": [
[
"Antes de ser",
"Guardia Fracturado"
],
[
"Fuente",
"Reconstrucción de BARK"
]
],
"texto": "El guardia de la caseta uno. Todos los sábados saludaba a Josh con la radio en la mano y le preguntaba si ya había arreglado el mundo con sus computadoras. Nunca firmaba la lista. Su taza de café se quedó en el mostrador.",
"infectado": "guardia"
},
{
"id": "eco_antes",
"familia": "eco_antes",
"grupo": "antes",
"nombre": "Antes del Eco",
"version": "La voz que se repite",
"aparece": "1.8",
"archivo": "modelos/personajes/eco_antes.glb",
"inicial": "reposo",
"zoom": 1.12,
"velocidades": {
"caminar": 1.3,
"trotar": 2.6,
"correr": 3.3
},
"nombres": {
"reposo": "Reposo",
"caminar": "Caminar",
"trotar": "Trotar",
"correr": "Correr",
"contagio": "Contagio"
},
"ficha": [
[
"Antes de ser",
"Eco"
],
[
"Fuente",
"Reconstrucción de BARK"
]
],
"texto": "Nadie la reconoció. Por la voz que repite, creemos que era una muchacha bajita, de mochila negra, de las que andaban por los talleres ese sábado. Lo que copia ahora quizá fue lo último que oyó.",
"infectado": "eco"
},
{
"id": "caminante_antes",
"familia": "caminante_antes",
"grupo": "antes",
"nombre": "Antes del Caminante",
"version": "Uno más de mantenimiento",
"aparece": "1.9",
"archivo": "modelos/personajes/caminante_antes.glb",
"inicial": "reposo",
"zoom": 1.12,
"velocidades": {
"caminar": 1.2,
"trotar": 2.55,
"correr": 3.3
},
"nombres": {
"reposo": "Reposo",
"caminar": "Caminar",
"trotar": "Trotar",
"correr": "Correr",
"contagio": "Contagio"
},
"ficha": [
[
"Antes de ser",
"Caminante Lacrimógeno"
],
[
"Fuente",
"Reconstrucción de BARK"
]
],
"texto": "Creemos que trabajaba en mantenimiento: camina lento, como quien cargó cosas pesadas toda la vida. No traía nada encima cuando BARK lo vio por primera vez, ni siquiera las bolsas de gas que le salieron después.",
"infectado": "caminante"
},
{
"id": "gancho_antes",
"familia": "gancho_antes",
"grupo": "antes",
"nombre": "Antes del Cazador",
"version": "El alto de la cafetería",
"aparece": "1.6",
"archivo": "modelos/personajes/gancho_antes.glb",
"inicial": "reposo",
"zoom": 1.12,
"velocidades": {
"caminar": 1.3,
"trotar": 2.6,
"correr": 3.3
},
"nombres": {
"reposo": "Reposo",
"caminar": "Caminar",
"trotar": "Trotar",
"correr": "Correr",
"contagio": "Contagio"
},
"ficha": [
[
"Antes de ser",
"Cazador de Gancho"
],
[
"Fuente",
"Reconstrucción de BARK"
]
],
"texto": "Alto y flaco ya desde antes, de brazos largos. Creemos que se escondió en el techo de la cafetería cuando empezó todo, y que de ahí ya no bajó.",
"infectado": "gancho"
},
{
"id": "crisol_antes",
"familia": "crisol_antes",
"grupo": "antes",
"nombre": "Antes del Crisol",
"version": "El de los talleres",
"aparece": "1.7",
"archivo": "modelos/personajes/crisol_antes.glb",
"inicial": "reposo",
"zoom": 1.12,
"velocidades": {
"caminar": 1.1,
"trotar": 2.5,
"correr": 3.3
},
"nombres": {
"reposo": "Reposo",
"caminar": "Caminar",
"trotar": "Trotar",
"correr": "Correr",
"contagio": "Contagio"
},
"ficha": [
[
"Antes de ser",
"Crisol"
],
[
"Fuente",
"Reconstrucción de BARK"
]
],
"texto": "Creemos que era de los talleres: camisa de manga corta, panza de señor y las manos de quien arregla cosas. Se metió a la sombra a esconderse y fue ahí donde empezó a cambiar.",
"infectado": "crisol"
},
{
"id": "alfa_antes",
"familia": "alfa_antes",
"grupo": "antes",
"nombre": "Antes del Alfa",
"version": "El que contaba",
"aparece": "1.2",
"archivo": "modelos/personajes/alfa_antes.glb",
"inicial": "reposo",
"zoom": 1.12,
"velocidades": {
"caminar": 1.2,
"trotar": 2.55,
"correr": 3.3
},
"nombres": {
"reposo": "Reposo",
"caminar": "Caminar",
"trotar": "Trotar",
"correr": "Correr",
"contagio": "Contagio"
},
"ficha": [
[
"Antes de ser",
"El Alfa"
],
[
"Fuente",
"Reconstrucción de BARK"
]
],
"texto": "Veintitantos, más bajo y flaco que los demás, sudadera y lentes. Creemos que era de los que llevan la cuenta de todo: por eso todavía mueve los dedos uno por uno, como si contara, y por eso los demás lo siguen.",
"infectado": "alfa"
},
{
"id": "dron_mensajero",
"familia": "dron_mensajero",
"grupo": "objetos",
"nombre": "Mensajero BARK",
"version": "",
"aparece": "",
"archivo": "modelos/objetos/dron_mensajero.glb",
"inicial": "volar",
"zoom": 1.2,
"velocidades": {},
"nombres": {
"volar": "Volar",
"entregar": "Entregar la carga",
"derribado": "Lo derriban"
},
"ficha": [
[
"Tipo",
"Objeto del juego"
],
[
"Tamaño",
"1.20 m de punta a punta"
],
[
"Carga",
"Cinco cajas de armadura"
]
],
"texto": "Trae una Armadura cada 90 s. Los infectados lo pueden derribar."
},
{
"id": "armadura",
"familia": "armadura",
"grupo": "objetos",
"nombre": "Armadura",
"version": "Ligera",
"aparece": "",
"archivo": "modelos/objetos/armadura.glb",
"inicial": "desplegar",
"zoom": 1.0,
"velocidades": {},
"nombres": {
"desplegar": "Desplegar",
"guardar": "Guardar en su caja",
"exhibir": "Armada"
},
"ficha": [
[
"Tipo",
"Objeto del juego"
]
],
"texto": "Negra y flexible: cubre el torso, los brazos hasta el antebrazo, parte del cuello y, si hace falta, las piernas. Cabe en una caja chica, de las que carga el dron. En el juego se canjea por Puntos de Batalla para volverte héroe."
},
{
"id": "maletin_bark",
"familia": "maletin_bark",
"grupo": "objetos",
"nombre": "Maletín de BARK",
"version": "",
"aparece": "",
"archivo": "modelos/objetos/maletin_bark.glb",
"inicial": "pensar",
"zoom": 1.0,
"velocidades": {},
"nombres": {
"pensar": "BARK piensa",
"hablar": "BARK habla",
"encender": "Se enciende",
"seguros": "Abrir los seguros"
},
"ficha": [
[
"Tipo",
"Objeto del juego"
]
],
"texto": "Aluminio negro y un anillo de luz azul: ahí vive BARK."
},
{
"id": "jeringa_milagrosa",
"familia": "jeringa_milagrosa",
"grupo": "objetos",
"nombre": "Jeringa Milagrosa",
"version": "",
"aparece": "",
"archivo": "modelos/objetos/jeringa_milagrosa.glb",
"inicial": "brillar",
"zoom": 1.35,
"velocidades": {},
"nombres": {
"brillar": "Brillar",
"aplicar": "Aplicar",
"flotar": "Flotar"
},
"ficha": [
[
"Tipo",
"Objeto del juego"
]
],
"texto": "Lleva la Carga Viral a 0, o redime a un infectado común."
},
{
"id": "jeringa_infectada",
"familia": "jeringa_infectada",
"grupo": "objetos",
"nombre": "Jeringa Infectada",
"version": "",
"aparece": "",
"archivo": "modelos/objetos/jeringa_infectada.glb",
"inicial": "brillar",
"zoom": 1.35,
"velocidades": {},
"nombres": {
"brillar": "Palpitar",
"aplicar": "Aplicar",
"flotar": "Flotar"
},
"ficha": [
[
"Tipo",
"Objeto del juego"
]
],
"texto": "Convierte a un humano en infectado y le da fuerza por 30 s."
},
{
"id": "frascos_dosis",
"familia": "frascos_dosis",
"grupo": "objetos",
"nombre": "Frascos de dosis",
"version": "",
"aparece": "1.5",
"archivo": "modelos/objetos/frascos_dosis.glb",
"inicial": "asentar",
"zoom": 1.0,
"velocidades": {},
"nombres": {
"asentar": "Se asientan",
"agitar": "Agitar",
"azules": "Sin asentar",
"asentados": "Ya asentados"
},
"ficha": [
[
"Tipo",
"Objeto del juego"
],
[
"Origen",
"Caja de la doctora Paredes"
]
],
"texto": "Recién agitados todos se ven azules. Hay que esperar a que el fluido se asiente: rojo es el malo, blanco es el bueno."
},
{
"id": "capsula_medica",
"familia": "capsula_medica",
"grupo": "objetos",
"nombre": "Cápsula Médica",
"version": "",
"aparece": "",
"archivo": "modelos/objetos/capsula_medica.glb",
"inicial": "abrir",
"zoom": 1.0,
"velocidades": {},
"nombres": {
"abrir": "Abrir",
"dispensar": "Entregar una dosis",
"activa": "Activa"
},
"ficha": [
[
"Tipo",
"Objeto del juego"
]
],
"texto": "Dispensador de BARK con 3 dosis; aparece entre el minuto 3:30 y el 7:30."
},
{
"id": "quiste",
"familia": "quiste",
"grupo": "objetos",
"nombre": "Quiste de la Colmena",
"version": "",
"aparece": "",
"archivo": "modelos/objetos/quiste.glb",
"inicial": "latir",
"zoom": 1.0,
"velocidades": {},
"nombres": {
"latir": "Latir",
"alterado": "Alterado"
},
"ficha": [
[
"Tipo",
"Objeto del juego"
]
],
"texto": "Late, y adentro guarda una Jeringa Infectada."
},
{
"id": "trampa_piso",
"familia": "trampa_piso",
"grupo": "objetos",
"nombre": "Trampa de piso",
"version": "",
"aparece": "",
"archivo": "modelos/objetos/trampa_piso.glb",
"inicial": "cerrar",
"zoom": 1.0,
"velocidades": {},
"nombres": {
"cerrar": "Cerrar",
"forcejeo": "Alguien atrapado"
},
"ficha": [
[
"Tipo",
"Objeto del juego"
]
],
"texto": "Los humanos la saltan, los infectados la rompen."
},
{
"id": "barricada",
"familia": "barricada",
"grupo": "objetos",
"nombre": "Barricada",
"version": "",
"aparece": "",
"archivo": "modelos/objetos/barricada.glb",
"inicial": "golpes",
"zoom": 1.15,
"velocidades": {},
"nombres": {
"golpes": "La golpean",
"romper": "La rompen"
},
"ficha": [
[
"Tipo",
"Objeto del juego"
]
],
"texto": "Pupitres, la mesa del profesor, tablas y cinta canela."
},
{
"id": "camara_seguridad",
"familia": "camara_seguridad",
"grupo": "objetos",
"nombre": "Cámara de seguridad",
"version": "",
"aparece": "",
"archivo": "modelos/objetos/camara_seguridad.glb",
"inicial": "vigilar",
"zoom": 1.0,
"velocidades": {},
"nombres": {
"vigilar": "Vigilar",
"detectar": "Detecta a alguien",
"hackeada": "Josh la hackea"
},
"ficha": [
[
"Tipo",
"Objeto del juego"
]
],
"texto": "Josh la hackea para ver un pasillo; los infectados la rompen."
},
{
"id": "lockers",
"familia": "lockers",
"grupo": "objetos",
"nombre": "Casilleros",
"version": "",
"aparece": "",
"archivo": "modelos/objetos/lockers.glb",
"inicial": "abrir",
"zoom": 1.0,
"velocidades": {},
"nombres": {
"abrir": "Abrir",
"golpes": "Algo golpea adentro"
},
"ficha": [
[
"Tipo",
"Objeto del juego"
]
],
"texto": "Azules, como los 64 metros del pasillo del quinto piso."
},
{
"id": "extintor_pared",
"familia": "extintor_pared",
"grupo": "objetos",
"nombre": "Extintor de pared",
"version": "",
"aparece": "",
"archivo": "modelos/objetos/extintor_pared.glb",
"inicial": "usar",
"zoom": 1.45,
"velocidades": {},
"nombres": {
"abrir": "Abrir",
"usar": "Usar"
},
"ficha": [
[
"Tipo",
"Objeto del juego"
]
],
"texto": "Recarga el de Elena; cualquiera lo puede usar."
},
{
"id": "expendedora",
"familia": "expendedora",
"grupo": "objetos",
"nombre": "Máquina de botanas",
"version": "",
"aparece": "",
"archivo": "modelos/objetos/expendedora.glb",
"inicial": "vender",
"zoom": 1.0,
"velocidades": {},
"nombres": {
"vender": "Vender",
"parpadear": "Parpadear"
},
"ficha": [
[
"Tipo",
"Objeto del juego"
]
],
"texto": "Un snack llena la stamina, una vez por máquina."
},
{
"id": "campus",
"familia": "campus",
"grupo": "mapa",
"nombre": "El campus completo",
"version": "",
"aparece": "1.1",
"archivo": "modelos/mapa/campus.glb",
"inicial": "",
"zoom": 0.55,
"alto": 0.4,
"ocultar": [],
"velocidades": {},
"nombres": {},
"ficha": [
[
"Tipo",
"Pieza del mapa"
],
[
"En Roblox",
"Viene en el paquete de escenarios"
]
],
"texto": "Todo junto, como en el mapa del juego: el edificio académico, la explanada, el gimnasio, la cafetería, la biblioteca y, tres metros abajo, los talleres y el estacionamiento."
},
{
"id": "edificio",
"familia": "edificio",
"grupo": "mapa",
"nombre": "Edificio académico",
"version": "",
"aparece": "1.1",
"archivo": "modelos/mapa/edificio.glb",
"inicial": "",
"zoom": 0.72,
"alto": 0.42,
"ocultar": [],
"velocidades": {},
"nombres": {},
"ficha": [
[
"Tipo",
"Pieza del mapa"
],
[
"En Roblox",
"Viene en el paquete de escenarios"
]
],
"texto": "Cinco plantas de cuatro metros, amarillo hueso con pilares negros, ventanas corridas y la entrada de vidrio rota. A un lado, la torre de ladrillo de la escalera de emergencia; arriba, la azotea con los tinacos, los equipos y los ductos.",
"dentro": [
[
5.0,
1.6,
7.0,
-25
]
]
},
{
"id": "fuente_asta",
"familia": "fuente_asta",
"grupo": "mapa",
"nombre": "La explanada",
"version": "",
"aparece": "1.1",
"archivo": "modelos/mapa/fuente_asta.glb",
"inicial": "",
"zoom": 0.62,
"alto": 0.45,
"ocultar": [],
"velocidades": {},
"nombres": {},
"ficha": [
[
"Tipo",
"Pieza del mapa"
],
[
"En Roblox",
"Viene en el paquete de escenarios"
]
],
"texto": "Frente al edificio: la fuente seca, el asta sin bandera a sesenta metros, el kiosco de dulces con su techo de lámina, las jardineras, las bancas y el carro rojo subido al pasto con las puertas abiertas.",
"gente": [
[
"alfa",
"reposo",
0,
0.02,
29,
180
],
[
"comun",
"reposo",
-2.6,
0.02,
33.5,
165
],
[
"comun",
"reposo",
2.9,
0.02,
34.2,
195
],
[
"comun",
"agazapado",
-1.0,
0.02,
36.0,
180
],
[
"corredor",
"reposo",
1.1,
0.02,
32.4,
185
],
[
"corredor",
"reposo",
-3.9,
0.02,
37.0,
170
],
[
"corredor",
"trepar",
-7.6,
0,
72.12,
180,
0
],
[
"guardia",
"reposo",
4.2,
0.02,
38.0,
190
]
],
"dentro": [
[
1.2,
1.62,
24.4,
-165
],
[
-5.8,
1.62,
68.6,
-153
]
]
},
{
"id": "vestibulo",
"familia": "vestibulo",
"grupo": "mapa",
"nombre": "El vestíbulo",
"version": "",
"aparece": "1.1",
"archivo": "modelos/mapa/vestibulo.glb",
"inicial": "",
"zoom": 0.8,
"alto": 0.85,
"ocultar": [
"techo",
"lamparas"
],
"velocidades": {},
"nombres": {},
"ficha": [
[
"Tipo",
"Pieza del mapa"
],
[
"En Roblox",
"Viene en el paquete de escenarios"
]
],
"texto": "Planta baja. La caseta uno con la taza de café de don Ramiro, la ventanilla de servicios escolares, la coordinación con el teléfono descolgado, el corcho con la feria de proyectos, el elevador «fuera de servicio» y la puerta de vidrio rota.",
"gente": [
[
"guardia",
"reposo",
0.2,
0,
2.0,
15
],
[
"comun",
"agazapado",
-5.6,
0,
3.2,
70
],
[
"comun",
"agazapado",
-4.7,
0,
4.1,
150
],
[
"corredor",
"desorientado",
-2.3,
0,
4.3,
-30
]
],
"dentro": [
[
0.9,
1.6,
5.9,
-9
],
[
4.2,
1.6,
-1.2,
-125
]
]
},
{
"id": "escaleras",
"familia": "escaleras",
"grupo": "mapa",
"nombre": "Las escaleras del edificio",
"version": "",
"aparece": "1.1",
"archivo": "modelos/mapa/escaleras.glb",
"inicial": "abrir",
"zoom": 1.25,
"alto": 0.35,
"ocultar": [],
"velocidades": {},
"nombres": {
"abrir": "Puerta de la esquina"
},
"ficha": [
[
"Tipo",
"Pieza del mapa"
],
[
"En Roblox",
"Viene en el paquete de escenarios"
]
],
"texto": "Olían a cloro y a café de máquina. En la esquina de arriba, la puerta que se abrió de golpe y el polvo blanco del extintor de Elena todavía en el piso.",
"gente": [
[
"guardia",
"escalones",
1.6,
0.728,
0.34,
180
],
[
"comun",
"reposo",
-1.4,
0,
1.9,
60
]
],
"dentro": [
[
2.35,
1.6,
2.4,
-48
]
],
"practica": false
},
{
"id": "pasillo_labs",
"familia": "pasillo_labs",
"grupo": "mapa",
"nombre": "Pasillo de los laboratorios",
"version": "",
"aparece": "1.2",
"archivo": "modelos/mapa/pasillo_labs.glb",
"inicial": "",
"zoom": 0.34,
"alto": 0.62,
"ocultar": [
"techo",
"lamparas"
],
"velocidades": {},
"nombres": {},
"ficha": [
[
"Tipo",
"Pieza del mapa"
],
[
"En Roblox",
"Viene en el paquete de escenarios"
]
],
"texto": "Segundo piso. Huele a alcohol, la mitad de las lámparas apagadas y las de emergencia pintando todo de verde. Puertas sin ventanilla, con lector de tarjeta y la lucecita en rojo.",
"gente": [
[
"bata",
"reposo",
2.0,
0,
0.9,
0
],
[
"comun",
"golpear_puerta",
-6.0,
0,
-0.88,
180
],
[
"gancho",
"colgado",
4.2,
1.12,
0,
-90,
0
],
[
"comun",
"agazapado",
-10.9,
0,
-0.25,
80
],
[
"eco",
"reposo",
8.2,
0,
0,
-80
]
],
"dentro": [
[
-3.2,
1.6,
0.35,
90
],
[
11.6,
1.6,
0.1,
-90
]
]
},
{
"id": "laboratorio",
"familia": "laboratorio",
"grupo": "mapa",
"nombre": "Laboratorio de investigación",
"version": "",
"aparece": "1.3",
"archivo": "modelos/mapa/laboratorio.glb",
"inicial": "golpes",
"zoom": 0.8,
"alto": 0.85,
"ocultar": [
"techo",
"lamparas"
],
"velocidades": {},
"nombres": {
"golpes": "Golpes en el cuarto frío"
},
"ficha": [
[
"Tipo",
"Pieza del mapa"
],
[
"En Roblox",
"Viene en el paquete de escenarios"
]
],
"texto": "Segundo piso, catorce por diez. Dos mesas largas de cubierta negra, la campana de extracción, tres refrigeradores con puerta de vidrio y, al fondo, el cuarto frío con la bata colgada en la ventanita.",
"gente": [
[
"bata",
"reposo",
-5.6,
0,
4.42,
0
],
[
"comun",
"agazapado",
0.3,
0,
-3.6,
20
],
[
"comun",
"reposo",
3.6,
0,
-3.0,
-40
]
],
"dentro": [
[
6.2,
1.6,
-4.5,
-106
],
[
-6.2,
1.6,
0.9,
170
],
[
0.2,
1.6,
0,
90
]
]
},
{
"id": "bano_tercero",
"familia": "bano_tercero",
"grupo": "mapa",
"nombre": "El baño del tercero",
"version": "",
"aparece": "1.3",
"archivo": "modelos/mapa/bano_tercero.glb",
"inicial": "",
"zoom": 0.8,
"alto": 0.85,
"ocultar": [
"techo",
"lamparas"
],
"velocidades": {},
"nombres": {},
"ficha": [
[
"Tipo",
"Pieza del mapa"
],
[
"En Roblox",
"Viene en el paquete de escenarios"
]
],
"texto": "Azulejo blanco, lavabos, el espejo largo y los cubículos. Aquí arañaron a Saúl.",
"gente": [
[
"comun",
"reposo",
-0.8,
0,
-0.1,
150
],
[
"corredor",
"desorientado",
-1.5,
0,
1.1,
40
]
],
"dentro": [
[
1.0,
1.6,
1.95,
-56
],
[
0.9,
1.6,
-2.2,
-143
]
],
"practica": false
},
{
"id": "salon_407",
"familia": "salon_407",
"grupo": "mapa",
"nombre": "Salón 407",
"version": "",
"aparece": "1.2",
"archivo": "modelos/mapa/salon_407.glb",
"inicial": "",
"zoom": 0.62,
"alto": 0.85,
"ocultar": [
"techo",
"lamparas"
],
"velocidades": {},
"nombres": {},
"ficha": [
[
"Tipo",
"Pieza del mapa"
],
[
"En Roblox",
"Viene en el paquete de escenarios"
]
],
"texto": "«Igual que el 503, nada más que al revés.» La puerta atrancada con el archivero de cuatro cajones lleno de exámenes viejos y, al fondo, el estante con los libros de Cálculo.",
"gente": [
[
"comun",
"agazapado",
-4.4,
0,
1.5,
60
],
[
"corredor",
"desorientado",
0.6,
0,
-0.1,
30
],
[
"comun",
"reposo",
-3.9,
0,
-0.6,
-20
]
],
"dentro": [
[
5.6,
1.6,
3.6,
-55
],
[
-6.4,
1.6,
3.2,
59
]
]
},
{
"id": "quinto_piso",
"familia": "quinto_piso",
"grupo": "mapa",
"nombre": "El quinto piso completo",
"version": "",
"aparece": "1.1",
"archivo": "modelos/mapa/quinto_piso.glb",
"inicial": "",
"zoom": 0.72,
"alto": 0.7,
"ocultar": [
"techo",
"lamparas"
],
"velocidades": {},
"nombres": {},
"ficha": [
[
"Tipo",
"Pieza del mapa"
],
[
"En Roblox",
"Viene en el paquete de escenarios"
]
],
"texto": "El piso de Josh entero: los ocho salones (503 y 504 incluidos), el pasillo de casilleros, el cuarto de limpieza de Zet, la escalera principal y la de emergencia.",
"gente": [
[
"corredor",
"desorientado",
7.6,
0,
-11.7,
-80
],
[
"guardia",
"reposo",
15.5,
0,
-12.2,
-90
],
[
"comun",
"agazapado",
-2.4,
0,
-12.6,
60
],
[
"comun",
"reposo",
9.8,
0,
-4.6,
-40
],
[
"comun",
"agazapado",
23.0,
0,
-11.6,
-90
]
],
"dentro": [
[
2.0,
1.6,
-12.0,
90
],
[
16.4,
1.6,
-1.6,
-52
]
]
},
{
"id": "pasillo",
"familia": "pasillo",
"grupo": "mapa",
"nombre": "Pasillo del quinto piso",
"version": "",
"aparece": "1.1",
"archivo": "modelos/mapa/pasillo.glb",
"inicial": "",
"zoom": 0.3,
"alto": 0.62,
"ocultar": [
"techo",
"lamparas"
],
"velocidades": {},
"nombres": {},
"ficha": [
[
"Tipo",
"Pieza del mapa"
],
[
"En Roblox",
"Viene en el paquete de escenarios"
]
],
"texto": "Sesenta y cuatro metros de casilleros azules, del 501 al 508. La máquina de café, la ventana del extremo sur y el 504 atrancado con un casillero atravesado, dos butacas y un bote de basura.",
"gente": [
[
"comun",
"golpear_puerta",
-10.0,
0,
-1.18,
180
],
[
"comun",
"golpear_puerta",
6.0,
0,
1.18,
0
],
[
"corredor",
"desorientado",
-3.5,
0,
0.3,
90
],
[
"guardia",
"reposo",
12.0,
0,
0.3,
-90
]
],
"dentro": [
[
2.4,
1.6,
0,
-90
],
[
2.4,
1.6,
0,
90
]
]
},
{
"id": "salon_503",
"familia": "salon_503",
"grupo": "mapa",
"nombre": "Salón 503",
"version": "",
"aparece": "1.1",
"archivo": "modelos/mapa/salon_503.glb",
"inicial": "abrir",
"zoom": 0.62,
"alto": 0.85,
"ocultar": [
"techo",
"lamparas"
],
"velocidades": {},
"nombres": {
"abrir": "Abrir la puerta"
},
"ficha": [
[
"Tipo",
"Pieza del mapa"
],
[
"En Roblox",
"Viene en el paquete de escenarios"
]
],
"texto": "Catorce por diez, paneles grises, 34 butacas de paleta que bailan, el minisplit que nadie sabía prender, la guillotina en la mesa de la esquina y las flechas de Ortega en el pizarrón.",
"gente": [
[
"ortega_2",
"reposo",
-5.4,
0,
-0.8,
75
],
[
"comun",
"golpear_puerta",
-5.6,
0,
-4.42,
180
],
[
"camila_2",
"reposo",
0.1,
0,
-0.3,
-70
]
],
"dentro": [
[
4.9,
1.6,
4.0,
-53
],
[
-4.3,
1.6,
3.4,
-15
]
]
},
{
"id": "cuarto_zet",
"familia": "cuarto_zet",
"grupo": "mapa",
"nombre": "El cuarto de limpieza de Zet",
"version": "",
"aparece": "1.9",
"archivo": "modelos/mapa/cuarto_zet.glb",
"inicial": "",
"zoom": 1.0,
"alto": 0.75,
"ocultar": [
"techo",
"lamparas"
],
"velocidades": {},
"nombres": {},
"ficha": [
[
"Tipo",
"Pieza del mapa"
],
[
"En Roblox",
"Viene en el paquete de escenarios"
]
],
"texto": "Donde se escondió Zet: repisas con cloro y trapeadores, el carrito amarillo, una silla y la rejilla de ventilación desde la que «se ve todo el taller». Desde aquí oía a los infectados en los ductos.",
"dentro": [
[
-1.2,
1.6,
0.95,
52
]
],
"practica": false
},
{
"id": "cafeteria",
"familia": "cafeteria",
"grupo": "mapa",
"nombre": "La cafetería",
"version": "",
"aparece": "1.6",
"archivo": "modelos/mapa/cafeteria.glb",
"inicial": "",
"zoom": 0.78,
"alto": 0.85,
"ocultar": [
"techo",
"lamparas"
],
"velocidades": {},
"nombres": {},
"ficha": [
[
"Tipo",
"Pieza del mapa"
],
[
"En Roblox",
"Viene en el paquete de escenarios"
]
],
"texto": "Donde se escondieron los que no alcanzaron la biblioteca. Mesas volteadas, charolas en el piso y, en el techo, la rejilla arrancada por donde salió el Cazador.",
"gente": [
[
"comun",
"agazapado",
0.1,
0,
-1.1,
-40
],
[
"comun",
"agazapado",
1.0,
0,
-0.4,
120
],
[
"corredor",
"desorientado",
-2.9,
0,
-2.1,
20
],
[
"caminante",
"reposo",
0.1,
0,
3.6,
10
]
],
"dentro": [
[
2.6,
1.6,
5.2,
-27
],
[
3.0,
1.6,
-3.2,
-135
]
]
},
{
"id": "biblioteca",
"familia": "biblioteca",
"grupo": "mapa",
"nombre": "La biblioteca",
"version": "",
"aparece": "1.6",
"archivo": "modelos/mapa/biblioteca.glb",
"inicial": "",
"zoom": 0.78,
"alto": 0.85,
"ocultar": [
"techo",
"lamparas"
],
"velocidades": {},
"nombres": {},
"ficha": [
[
"Tipo",
"Pieza del mapa"
],
[
"En Roblox",
"Viene en el paquete de escenarios"
]
],
"texto": "Donde se escondieron los sobrevivientes de la planta baja. Libreros con huecos, sillas tiradas y la barricada en la puerta. De aquí salió Pablo con un libro abrazado contra el pecho.",
"gente": [
[
"comun",
"reposo",
0.6,
0,
1.9,
-50
],
[
"eco",
"reposo",
0.2,
0,
-2.1,
20
],
[
"corredor",
"desorientado",
-0.6,
0,
4.0,
80
]
],
"dentro": [
[
1.6,
1.6,
5.2,
-13
],
[
-0.9,
1.6,
-4.9,
166
]
]
},
{
"id": "gimnasio",
"familia": "gimnasio",
"grupo": "mapa",
"nombre": "El gimnasio",
"version": "",
"aparece": "1.2",
"archivo": "modelos/mapa/gimnasio.glb",
"inicial": "",
"zoom": 0.8,
"alto": 0.62,
"ocultar": [
"techo",
"lamparas"
],
"velocidades": {},
"nombres": {},
"ficha": [
[
"Tipo",
"Pieza del mapa"
],
[
"En Roblox",
"Viene en el paquete de escenarios"
]
],
"texto": "La cancha de duela bajo los arcos de acero, las gradas de concreto y la puerta lateral entreabierta por donde entraron los de intercambio.",
"gente": [
[
"corredor",
"reposo",
-10.0,
0.07,
3.0,
40
],
[
"corredor",
"desorientado",
-5.0,
0.07,
1.0,
-60
],
[
"comun",
"agazapado",
-1.5,
0.07,
4.0,
20
],
[
"comun",
"agazapado",
-0.4,
0.07,
4.9,
160
],
[
"comun",
"reposo",
3.0,
0.07,
-0.0,
-30
],
[
"alfa",
"reposo",
-2.0,
0.07,
-2.5,
0
]
],
"dentro": [
[
1.5,
1.67,
9.4,
-17
],
[
6.5,
1.67,
-4.5,
-118
]
]
},
{
"id": "talleres",
"familia": "talleres",
"grupo": "mapa",
"nombre": "Los talleres",
"version": "",
"aparece": "1.7",
"archivo": "modelos/mapa/talleres.glb",
"inicial": "cortina",
"zoom": 0.72,
"alto": 0.62,
"ocultar": [
"techo",
"lamparas"
],
"velocidades": {},
"nombres": {
"cortina": "Cortina metálica"
},
"ficha": [
[
"Tipo",
"Pieza del mapa"
],
[
"En Roblox",
"Viene en el paquete de escenarios"
]
],
"texto": "Tres metros más abajo que todo lo demás. La rampa, la cortina metálica medio abierta, el respiradero del techo, tornos, fresadora y la fosa; afuera el contenedor verde donde se escondía el Alfa y el poste con la cámara doblada.",
"gente": [
[
"crisol",
"reposo",
-1.6,
-2.94,
4.2,
0
],
[
"eco",
"reposo",
-3.6,
-3.0,
13.5,
170
],
[
"comun",
"golpear_puerta",
1.3,
-3.0,
7.98,
180
],
[
"comun",
"golpear_puerta",
-1.4,
-3.0,
7.98,
180
],
[
"caminante",
"reposo",
3.0,
-3.0,
12.5,
150
]
],
"dentro": [
[
-0.2,
-1.34,
-1.6,
-166
],
[
0.4,
-1.4,
16.8,
0
]
]
},
{
"id": "estacionamiento",
"familia": "estacionamiento",
"grupo": "mapa",
"nombre": "El estacionamiento",
"version": "",
"aparece": "1.5",
"archivo": "modelos/mapa/estacionamiento.glb",
"inicial": "",
"zoom": 0.62,
"alto": 0.45,
"ocultar": [],
"velocidades": {},
"nombres": {},
"ficha": [
[
"Tipo",
"Pieza del mapa"
],
[
"En Roblox",
"Viene en el paquete de escenarios"
]
],
"texto": "Zona baja. Coches abandonados con las puertas abiertas, la caseta con la pluma, la reja de la avenida doblada y el camión azul de transporte de 42 asientos.",
"gente": [
[
"comun",
"reposo",
0.6,
0,
-4.2,
30
],
[
"comun",
"agazapado",
-2.8,
0,
16.9,
120
],
[
"corredor",
"desorientado",
-20.0,
0,
9.5,
60
],
[
"corredor",
"desorientado",
3.2,
0,
-16.4,
0
],
[
"eco",
"reposo",
-14.6,
0,
9.4,
80
]
],
"dentro": [
[
-9.4,
1.6,
10.7,
-81
],
[
5.2,
1.6,
-7.8,
-128
]
]
},
{
"id": "entrada_estadio",
"familia": "entrada_estadio",
"grupo": "mapa",
"nombre": "Entrada del estadio",
"version": "",
"aparece": "1.1",
"archivo": "modelos/mapa/entrada_estadio.glb",
"inicial": "",
"zoom": 0.72,
"alto": 0.38,
"ocultar": [],
"velocidades": {},
"nombres": {
"abrir": "Abrir la puerta"
},
"ficha": [
[
"Tipo",
"Pieza del mapa"
]
],
"texto": "El día de la inauguración de los Juegos Interuniversitarios: el arco azul, las taquillas, los torniquetes y el confeti todavía en el piso.",
"gente": [
[
"comun",
"reposo",
-2.6,
0.01,
12.2,
20
],
[
"corredor",
"desorientado",
0.7,
0.01,
15.0,
-20
],
[
"comun",
"agazapado",
8.6,
0.02,
10.4,
-50
],
[
"comun",
"agazapado",
-11.4,
0.02,
13.2,
40
],
[
"caminante",
"reposo",
-3.4,
0.02,
1.6,
10
]
],
"dentro": [
[
2.2,
1.6,
13.2,
-14
],
[
1.4,
1.6,
2.6,
190
]
]
}
];
