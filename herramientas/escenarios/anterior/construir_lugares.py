"""Construye los lugares del libro (lugares.py, edificio.py, exterior.py) y el campus completo.
uso: python construir_lugares.py [web|roblox|todo] [ids...]
  web    -> /home/claude/out/lugares/web/<id>.glb y fichas_lugares.json (lo que va al Taller 3D de la página)
  roblox -> /home/claude/out/lugares/roblox/*.fbx: cada lugar suelto, el edificio por pisos y las piezas del campus
            ya colocadas en su lugar (campus.json lleva el centro y tamaño de cada una para Armar_Campus.lua)."""
import sys, os, json, math
sys.path.insert(0, os.path.dirname(__file__))
import bpy
from mathutils import Vector
import base, kit, lugares, edificio, exterior
import escenarios as ES

OUT = os.environ.get("SALIDA", "/home/claude/out/lugares")
for d in ("web", "roblox", "roblox/lugares", "roblox/edificio", "roblox/campus"): os.makedirs(f"{OUT}/{d}", exist_ok=True)


# ------------------------------------------------------------------ piezas animadas para la página
def puerta_503(E):
    W, F = 14.0, 10.0
    def hoja(P):
        P.caja("puerta", "madera", (1.0, 0.045, 2.1), (0.5, 0, 1.05))
        P.caja("puerta", "vidrio", (0.1, 0.05, 0.55), (0.3, 0, 1.55))
        P.caja("puerta", "cromo", (0.12, 0.07, 0.03), (0.88, 0, 1.0))
    raiz = E.suelto("puerta_salon", lambda P: hoja_en(P, hoja), origen=(-W/2 + 1.4 - 0.5, -F/2, 0))
    r = math.radians
    base.animar_objeto(raiz, "abrir", [(0, (0, 0, 0)), (0.8, (0, 0, 0)), (1.8, (0, 0, r(80))), (4.0, (0, 0, r(80))), (5.2, (0, 0, 0))])


def hoja_en(P, hoja):
    """Arma la hoja en coordenadas del mundo (el origen del objeto suelto está en la bisagra)."""
    with P.en(-14.0/2 + 1.4 - 0.5, -10.0/2, 0, 0):
        hoja(P)


def cortina_talleres(E):
    F, H, Z = 14.0, 5.0, -3.0
    o = (0, -F/2 - 0.14, Z + H - 1.0)
    raiz = E.suelto("cortina_metalica", lambda P: exterior.cortina(P, *o), origen=o)
    arriba = (o[0], o[1], o[2] + 1.75)      # las claves de location son absolutas: van sobre el origen
    base.animar_objeto(raiz, "cortina", [(0, o), (1.0, o), (3.5, arriba), (5.5, arriba), (7.5, o)], ruta="location")


# ------------------------------------------------------------------ lugares de la página
def quinto(E):
    edificio.piso(E, 5, "alto")
    with E.en(0, edificio.Y_PAS1 + 0.05, 0, 0):
        edificio.escalera(E, pisos=0)


def l_salon_503(E):
    lugares.salon(E, "503", "503", hoja_aparte=True)
    puerta_503(E)


def l_talleres(E):
    exterior.talleres(E, cortina_aparte=True)
    cortina_talleres(E)


LUGARES = [
    dict(id="salon_503", fn=l_salon_503, nombre="Salón 503", aparece="1.1", alto=1.1, ocultar=["techo", "lamparas"], inicial="abrir",
         nombres={"abrir": "Abrir la puerta"},
         texto="Catorce por diez, paneles grises, 34 butacas de paleta que bailan, el minisplit que nadie sabía prender, la guillotina en la mesa de la esquina y las flechas de Ortega en el pizarrón."),
    dict(id="salon_407", fn=lambda E: lugares.salon(E, "407", "407"), nombre="Salón 407", aparece="1.2", alto=1.1, ocultar=["techo", "lamparas"],
         texto="«Igual que el 503, nada más que al revés.» La puerta atrancada con el archivero de cuatro cajones lleno de exámenes viejos y, al fondo, el estante con los libros de Cálculo."),
    dict(id="pasillo", fn=lugares.pasillo_quinto, nombre="Pasillo del quinto piso", aparece="1.1", alto=1.0, ocultar=["techo", "lamparas"],
         texto="Sesenta y cuatro metros de casilleros grises, del 501 al 508. La máquina de café, la ventana del extremo sur y el 504 atrancado con un casillero atravesado, dos butacas y un bote de basura."),
    dict(id="cuarto_zet", fn=lugares.cuarto_limpieza, nombre="El cuarto de limpieza de Zet", aparece="1.9", alto=1.0, ocultar=["techo", "lamparas"],
         texto="Donde se escondió Zet: repisas con cloro y trapeadores, el carrito amarillo, una silla y la rejilla de ventilación desde la que «se ve todo el taller». Desde aquí oía a los infectados en los ductos."),
    dict(id="bano_tercero", fn=lugares.bano, nombre="El baño del tercero", aparece="1.3", alto=1.0, ocultar=["techo", "lamparas"],
         texto="Azulejo blanco, lavabos, el espejo largo y los cubículos. Aquí arañaron a Saúl."),
    dict(id="pasillo_labs", fn=lugares.pasillo_laboratorios, nombre="Pasillo de los laboratorios", aparece="1.2", alto=1.0, ocultar=["techo", "lamparas"],
         texto="Segundo piso. Huele a alcohol, la mitad de las lámparas apagadas y las de emergencia pintando todo de verde. Puertas sin ventanilla, con lector de tarjeta y la lucecita en rojo."),
    dict(id="vestibulo", fn=lugares.vestibulo, nombre="El vestíbulo", aparece="1.1", alto=1.0, ocultar=["techo", "lamparas"],
         texto="Planta baja. La caseta uno con la taza de café de don Ramiro, la ventanilla de servicios escolares, la coordinación con el teléfono descolgado, el corcho con la feria de proyectos, el elevador «fuera de servicio» y la puerta de vidrio rota."),
    dict(id="quinto_piso", fn=quinto, nombre="El quinto piso completo", aparece="1.1", alto=0.5, ocultar=["techo", "lamparas"],
         texto="El piso de Josh entero: los ocho salones (503 y 504 incluidos), el pasillo de casilleros, el cuarto de limpieza de Zet, la escalera principal y la de emergencia."),
    dict(id="edificio", fn=lambda E: edificio.edificio_completo(E, "bajo"), nombre="Edificio académico", aparece="1.1", alto=0.45, ocultar=[],
         texto="Cinco plantas de cuatro metros, ocho salones por piso, pasillo de casilleros, escalera principal de 21 escalones por piso, escalera de emergencia de ladrillo, el elevador descompuesto y la azotea con los tinacos."),
    dict(id="fuente_asta", fn=exterior.explanada, nombre="La explanada", aparece="1.1", alto=0.35, ocultar=[],
         texto="Frente al edificio: la fuente seca, el asta sin bandera a sesenta metros, el kiosco de dulces con su techo de lámina, las jardineras, las bancas y el carro rojo subido al pasto con las puertas abiertas."),
    dict(id="talleres", fn=l_talleres, nombre="Los talleres", aparece="1.7", alto=0.5, ocultar=["techo"], inicial="cortina",
         nombres={"cortina": "Cortina metálica"},
         texto="Tres metros más abajo que todo lo demás. La rampa, la cortina metálica medio abierta, el respiradero del techo, tornos, fresadora y la fosa; afuera el contenedor verde donde se escondía el Alfa y el poste con la cámara doblada."),
    dict(id="gimnasio", fn=exterior.gimnasio, nombre="El gimnasio", aparece="1.2", alto=0.5, ocultar=["techo"],
         texto="La cancha de duela bajo los arcos de acero, las gradas de concreto y la puerta lateral entreabierta por donde entraron los de intercambio."),
    dict(id="estacionamiento", fn=exterior.estacionamiento, nombre="El estacionamiento", aparece="1.5", alto=0.4, ocultar=[],
         texto="Zona baja. Coches abandonados con las puertas abiertas, la caseta con la pluma, la reja de la avenida doblada y el camión azul de transporte de 42 asientos."),
]
POR_ID = {l["id"]: l for l in LUGARES}

# ------------------------------------------------------------------ campus (Súper Mapa, zona alta/media/baja)
# (id, función, x, y, z, giro). La fachada sur del edificio en y = 0; norte = +Y; zona baja al oriente (z = −3).
ZB = -3.0


class Prestado:
    """Para meter un escenario viejo (escenarios.py) dentro de otro Escenario ya colocado."""
    def __init__(self, E): self._E = E
    def __getattr__(self, k): return getattr(self._E, k)
    def terminar(self): return []


def viejo(fn):
    def armar(E):
        prev = ES.Escenario
        ES.Escenario = lambda nombre: Prestado(E)
        try: fn()
        finally: ES.Escenario = prev
    return armar


def suelo(E):
    """El terreno: pasto y andadores en la zona alta/media; la zona baja (oriente, x > 57) tres metros abajo, con su
    muro de contención y barandal; avenida al sur."""
    E.caja("terreno", "pasto", (152.0, 190.0, 0.1), (-19.0, -32.0, -0.17))
    E.caja("terreno", "concreto_oscuro", (73.0, 150.0, 0.1), (93.5, -40.0, ZB - 0.17))
    E.caja("terreno", "concreto", (0.6, 150.0, 3.2), (57.0, -40.0, ZB/2 - 0.1))
    for k in range(60):
        E.cilindro("barandal", "fierro", 0.03, 1.0, (57.0, -114.0 + k*2.5, 0.5), lados=6)
    E.entre("barandal", "fierro", (57.0, -115.0, 1.0), (57.0, 35.0, 1.0), 0.05)
    E.caja("terreno", "asfalto", (240.0, 16.0, 0.1), (10.0, -135.0, -0.15))            # la avenida
    E.caja("terreno", "pintura_amarilla", (240.0, 0.2, 0.01), (10.0, -135.0, -0.09))
    for (x0, y0, x1, y1) in ((-60.0, -15.0, -38.0, -15.0), (-60.0, 15.0, -40.0, 15.0), (39.0, 10.0, 57.0, 10.0), (0.0, 23.6, 0.0, 42.0)):
        E.entre("andadores", "concreto", (x0, y0, -0.1), (x1, y1, -0.1), 4.0, alto=0.1)


CAMPUS = [
    ("suelo", suelo, 0, 0, 0, 0),
    ("edificio", None, 0, 0, 0, 0),                     # por pisos (edificio_p1..p5, nucleos, fachada)
    ("explanada", exterior.explanada, 0, 0, 0, 0),
    ("talleres", exterior.talleres, 82.0, -40.0, 0, -90),
    ("estacionamiento", exterior.estacionamiento, 92.0, -88.0, ZB, 0),
    ("gimnasio", exterior.gimnasio, -72.0, -32.0, 0, 0),
    ("cafeteria", viejo(ES.cafeteria), -58.0, 14.0, 0, 90),
    ("biblioteca", viejo(ES.biblioteca), -6.0, 52.0, 0, 180),
]


def campus_web(E):
    for nombre, fn, x, y, z, g in CAMPUS:
        with E.en(x, y, z, g):
            if nombre == "edificio": edificio.edificio_completo(E, "bajo")
            else: fn(E)


LUGARES.append(dict(id="campus", fn=campus_web, nombre="El campus completo", aparece="1.1", alto=0.3, ocultar=[],
                    texto="Todo junto, como en el mapa del juego: el edificio académico, la explanada, el gimnasio, la cafetería, la biblioteca y, tres metros abajo, los talleres y el estacionamiento."))
POR_ID["campus"] = LUGARES[-1]


# ------------------------------------------------------------------ exportar
def construir(fn, nombre):
    base.limpiar()
    E = base.Escenario(nombre)
    fn(E)
    return E.terminar()


def caja_mundo(obs):
    lo = Vector((1e9,) * 3); hi = Vector((-1e9,) * 3)
    for o in obs:
        if o.type != "MESH": continue
        for v in o.data.vertices:
            w = o.matrix_world @ v.co
            lo = Vector(map(min, lo, w)); hi = Vector(map(max, hi, w))
    return lo, hi


def web(ids):
    ruta = f"{OUT}/fichas_lugares.json"
    fichas = json.load(open(ruta)) if os.path.exists(ruta) else {}
    for l in LUGARES:
        if ids and l["id"] not in ids: continue
        obs = construir(l["fn"], l["id"])
        base.exportar_glb(f"{OUT}/web/{l['id']}.glb", obs)
        f = {k: v for k, v in l.items() if k != "fn"}
        f["caras"] = base.contar_caras(obs)
        fichas[l["id"]] = f
        json.dump(fichas, open(ruta, "w"), indent=1, ensure_ascii=False)
        print("OK web", l["id"], f["caras"], flush=True)


def fbx(ruta, obs):
    for o in obs:
        if o.animation_data: o.animation_data_clear()
    base.exportar_fbx(ruta, obs)


def roblox(ids):
    # 1) lugares sueltos (los mismos de la página, sin el campus)
    for l in LUGARES:
        if l["id"] in ("campus", "edificio", "quinto_piso") or (ids and l["id"] not in ids): continue
        fbx(f"{OUT}/roblox/lugares/{l['id']}.fbx", construir(l["fn"], l["id"]))
        print("OK roblox lugar", l["id"], flush=True)
    # 2) piezas del campus, ya colocadas; el edificio por pisos con todo el detalle
    info = {}
    piezas = []
    for nombre, fn, x, y, z, g in CAMPUS:
        if nombre == "edificio":
            for n in range(1, 6):
                def un_piso(E, n=n):
                    with E.en(0, 0, (n - 1)*edificio.PISO, 0): edificio.piso(E, n, "alto")
                piezas.append((f"edificio_piso{n}", un_piso, 0, 0, 0, 0))
            piezas.append(("edificio_escaleras", lambda E: edificio.nucleos(E, 5), 0, 0, 0, 0))
            piezas.append(("edificio_fachada", lambda E: edificio.fachada_y_azotea(E, 5), 0, 0, 0, 0))
        else:
            piezas.append((nombre, fn, x, y, z, g))
    for nombre, fn, x, y, z, g in piezas:
        if ids and nombre not in ids and not any(nombre.startswith(i) for i in ids): continue
        def armar(E, fn=fn, x=x, y=y, z=z, g=g):
            with E.en(x, y, z, g): fn(E)
        obs = construir(armar, nombre)
        lo, hi = caja_mundo(obs)
        c, t = (lo + hi) / 2, hi - lo
        # ejes de Roblox: X = x, Y = arriba (z), Z = −y
        info[nombre] = {"centro": [round(c.x, 3), round(c.z, 3), round(-c.y, 3)], "tam": [round(t.x, 3), round(t.z, 3), round(t.y, 3)]}
        fbx(f"{OUT}/roblox/campus/{nombre}.fbx", obs)
        print("OK roblox campus", nombre, base.contar_caras(obs), flush=True)
        json.dump(info, open(f"{OUT}/roblox/campus.json", "w"), indent=1)
    return info


if __name__ == "__main__":
    modo = sys.argv[1] if len(sys.argv) > 1 else "todo"
    ids = sys.argv[2:]
    if modo in ("web", "todo"): web(ids)
    if modo in ("roblox", "todo"): roblox(ids)
