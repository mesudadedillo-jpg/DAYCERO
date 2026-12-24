"""Materiales procedurales para la malla alta (se hornean a texturas en la baja)."""
import bpy

def lin(c):
    """sRGB (0-1) a lineal."""
    return tuple((x/12.92 if x <= 0.04045 else ((x + 0.055)/1.055) ** 2.4) for x in c[:3])

def _n(nt, tipo, x=0, y=0, **props):
    n = nt.nodes.new(tipo); n.location = (x, y)
    for k, v in props.items():
        if k in n.inputs: n.inputs[k].default_value = v
        else: setattr(n, k, v)
    return n

def material(nombre, color, tipo="tela", rug=0.75, metal=0.0, escala=1.0, infectado=False, sucio=0.0, emision=None, alfa=None):
    m = bpy.data.materials.new(nombre)
    m.use_nodes = True
    color = lin(color)
    nt = m.node_tree; L = nt.links
    bsdf = nt.nodes["Principled BSDF"]
    bsdf.inputs["Roughness"].default_value = rug
    bsdf.inputs["Metallic"].default_value = metal
    tc = _n(nt, "ShaderNodeTexCoord", -1400, 0)
    base = _n(nt, "ShaderNodeRGB", -900, 300); base.outputs[0].default_value = (*color, 1)
    col = base.outputs[0]
    bump_h = None
    # ---- patrón según el tipo ----
    if tipo in ("tela", "punto", "mezclilla", "pelo", "piel", "goma", "cuero", "biomasa", "metal", "plastico", "papel", "vendas", "liso"):
        ruido = _n(nt, "ShaderNodeTexNoise", -1100, 100, Scale=60.0*escala, Detail=6.0, Roughness=0.6)
        L.new(tc.outputs["Object"], ruido.inputs["Vector"])
        var = _n(nt, "ShaderNodeMix", -700, 250, data_type="RGBA", blend_type="MULTIPLY")
        var.inputs["Factor"].default_value = {"piel": 0.18, "pelo": 0.15, "mezclilla": 0.35, "tela": 0.12, "punto": 0.14, "biomasa": 0.5,
                                              "cuero": 0.2, "goma": 0.1, "metal": 0.25, "plastico": 0.06, "papel": 0.08, "vendas": 0.25, "liso": 0.04}[tipo]
        L.new(col, var.inputs["A"]); L.new(ruido.outputs["Color"], var.inputs["B"])
        col = var.outputs["Result"]
        bump_h = ruido.outputs["Fac"]
    if tipo == "mezclilla":   # sarga diagonal y desgaste
        w = _n(nt, "ShaderNodeTexWave", -1100, -150, wave_type="BANDS", bands_direction="DIAGONAL", Scale=420.0*escala, Distortion=1.5)
        L.new(tc.outputs["Object"], w.inputs["Vector"])
        mx = _n(nt, "ShaderNodeMix", -550, 250, data_type="RGBA", blend_type="OVERLAY"); mx.inputs["Factor"].default_value = 0.25
        L.new(col, mx.inputs["A"]); L.new(w.outputs["Color"], mx.inputs["B"]); col = mx.outputs["Result"]
        bump_h = w.outputs["Fac"]
        des = _n(nt, "ShaderNodeTexNoise", -1100, -400, Scale=6.0, Detail=3.0)
        L.new(tc.outputs["Object"], des.inputs["Vector"])
        cr = _n(nt, "ShaderNodeValToRGB", -800, -400)
        cr.color_ramp.elements[0].position = 0.5; cr.color_ramp.elements[1].position = 0.95
        cr.color_ramp.elements[1].color = (0.45, 0.45, 0.45, 1)
        L.new(des.outputs["Fac"], cr.inputs["Fac"])
        cl = _n(nt, "ShaderNodeMix", -400, 250, data_type="RGBA", blend_type="SCREEN"); cl.inputs["B"].default_value = (0.12, 0.15, 0.22, 1)
        L.new(cr.outputs["Color"], cl.inputs["Factor"]); L.new(col, cl.inputs["A"]); col = cl.outputs["Result"]
    if tipo == "punto":       # tejido de sudadera: canalé fino
        w = _n(nt, "ShaderNodeTexWave", -1100, -150, wave_type="BANDS", bands_direction="Z", Scale=900.0*escala, Distortion=0.5)
        L.new(tc.outputs["Object"], w.inputs["Vector"]); bump_h = w.outputs["Fac"]
    if tipo == "pelo":        # mechones
        w = _n(nt, "ShaderNodeTexWave", -1100, -150, wave_type="RINGS", rings_direction="SPHERICAL", Scale=420.0, Distortion=1.2, Detail=2.0)   # hebras finas
        L.new(tc.outputs["Object"], w.inputs["Vector"])
        mx = _n(nt, "ShaderNodeMix", -550, 250, data_type="RGBA", blend_type="MULTIPLY"); mx.inputs["Factor"].default_value = 0.22
        L.new(col, mx.inputs["A"]); L.new(w.outputs["Color"], mx.inputs["B"]); col = mx.outputs["Result"]
        bump_h = w.outputs["Fac"]
    if tipo == "piel" and infectado:   # venas oscuras
        vor = _n(nt, "ShaderNodeTexVoronoi", -1100, -200, feature="DISTANCE_TO_EDGE", Scale=26.0)
        dist = _n(nt, "ShaderNodeTexNoise", -1300, -250, Scale=8.0, Detail=4.0)
        mixv = _n(nt, "ShaderNodeVectorMath", -1200, -150, operation="ADD")
        L.new(tc.outputs["Object"], mixv.inputs[0]); L.new(dist.outputs["Color"], mixv.inputs[1])
        L.new(mixv.outputs[0], vor.inputs["Vector"])
        cr = _n(nt, "ShaderNodeValToRGB", -900, -200)
        cr.color_ramp.elements[0].position = 0.0; cr.color_ramp.elements[0].color = (0.05, 0.02, 0.04, 1)
        cr.color_ramp.elements[1].position = 0.035; cr.color_ramp.elements[1].color = (1, 1, 1, 1)
        L.new(vor.outputs["Distance"], cr.inputs["Fac"])
        mk = _n(nt, "ShaderNodeTexNoise", -1100, -500, Scale=4.0, Detail=2.0)
        L.new(tc.outputs["Object"], mk.inputs["Vector"])
        mkr = _n(nt, "ShaderNodeValToRGB", -800, -500); mkr.color_ramp.elements[0].position = 0.45; mkr.color_ramp.elements[1].position = 0.62
        L.new(mk.outputs["Fac"], mkr.inputs["Fac"])
        venas = _n(nt, "ShaderNodeMix", -500, -200, data_type="RGBA", blend_type="MIX")
        venas.inputs["B"].default_value = (1, 1, 1, 1)
        L.new(mkr.outputs["Color"], venas.inputs["Factor"])   # donde la máscara es blanca no hay venas
        L.new(cr.outputs["Color"], venas.inputs["A"])
        mv = _n(nt, "ShaderNodeMix", -300, 250, data_type="RGBA", blend_type="MULTIPLY"); mv.inputs["Factor"].default_value = 0.85
        L.new(col, mv.inputs["A"]); L.new(venas.outputs["Result"], mv.inputs["B"]); col = mv.outputs["Result"]
    if sucio > 0:             # manchas de biomasa / mugre
        ns = _n(nt, "ShaderNodeTexNoise", -1100, -700, Scale=3.5, Detail=8.0, Roughness=0.7)
        L.new(tc.outputs["Object"], ns.inputs["Vector"])
        cr = _n(nt, "ShaderNodeValToRGB", -800, -700)
        cr.color_ramp.elements[0].position = 0.66 - 0.07*sucio; cr.color_ramp.elements[1].position = 0.7 - 0.07*sucio
        L.new(ns.outputs["Fac"], cr.inputs["Fac"])
        ms = _n(nt, "ShaderNodeMix", -200, 250, data_type="RGBA", blend_type="MIX"); ms.inputs["B"].default_value = (0.05, 0.025, 0.03, 1)
        L.new(cr.outputs["Color"], ms.inputs["Factor"]); L.new(col, ms.inputs["A"]); col = ms.outputs["Result"]
    # oclusión ambiental: sombra en pliegues y uniones
    ao = _n(nt, "ShaderNodeAmbientOcclusion", -300, 500, samples=16, only_local=True); ao.inputs["Distance"].default_value = 0.04
    mao = _n(nt, "ShaderNodeMix", -100, 300, data_type="RGBA", blend_type="MULTIPLY"); mao.inputs["Factor"].default_value = 0.65
    L.new(col, mao.inputs["A"]); L.new(ao.outputs["AO"], mao.inputs["B"]) if False else L.new(ao.outputs["Color"], mao.inputs["B"])
    ao.inputs["Color"].default_value = (1, 1, 1, 1)
    L.new(mao.outputs["Result"], bsdf.inputs["Base Color"])
    if bump_h is not None:
        b = _n(nt, "ShaderNodeBump", -200, -300)
        b.inputs["Strength"].default_value = {"mezclilla": 0.35, "punto": 0.25, "pelo": 0.18, "piel": 0.12, "biomasa": 0.5, "vendas": 0.4}.get(tipo, 0.15)
        b.inputs["Distance"].default_value = 0.002
        L.new(bump_h, b.inputs["Height"]); L.new(b.outputs["Normal"], bsdf.inputs["Normal"])
    if emision:
        bsdf.inputs["Emission Color"].default_value = (*emision[:3], 1)
        bsdf.inputs["Emission Strength"].default_value = emision[3] if len(emision) > 3 else 3.0
    if alfa is not None:
        bsdf.inputs["Alpha"].default_value = alfa
    return m

def simple(nombre, color, rug=0.5, metal=0.0, emision=None, alfa=None):
    m = bpy.data.materials.new(nombre); m.use_nodes = True
    color = lin(color)
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*color, 1); b.inputs["Roughness"].default_value = rug; b.inputs["Metallic"].default_value = metal
    if emision:
        b.inputs["Emission Color"].default_value = (*emision[:3], 1); b.inputs["Emission Strength"].default_value = emision[3] if len(emision) > 3 else 3.0
    if alfa is not None:
        b.inputs["Alpha"].default_value = alfa
        try: m.surface_render_method = "BLENDED"
        except Exception: pass
    return m
