--!nocheck
-- Día Cero: Carne y Acero · AnimacionesObjetos > Datos
-- Junta los datos de cada objeto (uno por módulo hijo). No hay que tocar nada aquí: los pasos están en el script LEEME de esta carpeta.
local D = {}
for _, m in ipairs(script:GetChildren()) do
	if m:IsA("ModuleScript") then
		D[m.Name] = require(m)
	end
end
return D
