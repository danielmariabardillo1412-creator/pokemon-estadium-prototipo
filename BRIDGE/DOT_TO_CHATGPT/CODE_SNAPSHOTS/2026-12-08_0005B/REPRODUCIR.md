# Reproducción local 0005B

Mantener predeterminadas las rutas de insumos aislados y verificables Stadium03C-0003, F:/Stadium03C-0004 y F:/Stadium03C-0005. El nuevo directorio de auditoría es F:/Stadium03C-0005B. Requiere Windows, DX11, toolchain clang++ del laboratorio y Python 3.12 con NumPy/Pillow. No ejecutar desde, ni escribir en, la carpeta del juego.

1. Ejecutar same_binary_probe.py sin argumentos para compilar una sola DLL. Ejecutar luego con A1 stock, B encoded, A2 stock, B2 encoded y A3 stock. Los nombres deben ser nuevos. Captura cuatro vistas por ejecución con la misma DLL y registra los binds.
2. score_same_binary.py comprueba el cruce A/B/A; score_replicates.py conserva también el filtro de repetibilidad exacta 3/2.
3. focal_probe.py y mrt_probe.py, sin argumentos, construyen dos hosts aislados. Después ejecutar cada uno con 10 y 11, individualmente. La versión UAV corrige el orden de entradas del pixel shader que en la primera prueba produjo X4576. No mezclar sus datos con los render targets adicionales.
4. score_focal.py y score_mrt.py verifican identificación, vectores y color/profundidad en los puntos seleccionados. validate.py comprueba los resultados de esta tanda.
5. Conservar buffers, binarios y capturas exclusivamente en local. El puente contiene código propio y recibos numéricos; requiere los insumos locales autorizados para reproducir.
