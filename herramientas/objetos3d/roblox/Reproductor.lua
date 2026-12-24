--!nocheck
-- Día Cero: Carne y Acero · AnimacionesObjetos > Reproductor
--
-- CÓMO HACERLO FUNCIONAR (los pasos completos están en el script LEEME de esta carpeta)
--   1. Importa DiaCero_Objetos_v2.fbx (Avatar > Importar 3D) y arrastra lo importado a ReplicatedStorage > ObjetosDiaCero.
--   2. Clic derecho en ReplicatedStorage > Insertar desde archivo > DiaCero_Animaciones.rbxmx.
--   3. Dale Play. No hay que mover nada más: el script Cliente ya corre desde ahí.
--
-- PARA USARLO DESDE TUS PROPIOS SCRIPTS (LocalScript):
--   local R = require(game.ReplicatedStorage.AnimacionesObjetos.Reproductor)
--   local o = R.montar("lockers", workspace, CFrame.new(0, 3, 0), 3.3)  -- nombre, padre, lugar del centro, studs por metro
--   o:tocar("abrir")           -- una vez, y se queda como terminó
--   o:tocar("golpes", true)    -- se repite
--   o:quieto()                 -- regresa a su pose normal
--   o:destruir()
--
-- Las piezas no son huesos ni Motor6D: cada una es una MeshPart anclada que este módulo coloca en cada cuadro.

local Datos = require(script.Parent:WaitForChild("Datos"))
local R = {}
R.Datos = Datos

local NADA = 0.002
local V3, CF = Vector3.new, CFrame.new

-- ---------- hacia dónde quedó el modelo al importarlo ----------
-- Studio puede girar los ejes al importar. Se prueban los 24 giros rectos y se queda el que mejor explica dónde quedó cada pieza.
local GIROS = {}
do
	local ejes = { V3(1, 0, 0), V3(-1, 0, 0), V3(0, 1, 0), V3(0, -1, 0), V3(0, 0, 1), V3(0, 0, -1) }
	table.insert(GIROS, CFrame.fromMatrix(V3(0, 0, 0), ejes[1], ejes[3], ejes[5]))
	for _, x in ipairs(ejes) do
		for _, y in ipairs(ejes) do
			if math.abs(x:Dot(y)) < 0.5 and not (x == ejes[1] and y == ejes[3]) then
				table.insert(GIROS, CFrame.fromMatrix(V3(0, 0, 0), x, y, x:Cross(y)))
			end
		end
	end
end

local function abs3(v)
	return V3(math.abs(v.X), math.abs(v.Y), math.abs(v.Z))
end

local function buscar(nombre)
	local carpeta = game:GetService("ReplicatedStorage"):FindFirstChild("ObjetosDiaCero")
	return carpeta and carpeta:FindFirstChild(nombre, true)
end

local plantillas = {}

-- junta las piezas importadas de un objeto y mide sus lugares. nil si falta algo
local function plantilla(nombre)
	if plantillas[nombre] then
		return plantillas[nombre]
	end
	local d, entera = Datos[nombre], buscar(nombre)
	if entera and entera:IsA("Model") then
		entera = entera:FindFirstChild(nombre, true) or entera:FindFirstChildWhichIsA("BasePart", true)
	end
	if not d or not entera or not entera:IsA("BasePart") then
		return nil
	end
	local p = { entera = entera, datos = d, piezas = {} }
	for _, q in ipairs(d.piezas) do
		local m = q.nombre and buscar(q.nombre)
		if q.clase == "bola" then
			table.insert(p.piezas, { dato = q })
		end
		if m and m:IsA("Model") then
			m = m:FindFirstChildWhichIsA("BasePart", true)
		end
		if m and m:IsA("BasePart") then
			table.insert(p.piezas, { origen = m, dato = q, rel = entera.CFrame:ToObjectSpace(m.CFrame) })
		end
	end
	if not p.piezas[1] or not p.piezas[1].origen then
		return nil
	end
	local C, D = V3(d.centro[1], d.centro[2], d.centro[3]), V3(d.medida[1], d.medida[2], d.medida[3])
	local mejor, error_ = GIROS[1], math.huge
	for _, g in ipairs(GIROS) do
		local t = abs3(g:VectorToWorldSpace(D))
		local esc = entera.Size.Magnitude / D.Magnitude
		local e = (t * esc - entera.Size).Magnitude * 4
		for _, z in ipairs(p.piezas) do
			local c = z.dato.c
			e = e + (z.rel and (g:VectorToWorldSpace(V3(c[1], c[2], c[3]) - C) * esc - z.rel.Position).Magnitude or 0)
		end
		if e < error_ - 1e-4 then
			mejor, error_ = g, e
		end
	end
	p.giro, p.giroInv, p.escala, p.centro = mejor, mejor:Inverse(), entera.Size.Magnitude / D.Magnitude, C
	for _, z in ipairs(p.piezas) do
		local c = z.dato.c
		z.centro = V3(c[1], c[2], c[3])
		z.gira = CF(0, 0, 0)
		if z.rel then
			z.gira = p.giroInv * CFrame.fromMatrix(V3(0, 0, 0), z.rel.RightVector, z.rel.UpVector, -z.rel.LookVector)
		end
		-- a qué eje del objeto corresponde cada eje de la pieza (para poder estirarla)
		z.ejes = { abs3(z.gira:VectorToWorldSpace(V3(1, 0, 0))), abs3(z.gira:VectorToWorldSpace(V3(0, 1, 0))), abs3(z.gira:VectorToWorldSpace(V3(0, 0, 1))) }
	end
	p.nodos = {}
	for i, n in ipairs(d.nodos) do
		p.nodos[i] = { pivote = V3(n.p[1], n.p[2], n.p[3]), padre = n.padre }
	end
	plantillas[nombre] = p
	return p
end

-- ---------- leer las llaves ----------
local function tramo(t, k, i)
	local n = #t
	if i >= n or t[i] > k then
		i = 1
	end
	while i < n - 1 and t[i + 1] < k do
		i = i + 1
	end
	return i
end

local function leer(canal, k)
	local t, v = canal.t, canal.v
	local i = tramo(t, k, canal.i or 1)
	canal.i = i
	local j = math.min(i + 1, #t)
	local u = 0
	if j > i then
		u = math.clamp((k - t[i]) / (t[j] - t[i]), 0, 1)
	end
	if canal.r == "r" then
		local a, b = (i - 1) * 4, (j - 1) * 4
		return CF(0, 0, 0, v[a + 1], v[a + 2], v[a + 3], v[a + 4]):Lerp(CF(0, 0, 0, v[b + 1], v[b + 2], v[b + 3], v[b + 4]), u)
	end
	local a, b = (i - 1) * 3, (j - 1) * 3
	return V3(v[a + 1], v[a + 2], v[a + 3]):Lerp(V3(v[b + 1], v[b + 2], v[b + 3]), u)
end

-- ---------- un objeto con vida ----------
local Objeto = {}
Objeto.__index = Objeto

local function vestir(parte, clase)
	parte.Anchored, parte.CanCollide, parte.CanQuery, parte.CanTouch, parte.Massless = true, false, false, false, true
	if clase == "vidrio" then
		parte.Transparency, parte.Material, parte.CastShadow = 0.7, Enum.Material.Glass, false
	elseif clase == "luz" then
		parte.Material, parte.CastShadow = Enum.Material.Neon, false
	elseif clase == "bola" then
		parte.Transparency, parte.Material, parte.CastShadow = 0.55, Enum.Material.SmoothPlastic, false
	end
end

-- crea las piezas de un objeto. centro: CFrame del centro de la malla entera; escala: studs por metro
function R.montar(nombre, padre, centro, escala)
	local p = plantilla(nombre)
	if not p then
		return nil
	end
	local o = setmetatable({ nombre = nombre, p = p, centro = centro or CF(0, 0, 0), escala = escala or p.escala, partes = {}, pose = {}, tiempo = 0 }, Objeto)
	o.carpeta = Instance.new("Folder")
	o.carpeta.Name = "Animado_" .. nombre
	for i, z in ipairs(p.piezas) do
		local m
		if z.origen then
			m = z.origen:Clone()
		else
			m = Instance.new("Part") -- nubecita de polvo
			m.Shape, m.Color, m.TopSurface, m.BottomSurface = Enum.PartType.Ball, Color3.fromRGB(226, 228, 230), Enum.SurfaceType.Smooth, Enum.SurfaceType.Smooth
		end
		for _, h in ipairs(m:GetDescendants()) do
			if h:IsA("BaseScript") or h:IsA("BasePart") then
				h:Destroy()
			end
		end
		vestir(m, z.dato.clase)
		if z.dato.color then
			m.Color = Color3.fromRGB(z.dato.color[1], z.dato.color[2], z.dato.color[3])
		end
		m.Parent = o.carpeta
		o.partes[i] = { m = m, trans = m.Transparency, tam = z.origen and z.origen.Size * (o.escala / p.escala) or V3(z.dato.d[1], z.dato.d[2], z.dato.d[3]) * o.escala }
	end
	o.carpeta.Parent = padre
	o:aplicar()
	return o
end

function R.clips(nombre)
	local lista = {}
	for c in pairs(Datos[nombre] and Datos[nombre].clips or {}) do
		table.insert(lista, c)
	end
	table.sort(lista)
	return lista
end

-- calcula dónde va cada nodo y acomoda las piezas
function Objeto:aplicar()
	local p, C, esc = self.p, self.p.centro, self.escala
	local canales, k = self.clip and self.clip.canales, self.tiempo
	local mov = {}
	if canales then
		for _, c in ipairs(canales) do
			mov[c.n] = mov[c.n] or {}
			mov[c.n][c.r] = leer(c, k)
		end
	end
	local uno, cero, sin = V3(1, 1, 1), V3(0, 0, 0), CF(0, 0, 0)
	local mundo = {}
	for i, n in ipairs(p.nodos) do
		local a = mov[i] or {}
		local s = a.s or (p.datos.nodos[i].oculto and V3(0, 0, 0)) or uno
		local t, r = a.t or cero, a.r or sin
		local g = n.padre and mundo[n.padre]
		if g then
			mundo[i] = { p = g.p + g.r:VectorToWorldSpace(g.s * (n.pivote + t - p.nodos[n.padre].pivote)), r = g.r * r, s = g.s * s }
		else
			mundo[i] = { p = n.pivote + t, r = r, s = s }
		end
	end
	for i, z in ipairs(p.piezas) do
		local w, q = mundo[z.dato.n], self.partes[i]
		local s = w.s
		if math.min(s.X, s.Y, s.Z) < NADA then
			q.m.Transparency = 1
		else
			local lugar = w.p + w.r:VectorToWorldSpace(s * (z.centro - p.nodos[z.dato.n].pivote))
			q.m.Transparency = q.trans
			q.m.Size = V3(q.tam.X * z.ejes[1]:Dot(s), q.tam.Y * z.ejes[2]:Dot(s), q.tam.Z * z.ejes[3]:Dot(s))
			q.m.CFrame = self.centro * p.giro * CF((lugar - C) * esc) * w.r * z.gira
		end
	end
end

-- toca un clip. repetir: true para que no pare. alTerminar: función opcional
function Objeto:tocar(clip, repetir, alTerminar)
	local c = self.p.datos.clips[clip]
	if not c then
		warn("[AnimacionesObjetos] " .. self.nombre .. " no tiene la animación " .. tostring(clip))
		return false
	end
	-- cada objeto lleva su propia cuenta de por dónde va
	local copia = { dura = c.dura, util = c.util, canales = {} }
	for i, x in ipairs(c.canales) do
		copia.canales[i] = { n = x.n, r = x.r, t = x.t, v = x.v }
	end
	self.clip, self.nombreClip, self.tiempo, self.repetir, self.alTerminar, self.parado = copia, clip, 0, repetir, alTerminar, false
	return true
end

function Objeto:quieto()
	self.clip, self.nombreClip, self.parado = nil, nil, false
	self:aplicar()
end

-- se llama en cada cuadro. completo: true para tocar también el regreso (cerrar la puerta, volver a armarse…)
function Objeto:avanzar(dt, completo)
	if not self.clip or self.parado then
		return
	end
	self.tiempo = self.tiempo + dt
	local fin = (self.repetir or completo or self.completo) and self.clip.dura or self.clip.util
	if self.tiempo >= fin then
		if self.repetir then
			self.tiempo = self.tiempo % self.clip.dura
		else
			self.tiempo, self.parado = fin, true
		end
	end
	self:aplicar()
	if self.parado and self.alTerminar then
		self.alTerminar(self)
	end
end

function Objeto:destruir()
	self.clip = nil
	self.carpeta:Destroy()
end

return R
