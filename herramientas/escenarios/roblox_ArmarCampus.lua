--!strict
-- ArmarCampus (ModuleScript, en ReplicatedStorage)
-- Acomoda las piezas del campus (Workspace > Campus) en su lugar, como en la página: el edificio piso por piso,
-- la explanada, el gimnasio, la cafetería, la biblioteca y, tres metros abajo, los talleres y el estacionamiento.
-- Cada pieza se importa como modelo con el nombre del archivo (edificio_piso1, explanada…). El importador de Roblox
-- deja cada una donde cae; aquí se mide cada modelo, se saca la escala (metros a studs) y se mueve a su posición.
-- Uso en la barra de comandos de Studio:  require(game.ReplicatedStorage.ArmarCampus).armar(workspace.Campus)
-- Generado desde herramientas/escenarios/construir_lugares.py (medidas en metros, ejes de Roblox: Y arriba).

local ArmarCampus = {}

type Pieza = { centro: Vector3, tam: Vector3 }

local PIEZAS: { [string]: Pieza } = {
	suelo = { centro = Vector3.new(10.0, -1.098, 40.0), tam = Vector3.new(240.0, 4.245, 206.0) },
	edificio_piso1 = { centro = Vector3.new(2.922, 1.94, -11.61), tam = Vector3.new(72.155, 4.12, 24.131) },
	edificio_piso2 = { centro = Vector3.new(2.922, 5.94, -11.713), tam = Vector3.new(72.155, 4.12, 23.925) },
	edificio_piso3 = { centro = Vector3.new(2.922, 9.94, -11.713), tam = Vector3.new(72.155, 4.12, 23.925) },
	edificio_piso4 = { centro = Vector3.new(2.922, 13.94, -11.713), tam = Vector3.new(72.155, 4.12, 23.925) },
	edificio_piso5 = { centro = Vector3.new(2.922, 17.94, -11.713), tam = Vector3.new(72.155, 4.12, 23.925) },
	edificio_escaleras = { centro = Vector3.new(17.342, 9.9, -15.738), tam = Vector3.new(44.535, 20.2, 15.475) },
	edificio_fachada = { centro = Vector3.new(3.0, 11.375, -10.679), tam = Vector3.new(72.8, 23.05, 26.642) },
	explanada = { centro = Vector3.new(0.0, 5.95, 37.3), tam = Vector3.new(64.0, 13.7, 74.6) },
	talleres = { centro = Vector3.new(78.0, 0.428, 40.0), tam = Vector3.new(38.0, 7.412, 36.0) },
	estacionamiento = { centro = Vector3.new(92.0, 1.007, 88.443), tam = Vector3.new(60.08, 8.255, 40.966) },
	gimnasio = { centro = Vector3.new(-72.0, 4.525, 32.0), tam = Vector3.new(38.0, 9.291, 28.0) },
	cafeteria = { centro = Vector3.new(-58.0, 1.79, -14.0), tam = Vector3.new(12.2, 3.78, 16.2) },
	biblioteca = { centro = Vector3.new(-6.0, 1.69, -52.0), tam = Vector3.new(16.2, 3.58, 12.2) },
}

local function cajaDe(inst: Instance): (CFrame?, Vector3?)
	if inst:IsA("Model") then
		return inst:GetBoundingBox()
	elseif inst:IsA("BasePart") then
		return inst.CFrame, inst.Size
	end
	return nil, nil
end

local function mover(inst: Instance, delta: Vector3)
	if inst:IsA("Model") then
		inst:PivotTo(inst:GetPivot() + delta)
	elseif inst:IsA("BasePart") then
		inst.CFrame = inst.CFrame + delta
	end
end

-- Devuelve cuántas piezas acomodó. Avisa en la salida si falta alguna o si una salió girada.
function ArmarCampus.armar(carpeta: Instance): number
	-- 1) la escala: la mediana de tamaño medido / tamaño en metros (el eje más largo de cada pieza)
	local escalas: { number } = {}
	for nombre, p in PIEZAS do
		local hijo = carpeta:FindFirstChild(nombre)
		if hijo then
			local _, tam = cajaDe(hijo)
			if tam then
				local largo = math.max(p.tam.X, p.tam.Y, p.tam.Z)
				table.insert(escalas, math.max(tam.X, tam.Y, tam.Z) / largo)
			end
		end
	end
	if #escalas == 0 then
		warn("ArmarCampus: no encontré ninguna pieza dentro de " .. carpeta:GetFullName())
		return 0
	end
	table.sort(escalas)
	local escala = escalas[math.ceil(#escalas / 2)]
	-- 2) mover cada pieza para que su centro quede donde va
	local cuantas = 0
	for nombre, p in PIEZAS do
		local hijo = carpeta:FindFirstChild(nombre)
		if not hijo then
			warn("ArmarCampus: falta " .. nombre)
			continue
		end
		local cf, tam = cajaDe(hijo)
		if cf and tam then
			local esperado = p.tam * escala
			if math.abs(tam.X - esperado.X) > 0.05 * esperado.X + 1 or math.abs(tam.Z - esperado.Z) > 0.05 * esperado.Z + 1 then
				warn(("ArmarCampus: %s no mide lo esperado (¿se importó girado?): %s contra %s"):format(nombre, tostring(tam), tostring(esperado)))
			end
			mover(hijo, p.centro * escala - cf.Position)
			cuantas += 1
		end
	end
	print(("ArmarCampus: %d piezas acomodadas (escala %.3f studs por metro)"):format(cuantas, escala))
	return cuantas
end

return ArmarCampus
