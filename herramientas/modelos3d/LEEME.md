# Generador de personajes 3D (el anterior)

> Los personajes que hoy están en la página salen de [`../personas3d`](../personas3d/LEEME.md). Esta carpeta se queda como referencia.

Los 32 personajes del Taller 3D (todo menos las dos versiones selladas del Archivo 12:58) salen de estos scripts.
Corren con Blender como módulo de Python (`pip install bpy` en Python 3.13) más `numpy` y `scikit-image`.

```
python herramientas/modelos3d/construir_todo.py            # todos
python herramientas/modelos3d/construir_todo.py josh_2     # uno
python herramientas/modelos3d/construir_todo.py josh_2 --hojas   # con hojas de contacto de cada animación
```

## Cómo se arma cada personaje

1. **Escultura** (`sdf.py`, `humano.py`, `ropa.py`): el cuerpo, la ropa y el pelo son una sola superficie hecha con
   campos de distancia (elipsoides y conos redondeados mezclados con suavidad). Anatomía completa sin cara: cráneo,
   mandíbula, orejas, trapecios, deltoides, bíceps, antebrazos, cuádriceps, pantorrillas, manos con cinco dedos y tenis con agujetas.
   La ropa son capas infladas sobre el cuerpo (sudaderas con capucha y bolsa, batas abiertas, chalecos, jeans con bastilla).
2. **Malla alta → baja**: la alta (~350 000 caras) se reduce a 45 000 para la web y a 9 000 para Roblox.
3. **Texturas horneadas** (`material.py`): color, rugosidad y mapa de normales de 1024 px salen de materiales
   procedurales (tejido de sudadera, sarga de mezclilla, mechones de pelo, venas de infectado, manchas de biomasa, sombras de los pliegues).
4. **Esqueleto R15** (`cuerpo.py`, `rig.py`): HumanoidRootPart, LowerTorso, UpperTorso, Head, brazos (UpperArm, LowerArm, Hand)
   y piernas (UpperLeg, LowerLeg, Foot), con pesos de piel suaves en cada articulación. El Alfa tiene además huesos en los
   dedos de la mano derecha (para contar) y el Cazador de Gancho cuatro huesos en la lengua.
5. **Accesorios** (`armas.py`): tubo, hoja de guillotina con 17 vueltas de cinta, ballesta con lápiz cargado, extintor,
   machete con su etiqueta, barreta, hacha, cuchillo cebollero, trapeador, botiquín, jeringa, placas de polietileno con
   correas azules (la de Josh con las cuatro rayas), libros en los antebrazos, llaveros, radio, linterna, dorsal 214, etc.
6. **Animaciones** (`anim.py`, `movimientos.py`): caminar y correr con IK en las piernas (los pies pisan la cinta del visor
   sin patinar), reposo con respiración, ataques con anticipación, impacto y recuperación, y gestos del libro
   (`elenco.py`).
7. **Exportación** (`construir_todo.py`): GLB para la web y FBX + GLB ligeros para Roblox. Para la web se comprimen con
   `gltf-transform resize --width 1024`, `webp` y `meshopt`.

El reparto completo, con la ropa, las armas y las animaciones de cada versión, está en `elenco.py`.

## Efectos de los ataques (`fx.py`)

Cada ataque lleva sus efectos: polvo blanco del extintor, lápices que dispara la ballesta, estela del arma,
destello del golpe, polvo en el piso, zarpazos rojos de los infectados, cruces verdes del botiquín, gotas del
trapeador, gas del Caminante, ondas del grito de Eco y el escupitajo de ácido del Crisol.

Son mallas pegadas a huesos `FX_*` hijos de la raíz; la animación les da posición, giro y escala (escala casi
cero = oculto). El visor deja fuera del encuadre las mallas que empiezan con `fx`. No van a la versión de Roblox:
allá conviene rehacerlos con ParticleEmitter y Beam.

## Comparar el cuerpo base con una referencia
- `pruebas/comparar_grande.py salida.png`: renderiza el cuerpo base femenino y masculino de frente y de espalda. Variables: `CONTRA=1` pose con el peso en una pierna, `MALLA=2` cuadrícula de cuadros solo para presentar, `PIER`/`ABR` apertura de piernas y brazos.
- `pruebas/superponer.py` y `pruebas/anchos2.py`: encima la silueta y miden anchos altura por altura contra la imagen de referencia.
