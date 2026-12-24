--!strict
-- Día Cero: Carne y Acero · AnimacionesPersonajes > Probador
--
-- Para manejar a cualquiera de los 15 en tu propio mapa, sin tocar tus scripts: escribe su nombre en el valor ProbarA de esta carpeta (por ejemplo
-- gancho) y dale Play. Solo tú te ves así. No hace daño: es para ver cómo se mueven y cómo se ven sus ataques. Déjalo vacío antes de publicar.
--   Clic: golpe · F: golpe fuerte o mordida · Z, X, C: habilidades · Q: rodar · Shift: correr · N: el siguiente personaje
--   En el celular salen los botones en la pantalla.

local CollectionService = game:GetService("CollectionService")
local ContextActionService = game:GetService("ContextActionService")
local Players = game:GetService("Players")
local RunService = game:GetService("RunService")
local UserInputService = game:GetService("UserInputService")

local carpeta = script.Parent :: Instance
local valor = carpeta:WaitForChild("ProbarA") :: StringValue
if valor.Value == "" then
	return
end

local R = (require :: any)(carpeta:WaitForChild("Reproductor"))
local H = (require :: any)(carpeta:WaitForChild("Habilidades"))
local Reglas = (require :: any)(carpeta:WaitForChild("Reglas"))
local STUDS = 1 / Reglas.metros_por_stud -- las velocidades de las reglas van en metros por segundo
local TODOS = { "josh", "vale", "elena", "sofia", "mateo", "estudiante", "comun", "corredor", "bata", "guardia", "gancho", "caminante", "crisol", "eco", "alfa" }

local yo = Players.LocalPlayer
local quien = if H.reglas(valor.Value) then valor.Value else "josh"
local corre = false
local libre = 0 -- cuándo puede hacer otra cosa
local turno = 0
local falta: { [string]: number } = {} -- cuándo vuelve cada habilidad
local tramo: { v: number, hasta: number }? = nil -- hacia el frente, a esta velocidad

-- ---------- letrero ----------
local gui = Instance.new("ScreenGui")
gui.Name = "ProbadorDiaCero"
gui.ResetOnSpawn = false
local texto = Instance.new("TextLabel")
texto.BackgroundColor3 = Color3.fromRGB(14, 17, 20)
texto.BackgroundTransparency = 0.35
texto.TextColor3 = Color3.new(1, 1, 1)
texto.Font = Enum.Font.GothamMedium
texto.TextSize = 14
texto.TextXAlignment = Enum.TextXAlignment.Left
texto.RichText = true
texto.AutomaticSize = Enum.AutomaticSize.XY
texto.Position = UDim2.fromOffset(12, 60)
local orilla = Instance.new("UIPadding")
orilla.PaddingLeft, orilla.PaddingRight = UDim.new(0, 10), UDim.new(0, 10)
orilla.PaddingTop, orilla.PaddingBottom = UDim.new(0, 8), UDim.new(0, 8)
orilla.Parent = texto
texto.Parent = gui
gui.Parent = yo:WaitForChild("PlayerGui")

local function pinta()
	local r = H.reglas(quien)
	local L = { `<b>{r.nombre}</b>  ·  {r.vida} de vida` }
	for _, k in { "z", "x", "c" } do
		local s = (falta[k] or 0) - os.clock()
		table.insert(L, `{string.upper(k)}  {Reglas.habilidades[r[k]].nombre}` .. (if s > 0 then `  ({math.ceil(s)} s)` else ""))
	end
	if UserInputService.KeyboardEnabled then
		table.insert(L, "Clic golpe · F fuerte · Q rodar · Shift correr · N otro personaje")
	end
	texto.Text = table.concat(L, "\n")
end

-- ---------- el personaje ----------
local function cuerpo(): (Model?, Humanoid?, BasePart?)
	local p = yo.Character
	local h = p and p:FindFirstChildOfClass("Humanoid")
	local raiz = p and p:FindFirstChild("HumanoidRootPart")
	return p, h, if raiz and raiz:IsA("BasePart") then raiz else nil
end
local function vestir()
	local p = yo.Character
	if not p then
		return
	end
	p:WaitForChild("HumanoidRootPart", 10)
	p:SetAttribute("Quien", quien)
	CollectionService:AddTag(p, "PersonajeDiaCero")
	pinta()
end
yo.CharacterAdded:Connect(function()
	task.defer(vestir)
end)
task.spawn(vestir)

local function empieza(paso: any)
	tramo = if paso.avanza then { v = paso.avanza * STUDS, hasta = os.clock() + (paso.por or paso.dura) } else nil
end
local function hacer(que: string)
	local p, _, raiz = cuerpo()
	if not p or not raiz or os.clock() < libre then
		return
	end
	local r = H.reglas(quien)
	local dura = 0
	if que == "rodar" then
		local E = Reglas.humano.esquivar
		dura = E.dura
		R.pedir(p, "rodar", E.dura * 1.04)
		tramo = { v = E.distancia / E.dura * STUDS, hasta = os.clock() + E.dura }
	elseif que == "golpe" or que == "fuerte" then
		turno += 1
		local pasos = H.golpe(quien, que, turno)
		dura = H.actuar(p, pasos, empieza)
	else
		if (falta[que] or 0) > os.clock() then
			return
		end
		falta[que] = os.clock() + Reglas.habilidades[r[que]].enfria
		dura = math.min(4, (H.usar(p, que, empieza)))
	end
	libre = os.clock() + dura
end
local function siguiente()
	local k = table.find(TODOS, quien) or 0
	quien = TODOS[k % #TODOS + 1]
	falta = {}
	libre = 0
	tramo = nil
	local p = yo.Character
	if p then
		R.pedir(p, nil)
		p:SetAttribute("Quien", quien)
	end
	pinta()
end

-- ---------- controles ----------
local function boton(nombre: string, titulo: string, donde: UDim2, f: (si: boolean) -> (), ...: any)
	ContextActionService:BindAction("DiaCero_" .. nombre, function(_, estado: Enum.UserInputState)
		if estado == Enum.UserInputState.Begin or estado == Enum.UserInputState.End then
			f(estado == Enum.UserInputState.Begin)
		end
		return Enum.ContextActionResult.Pass
	end, true, ...)
	ContextActionService:SetTitle("DiaCero_" .. nombre, titulo)
	ContextActionService:SetPosition("DiaCero_" .. nombre, donde)
end
local function al(que: string): (boolean) -> ()
	return function(si)
		if si then
			hacer(que)
		end
	end
end
boton("golpe", "Golpe", UDim2.new(1, -170, 1, -140), al("golpe"), Enum.UserInputType.MouseButton1)
boton("fuerte", "Fuerte", UDim2.new(1, -230, 1, -85), al("fuerte"), Enum.KeyCode.F)
boton("rodar", "Rodar", UDim2.new(1, -230, 1, -195), al("rodar"), Enum.KeyCode.Q)
boton("z", "Z", UDim2.new(1, -170, 1, -210), al("z"), Enum.KeyCode.Z)
boton("x", "X", UDim2.new(1, -110, 1, -235), al("x"), Enum.KeyCode.X)
boton("c", "C", UDim2.new(1, -50, 1, -235), al("c"), Enum.KeyCode.C)
boton("correr", "Correr", UDim2.new(0, 20, 1, -250), function(si)
	corre = if UserInputService.TouchEnabled and not UserInputService.KeyboardEnabled then (if si then not corre else corre) else si
end, Enum.KeyCode.LeftShift)
boton("otro", "Otro", UDim2.new(0, 80, 1, -250), function(si)
	if si then
		siguiente()
	end
end, Enum.KeyCode.N)

local reloj = 0
RunService.PreSimulation:Connect(function(dt)
	local _, h, raiz = cuerpo()
	if not h or not raiz then
		return
	end
	local r = H.reglas(quien)
	local quieto = os.clock() < libre
	h.WalkSpeed = if quieto then 0 else (if corre then r.correr else r.caminar) * STUDS
	local t = tramo
	if t then
		if os.clock() > t.hasta then
			tramo = nil
		else
			local v = raiz.CFrame.LookVector * t.v
			raiz.AssemblyLinearVelocity = Vector3.new(v.X, raiz.AssemblyLinearVelocity.Y, v.Z)
		end
	end
	reloj += dt
	if reloj > 0.25 then
		reloj = 0
		pinta()
	end
end)
