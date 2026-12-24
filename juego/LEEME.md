# La práctica y sus reglas

El modo **Practicar** de los escenarios (Taller → un lugar → Practicar). Aquí están los números; el programa está en `js/juego/`.

| Quiero cambiar… | Archivo |
| --- | --- |
| Vida, daño, velocidad, enfriamientos, alcances, textos de cada ataque | `reglas.json` |
| Dónde empiezas y dónde hay barricadas, extintor, trampas, casilleros… | `lugares.json` |
| Los movimientos que comparten todos (rodar, zafarse, agarrar…) | `herramientas/personas3d/practica.py` |

Después de cambiar un `.json` hay que correr `bash herramientas/web/empaquetar_visores.sh`, porque los números van dentro del paquete.

## Clases (POO)

```
Actor                       vida, estamina, moverse, hacer una cosa a la vez        actor.js
 ├─ Humano                  golpear, rodar, zafarse, carga viral, usar cosas        humano.js
 └─ Infectado               golpear, agarrar (bolita), colgarse, caer y revivir     infectado.js
Habilidad                   Z, X y C; cada una es una clase                         habilidades.js
Cosa                        Barricada, Extintor, Trampa, Capsula, Quiste,
                            Casilleros, Expendedora, Camara                         entorno.js
Zona / Proyectil            gas, ácido, lumbre / lo que vuela                       entorno.js
Instinto / Companero        lo que hace un infectado o un humano que nadie maneja   infectado.js, humano.js
Cuerpo                      el modelo y sus animaciones                             cuerpo.js
Juego                       junta todo: cámara, reloj, quién aparece                juego.js
```

Un infectado nuevo no necesita código: se agrega en `reglas.json` con su modelo, sus números y tres habilidades de la lista.
Una habilidad nueva es una clase con `hace()` y, si la van a usar los que se manejan solos, `conviene()`.

## De dónde salen los números

Vida, estamina, carga viral, bolita, habilidades Z/X/C y sus efectos: documento de diseño v1.0 sobre la v0.5.
Lo que ahí no trae número (daños, alcances, enfriamientos) es un valor inicial para probar.
`ritmo_practica` (0.62) hace más lentas todas las velocidades: las del documento están en studs para un mapa de Roblox y aquí los cuartos miden lo real.

Donde el documento y la guía de personajes no dicen lo mismo se usó la guía, que es más reciente:

- **Crisol, Z:** el documento dice *Martillo de Hueso*; la guía, que escupe ácido y derrite metal y plástico. Quedó el ácido.
- **Alfa, Z y X:** el documento dice *Salto Depredador* y *Rugido Alfa*; la guía, que nunca corre, grita ni muerde y manda contando con los dedos. Quedó señalar a la presa y ordenar a la horda, con los mismos efectos (4 infectados sobre la marca, velocidad y escudo).

## Probar sin mover el dedo

En la consola: `document.querySelector("#visor3d").visor3d.juego.estado()` dice qué está haciendo cada quien.
