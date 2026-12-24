"""Arma el paquete de Roblox de los personajes: python unir_roblox.py salida.rbxmx
   -> una carpeta AnimacionesPersonajes para ReplicatedStorage, con el Reproductor, el Cliente, las Reglas del juego y los movimientos de cada quien.
Los movimientos salen de los .glb ya hechos (salida/web) y de los que comparten todos (practica.py). No hay que subir animaciones a Roblox:
van escritas en los ModuleScripts y el Reproductor mueve los huesos (o los Motor6D, si es un personaje R15 normal).

Cómo van guardados: por cada hueso, cuánto gira respecto a su padre medido en los ejes del modelo (x derecha del modelo hacia -x, y arriba, el frente a -z,
como en Roblox). Así la misma animación sirve en cualquier esqueleto con los mismos nombres, sin importar hacia dónde apunten sus huesos."""
import json, os, struct, sys, uuid
import numpy as np
AQUI = os.path.dirname(os.path.abspath(__file__)); SAL = os.environ.get("SALIDA_PJ", os.path.join(AQUI, "salida")); WEB = os.path.join(SAL, "web")
REGLAS = os.path.join(AQUI, "../../juego/reglas.json")
REPO = os.path.join(AQUI, "../..")
def velocidades():
    """a qué velocidad pisa cada quien sin resbalar (m/s), del catálogo de la página"""
    t = open(os.path.join(REPO, "datos", "modelos3d.js"), encoding="utf8").read(); L = json.JSONDecoder().raw_decode(t[t.index("["):])[0]; return {m["id"]: m.get("velocidades") or {} for m in L}
# quién es quién en el juego: nombre en Roblox -> (modelo, modelo de antes de infectarse)
QUIENES = dict(josh=("josh_1", None), vale=("vale_1", None), elena=("elena_1", None), sofia=("sofia_1", None), mateo=("mateo_1", None), estudiante=("estudiante", None),
               **{k: (k, k + "_antes") for k in ("comun", "corredor", "bata", "guardia", "gancho", "caminante", "crisol", "eco", "alfa")})
# los demás modelos: otros trajes y el resto del elenco. Traen sus medidas y se mueven como quien dice aquí
COMO = dict(josh_2="josh", josh_3="josh", vale_2="vale", elena_2="elena", elena_3="elena", sofia_2="sofia", mateo_2="mateo", mateo_3="mateo", camila_1="vale", fernanda_1="vale", fernanda_2="vale", bata_antes="vale", corredor_antes="vale", eco_antes="vale",
            camila_2="comun", ortega_2="comun", saul_2="comun", **{k: "estudiante" for k in "ivan_0 ivan_1 ivan_2 mauricio ortega_1 saul_1 zet comun_antes guardia_antes gancho_antes caminante_antes crisol_antes alfa_antes".split()})
HUESOS = "HumanoidRootPart LowerTorso UpperTorso Head LeftUpperArm LeftLowerArm LeftHand RightUpperArm RightLowerArm RightHand LeftUpperLeg LeftLowerLeg LeftFoot RightUpperLeg RightLowerLeg RightFoot Mandibula Lengua1 Lengua2 Lengua3 Lengua4".split()
SOLAS = {"morir", "contagio", "despertar", "rodar", "tocado", "derribado", "pararse", "zafarse", "inyectarse", "lanzar", "estocar", "tomar_vuelo", "gritar", "toser_gas", "inflarse", "golpe", "levantarse"}

# ---------------------------------------------------------------- leer un .glb
def leer(ruta):
    b = open(ruta, "rb").read(); n = struct.unpack("<I", b[12:16])[0]; return json.loads(b[20:20 + n]), b[20 + n + 8:]
def dato(j, B, i):
    a = j["accessors"][i]; v = j["bufferViews"][a["bufferView"]]; o = v.get("byteOffset", 0) + a.get("byteOffset", 0); k = {"SCALAR": 1, "VEC3": 3, "VEC4": 4}[a["type"]]
    return np.frombuffer(B, np.float32, a["count"]*k, o).reshape(-1, k).astype(float)
def por(a, b):  # producto de cuaterniones x y z w
    ax, ay, az, aw = np.moveaxis(a, -1, 0); bx, by, bz, bw = np.moveaxis(b, -1, 0)
    return np.stack([aw*bx + ax*bw + ay*bz - az*by, aw*by - ax*bz + ay*bw + az*bx, aw*bz + ax*by - ay*bx + az*bw, aw*bw - ax*bx - ay*by - az*bz], -1)
def inv(q): return q*np.array([-1, -1, -1, 1.])
def a_tiempos(T, V, t, giro):
    """valores en los tiempos t (recta entre claves; los giros, normalizados y sin dar la vuelta larga)"""
    if len(T) == 1: return np.repeat(V, len(t), 0)
    i = np.clip(np.searchsorted(T, t, "right") - 1, 0, len(T) - 2); u = np.clip((t - T[i])/np.maximum(T[i + 1] - T[i], 1e-9), 0, 1)[:, None]; a, b = V[i], V[i + 1].copy()
    if giro: s = np.sign((a*b).sum(1, keepdims=True)); s[s == 0] = 1; b *= s
    r = a*(1 - u) + b*u; return r/np.linalg.norm(r, axis=1, keepdims=True) if giro else r

class Modelo:
    def __init__(m, ruta):
        m.j, m.B = leer(ruta); N = m.j["nodes"]; m.i = {n.get("name"): k for k, n in enumerate(N)}; m.padre = {}
        for k, n in enumerate(N):
            for c in n.get("children", []): m.padre[N[c].get("name")] = n.get("name")
        m.q0 = {n["name"]: np.array(n.get("rotation", [0, 0, 0, 1.])) for n in N if n.get("name")}; m.p0 = {n["name"]: np.array(n.get("translation", [0, 0, 0.])) for n in N if n.get("name")}
        m.huesos = [h for h in HUESOS if h in m.i]; m.alto = m.p0["HumanoidRootPart"][1]
        m.pierna = float(np.linalg.norm(m.p0["LeftLowerLeg"]) + np.linalg.norm(m.p0["LeftFoot"]))
    def clips(m): return {a["name"]: a for a in m.j.get("animations", [])}
    def giros(m, a, fps):
        """{hueso: (n, 4)} en los ejes del modelo, y cuánto se mueve la cadera (en alturas de cadera)"""
        C = {}; fin = 0.
        for c in a["channels"]:
            s = a["samplers"][c["sampler"]]; n = m.j["nodes"][c["target"]["node"]]["name"]
            if n in m.huesos and c["target"]["path"] in ("rotation", "translation"): T = dato(m.j, m.B, s["input"])[:, 0]; C[n, c["target"]["path"]] = (T, dato(m.j, m.B, s["output"])); fin = max(fin, T[-1])
        ini = min(T[0] for T, _ in C.values()); dura = fin - ini; n = max(2, int(round(dura*fps)) + 1); t = np.linspace(ini, fin, n); G, L = {}, {}
        for h in m.huesos:
            q = a_tiempos(*C[h, "rotation"], t, True) if (h, "rotation") in C else np.repeat(m.q0[h][None], n, 0); p = m.padre.get(h); A, R = G.get(p, (None, None))
            ga = q if A is None else por(A, q); gr = np.repeat(m.q0[h][None], n, 0) if R is None else por(R, np.repeat(m.q0[h][None], n, 0)); G[h] = (ga, gr); d = por(ga, inv(gr)); L[h] = d if A is None else por(inv(por(A, inv(R))), d)
        r = "HumanoidRootPart"; P = (a_tiempos(*C[r, "translation"], t, False) if (r, "translation") in C else np.repeat(m.p0[r][None], n, 0)) - m.p0[r]
        vuelta = np.array([-1, 1, -1, 1.]); return {h: q*vuelta for h, q in L.items()}, P*vuelta[:3]/m.alto, dura, n

    def reposo(m):
        """dónde está y cómo está girado cada hueso en la pose de descanso (ejes del .glb)"""
        P, Q = {}, {}
        for h in m.huesos: p = m.padre.get(h); P[h], Q[h] = (P[p] + rota(Q[p], m.p0[h]), por(Q[p], m.q0[h])) if p in Q else (m.p0[h], m.q0[h])
        return P, Q
    def puno(m):
        """el puño derecho respecto a la muñeca: dónde se agarra un arma, hacia dónde va la punta y con qué lado pega (ejes de Roblox)"""
        q = m.reposo()[1]["RightHand"]; punta = np.array([-.1219, .6662, .7357]); punta /= np.linalg.norm(punta); filo = np.array([0, 1., 0]) - punta[1]*punta; filo /= np.linalg.norm(filo); v = np.array([-1, 1, -1.])
        return [round(float(x), 4) for x in np.r_[rota(q, np.array([-.0192, .1270, -.0046])*m.alto/.9931)*v, rota(q, punta)*v, rota(q, filo)*v]]
    def vidrio(m):
        """de qué color y qué tan transparente es lo que se trasluce (lentes, baba, el saco del Crisol)"""
        from PIL import Image; import io
        for x in m.j.get("meshes", []):
            for p in x["primitives"]:
                t = m.j["materials"][p["material"]]
                if not t["name"].endswith("_vidrio") or x["name"].startswith("fx"): continue
                b = t["pbrMetallicRoughness"]; a = b.get("baseColorFactor", [1, 1, 1, 1])[3]; im = m.j["images"][m.j["textures"][b["baseColorTexture"]["index"]]["source"]]; v = m.j["bufferViews"][im["bufferView"]]; T = np.asarray(Image.open(io.BytesIO(m.B[v.get("byteOffset", 0):v.get("byteOffset", 0) + v["byteLength"]])).convert("RGB"))
                A = m.j["accessors"][p["attributes"]["TEXCOORD_0"]]; w = m.j["bufferViews"][A["bufferView"]]; U = np.frombuffer(m.B, np.float32, A["count"]*2, w.get("byteOffset", 0) + A.get("byteOffset", 0)).reshape(-1, 2) % 1; c = T[(U[:, 1]*(T.shape[0] - 1)).astype(int), (U[:, 0]*(T.shape[1] - 1)).astype(int)].mean(0)
                return [int(round(x)) for x in c] + [round(1 - max(a, .12), 2)]
def rota(q, v): return por(por(q, np.r_[v, 0]), inv(q))[:3]

# ---------------------------------------------------------------- escribirlos
LETRAS = "".join(chr(c) for c in range(35, 127) if chr(c) not in "\\]"); BASE = len(LETRAS); TOPE = BASE*BASE - 1
def letras(v, lim):
    k = np.clip(np.round((np.asarray(v)/lim*.5 + .5)*TOPE), 0, TOPE).astype(int).ravel(); return "".join(LETRAS[a // BASE] + LETRAS[a % BASE] for a in k)
def clip(m, a, nombre):
    # los menos cuadros por segundo con los que no se nota: ningún hueso se aparta 3 grados ni la cadera un centímetro
    F, Q, dura, n0 = m.giros(a, 60); t0 = np.linspace(0, dura, n0)
    for fps in (10, 15, 20, 30, 40):
        L, P, _, n = m.giros(a, fps); t = np.linspace(0, dura, n); err = max(np.degrees(2*np.arccos(np.clip(np.abs((a_tiempos(t, L[h], t0, True)*F[h]).sum(1)), 0, 1))).max() for h in m.huesos)
        if err < 3 and np.abs(a_tiempos(t, P, t0, False) - Q).max()*m.alto < .01: break
    hs, S = [], []
    for h in m.huesos:
        q = L[h]*np.where(L[h][:, 3:4] < 0, -1, 1)
        if np.abs(q[:, :3]).max() < 2e-3: continue                       # ese hueso no se mueve en esta animación
        hs.append(h); S.append(letras(q[:, :3], 1.))
    lim = max(.02, float(np.abs(P).max())); return dict(d=round(float(dura), 4), n=n, u=nombre in SOLAS, m=sin_mano(m, a), h=hs, s=S, p=letras(P, lim) if np.abs(P).max() > 2e-3 else "", l=round(lim, 5))
def lua(v, s=1):
    if isinstance(v, bool): return "true" if v else "false"
    if isinstance(v, (int, float)): return repr(round(float(v), 5)) if isinstance(v, float) else str(v)
    if isinstance(v, str): return json.dumps(v, ensure_ascii=False) if not any(c in v for c in "\n") else "[==[" + v + "]==]"
    t = "\t"*s
    if isinstance(v, list): return "{ " + ", ".join(lua(x, s) for x in v) + " }" if all(not isinstance(x, (dict, list)) for x in v) else "{\n" + "".join(f"{t}\t{lua(x, s + 1)},\n" for x in v) + t + "}"
    c = lambda k: k if k.isidentifier() and k not in ("end", "and", "or", "not", "if", "then", "repeat", "until", "while", "do", "local", "function", "return", "for", "in", "nil", "true", "false", "break", "else", "elseif") else f"[{json.dumps(k, ensure_ascii=False)}]"
    if len(v) < 7 and all(not isinstance(x, (dict, list)) for x in v.values()) and sum(len(str(x)) + len(k) for k, x in v.items()) < 110: return "{ " + ", ".join(f"{c(k)} = {lua(x, s)}" for k, x in v.items()) + " }"
    return "{\n" + "".join(f"{t}\t{c(k)} = {lua(x, s + 1)},\n" for k, x in v.items()) + t + "}"
def sin_mano(m, a):
    """lo que lleva en la mano no se ve en esta animación (en la página se encoge a cero)"""
    for c in a["channels"]:
        if m.j["nodes"][c["target"]["node"]]["name"] == "PropArma" and c["target"]["path"] == "scale": return bool(dato(m.j, m.B, a["samplers"][c["sampler"]]["output"]).max() < .1)
    return False
def modulo(quien, C, m, V={}, quieto="reposo", de=None):
    v = m.vidrio()
    cab = dict(alto=round(m.alto, 4), pierna=round(m.pierna, 4), pasos={k: V[k] for k in ("caminar", "trotar", "correr") if k in V} or dict(caminar=1.3, trotar=2.6, correr=3.3), quieto=quieto, puno=m.puno()); cab.update(dict(vidrio=v) if v else {}); cab.update({"de": de} if de else {})
    f = [f"-- Movimientos de {quien}. Lo escribió unir_roblox.py: no hay que tocar nada aquí.", "return { " + ", ".join(f"{k} = {lua(x)}" for k, x in cab.items()) + ", clips = {"]
    for n, c in C.items(): f.append(f"\t[\"{n}\"] = {{ d = {c['d']}, n = {c['n']}, u = {'true' if c['u'] else 'false'}, m = {'false' if c['m'] else 'true'}, l = {c['l']}, h = {{ " + ", ".join(f'"{h}"' for h in c["h"]) + " }, p = \"" + c["p"].replace('"', '\\"') + "\", s = {\n" + "".join("\t\t\"" + s.replace('"', '\\"') + "\",\n" for s in c["s"]) + "\t} },")
    return "\n".join(f + ["} }", ""])

# ---------------------------------------------------------------- el archivo .rbxmx
def xml(t): return t.replace("]]>", "]]]]><![CDATA[>")
class Cosa:
    def __init__(c, clase, nombre, fuente=None, hijos=(), **p): c.clase, c.nombre, c.fuente, c.hijos, c.p = clase, nombre, fuente, list(hijos), p
    def texto(c, s="\t"):
        o = [f'{s}<Item class="{c.clase}" referent="RBX{uuid.uuid4().hex.upper()}">', f"{s}\t<Properties>", f'{s}\t\t<string name="Name">{c.nombre}</string>']
        if c.fuente is not None: o.append(f'{s}\t\t<ProtectedString name="Source"><![CDATA[{xml(c.fuente)}]]></ProtectedString>')
        for k, (t, v) in c.p.items(): o.append(f'{s}\t\t<{t} name="{k}">{v}</{t}>')
        return "\n".join(o + [f"{s}\t</Properties>"] + [h.texto(s + "\t") for h in c.hijos] + [f"{s}</Item>"])
def fuente(n): return open(os.path.join(AQUI, "roblox", n + ".lua"), encoding="utf8").read()

def reglas():
    R = json.load(open(REGLAS)); R.pop("leeme", None); [h.pop("clip", None) for h in R["habilidades"].values() if isinstance(h, dict)]; quita = lambda d: {k: quita(v) for k, v in d.items() if k != "leeme"} if isinstance(d, dict) else d; R = quita(R)
    return "--!strict\n-- Las reglas de Día Cero: vida, daño, velocidades, carga viral, habilidades Z/X/C y cosas del lugar.\n-- Son las mismas de la práctica de la página (juego/reglas.json); las distancias están en metros y las velocidades en metros por segundo.\n-- Para pasar a studs divide entre Reglas.metros_por_stud:  local studs = Reglas.infectados.gancho.correr / Reglas.metros_por_stud\n-- `ritmo_practica` solo es para la página: en Roblox usa 1.\nlocal Reglas = " + lua(R, 0) + "\n\nreturn Reglas\n"

def todo():
    D = {}; V = velocidades(); base = Modelo(os.path.join(SAL, "practica", "cuerpo.glb")); D["comunes"] = modulo("todos", {n: clip(base, a, n) for n, a in base.clips().items()}, base)
    for k, (cid, antes) in QUIENES.items():
        m = Modelo(f"{WEB}/{cid}.glb"); C = {n: clip(m, a, n) for n, a in m.clips().items()}
        if antes: q = Modelo(f"{WEB}/{antes}.glb"); C["contagio"] = clip(q, q.clips()["contagio"], "contagio")
        D[k] = modulo(k, C, m, V.get(cid, {}), "reposo" if antes else "alerta"); print(k, len(C), "movimientos", len(D[k])//1024, "KB")
    for k, de in COMO.items():
        if os.path.exists(f"{WEB}/{k}.glb"): D[k] = modulo(k, {}, Modelo(f"{WEB}/{k}.glb"), V.get(k, {}), "reposo", de)
    # hacia dónde cuelgan los brazos en la pose de descanso (para los R15 normales, que los traen derechos hacia abajo)
    G = {}
    for h in base.huesos: p = base.padre.get(h); G[h] = base.q0[h] if p not in G else por(G[p], base.q0[h])
    def eje(h): q = G[h]; v = por(por(q, np.array([0, 1., 0, 0])), inv(q))[:3]; return v*np.array([-1, 1, -1])
    B = {h: [round(float(x), 4) for x in eje(h)] for h in base.huesos if "Arm" in h or "Hand" in h}
    pose = "-- Hacia dónde apunta cada parte del brazo en la pose de descanso de los modelos (ejes del modelo, el frente a -z). Lo escribió unir_roblox.py.\nreturn " + lua(B, 0) + "\n"
    return Cosa("Folder", "AnimacionesPersonajes", hijos=[
        Cosa("Script", "LEEME", fuente("LEEME"), Disabled=("bool", "true")), Cosa("ModuleScript", "Reproductor", fuente("Reproductor")), Cosa("ModuleScript", "Habilidades", fuente("Habilidades")), Cosa("ModuleScript", "Muneco", fuente("Muneco")), Cosa("ModuleScript", "Vivos", fuente("Vivos")), Cosa("ModuleScript", "Reglas", reglas()),
        Cosa("Script", "Cliente", fuente("Cliente"), RunContext=("token", "2")), Cosa("BoolValue", "Muestrario", Value=("bool", "false")), Cosa("Script", "Probador", fuente("Probador"), RunContext=("token", "2")), Cosa("StringValue", "ProbarA", Value=("string", "")),
        Cosa("Folder", "Datos", hijos=[Cosa("ModuleScript", "Descanso", pose)] + [Cosa("ModuleScript", k, s) for k, s in D.items()])])

if __name__ == "__main__":
    c = todo(); s = '<roblox xmlns:xmime="http://www.w3.org/2005/05/xmlmime" xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" version="4">\n' + c.texto() + "\n</roblox>\n"; open(sys.argv[1], "w", encoding="utf8").write(s); print("OK", len(s)//1024, "KB")
