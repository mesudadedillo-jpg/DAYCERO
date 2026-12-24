--!nocheck
-- Día Cero: Carne y Acero · AnimacionesObjetos > Cliente
--
-- CÓMO HACERLO FUNCIONAR (los pasos completos están en el script LEEME de esta carpeta)
--   1. Importa DiaCero_Objetos_v2.fbx (Avatar > Importar 3D) y arrastra lo importado a ReplicatedStorage > ObjetosDiaCero.
--   2. Clic derecho en ReplicatedStorage > Insertar desde archivo > DiaCero_Animaciones.rbxmx.
--   3. Dale Play.
--   Para verlas todas en fila: en ReplicatedStorage > AnimacionesObjetos marca el valor Muestrario y dale Play.
--
-- QUÉ HACE: el script Visuales_Cliente de tu juego pone la malla entera de cada objeto. Cuando esa malla tiene que moverse,
-- este script la esconde y pone en su lugar las piezas sueltas, que mueve el módulo Reproductor. Al terminar, vuelve la malla entera.
-- Solo mueve lo que se ve: no cambia choques, daño ni quién puede abrir qué.
--
-- PARA PONER UN OBJETO ANIMADO DONDE QUIERAS, sin programar: crea una Part y agrégale dos atributos de texto,
--   ObjetoDiaCero = lockers      Animacion = golpes

-- ---------- lo que puedes cambiar ----------
local SIEMPRE = { -- se repite mientras el objeto está cerca
	camara_seguridad = "vigilar",
	capsula_medica = "activa",
	dron_mensajero = "volar",
	expendedora = "parpadear",
	jeringa_infectada = "flotar",
	jeringa_milagrosa = "flotar",
	maletin_bark = "pensar",
	quiste = "latir",
}
local AL_USAR = { -- una vez, cuando usas su ProximityPrompt (la tecla E)
	barricada = "golpes",
	camara_seguridad = "hackeada",
	capsula_medica = "dispensar",
	expendedora = "vender",
	extintor_pared = "abrir",
	lockers = "abrir",
	maletin_bark = "hablar",
	quiste = "alterado",
}
local AL_PISAR = { trampa_piso = "cerrar" } -- una vez, cuando alguien pasa encima
local DISTANCIA = 70 -- studs: más lejos se queda quieto, para no gastar en celular
-- -------------------------------------------

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local Workspace = game:GetService("Workspace")
local ProximityPromptService = game:GetService("ProximityPromptService")

local carpeta = script.Parent
local R = require(carpeta:WaitForChild("Reproductor"))
if not ReplicatedStorage:WaitForChild("ObjetosDiaCero", 30) then
	warn("[AnimacionesObjetos] Falta la carpeta ReplicatedStorage > ObjetosDiaCero con lo importado de DiaCero_Objetos_v2.fbx")
	return
end

local vivos = {} -- malla entera -> { o = objeto montado o nil, accion = bool }

local function entrar(malla)
	if vivos[malla] or not malla:IsA("BasePart") or not R.Datos[malla.Name] then
		return
	end
	vivos[malla] = { trans = malla.Transparency }
end

local function soltar(malla, v)
	if v.o then
		v.o:destruir()
		v.o = nil
	end
	v.accion = nil
	malla.Transparency = v.trans
end

local function V3Magnitud(m)
	return math.sqrt(m[1] * m[1] + m[2] * m[2] + m[3] * m[3])
end

-- cambia la malla entera por las piezas y toca un clip
local function tocar(malla, v, clip, repetir)
	if not v.o then
		local d = R.Datos[malla.Name]
		v.o = R.montar(malla.Name, malla.Parent, malla.CFrame, malla.Size.Magnitude / V3Magnitud(d.medida))
		if not v.o then
			return false
		end
		malla.Transparency = 1
	end
	v.o.completo = true
	return v.o:tocar(clip, repetir, function()
		v.accion = nil
		if SIEMPRE[malla.Name] then
			v.o:tocar(SIEMPRE[malla.Name], true)
		else
			soltar(malla, v)
		end
	end)
end

local function accionar(malla, clip)
	local v = vivos[malla]
	if v and clip and not v.accion then
		v.accion = tocar(malla, v, clip, false) or nil
	end
end

task.spawn(function()
	local visuales = Workspace:WaitForChild("VisualesLocales", 60) -- la crea Visuales_Cliente
	if not visuales then
		return
	end
	visuales.ChildAdded:Connect(entrar)
	for _, m in ipairs(visuales:GetChildren()) do
		entrar(m)
	end
	visuales.ChildRemoved:Connect(function(m)
		if vivos[m] then
			soltar(m, vivos[m])
			vivos[m] = nil
		end
	end)
end)

-- el prompt pertenece al objeto original: se anima el visual que está más cerca de él
ProximityPromptService.PromptTriggered:Connect(function(prompt)
	local padre = prompt.Parent
	local lugar = padre and ((padre:IsA("Attachment") and padre.WorldPosition) or (padre:IsA("BasePart") and padre.Position) or (padre:IsA("Model") and padre:GetPivot().Position))
	if not lugar then
		return
	end
	local mejor, dist = nil, 9
	for malla in pairs(vivos) do
		local d = (malla.Position - lugar).Magnitude
		if AL_USAR[malla.Name] and d < dist then
			mejor, dist = malla, d
		end
	end
	if mejor then
		accionar(mejor, AL_USAR[mejor.Name])
	end
end)

-- objetos sueltos: una Part con los atributos ObjetoDiaCero y Animacion
local sueltos = {}
local function revisar(i)
	if not i:IsA("BasePart") or sueltos[i] then
		return
	end
	local n = i:GetAttribute("ObjetoDiaCero")
	local d = n and R.Datos[n]
	if not d then
		return
	end
	local esc = i.Size.Y / d.medida[2]
	local o = R.montar(n, Workspace, i.CFrame, esc)
	if o then
		sueltos[i] = o
		i.Transparency = 1
		local function poner()
			o:quieto()
			o:tocar(i:GetAttribute("Animacion") or SIEMPRE[n] or R.clips(n)[1], true)
		end
		poner()
		i:GetAttributeChangedSignal("Animacion"):Connect(poner)
	end
end
Workspace.DescendantAdded:Connect(function(i)
	task.defer(revisar, i)
end)
Workspace.DescendantRemoving:Connect(function(i)
	if sueltos[i] then
		sueltos[i]:destruir()
		sueltos[i] = nil
	end
end)
for _, i in ipairs(Workspace:GetDescendants()) do
	revisar(i)
end

local reloj = 0
RunService.RenderStepped:Connect(function(dt)
	local camara = Workspace.CurrentCamera
	if not camara then
		return
	end
	local ojo = camara.CFrame.Position
	reloj = reloj + dt
	local pisar = reloj > 0.1
	if pisar then
		reloj = 0
	end
	for malla, v in pairs(vivos) do
		local cerca = (malla.Position - ojo).Magnitude < DISTANCIA
		if not cerca then
			if v.o then
				soltar(malla, v)
			end
		else
			if pisar and AL_PISAR[malla.Name] and not v.accion then
				for _, j in ipairs(Players:GetPlayers()) do
					local raiz = j.Character and j.Character:FindFirstChild("HumanoidRootPart")
					if raiz and (raiz.Position - malla.Position).Magnitude < math.max(4, malla.Size.X * 0.6) then
						accionar(malla, AL_PISAR[malla.Name])
						break
					end
				end
			end
			if not v.o and SIEMPRE[malla.Name] and not v.falta then
				v.falta = not tocar(malla, v, SIEMPRE[malla.Name], true) -- si no están sus piezas, se queda la malla entera
			end
			if v.o then
				v.o.centro = malla.CFrame
				v.o:avanzar(dt)
			end
		end
	end
	for i, o in pairs(sueltos) do
		if (i.Position - ojo).Magnitude < DISTANCIA * 2 then
			o.centro = i.CFrame
			o:avanzar(dt)
		end
	end
end)

-- ---------- Muestrario: los 13 en fila frente a ti, cada uno con todas sus animaciones ----------
local muestra = carpeta:FindFirstChild("Muestrario")
if muestra and muestra.Value then
	local yo = Players.LocalPlayer
	local raiz = (yo.Character or yo.CharacterAdded:Wait()):WaitForChild("HumanoidRootPart")
	task.wait(1)
	local nombres, x = {}, -45
	for n in pairs(R.Datos) do
		table.insert(nombres, n)
	end
	table.sort(nombres)
	local frente = CFrame.new(raiz.Position - Vector3.new(0, 3, 0)) * CFrame.Angles(0, select(2, raiz.CFrame:ToOrientation()), 0)
	for _, n in ipairs(nombres) do
		local m = R.Datos[n].medida
		local esc = math.max(3.3, 3 / math.max(m[1], m[2], m[3]))
		local ancho = math.max(m[1], m[3]) * esc
		x = x + ancho / 2
		local o = R.montar(n, Workspace, frente * CFrame.new(x, m[2] * esc / 2, -26) * CFrame.Angles(0, -math.pi / 2, 0), esc)
		x = x + ancho / 2 + 2.5
		if o then
			local pos = Instance.new("Part")
			pos.Anchored, pos.CanCollide, pos.Transparency, pos.Size = true, false, 1, Vector3.new(0.2, 0.2, 0.2)
			pos.CFrame = o.centro * CFrame.new(0, m[2] * esc / 2 + 1.6, 0)
			pos.Parent = o.carpeta
			local cartel = Instance.new("BillboardGui")
			cartel.Size, cartel.AlwaysOnTop = UDim2.fromScale(7, 1.4), true
			local texto = Instance.new("TextLabel")
			texto.Size, texto.BackgroundTransparency, texto.TextScaled, texto.TextColor3, texto.TextStrokeTransparency = UDim2.fromScale(1, 1), 1, true, Color3.new(1, 1, 1), 0.3
			texto.Parent = cartel
			cartel.Parent = pos
			local clips, k = R.clips(n), 0
			o.completo = true
			local function sigue()
				k = k % #clips + 1
				texto.Text = n .. " · " .. clips[k]
				o:tocar(clips[k], false, function()
					task.delay(0.6, sigue)
				end)
			end
			sigue()
			RunService.RenderStepped:Connect(function(dt)
				o:avanzar(dt)
			end)
		else
			warn("[AnimacionesObjetos] No encontré las piezas de " .. n .. " en ReplicatedStorage > ObjetosDiaCero")
		end
	end
end
