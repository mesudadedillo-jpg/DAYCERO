"""Los mismos personajes para Roblox, clasificación Moderado (13+):  MODERADO=1 python hacer.py comun gancho …

Se parecen a los de la página, pero sin lo que Roblox puede bajar al subir un modelo (sangre realista, heridas abiertas, mucha violencia). No se modela a
nadie de nuevo: cambian las reglas con las que se pintan y se mueven, y los personajes salen de sus mismas clases.
  sangre                        biomasa: una mancha violeta casi negra, y menos. En las personas y sus vendas, nada
  mordidas, llagas y carne      donde lo contagiaron le crece un panal oscuro que alumbra apenas (la marca de la Colmena)
  venas negras                  violetas
  quijada colgando y baba       la boca apenas abierta y sin baba
  Guardia Fracturado            sin la pierna doblada; sigue cojeando y con el brazo colgando
  convulsiones al infectarse    se abraza, se hace bolita y brota. Dura la mitad: así no se frena el juego"""
import os
import numpy as np

ACTIVA = os.environ.get("MODERADO") == "1"
VIOLETA, CLARO, FRESCA, SECA = (.17, .065, .29), (.58, .33, .88), (.100, .046, .150), (.066, .038, .092)
PIEL = dict(comun=(.585, .585, .600), corredor=(.600, .580, .600), bata=(.615, .605, .630), guardia=(.560, .560, .590), eco=(.500, .540, .500), caminante=(.505, .520, .510), gancho=(.430, .440, .465), crisol=(.510, .500, .520), alfa=(.345, .335, .365), saul_2=(.580, .575, .600), camila_2=(.595, .565, .600), ortega_2=(.575, .565, .590))

def panal(x, y, t):
    """celdas de panal de t metros: 0 en la orilla de cada una, 1 en su centro, y un número propio de cada celda"""
    q = np.stack([x, y], 1)/t; r = np.array([1., 3**.5]); h = r*.5; a = np.mod(q, r) - h; b = np.mod(q - h, r) - h; m = (a*a).sum(1, keepdims=True) < (b*b).sum(1, keepdims=True); g = np.where(m, a, b); c = np.round((q - g)*2).astype(int)
    d = np.maximum(np.abs(g[:, 0])*.5 + np.abs(g[:, 1])*(3**.5/2), np.abs(g[:, 0])); return 1 - 2*d, np.modf(np.abs(np.sin(c[:, 0]*12.9898 + c[:, 1]*78.233)*43758.5453))[0]

def aplica():
    import pintores as PT, infectados as I, mutaciones as MU, elenco as E, momentos as MO, rostros as RO
    from pintura import lin, paso, mez, fbm
    n_ = PT._n; ensucia0, piel0, boca0 = PT.ensucia, PT.piel, PT.boca; quien = {}
    # ------------------------------------------------------------------ pintura
    PT.SANGRE, PT.SECA = lin(FRESCA), lin(SECA)                                # todo lo que era sangre
    def ensucia(d, p, X, V, N):
        S = [(c, r*.80, f*.85) for c, r, f in p.get("sangre", ())] if quien.get("infectado") or p.get("sangre_local") else (); return ensucia0(d, {**p, "sangre": S}, X, V, N)
    PT.ensucia = ensucia
    def piel(L, p, m, g):
        inf = p.get("infeccion", 0.); quien["infectado"] = inf > 0; q = {**p, "mordidas": (), "llagas": 0., "vena": (.150, .070, .235)}
        if inf <= 0: q["pinta"] = {**p.get("pinta", {}), "sangre_boca": 0.}
        d = piel0(L, q, m, g)
        if inf <= 0: return d
        V = g(p["V"]); N = n_(g(p["N"])); C, r, h = d["c"], d["r"], d["h"]; brillo = np.zeros(len(V), np.float32)
        for i, w in enumerate(p.get("mordidas", ())):
            o, n, u, R = np.asarray(w["p"], np.float32), np.asarray(w["n"], np.float32), np.asarray(w["u"], np.float32), .058; t = np.cross(u, n); t /= np.linalg.norm(t); w_ = V - o; x, y, z = w_ @ t, w_ @ u, np.abs(w_ @ n); ro = np.hypot(x, y)/R + .35*(fbm(V, .022, 2, 60 + i) - .5); ce = (z < .050)*(N @ n > -.15); c, su = panal(x, y, .0125); en = (su*.50 + .52 > ro)*(ro < 1.02)*ce; a = en*paso(c, .08, .26); bo = en*(1 - paso(c, .05, .20)); luz = paso(c, .10, .95)*(.35 + .65*su)
            so = (1 - paso(ro, .7, 1.7))*ce; C = mez(C, C*lin((.72, .60, .84)), so*.8); C = mez(C, lin(SECA)*.8, bo*.92); C = mez(C, mez(np.broadcast_to(lin(VIOLETA), C.shape), lin(CLARO), luz*.55), a*.95); h = h + .30*a*c - .35*bo; r = r*(1 - a) + .28*a; brillo = np.maximum(brillo, a*luz)
        d.update(c=C.astype(np.float32), r=np.clip(r, .2, 1), h=h, e=(lin(CLARO)[None]*(brillo*.35)[:, None]).astype(np.float32)); return d
    def carne(L, p, m, g):
        """la lengua (segmentos), las venas de los sacos y la piel de donde salen: violeta, no roja"""
        X, V, N = PT._obj(L, p, m, g); c = lin((.27, .10, .37) if p.get("segmentos") else p.get("color", (.33, .20, .45)) if p["n"] == "vena" else (.36, .30, .42)); n = fbm(X, .010, 4, 3); C = np.broadcast_to(c, (len(m), 3))*(.72 + .56*n)[:, None]; h = .22*(n - .5); r = p.get("r", .30) + .12*(n - .5)
        if p.get("segmentos"): s = g(p["loc"])[:, 2]; u = (s/p["segmentos"]) % 1; k = PT.raya(np.minimum(u, 1 - u)*p["segmentos"], .0030); C = mez(C, C*.40, k*.85); C = mez(C, C*1.45 + .02, np.exp(-((u - .5)/.17)**2)*.40); h = h - .8*k
        if p.get("estirada"): u, t, _ = g(p["loc"]).T; es = fbm(np.stack([u, t*.03, 0*u], 1), (.0040, .06, 1), 2, 8); C = mez(C, C*.60, paso(es, .52, .70)*(1 - t)*.7); C = mez(C, lin(VIOLETA), paso(t, .55, 1.)*.8); h = h + .55*(es - .5)*(1 - .5*t)
        return dict(c=C.astype(np.float32), r=np.clip(r, .08, 1), h=h)
    def hueso(L, p, m, g): X, V, N = PT._obj(L, p, m, g); n = fbm(X, .012, 4, 3); C = np.broadcast_to(lin(p.get("color", (.88, .84, .74))), (len(m), 3))*(.82 + .34*n)[:, None]; C = mez(C, lin((.44, .36, .30)), .5*paso(n, .58, .74)); return dict(c=C.astype(np.float32), r=np.full(len(m), .42), h=.06*(n - .5))
    PT.piel = piel; PT.PINTORES.update(piel=piel, carne=carne, hueso=hueso, boca=lambda L, p, m, g: boca0(L, {**p, "podrido": 0.}, m, g))

    # ------------------------------------------------------------------ movimiento
    class Envolverse(MO.Momento):
        """se marea, se abraza, dobla las rodillas y se hace bolita: ahí brota"""
        dura, ciclo = 1.7, False
        BOLA = dict(h=.40, y=.05, pel=20., tor=54., cab=36., ly=-.16, ry=-.02, lp=22., rp=30., lz=.0, rz=.02, lg=-12., rg=12., lx=.02, rx=.02, tiembla=.35, resp=0., L=("abraza",), R=("abraza",))
        def claves(e, Es): return [(0., {}), (.22, dict(cab=-20., tor=-6., cab_l=14., x=.03, h=.97, tiembla=.4, L=("busca", .40, -.55), R=("cabeza",))), (.62, dict(cab=22., tor=24., x=-.02, h=.88, cab_l=-8., tiembla=.7, L=("vientre", .06), R=("vientre", -.02))), (1.05, dict(e.BOLA, h=.50, tor=46.)), (1.30, dict(e.BOLA)), (e.dura, dict(e.BOLA, tiembla=.8))]
    class Brotar(MO.Momento):
        """de la bolita sale de un brinco: brazos abiertos, pecho afuera, y se acomoda"""
        dura, ciclo = 1.35, False; base = dict(Envolverse.BOLA, tiembla=.8)
        def claves(e, Es): j = 2. + Es.joroba; return [(0., {}), (.24, dict(h=.36, tor=62., tiembla=1.)), (.46, dict(h=.985, pel=-4., tor=-16., cab=-24., y=0., ly=-.10, ry=.10, lp=0., rp=0., tiembla=0., L=("abre", -.05), R=("abre", -.05))), (.78, dict(h=.96, tor=-8., cab=-12., L=("abre", -.20), R=("abre", -.20))), (e.dura, dict(e.DE_PIE, tor=j, cab_l=Es.ladeo))]
    muerde = I.Infectado.boca_en; I.Infectado.boca_en = lambda s, n, t: min(13., .50*muerde(s, n, t)); I.Antes.boca_en = lambda s, n, t: 0.
    I.Antes.pintar = lambda s, L, carpeta: super(I.Antes, s).pintar(L, carpeta)              # la máscara del contagio solo la usa la página

    # ------------------------------------------------------------------ quién es quién
    for k in set(E.ELENCO.values()):
        if issubclass(k, I.Antes) and not issubclass(k, I.Infectado): k.anims = {**vars(k).get("anims", {}), "contagio": (Envolverse(),)}
    for cid, tono in PIEL.items():
        k = E.ELENCO[cid]; k.tono = tono; k.hilos = (); k.sangre_pelo = (); k.anims = {**vars(k).get("anims", {}), "despertar": (Brotar(),)}; k.pinta_cara = {**vars(k).get("pinta_cara", {}), "sangre_boca": .45 if cid != "alfa" else 0.}
    I.Guardia.estilo = {**I.Guardia.estilo, "pierna_rota": None}
    class CaraGancho(RO.CaraGancho):
        """la boca más grande de lo normal, pero una boca"""
        peso = .24; rasgos = {**RO.CaraGancho.rasgos, "mouth/mouth-scale-horiz-incr": .24, "eyes/#-eye-scale-incr": .34}
    I.Gancho.Cara = CaraGancho; E.Ivan1.objetos = lambda s: []                 # y sin la cuerda en las muñecas

if ACTIVA: aplica()
