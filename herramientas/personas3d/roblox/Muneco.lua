--!strict
-- Día Cero: Carne y Acero · AnimacionesPersonajes > Muneco
--
-- Un muñeco R15 de bloques para cada personaje, con sus colores. Es el cuerpo de los jugadores y lo que se ve mientras no importes los modelos:
-- en cuanto un modelo esté en ReplicatedStorage > PersonajesDiaCero, se ve ese y el muñeco se esconde.

type Pinta = { ropa: Color3, pantalon: Color3, piel: Color3, pelo: Color3, zapato: Color3, alto: number?, ancho: number?, bata: boolean?, bola: Color3?, brazos: number?, capucha: boolean?, chaleco: boolean?, sin_pelo: boolean?, cola: boolean?, lentes: boolean? }
local C = Color3.fromRGB
local GRIS, MORADO = C(150, 148, 158), C(150, 100, 220)

local PINTAS: { [string]: Pinta } = {
	estudiante = { ropa = C(168, 44, 48), pantalon = C(52, 66, 102), piel = C(176, 128, 98), pelo = C(44, 32, 28), zapato = C(225, 225, 222) },
	josh = { ropa = C(38, 92, 200), pantalon = C(44, 56, 96), piel = C(214, 170, 146), pelo = C(20, 18, 20), zapato = C(230, 230, 228), lentes = true },
	vale = { ropa = C(240, 132, 34), pantalon = C(30, 30, 34), piel = C(226, 182, 158), pelo = C(112, 62, 42), zapato = C(232, 226, 218), alto = 0.98, cola = true },
	elena = { ropa = C(104, 142, 196), pantalon = C(56, 78, 132), piel = C(188, 138, 108), pelo = C(32, 26, 26), zapato = C(48, 40, 38), alto = 0.95, lentes = true },
	sofia = { ropa = C(238, 238, 236), pantalon = C(116, 120, 128), piel = C(228, 188, 166), pelo = C(22, 20, 24), zapato = C(150, 152, 158), alto = 0.95, bata = true },
	mateo = { ropa = C(126, 130, 138), pantalon = C(104, 106, 110), piel = C(142, 98, 72), pelo = C(28, 22, 22), zapato = C(44, 44, 50), alto = 1.12, ancho = 1.16 },
	comun = { ropa = C(158, 38, 42), pantalon = C(48, 60, 96), piel = GRIS, pelo = C(40, 32, 30), zapato = C(210, 208, 204) },
	corredor = { ropa = C(232, 122, 34), pantalon = C(26, 26, 30), piel = GRIS, pelo = C(24, 20, 22), zapato = C(40, 40, 44), alto = 0.98 },
	bata = { ropa = C(226, 224, 226), pantalon = C(206, 204, 208), piel = GRIS, pelo = C(62, 44, 34), zapato = C(214, 212, 214), alto = 0.97, bata = true, lentes = true },
	guardia = { ropa = C(32, 52, 112), pantalon = C(26, 42, 92), piel = GRIS, pelo = C(26, 24, 26), zapato = C(38, 32, 30), alto = 1.01, ancho = 1.1, chaleco = true },
	gancho = { ropa = C(38, 96, 48), pantalon = C(40, 54, 98), piel = C(118, 120, 128), pelo = C(0, 0, 0), zapato = C(116, 118, 124), alto = 1.05, ancho = 0.92, brazos = 1.3, sin_pelo = true },
	caminante = { ropa = C(76, 84, 48), pantalon = C(66, 72, 42), piel = C(130, 132, 130), pelo = C(38, 30, 28), zapato = C(56, 44, 34), alto = 1.03, ancho = 1.12, bola = C(232, 196, 62) },
	crisol = { ropa = C(176, 146, 92), pantalon = C(46, 48, 54), piel = C(130, 128, 134), pelo = C(0, 0, 0), zapato = C(28, 28, 32), alto = 1.03, ancho = 1.24, bola = C(168, 220, 48), sin_pelo = true },
	eco = { ropa = C(224, 210, 134), pantalon = C(142, 110, 76), piel = C(124, 134, 124), pelo = C(30, 24, 26), zapato = C(182, 164, 130), alto = 0.88, ancho = 0.9, brazos = 1.15 },
	alfa = { ropa = C(24, 24, 28), pantalon = C(86, 88, 92), piel = C(92, 88, 98), pelo = C(0, 0, 0), zapato = C(20, 20, 22), alto = 0.95, ancho = 0.92, capucha = true, sin_pelo = true },
}
-- partes: tamaño y articulación con su padre { padre, C0 en el padre, C1 en la parte, nombre del motor }, en studs, para alguien de 1.75 m
local V = Vector3.new
local PARTES = {
	{ "LowerTorso", V(1.5, 0.55, 0.85), "HumanoidRootPart", V(0, -0.98, 0), V(0, -0.2, 0), "Root" },
	{ "UpperTorso", V(1.7, 1.75, 0.95), "LowerTorso", V(0, 0.2, 0), V(0, -0.86, 0), "Waist" },
	{ "Head", V(1.0, 1.1, 1.0), "UpperTorso", V(0, 0.9, 0), V(0, -0.52, 0), "Neck" },
	{ "LeftUpperArm", V(0.55, 1.05, 0.58), "UpperTorso", V(-0.86, 0.62, 0), V(0.27, 0.4, 0), "LeftShoulder" },
	{ "LeftLowerArm", V(0.48, 0.95, 0.5), "LeftUpperArm", V(0, -0.45, 0), V(0, 0.45, 0), "LeftElbow" },
	{ "LeftHand", V(0.42, 0.42, 0.46), "LeftLowerArm", V(0, -0.45, 0), V(0, 0.16, 0), "LeftWrist" },
	{ "RightUpperArm", V(0.55, 1.05, 0.58), "UpperTorso", V(0.86, 0.62, 0), V(-0.27, 0.4, 0), "RightShoulder" },
	{ "RightLowerArm", V(0.48, 0.95, 0.5), "RightUpperArm", V(0, -0.45, 0), V(0, 0.45, 0), "RightElbow" },
	{ "RightHand", V(0.42, 0.42, 0.46), "RightLowerArm", V(0, -0.45, 0), V(0, 0.16, 0), "RightWrist" },
	{ "LeftUpperLeg", V(0.72, 1.4, 0.78), "LowerTorso", V(-0.38, -0.22, 0), V(0, 0.6, 0), "LeftHip" },
	{ "LeftLowerLeg", V(0.62, 1.35, 0.66), "LeftUpperLeg", V(0, -0.65, 0), V(0, 0.62, 0), "LeftKnee" },
	{ "LeftFoot", V(0.64, 0.36, 1.12), "LeftLowerLeg", V(0, -0.62, 0), V(0, 0.12, 0.2), "LeftAnkle" },
	{ "RightUpperLeg", V(0.72, 1.4, 0.78), "LowerTorso", V(0.38, -0.22, 0), V(0, 0.6, 0), "RightHip" },
	{ "RightLowerLeg", V(0.62, 1.35, 0.66), "RightUpperLeg", V(0, -0.65, 0), V(0, 0.62, 0), "RightKnee" },
	{ "RightFoot", V(0.64, 0.36, 1.12), "RightLowerLeg", V(0, -0.62, 0), V(0, 0.12, 0.2), "RightAnkle" },
}
local RAIZ = V(1.7, 2, 1)

local Muneco = {}
Muneco.PINTAS = PINTAS

local PIELES = { C(224, 180, 156), C(190, 142, 112), C(160, 112, 84), C(208, 160, 130) }
local PELOS = { C(30, 24, 24), C(58, 40, 32), C(96, 66, 44), C(20, 18, 22) }
-- los colores de alguien. Los otros trajes (josh_2…) usan los suyos; los que todavía no se infectan (comun_antes…), la ropa de lo que van a ser con piel sana
local function pinta(quien: string): Pinta
	if PINTAS[quien] then
		return PINTAS[quien]
	end
	local base = PINTAS[(string.gsub(quien, "_%w+$", ""))]
	if base and not string.find(quien, "_antes$") then
		return base
	end
	local n = 0
	for k = 1, #quien do
		n += string.byte(quien, k)
	end
	local ropa = if base then base.ropa else C(90 + n * 7 % 120, 90 + n * 13 % 120, 90 + n * 29 % 120)
	return { ropa = ropa, pantalon = if base then base.pantalon else C(52, 66, 102), piel = PIELES[n % 4 + 1], pelo = PELOS[n % 3 + 1], zapato = C(214, 212, 208), alto = if base then base.alto else 1, ancho = if base then base.ancho else 1 }
end

local function color(p: Pinta, n: string): Color3
	if n == "Head" or string.find(n, "Hand") then
		return p.piel
	elseif string.find(n, "Leg") or n == "LowerTorso" then
		return p.pantalon
	elseif string.find(n, "Foot") then
		return p.zapato
	end
	return p.ropa
end

-- lo que cuelga del muñeco y ayuda a reconocerlo de lejos: pelo, capucha, chaleco, bata, bola
local function adorno(m: Model, a: BasePart, nombre: string, tam: Vector3, donde: CFrame, c: Color3, forma: Enum.PartType?, material: Enum.Material?)
	local x = Instance.new("Part")
	x.Name, x.Size, x.Color = nombre, tam, c
	x.Shape = forma or Enum.PartType.Block
	x.Material = material or Enum.Material.SmoothPlastic
	x.CanCollide, x.CanQuery, x.CanTouch, x.Massless = false, false, false, true
	x.CFrame = a.CFrame * donde
	local w = Instance.new("WeldConstraint")
	w.Part0, w.Part1 = a, x
	w.Parent = x
	x.Parent = m
end

-- quien = nombre del personaje; conHumanoide = para que lo maneje un jugador
function Muneco.hacer(quien: string, conHumanoide: boolean?): Model
	local p = pinta(quien)
	local alto, ancho, brazos = p.alto or 1, p.ancho or 1, p.brazos or 1
	local m = Instance.new("Model")
	m.Name = quien
	local raiz = Instance.new("Part")
	raiz.Name, raiz.Size, raiz.Transparency = "HumanoidRootPart", RAIZ, 1
	raiz.CanCollide = conHumanoide == true -- con esto choca el jugador; lo demás del cuerpo no estorba
	raiz.Parent = m
	m.PrimaryPart = raiz
	m:SetAttribute("Cadera", Muneco.piso(quien))
	local P: { [string]: BasePart } = { HumanoidRootPart = raiz }
	for _, d in PARTES do
		local n = d[1] :: string
		local brazo = string.find(n, "Arm") or string.find(n, "Hand")
		local k = V(if brazo then 1 else ancho, alto * (if brazo then brazos else 1), if brazo then 1 else ancho)
		local x = Instance.new("Part")
		x.Name = n
		x.Size = (d[2] :: Vector3) * k
		x.Color = color(p, n)
		x.Material = Enum.Material.SmoothPlastic
		x.CanCollide, x.CanTouch, x.Massless = false, false, n ~= "UpperTorso"
		local de = P[d[3] :: string]
		local kd = if string.find(de.Name, "Arm") then V(1, alto * brazos, 1) else V(ancho, alto, ancho)
		local j = Instance.new("Motor6D")
		j.Name = d[6] :: string
		j.C0, j.C1 = CFrame.new((d[4] :: Vector3) * (if de == raiz then V(1, 1, 1) else kd)), CFrame.new((d[5] :: Vector3) * k)
		j.Part0, j.Part1 = de, x
		x.CFrame = de.CFrame * j.C0 * j.C1:Inverse()
		j.Parent = x
		x.Parent = m
		P[n] = x
	end
	local cab, tor = P.Head, P.UpperTorso
	if not p.sin_pelo then
		adorno(m, cab, "Pelo", V(1.12, 0.5, 1.12), CFrame.new(0, 0.42 * alto, 0.03), p.pelo)
		adorno(m, cab, "PeloAtras", V(1.12, if p.cola then 1.0 else 0.7, 0.3), CFrame.new(0, 0.12 * alto, 0.46), p.pelo)
		if p.cola then
			adorno(m, cab, "Cola", V(0.3, 1.2, 0.3), CFrame.new(0, -0.25, 0.72) * CFrame.Angles(math.rad(12), 0, 0), p.pelo)
		end
	end
	if p.capucha then
		adorno(m, cab, "Capucha", V(1.24, 1.2, 0.7), CFrame.new(0, 0.12, 0.34), p.ropa)
		adorno(m, cab, "CapuchaArriba", V(1.24, 0.24, 1.2), CFrame.new(0, 0.62, 0.02), p.ropa)
	end
	local infectado = p.piel == GRIS or quien == "gancho" or quien == "caminante" or quien == "crisol" or quien == "eco" or quien == "alfa"
	for _, s in { -1, 1 } do -- los ojos dicen de qué bando es
		adorno(m, cab, "Ojo", V(0.16, 0.16, 0.06), CFrame.new(0.22 * s, 0.06, -0.5), if infectado then (if p.piel == GRIS then MORADO else C(255, 120, 40)) else C(24, 22, 26), nil, if infectado then Enum.Material.Neon else nil)
	end
	if p.lentes then
		adorno(m, cab, "Lentes", V(0.86, 0.26, 0.05), CFrame.new(0, 0.06, -0.55), C(20, 20, 24), nil, Enum.Material.Glass)
	end
	if p.chaleco then
		adorno(m, tor, "Chaleco", V(1.84 * ancho, 1.4 * alto, 1.14 * ancho), CFrame.new(0, 0.1, 0), C(20, 26, 44))
	end
	if p.bata then
		adorno(m, P.LowerTorso, "FaldonBata", V(1.62 * ancho, 1.7 * alto, 0.2), CFrame.new(0, -0.8, 0.46), p.ropa)
	end
	if p.bola then
		local r = if quien == "crisol" then 1.9 else 1.3
		adorno(m, P.LowerTorso, "Bola", V(r, r, r), CFrame.new(0, 0.35, -0.75), p.bola, Enum.PartType.Ball, Enum.Material.Neon)
	end
	if quien == "gancho" then
		adorno(m, cab, "Lengua", V(0.14, 1.9, 0.14), CFrame.new(0, -1.05, -0.56), C(96, 48, 130))
	end
	if conHumanoide then
		local h = Instance.new("Humanoid")
		h.RigType = Enum.HumanoidRigType.R15
		h.AutomaticScalingEnabled = false
		h.RequiresNeck = false
		h.BreakJointsOnDeath = false
		h.DisplayDistanceType = Enum.HumanoidDisplayDistanceType.None
		h.HealthDisplayType = Enum.HumanoidHealthDisplayType.AlwaysOff
		h.HipHeight = Muneco.piso(quien) - RAIZ.Y / 2
		h.UseJumpPower = true
		h.JumpPower = 42
		h.Parent = m
	end
	return m
end

-- a cuántos studs del piso queda el centro del cuerpo
function Muneco.piso(quien: string): number
	local alto = pinta(quien).alto or 1
	local y = 0.98 -- de la raíz a la cadera, y de ahí para abajo por la pierna
	y += (-0.2 + 0.22 + 0.6 + 0.65 + 0.62 + 0.62 + 0.12 + 0.18) * alto
	return y
end

return Muneco
