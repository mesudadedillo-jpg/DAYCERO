"""Costuras y despliegue UV del maniquí. Las costuras se escriben por nombre de vértice (lado izquierdo) y se reflejan solas.
15 islas: cabeza, pecho, espalda, 2 brazos, 2 piernas, 4 de las manos (dorso y palma) y 4 de los pies (empeine y suela)."""
import bpy, bmesh

def caminos(sexo):
    f = sexo == "mujer"; q, cod = (4, 7) if f else (5, 8); r0 = 4 if f else 5
    cr, kr = ("C3", "K4") if f else ("C5", "K5")
    aro = [f"c6.{cr}", f"o1.{q-1}", f"o2.{q-1}", f"o3.{q-1}", f"b5.{kr}", f"b4.{kr}", "Ax6", f"c5.{cr}"]
    P = lambda r, cols: [f"P{r}_{c}" for c in cols]; C = []
    C.append([f"K{k}_9" for k in "1234J"] + ["Ku9", "Nt5", "Nb5", "Na5", "N15"])                                 # nuca
    C.append([f"N1{k}" for k in range(6)])                                                                       # base del cuello
    C.append((["N13"] if f else ["N13", "TN"]) + ["T3", "T4", "T5", "T6"] + [f"o2.{j}" for j in range(q)])       # filo del hombro
    lado = ["y1", "z1", "s.r0", "s.r1", "s.r2", "s.r3", "s.r4", "s.r5"] if f else ["f0", "s.6", "s.7", "s.8", "s.r1", "s.r2", "s.r3", "s.r4", "s.r5"]
    C.append(["Ax6", "AF"] + lado + ["P05_C"])                                                                   # costado
    C.append(["c0.r7", "c1.r7", "c2.r7", "H0", "P05_H"])                                                         # entrepierna
    C.append(aro + aro[:1]); C.append(["Ax6"] + [f"A{r}_6" for r in range(r0, 15)])                              # brazo: aro y línea interior
    C.append([f"A14_{k}" for k in range(8)] + ["A14_0"])                                                         # muñeca
    punta = lambda d, n: [f"D{d}r{r}_7" for r in range(1, n+1)] + [f"D{d}r{n}_6", f"D{d}y", f"D{d}r{n}_4"] + [f"D{d}r{r}_3" for r in range(n, 0, -1)]
    C.append(["A14_0", "H1i"] + punta(1, 6) + ["H3i", "H4i"] + punta(2, 7) + ["Hw1"] + punta(3, 7) + ["Hw2"] + punta(4, 7) + ["Hw3"] + punta(5, 7) + ["H4m", "H3m", "H2m", "H1m", "A14_4"])
    C.append(P("05", "BACDEFGHB")); C.append(P("05", "G") + [f"P{r}_G" for r in ("1", "2", "3", "4", "K", "S1", "S2", "S3", "S4", "S5", "F0")])   # pierna
    C.append(P("F0", "BACDEFGHB")); C.append(["PF0_F", "PF1_F", "PF2_F"])                                         # tobillo y talón
    C.append([f"PF{r}_D" for r in range(7, 1, -1)] + ["PF2_E", "PF2_F"] + [f"PF{r}_G" for r in range(2, 8)] + ["PF7_F", "PF7_E", "PF7_D"])        # orilla de la suela
    return C

def desplegar(ob, nom, sexo):
    me = ob.data; i = {n: k for k, n in enumerate(nom)}; ar = {tuple(sorted(e.vertices)): e for e in me.edges}; otro = lambda n: n + "'" if n + "'" in i else n
    for c in caminos(sexo):
        for lado in (lambda n: n, otro):
            for a, b in zip(c, c[1:]): ar[tuple(sorted((i[lado(a)], i[lado(b)])))].use_seam = True
    bpy.ops.object.select_all(action="DESELECT"); ob.select_set(True); bpy.context.view_layer.objects.active = ob
    if not me.uv_layers: me.uv_layers.new(name="UVMap")
    bpy.ops.object.mode_set(mode="EDIT"); bpy.ops.mesh.select_all(action="SELECT"); bpy.ops.uv.select_all(action="SELECT")
    bpy.ops.uv.unwrap(method="ANGLE_BASED", margin=0.004); bpy.ops.uv.average_islands_scale(); bpy.ops.uv.pack_islands(margin=0.006, rotate=True)
    bpy.ops.object.mode_set(mode="OBJECT")
