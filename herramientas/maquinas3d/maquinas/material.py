"""Material con las cuatro texturas (color, sombra-rugosidad-metal, normal y luz) listo para Blender y para glTF."""
import bpy

def con_texturas(nombre, base, luz=False, fuerza=1.0, solo_color=False, rugosidad=.5, alfa=1.):
    m = bpy.data.materials.new(nombre); m.use_nodes = True; nt = m.node_tree; b = nt.nodes['Principled BSDF']; b.location = (300, 0)
    def tex(suf, datos, y):
        im = bpy.data.images.load(f'{base}_{suf}.png', check_existing=True); im.colorspace_settings.name = 'Non-Color' if datos else 'sRGB'; t = nt.nodes.new('ShaderNodeTexImage'); t.image = im; t.location = (-500, y); t.label = suf; return t
    c = tex('color', False, 350); nt.links.new(c.outputs[0], b.inputs['Base Color'])
    if solo_color:                                                      # vidrios: solo color, muy lisos y un poco transparentes
        b.inputs['Roughness'].default_value = rugosidad; b.inputs['Alpha'].default_value = alfa; m.use_backface_culling = True
        if alfa < 1: m.surface_render_method = 'BLENDED'
        return m
    o = tex('orm', True, 50); s = nt.nodes.new('ShaderNodeSeparateColor'); s.location = (-200, 50); nt.links.new(o.outputs[0], s.inputs[0]); nt.links.new(s.outputs[1], b.inputs['Roughness']); nt.links.new(s.outputs[2], b.inputs['Metallic'])
    n = tex('normal', True, -250); nm = nt.nodes.new('ShaderNodeNormalMap'); nm.location = (-200, -250); nt.links.new(n.outputs[0], nm.inputs['Color']); nt.links.new(nm.outputs[0], b.inputs['Normal'])
    if luz: e = tex('luz', False, -550); nt.links.new(e.outputs[0], b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value = fuerza
    # la sombra horneada solo la usa glTF
    g = bpy.data.node_groups.get('glTF Material Output') or bpy.data.node_groups.new('glTF Material Output', 'ShaderNodeTree')
    if not g.interface.items_tree: g.interface.new_socket('Occlusion', in_out='INPUT', socket_type='NodeSocketFloat')
    q = nt.nodes.new('ShaderNodeGroup'); q.node_tree = g; q.location = (300, -450); nt.links.new(s.outputs[0], q.inputs[0]); return m

def malla(nombre, d, mat, escala=.001):
    """malla de Blender (metros) a partir de una pieza desplegada, con sus normales"""
    import numpy as np
    me = bpy.data.meshes.new(nombre); T = d['T']; me.from_pydata((d['V'] * escala).tolist(), [], T.tolist()); u = me.uv_layers.new(name='UVMap'); u.data.foreach_set('uv', d['uv'][T.ravel()].ravel().astype(np.float32)); me.polygons.foreach_set('use_smooth', [True] * len(T)); me.normals_split_custom_set(d['N'][T.ravel()].tolist()); me.materials.append(mat); return me
