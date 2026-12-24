"""Quita lo que nunca se ve (el forro de adentro de la ropa, el pelo de abajo): python visibles.py entrada.glb salida.glb
Desde cada triángulo salen rayos por sus dos caras; si ninguno llega afuera, está tapado. La piel, la boca y los lentes no se tocan."""
import json, struct, sys
import numpy as np
from embreex import rtcore_scene as rs
from embreex.mesh_construction import TriangleMesh
RAYOS, MINIMO = 64, 3   # con menos de tres rayos afuera solo se vería por una rendija
def leer(f): b = open(f, "rb").read(); n = struct.unpack("<I", b[12:16])[0]; return json.loads(b[20:20 + n]), bytearray(b[20 + n + 8:])
def dato(j, B, i):
    a = j["accessors"][i]; v = j["bufferViews"][a["bufferView"]]; o = v.get("byteOffset", 0) + a.get("byteOffset", 0); k = {"SCALAR": 1, "VEC2": 2, "VEC3": 3, "VEC4": 4}[a["type"]]; t = {5121: np.uint8, 5123: np.uint16, 5125: np.uint32, 5126: np.float32}[a["componentType"]]; s = v.get("byteStride", 0)
    if s and s != k*np.dtype(t).itemsize: return np.lib.stride_tricks.as_strided(np.frombuffer(bytes(B), t, 1, o), (a["count"], k), (s, np.dtype(t).itemsize)).copy()
    return np.frombuffer(bytes(B[o:o + a["count"]*k*np.dtype(t).itemsize]), t).reshape(-1, k).copy()
INFECTADOS = {"alfa", "bata", "camila_2", "caminante", "comun", "corredor", "crisol", "eco", "gancho", "guardia", "ortega_2", "saul_2"}      # lo que traen en las manos son sus uñas
SOBRAN = {"PropFunda", "PropPluma", "PropLlaves", "PropBoquilla", "PropLista", "PropValvula", "PropPiso", "PropManguera"}                  # utilería de las escenas de la página
def separa(j, B, cid):
    """quita la utilería que en el juego no sale y pone aparte lo que lleva en las manos, para poder esconderlo cuando agarre otra cosa"""
    for m in list(j["meshes"]):
        if m["name"].startswith("fx"): continue
        for p in m["primitives"]:
            nodo = next(n for n in j["nodes"] if "mesh" in n and j["meshes"][n["mesh"]] is m); hu = [j["nodes"][i]["name"] for i in j["skins"][nodo["skin"]]["joints"]]; J = dato(j, B, p["attributes"]["JOINTS_0"]); W = dato(j, B, p["attributes"]["WEIGHTS_0"]); d = np.array(hu)[J[np.arange(len(J)), W.argmax(1)]]; I = dato(j, B, p["indices"]).reshape(-1, 3); t = d[I]; fuera = np.isin(t, list(SOBRAN)).any(1); G = {}
            if m["name"].startswith("objetos") and cid not in INFECTADOS: G["mano"] = np.isin(t, ["PropArma", "RightHand"]).all(1); G["mano_izq"] = (t == "LeftHand").all(1)
            for n, x in G.items():
                if x.any(): fuera |= x; j["meshes"].append(dict(name=n, primitives=[dict(attributes=dict(p["attributes"]), indices=indices(j, B, I[x]), material=p["material"])])); j["nodes"].append(dict(name=n, mesh=len(j["meshes"]) - 1, skin=nodo["skin"])); a = next((q for q in j["nodes"] if j["nodes"].index(nodo) in q.get("children", [])), None); (a["children"] if a else j["scenes"][0]["nodes"]).append(len(j["nodes"]) - 1)
            if fuera.any(): p["indices"] = indices(j, B, I[~fuera])
def indices(j, B, I):
    I = I.astype(np.uint32); B += b"\0"*(-len(B) % 4); j["bufferViews"].append(dict(buffer=0, byteOffset=len(B), byteLength=I.nbytes, target=34963)); B += I.tobytes(); j["accessors"].append(dict(bufferView=len(j["bufferViews"]) - 1, componentType=5125, count=I.size, type="SCALAR")); return len(j["accessors"]) - 1
def main(ent, sal):
    j, B = leer(ent); separa(j, B, ent.split("/")[-1][:-4]); T = []
    for m in j["meshes"]:
        if m["name"].startswith("fx"): continue
        for p in m["primitives"]: T.append((m["name"], p, dato(j, B, p["attributes"]["POSITION"]).astype(np.float32), dato(j, B, p["indices"]).reshape(-1, 3).astype(np.int64)))
    V = np.concatenate([t[2] for t in T]); o = np.cumsum([0] + [len(t[2]) for t in T]); F = np.concatenate([t[3] + o[i] for i, t in enumerate(T)]); esc = rs.EmbreeScene(); TriangleMesh(esc, V[F].astype(np.float32))
    # direcciones parejas en media esfera, más juntas hacia el frente
    i = np.arange(RAYOS) + .5; z = np.sqrt(1 - i/RAYOS*.985); r = np.sqrt(1 - z*z); g = np.pi*(1 + 5**.5)*i; D = np.c_[r*np.cos(g), r*np.sin(g), z]; antes = quedan = 0
    for n, p, P, I in T:
        antes += len(I)
        if n.startswith(("cuerpo", "vidrio", "mano")): quedan += len(I); continue
        A, b, C = P[I[:, 0]], P[I[:, 1]], P[I[:, 2]]; N = np.cross(b - A, C - A); a = np.linalg.norm(N, axis=1, keepdims=True); N = N/np.maximum(a, 1e-12); u = np.cross(N, np.where(np.abs(N[:, :1]) > .8, [[0, 1., 0]], [[1., 0, 0]])); u /= np.maximum(np.linalg.norm(u, axis=1, keepdims=True), 1e-12); w = np.cross(N, u); ve = np.zeros(len(I), bool)
        for q in ((1/3, 1/3, 1/3), (.8, .1, .1), (.1, .8, .1), (.1, .1, .8)):
            c = A*q[0] + b*q[1] + C*q[2]
            for cara in (1, -1):
                f = np.where(~ve)[0]
                if not len(f): break
                d = (D[None, :, :1]*u[f, None] + D[None, :, 1:2]*w[f, None] + cara*D[None, :, 2:]*N[f, None]).reshape(-1, 3).astype(np.float32); s = np.repeat(c[f] + cara*N[f]*4e-4, RAYOS, 0).astype(np.float32)
                ve[f] |= (esc.run(s, d, np.full(len(s), 3., np.float32)) < 0).reshape(-1, RAYOS).sum(1) >= MINIMO
        # y sus vecinos, por si al moverse se asoman
        k = np.round(P*2e4).astype(np.int64); _, k = np.unique(k, axis=0, return_inverse=True); k = k.ravel()
        for _ in range(2): v = np.zeros(k.max() + 1, bool); v[k[I[ve]].ravel()] = True; ve |= v[k[I]].any(1)
        quedan += ve.sum(); p["indices"] = indices(j, B, I[ve])
    B += b"\0"*(-len(B) % 4); j["buffers"][0]["byteLength"] = len(B); J = json.dumps(j, separators=(",", ":")).encode(); J += b" "*(-len(J) % 4)
    open(sal, "wb").write(struct.pack("<III", 0x46546C67, 2, 28 + len(J) + len(B)) + struct.pack("<II", len(J), 0x4E4F534A) + J + struct.pack("<II", len(B), 0x004E4942) + bytes(B)); print(sal.split("/")[-1], "triángulos", antes, "->", quedan)
if __name__ == "__main__": main(*sys.argv[1:3])
