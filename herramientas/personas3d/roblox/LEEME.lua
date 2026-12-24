--[[
DÍA CERO: CARNE Y ACERO · PERSONAJES E INFECTADOS PARA ROBLOX
=============================================================

Esta versión es para la clasificación Moderada (Moderate): sin sangre roja, sin heridas abiertas y sin mordidas a la vista; lo de los infectados es una biomasa
morada, casi negra. Los de tu página no cambian. Para subirlos a Roblox usa SIEMPRE estos.

¿SOLO QUIERES JUGAR? Abre DiaCero_Supervivencia.rbxl: ya trae esta carpeta puesta. Importa ahí los modelos (pasos 1 a 3) y listo.

CÓMO PONERLOS
1. Descomprime los .zip de modelos en tu computadora.
2. En Studio: Archivo > Importar (File > Import) y escoge todos los .fbx de una vez: se forman en una lista.
   En el primero pon Rig Type = Custom, clic derecho > Apply settings to all, y luego Import.
   Cada modelo queda con el nombre de su personaje: josh, vale, elena, sofia, mateo, estudiante, comun, corredor, bata, guardia, gancho,
   caminante, crisol, eco y alfa. No les cambies el nombre.
3. En ReplicatedStorage crea una carpeta llamada PersonajesDiaCero y arrastra ahí los modelos.
4. Clic derecho en ReplicatedStorage > Insertar desde archivo (Insert from File) > DiaCero_Personajes.rbxmx. Es esta carpeta: déjala en ReplicatedStorage.
   Los otros trajes y el resto del elenco (josh_2, elena_3, fernanda_1, zet, comun_antes…) se ponen igual y también funcionan por su nombre.
5. Marca el valor Muestrario de esta carpeta y dale Play: salen todos en fila, cada uno con todo lo que sabe hacer. Desmárcalo antes de publicar.

6. Para manejarlos tú en tu mapa: escribe un nombre (por ejemplo gancho) en el valor ProbarA y dale Play. Clic golpe, F golpe fuerte o mordida,
   Z X C habilidades, Q rodar, Shift correr y N el siguiente personaje. No hace daño y solo tú te ves así. Déjalo vacío antes de publicar.

No hay que subir animaciones: vienen escritas en la carpeta Datos. El tamaño se ajusta solo (3.3 studs por metro; se cambia arriba de Cliente).
Si todavía no importas algún modelo, en su lugar sale un muñeco de bloques con sus colores y sus mismos movimientos: puedes jugar y programar desde antes.
Los que terminan en _ligero (zip 4) son para los bots, que son muchos: con la mitad de triángulos. Si los importas, los bots los usan solos.

PARA QUE UN JUGADOR O UN BOT SEA UN PERSONAJE (script del servidor)
	local CollectionService = game:GetService("CollectionService")
	local R = require(game.ReplicatedStorage.AnimacionesPersonajes.Reproductor)
	personaje:SetAttribute("Quien", "gancho")
	CollectionService:AddTag(personaje, "PersonajeDiaCero")
	R.pedir(personaje, "ataque", 0.9)           -- ataca en 0.9 segundos
	R.convertir(personaje, "comun")             -- se infecta a la vista de todos y despierta como infectado
	local H = require(game.ReplicatedStorage.AnimacionesPersonajes.Habilidades)
	local dura, pega = H.usar(personaje, "z")   -- hace los movimientos de su habilidad y dice en qué segundo pega: ahí revisas a quién le dio
`personaje` puede ser el Character de un jugador, un Model con PrimaryPart o una sola Part (para bots sin Humanoid).
Camina, trota y corre solo, según qué tan rápido se mueva; también de lado y para atrás. El modelo es visual: los choques, la vida y el daño siguen en tu servidor.

LO QUE SABEN HACER TODOS (Datos > comunes)
	saltar barrida girar esconderse alerta rodar tocado derribado pararse agarrado zafarse arrastrado usar armar rociar toser inyectarse lanzar cubrirse estocar
	abalanzarse tomar_vuelo agarrar gritar aturdido empujado atrapado toser_gas inflarse embestir
Y cada quien las suyas: reposo, caminar, trotar, correr, ataque, ataque_2, especial… Los infectados traen además golpe, morir, contagio (cómo se infecta
la persona que era) y despertar. Todas salen en el Muestrario con su nombre.

ARMAS
p:puno() dice dónde va el arma: el origen del arma en el centro del mango, la punta hacia arriba (+Y) y el lado que pega al frente (-Z).
Con el atributo ManoVacia = true se esconde lo que el personaje ya trae en la mano.

LAS REGLAS
El módulo Reglas trae los números de la práctica de la página: vida, daño, velocidades, carga viral, bolita y las habilidades Z, X y C de cada quien,
con cuánto avisan, cuánto tardan en volver y cómo se contestan (contra).
	local Reglas = require(game.ReplicatedStorage.AnimacionesPersonajes.Reglas)
	local g = Reglas.infectados.gancho
	print(g.vida, Reglas.habilidades[g.z].nombre)          --> 220  Lengua de Anzuelo
	humanoide.WalkSpeed = g.caminar / Reglas.metros_por_stud
]]
