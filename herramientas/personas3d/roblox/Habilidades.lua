--!strict
-- Día Cero: Carne y Acero · AnimacionesPersonajes > Habilidades
--
-- Cómo se ve cada habilidad: qué movimientos hace, en qué segundo pega y cuánto avanza. El daño, la carga viral y a quién alcanza los pone tu servidor
-- con los números de Reglas. Un solo renglón mueve al personaje como en la práctica de la página:
--   local H = require(game.ReplicatedStorage.AnimacionesPersonajes.Habilidades)
--   local dura, pega = H.usar(personaje, "lengua_de_anzuelo")      -- o H.usar(personaje, "z"): la Z de quien sea
--   task.delay(pega, function() ... aquí tu servidor revisa a quién le dio ... end)
-- Si en medio le pides otra cosa (que lo aturdan, por ejemplo), lo que faltaba ya no pasa.

local carpeta = script.Parent :: Instance
local R = (require :: any)(carpeta:WaitForChild("Reproductor"))
local Reglas = (require :: any)(carpeta:WaitForChild("Reglas"))

-- clip = movimiento; dura = segundos; avanza = metros por segundo hacia el frente mientras dura ese paso
export type Paso = { clip: string?, dura: number, desde: number?, ritmo: number?, repite: boolean?, avanza: number?, por: number? }
type Numeros = { [string]: any }
type Como = (h: Numeros, quien: string) -> ({ Paso }, number?)

local function largo(quien: string, clip: string): number
	local c = R.clip(quien, clip)
	return if c then c.dura else 1
end

-- avanza pegándole a los que estén en línea
local function avance(clip: string, desde: number, ritmo: number, repite: boolean, cola: number): Como
	return function(h)
		local t = h.alcance / h.velocidad
		return { { clip = clip, desde = desde, ritmo = ritmo, repite = repite, dura = t + cola, avanza = h.velocidad, por = t } }, 0.05
	end
end
local function uno(clip: string, dura: number, pega: number?, repite: boolean?): Como
	return function()
		return { { clip = clip, dura = dura, repite = repite } }, pega
	end
end
-- toda la animación al ritmo en que su momento (de 0 a 1) cae justo cuando termina el aviso
local function avisado(clip: string, momento: number, cola: number): Como
	return function(h, quien)
		local ritmo = largo(quien, clip) * momento / h.avisa
		return { { clip = clip, dura = h.avisa + cola, ritmo = ritmo } }, h.avisa
	end
end
local function golpeFuerte(quien: string, dura: number): ({ Paso }, number)
	local g = (Reglas.humanos[quien] or Reglas.humanos.estudiante).golpe_fuerte
	local d = largo(quien, g[1])
	return { { clip = g[1], desde = g[2] * d, ritmo = (g[3] - g[2]) * d / dura, dura = dura } }, (g[4] - g[2]) / (g[3] - g[2]) * dura
end

-- uno de sus golpes normales, apretado para que quepa en ese tiempo
local function tajo(quien: string, cual: number, dura: number): Paso
	local h = Reglas.humanos[quien] or Reglas.humanos.estudiante
	local g = h.golpes[(cual - 1) % #h.golpes + 1]
	local d = largo(quien, g[1])
	return { clip = g[1], desde = g[2] * d, ritmo = (g[3] - g[2]) * d / dura, dura = dura }
end

local COMO: { [string]: Como } = {
	-- las cepas comunes
	embestida = function(h, quien)
		local corre = quien == "guardia"
		local t = h.alcance / h.velocidad
		return { { clip = "tomar_vuelo", dura = 0.42 }, { clip = if corre then "embestir" else "abalanzarse", repite = true, ritmo = if corre then 1.5 else 1, dura = t, avanza = h.velocidad } }, 0.42
	end,
	grito_de_colmena = uno("gritar", 1.4, 0.46),
	frenesi = function() return {}, 0 end,
	-- Cazador de Gancho
	lengua_de_anzuelo = function(h, quien)
		local d = largo(quien, "ataque")
		return { { clip = "ataque", ritmo = d * 0.28 / h.avisa, dura = h.avisa + 1.1 } }, h.avisa
	end,
	desgarro_de_tendon = uno("ataque_2", 0.9, 0.34),
	anclaje_de_techo = function() return { { clip = "tomar_vuelo", dura = 0.3 }, { clip = "colgado", repite = true, dura = 14 } }, 0.3 end,
	-- Caminante Lacrimógeno
	tos_toxica = uno("toser_gas", 1.15, 0.5),
	nube_de_gas = function(_, quien) return { { clip = "especial", dura = largo(quien, "especial") * 0.9 } }, 1 end,
	estallido_pulmonar = function(h, quien) return { { clip = "inflarse", dura = largo(quien, "inflarse") * h.avisa / 1.44 }, { clip = "aturdido", repite = true, dura = 2.4 } }, h.avisa end,
	-- Crisol
	escupitajo_acido = function(_, quien) return { { clip = "ataque", dura = largo(quien, "ataque") } }, 0.76 end,
	abrazo_de_carne = function(h) return { { clip = "ataque_2", dura = 0.55 }, { clip = "agarrar", repite = true, dura = h.dura } }, 0.55 end,
	carga_de_masa = function(h)
		return { { clip = "tomar_vuelo", dura = h.avisa }, { clip = "embestir", repite = true, ritmo = 1.25, dura = h.alcance / h.velocidad, avanza = h.velocidad } }, h.avisa
	end,
	-- Eco
	senuelo_acustico = uno("especial", 1.6, 0.5),
	salto_de_pared = function(h)
		return { { clip = "tomar_vuelo", dura = 0.26 }, { clip = "abalanzarse", repite = true, dura = math.min(0.6, h.alcance / h.velocidad), avanza = h.velocidad } }, 0.26
	end,
	chillido_neuronal = avisado("ataque", 0.3, 1.2),
	-- el Alfa
	marcar_presa = function(h) return { { clip = "especial", dura = 1.8 } }, h.avisa end,
	orden_de_horda = function(h) return { { clip = "ataque", dura = 1.6 } }, h.avisa end,
	eclosion_agonica = function(h) return { { clip = "ataque_2", dura = h.avisa } }, h.avisa end,
	-- personas
	ping_de_bark = function(_, quien) return if quien == "josh" then { { clip = "especial", desde = 0.35, dura = 0.9 } } else {}, 0 end,
	reflejos_dia_cero = function() return {}, 0 end,
	katana_sobrecargada = function() return {}, 0 end,
	estocada_atletica = avance("estocar", 0.16, 1.15, false, 0.34),
	jabalina_perforante = uno("lanzar", 0.85, 0.36),
	sprint_de_escuadron = function() return {}, 0 end,
	vision_de_resonancia = function() return {}, 0 end,
	punto_debil = function() return {}, 0 end,
	bengala_incendiaria = uno("lanzar", 0.85, 0.36),
	aura_curativa = uno("usar", 0.7, 0, true),
	purga_v5 = uno("inyectarse", 1.1, 0.45),
	maletin_de_trauma = uno("usar", 0.9, 0.6, true),
	guardia_de_acero = function(h) return { { clip = "cubrirse", repite = true, dura = h.dura } }, 0 end,
	embestida_de_casillero = avance("embestir", 0, 1.2, true, 0.25),
	muro_de_casilleros = uno("armar", 0.7, 0.35),
	golpe_aturdidor = function(_, quien) return golpeFuerte(quien, Reglas.humano.golpe_fuerte.dura / 1.15) end,
	voltear_pupitre = uno("armar", 0.7, 0.35),
	carga_de_hombro = avance("embestir", 0, 1.2, true, 0.25),
	corte_en_cadena = function(h, quien) return { tajo(quien, 1, h.cada + 0.06), tajo(quien, 2, h.cada), tajo(quien, 1, h.cada + 0.14) }, h.primero end,
	esquive_cortante = function(h)
		local t = h.alcance / h.velocidad
		return { { clip = "barrida", dura = t + 0.14, avanza = h.velocidad, por = t } }, 0
	end,
	tormenta_de_cortes = function(h) return { { clip = "girar", repite = true, ritmo = 1.25, dura = h.dura } }, 0.1 end,
	chorro_de_extintor = function(h) return { { clip = "rociar", repite = true, dura = h.dura } }, 0.12 end,
	cortina_de_polvo = function() return { { clip = "rociar", repite = true, ritmo = 1.6, dura = 0.6 } }, 0.3 end,
	manguera_presurizada = function(h) return { { clip = "rociar", repite = true, dura = h.dura } }, 0.2 end,
}

local Habilidades = {}

-- las reglas de esa persona, sea del bando que sea
function Habilidades.reglas(quien: string): { [string]: any }?
	return Reglas.humanos[quien] or Reglas.infectados[quien]
end

-- los movimientos de una habilidad y el segundo en que hace efecto. clave = su nombre en Reglas.habilidades, o "z", "x", "c"
function Habilidades.pasos(quien: string, clave: string): ({ Paso }, number, string)
	local r = Habilidades.reglas(quien)
	if r and (clave == "z" or clave == "x" or clave == "c") then
		clave = r[clave]
	end
	local f = COMO[clave]
	if not f then
		return {}, 0, clave
	end
	local pasos, pega = f(Reglas.habilidades[clave], quien)
	return pasos, pega or 0, clave
end

-- los golpes normales: "golpe" (clic) y "fuerte" (clic derecho; la mordida de los infectados). turno = cuál de sus golpes toca
function Habilidades.golpe(quien: string, cual: string, turno: number?): ({ Paso }, number)
	local h = Reglas.humanos[quien]
	if h then
		if cual == "fuerte" then
			return golpeFuerte(quien, Reglas.humano.golpe_fuerte.dura)
		end
		local g = h.golpes[((turno or 1) - 1) % #h.golpes + 1]
		local d, dura = largo(quien, g[1]), Reglas.humano.golpe.dura
		return { { clip = g[1], desde = g[2] * d, ritmo = (g[3] - g[2]) * d / dura, dura = dura } }, (g[4] - g[2]) / (g[3] - g[2]) * dura
	end
	local i = Reglas.infectados[quien]
	local g = i and ((cual == "fuerte" and i.mordida) or i.golpe)
	if not g then
		return {}, 0
	end
	local d = largo(quien, g.clip)
	return { { clip = g.clip, dura = math.min(d, d * g.momento + 0.55), ritmo = 1 } }, d * g.momento
end

-- hace esos movimientos uno tras otro. Regresa cuánto duran en total. alPaso avisa cuando empieza cada uno
function Habilidades.actuar(personaje: Instance, pasos: { Paso }, alPaso: ((Paso) -> ())?): number
	local total = 0
	local serie = -1
	for k, p in pasos do
		local function va()
			if k > 1 and personaje:GetAttribute("AccionSerie") ~= serie then
				return -- le pasó otra cosa en medio
			end
			serie = R.pedir(personaje, p.clip, { desde = p.desde, ritmo = p.ritmo, dura = if p.ritmo or p.repite then nil else p.dura, repite = p.repite, queda = true })
			if alPaso then
				alPaso(p)
			end
		end
		if total == 0 then
			va()
		else
			task.delay(total, va)
		end
		total += p.dura
	end
	if #pasos > 0 then
		task.delay(total, function()
			if personaje:GetAttribute("AccionSerie") == serie then
				R.pedir(personaje, nil)
			end
		end)
	end
	return total
end

-- todo junto: que use su habilidad. Regresa cuánto dura y en qué segundo pega
function Habilidades.usar(personaje: Instance, clave: string, alPaso: ((Paso) -> ())?): (number, number)
	local quien = personaje:GetAttribute("Quien")
	if type(quien) ~= "string" then
		return 0, 0
	end
	local pasos, pega = Habilidades.pasos(quien, clave)
	return Habilidades.actuar(personaje, pasos, alPaso), pega
end

return Habilidades
