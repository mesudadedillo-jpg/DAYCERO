# encuadre de cada escenario en el Taller 3D (zoom y altura de la cámara); va a datos/modelos3d.js
V = {"salon_503": dict(zoom=.62, alto=.85), "salon_407": dict(zoom=.62, alto=.85), "bano_tercero": dict(zoom=.80, alto=.85), "cuarto_zet": dict(zoom=1.0, alto=.75), "pasillo": dict(zoom=.24, alto=.62)}
V.update({"fuente_asta": dict(zoom=.62, alto=.45), "edificio": dict(zoom=.72, alto=.42), "quinto_piso": dict(zoom=.72, alto=.70), "talleres": dict(zoom=.72, alto=.62), "gimnasio": dict(zoom=.80, alto=.62), "estacionamiento": dict(zoom=.62, alto=.45), "entrada_estadio": dict(zoom=.72, alto=.38), "campus": dict(zoom=.55, alto=.40),
          "pasillo": dict(zoom=.30, alto=.62), "pasillo_labs": dict(zoom=.34, alto=.62), "vestibulo": dict(zoom=.80, alto=.85), "laboratorio": dict(zoom=.80, alto=.85), "escaleras": dict(zoom=1.25, alto=.35), "biblioteca": dict(zoom=.78, alto=.85), "cafeteria": dict(zoom=.78, alto=.85)})
OCULTAR = {i: ["techo", "lamparas"] for i in ("laboratorio", "biblioteca", "cafeteria", "talleres", "gimnasio")}
TEXTOS = {
    "pasillo": "Sesenta y cuatro metros de casilleros azules, del 501 al 508. La máquina de café, la ventana del extremo sur y el 504 atrancado con un casillero atravesado, dos butacas y un bote de basura.",
    "edificio": "Cinco plantas de cuatro metros, amarillo hueso con pilares negros, ventanas corridas y la entrada de vidrio rota. A un lado, la torre de ladrillo de la escalera de emergencia; arriba, la azotea con los tinacos, los equipos y los ductos.",
    "entrada_estadio": "El día de la inauguración de los Juegos Interuniversitarios: el arco azul, las taquillas, los torniquetes y el confeti todavía en el piso.",
}
