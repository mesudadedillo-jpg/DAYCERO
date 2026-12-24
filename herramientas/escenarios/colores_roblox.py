"""Rehace la tabla de materiales de roblox_ColoresEscenario.lua con los materiales de base.py: python colores_roblox.py"""
import os, re
import base, texturas
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), "roblox_ColoresEscenario.lua")
TIPO = {"loseta": "CeramicTiles", "azulejo": "CeramicTiles", "adoquin": "Cobblestone", "concreto": "Concrete", "asfalto": "Asphalt", "duela": "WoodPlanks", "madera_piso": "WoodPlanks", "madera": "Wood", "melamina": "Wood", "pared": "Plaster", "paneles": "Fabric",
        "ladrillo": "Brick", "block_rojo": "Brick", "plafon": "Plaster", "pasto": "Grass", "tierra": "Ground", "corteza": "Wood", "corcho": "Cardboard", "lamina": "Metal", "lamina_oxido": "CorrodedMetal", "neutro_metal": "Metal", "neutro_pintado": "SmoothPlastic", "neutro_tela": "Fabric", "hojas": "LeafyGrass", "malla": "Metal"}
def tipo(n, m):
    if m.emi and n != "pantallas": return "Neon"
    if n.startswith(("vidrio", "liquido", "tragaluz")): return "Glass"
    t = m.tex or ""; return TIPO.get(t) or next((v for k, v in TIPO.items() if t.startswith(k)), "SmoothPlastic")
def color(m):
    c = [1, 1, 1] if (m.tex or "").startswith("@") else list(m.color)
    if m.tex and m.tex in texturas.TABLA and not m.tex.startswith("neutro"): c = [a*b for a, b in zip(c, [float(x)**(1/2.2) for x in texturas.obtener(m.tex)["medio"]])]
    return ", ".join(str(round(max(0, min(1, x))*255)) for x in c)
s = open(R).read(); a = s.index("local MATERIALES"); a = s.index("{\n", a) + 2; b = s.index("\n}\n", a); viejas = dict(re.findall(r"^\t(\w+) = (\{.*\}),$", s[a:b], re.M))
for n, m in ((n, m) for n, m in base.MATS.items() if n != "exterior"): viejas[n] = "{ color = Color3.fromRGB(%s), material = Enum.Material.%s, transparencia = %s }" % (color(m), tipo(n, m), 0 if m.alfa in (1, .99) else round(1 - m.alfa, 2))
s = s[:a] + "\n".join(f"\t{k} = {v}," for k, v in sorted(viejas.items())) + s[b:]
open(R, "w").write(s); print(len(viejas), "materiales")
