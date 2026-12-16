# Modelos 3D

Se ven en la sección **Taller 3D** (`#/taller/aranoide`, `#/taller/camion`).

| Archivo | Qué es | Animaciones |
|---|---|---|
| `aranoide.glb` | Arañoide V1 (~191 000 triángulos) | caminar, cojear, reposo, ataque |
| `camion.glb` | Camión blindado del 1.9 (~174 000 triángulos) | avanzar, motor, abrir_puerta |

Están comprimidos con meshopt (`npx @gltf-transform/cli meshopt entrada.glb salida.glb`) para que carguen rápido en el celular.
Para agregar otro modelo: guárdalo aquí y súmalo a `MODELOS` en `js/app.js`, y pon la ruta `#/taller/<id>` en el campo `modelo3d` de su tarjeta en `datos/personajes.js`.

## Personajes (carpeta `personajes/`)

17 personajes sin cara (solo cuerpo, ropa y armas), cada uno con su esqueleto de 15 huesos y 4 animaciones: reposo, caminar, correr y ataque.
Humanos: josh, vale, elena, mateo, sofia, ivan, zet, estudiante. Infectados: comun, corredor, bata, guardia, eco, caminante, gancho, crisol, alfa.
