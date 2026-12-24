--[[
DÍA CERO: CARNE Y ACERO · ANIMACIONES DE LOS OBJETOS
====================================================

CÓMO HACERLAS FUNCIONAR
1. Avatar > Importar 3D, elige DiaCero_Objetos_v2.fbx e impórtalo como un solo modelo.
2. En ReplicatedStorage > ObjetosDiaCero borra los objetos viejos con esos nombres (deja Armadura y botiquin_pared) y arrastra ahí lo importado.
3. Clic derecho en ReplicatedStorage > Insertar desde archivo > DiaCero_Animaciones.rbxmx (es esta carpeta; déjala en ReplicatedStorage).
4. Dale Play. Los casilleros, la máquina, el extintor y la cápsula se mueven cuando usas su tecla E; la cámara, el quiste, el dron y el maletín se mueven solos.

PARA VERLAS TODAS SIN JUGAR
Marca el valor Muestrario de esta carpeta y dale Play: salen los 13 en fila frente a ti, cada uno con todas sus animaciones. Desmárcalo antes de publicar.

PARA PONER UNO DONDE QUIERAS, SIN PROGRAMAR
Crea una Part y agrégale dos atributos de texto: ObjetoDiaCero = lockers y Animacion = golpes. El alto de la Part decide el tamaño.

DESDE TUS SCRIPTS (LocalScript)
local R = require(game.ReplicatedStorage.AnimacionesObjetos.Reproductor)
local o = R.montar("barricada", workspace, CFrame.new(0, 3, 0), 3.3)   -- nombre, padre, centro, studs por metro
o:tocar("romper")                                                       -- una vez; o:tocar("golpes", true) se repite
game:GetService("RunService").RenderStepped:Connect(function(dt) o:avanzar(dt) end)

QUÉ TRAE CADA UNO
barricada          golpes, romper
camara_seguridad   vigilar, detectar, hackeada
capsula_medica     abrir, dispensar, activa
dron_mensajero     volar, entregar, derribado
expendedora        vender, parpadear
extintor_pared     abrir, usar
frascos_dosis      asentar, agitar, azules, asentados
jeringa_infectada  brillar, aplicar, flotar
jeringa_milagrosa  brillar, aplicar, flotar
lockers            abrir, golpes
maletin_bark       pensar, hablar, encender, seguros
quiste             latir, alterado
trampa_piso        cerrar, forcejeo

Qué animación toca cada objeto se cambia arriba del script Cliente. Son solo visuales: no cambian choques ni daño.
Este script está apagado a propósito: solo es la nota.
]]
