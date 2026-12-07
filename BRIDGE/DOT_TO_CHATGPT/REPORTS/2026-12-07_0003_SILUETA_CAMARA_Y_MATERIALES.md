# Auditoría 0003 — Cámara, silueta y materiales

**Alcance:** Caterpie 010, Metapod 011 y Krabby 098, pose bind/reposo sin clips, 900×650, 0°/47°/135°/180°. **Resultado:** identificadas y aisladas las causas principales; sin aprobación visual final y sin despliegue. El commit final es el que contiene este informe.

## Preflight y protección

- Puente inicial: a68a79a728ffa903d857e276a000dd6079890a56, sincronizado desde main por fast-forward. StadiumLab local permaneció en stadium-hd-audit-004, 1134f29ed80cef583707f9cbe367f70c0ddc32d5. El directorio ShaderBridge no rastreado ya estaba presente y no se tocó.
- El ejecutable principal retuvo SHA-256 2c24e132a10a7a70395c6fd2412337938cdc4718d264b2b3c6992eb122c41e31. Cada ronda coteja los hashes de los tres GLB/BLEND y de host/DLL antes y después; los recibos contienen los hashes de fuentes, binarios, shaders y capturas. No se modificaron originales, Ruta B ni Koffing. No se cerró, suspendió ni reinició ningún proceso ajeno. Las pruebas nuevas corrieron con prioridad baja; al arrancar había 3.785.228 KiB libres, VRAM libre 4.114 MiB y GPU al 27 %.
- Las doce métricas de imagen 0002 se volvieron a calcular con capturas y hashes originales y coinciden con las existentes. No se sobrescribió el histórico.

## Fases 1 y 2 — cámara y envíos

El host escribe etiqueta, epoch/tick, yaw solicitado y aplicado, timestamp monotónico, pose y modelo/view/projection en cada captura. La DLL observa los 16 floats del bloque que se sube a b0 inmediatamente antes de UpdateSubresource; todos los dibujos de una vista comparten la misma matriz. Se comprueba model × view × projection, sin reemplazar la observación por una cámara reconstruida. Se registran viewport, scissor y estados por primitiva. La cámara del host usa pitch 6°, distancia 4.200 unidades del banco, FOV vertical 42°, aspecto 900/650, planos 20 y 150.000 en unidades DX11. Blender registra camera.matrix_world, view, Object.calc_matrix_camera, clip en unidades originales, las transformaciones de objeto, aspecto y pose de reposo observados. Se convierte (x,y,z) a (x,z,−y), rotación propia de mano derecha; matrices en convenio de vector fila después de normalizar. Se compara clip convencional antes de convertir z mediante (z+w)/2 en el VS DX11; ese paso no cambia x/y. Sin jitter temporal de cámara; Cycles sí filtra dentro de cada píxel. Menor margen superior al 3 %, ningún punto de prueba cae fuera de clip. Peor desviación de pantalla **0,000295 px**, frente al objetivo de 0,5 px; diferencia máxima de matriz normalizada **0,000001650** (redondeada), frente a 0,004.

Cada frame empareja captura, yaw y tick con todas sus claves node/mesh/primitive. Lista esperada: árbol de la escena GLB + visibilidad del original + material y accessor; lista real después de DrawIndexed, con offset 0, base vertex 0, R32_UINT, programa, count y estado. **6/6, 2/2 y 4/4 por vista**. Sin llamadas ajenas, IDs cero, duplicados ni ausencias. Los 48 son **24+8+16 por pase**, no por individuo. A de 0002-E era GLB portador sin sidecar; B habilitaba el grafo y visibilidad del sidecar; eran variantes del banco, no dos nombres de la Ruta B. En 0003 se certifica el camino del sidecar y sus overrides diagnósticos. Hay **72 capturas DX11 y 288 DrawIndexed** en seis pases, más 52 renders Blender (48 en cuatro series y 4 lecturas UV en EXR). No son ejecuciones en el binario principal.

## Fase 3 — silueta y cobertura

- Máscara geométrica explícita: RTV R8G8B8A8_UNORM (28), limpiar A=0 y emitir RGBA=1 solo en salida de píxel. Sin textura, luz ni cambios a vertex shader, skinning, matrices, profundidad o visibilidad. Formato y soporte DX11 verificados, MSAA 4× y resolve a RGBA8. Primitivas opacas, depth test LESS_EQUAL con escritura, doble cara/cull NONE, sin alpha-to-coverage, stencil ni blend. La capa Base Color/alpha se captura en un pase separado con shaders originales. En DX11 **cero discrepancias** de A entre ambos para las doce vistas. Los doce materiales son opacos en este banco; no implica que cutout/blend de otras especies esté certificado.
- Dos referencias: (1) Blender Cycles CPU, 6 muestras y su filtrado real, máscara de la misma geometría por salida de emisión blanca y fondo transparente. (2) Raster independiente de los triángulos del Blender original con la cámara medida de Blender, posiciones 4× compatibles con DX11, regla top-left, cuantización subpíxel y resolve medido. No se genera a partir de píxeles DX11 ni se retoca geometría.
- El swatch en GTX DX11 confirma **A=[0,64,127,191,255]** para 0–4 muestras. El predictor que redondeaba 2/4 a 128 fallaba aunque coincidieran las posiciones; usar el resolve medido y mantener A>127 deja **13 bytes de alpha distintos entre 7.020.000 píxeles**, todos en bordes. IoU estricto con el mismo muestreo: **0,9999557 a 1**. Sin tolerancia, Cycles nativo no pasa las cuatro vistas de ninguna especie; incluso Metapod falla a 135°. La métrica secundaria de 1 px da 1 en las doce vistas, no reemplaza la estricta. Se atribuye la diferencia principal de silueta a cobertura/filtrado de borde y resolve, no a ausencia de malla ni cambio de cámara.

## Fases 4 y 5 — Base Color, causa y candidato

El comparador usa Base Color sin iluminación: DX11 ejecuta el grafo del sidecar sin luces; Blender toma la salida CYCLES activa y el Base Color conectado a emisión, conserva el alpha del BSDF, Standard, exposición 0, gamma 1, sin dither/compositor. Se cuentan con y sin una erosión idéntica de 2 px y también por material mediante ID GPU. No se cambió el umbral (≥99,5 % interior a ≤2/255). El swatch GPU sRGB/SRV + encode/RTV reproduce bytes 0,10,64,128,255, y su salida lineal cuantizada 0,1,13,55,255. No se observa una transferencia global ausente o duplicada. La validación 2×2 cambia primero solo el ancho de filtro de Cycles a 0,01 y luego solo el MSAA del host a 1× (misma DLL, matrices y formato DSV). Con ambos cambios de diagnóstico Metapod y Krabby pasan el umbral numérico en las cuatro vistas; las capturas con los ajustes iniciales no lo pasan.

Quedaba un problema distinto en Caterpie: los IDs 1× de Blender/DX11 localizan **2348 de 2351** píxeles con error en el mismo material, no por material ausente/superpuesto. En 41 puntos de diferencia, la UV de shader de Blender leída en EXR coincide con la interpolada desde la malla original (convención Y corregida, diferencia <0,0002); al muestrear el mismo atlas, interpolar primero sus bytes sRGB reproduce Blender dentro de ±2 en **40/41** puntos (media del error máximo por canal 0,22), frente a **0/41** (23,29) si se decodifican texeles a lineal antes de interpolar. La predicción lineal coincide con lo que hacía DX11. Es una **diferencia entre el orden del filtrado de la textura y de la decodificación sRGB** para este atlas, no un desplazamiento global de UV. En un candidato aislado se cambia el SRV de ese atlas de sRGB a UNORM y se aplica la misma decodificación después de Sample y antes del grafo. Los bytes de textura no cambian. GPU antes/después, mismo host de 1× y misma máscara: **Caterpie pasa de 97,192–98,951 % a 99,971–99,991 %**. Metapod y Krabby se recapturaron y quedaron idénticos píxel a píxel al no activarles ese perfil. El tratamiento no se aplica por nombre de especie en la ruta real; antes de extenderlo hay que demostrar cómo identificar las texturas que requieren ese orden.

El color residual concentrado en contornos internos de ojos, pinzas y segmentos no queda todo atribuido píxel a píxel. Incluso para Caterpie ajustado quedan anomalías puntuales de hasta 112/255 en un canal. **Los tres superan los objetivos numéricos con el procedimiento armonizado, pero ninguno queda visualmente aprobado**. No confundir la prueba neutral 1× ni el CPU de silueta con aprobación de combate o de iluminación.

| Especie | Vista | Esperadas/reales | Error máx. px | IoU DX11/Cycles inicial | IoU mismo muestreo | Base inicial | Base armonizada antes → candidato |
|---|---:|---:|---:|---:|---:|---:|---:|
| Caterpie | 0° | 6/6 | 0.000090 | 0.9930558 | 1.0000000 | 94.093% | 98.746% → 99.977% |
| Caterpie | 47° | 6/6 | 0.000295 | 0.9933622 | 0.9999706 | 91.290% | 97.192% → 99.971% |
| Caterpie | 135° | 6/6 | 0.000250 | 0.9938643 | 0.9999719 | 93.908% | 97.769% → 99.982% |
| Caterpie | 180° | 6/6 | 0.000156 | 0.9941357 | 1.0000000 | 97.188% | 98.951% → 99.991% |
| Metapod | 0° | 2/2 | 0.000093 | 0.9957886 | 1.0000000 | 93.204% | 99.636% → 99.636% |
| Metapod | 47° | 2/2 | 0.000260 | 0.9964684 | 0.9999809 | 93.603% | 99.588% → 99.588% |
| Metapod | 135° | 2/2 | 0.000226 | 0.9949494 | 0.9999557 | 95.925% | 99.834% → 99.834% |
| Metapod | 180° | 2/2 | 0.000121 | 0.9954451 | 1.0000000 | 97.197% | 99.945% → 99.945% |
| Krabby | 0° | 4/4 | 0.000092 | 0.9864076 | 1.0000000 | 96.290% | 99.625% → 99.625% |
| Krabby | 47° | 4/4 | 0.000288 | 0.9873200 | 1.0000000 | 96.023% | 99.658% → 99.658% |
| Krabby | 135° | 4/4 | 0.000244 | 0.9868459 | 0.9999708 | 97.939% | 99.907% → 99.907% |
| Krabby | 180° | 4/4 | 0.000144 | 0.9882293 | 1.0000000 | 98.247% | 99.901% → 99.901% |

## Pruebas y próximos pasos

**92/92** comprobaciones automatizadas: 35 nuevas · 22 conciliación A · 13 salida activa B · 22 UV C. Separadas de las pruebas GPU. Las negativas cubren vistas ausentes/duplicadas, yaw/tick inconsistentes, matrices de otra convención, variación en proyección/FOV/aspecto, inventario/material/programa/count incorrectos, instancias ausentes, RGB fondo, alpha parcial, erosión, digest, imagen truncada y RGBA inválido. Fixtures GPU independientes: resolve 4× y swatches de color. En este lote no hay un control real de BLEND/MASK; no se certifica su reproducción en Blender y DX11. La revisión local de los doce ángulos confirma el encuadre y muestra los residuos internos de color. Distinguir de la validación visual final.

1. Obtener lectura por muestra/material en los valores atípicos (incluido el píxel con diferencia 112/255), y comprobar profundidad/UV en esa región.
2. Documentar un criterio por metadatos/autoría para elegir el orden de filtrado, con una fixture controlada de textura byte y otra lineal. No generalizar a otros Pokémon.
3. Revalidar 4× MSAA con una referencia equivalente por muestra. No integrar en producción ni abrir F hasta cerrar el criterio visual en estos tres.

Contactos locales (no publicados): %TEMP%/Stadium03C-0003/Contactos_LOCAL/{010,011,098}.png. [Respuesta](2026-12-07_0003_A_RESPUESTA.md) · [Código y manifiesto](../CODE_SNAPSHOTS/2026-12-07_0003/) · [Recibos, métricas y pruebas](../LOGS/2026-12-07_0003/).
