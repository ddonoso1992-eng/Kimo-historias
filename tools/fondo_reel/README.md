# Cambiar el fondo de un reel sin gastar créditos
Ejemplo usado en el reel de los cubos (rutas y ajustes son de ese video: cámbialos).
1. `hd.py`: saca los cuadros de cada toma desde los clips originales.
2. `dep.py 0` y `dep.py 1` en paralelo: distancia de cada punto (Depth-Anything-V2 vitb ONNX, de github.com/fabio-sim/Depth-Anything-ONNX, v2.0.0). Aprox. 1,1 s por cuadro.
3. `comp.py ver`: hoja de prueba. Se ajusta `cfg.json` por toma: `lo` umbral de cercanía, `ob` objetos sobre la mesa, `zona`/`claro`/`azul` para borrar cosas sueltas.
4. `comp.py 0_0 0_1 ...`: tomas con fondo nuevo en `out/`.
5. `../editar_reel.py plan2.json salida.mp4 voz.mp3`.
`fondo.py` dibuja el paisaje de bloques (dibujo propio).
Con `pl` en `cfg.json` se quita también la mesa: calcula el plano de la mesa y deja solo lo que sobresale (así no se ve el mantel).
