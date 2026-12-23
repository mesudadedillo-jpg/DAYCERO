# Modelos 3D

Se ven en la sección **Taller 3D** (`#/taller/<id>`). El catálogo está en `datos/modelos3d.js`.

- `personajes/` — 34 personajes sin cara, en cada momento de la historia (josh_1..3, vale_1..2, elena_1..2, mateo_1..3, sofia_1..3, ivan_1..2, fernanda_1..2, saul_1..2, camila_1..2, ortega_1..2, zet, estudiante) y los infectados (comun, corredor, bata, guardia, eco, caminante, gancho, crisol, alfa). Animaciones: reposo, caminar, correr, ataque, ataque_2 y, en algunos, especial. Los infectados tienen además `despertar` (se levantan del piso ya transformados).
- `personajes/*_antes.glb` — «Antes de la infección»: la versión humana de cada infectado (comun_antes, corredor_antes, bata_antes, guardia_antes, eco_antes, caminante_antes, gancho_antes, crisol_antes, alfa_antes), con la animación `contagio` (la mordida, el mareo, la fiebre, las convulsiones y la caída). En la sección **Transformaciones** (`#/transformaciones/<infectado>`) se encadena `contagio` de la persona con `despertar` del infectado.
  Desde diciembre de 2026 los personajes son una sola malla con piel (esqueleto R15, como Roblox), texturas horneadas de 1024 (color, rugosidad y normales: tejido, mezclilla, pelo, venas de infección, manchas) y animaciones con los pies apoyados en el suelo. Se generan con `herramientas/modelos3d/` (ver su LEEME).
- `aranoide.glb` (pinzas) y `aranoide_guadanas.glb` — caminar, cojear (la pata se arrastra), reposo, estocadas, pisotón, barrido y, con guadañas, tajos, barrido y frenesí.
- `objetos/` — Mensajero BARK, Armadura, maletín de BARK, jeringas, Cápsula Médica, Quiste, trampa, barricada, cámara, casilleros, extintor de pared y máquina de botanas.
- `mapa/` — salón 503, pasillo, la explanada con la fuente y el asta, la entrada del estadio y, desde diciembre de 2026, el laboratorio de investigación (con los golpes en el cuarto frío), los talleres (cortina metálica), la cafetería, el estacionamiento (reja corrediza), las escaleras del edificio (puerta de la esquina) y la biblioteca. Los nuevos se generan con `herramientas/escenarios/`; los mismos escenarios van a Roblox en FBX (una MeshPart por material, ninguna de más de 18 000 triángulos).

Todos comprimidos con meshopt (`npx @gltf-transform/cli meshopt entrada.glb salida.glb`); las texturas de los personajes van en WebP.
