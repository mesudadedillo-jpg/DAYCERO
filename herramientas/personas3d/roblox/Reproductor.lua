--!strict
-- Día Cero: Carne y Acero · AnimacionesPersonajes > Reproductor
--
-- Mueve a los personajes con sus propias animaciones, sin subirlas a Roblox: vienen escritas en la carpeta Datos y aquí se le dice a cada hueso cuánto girar.
-- Funciona con los modelos importados (huesos) y con cualquier personaje R15 normal (Motor6D).
--
-- PARA USARLO DESDE TUS SCRIPTS (LocalScript; los pasos completos están en LEEME):
--   local R = require(game.ReplicatedStorage.AnimacionesPersonajes.Reproductor)
--   local p = R.montar(modelo, "josh")                      -- el modelo y de quién son sus movimientos
--   p:ciclo("caminar")                                      -- se repite
--   p:vez("ataque", { dura = 0.9, marcas = { { 0.4, function() print("pega") end } } })   -- una vez, y vuelve a lo que hacía
--   game:GetService("RunService").PreSimulation:Connect(function(dt) p:avanzar(dt) end)
--   p:seguir(velocidad)                                     -- escoge reposo, caminar, trotar o correr según los studs por segundo
--   arma:PivotTo(p:puno())                                  -- el puño derecho: +Y hacia la punta del arma y el lado que pega al frente
--
-- DESDE EL SERVIDOR, a un personaje con la etiqueta PersonajeDiaCero:
--   R.pedir(personaje, "ataque", 0.9)                       -- que haga algo
--   R.convertir(personaje, "comun")                         -- que se infecte: cae, se transforma a la vista y despierta como ese infectado

export type Clip = { dura: number, n: number, sola: boolean, mano: boolean, huesos: { [string]: { CFrame } }, cadera: { Vector3 }? }
type Crudo = { d: number, n: number, u: boolean, m: boolean, l: number, h: { string }, p: string, s: { string } }
type Datos = { alto: number, pierna: number, pasos: { caminar: number, trotar: number?, correr: number }, quieto: string, puno: { number }, vidrio: { number }?, de: string?, clips: { [string]: Crudo } }
type Junta = { hueso: string, donde: Instance, antes: CFrame, despues: CFrame, raiz: boolean, cadera: number }
type Pista = { clip: Clip, nombre: string, t: number, ritmo: number }
export type Opciones = { dura: number?, ritmo: number?, desde: number?, repite: boolean?, queda: boolean?, fundido: number?, marcas: { { any } }?, fin: (() -> ())? }

local carpeta = script.Parent :: Instance
local DATOS = carpeta:WaitForChild("Datos")
local DESCANSO = (require :: any)(DATOS:WaitForChild("Descanso")) :: { [string]: { number } }
local TOPE = 90 * 90 - 1
local NADA = CFrame.identity
local MARCHAS: { [string]: boolean } = { caminar = true, trotar = true, correr = true }

local Reproductor = {}
Reproductor.__index = Reproductor
-- un juego que mueva a su propio jugador al instante puede poner aquí una función (cuerpo, movimiento): si regresa true, el Cliente no lo repite
Reproductor.filtro = nil :: ((Instance, string) -> boolean)?

export type Personaje = typeof(setmetatable({} :: {
	modelo: Model,
	quien: string,
	juntas: { Junta },
	base: Pista?,
	antes: Pista?,
	mezcla: number,
	sola: Pista?,
	solaDura: number,
	solaPeso: number,
	solaFunde: number,
	solaRepite: boolean,
	solaQueda: boolean,
	saliendo: Pista?,
	salePeso: number,
	marcas: { { any } },
	marca: number,
	fin: (() -> ())?,
	hacia: number, -- hacia dónde van las piernas respecto a donde mira
	tuerce: number,
	reversa: boolean,
}, Reproductor))

-- ---------- leer las animaciones ----------
local crudos: { [string]: Datos } = {}
local listos: { [string]: { [string]: Clip } } = {}

local function numero(s: string, i: number): number
	local a, b = string.byte(s, i, i + 1)
	a = if a < 92 then a - 35 else a - 37
	b = if b < 92 then b - 35 else b - 37
	return (a * 90 + b) / TOPE * 2 - 1
end

local function abrir(c: Crudo): Clip
	local huesos: { [string]: { CFrame } } = {}
	for k, nombre in c.h do
		local s = c.s[k]
		local L: { CFrame } = table.create(c.n, NADA)
		for i = 0, c.n - 1 do
			local o = i * 6 + 1
			local x, y, z = numero(s, o), numero(s, o + 2), numero(s, o + 4)
			L[i + 1] = CFrame.new(0, 0, 0, x, y, z, math.sqrt(math.max(0, 1 - x * x - y * y - z * z)))
		end
		huesos[nombre] = L
	end
	local cadera: { Vector3 }? = nil
	if c.p ~= "" then
		local L: { Vector3 } = table.create(c.n, Vector3.zero)
		for i = 0, c.n - 1 do
			local o = i * 6 + 1
			L[i + 1] = Vector3.new(numero(c.p, o), numero(c.p, o + 2), numero(c.p, o + 4)) * c.l
		end
		cadera = L
	end
	return { dura = c.d, n = c.n, sola = c.u, mano = c.m, huesos = huesos, cadera = cadera }
end

local function datosDe(quien: string): Datos?
	local d = crudos[quien]
	if d then
		return d
	end
	local m = DATOS:FindFirstChild(quien)
	if not m or not m:IsA("ModuleScript") then
		return nil
	end
	d = (require :: any)(m) :: Datos
	crudos[quien] = d
	return d
end

-- dónde se buscan sus movimientos: los suyos, los de la persona de la que es otro traje, y los de todos
local function deQuien(quien: string): { string }
	local d = datosDe(quien)
	return if d and d.de then { quien, d.de, "comunes" } else { quien, "comunes" }
end

-- la animación de esa persona o, si no la trae, la que comparten todos. "comun/contagio" es la de otra persona
function Reproductor.clip(quien: string, nombre: string): Clip?
	local otro = string.split(nombre, "/")
	if #otro == 2 then
		return Reproductor.clip(otro[1], otro[2])
	end
	local L = listos[quien]
	if not L then
		L = {}
		listos[quien] = L
	end
	if L[nombre] then
		return L[nombre]
	end
	for _, q in deQuien(quien) do
		local d = datosDe(q)
		if d and d.clips[nombre] then
			L[nombre] = abrir(d.clips[nombre])
			return L[nombre]
		end
	end
	return nil
end

-- de quién es otro traje (o como quién se mueve); nil si es de los 15 del juego
function Reproductor.traje(quien: string): string?
	local d = datosDe(quien)
	return if d then d.de else nil
end

-- los nombres de todo lo que sabe hacer
function Reproductor.lista(quien: string): { string }
	local L: { string } = {}
	for _, q in deQuien(quien) do
		local d = datosDe(q)
		if d then
			local N = {}
			for n in d.clips do
				table.insert(N, n)
			end
			table.sort(N)
			table.move(N, 1, #N, #L + 1, L)
		end
	end
	return L
end

-- ---------- encontrar los huesos ----------
local function giro(c: CFrame): CFrame
	return c - c.Position
end

local function haciaAbajo(d: { number }): CFrame -- de los brazos rectos de un R15 a la pose de descanso de los modelos
	local a, b = Vector3.new(0, -1, 0), Vector3.new(d[1], d[2], d[3]).Unit
	local eje = a:Cross(b)
	if eje.Magnitude < 1e-4 then
		return NADA
	end
	return CFrame.fromAxisAngle(eje.Unit, math.acos(math.clamp(a:Dot(b), -1, 1)))
end

-- hacia dónde mira un modelo con huesos, medido por sus propias caderas y su cabeza: así no importa cómo lo haya girado el importador
function Reproductor.ejes(modelo: Model): CFrame?
	local B: { [string]: Bone } = {}
	for _, x in modelo:GetDescendants() do
		if x:IsA("Bone") and not B[x.Name] then
			B[x.Name] = x
		end
	end
	local iz, de, cab, tor = B.LeftUpperLeg, B.RightUpperLeg, B.Head, B.LowerTorso
	if not (iz and de and cab and tor) then
		return nil
	end
	local x = (de.WorldPosition - iz.WorldPosition).Unit
	local y = cab.WorldPosition - tor.WorldPosition
	y = (y - x * y:Dot(x)).Unit
	return CFrame.fromMatrix(tor.WorldPosition, x, y, x:Cross(y))
end

-- el largo de su pierna, de la cadera al tobillo: con eso se sabe de qué tamaño quedó al importarlo
function Reproductor.pierna(modelo: Model): number?
	local P: { [string]: Vector3 } = {}
	for _, x in modelo:GetDescendants() do
		if x:IsA("Bone") and not P[x.Name] then
			P[x.Name] = x.WorldPosition
		end
	end
	local cadera, rodilla, pie = P.LeftUpperLeg, P.LeftLowerLeg, P.LeftFoot
	if not cadera or not rodilla or not pie then
		return nil
	end
	return (cadera - rodilla).Magnitude + (rodilla - pie).Magnitude
end

-- sus medidas en metros: a qué altura está la cadera y cuánto mide la pierna
function Reproductor.medidas(quien: string): (number, number)
	local d = datosDe(quien) or datosDe("comunes") :: Datos
	return d.alto, d.pierna
end

-- cómo se para cuando no hace nada, y el color y la transparencia de sus lentes o su baba
function Reproductor.quieta(quien: string): string
	local d = datosDe(quien)
	return if d then d.quieto else "reposo"
end
function Reproductor.vidrio(quien: string): (Color3?, number)
	local d = datosDe(quien)
	local v = d and d.vidrio
	if v then
		return Color3.fromRGB(v[1], v[2], v[3]), v[4]
	end
	return nil, 0.85
end

local function deHuesos(modelo: Model, quien: string): { Junta }
	local J: { Junta } = {}
	local ejes, pierna = Reproductor.ejes(modelo), Reproductor.pierna(modelo)
	if not ejes or not pierna then
		return J
	end
	local al = giro(ejes):Inverse()
	local alto, larga = Reproductor.medidas(quien)
	local B: { Bone } = {}
	local raiz = "LowerTorso"
	for _, x in modelo:GetDescendants() do
		if x:IsA("Bone") then
			table.insert(B, x)
			if x.Name == "HumanoidRootPart" then
				raiz = x.Name
			end
		end
	end
	for _, x in B do
		local g = giro(al * giro(x.WorldCFrame))
		table.insert(J, { hueso = x.Name, donde = x, antes = g:Inverse(), despues = g, raiz = x.Name == raiz, cadera = pierna / larga * alto })
	end
	return J
end

local PADRE = {
	LeftUpperArm = "UpperTorso", LeftLowerArm = "LeftUpperArm", LeftHand = "LeftLowerArm",
	RightUpperArm = "UpperTorso", RightLowerArm = "RightUpperArm", RightHand = "RightLowerArm",
}
local function deMotores(modelo: Model): { Junta }
	local J: { Junta } = {}
	local raiz = modelo:FindFirstChild("HumanoidRootPart")
	local hum = modelo:FindFirstChildOfClass("Humanoid")
	local alto = 2
	if raiz and raiz:IsA("BasePart") then
		alto = raiz.Size.Y / 2 + (if hum then hum.HipHeight else 2)
	end
	local suya = modelo:GetAttribute("Cadera") -- el muñeco de bloques dice a qué altura tiene la cadera
	if type(suya) == "number" then
		alto = suya
	end
	for _, m in modelo:GetDescendants() do
		local parte = if m:IsA("Motor6D") then m.Part1 else nil
		if m:IsA("Motor6D") and parte then
			local n = parte.Name
			local o, op = NADA, NADA
			if DESCANSO[n] then
				o = haciaAbajo(DESCANSO[n])
			end
			local p = (PADRE :: any)[n]
			if p and DESCANSO[p] then
				op = haciaAbajo(DESCANSO[p])
			end
			table.insert(J, { hueso = n, donde = m, antes = giro(m.C0):Inverse() * op:Inverse(), despues = o * giro(m.C1), raiz = n == "LowerTorso", cadera = alto })
		end
	end
	return J
end

-- desde el servidor: que haga algo. nombre nil = que deje de hacerlo. Lo segundo puede ser cuántos segundos dura o una tabla:
--   R.pedir(p, "ataque", { dura = 0.9, desde = 0.1, ritmo = 1.2, repite = false, queda = false })
export type Pedido = { dura: number?, desde: number?, ritmo: number?, repite: boolean?, queda: boolean? }
function Reproductor.pedir(quien: Instance, nombre: string?, como: (number | Pedido)?, repite: boolean?, queda: boolean?): number
	local o: Pedido = if type(como) == "table" then como else { dura = como :: number?, repite = repite, queda = queda }
	quien:SetAttribute("Accion", nombre or "")
	quien:SetAttribute("AccionDura", o.dura or 0)
	quien:SetAttribute("AccionDesde", o.desde or 0)
	quien:SetAttribute("AccionRitmo", o.ritmo or 0)
	quien:SetAttribute("AccionRepite", o.repite == true)
	quien:SetAttribute("AccionQueda", o.queda == true)
	local n = quien:GetAttribute("AccionSerie")
	local serie = (if type(n) == "number" then n else 0) + 1
	quien:SetAttribute("AccionSerie", serie)
	return serie
end

-- desde el servidor: que se infecte y se vuelva ese infectado. Regresa los segundos que tarda (mientras, no lo dejes moverse)
function Reproductor.convertir(quien: Instance, infectado: string, dura: number?): number
	local cae, despierta = Reproductor.clip(infectado, "contagio"), Reproductor.clip(infectado, "despertar")
	if not cae then
		quien:SetAttribute("Quien", infectado)
		return 0
	end
	local ritmo = if dura then dura / (cae.dura + (if despierta then despierta.dura else 0)) else 1
	Reproductor.pedir(quien, infectado .. "/contagio", cae.dura * ritmo, false, true)
	task.delay(cae.dura * ritmo * 0.62, function()
		quien:SetAttribute("Quien", infectado) -- el cuerpo nuevo sigue el mismo movimiento donde iba el otro
	end)
	task.delay(cae.dura * ritmo, function()
		if quien:GetAttribute("Quien") == infectado then
			if despierta then
				Reproductor.pedir(quien, "despertar", despierta.dura * ritmo)
			else
				Reproductor.pedir(quien, nil)
			end
		end
	end)
	return (cae.dura + (if despierta then despierta.dura else 0)) * ritmo
end

-- ---------- la persona ----------
function Reproductor.montar(modelo: Model, quien: string): Personaje
	local J = deHuesos(modelo, quien)
	if #J == 0 then
		J = deMotores(modelo)
	end
	local p = setmetatable({
		modelo = modelo, quien = quien, juntas = J, base = nil, antes = nil, mezcla = 1, sola = nil, solaDura = 0, solaPeso = 0, solaFunde = 0.1,
		solaRepite = false, solaQueda = false, saliendo = nil, salePeso = 0, marcas = {}, marca = 1, fin = nil,
		hacia = 0, tuerce = 0, reversa = false,
	}, Reproductor) :: any
	p:ciclo(Reproductor.quieta(quien))
	return p
end

-- sigue lo que iba haciendo otro cuerpo, en el mismo segundo (para cambiarlo sin que se note)
function Reproductor.retomar(p: Personaje, otro: Personaje)
	local function igual(k: Pista?): Pista?
		local c = if k then Reproductor.clip(p.quien, k.nombre) else nil
		return if k and c then { clip = c, nombre = k.nombre, t = math.min(k.t / k.clip.dura, 1) * c.dura, ritmo = k.ritmo } else nil
	end
	p.base = igual(otro.base) or p.base
	p.sola = igual(otro.sola)
	if p.sola then
		p.solaDura, p.solaPeso, p.solaFunde = p.sola.clip.dura, otro.solaPeso, otro.solaFunde
		p.solaRepite, p.solaQueda = otro.solaRepite, otro.solaQueda
	end
end

-- ¿se ve lo que lleva en la mano en lo que está haciendo?
function Reproductor.conMano(p: Personaje): boolean
	local k = p.sola or p.base
	return k == nil or k.clip.mano
end

-- el puño derecho en el mundo: ahí va un arma con el origen en su mango, la punta hacia +Y y el lado que pega al frente (-Z)
function Reproductor.puno(p: Personaje): CFrame?
	local d = datosDe(p.quien) or datosDe("comunes") :: Datos
	for _, j in p.juntas do
		if j.hueso == "RightHand" and j.donde:IsA("Bone") then
			local n = d.puno
			local punta, filo = Vector3.new(n[4], n[5], n[6]), Vector3.new(n[7], n[8], n[9])
			local en = CFrame.fromMatrix(Vector3.new(n[1], n[2], n[3]) * (j.cadera / d.alto), punta:Cross(-filo), punta, -filo)
			return j.donde.TransformedWorldCFrame * (j.antes * en)
		elseif j.hueso == "RightHand" and j.donde:IsA("Motor6D") then
			local mano = j.donde.Part1
			local a = mano and mano:FindFirstChild("RightGripAttachment")
			return if a and a:IsA("Attachment") then a.WorldCFrame * CFrame.Angles(-math.pi / 2, 0, 0) else nil
		end
	end
	return nil
end

-- lo que hace mientras no haga otra cosa
function Reproductor.ciclo(p: Personaje, nombre: string, ritmo: number?)
	local b = p.base
	if b and b.nombre == nombre then
		b.ritmo = ritmo or 1
		return
	end
	local c = Reproductor.clip(p.quien, nombre)
	if not c then
		return
	end
	local t = 0
	if b and MARCHAS[b.nombre] and MARCHAS[nombre] then
		t = b.t / b.clip.dura * c.dura -- no se le cruzan los pies al cambiar de paso
	end
	p.antes = b
	p.mezcla = if b then 0 else 1
	p.base = { clip = c, nombre = nombre, t = t, ritmo = ritmo or 1 }
end

-- algo que pasa una vez encima de lo anterior. Regresa cuánto dura
function Reproductor.vez(p: Personaje, nombre: string, o: Opciones?): number
	local q: Opciones = o or {}
	local c = Reproductor.clip(p.quien, nombre)
	if not c then
		return 0
	end
	local desde = q.desde or 0
	local ritmo = if q.ritmo then q.ritmo elseif q.dura then (c.dura - desde) / q.dura else 1
	p.saliendo = p.sola
	p.salePeso = p.solaPeso
	p.sola = { clip = c, nombre = nombre, t = desde, ritmo = ritmo }
	p.solaDura = c.dura
	p.solaPeso = 0
	p.solaFunde = q.fundido or 0.1
	p.solaRepite = q.repite == true
	p.solaQueda = q.queda == true
	p.marcas = q.marcas or {}
	p.marca = 1
	p.fin = q.fin
	return (c.dura - desde) / ritmo
end

function Reproductor.corta(p: Personaje)
	if p.sola then
		p.saliendo = p.sola
		p.salePeso = p.solaPeso
		p.sola = nil
		p.solaPeso = 0
		p.fin = nil
	end
end

function Reproductor.haciendo(p: Personaje): string?
	return if p.sola then p.sola.nombre else nil
end

-- reposo, caminar, trotar o correr según la velocidad (studs por segundo): la marcha que quede más cerca, al ritmo justo para que no resbalen los pies.
-- escala = studs por metro. lado = hacia dónde va respecto a donde mira, en radianes (0 al frente, + a su izquierda): las piernas voltean hacia allá
-- y el pecho se queda al frente; si va para atrás, camina en reversa
function Reproductor.seguir(p: Personaje, velocidad: number, escala: number?, quieto: string?, lado: number?)
	local v = velocidad / (escala or 3.3)
	local d = datosDe(p.quien) or datosDe("comunes") :: Datos
	if v < 0.2 then
		p.hacia, p.reversa = 0, false
		p:ciclo(quieto or d.quieto)
		return
	end
	local l = lado or 0
	p.reversa = math.abs(l) > (if p.reversa then 1.5 else 1.9)
	if p.reversa then
		l -= math.sign(l) * math.pi
	end
	p.hacia = math.clamp(l, -1.25, 1.25)
	local va = p.base and p.base.nombre
	local mejor, ritmo, menos = "caminar", 1, math.huge
	for n, w in d.pasos :: { [string]: number } do
		local e = math.abs(math.log(v / w)) - (if n == va then 0.09 else 0) -- le cuesta cambiar: así no brinca entre dos
		if e < menos then
			mejor, ritmo, menos = n, v / w, e
		end
	end
	ritmo = math.clamp(ritmo, if mejor == "caminar" then 0.45 else 0.62, 2.2)
	p:ciclo(mejor, if p.reversa then -ritmo else ritmo)
end

local function en(c: Clip, L: { any }, t: number): (any, any, number)
	local u = math.clamp(t / c.dura, 0, 1) * (c.n - 1)
	local i = math.min(math.floor(u), c.n - 2)
	return L[i + 1], L[i + 2], u - i
end
local function hueso(k: Pista?, nombre: string): CFrame
	if not k then
		return NADA
	end
	local L = k.clip.huesos[nombre]
	if not L then
		return NADA
	end
	local a, b, u = en(k.clip, L, k.t)
	return (a :: CFrame):Lerp(b, u)
end
local function cadera(k: Pista?): Vector3
	if not k or not k.clip.cadera then
		return Vector3.zero
	end
	local a, b, u = en(k.clip, k.clip.cadera, k.t)
	return (a :: Vector3):Lerp(b, u)
end

function Reproductor.avanzar(p: Personaje, dt: number)
	local b, a = p.base, p.antes
	if b then
		b.t = (b.t + dt * b.ritmo) % b.clip.dura
	end
	if a then
		a.t = (a.t + dt * a.ritmo) % a.clip.dura
		p.mezcla = math.min(1, p.mezcla + dt / 0.18)
		if p.mezcla >= 1 then
			p.antes = nil
			a = nil
		end
	end
	local s = p.sola
	if s then
		s.t += dt * s.ritmo
		p.solaPeso = math.min(1, p.solaPeso + dt / math.max(p.solaFunde, 0.01))
		while p.marca <= #p.marcas and s.t / s.ritmo >= p.marcas[p.marca][1] do
			local f = p.marcas[p.marca][2]
			p.marca += 1
			task.spawn(f)
		end
		if s.t >= p.solaDura then
			if p.solaRepite then
				s.t %= p.solaDura
			else
				s.t = p.solaDura
				local f = p.fin
				p.fin = nil
				if not p.solaQueda then
					p:corta()
					s = nil
				end
				if f then
					task.spawn(f)
				end
			end
		end
	end
	local q = p.saliendo
	if q then
		p.salePeso = math.max(0, p.salePeso - dt / 0.16)
		if p.salePeso <= 0 then
			p.saliendo = nil
			q = nil
		end
	end

	local function pose(n: string): CFrame
		local c = hueso(b, n)
		if a then
			c = hueso(a, n):Lerp(c, p.mezcla)
		end
		if q then
			c = c:Lerp(hueso(q, n), p.salePeso)
		end
		if s then
			c = c:Lerp(hueso(s, n), p.solaPeso)
		end
		return c
	end
	p.tuerce += (p.hacia - p.tuerce) * math.min(1, dt * 9)
	local giran = p.tuerce * (1 - (if s then p.solaPeso else 0))
	local Y = CFrame.Angles(0, giran, 0)
	local torso = pose("LowerTorso")

	local h = cadera(b)
	if a then
		h = cadera(a):Lerp(h, p.mezcla)
	end
	if q then
		h = h:Lerp(cadera(q), p.salePeso)
	end
	if s then
		h = h:Lerp(cadera(s), p.solaPeso)
	end

	for _, j in p.juntas do
		local L = pose(j.hueso)
		if math.abs(giran) > 0.02 then -- camina de lado: la cadera va con las piernas y el pecho no
			if j.hueso == "LowerTorso" then
				L = Y * L
			elseif j.hueso == "UpperTorso" then
				L = torso:Inverse() * Y:Inverse() * torso * L
			end
		end
		if j.raiz and j.hueso ~= "HumanoidRootPart" then
			L = pose("HumanoidRootPart") * L
		end
		local T = j.antes * L * j.despues
		if j.raiz then
			T = CFrame.new(j.antes * (h * j.cadera)) * T
		end
		(j.donde :: any).Transform = T
	end
end

-- regresa a su pose de descanso
function Reproductor.quieto(p: Personaje)
	p.base, p.antes, p.sola, p.saliendo = nil, nil, nil, nil
	for _, j in p.juntas do
		(j.donde :: any).Transform = NADA
	end
end

return Reproductor
