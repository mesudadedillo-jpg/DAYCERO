--!strict
-- Día Cero: Carne y Acero · AnimacionesPersonajes > Cliente  (corre solo en la pantalla de cada jugador)
--
-- QUÉ HACE: a todo lo que tenga la etiqueta PersonajeDiaCero le pone encima el modelo de ese personaje y lo anima. No cambia choques, vida ni daño:
-- eso sigue en tu servidor. Si todavía no importas el modelo, anima al R15 que haya o pone un muñeco de bloques: así puedes probar desde ya.
--
-- PARA PONERLE UN PERSONAJE A ALGUIEN (desde un script del servidor):
--   game:GetService("CollectionService"):AddTag(personaje, "PersonajeDiaCero")
--   personaje:SetAttribute("Quien", "josh")            -- josh vale elena sofia mateo estudiante comun corredor bata guardia gancho caminante crisol eco alfa
-- `personaje` puede ser el Character de un jugador, un Model con PrimaryPart o una sola Part (para bots sin Humanoid).
-- Caminar, trotar y correr salen solos según qué tan rápido se mueva (y de lado o para atrás, si no va de frente). Para lo demás:
--   local R = require(game.ReplicatedStorage.AnimacionesPersonajes.Reproductor)
--   R.pedir(personaje, "ataque", 0.9)                  -- dura 0.9 s y vuelve a lo que hacía
--   R.pedir(personaje, "agarrado", nil, true)          -- se repite…
--   R.pedir(personaje, nil)                            -- …hasta que lo cortes
--   R.convertir(personaje, "comun")                    -- se infecta a la vista de todos; regresa los segundos que tarda
-- Otros atributos: Quieto = "alerta" (cómo se para) y ManoVacia = true (esconde lo que trae en la mano, para cuando agarre un arma).

local CollectionService = game:GetService("CollectionService")
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")

-- ---------- lo que puedes cambiar ----------
local ESCALA = 3.3 -- studs por metro (la misma de los objetos)
local CARPETA_MODELOS = "PersonajesDiaCero" -- en ReplicatedStorage: los modelos importados, cada uno con el nombre de su personaje
local LEJOS = 180 -- studs: más allá se animan a menos cuadros
local ETIQUETA = "PersonajeDiaCero"

local carpeta = script.Parent :: Instance
local R = (require :: any)(carpeta:WaitForChild("Reproductor"))
local Muneco = (require :: any)(carpeta:WaitForChild("Muneco"))

local FUNDE = 0.45 -- segundos que tarda en cambiar de cuerpo al convertirse

type Vivo = {
	copia: Model?, rel: CFrame, p: any, antes: Vector3, velocidad: number, lado: number, junto: number, aparece: number,
	cambios: { RBXScriptConnection }, tapadas: { [Instance]: number }, telas: { [BasePart]: number }, manos: { BasePart }, conMano: boolean?,
	vista: CFrame, desde: CFrame, hasta: CFrame, tramo: number, cuando: number, pausa: number,
}
local vivos: { [Instance]: Vivo } = (require :: any)(carpeta:WaitForChild("Vivos"))
local saliendo: { { v: Vivo, i: Instance, t: number } } = {} -- los cuerpos de antes, mientras se desvanecen

local visibles = Instance.new("Folder")
visibles.Name = "PersonajesVisibles"
visibles.Parent = workspace

local function cuerpoDe(i: Instance): BasePart?
	if i:IsA("BasePart") then
		return i
	elseif i:IsA("Model") then
		local h = i:FindFirstChild("HumanoidRootPart")
		return if h and h:IsA("BasePart") then h else i.PrimaryPart
	end
	return nil
end

-- a qué distancia del centro del cuerpo está el piso (si tu bot flota o su Part no llega al suelo, dale un atributo Piso con esos studs)
local function hastaElPiso(i: Instance, c: BasePart): number
	local p = i:GetAttribute("Piso")
	if type(p) == "number" then
		return p
	end
	local h = i:FindFirstChildOfClass("Humanoid")
	return c.Size.Y / 2 + (if h then h.HipHeight else 0)
end

-- los bots son muchos: si está importado su modelo ligero (comun_ligero, estudiante_ligero…), llevan ese para que corra bien en un celular
local function molde(quien: string, bot: boolean?): Model?
	local f = ReplicatedStorage:FindFirstChild(CARPETA_MODELOS)
	if not f then
		return nil
	end
	local normal, ligero = f:FindFirstChild(quien), f:FindFirstChild(quien .. "_ligero")
	local m = if bot then ligero or normal else normal or ligero
	return if m and m:IsA("Model") then m else nil
end

-- deja el modelo del tamaño correcto y dice cómo va puesto respecto al piso donde está parado
local function medir(m: Model, quien: string): CFrame?
	local alto, pierna = R.medidas(quien)
	local ahora = R.pierna(m)
	if not ahora then
		return nil
	end
	m:ScaleTo(m:GetScale() * pierna * ESCALA / ahora)
	local ejes = R.ejes(m)
	if not ejes then
		return nil
	end
	local piso = ejes * CFrame.new(0, -alto * ESCALA, 0)
	return piso:ToObjectSpace(m:GetPivot())
end

-- todas sus mallas unidas a la que trae los huesos: solo así Roblox las dobla con el mismo esqueleto
local function unir(m: Model)
	local hueso = m:FindFirstChildWhichIsA("Bone", true)
	local base = hueso and hueso:FindFirstAncestorWhichIsA("BasePart")
	if not base then
		return
	end
	local pares: { { BasePart } } = {}
	for _, x in m:GetDescendants() do
		if (x:IsA("JointInstance") or x:IsA("WeldConstraint")) and x.Part0 and x.Part1 then
			table.insert(pares, { x.Part0 :: BasePart, x.Part1 :: BasePart })
		end
	end
	local juntas: { [BasePart]: boolean } = { [base] = true }
	local sigue = true
	while sigue do
		sigue = false
		for _, q in pares do
			if juntas[q[1]] ~= juntas[q[2]] then
				juntas[q[1]], juntas[q[2]] = true, true
				sigue = true
			end
		end
	end
	for _, x in m:GetDescendants() do
		if x:IsA("MeshPart") and not juntas[x] then
			local w = Instance.new("WeldConstraint")
			w.Part0, w.Part1 = base, x
			w.Parent = x
		end
	end
end

-- que no estorbe ni choque, y cómo se ve cada malla. Regresa qué tan transparente es cada una
local function preparar(m: Model, quien: string): ({ [BasePart]: number }, { BasePart })
	local telas: { [BasePart]: number } = {}
	local manos: { BasePart } = {}
	local color, claro = R.vidrio(quien)
	for _, x in m:GetDescendants() do
		if x:IsA("Humanoid") then
			x.DisplayDistanceType = Enum.HumanoidDisplayDistanceType.None
			x.HealthDisplayType = Enum.HumanoidHealthDisplayType.AlwaysOff
			x.EvaluateStateMachine = false
		elseif x:IsA("BasePart") then
			x.Anchored = true
			x.CanCollide = false
			x.CanQuery = false
			x.CanTouch = false
			x.Massless = true
			if x:IsA("MeshPart") then
				local vidrio = string.find(x.Name, "^vidrio") ~= nil
				if vidrio then -- los lentes, la baba y el saco del Crisol
					local s = x:FindFirstChildOfClass("SurfaceAppearance")
					if s then
						s:Destroy()
					end
					x.TextureID = ""
					x.Material = Enum.Material.Glass
					if color then
						x.Color = color
					end
				else
					pcall(function()
						(x :: any).DoubleSided = true -- el cabello y las orillas de la ropa se ven por los dos lados
					end)
				end
				if string.find(x.Name, "^mano") then
					table.insert(manos, x)
				end
				telas[x] = if vidrio then claro else x.Transparency
			else
				x.Transparency = 1 -- la raíz que pone el importador
			end
		end
	end
	return telas, manos
end

-- el muñeco de bloques: solo la raíz va fija; lo demás cuelga de sus Motor6D
local function deBloques(quien: string): (Model, { [BasePart]: number }, CFrame)
	local q = Muneco.hacer(quien)
	local telas: { [BasePart]: number } = {}
	for _, x in q:GetDescendants() do
		if x:IsA("BasePart") then
			x.Anchored = x == q.PrimaryPart
			x.CanCollide, x.CanQuery, x.CanTouch = false, false, false
			if x ~= q.PrimaryPart then
				telas[x] = x.Transparency
			end
		end
	end
	if ESCALA ~= 3.3 then
		q:ScaleTo(ESCALA / 3.3)
	end
	return q, telas, CFrame.new(0, Muneco.piso(quien) * ESCALA / 3.3, 0)
end
-- ¿trae su propio cuerpo R15 (el avatar de alguien)? Ese se anima tal cual
local function conCuerpo(i: Instance): boolean
	return i:IsA("Model") and i:GetAttribute("Cadera") == nil and i:FindFirstChildWhichIsA("Motor6D", true) ~= nil
end

local function esconder(v: Vivo, i: Instance)
	for _, x in i:GetDescendants() do
		if (x:IsA("BasePart") or x:IsA("Decal")) and not v.tapadas[x] then
			v.tapadas[x] = x.Transparency
			x.Transparency = 1
		end
	end
end

local function pintar(v: Vivo, i: Instance, cuanto: number) -- 1 = se ve completo, 0 = no se ve
	local con = v.p:conMano() and i:GetAttribute("ManoVacia") ~= true
	if cuanto >= 1 and v.aparece >= 1 and con == v.conMano then
		return
	end
	v.conMano = con
	for x, t in v.telas do
		x.Transparency = if not con and table.find(v.manos, x) then 1 else 1 - (1 - t) * cuanto
	end
end

local function quitar(i: Instance, despacio: boolean?)
	local v = vivos[i]
	if not v then
		return
	end
	vivos[i] = nil
	for _, c in v.cambios do
		c:Disconnect()
	end
	if v.copia then
		if despacio then
			table.insert(saliendo, { v = v, i = i, t = 0 })
		else
			v.copia:Destroy()
		end
	end
	for x, t in v.tapadas do
		if x.Parent then
			(x :: any).Transparency = t
		end
	end
end

local function poner(i: Instance)
	local otro = vivos[i]
	quitar(i, true)
	local quien = i:GetAttribute("Quien")
	local c = cuerpoDe(i)
	if type(quien) ~= "string" or not c then
		return
	end
	local copia: Model? = nil
	local rel = CFrame.identity
	local telas: { [BasePart]: number }, manos: { BasePart } = {}, {}
	local m = molde(quien, i:GetAttribute("Bot") == true)
	if m then
		local q = m:Clone()
		telas, manos = preparar(q, quien)
		unir(q)
		local r = medir(q, quien)
		if r then
			q.Parent = visibles
			copia = q
			rel = r
		else
			q:Destroy()
			warn(`[Día Cero] El modelo «{quien}» no trae los huesos con sus nombres. Impórtalo otra vez con Rig Type en Custom.`)
		end
	end
	if not copia and not conCuerpo(i) then
		local q
		q, telas, rel = deBloques(quien)
		q.Parent = visibles
		copia = q
	end
	local v: Vivo = {
		copia = copia, rel = rel, p = R.montar(copia or i, quien), antes = c.Position, velocidad = 0, lado = 0, junto = 0, aparece = if otro then 0 else 1,
		cambios = {}, tapadas = {}, telas = telas, manos = manos, conMano = nil,
		vista = c.CFrame, desde = c.CFrame, hasta = c.CFrame, tramo = 0.1, cuando = os.clock(), pausa = 0,
	}
	if otro then
		v.p:retomar(otro.p)
		v.velocidad = otro.velocidad
		v.vista, v.desde, v.hasta, v.tramo, v.cuando = otro.vista, otro.desde, otro.hasta, otro.tramo, otro.cuando
		v.antes = otro.antes
	end
	if copia then
		if i:IsA("BasePart") then
			v.tapadas[i] = i.Transparency
			i.Transparency = 1
		else
			esconder(v, i)
			table.insert(v.cambios, i.DescendantAdded:Connect(function()
				task.defer(esconder, v, i)
			end))
		end
	end
	local function accion()
		local n = i:GetAttribute("Accion")
		local filtro: any = R.filtro
		if filtro ~= nil and (filtro :: (Instance, string) -> boolean)(i, if type(n) == "string" then n else "") then
			return -- quien juega ya hizo ese movimiento en su pantalla, sin esperar al servidor
		end
		if type(n) ~= "string" or n == "" then
			v.p:corta()
			return
		end
		local function num(k: string): number?
			local x = i:GetAttribute(k)
			return if type(x) == "number" and x > 0 then x else nil
		end
		v.p:vez(n, { dura = num("AccionDura"), desde = num("AccionDesde"), ritmo = num("AccionRitmo"), repite = i:GetAttribute("AccionRepite") == true, queda = i:GetAttribute("AccionQueda") == true })
	end
	table.insert(v.cambios, i:GetAttributeChangedSignal("AccionSerie"):Connect(accion))
	table.insert(v.cambios, i:GetAttributeChangedSignal("Quien"):Connect(function()
		task.defer(poner, i)
	end))
	vivos[i] = v
	v.p:avanzar(0)
	pintar(v, i, if otro then 0 else 1)
end

for _, i in CollectionService:GetTagged(ETIQUETA) do
	task.spawn(poner, i)
end
CollectionService:GetInstanceAddedSignal(ETIQUETA):Connect(function(i)
	-- el cuerpo puede tardar en llegar al jugador (StreamingEnabled)
	for _ = 1, 50 do
		if cuerpoDe(i) and i:GetAttribute("Quien") then
			break
		end
		task.wait(0.1)
	end
	poner(i)
end)
CollectionService:GetInstanceRemovedSignal(ETIQUETA):Connect(function(i)
	quitar(i)
end)

-- dónde se dibuja. El servidor mueve a los bots (Parts ancladas) unas diez veces por segundo: aquí van parejos de un lugar al siguiente
local function mirar(v: Vivo, i: Instance, c: BasePart)
	if not i:IsA("BasePart") then
		v.vista = c.CFrame
		return
	end
	local ahora = os.clock()
	if c.CFrame ~= v.hasta then
		if (c.CFrame.Position - v.vista.Position).Magnitude > 14 then -- lo cambiaron de lugar
			v.vista, v.antes = c.CFrame, c.Position
		end
		v.tramo = math.clamp(ahora - v.cuando, 0.06, 0.25)
		v.desde, v.hasta, v.cuando = v.vista, c.CFrame, ahora
	end
	v.vista = v.desde:Lerp(v.hasta, math.min((ahora - v.cuando) / v.tramo, 1))
end

local function colocar(v: Vivo, i: Instance, c: BasePart)
	if v.copia then
		v.copia:PivotTo(v.vista * CFrame.new(0, -hastaElPiso(i, c), 0) * v.rel)
	end
end

RunService.PreSimulation:Connect(function(dt)
	local cam = workspace.CurrentCamera
	local ojo = if cam then cam.CFrame.Position else Vector3.zero
	for i, v in vivos do
		local c = cuerpoDe(i)
		if not c or not c.Parent then
			continue
		end
		v.junto += dt
		if (c.Position - ojo).Magnitude > LEJOS and v.junto < 0.1 then
			continue
		end
		local paso = v.junto
		v.junto = 0
		mirar(v, i, c)
		local d = (v.vista.Position - v.antes) * Vector3.new(1, 0, 1)
		v.antes = v.vista.Position
		v.velocidad += (d.Magnitude / math.max(paso, 1e-3) - v.velocidad) * math.min(1, paso * 12)
		if d.Magnitude > 0.004 then -- hacia dónde va respecto a donde mira: así las piernas no caminan de frente cuando se mueve de lado
			local r = v.vista:VectorToObjectSpace(d)
			v.lado = math.atan2(-r.X, -r.Z)
		end
		local quieto = i:GetAttribute("Quieto")
		v.p:seguir(v.velocidad, ESCALA, if type(quieto) == "string" then quieto else nil, v.lado)
		if os.clock() >= v.pausa then -- la pausa de un golpe fuerte (0.05 s): la pone quien haga los efectos
			v.p:avanzar(paso)
		end
		if v.copia then
			local a = v.aparece
			v.aparece = math.min(1, a + paso / FUNDE)
			pintar(v, i, if a < 1 then math.min(1, v.aparece * 2) else 1)
		end
	end
	for k = #saliendo, 1, -1 do -- primero aparece el cuerpo nuevo y luego se va el de antes
		local s = saliendo[k]
		s.t += dt / FUNDE
		if s.t >= 1 or not s.i.Parent then
			if s.v.copia then
				s.v.copia:Destroy()
			end
			table.remove(saliendo, k)
		else
			s.v.p:avanzar(dt)
			s.v.aparece = 0
			pintar(s.v, s.i, math.min(1, 2 - s.t * 2))
		end
	end
end)

-- el cuerpo se acomoda justo antes de dibujar, para que no vaya un cuadro atrás de quien lo lleva
RunService.PreRender:Connect(function()
	for i, v in vivos do
		local c = cuerpoDe(i)
		if c and c.Parent then
			mirar(v, i, c)
			colocar(v, i, c)
		end
	end
	for _, s in saliendo do
		local c = cuerpoDe(s.i)
		if c and c.Parent then
			local w = vivos[s.i]
			s.v.vista = if w then w.vista else c.CFrame
			colocar(s.v, s.i, c)
		end
	end
end)

-- ---------- el muestrario: todos en fila, cada uno con todo lo que sabe hacer ----------
local ver = carpeta:FindFirstChild("Muestrario")
if ver and ver:IsA("BoolValue") and ver.Value then
	local yo = Players.LocalPlayer
	local personaje = yo.Character or yo.CharacterAdded:Wait()
	local raiz = personaje:WaitForChild("HumanoidRootPart") :: BasePart
	task.wait(1)
	local quienes = {}
	for _, m in carpeta:WaitForChild("Datos"):GetChildren() do
		if m.Name ~= "comunes" and m.Name ~= "Descanso" and (not R.traje(m.Name) or molde(m.Name)) then
			table.insert(quienes, m.Name)
		end
	end
	table.sort(quienes)
	local origen = raiz.CFrame * CFrame.new(-(#quienes - 1) * 3.5, -hastaElPiso(personaje, raiz), -18)
	for k, quien in quienes do
		local p = Instance.new("Part")
		p.Name = quien
		p.Size = Vector3.new(2, 5.6, 1)
		p.Anchored = true
		p.CanCollide = false
		p.Transparency = 0.8
		p.CFrame = origen * CFrame.new((k - 1) * 7, 2.8, 0) * CFrame.Angles(0, math.pi, 0)
		p.Parent = workspace
		local g = Instance.new("BillboardGui")
		g.Size = UDim2.fromOffset(200, 44)
		g.StudsOffset = Vector3.new(0, 4.2, 0)
		g.AlwaysOnTop = true
		local t = Instance.new("TextLabel")
		t.Size = UDim2.fromScale(1, 1)
		t.BackgroundTransparency = 1
		t.TextColor3 = Color3.new(1, 1, 1)
		t.TextStrokeTransparency = 0.4
		t.TextScaled = true
		t.Text = quien
		t.Parent = g
		g.Parent = p
		p:SetAttribute("Quien", quien)
		CollectionService:AddTag(p, ETIQUETA)
		task.spawn(function()
			local L = R.lista(quien)
			while p.Parent do
				for _, n in L do
					t.Text = `{quien}\n{n}`
					R.pedir(p, n)
					local c = R.clip(quien, n)
					task.wait(math.max(1.6, if c then c.dura + 0.2 else 1.6))
				end
			end
		end)
	end
end
