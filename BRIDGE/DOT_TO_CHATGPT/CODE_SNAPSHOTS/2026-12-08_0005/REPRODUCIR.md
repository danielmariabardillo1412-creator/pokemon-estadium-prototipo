# Reproducción 0005

Windows, DX11, toolchain de 0004, NumPy/Pillow y Blender 5.1.2. Conservar F:/Stadium03C-0004 y los insumos locales 0003 tal como constan en sus manifiestos. Usar un volumen de datos con espacio (los buffers individuales no se publican).

1. Ejecutar residues_0005.py; coteja hashes del candidato, referencia por muestra e IDs 0004 y extrae los mayores desvíos de BodyVco01 (010), Eye (011), Body00 (098).
2. Ejecutar run_matrix_0005.py con 010 A/B/C/D y 011/098 A/B. Una invocación por combinación, directorios de salida nuevos. Ejecutar score_matrix_0005.py DEX para comparar sobre la misma máscara por combinación.
3. Ejecutar trace_shader_0005.py DEX primero sin modo para construir, luego con u, v, gradX, gradY, lod, level y gradSample. Los bytes RGBA en los modos float son un contenedor de bits IEEE y no una métrica de alpha. Validez mediante profundidad, IDs y cobertura del pase de color.
4. Abrir la fuente original en Blender con --factory-startup --disable-autoexec y ejecutar blender_uv_0005.py -- DEX. El script aplica una salida diagnóstica en memoria para el vector de la imagen del material de interés; nunca guarda el original.
5. Ejecutar join_texture_trace_0005.py DEX. Registra en las mismas coordenadas UV, gradientes, LOD, texeles y resultados de tests de muestreo. No sustituir capturas de color por el pase UV; se registran como pases independientes.
6. Ejecutar level_candidate_0005.py DEX y score_matrix_0005.py DEX --level. Variante adversarial para la hipótesis de LOD; los bindings de este laboratorio usan exactamente un mip. Para el control extra Caterpie, snapped_candidate_0005.py 10 y score_snapped_0005.py.
7. Ejecutar tests_0005.py. Los JSON incluyen métricas con y sin erosión, dependencias e identidades. Contactos, atlas, GLB/BLEND y EXR quedan únicamente en local.
