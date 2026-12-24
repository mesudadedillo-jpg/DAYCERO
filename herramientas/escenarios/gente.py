"""pone «gente» en los escenarios de datos/modelos3d.js. Aquí en metros de Blender (x, y, z) y hacia dónde voltea: 0 = -Y, 90 = +X, 180 = +Y"""
import json, os
G = dict(
 vestibulo=[("guardia","reposo",.2,-2.0,0,15),("comun","agazapado",-5.6,-3.2,0,70),("comun","agazapado",-4.7,-4.1,0,150),("corredor","desorientado",-2.3,-4.3,0,-30)],
 escaleras=[("guardia","escalones",1.6,-.34,.728,180),("comun","reposo",-1.4,-1.9,0,60)],
 pasillo_labs=[("bata","reposo",2.0,-.90,0,0),("comun","golpear_puerta",-6.0,.88,0,180),("gancho","colgado",4.2,0,1.12,-90,0),("comun","agazapado",-10.9,.25,0,80),("eco","reposo",8.2,0,0,-80)],
 laboratorio=[("bata","reposo",-5.6,-4.42,0,0),("comun","agazapado",.3,3.6,0,20),("comun","reposo",3.6,3.0,0,-40)],
 bano_tercero=[("comun","reposo",-.8,.1,0,150),("corredor","desorientado",-1.5,-1.1,0,40)],
 salon_407=[("comun","agazapado",-4.4,-1.5,0,60),("corredor","desorientado",.6,.1,0,30),("comun","reposo",-3.9,.6,0,-20)],
 pasillo=[("comun","golpear_puerta",-10.0,1.18,0,180),("comun","golpear_puerta",6.0,-1.18,0,0),("corredor","desorientado",-3.5,-.3,0,90),("guardia","reposo",12.0,-.3,0,-90)],
 salon_503=[("ortega_2","reposo",-5.4,.8,0,75),("comun","golpear_puerta",-5.6,4.42,0,180),("camila_2","reposo",.1,.3,0,-70)],
 cafeteria=[("comun","agazapado",.1,1.1,0,-40),("comun","agazapado",1.0,.4,0,120),("corredor","desorientado",-2.9,2.1,0,20),("caminante","reposo",.1,-3.6,0,10)],
 biblioteca=[("comun","reposo",.6,-1.9,0,-50),("eco","reposo",.2,2.1,0,20),("corredor","desorientado",-.6,-4.0,0,80)],
 gimnasio=[("corredor","reposo",-10.0,-3.0,.07,40),("corredor","desorientado",-5.0,-1.0,.07,-60),("comun","agazapado",-1.5,-4.0,.07,20),("comun","agazapado",-.4,-4.9,.07,160),("comun","reposo",3.0,.0,.07,-30),("alfa","reposo",-2.0,2.5,.07,0)],
 talleres=[("crisol","reposo",-1.6,-4.2,-2.94,0),("eco","reposo",-3.6,-13.5,-3.0,170),("comun","golpear_puerta",1.3,-7.98,-3.0,180),("comun","golpear_puerta",-1.4,-7.98,-3.0,180),("caminante","reposo",3.0,-12.5,-3.0,150)],
 fuente_asta=[("alfa","reposo",0,-29,.02,180),("comun","reposo",-2.6,-33.5,.02,165),("comun","reposo",2.9,-34.2,.02,195),("comun","agazapado",-1.0,-36.0,.02,180),("corredor","reposo",1.1,-32.4,.02,185),("corredor","reposo",-3.9,-37.0,.02,170),("corredor","trepar",-7.6,-72.12,0,180,0),("guardia","reposo",4.2,-38.0,.02,190)],
 quinto_piso=[("corredor","desorientado",7.6,11.7,0,-80),("guardia","reposo",15.5,12.2,0,-90),("comun","agazapado",-2.4,12.6,0,60),("comun","reposo",9.8,4.6,0,-40),("comun","agazapado",23.0,11.6,0,-90)],
 entrada_estadio=[("comun","reposo",-2.6,-12.2,.01,20),("corredor","desorientado",.7,-15.0,.01,-20),("comun","agazapado",8.6,-10.4,.02,-50),("comun","agazapado",-11.4,-13.2,.02,40),("caminante","reposo",-3.4,-1.6,.02,10)],
 estacionamiento=[("comun","reposo",.6,4.2,0,30),("comun","agazapado",-2.8,-16.9,0,120),("corredor","desorientado",-20.0,-9.5,0,60),("corredor","desorientado",3.2,16.4,0,0),("eco","reposo",-14.6,-9.4,0,80)],
)
f = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'datos', 'modelos3d.js'); s = open(f).read(); i, j = s.index('['), s.rindex(']'); L = json.loads(s[i:j + 1])
for m in L:
    m.pop("gente", None)
    if m["id"] in G: m["gente"] = [[q[0], q[1], round(q[2], 2), round(q[4], 3), round(-q[3], 2), q[5]] + ([0] if len(q) > 6 else []) for q in G[m["id"]]]
open(f, 'w').write(s[:i] + json.dumps(L, ensure_ascii=False, indent=0) + s[j + 1:]); print(sum("gente" in m for m in L), "escenarios con gente")
