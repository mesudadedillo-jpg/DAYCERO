# Personas e infectados en 3D

Los 45 personajes de `modelos/personajes/`, la armadura de `modelos/objetos/` y las texturas de `modelos/contagio/` salen de aquí. Todo es código: cada personaje es una clase de Python que hereda de otra y solo escribe lo que cambia.

```
Persona
 ├─ Hombre / Mujer            maniquí aprobado, cabeza y medidas
 │    ├─ Josh1 → Josh2 → Josh3
 │    ├─ Vale1 → Vale2, Elena1 → Elena2 → Elena3, Ivan0 → Ivan1 → Ivan2, …
 │    └─ ComunAntes, EcoAntes…            la persona antes del contagio (mezcla `Antes`)
 └─ Infectado (mezcla)        piel, venas, ojos, garras, mugre y movimientos: Eco(Infectado, EcoAntes)
```

## Usarlo

```
pip install bpy numpy scipy scikit-image opencv-python-headless pillow xatlas pyvista pyacvd      # Python 3.13; además gcc (compila solo los .c)
python hacer.py josh_1 eco_antes eco       # deja salida/web/<id>.glb y salida/contagio/<infectado>.webp
python armadura.py                         # deja salida/objetos/armadura.glb
python reanima.py caminar,trotar,correr salida/web otra/ josh_1 eco   # vuelve a grabar solo esas animaciones, sin repetir mallas ni texturas (2 s cada uno)
python comprueba.py salida/web/*.glb       # que no haya piezas sueltas ni números rotos
bash a_web.sh josh_1 eco_antes eco         # los aligera y los pone en modelos/
python a_roblox.py salida/web/josh_1.glb   # deja salida/roblox/josh_1/ con el modelo completo y una animación por archivo (FBX)
bash a_roblox.sh josh_1=josh comun=comun   # la versión para jugar: unos 24 000 triángulos en vez de 95 000
MODERADO=1 python hacer.py comun gancho   # los de Roblox, clasificación Moderada (13+): sin sangre roja, heridas ni mordidas; biomasa morada (moderado.py)
python unir_roblox.py DiaCero_Personajes.rbxmx   # la carpeta AnimacionesPersonajes para ReplicatedStorage
python practica.py salida.glb               # los movimientos que comparten todos al jugar (rodar, agarrar, caerse…); con --fbx, uno por archivo para Roblox
python biblioteca.py                       # deja salida/peinados/ con todos los peinados en un .blend, .glb y .fbx
```

Cada uno tarda de 1 a 4 minutos. La ropa que ya cayó y los peinados ya calculados se guardan en `memoria/`: si no cambian, no se repiten.

## Qué hay en cada archivo

| Archivo | Qué trae |
|---|---|
| `elenco.py` | los humanos: estatura, cuerpo, cara, cabello, ropa, objetos y animaciones de cada versión |
| `infectados.py` | los infectados y su versión de antes; `mutaciones.py`: sacos, púas, garras, lengua, careta |
| `rostros.py` | las caras. Son la cara promedio con dosis chicas de cada rasgo: así se ven naturales |
| `peinados.py` | la biblioteca de peinados (abajo); `mechones.py`, `manto.py`, `cabello.py` los construyen |
| `maniqui.py`, `maniqui_datos.json` | los dos maniquíes base, vértice por vértice, y sus perillas por zona |
| `prendas.py`, `calzado.py`, `tela.py` | la ropa se corta como patrón y cae de verdad sobre el cuerpo |
| `capas.py` | que la ropa de encima y la de abajo se muevan juntas y nada asome |
| `objetos.py`, `solidos.py`, `props.py` | mochilas, lentes, credenciales, armas de mano, placas |
| `pintura.py`, `pintores.py` | texturas: color, relieve, aspereza, luz propia y sombra |
| `movimientos.py`, `gestos.py`, `anim.py`, `cuadrupedo.py` | caminar, correr, atacar, gestos; el Cazador de Gancho anda en cuatro patas |
| `andares.py`, `andares.npz` | cómo pisa la gente: caminar, trotar y correr sacados de personas de verdad (abajo) |
| `momentos.py` | lo que cada quien hace además (abajo): golpear la puerta, trepar, recargar, caer… |
| `contagio.py` | cómo se infecta cada quien (abajo) y el motor que usan las dos |
| `fx.py` | efectos de los ataques |

## Cómo se infecta cada quien

`contagio.py` tiene una `Escena` base (mordida, mareo, fiebre, caída, convulsiones, muerte) y una hija por persona que reescribe lo suyo: a Daniela la agarran de la pantorrilla, la doctora se rasguña la cara, a Don Ramiro le truena la pierna, el Alfa se sienta y deja de respirar. Saúl, Camila y el profesor Ortega siguen lo que cuenta el libro.

Son dos animaciones que se tocan seguidas: `contagio` (la persona) termina en la misma postura en que empieza `despertar` (el infectado).

`modelos/contagio/<infectado>.webp` es la piel de esa persona ya infectada, sobre los mismos recortes de su textura. La transparencia dice cuándo le llega la infección a cada punto: el visor (`js/transformacion3d.js`) la va mezclando y las venas suben desde la herida.

En `datos/modelos3d.js`, quien tiene `"infectado"` aparece en Transformaciones. Con `"fases"` se le ponen sus propios letreros.

## Cómo caminan

`andares.npz` trae siete ciclos de personas reales, ya promediados y cerrados: `camina_h`, `camina_m`, `trota`, `corre` y tres maneras de andar de zombi (`zombi2`, `zombi3`, `herida`; con `~` al final, en espejo). `andares.py` los pone sobre el esqueleto de cada quien, a su velocidad y largo de pierna, y encima va su estilo (`joroba`, `ladeo`, `cojera`, `pesado`, `al_frente`…). El pie apoyado no resbala y el que va en el aire siempre libra el piso.

```python
estilo = dict(v_caminar=1.0, camina="zombi3", al_frente=(.92, .74), junta=.55)      # brazos al frente (izq, der) y pies más juntos
```

`capturas/` es lo que saca esos ciclos de los archivos .bvh; solo hace falta para agregar otra manera de andar.

## Momentos

`momentos.py` trae las animaciones que pide la guía. Cada una es una clase corta: una lista de claves `(segundo, lo que cambia)`; las manos se piden por lugar («puerta», «rodilla», «vientre»…) y se calculan solas, así que sirven en cualquier estatura.

```python
anims = {"morir": (MO.MorirDeFrente(),), "agazapado": (MO.Agazapado(),)}      # en la clase del personaje
```

Todos los infectados traen `golpe` (recibir un golpe) y `morir`. `morir`, `contagio` y `despertar` se ven una sola vez; las demás se repiten.

## Peinados

Los 20 salen de las fotos de referencia y de la guía. Se usan así, y se les cambia color, largo y volumen:

```python
peinado = PN.TaperOndas(color=(.20, .13, .09), volumen=1.1)
peinado = PN.LargoOndulado(color=(.30, .20, .14), punta=(.80, .62, .40))      # dos tonos
```

Hombre: `TaperOndas`, `LadoMechon`, `HighFade`, `LowTaper`, `SkinFadeRaya`, `QuiffTexturizado`, `FlecoLadeado`, `Mullet`, `Cortinas`. Mujer: `LargoOndulado`, `LargoLacio`, `BobOndulado`, `MelenaOndulada`, `MelenaLacia`, `Semirrecogido`, `BobFleco`, `BobCortina`, `BobLado`, `ColaLacia`, `ColaChina`. También hay `Rizado`, `TapaCara`, `Militar`, `Herradura`, `BajoGorra`, `BajoCapucha`, barba y bigote.

## Medidas y Roblox

- Metros; el personaje mira a −Y en Blender y a +Z en el GLB. Esqueleto R15 con los nombres de Roblox.
- Ninguna malla pasa de 20 000 triángulos (el cuerpo y la ropa van en varias). `a_roblox.py` lo revisa, aligera lo que se pase y avisa.
- Los efectos (`fx…`) no van a Roblox.
- A Roblox solo van los Moderados. Los de la página se quedan como están.
- Para jugar no se suben animaciones: `unir_roblox.py` las escribe dentro de `DiaCero_Personajes.rbxmx` junto con las reglas de `juego/reglas.json`, y el
  script `roblox/Reproductor.lua` mueve los huesos. Cada animación se guarda como el giro de cada hueso respecto a su padre en los ejes del modelo, así
  que sirve sin importar cómo quede girado o a qué escala lo deje el importador, y también en un R15 normal.
- Qué hay en `roblox/`: `LEEME` (cómo se pone y cómo se usa), `Reproductor` (anima), `Cliente` (le pone el modelo a quien tenga la etiqueta
  `PersonajeDiaCero`), `Habilidades` (qué movimientos hace cada Z, X y C y en qué segundo pega) y `Probador` (para manejar a cualquiera en tu mapa).
- Quien quiera las animaciones sueltas para el editor de Studio las tiene con `a_roblox.py` sin `JUNTA`: Import > From FBX Animation con cada `anim_….fbx`.

## Créditos

La forma de las cabezas parte de la malla base y los controles de [MakeHuman](http://www.makehumancommunity.org), que son CC0 (dominio público). `makehuman.npz` trae solo los que se usan; con la variable `MAKEHUMAN` apuntando a su carpeta `data` se puede usar cualquier otro. Los rostros son propios.

Los pasos de `andares.npz` salen de la base de capturas de movimiento de la Universidad Carnegie Mellon ([mocap.cs.cmu.edu](http://mocap.cs.cmu.edu)), de uso libre también en proyectos comerciales. La base se creó con fondos de NSF EIA-0196217.
