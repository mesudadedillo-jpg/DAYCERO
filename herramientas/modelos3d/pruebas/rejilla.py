# Rejilla de cuadros limpia: líneas iso sobre la piel (anillos a lo largo de cada parte + columnas alrededor).
import numpy as np, math, bpy, bmesh
PARTES = {"tronco": ("LowerTorso", "UpperTorso", "HumanoidRootPart"), "cabeza": ("Head",),
          "brazoL": ("LeftUpperArm", "LeftLowerArm", "LeftHand"), "brazoR": ("RightUpperArm", "RightLowerArm", "RightHand"),
          "piernaL": ("LeftUpperLeg", "LeftLowerLeg"), "piernaR": ("RightUpperLeg", "RightLowerLeg"),
          "pieL": ("LeftFoot",), "pieR": ("RightFoot",)}

def etiquetas(ob, suavizar=16):
    gi = {g.index: g.name for g in ob.vertex_groups}
    nom = {b: p for p, bs in PARTES.items() for b in bs}
    partes = list(PARTES); ix = {p: i for i, p in enumerate(partes)}
    F = np.zeros((len(ob.data.vertices), len(partes)))
    for v in ob.data.vertices:
        for g in v.groups:
            n = gi.get(g.group)
            if n in nom: F[v.index, ix[nom[n]]] += g.weight
    F[F.sum(1) == 0, 0] = 1
    F /= F.sum(1)[:, None]
    # suaviza un poco los campos para que las costuras salgan limpias
    ed = np.array([e.vertices[:] for e in ob.data.edges])
    for _ in range(suavizar):
        acc = np.zeros_like(F); cnt = np.zeros(len(F))
        np.add.at(acc, ed[:, 0], F[ed[:, 1]]); np.add.at(acc, ed[:, 1], F[ed[:, 0]])
        np.add.at(cnt, ed[:, 0], 1); np.add.at(cnt, ed[:, 1], 1)
        F = 0.5 * F + 0.5 * acc / np.maximum(cnt, 1)[:, None]
    lab = np.array(partes)[F.argmax(1)]
    return lab, {p: F[:, ix[p]] - np.delete(F, ix[p], 1).max(1) for p in partes}

def _proy_polilinea(P, pts):
    # arco a lo largo de la polilínea y punto/tangente más cercanos
    best_d = np.full(len(P), 1e9); u = np.zeros(len(P)); T = np.zeros((len(P), 3)); C = np.zeros((len(P), 3)); acc = 0
    for a, b in zip(pts[:-1], pts[1:]):
        d = b - a; L = np.linalg.norm(d); t = np.clip(((P - a) @ d) / (L*L), 0, 1)
        q = a + t[:, None] * d; dist = np.linalg.norm(P - q, axis=1)
        m = dist < best_d; best_d[m] = dist[m]; u[m] = acc + t[m]*L; T[m] = d / L; C[m] = q[m]; acc += L
    return u, T, C

def campos(R, lab, ejes):
    """R: coords de reposo. ejes: parte -> (polilínea, vector de referencia). Devuelve u (m) y ángulo (rad)."""
    u = np.zeros(len(R)); ang = np.zeros(len(R))
    for p, (pts, ref) in ejes.items():
        m = lab == p
        if not m.any(): continue
        uu, T, C = _proy_polilinea(R[m], np.array(pts))
        r = R[m] - C; r -= (r * T).sum(1)[:, None] * T
        e1 = np.array(ref, float) - (T @ np.array(ref, float))[:, None] * T; e1 /= np.linalg.norm(e1, axis=1)[:, None]
        e2 = np.cross(T, e1)
        u[m] = uu; ang[m] = np.arctan2((r * e2).sum(1), (r * e1).sum(1))
    return u, ang

def _iso(tri, f, niveles_paso, Pv, envolver=False, desf=0.0, aux=None):
    segs = []
    F = f[tri]                                   # (n,3)
    if envolver:
        F = np.mod(F, 2*math.pi)
        sal = (F.max(1) - F.min(1)) > math.pi
        F[sal] = np.where(F[sal] < math.pi, F[sal] + 2*math.pi, F[sal])
    F = F / niveles_paso - desf
    k0 = np.ceil(F.min(1)); k1 = np.floor(F.max(1))
    for k in range(int(k0.min()), int(k1.max()) + 1):
        sel = (k0 <= k) & (k1 >= k)
        if not sel.any(): continue
        t = tri[sel]; g = F[sel] - k
        pts = []; ax = []
        for i, j in ((0, 1), (1, 2), (2, 0)):
            a, b = g[:, i], g[:, j]
            cruza = (a * b < 0) | ((a == 0) ^ (b == 0))
            s = np.where(cruza, a / np.where(a - b == 0, 1, a - b), np.nan)
            pts.append(Pv[t[:, i]] + s[:, None] * (Pv[t[:, j]] - Pv[t[:, i]]))
            if aux is not None: ax.append(aux[t[:, i]] + s * (aux[t[:, j]] - aux[t[:, i]]))
        pts = np.stack(pts, 1)                   # (n,3 aristas,3)
        if aux is not None: ax = np.stack(ax, 1)
        ok = ~np.isnan(pts[:, :, 0])
        for n in range(len(t)):
            idx = np.nonzero(ok[n])[0]
            if len(idx) < 2: continue
            q0, q1 = pts[n][idx[0]], pts[n][idx[1]]
            if aux is not None:
                a0, a1 = ax[n][idx[0]], ax[n][idx[1]]
                if a0 < 0 and a1 < 0: continue
                if a0 < 0: q0 = q0 + (q1 - q0) * (a0 / (a0 - a1))
                elif a1 < 0: q1 = q0 + (q1 - q0) * (a0 / (a0 - a1))
            segs.append((q0, q1))
    return segs

def rejilla(pose_me, R, lab, ejes, pasos, columnas, nombre, grosor=0.0011, color=(0.07, 0.075, 0.085), G=None):
    """pose_me: malla posada (misma topología que R). pasos/columnas: por parte."""
    pose_me.calc_loop_triangles()
    tri = np.array([lt.vertices[:] for lt in pose_me.loop_triangles])
    Pv = np.array([v.co[:] for v in pose_me.vertices])
    bb = bmesh.new(); bb.from_mesh(pose_me); bmesh.ops.recalc_face_normals(bb, faces=bb.faces); bb.normal_update()
    bb.verts.ensure_lookup_table(); Nv = np.array([bb.verts[i].normal[:] for i in range(len(Pv))]); bb.free()
    print("normales hacia afuera", round(float(((Pv - Pv.mean(0)) * Nv).sum(1).__gt__(0).mean()), 3), flush=True)
    Pv = Pv + Nv * 0.0016
    u_p, a_p = {}, {}
    for p in ejes:
        uu, aa = campos(R, np.array([p] * len(R)), {p: ejes[p]}); u_p[p] = uu; a_p[p] = aa
    segs = []
    hechas = set()
    for p in ejes:
        g = G[p]
        tp = tri[(g[tri] > -0.25).any(1)]
        if len(tp) == 0: continue
        segs += _iso(tp, u_p[p], pasos[p], Pv, desf=0.5, aux=g)
        segs += _iso(tp, a_p[p], 2*math.pi / columnas[p], Pv, envolver=True, desf=0.5, aux=g)
        # costura: donde esta parte deja de mandar (una sola vez por par de partes)
        if p in ("cabeza", "brazoL", "brazoR", "pieL", "pieR"):
            tb = tri[(g[tri] >= 0).any(1) & (g[tri] < 0).any(1)]
            segs += _iso(tb, g, 1.0, Pv, desf=0.0)
    vs = np.array([c for s in segs for c in s]); ed = [(2*i, 2*i + 1) for i in range(len(segs))]
    m = bpy.data.meshes.new(nombre); m.from_pydata(vs.tolist(), ed, []); m.update()
    o = bpy.data.objects.new(nombre, m); bpy.context.scene.collection.objects.link(o)
    b = bmesh.new(); b.from_mesh(m); bmesh.ops.remove_doubles(b, verts=b.verts, dist=2e-5); b.to_mesh(m); b.free()
    if __import__("os").environ.get("DEPURA2"):
        from mathutils.bvhtree import BVHTree
        bv = BVHTree.FromPolygons([v.co.copy() for v in pose_me.vertices], [p_.vertices[:] for p_ in pose_me.polygons])
        dentro = []
        for v in m.vertices:
            loc, nor, _, d = bv.find_nearest(v.co)
            if loc is not None: dentro.append(((v.co - loc).dot(nor) < 0, v.co.z, v.co.y))
        dentro = np.array(dentro, float)
        zmn = min(v.co.z for v in pose_me.vertices)
        bel = (dentro[:, 2] < -0.03) & (dentro[:, 1] > 0.8) & (dentro[:, 1] < 0.9)
        Zs = np.array([v.co.z for v in pose_me.vertices]); Ys = np.array([v.co.y for v in pose_me.vertices]); Xs = np.array([v.co.x for v in pose_me.vertices])
        bm_ = (Ys < -0.03) & (Zs > 0.8) & (Zs < 0.9) & (np.abs(Xs) < 0.1)
        from collections import Counter
        print("DEP2 cuerpo en caja", bm_.sum(), Counter(lab[bm_]).most_common(), "zmin", zmn)
        print("DEP2 dentro total", dentro[:, 0].mean(), "vientre", dentro[bel, 0].mean(), bel.sum(), flush=True)
    for x in bpy.context.selected_objects: x.select_set(False)
    o.select_set(True); bpy.context.view_layer.objects.active = o
    bpy.ops.object.convert(target="CURVE")
    o.data.bevel_depth = grosor; o.data.bevel_resolution = 1
    mw = bpy.data.materials.new("lineas"); mw.use_nodes = True
    mw.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (*color, 1)
    mw.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.8
    o.data.materials.append(mw)
    print("rejilla", nombre, len(segs), flush=True)
    return o
