"""Vuelve a grabar solo algunas animaciones en modelos ya hechos, sin repetir mallas ni texturas: python reanima.py caminar,correr,trotar entrada/ salida/ cid…
Arma el esqueleto de cada quien, calcula los movimientos con la biblioteca de siempre y escribe esas pistas dentro del .glb."""
import json, os, struct, sys, traceback
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
import numpy as np
from mathutils import Vector

def leer(f): b = open(f, "rb").read(); n = struct.unpack("<I", b[12:16])[0]; return json.loads(b[20:20 + n]), b[20 + n + 8:]
def num(j, B, i):
    a = j["accessors"][i]; v = j["bufferViews"][a["bufferView"]]; o = v.get("byteOffset", 0) + a.get("byteOffset", 0); k = {"SCALAR": 1, "VEC3": 3, "VEC4": 4, "MAT4": 16}[a["type"]]; return np.frombuffer(B, np.float32, a["count"]*k, o).reshape(-1, k).astype(float)
def por(a, b): ax, ay, az, aw = np.moveaxis(np.asarray(a, float), -1, 0); bx, by, bz, bw = np.moveaxis(np.asarray(b, float), -1, 0); return np.stack([aw*bx + ax*bw + ay*bz - az*by, aw*by - ax*bz + ay*bw + az*bx, aw*bz + ax*by - ay*bx + az*bw, aw*bw - ax*bx - ay*by - az*bz], -1)

def suelas(j, B):
    """los puntos de abajo de cada zapato (ejes de Blender), para que el pie no se meta en el piso"""
    P = []
    for m in j["meshes"]:
        if m["name"].startswith(("fx", "pelo", "vidrio")): continue
        for p in m["primitives"]: V = num(j, B, p["attributes"]["POSITION"]); P.append(V[V[:, 1] < .03])
    P = np.vstack(P); P = np.c_[P[:, 0], -P[:, 2], P[:, 1]]; return {l: P[P[:, 0]*x > .01][::5] for l, x in (("L", 1), ("R", -1))}

def persona(cid, j=None, B=None):
    """su esqueleto listo para moverse, como lo deja Persona.animar"""
    import elenco, movimientos as mv
    from persona import armar_esqueleto, RigPersona
    bpy.ops.wm.read_factory_settings(use_empty=True); q = elenco.ELENCO[cid](); q.cuerpo(); arm = armar_esqueleto({k: Vector(v) for k, v in q.J.items()}); s = suelas(j, B) if j else None; rig = RigPersona(arm, s, q.tuerce()); rig.puntas = {}; E = mv.Estilo(**q._mezcla("estilo")); E.cid = cid; E.persona = q; q.rig = rig; E.__dict__.update(json.loads(os.environ.get("ESTILO", "{}")).get(cid, {})); return q, rig, E

def graba(q, rig, E, nombre, sp):
    fn, n = q.movimiento(E, rig, sp); fn = q.enlaza(nombre, fn, E, rig) if nombre in q._mezcla("anims") else fn; fn = q.con_boca(nombre, fn) if q.mandibula else fn; Q = {h: [] for h in rig.orden}; L, S = [], {}
    for i in range(n + 1):
        p = fn((i/n) % 1.); qs, loc = rig.resolver(p); L.append(loc)
        for h, x in qs.items():
            x = np.array([x.x, x.y, x.z, x.w]); Q[h].append(-x if Q[h] and Q[h][-1] @ x < 0 else x)
        for h, e in p.get("escala", {}).items(): S.setdefault(h, []).append(e)
    return n, {h: np.array(x) for h, x in Q.items()}, np.array(L), {h: np.array(x) for h, x in S.items() if len(x) == n + 1}

def escribe(j, B, A):
    """A: {nombre: (n, giros, lugar de la raíz, tamaños)} -> el .glb con esas animaciones cambiadas (o agregadas)"""
    B = bytearray(B); N = {n.get("name"): i for i, n in enumerate(j["nodes"])}
    def mete(X, tipo):
        nonlocal B
        X = np.asarray(X, np.float32); B += b"\0"*(-len(B) % 4); j["bufferViews"].append(dict(buffer=0, byteOffset=len(B), byteLength=X.nbytes)); B += X.tobytes(); a = dict(bufferView=len(j["bufferViews"]) - 1, componentType=5126, count=len(X), type=tipo)
        if tipo == "SCALAR": a["min"], a["max"] = [float(X.min())], [float(X.max())]
        j["accessors"].append(a); return len(j["accessors"]) - 1
    for nombre, (n, Q, L, S) in A.items():
        t = mete(np.arange(n + 1)/30, "SCALAR"); uno = mete([0.], "SCALAR"); C, M = [], []
        def canal(h, que, X, tipo):
            k = np.ptp(np.asarray(X), 0).max() < 1e-6; M.append(dict(input=uno if k else t, output=mete(X[:1] if k else X, tipo), interpolation="LINEAR")); C.append(dict(sampler=len(M) - 1, target=dict(node=N[h], path=que)))
        for h, q in Q.items():
            if h not in N: continue
            r = np.array(j["nodes"][N[h]].get("rotation", [0, 0, 0, 1.])); canal(h, "rotation", por(r[None], q), "VEC4")
        h = "HumanoidRootPart"; r = np.array(j["nodes"][N[h]].get("rotation", [0, 0, 0, 1.])); p = np.array(j["nodes"][N[h]].get("translation", [0, 0, 0.])); v = por(por(r[None], np.c_[L, 0*L[:, :1]]), r*[-1, -1, -1, 1])[:, :3]; canal(h, "translation", p + v, "VEC3")
        vieja = next((a for a in j["animations"] if a["name"] == nombre), None); molde = vieja or next(a for a in j["animations"] if a["name"] == "caminar")
        # lo que no es cuerpo (accesorios, efectos): como estaba, quieto en su primer valor
        ya = {(c["target"]["node"], c["target"]["path"]) for c in C}
        for c in molde["channels"]:
            k = (c["target"]["node"], c["target"]["path"]); h = j["nodes"][k[0]]["name"]
            if k in ya: continue
            if k[1] == "scale" and h in S: canal(h, "scale", np.repeat(S[h][:, None], 3, 1), "VEC3"); continue
            s = molde["samplers"][c["sampler"]]; X = num(j, B, s["output"]); canal(h, k[1], X[:1], "VEC4" if X.shape[1] == 4 else "VEC3")
        nueva = dict(name=nombre, channels=C, samplers=M)
        if vieja: j["animations"][j["animations"].index(vieja)] = nueva
        else: j["animations"].append(nueva)
    B += b"\0"*(-len(B) % 4); j["buffers"][0]["byteLength"] = len(B); J = json.dumps(j, separators=(",", ":")).encode(); J += b" "*(-len(J) % 4)
    return struct.pack("<III", 0x46546C67, 2, 28 + len(J) + len(B)) + struct.pack("<II", len(J), 0x4E4F534A) + J + struct.pack("<II", len(B), 0x004E4942) + bytes(B)

def uno(cid, cuales, ent, sal):
    j, B = leer(f"{ent}/{cid}.glb"); q, rig, E = persona(cid, j, B); an = q._mezcla("anims"); A = {}
    for n in cuales:
        sp = an.get(n)
        if sp is None: continue
        A[n] = graba(q, rig, E, n, sp)
    open(f"{sal}/{cid}.glb", "wb").write(escribe(j, B, A)); import movimientos as mv; print("OK", cid, {n: a[0] for n, a in A.items()}, dict(caminar=round(E.v_caminar, 2), **(dict(trotar=round(mv.v_trotar(E), 2)) if "trotar" in A else {}), correr=round(E.v_correr, 2)), flush=True)
if __name__ == "__main__":
    c, ent, sal = sys.argv[1:4]; os.makedirs(sal, exist_ok=True)
    for x in sys.argv[4:]:
        try: uno(x, c.split(","), ent, sal)
        except Exception: print("FALLO", x); traceback.print_exc()
