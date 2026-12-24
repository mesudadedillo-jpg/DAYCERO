--!strict
-- ColoresEscenario (ModuleScript, en ReplicatedStorage)
-- Los escenarios vienen del FBX con una MeshPart por material, nombrada «grupo_material» (por ejemplo
-- «mesas_cubierta_negra» o «lockers_negro_2»). Este módulo lee el material del final del nombre y le pone a cada
-- pieza el color, el material de Roblox y la transparencia que tiene en la página (daycero.vercel.app).
-- Generado desde los mismos GLB de la página con herramientas/escenarios.

local ColoresEscenario = {}

type Estilo = { color: Color3, material: Enum.Material, transparencia: number }

local MATERIALES: { [string]: Estilo } = {
	aceite = { color = Color3.fromRGB(56, 53, 48), material = Enum.Material.SmoothPlastic, transparencia = 0 },
	acero = { color = Color3.fromRGB(185, 189, 193), material = Enum.Material.Metal, transparencia = 0 },
	adoquin = { color = Color3.fromRGB(135, 132, 124), material = Enum.Material.Cobblestone, transparencia = 0 },
	aluminio = { color = Color3.fromRGB(201, 204, 206), material = Enum.Material.Metal, transparencia = 0 },
	amarillo = { color = Color3.fromRGB(242, 191, 22), material = Enum.Material.SmoothPlastic, transparencia = 0 },
	ambar = { color = Color3.fromRGB(242, 140, 13), material = Enum.Material.Neon, transparencia = 0 },
	asfalto = { color = Color3.fromRGB(65, 65, 66), material = Enum.Material.Asphalt, transparencia = 0 },
	azotea = { color = Color3.fromRGB(118, 67, 50), material = Enum.Material.Concrete, transparencia = 0 },
	azul_luz = { color = Color3.fromRGB(74, 168, 255), material = Enum.Material.Neon, transparencia = 0 },
	azulejo = { color = Color3.fromRGB(213, 217, 212), material = Enum.Material.CeramicTiles, transparencia = 0 },
	biomasa = { color = Color3.fromRGB(13, 13, 13), material = Enum.Material.SmoothPlastic, transparencia = 0 },
	blanco = { color = Color3.fromRGB(235, 235, 230), material = Enum.Material.SmoothPlastic, transparencia = 0 },
	block_rojo = { color = Color3.fromRGB(154, 67, 58), material = Enum.Material.Brick, transparencia = 0 },
	butaca_amarilla = { color = Color3.fromRGB(227, 174, 39), material = Enum.Material.SmoothPlastic, transparencia = 0 },
	calcas = { color = Color3.fromRGB(255, 255, 255), material = Enum.Material.SmoothPlastic, transparencia = 0 },
	carbono = { color = Color3.fromRGB(22, 22, 22), material = Enum.Material.SmoothPlastic, transparencia = 0 },
	carton = { color = Color3.fromRGB(176, 138, 92), material = Enum.Material.SmoothPlastic, transparencia = 0 },
	ceramica = { color = Color3.fromRGB(238, 240, 238), material = Enum.Material.SmoothPlastic, transparencia = 0 },
	concreto = { color = Color3.fromRGB(150, 147, 140), material = Enum.Material.Concrete, transparencia = 0 },
	concreto_oscuro = { color = Color3.fromRGB(105, 104, 101), material = Enum.Material.Concrete, transparencia = 0 },
	corcho = { color = Color3.fromRGB(176, 131, 85), material = Enum.Material.Cardboard, transparencia = 0 },
	corte = { color = Color3.fromRGB(43, 48, 54), material = Enum.Material.SmoothPlastic, transparencia = 0 },
	corteza = { color = Color3.fromRGB(88, 74, 60), material = Enum.Material.Wood, transparencia = 0 },
	cromo = { color = Color3.fromRGB(223, 226, 229), material = Enum.Material.Metal, transparencia = 0 },
	cubierta_negra = { color = Color3.fromRGB(35, 37, 40), material = Enum.Material.SmoothPlastic, transparencia = 0 },
	cuerda = { color = Color3.fromRGB(209, 199, 173), material = Enum.Material.Fabric, transparencia = 0 },
	duela = { color = Color3.fromRGB(203, 152, 92), material = Enum.Material.WoodPlanks, transparencia = 0 },
	espejo = { color = Color3.fromRGB(195, 205, 210), material = Enum.Material.SmoothPlastic, transparencia = 0 },
	estadio = { color = Color3.fromRGB(184, 178, 168), material = Enum.Material.Concrete, transparencia = 0 },
	estadio_azul = { color = Color3.fromRGB(28, 64, 122), material = Enum.Material.SmoothPlastic, transparencia = 0 },
	fachada = { color = Color3.fromRGB(224, 214, 182), material = Enum.Material.Plaster, transparencia = 0 },
	fierro = { color = Color3.fromRGB(44, 45, 48), material = Enum.Material.SmoothPlastic, transparencia = 0 },
	follaje = { color = Color3.fromRGB(255, 255, 255), material = Enum.Material.LeafyGrass, transparencia = 0 },
	goma = { color = Color3.fromRGB(43, 43, 44), material = Enum.Material.SmoothPlastic, transparencia = 0 },
	hoja_seca = { color = Color3.fromRGB(128, 85, 28), material = Enum.Material.SmoothPlastic, transparencia = 0 },
	hojarasca = { color = Color3.fromRGB(255, 255, 255), material = Enum.Material.SmoothPlastic, transparencia = 0 },
	ladrillo = { color = Color3.fromRGB(147, 87, 73), material = Enum.Material.Brick, transparencia = 0 },
	lamina = { color = Color3.fromRGB(149, 154, 158), material = Enum.Material.Metal, transparencia = 0 },
	lamina_gris = { color = Color3.fromRGB(128, 132, 135), material = Enum.Material.Metal, transparencia = 0 },
	lamina_oxido = { color = Color3.fromRGB(114, 98, 89), material = Enum.Material.CorrodedMetal, transparencia = 0 },
	lata_roja = { color = Color3.fromRGB(191, 13, 13), material = Enum.Material.Metal, transparencia = 0 },
	lente = { color = Color3.fromRGB(0, 0, 13), material = Enum.Material.Glass, transparencia = 0 },
	libro0 = { color = Color3.fromRGB(138, 47, 44), material = Enum.Material.SmoothPlastic, transparencia = 0 },
	libro1 = { color = Color3.fromRGB(44, 74, 124), material = Enum.Material.SmoothPlastic, transparencia = 0 },
	libro2 = { color = Color3.fromRGB(60, 107, 72), material = Enum.Material.SmoothPlastic, transparencia = 0 },
	libro3 = { color = Color3.fromRGB(185, 143, 53), material = Enum.Material.SmoothPlastic, transparencia = 0 },
	libro4 = { color = Color3.fromRGB(92, 58, 99), material = Enum.Material.SmoothPlastic, transparencia = 0 },
	libro5 = { color = Color3.fromRGB(201, 194, 174), material = Enum.Material.SmoothPlastic, transparencia = 0 },
	libro6 = { color = Color3.fromRGB(43, 45, 51), material = Enum.Material.SmoothPlastic, transparencia = 0 },
	liquido_ambar = { color = Color3.fromRGB(215, 154, 58), material = Enum.Material.Glass, transparencia = 0.25 },
	liquido_azul = { color = Color3.fromRGB(79, 155, 224), material = Enum.Material.Glass, transparencia = 0.25 },
	liquido_verde = { color = Color3.fromRGB(127, 208, 138), material = Enum.Material.Glass, transparencia = 0.3 },
	lona_azul = { color = Color3.fromRGB(28, 64, 153), material = Enum.Material.Fabric, transparencia = 0 },
	lona_roja = { color = Color3.fromRGB(166, 22, 28), material = Enum.Material.Fabric, transparencia = 0 },
	loseta = { color = Color3.fromRGB(183, 182, 174), material = Enum.Material.CeramicTiles, transparencia = 0 },
	loseta_oscura = { color = Color3.fromRGB(100, 105, 109), material = Enum.Material.CeramicTiles, transparencia = 0 },
	luz = { color = Color3.fromRGB(255, 246, 226), material = Enum.Material.Neon, transparencia = 0 },
	luz_apagada = { color = Color3.fromRGB(207, 210, 208), material = Enum.Material.SmoothPlastic, transparencia = 0 },
	luz_verde = { color = Color3.fromRGB(141, 255, 176), material = Enum.Material.Neon, transparencia = 0 },
	madera = { color = Color3.fromRGB(118, 76, 49), material = Enum.Material.Wood, transparencia = 0 },
	madera_clara = { color = Color3.fromRGB(198, 160, 115), material = Enum.Material.Wood, transparencia = 0 },
	madera_piso = { color = Color3.fromRGB(120, 80, 52), material = Enum.Material.WoodPlanks, transparencia = 0 },
	malla = { color = Color3.fromRGB(255, 255, 255), material = Enum.Material.Metal, transparencia = 0 },
	metal_amarillo = { color = Color3.fromRGB(217, 165, 32), material = Enum.Material.SmoothPlastic, transparencia = 0 },
	metal_azul = { color = Color3.fromRGB(47, 91, 143), material = Enum.Material.SmoothPlastic, transparencia = 0 },
	metal_blanco = { color = Color3.fromRGB(217, 220, 218), material = Enum.Material.SmoothPlastic, transparencia = 0 },
	metal_casillero = { color = Color3.fromRGB(109, 143, 179), material = Enum.Material.SmoothPlastic, transparencia = 0 },
	metal_gris = { color = Color3.fromRGB(141, 150, 156), material = Enum.Material.SmoothPlastic, transparencia = 0 },
	metal_mampara = { color = Color3.fromRGB(134, 163, 155), material = Enum.Material.SmoothPlastic, transparencia = 0 },
	metal_negro = { color = Color3.fromRGB(38, 40, 43), material = Enum.Material.SmoothPlastic, transparencia = 0 },
	metal_rojo = { color = Color3.fromRGB(163, 39, 31), material = Enum.Material.SmoothPlastic, transparencia = 0 },
	metal_verde = { color = Color3.fromRGB(63, 107, 76), material = Enum.Material.SmoothPlastic, transparencia = 0 },
	negro = { color = Color3.fromRGB(32, 33, 36), material = Enum.Material.SmoothPlastic, transparencia = 0 },
	oscuro = { color = Color3.fromRGB(10, 11, 13), material = Enum.Material.SmoothPlastic, transparencia = 0 },
	oxido = { color = Color3.fromRGB(107, 74, 53), material = Enum.Material.SmoothPlastic, transparencia = 0 },
	paneles = { color = Color3.fromRGB(171, 175, 178), material = Enum.Material.Fabric, transparencia = 0 },
	pantalla = { color = Color3.fromRGB(63, 97, 111), material = Enum.Material.SmoothPlastic, transparencia = 0 },
	pantallas = { color = Color3.fromRGB(255, 255, 255), material = Enum.Material.SmoothPlastic, transparencia = 0 },
	papel = { color = Color3.fromRGB(238, 234, 224), material = Enum.Material.SmoothPlastic, transparencia = 0 },
	papel_amarillo = { color = Color3.fromRGB(245, 230, 128), material = Enum.Material.SmoothPlastic, transparencia = 0 },
	papel_rosa = { color = Color3.fromRGB(242, 178, 191), material = Enum.Material.SmoothPlastic, transparencia = 0 },
	pared = { color = Color3.fromRGB(224, 219, 202), material = Enum.Material.Plaster, transparencia = 0 },
	pared_azul = { color = Color3.fromRGB(140, 154, 158), material = Enum.Material.Plaster, transparencia = 0 },
	pared_clinica = { color = Color3.fromRGB(218, 217, 202), material = Enum.Material.Plaster, transparencia = 0 },
	pared_gris = { color = Color3.fromRGB(171, 175, 178), material = Enum.Material.Fabric, transparencia = 0 },
	pared_talleres = { color = Color3.fromRGB(191, 143, 122), material = Enum.Material.Plaster, transparencia = 0 },
	pared_verde = { color = Color3.fromRGB(182, 189, 161), material = Enum.Material.Plaster, transparencia = 0 },
	pasto = { color = Color3.fromRGB(76, 94, 43), material = Enum.Material.Grass, transparencia = 0 },
	persiana = { color = Color3.fromRGB(207, 200, 182), material = Enum.Material.SmoothPlastic, transparencia = 0 },
	piedra = { color = Color3.fromRGB(158, 148, 132), material = Enum.Material.Slate, transparencia = 0 },
	piel_maniqui = { color = Color3.fromRGB(222, 196, 168), material = Enum.Material.SmoothPlastic, transparencia = 0 },
	pintura_amarilla = { color = Color3.fromRGB(220, 169, 42), material = Enum.Material.SmoothPlastic, transparencia = 0 },
	pintura_auto = { color = Color3.fromRGB(255, 255, 255), material = Enum.Material.SmoothPlastic, transparencia = 0 },
	pintura_blanca = { color = Color3.fromRGB(233, 232, 226), material = Enum.Material.SmoothPlastic, transparencia = 0 },
	pintura_roja = { color = Color3.fromRGB(168, 50, 42), material = Enum.Material.SmoothPlastic, transparencia = 0 },
	pizarron = { color = Color3.fromRGB(237, 240, 242), material = Enum.Material.SmoothPlastic, transparencia = 0 },
	pizarron_verde = { color = Color3.fromRGB(30, 64, 46), material = Enum.Material.Slate, transparencia = 0 },
	plafon = { color = Color3.fromRGB(225, 223, 217), material = Enum.Material.Plaster, transparencia = 0 },
	plastico_amarillo = { color = Color3.fromRGB(232, 180, 35), material = Enum.Material.SmoothPlastic, transparencia = 0 },
	plastico_azul = { color = Color3.fromRGB(43, 93, 161), material = Enum.Material.SmoothPlastic, transparencia = 0 },
	plastico_beige = { color = Color3.fromRGB(210, 200, 174), material = Enum.Material.SmoothPlastic, transparencia = 0 },
	plastico_blanco = { color = Color3.fromRGB(230, 230, 225), material = Enum.Material.SmoothPlastic, transparencia = 0 },
	plastico_gris = { color = Color3.fromRGB(125, 130, 134), material = Enum.Material.SmoothPlastic, transparencia = 0 },
	plastico_naranja = { color = Color3.fromRGB(224, 122, 31), material = Enum.Material.SmoothPlastic, transparencia = 0 },
	plastico_rojo = { color = Color3.fromRGB(179, 38, 30), material = Enum.Material.SmoothPlastic, transparencia = 0 },
	plastico_verde = { color = Color3.fromRGB(47, 122, 69), material = Enum.Material.SmoothPlastic, transparencia = 0 },
	plumon_azul = { color = Color3.fromRGB(28, 50, 178), material = Enum.Material.SmoothPlastic, transparencia = 0 },
	plumon_rojo = { color = Color3.fromRGB(191, 22, 22), material = Enum.Material.SmoothPlastic, transparencia = 0 },
	rojo = { color = Color3.fromRGB(158, 13, 13), material = Enum.Material.SmoothPlastic, transparencia = 0 },
	rojo_luz = { color = Color3.fromRGB(255, 58, 38), material = Enum.Material.Neon, transparencia = 0 },
	rotulos = { color = Color3.fromRGB(255, 255, 255), material = Enum.Material.SmoothPlastic, transparencia = 0 },
	sangre = { color = Color3.fromRGB(255, 255, 255), material = Enum.Material.SmoothPlastic, transparencia = 0 },
	sombra = { color = Color3.fromRGB(255, 255, 255), material = Enum.Material.SmoothPlastic, transparencia = 0 },
	techo = { color = Color3.fromRGB(225, 223, 217), material = Enum.Material.Plaster, transparencia = 0 },
	tela_azul = { color = Color3.fromRGB(51, 80, 126), material = Enum.Material.Fabric, transparencia = 0 },
	tela_blanca = { color = Color3.fromRGB(233, 232, 228), material = Enum.Material.Fabric, transparencia = 0 },
	tela_gris = { color = Color3.fromRGB(112, 117, 123), material = Enum.Material.Fabric, transparencia = 0 },
	tela_naranja = { color = Color3.fromRGB(224, 112, 28), material = Enum.Material.Fabric, transparencia = 0 },
	tela_negra = { color = Color3.fromRGB(42, 42, 46), material = Enum.Material.Fabric, transparencia = 0 },
	tela_roja = { color = Color3.fromRGB(142, 35, 35), material = Enum.Material.Fabric, transparencia = 0 },
	tela_verde = { color = Color3.fromRGB(77, 107, 69), material = Enum.Material.Fabric, transparencia = 0 },
	tierra = { color = Color3.fromRGB(110, 88, 63), material = Enum.Material.Ground, transparencia = 0 },
	tragaluz = { color = Color3.fromRGB(133, 142, 148), material = Enum.Material.Glass, transparencia = 0 },
	verde_luz = { color = Color3.fromRGB(28, 230, 77), material = Enum.Material.Neon, transparencia = 0 },
	verde_salida = { color = Color3.fromRGB(56, 214, 107), material = Enum.Material.Neon, transparencia = 0 },
	vidrio = { color = Color3.fromRGB(169, 195, 204), material = Enum.Material.Glass, transparencia = 0.8 },
	vidrio_auto = { color = Color3.fromRGB(35, 48, 58), material = Enum.Material.Glass, transparencia = 0.18 },
	vidrio_esmerilado = { color = Color3.fromRGB(223, 232, 234), material = Enum.Material.Glass, transparencia = 0.28 },
	vidrio_oscuro = { color = Color3.fromRGB(69, 78, 86), material = Enum.Material.Glass, transparencia = 0 },
	vidrio_roto = { color = Color3.fromRGB(191, 216, 230), material = Enum.Material.Glass, transparencia = 0.6 },
	yeso = { color = Color3.fromRGB(228, 225, 216), material = Enum.Material.SmoothPlastic, transparencia = 0 },
	zoclo = { color = Color3.fromRGB(74, 85, 96), material = Enum.Material.SmoothPlastic, transparencia = 0 },
}

-- piezas de adorno: no estorban al caminar (libros, cristalería, charolas, polvo, manchas, letreros…)
local SIN_CHOQUE = {
	cristaleria = true, frascos = true, libros = true, charolas = true, polvo = true, rastro = true,
	reloj = true, lineas = true, letrero = true, camara = true, extintor = true, rejilla = true,
	letreros = true, hojas = true, basura = true, manchas = true, marcas = true, follaje = true, objetos = true,
	lamparas = true, emergencia = true, lectores = true, vidrios = true, cuarto_frio_bata = true, bata = true,
}

-- calcas del piso y de las paredes (vienen con textura transparente): tampoco estorban
local CALCAS = { sombra = true, calcas = true, sangre = true, hojarasca = true, rotulos = true, pantallas = true, malla = false }

-- grupos que nunca proyectan sombra (pisos, techos, plafones, cuadros de luz, letreros)
local SIN_SOMBRA = {
	piso = true, techo = true, lineas = true, pasto = true, terreno = true, andadores = true, zoclo = true,
	letreros = true, puertas = true, ventanas = true, fachada = true, vidrios = true,
}

local function estiloDe(nombre: string): (Estilo?, string, string?)
	local limpio = string.gsub(nombre, "_%d+$", "")
	local mejor: string? = nil
	for clave in MATERIALES do
		local n = #clave
		if #limpio >= n and string.sub(limpio, -n) == clave then
			local antes = string.sub(limpio, -n - 1, -n - 1)
			if (antes == "" or antes == "_") and (mejor == nil or n > #(mejor :: string)) then
				mejor = clave
			end
		end
	end
	if mejor == nil then
		return nil, limpio, nil
	end
	local grupo = string.sub(limpio, 1, math.max(0, #limpio - #mejor - 1))
	return MATERIALES[mejor], grupo, mejor
end

function ColoresEscenario.aplicar(raiz: Instance): number
	local cuantas = 0
	for _, d in raiz:GetDescendants() do
		if d:IsA("MeshPart") then
			local estilo, grupo, material = estiloDe(d.Name)
			d.Anchored = true
			if estilo then
				d.Color = estilo.color
				d.Material = estilo.material
				d.Transparency = estilo.transparencia
				d.CastShadow = estilo.material ~= Enum.Material.Neon and estilo.transparencia < 0.5
				cuantas += 1
			end
			-- el primer pedazo del nombre es el grupo (mesas, lockers, techo…)
			local primero = string.match(grupo, "^[^_]+") or grupo
			local calca = material ~= nil and CALCAS[material] == true
			-- manchas, sombras del piso, hojas y malla ciclónica son imágenes con partes transparentes
			if calca or material == "malla" or material == "follaje" then
				local cara = d:FindFirstChildOfClass("SurfaceAppearance")
				if cara then
					pcall(function() -- en Studio (barra de comandos) sí deja; en juego Roblox puede no permitirlo
						(cara :: any).AlphaMode = Enum.AlphaMode.Transparency
					end)
				end
				if calca then
					d.Transparency = 0.02 -- con esto Roblox suaviza las orillas de la mancha
				end
			end
			if SIN_CHOQUE[primero] or calca then
				d.CanCollide = false
				d.CanQuery = false
			end
			-- menos sombras: los adornos, lo chico, el piso y el techo no proyectan sombra (traba el juego)
			if calca or SIN_CHOQUE[primero] or SIN_SOMBRA[primero] or d.Size.Magnitude < 8 then
				d.CastShadow = false
			end
		end
	end
	return cuantas
end

return ColoresEscenario
