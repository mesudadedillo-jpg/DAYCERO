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
	acero = { color = Color3.fromRGB(108, 109, 115), material = Enum.Material.Metal, transparencia = 0 },
	aluminio = { color = Color3.fromRGB(178, 181, 186), material = Enum.Material.Metal, transparencia = 0 },
	amarillo = { color = Color3.fromRGB(242, 191, 22), material = Enum.Material.SmoothPlastic, transparencia = 0 },
	ambar = { color = Color3.fromRGB(242, 140, 13), material = Enum.Material.Neon, transparencia = 0 },
	asfalto = { color = Color3.fromRGB(97, 97, 101), material = Enum.Material.Asphalt, transparencia = 0 },
	biomasa = { color = Color3.fromRGB(13, 13, 13), material = Enum.Material.SmoothPlastic, transparencia = 0 },
	blanco = { color = Color3.fromRGB(235, 235, 230), material = Enum.Material.SmoothPlastic, transparencia = 0 },
	carbono = { color = Color3.fromRGB(22, 22, 22), material = Enum.Material.SmoothPlastic, transparencia = 0 },
	concreto = { color = Color3.fromRGB(140, 138, 130), material = Enum.Material.Concrete, transparencia = 0 },
	concreto_oscuro = { color = Color3.fromRGB(96, 95, 90), material = Enum.Material.Concrete, transparencia = 0 },
	corcho = { color = Color3.fromRGB(158, 115, 71), material = Enum.Material.Wood, transparencia = 0 },
	cromo = { color = Color3.fromRGB(199, 202, 204), material = Enum.Material.Metal, transparencia = 0 },
	cubierta_negra = { color = Color3.fromRGB(39, 39, 44), material = Enum.Material.SmoothPlastic, transparencia = 0 },
	cuerda = { color = Color3.fromRGB(209, 199, 173), material = Enum.Material.Fabric, transparencia = 0 },
	estadio = { color = Color3.fromRGB(184, 178, 168), material = Enum.Material.Concrete, transparencia = 0 },
	estadio_azul = { color = Color3.fromRGB(28, 64, 122), material = Enum.Material.SmoothPlastic, transparencia = 0 },
	fierro = { color = Color3.fromRGB(50, 53, 56), material = Enum.Material.Metal, transparencia = 0 },
	goma = { color = Color3.fromRGB(13, 13, 13), material = Enum.Material.SmoothPlastic, transparencia = 0 },
	hoja_seca = { color = Color3.fromRGB(128, 85, 28), material = Enum.Material.SmoothPlastic, transparencia = 0 },
	lamina = { color = Color3.fromRGB(191, 194, 197), material = Enum.Material.Metal, transparencia = 0 },
	lamina_gris = { color = Color3.fromRGB(128, 132, 135), material = Enum.Material.Metal, transparencia = 0 },
	lamina_oxido = { color = Color3.fromRGB(173, 142, 115), material = Enum.Material.CorrodedMetal, transparencia = 0 },
	lata_roja = { color = Color3.fromRGB(191, 13, 13), material = Enum.Material.Metal, transparencia = 0 },
	lente = { color = Color3.fromRGB(0, 0, 13), material = Enum.Material.Glass, transparencia = 0 },
	libro0 = { color = Color3.fromRGB(188, 89, 89), material = Enum.Material.SmoothPlastic, transparencia = 0 },
	libro1 = { color = Color3.fromRGB(97, 124, 179), material = Enum.Material.SmoothPlastic, transparencia = 0 },
	libro2 = { color = Color3.fromRGB(108, 160, 124), material = Enum.Material.SmoothPlastic, transparencia = 0 },
	libro3 = { color = Color3.fromRGB(203, 179, 108), material = Enum.Material.SmoothPlastic, transparencia = 0 },
	libro4 = { color = Color3.fromRGB(149, 108, 160), material = Enum.Material.SmoothPlastic, transparencia = 0 },
	libro5 = { color = Color3.fromRGB(225, 221, 211), material = Enum.Material.SmoothPlastic, transparencia = 0 },
	libro6 = { color = Color3.fromRGB(89, 89, 97), material = Enum.Material.SmoothPlastic, transparencia = 0 },
	lona_azul = { color = Color3.fromRGB(28, 64, 153), material = Enum.Material.Fabric, transparencia = 0 },
	lona_roja = { color = Color3.fromRGB(166, 22, 28), material = Enum.Material.Fabric, transparencia = 0 },
	loseta = { color = Color3.fromRGB(199, 196, 186), material = Enum.Material.CeramicTiles, transparencia = 0 },
	loseta_oscura = { color = Color3.fromRGB(108, 109, 115), material = Enum.Material.CeramicTiles, transparencia = 0 },
	luz = { color = Color3.fromRGB(242, 247, 255), material = Enum.Material.Neon, transparencia = 0 },
	madera = { color = Color3.fromRGB(128, 85, 46), material = Enum.Material.WoodPlanks, transparencia = 0 },
	madera_clara = { color = Color3.fromRGB(184, 143, 96), material = Enum.Material.Wood, transparencia = 0 },
	negro = { color = Color3.fromRGB(13, 13, 13), material = Enum.Material.SmoothPlastic, transparencia = 0 },
	pantalla = { color = Color3.fromRGB(63, 97, 111), material = Enum.Material.SmoothPlastic, transparencia = 0 },
	papel = { color = Color3.fromRGB(242, 242, 235), material = Enum.Material.SmoothPlastic, transparencia = 0 },
	papel_amarillo = { color = Color3.fromRGB(245, 230, 128), material = Enum.Material.SmoothPlastic, transparencia = 0 },
	papel_rosa = { color = Color3.fromRGB(242, 178, 191), material = Enum.Material.SmoothPlastic, transparencia = 0 },
	pared = { color = Color3.fromRGB(219, 214, 199), material = Enum.Material.Plaster, transparencia = 0 },
	pared_azul = { color = Color3.fromRGB(50, 81, 132), material = Enum.Material.Plaster, transparencia = 0 },
	pared_gris = { color = Color3.fromRGB(150, 154, 158), material = Enum.Material.Fabric, transparencia = 0 },
	pasto = { color = Color3.fromRGB(77, 96, 46), material = Enum.Material.Grass, transparencia = 0 },
	piedra = { color = Color3.fromRGB(158, 148, 132), material = Enum.Material.Slate, transparencia = 0 },
	pintura_amarilla = { color = Color3.fromRGB(237, 211, 89), material = Enum.Material.SmoothPlastic, transparencia = 0 },
	pintura_blanca = { color = Color3.fromRGB(237, 237, 234), material = Enum.Material.SmoothPlastic, transparencia = 0 },
	pizarron = { color = Color3.fromRGB(237, 240, 242), material = Enum.Material.SmoothPlastic, transparencia = 0 },
	plastico_azul = { color = Color3.fromRGB(89, 137, 196), material = Enum.Material.SmoothPlastic, transparencia = 0 },
	plastico_blanco = { color = Color3.fromRGB(224, 227, 230), material = Enum.Material.SmoothPlastic, transparencia = 0 },
	plastico_gris = { color = Color3.fromRGB(81, 85, 90), material = Enum.Material.SmoothPlastic, transparencia = 0 },
	plastico_naranja = { color = Color3.fromRGB(243, 170, 75), material = Enum.Material.SmoothPlastic, transparencia = 0 },
	plastico_rojo = { color = Color3.fromRGB(211, 80, 75), material = Enum.Material.SmoothPlastic, transparencia = 0 },
	plastico_verde = { color = Color3.fromRGB(97, 166, 118), material = Enum.Material.SmoothPlastic, transparencia = 0 },
	plumon_azul = { color = Color3.fromRGB(28, 50, 178), material = Enum.Material.SmoothPlastic, transparencia = 0 },
	plumon_rojo = { color = Color3.fromRGB(191, 22, 22), material = Enum.Material.SmoothPlastic, transparencia = 0 },
	rojo = { color = Color3.fromRGB(158, 13, 13), material = Enum.Material.SmoothPlastic, transparencia = 0 },
	rojo_luz = { color = Color3.fromRGB(230, 22, 13), material = Enum.Material.Neon, transparencia = 0 },
	sangre = { color = Color3.fromRGB(149, 39, 48), material = Enum.Material.SmoothPlastic, transparencia = 0 },
	techo = { color = Color3.fromRGB(230, 230, 224), material = Enum.Material.Pebble, transparencia = 0 },
	tela_blanca = { color = Color3.fromRGB(243, 243, 241), material = Enum.Material.Fabric, transparencia = 0 },
	tierra = { color = Color3.fromRGB(85, 64, 46), material = Enum.Material.Ground, transparencia = 0 },
	verde_luz = { color = Color3.fromRGB(28, 230, 77), material = Enum.Material.Neon, transparencia = 0 },
	verde_salida = { color = Color3.fromRGB(28, 153, 64), material = Enum.Material.Neon, transparencia = 0 },
	vidrio = { color = Color3.fromRGB(191, 216, 230), material = Enum.Material.Glass, transparencia = 0.75 },
	vidrio_esmerilado = { color = Color3.fromRGB(237, 243, 246), material = Enum.Material.Glass, transparencia = 0.4 },
	azulejo = { color = Color3.fromRGB(232, 234, 232), material = Enum.Material.CeramicTiles, transparencia = 0 },
	carton = { color = Color3.fromRGB(150, 112, 72), material = Enum.Material.Cardboard, transparencia = 0 },
	follaje = { color = Color3.fromRGB(62, 96, 48), material = Enum.Material.LeafyGrass, transparencia = 0 },
	ladrillo = { color = Color3.fromRGB(150, 78, 58), material = Enum.Material.Brick, transparencia = 0 },
	metal_casillero = { color = Color3.fromRGB(110, 120, 130), material = Enum.Material.DiamondPlate, transparencia = 0 },
	piel_maniqui = { color = Color3.fromRGB(222, 196, 168), material = Enum.Material.SmoothPlastic, transparencia = 0 },
	pizarron_verde = { color = Color3.fromRGB(30, 64, 46), material = Enum.Material.Slate, transparencia = 0 },
	plastico_amarillo = { color = Color3.fromRGB(236, 186, 40), material = Enum.Material.SmoothPlastic, transparencia = 0 },
	plastico_beige = { color = Color3.fromRGB(214, 204, 178), material = Enum.Material.SmoothPlastic, transparencia = 0 },
	tela_roja = { color = Color3.fromRGB(140, 26, 26), material = Enum.Material.Fabric, transparencia = 0 },
	tela_azul = { color = Color3.fromRGB(60, 78, 120), material = Enum.Material.Fabric, transparencia = 0 },
	vidrio_roto = { color = Color3.fromRGB(191, 216, 230), material = Enum.Material.Glass, transparencia = 0.6 },
	zoclo = { color = Color3.fromRGB(129, 144, 158), material = Enum.Material.SmoothPlastic, transparencia = 0 },
}

-- piezas de adorno: no estorban al caminar (libros, cristalería, charolas, polvo, manchas, letreros…)
local SIN_CHOQUE = {
	cristaleria = true, frascos = true, libros = true, charolas = true, polvo = true, rastro = true,
	reloj = true, lineas = true, letrero = true, camara = true, extintor = true, rejilla = true,
	letreros = true, hojas = true, basura = true, manchas = true, marcas = true, follaje = true, objetos = true,
	lamparas = true, emergencia = true, lectores = true, vidrios = true, cuarto_frio_bata = true, bata = true,
}

-- grupos que nunca proyectan sombra (pisos, techos, plafones, cuadros de luz, letreros)
local SIN_SOMBRA = {
	piso = true, techo = true, lineas = true, pasto = true, terreno = true, andadores = true, zoclo = true,
	letreros = true, puertas = true, ventanas = true, fachada = true, vidrios = true,
}

local function estiloDe(nombre: string): (Estilo?, string)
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
		return nil, limpio
	end
	local grupo = string.sub(limpio, 1, math.max(0, #limpio - #mejor - 1))
	return MATERIALES[mejor], grupo
end

function ColoresEscenario.aplicar(raiz: Instance): number
	local cuantas = 0
	for _, d in raiz:GetDescendants() do
		if d:IsA("MeshPart") then
			local estilo, grupo = estiloDe(d.Name)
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
			if SIN_CHOQUE[primero] then
				d.CanCollide = false
				d.CanQuery = false
			end
			-- menos sombras: los adornos, lo chico, el piso y el techo no proyectan sombra (traba el juego)
			if SIN_CHOQUE[primero] or SIN_SOMBRA[primero] or d.Size.Magnitude < 8 then
				d.CastShadow = false
			end
		end
	end
	return cuantas
end

return ColoresEscenario
