"""Materiales con desgaste para hornear: pintura que se pela en los filos, rayones, mugre en los rincones, polvo arriba, óxido.
Cada material entrega cuatro cosas (color, rugosidad, metal y relieve) y taller.py las hornea en las texturas del objeto."""
import math
import bpy

P = dict(rug=.5, metal=0, filo=0, bajo=(.55, .56, .58), bajo_metal=1, bajo_rug=.35, rayas=0, mugre=.4, mugre_color=(.035, .03, .024), polvo=.15,
         polvo_color=(.32, .30, .27), oxido=0, grano=0, grano_esc=900, vario=.06, cepillo=0, veta=0, tejido=0, sangre=0, picado=0, gota=0, abajo=0)
MAT = {
    # metales pintados y desnudos
    'aluminio_negro': dict(color=(.012, .0125, .014), rug=.42, metal=.55, filo=.62, bajo=(.62, .63, .65), rayas=.42, grano=.10, polvo=.10),
    'aluminio': dict(color=(.50, .51, .53), rug=.36, metal=1, cepillo=.5, rayas=.35, mugre=.45, polvo=.05),
    'acero': dict(color=(.33, .335, .35), rug=.34, metal=1, cepillo=.35, rayas=.5, mugre=.6, polvo=.04, oxido=.08),
    'acero_usado': dict(color=(.20, .20, .21), rug=.45, metal=1, rayas=.7, mugre=.7, oxido=.38, polvo=.05, picado=.4),
    'fierro': dict(color=(.045, .045, .048), rug=.5, metal=.85, filo=.8, bajo=(.42, .42, .43), rayas=.6, mugre=.6, oxido=.30, polvo=.1, picado=.6),
    'cromo': dict(color=(.62, .63, .65), rug=.13, metal=1, rayas=.25, mugre=.35, polvo=0),
    'laton': dict(color=(.58, .40, .16), rug=.3, metal=1, rayas=.4, mugre=.6, polvo=0),
    'cobre': dict(color=(.60, .28, .15), rug=.35, metal=1, rayas=.2, mugre=.5, polvo=0),
    'pintura_roja': dict(color=(.36, .010, .010), rug=.33, metal=0, filo=.6, bajo=(.40, .40, .41), rayas=.4, mugre=.5, polvo=.12, grano=.05, grano_esc=500),
    'pintura_locker': dict(color=(.150, .272, .450), rug=.42, metal=0, filo=.72, bajo=(.25, .245, .24), rayas=.55, mugre=.65, polvo=.12, oxido=.24, abajo=.24, grano=.08, grano_esc=400, gota=.5),
    'pintura_gris': dict(color=(.20, .21, .22), rug=.45, metal=0, filo=.7, bajo=(.40, .40, .41), rayas=.45, mugre=.6, polvo=.18, oxido=.12, gota=.4),
    'pintura_blanca': dict(color=(.58, .585, .57), rug=.38, metal=0, filo=.55, bajo=(.30, .30, .31), rayas=.35, mugre=.6, polvo=.05, oxido=.05, gota=.55, grano=.04, grano_esc=500),
    'pintura_amarilla': dict(color=(.70, .37, .015), rug=.42, metal=0, filo=.7, bajo=(.10, .10, .11), rayas=.5, mugre=.55, polvo=.08),
    # plásticos, hule, fibra
    'plastico_blanco': dict(color=(.58, .585, .575), rug=.40, rayas=.55, mugre=.65, polvo=.06, grano=.12, vario=.08, gota=.30, filo=.30, bajo=(.42, .41, .38), bajo_metal=0, bajo_rug=.7),
    'plastico_gris': dict(color=(.075, .08, .088), rug=.52, rayas=.35, mugre=.4, polvo=.2, grano=.25, filo=.35, bajo=(.20, .21, .22), bajo_metal=0, bajo_rug=.7),
    'plastico_negro': dict(color=(.014, .014, .016), rug=.48, rayas=.3, mugre=.3, polvo=.22, grano=.25, filo=.4, bajo=(.07, .07, .075), bajo_metal=0, bajo_rug=.7),
    'plastico_amarillo': dict(color=(.72, .40, .02), rug=.42, rayas=.3, mugre=.5, polvo=.05, grano=.12, filo=.25, bajo=(.75, .55, .2), bajo_metal=0),
    'plastico_naranja': dict(color=(.75, .19, .015), rug=.42, rayas=.3, mugre=.5, polvo=.05, grano=.12),
    'plastico_azul': dict(color=(.02, .11, .34), rug=.38, rayas=.3, mugre=.4, polvo=.05, grano=.1, filo=.2, bajo=(.2, .3, .5), bajo_metal=0),
    'plastico_morado': dict(color=(.12, .02, .2), rug=.4, rayas=.2, mugre=.3, polvo=.05, grano=.1),
    'butaca_amarilla': dict(color=(.62, .33, .025), rug=.46, rayas=.65, mugre=.7, polvo=.18, grano=.3, grano_esc=350, filo=.3, bajo=(.70, .52, .22), bajo_metal=0, bajo_rug=.7, vario=.1),
    'goma': dict(color=(.013, .013, .013), rug=.82, mugre=.2, polvo=.42, grano=.4, grano_esc=600, rayas=.1),
    'espuma': dict(color=(.02, .02, .022), rug=.95, mugre=.1, polvo=.3, grano=1.0, grano_esc=260),
    'carbono': dict(color=(.014, .0145, .016), rug=.30, metal=0, tejido=1, rayas=.35, mugre=.25, polvo=.12, filo=.12, bajo=(.12, .12, .12), bajo_metal=0),
    'cable': dict(color=(.012, .012, .013), rug=.55, mugre=.2, polvo=.3), 'cable_rojo': dict(color=(.42, .012, .010), rug=.5, mugre=.4, polvo=.1),
    'cable_azul': dict(color=(.012, .07, .38), rug=.5, mugre=.4, polvo=.1),
    'cinta_negra': dict(color=(.018, .018, .019), rug=.36, mugre=.3, polvo=.25, grano=.2, vario=.12), 'cinta_gris': dict(color=(.26, .265, .27), rug=.38, metal=.25, mugre=.5, polvo=.1, grano=.5, grano_esc=500, vario=.1),
    'cinta_canela': dict(color=(.36, .20, .075), rug=.24, mugre=.35, polvo=.08, grano=.12, vario=.12), 'correa': dict(color=(.62, .31, .012), rug=.85, mugre=.6, polvo=.15, grano=.9, grano_esc=420),
    'correa_negra': dict(color=(.02, .02, .021), rug=.88, mugre=.3, polvo=.3, grano=.9, grano_esc=420),
    # madera, papel, tela
    'triplay': dict(color=(.36, .215, .105), rug=.62, veta=.9, rayas=.45, mugre=.65, polvo=.18, filo=.5, bajo=(.45, .31, .17), bajo_metal=0, bajo_rug=.85, vario=.12),
    'pino': dict(color=(.47, .30, .145), rug=.72, veta=1.2, rayas=.35, mugre=.7, polvo=.15, vario=.22, filo=.35, bajo=(.56, .40, .23), bajo_metal=0, bajo_rug=.9),
    'formaica': dict(color=(.30, .165, .075), rug=.34, veta=.6, rayas=.55, mugre=.5, polvo=.22, filo=.6, bajo=(.42, .30, .18), bajo_metal=0, bajo_rug=.9),
    'papel': dict(color=(.72, .69, .60), rug=.9, mugre=.4, polvo=.05, vario=.1), 'carton': dict(color=(.40, .26, .14), rug=.92, mugre=.5, polvo=.1, grano=.4, vario=.12),
    'tela_negra': dict(color=(.022, .022, .026), rug=.95, mugre=.2, polvo=.35, grano=1.0, grano_esc=300, vario=.2), 'tela_roja': dict(color=(.28, .022, .02), rug=.95, mugre=.4, polvo=.2, grano=1.0, grano_esc=300, vario=.2),
    'mezclilla': dict(color=(.05, .085, .17), rug=.95, mugre=.4, polvo=.2, grano=1.0, grano_esc=300, vario=.25),
    'acero_trampa': dict(color=(.17, .165, .16), rug=.5, metal=1, rayas=.6, mugre=.7, oxido=.50, polvo=.05, picado=.6, sangre=.55),
    'lamina_oxidada': dict(color=(.20, .20, .20), rug=.55, metal=1, rayas=.5, mugre=.7, oxido=.85, polvo=.1, picado=.8), 'pasta_roja': dict(color=(.30, .02, .025), rug=.6, mugre=.4, polvo=.1), 'pasta_verde': dict(color=(.03, .14, .07), rug=.6, mugre=.4, polvo=.1),
    # óptica y adentro oscuro
    'lente': dict(color=(.004, .005, .012), rug=.05, metal=0, mugre=.1, polvo=.05, rayas=.05), 'hueco': dict(color=(.004, .004, .0045), rug=.9, mugre=0, polvo=0, vario=0),
    'blanco_sucio': dict(color=(.66, .65, .60), rug=.5, mugre=.75, polvo=.05, rayas=.3, gota=.4),
    'cuerda': dict(color=(.40, .31, .19), rug=.95, mugre=.6, polvo=.2, grano=1.0, grano_esc=240, vario=.15), 'hueso': dict(color=(.27, .185, .105), rug=.42, mugre=.8, mugre_color=(.05, .008, .008), polvo=0, rayas=.3, grano=.4, vario=.2),
    # lo orgánico
    'biomasa': dict(color=(.018, .006, .008), rug=.34, mugre=.1, polvo=0, grano=.6, grano_esc=160, vario=.5),
    'carne': dict(color=(.092, .021, .024), rug=.33, mugre=.75, mugre_color=(.012, .003, .005), polvo=0, grano=.8, grano_esc=120, vario=.75),
    'vena': dict(color=(.030, .004, .010), rug=.25, mugre=.3, polvo=0, grano=.5, grano_esc=200, vario=.4),
}
# materiales que no se hornean: vidrio y luces (color, alfa, rugosidad, emisión)
SUELTOS = {
    'vidrio': ((.11, .17, .18), .19, .03, None), 'vidrio_sucio': ((.20, .22, .20), .17, .10, None), 'vidrio_ambar': ((.45, .30, .08), .35, .06, None), 'membrana': ((.13, .018, .030), .46, .14, None),
    'luz_azul': ((.01, .09, .30), 1, .3, (.04, .42, 1.0)), 'luz_azul_fuerte': ((.02, .20, .5), 1, .3, (.07, .56, 1.0)), 'luz_blanca': ((.7, .75, .8), 1, .3, (.85, .93, 1.0)),
    'luz_roja': ((.4, .01, .01), 1, .3, (1, .05, .02)), 'luz_verde': ((.01, .3, .05), 1, .3, (.05, .9, .2)), 'luz_ambar': ((.4, .16, .01), 1, .3, (1, .42, .03)),
    'suero_azul': ((.008, .085, .36), 1, .10, (.004, .045, .19)), 'suero_rojo': ((.30, .003, .006), 1, .10, (.075, .001, .002)), 'suero_blanco': ((.74, .75, .72), 1, .12, (.10, .10, .10)),
    'suero_milagro': ((.012, .16, .46), 1, .08, (.012, .20, .55)), 'suero_infecto': ((.13, .002, .004), 1, .08, (.15, .002, .004)), 'nucleo': ((.34, .27, .015), 1, .18, (.17, .125, .006)),
}


class Nodos:
    """atajos para escribir nodos como si fueran fórmulas"""
    def __init__(s, nt): s.nt = nt; s.n = 0
    def nodo(s, tipo, **k):
        o = s.nt.nodes.new(tipo)
        for a, b in k.items(): setattr(o, a, b)
        return o
    def pon(s, sock, v):
        if hasattr(v, 'is_output'): s.nt.links.new(v, sock)
        elif v is not None:
            try: sock.default_value = v
            except Exception: sock.default_value = (*v, 1) if len(v) == 3 else v
    def f(s, op, a, b=None, c=None, sat=False):
        o = s.nodo('ShaderNodeMath', operation=op, use_clamp=sat)
        for i, v in enumerate((a, b, c)):
            if v is not None: s.pon(o.inputs[i], v)
        return o.outputs[0]
    def mas(s, a, b): return s.f('ADD', a, b)
    def por(s, a, b): return s.f('MULTIPLY', a, b)
    def menos(s, a, b): return s.f('SUBTRACT', a, b)
    def paso(s, x, a, b):
        o = s.nodo('ShaderNodeMapRange', interpolation_type='SMOOTHSTEP'); s.pon(o.inputs[0], x); o.inputs[1].default_value = a; o.inputs[2].default_value = b; return o.outputs[0]
    def mezcla(s, t, a, b, modo='MIX'):
        o = s.nodo('ShaderNodeMix', data_type='RGBA', blend_type=modo); o.clamp_factor = True; s.pon(o.inputs[0], t); s.pon(o.inputs[6], a); s.pon(o.inputs[7], b); return o.outputs[2]
    def lerp(s, t, a, b): return s.mas(a, s.por(t, s.menos(b, a)))
    def ruido(s, vec, esc, det=3, rug=.55, mapa=None, rot=None):
        if mapa or rot:
            m = s.nodo('ShaderNodeMapping'); s.pon(m.inputs[0], vec)
            if rot: m.inputs[2].default_value = [math.radians(a) for a in rot]
            if mapa: m.inputs[3].default_value = mapa
            vec = m.outputs[0]
        o = s.nodo('ShaderNodeTexNoise'); s.pon(o.inputs['Vector'], vec); o.inputs['Scale'].default_value = esc; o.inputs['Detail'].default_value = det; o.inputs['Roughness'].default_value = rug; return o.outputs[0]
    def ao(s, dist, dentro=False, n=8):
        o = s.nodo('ShaderNodeAmbientOcclusion', inside=dentro, samples=n); o.inputs['Distance'].default_value = dist; return o.outputs['AO']


def construir(clave, u, imagenes, impresos=()):
    """clave: 'material' o 'material|imagen' (con letrero encima). Devuelve el material y sus tres salidas para hornear."""
    nom, _, img = clave.partition('|'); p = {**P, **MAT[nom]}; m = bpy.data.materials.new(clave); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); N = Nodos(nt)
    g = N.nodo('ShaderNodeNewGeometry'); at = N.nodo('ShaderNodeAttribute', attribute_name='azar'); az = at.outputs['Fac']
    vm = N.nodo('ShaderNodeVectorMath', operation='SCALE'); N.pon(vm.inputs[0], g.outputs['Position']); vm.inputs['Scale'].default_value = 1/u; X = vm.outputs[0]
    se = N.nodo('ShaderNodeSeparateXYZ'); N.pon(se.inputs[0], g.outputs['Normal']); nz = se.outputs[2]; sz = N.nodo('ShaderNodeSeparateXYZ'); N.pon(sz.inputs[0], g.outputs['Position']); zz = sz.outputs[2]
    n1 = N.ruido(X, 5, 4); n2 = N.ruido(X, 28, 4, .65); n3 = N.ruido(X, 75, 3, .65)
    cav = N.menos(1, N.ao(.045*u)); cavf = N.menos(1, N.ao(.010*u)); amplia = N.ao(.30*u, n=12)
    # tono: cada pieza un poco distinta y manchas grandes
    tono = N.mas(1, N.mas(N.por(N.menos(az, .5), p['vario']), N.por(N.menos(n1, .5), p['vario']*3)))
    base = N.nodo('ShaderNodeRGB').outputs[0]; base.default_value = (*p['color'], 1)
    c = N.mezcla(1, base, N.nodo('ShaderNodeCombineColor').outputs[0], 'MULTIPLY'); cc = nt.nodes[-2] if nt.nodes[-1].type == 'MIX' else nt.nodes[-1]
    for k in range(3): N.pon(cc.inputs[k], tono)
    rug = N.mas(p['rug'], N.por(N.menos(n2, .5), .22)); met = p['metal']; alt = 0.0
    if p['veta']:       # vetas de madera a lo largo del eje largo de la pieza (coordenada guardada en el atributo «veta»)
        a2 = N.nodo('ShaderNodeAttribute', attribute_name='veta').outputs['Vector']; v1 = N.ruido(a2, 1, 5, .6, mapa=(2.2/u, 34/u, 34/u)); v2 = N.ruido(a2, 1, 4, .7, mapa=(9/u, 210/u, 210/u))
        t = N.paso(v1, .38, .62); c = N.mezcla(N.por(t, .55*min(1, p['veta'])), c, N.mezcla(1, c, (.52, .42, .34), 'MULTIPLY')); c = N.mezcla(N.por(N.paso(v2, .52, .70), .5), c, N.mezcla(1, c, (.45, .36, .28), 'MULTIPLY')); alt = N.mas(alt, N.por(v2, -.30*p['veta']))
        mk = N.nodo('ShaderNodeMapping'); N.pon(mk.inputs[0], a2); mk.inputs[3].default_value = (3.2/u, 9/u, 0); vo = N.nodo('ShaderNodeTexVoronoi', voronoi_dimensions='2D'); N.pon(vo.inputs['Vector'], mk.outputs[0]); vo.inputs['Scale'].default_value = 1; vo.inputs['Randomness'].default_value = 1; dk = vo.outputs['Distance']
        nd = N.por(N.menos(1, N.paso(dk, .05, .11)), .85); an = N.por(N.menos(1, N.paso(dk, .10, .30)), N.paso(N.f('SINE', N.por(dk, 95)), .1, .9)); c = N.mezcla(N.por(an, .45), c, N.mezcla(1, c, (.50, .38, .28), 'MULTIPLY')); c = N.mezcla(nd, c, N.mezcla(1, c, (.22, .14, .09), 'MULTIPLY')); alt = N.mas(alt, N.por(nd, -.5))
    if p['tejido']:     # fibra de carbono: cuadritos en diagonal
        ch = N.nodo('ShaderNodeTexChecker'); mp = N.nodo('ShaderNodeMapping'); N.pon(mp.inputs[0], X); mp.inputs[2].default_value = (.61, .52, .785); N.pon(ch.inputs[0], mp.outputs[0]); ch.inputs['Scale'].default_value = 130
        c = N.mezcla(N.por(ch.outputs[1], .75), c, (.045, .047, .052)); rug = N.mas(rug, N.por(ch.outputs[1], .10))
    if p['cepillo']:
        b = N.ruido(X, 1, 2, .6, mapa=(6, 700, 700)); rug = N.mas(rug, N.por(N.menos(b, .5), .35*p['cepillo'])); alt = N.mas(alt, N.por(b, .10*p['cepillo'])); c = N.mezcla(N.por(N.menos(b, .3), .3*p['cepillo']), c, N.mezcla(1, c, (.72, .72, .74), 'MULTIPLY'))
    if img:             # letrero impreso o pegado encima
        uvm = N.nodo('ShaderNodeUVMap', uv_map='calca'); im = N.nodo('ShaderNodeTexImage', image=imagenes[img], extension='CLIP'); N.pon(im.inputs[0], uvm.outputs[0])
        tapa = N.por(im.outputs['Alpha'], N.menos(1, N.por(N.paso(n3, .60, .70), N.paso(n2, .50, .62)))); c = N.mezcla(tapa, c, im.outputs['Color'])
        if p['metal']: met = N.lerp(tapa, p['metal'], 0.0)
        rug = N.lerp(tapa, rug, .5)
    for tipo, im_, X4, q in impresos:       # letreros impresos: se proyectan sobre la pieza, así siguen sus curvas y no se ve ningún recuadro
        em = bpy.data.objects.new('impreso', None); bpy.context.scene.collection.objects.link(em); em.matrix_world = X4; tc = N.nodo('ShaderNodeTexCoord', object=em); sp = N.nodo('ShaderNodeSeparateXYZ'); N.pon(sp.inputs[0], tc.outputs['Object']); x, y, z = sp.outputs
        if tipo == 'plano':
            w, h, fo = q; U = N.mas(N.f('DIVIDE', x, w), .5); V = N.mas(N.f('DIVIDE', y, h), .5); eje = X4.to_3x3().col[2].normalized(); dt = N.nodo('ShaderNodeVectorMath', operation='DOT_PRODUCT'); N.pon(dt.inputs[0], g.outputs['Normal']); dt.inputs[1].default_value = eje
            ok = N.por(N.f('LESS_THAN', N.f('ABSOLUTE', z), fo), N.f('GREATER_THAN', dt.outputs['Value'], .3))
        else:
            r_, a0, a1, z0, z1 = q; md = math.radians((a0+a1)/2); xr = N.mas(N.por(x, math.cos(md)), N.por(y, math.sin(md))); yr = N.menos(N.por(y, math.cos(md)), N.por(x, math.sin(md)))
            U = N.mas(N.f('DIVIDE', N.f('ARCTAN2', yr, xr), math.radians(a1-a0)), .5); V = N.f('DIVIDE', N.menos(z, z0), z1-z0); ok = N.f('LESS_THAN', N.f('ABSOLUTE', N.menos(N.f('SQRT', N.mas(N.por(x, x), N.por(y, y))), r_)), max(.003, r_*.03))
        co = N.nodo('ShaderNodeCombineXYZ'); N.pon(co.inputs[0], U); N.pon(co.inputs[1], V); im = N.nodo('ShaderNodeTexImage', image=imagenes[im_], extension='CLIP', interpolation='Cubic'); N.pon(im.inputs[0], co.outputs[0])
        tapa = N.por(N.por(im.outputs['Alpha'], ok), N.menos(1, N.por(N.paso(n3, .58, .68), N.paso(n2, .50, .60)))); c = N.mezcla(tapa, c, im.outputs['Color']); rug = N.lerp(tapa, rug, .46)
        if p['metal']: met = N.lerp(tapa, met, .15)
    # rayones: ruido muy estirado en tres direcciones, solo en zonas
    if p['rayas']:
        r = 0.0
        for i, rot in enumerate(((0, 0, 32), (0, 38, -50), (55, 0, 8))): r = N.f('MAXIMUM', r, N.por(N.paso(N.ruido(X, 1, 2, .5, mapa=(5, 330, 330), rot=rot), .665, .72), N.paso(N.ruido(X, 3.1+i, 3), .47, .62)))
        raya = N.por(r, p['rayas']); fina = 0.0
        for i, rot in enumerate(((0, 0, -21), (24, 0, 63), (0, 71, 12))): fina = N.f('MAXIMUM', fina, N.por(N.paso(N.ruido(X, 1, 1, .5, mapa=(11, 900, 900), rot=rot), .69, .74), N.paso(N.ruido(X, 4.3+i, 2), .40, .60)))
        fina = N.por(fina, p['rayas'])
    else: raya = fina = 0.0
    # huellas y manchas de grasa: solo cambian el brillo
    if nom not in ('hueco', 'espuma', 'papel', 'carton'):
        hu = N.f('PINGPONG', N.por(N.ruido(X, 9, 3, .6), 7), 1); hu = N.por(N.paso(hu, .55, .95), N.paso(N.ruido(X, 2.3, 2), .46, .64)); rug = N.mas(rug, N.por(hu, .16 if p['rug'] < .45 else .07)); rug = N.mas(rug, N.por(fina, .20))
        c = N.mezcla(N.por(fina, .30), c, N.mezcla(.30, c, (.85, .85, .85)))
    filo = 0.0
    if p['filo']:       # el filo convexo se gasta: oclusión «por dentro» del sólido, rota con ruido
        d = N.menos(1, N.ao(.0042*u, True)) if not img else 0.0; filo = N.por(N.paso(N.mas(d, N.mas(N.por(N.menos(n2, .5), 1.0), N.por(N.menos(n3, .5), .7))), .72, .92), p['filo'] if p['filo'] < .5 else 1)
        filo = N.f('MAXIMUM', filo, N.por(N.paso(N.mas(N.por(n2, .6), N.por(n3, .5)), .86-.05*p['filo'], .89-.05*p['filo']), p['filo']))   # saltados sueltos
        filo = N.f('MAXIMUM', filo, N.por(raya, .75))
        orilla = N.por(N.paso(filo, .02, .30), N.menos(1, N.paso(filo, .35, .75))); c = N.mezcla(N.por(orilla, .55), c, N.mezcla(1, c, (.30, .28, .27), 'MULTIPLY')); bajo = N.mezcla(N.por(N.menos(n3, .3), .8), p['bajo'], [v*.62 for v in p['bajo']])
        c = N.mezcla(filo, c, bajo); rug = N.lerp(filo, rug, p['bajo_rug']); met = N.lerp(filo, met, p['bajo_metal']); alt = N.mas(alt, N.por(filo, -.35))
    else:
        c = N.mezcla(N.por(raya, .45), c, N.mezcla(.35, c, (.8, .8, .8))); rug = N.mas(rug, N.por(raya, .22)); alt = N.mas(alt, N.por(raya, -.25))
    if p['picado']: alt = N.mas(alt, N.por(N.paso(n3, .55, .75), -.5*p['picado'])); rug = N.mas(rug, N.por(N.paso(n3, .55, .75), .2*p['picado']))
    if p['oxido']:
        ox = N.paso(N.mas(N.mas(N.por(n1, .6), N.por(n2, .55)), N.mas(N.por(cav, .22), N.por(N.menos(1, N.paso(zz, 0, .30*u)), p['abajo']))), .98-.55*p['oxido'], 1.10-.55*p['oxido']); oc = N.mezcla(N.paso(n3, .35, .7), (.13, .040, .012), (.30, .115, .035)); c = N.mezcla(ox, c, oc); met = N.lerp(ox, met, .05); rug = N.lerp(ox, rug, .88); alt = N.mas(alt, N.por(N.por(ox, n3), .7))
    if p['gota']:       # escurridos verticales
        go = N.por(N.paso(N.ruido(X, 1, 3, .5, mapa=(60, 60, 1.3)), .56, .74), N.paso(n1, .42, .62)); go = N.por(N.por(go, p['gota']), N.menos(1, N.f('ABSOLUTE', nz))); c = N.mezcla(N.por(go, .7), c, N.mezcla(1, c, (.30, .23, .16), 'MULTIPLY')); rug = N.mas(rug, N.por(go, .15))
    if p['sangre']:     # sangre seca, solo salpicada
        sa = N.por(N.paso(N.mas(N.por(N.ruido(X, 7, 3), .7), N.por(n2, .4)), .62-.05*p['sangre'], .66-.05*p['sangre']), .92); c = N.mezcla(sa, c, (.055, .004, .003)); met = N.lerp(sa, met, 0.0); rug = N.lerp(sa, rug, .42)
    if p['mugre']:
        mu = N.f('MULTIPLY', N.paso(N.mas(cav, N.por(N.menos(n2, .5), .55)), .22, .85), p['mugre'], sat=True); mu = N.f('MAXIMUM', mu, N.por(N.paso(n1, .60, .80), p['mugre']*.30)); c = N.mezcla(mu, c, p['mugre_color']); rug = N.lerp(mu, rug, .85 if nom not in ('carne', 'biomasa', 'vena') else .35); met = N.lerp(mu, met, 0.0)
        c = N.mezcla(N.por(N.paso(cavf, .30, .85), .55*min(1, p['mugre']+.25)), c, p['mugre_color']); rug = N.mas(rug, N.por(N.paso(cavf, .30, .85), .15))
    if p['polvo']:
        po = N.por(N.por(N.paso(nz, .55, .98), N.paso(N.mas(N.por(n2, .5), N.por(n1, .5)), .30, .72)), p['polvo']); c = N.mezcla(po, c, p['polvo_color']); rug = N.lerp(po, rug, .92); met = N.lerp(po, met, 0.0)
    if p['grano']: alt = N.mas(alt, N.por(N.ruido(X, p['grano_esc'], 2, .5), .22*p['grano'])); 
    if nom in ('carne', 'biomasa', 'vena'): alt = N.mas(alt, N.por(n2, 1.6)); alt = N.mas(alt, N.por(n1, 1.5)); vo = N.nodo('ShaderNodeTexVoronoi', feature='DISTANCE_TO_EDGE'); vn = N.nodo('ShaderNodeVectorMath', operation='ADD'); N.pon(vn.inputs[0], X); nn = N.nodo('ShaderNodeTexNoise'); N.pon(nn.inputs['Vector'], X); nn.inputs['Scale'].default_value = 11; sc_ = N.nodo('ShaderNodeVectorMath', operation='SCALE'); N.pon(sc_.inputs[0], nn.outputs[1]); sc_.inputs['Scale'].default_value = .11; N.pon(vn.inputs[1], sc_.outputs[0]); N.pon(vo.inputs['Vector'], vn.outputs[0]); vo.inputs['Scale'].default_value = 13; vs = N.menos(1, N.paso(vo.outputs[0], .015, .085)); alt = N.mas(alt, N.por(vs, .9)); c = N.mezcla(N.por(vs, .75), c, (.012, .0015, .006)); po2 = N.paso(N.ruido(X, 95, 2, .5), .60, .72); alt = N.mas(alt, N.por(po2, -.8)); rug = N.lerp(N.por(po2, .5), rug, .6); c = N.mezcla(N.por(N.paso(n2, .52, .72), .6), c, N.mezcla(1, c, (3.0, 1.6, 1.6), 'MULTIPLY'))
    # un poco de sombra propia en el color ayuda al celular y a Roblox (que no usan oclusión)
    som = N.lerp(amplia, .62, 1.0); cs = N.nodo('ShaderNodeCombineColor'); [N.pon(cs.inputs[k], som) for k in range(3)]; c = N.mezcla(1, c, cs.outputs[0], 'MULTIPLY')
    sal = N.nodo('ShaderNodeOutputMaterial'); fin = {}
    e = N.nodo('ShaderNodeEmission'); N.pon(e.inputs[0], c); fin['color'] = e.outputs[0]
    o = N.nodo('ShaderNodeCombineColor'); N.pon(o.inputs[0], amplia); N.pon(o.inputs[1], N.f('MINIMUM', N.f('MAXIMUM', rug, .04), 1.0)); N.pon(o.inputs[2], N.f('MULTIPLY', met, 1.0, sat=True)); e2 = N.nodo('ShaderNodeEmission'); N.pon(e2.inputs[0], o.outputs[0]); fin['orm'] = e2.outputs[0]
    bv = N.nodo('ShaderNodeBevel', samples=6); bv.inputs[0].default_value = .0022*u
    bu = N.nodo('ShaderNodeBump'); bu.inputs['Strength'].default_value = 1; bu.inputs['Distance'].default_value = .0011*u; N.pon(bu.inputs['Height'], alt); N.pon(bu.inputs['Normal'], bv.outputs[0]); bs = N.nodo('ShaderNodeBsdfDiffuse'); N.pon(bs.inputs['Normal'], bu.outputs[0]); fin['normal'] = bs.outputs[0]
    return m, sal, fin


def suelto(nombre, imagenes=None):
    """vidrio, líquido o luz: va directo al modelo, sin hornear. 'pantalla|imagen' = letrero encendido"""
    if nombre in bpy.data.materials: return bpy.data.materials[nombre]
    m = bpy.data.materials.new(nombre); m.use_nodes = True; nt = m.node_tree; b = nt.nodes['Principled BSDF']; cl, _, img = nombre.partition('|')
    if cl == 'calcomania':
        im = nt.nodes.new('ShaderNodeTexImage'); im.image = imagenes[img]; nt.links.new(im.outputs[0], b.inputs['Base Color']); nt.links.new(im.outputs[1], b.inputs['Alpha']); b.inputs['Roughness'].default_value = .55; m.surface_render_method = 'BLENDED'
        uv = nt.nodes.new('ShaderNodeUVMap'); uv.uv_map = 'uv'; nt.links.new(uv.outputs[0], im.inputs[0]); return m
    if cl in ('pantalla', 'resplandor'):
        im = nt.nodes.new('ShaderNodeTexImage'); im.image = imagenes[img]; b.inputs['Base Color'].default_value = (0, 0, 0, 1); b.inputs['Roughness'].default_value = .25; b.inputs['Emission Strength'].default_value = 1; nt.links.new(im.outputs[0], b.inputs['Emission Color'])
        if cl == 'resplandor': nt.links.new(im.outputs[0], b.inputs['Base Color']); nt.links.new(im.outputs[1], b.inputs['Alpha']); b.inputs['Roughness'].default_value = 1; m.surface_render_method = 'BLENDED'
        uv = nt.nodes.new('ShaderNodeUVMap'); uv.uv_map = 'uv'; nt.links.new(uv.outputs[0], im.inputs[0]); return m
    c, a, r, e = SUELTOS[nombre]; b.inputs['Base Color'].default_value = (*c, 1); b.inputs['Roughness'].default_value = r; b.inputs['Metallic'].default_value = 0; m.diffuse_color = (*c, a)
    if a < 1: b.inputs['Alpha'].default_value = a; m.surface_render_method = 'BLENDED'; m.use_backface_culling = True
    else: m.use_backface_culling = True
    if e: b.inputs['Emission Color'].default_value = (*e, 1); b.inputs['Emission Strength'].default_value = 1
    return m
