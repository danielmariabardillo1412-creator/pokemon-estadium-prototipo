# 0005D Adenda 07 — Causa de selección de triángulos y política sRGB

**Fecha:** 2026-12-08  
**Rama obligatoria:** main  
**Baseline:** Adenda 06, commit de evidencias `81eb9f5bb4738a63e8a6d59c3e15a3de9e2eb5ec`; contexto actualizado en `3a9b9e42ebf303feb33326a70a0c92df842c5238`.  
**Alcance:** Caterpie 010 (180°) y Metapod 011 (135°), exclusivamente los puntos indicados aquí.  
**Estado:** continuación de la auditoría 0005D, que sigue abierta. Esta adenda no aprueba modelos ni el flag SRV para producción.

## 1. Objetivo

La Adenda 06 ya localizó la primera etapa divergente en 10 de 23 muestras focales:
- Dos muestras críticas son **IDENTITY**: DX11 y el rayo puntual de Blender seleccionan triángulos distintos en la misma posición física subpíxel.
- Siete muestras del material Eye de Metapod son **COLORSPACE**: mismo triángulo, atlas y UV, pero el orden de filtrado y decodificación sRGB produce colores distintos.
- Una muestra adicional del Eye presenta primero una diferencia UV y después conserva una diferencia de color.
- Las otras 13 muestras coinciden con el rayo puntual dentro de 2/255; su discrepancia con el promedio histórico de seis rayos no está atribuida.

La tarea ahora es determinar la causa concreta de los dos desacuerdos de identidad, comprobar en una copia experimental qué ruta de muestreo reproduce el árbol Base Color de Blender para Eye y atribuir el pequeño desplazamiento UV. No se debe cambiar producción ni “corregir” a ciegas ningún recurso.

## 2. Evidencia de partida — no repetir

Leer completamente:
- `BRIDGE/CURRENT_CONTEXT.md`
- esta adenda y la Adenda 06 completa:
  `BRIDGE/CHATGPT_TO_DOT/INSTRUCTIONS/0005D_ADENDA_06_DIAGNOSTICO_RESIDUOS_POST_SRV.md`
- informe:
  `BRIDGE/DOT_TO_CHATGPT/REPORTS/2026-12-08_0005D_ADENDA_06_RESIDUOS_POST_SRV.md`
- datos:
  `BRIDGE/DOT_TO_CHATGPT/LOGS/2026-12-08_0005D_ADENDA_06/`
- código y manifiesto:
  `BRIDGE/DOT_TO_CHATGPT/CODE_SNAPSHOTS/2026-12-08_0005D_ADENDA_06/`
- baseline Adenda 05 y sus recibos solo cuando hagan falta para verificar el contrato SRV ya fijado.

Usar los resultados, hashes y scripts existentes. No repetir las 23 capturas, las tres réplicas completas, los controles de neutralidad ya demostrados, las consultas de capacidades, WARP ni las matrices A–F.

## 3. Preflight y guardias obligatorias

Antes de ejecutar:
1. Comprobar procesos activos, GPU/VRAM, RAM, rama, HEAD, `git status`, cambios locales, guardias del banco y posibles checkpoints.
2. No detener, matar, reiniciar ni duplicar procesos activos. Si hay una ejecución GPU en curso, esperar a que finalice su tramo y conservar el checkpoint.
3. No ejecutar capturas GPU simultáneas ni competir con otros trabajos.
4. Verificar los hashes del host, DLL experimental, shader, GLB, originales Blender, atlas, buffers y scripts frente a los recibos de Adenda 06/05.
5. Confirmar que el contrato experimental de lectura de color continúa siendo exactamente el de Adenda 05: NVIDIA GTX 1660 Ti, 900×650, `R8G8B8A8_UNORM`, MSAA 4×/Quality 0, RTV+SRV (BindFlags 40); profundidad y estados restantes iguales al baseline.
6. Si una prueba no puede aislarse sin tocar producción u originales, marcar BLOCKED y no improvisar.

## 4. Línea A — causa de la selección de triángulos (IDENTITY)

### 4.1 Puntos y candidatos fijados

**Caterpie 010, vista 180°**
- Píxel (395,124), muestra 2, posición física (395.125,124.625).
- DX11: material BodySpc, `SV_PrimitiveID=32`, RGB [238,122,71], D32 0.9956113100.
- Blender: objeto `pm0010_00_BodySkin`, cara/triángulo 984, material Body00; correspondencia única al triángulo GLB 324, RGB puntual [141,198,105].
- Delta puntual 97/255; delta contra la referencia histórica 57/255.
- El informe no demuestra todavía si el origen es cobertura, solapamiento, profundidad, orden de draw o transformación.

**Metapod 011, vista 135°**
- Píxel (547,437), muestra 0, posición física (547.375,436.625).
- DX11: material BodySpc, `SV_PrimitiveID=2531`, RGB [157,188,100], D32 0.9949653745.
- Blender: objeto `pm0011_00_Skin`, cara/triángulo 1900, material BodySpc, RGB puntual [120,151,68].
- Delta puntual 37/255; delta contra la referencia histórica 24/255.
- El material coincide, pero la cara ganadora no.

Las posiciones y los valores deben verificarse contra `Results-Public.json`; no recalcularlos desde resúmenes ni redondear las coordenadas subpíxel.

### 4.2 Primero resolver la identidad de los índices

No asumir que `SV_PrimitiveID` es un índice global del GLB o del Blender. Para cada draw:
- Registrar `DrawIndexed`: IndexCount, StartIndexLocation, BaseVertexLocation, formato y buffer de índices, instancia, mesh, primitive y material.
- Resolver el `SV_PrimitiveID` local al triplete exacto de índices/vertices consumido por ese draw.
- Obtener la correspondencia inequívoca entre esos vértices GLB y las esquinas de Blender.
- Documentar el índice local, índice global, triplete de índices y hash del buffer utilizado.
- Si no puede probarse la correspondencia, no etiquetar el triángulo con un número global.

### 4.3 Capturar y comparar la geometría realmente rasterizada

Determinar por qué DX11 y el rayo de Blender eligen superficies diferentes:
- Obtener las posiciones post-vertex-shader de los tres vértices de cada triángulo candidato, en clip space `(x,y,z,w)` y viewport space, usando la ruta menos intrusiva disponible.
- Si se requiere un shader/stream-output/captura auxiliar, trabajar en una copia aislada y demostrar que las entradas, constantes, índices, orden y estados son idénticos. Cualquier variante que cambie el color o la profundidad primarios invalida esa captura para atribución.
- Comparar también las posiciones transformadas por Blender para las mismas esquinas, con cámara, pose, visibilidad y matrices fijadas.
- Registrar precisión de transformación, clipping, viewport, scissor, winding, culling, rasterizer state, multisample state, depth-stencil state, DepthFunc, DepthWriteMask y cualquier depth bias.
- Evaluar las funciones de borde en la posición física exacta de cada muestra y aplicar la regla de cobertura documentada de D3D11 (incluida la convención top-left y la precisión subpíxel aplicable). No asumir una precisión que no esté documentada o medida.
- Calcular la profundidad que produciría cada candidato y compararla con el D32 guardado, respetando la interpolación perspectiva y el depth test real.
- En Blender, no limitarse al primer hit por objeto: enumerar las intersecciones/caras candidatas a lo largo del mismo rayo y registrar distancias/profundidades. Comprobar si hay superficies solapadas, duplicadas, coplanares o casi coincidentes.
- Comparar orden de dibujo y depth test cuando dos triángulos cubran la misma muestra.

### 4.4 Clasificación obligatoria de cada punto IDENTITY

Clasificar con evidencia como:
- `COVERAGE_EDGE_RULE`: la diferencia nace en cobertura/edge rule o precisión subpíxel.
- `TRANSFORM`: las posiciones post-VS y las de Blender ya divergen antes del rasterizado.
- `OVERLAP_DEPTH`: ambos candidatos cubren y gana uno por profundidad/precisión/DepthFunc.
- `DRAW_ORDER`: empate o solapamiento resuelto por orden/estado.
- `INDEX_MAPPING`: el ID se había interpretado con un índice de triángulo incorrecto.
- `VISIBILITY_CULLING`: clipping, winding, culling o visibilidad explica la selección.
- `UNRESOLVED`: no hay evidencia suficiente.

No concluir que el rasterizador DX11 está equivocado solo porque el rayo Blender elija otra cara. La diferencia puede ser legítima si las superficies se solapan y el estado de visibilidad/depth difiere. Debe quedar identificado qué motor está siguiendo la geometría y los estados esperados para este port.

## 5. Línea B — validar la política de filtrado sRGB del material Eye

### 5.1 Puntos exactos

Usar solo las siete muestras clasificadas COLORSPACE en Adenda 06:
- (321,269), muestra 0, triángulo Eye 92.
- (333,278), muestra 0, triángulo Eye 36.
- (328,275), muestra 1, triángulo Eye 73.
- (333,278), muestra 1, triángulo Eye 36.
- (334,278), muestra 2, triángulo Eye 36.
- (329,275), muestra 3, triángulo Eye 72.
- (329,275), muestra 2, triángulo Eye 72.

En estos siete puntos el mismo triángulo, atlas y UV ya fueron verificados. El informe indica que la vista SRGB de DX11 decodifica los texeles antes de filtrarlos, mientras que la evaluación puntual de Blender coincide dentro de ±1/255 con filtrar primero los valores codificados y decodificar después. Esto es un hallazgo medido para estos puntos, no una regla que deba imponerse a todos los materiales.

### 5.2 Experimento A/B aislado

Crear variantes experimentales de shader/SRV y recursos clonados, sin tocar producción ni los originales:
- **Ruta A — actual:** SRV `DXGI_FORMAT_R8G8B8A8_UNORM_SRGB`, filtrado lineal de muestras decodificadas por hardware.
- **Ruta B — candidata:** SRV `DXGI_FORMAT_R8G8B8A8_UNORM`, filtrado lineal de valores codificados y decodificación sRGB explícita después del filtrado, antes de los factores posteriores del material.
- Mantener idénticos bytes de textura, UV, sampler, wrap, mip, derivadas, LOD, alpha, factores de material y salida. El atlas tiene un único mip en el recibo de Adenda 06; conservar el mip 0 sin introducir un cambio adicional.
- Registrar valores FP32 antes/después de filtrado, salida de Base Color, salida RT0 y color leído. No comparar únicamente bytes finales.
- Evaluar el árbol original Base Color de Blender, incluida la imagen marcada sRGB y el grupo Eye Mapping. No sustituirlo por una aproximación ni cambiar el espacio de color del .blend.
- Comparar cada ruta con la referencia Blender en la misma UV y posición física. Reportar error por canal y por muestra; no usar promedios agregados como criterio único.
- Ejecutar tres réplicas focales por ruta solo si el preflight permite hacerlo sin competir con procesos activos. La neutralidad del camino de telemetría debe conservarse.
- Usar dos controles de no regresión ya medidos y con la misma identidad de triángulo: Caterpie (379,166) muestra 3, Body00; Metapod (315,303) muestra 3, BodySpc. No ampliar a otras vistas ni modelos.

Una ruta candidata solo se considera reproducible para Eye si coincide con Blender en las siete muestras dentro de 1/255 por canal en Base Color y RT0, y los controles no sufren una regresión superior a 1/255. Si no se alcanza, registrar el resultado y no ajustar filtros/UV para forzar coincidencia.

No cambiar el sampler global, no alterar el formato de texturas en disco, no recomprimir/reexportar atlas y no integrar ninguna variante.

## 6. Línea C — atribuir el desplazamiento UV puntual de Eye

Punto único:
- Metapod (322,290), muestra 1, triángulo Eye 27.
- UV efectiva fuente Blender: aproximadamente (0.2104527552, -0.7926294929).
- UV capturada en DX11: aproximadamente (0.2108845711, -0.7927023172).
- Error máximo informado: 0.0004318159.
- Evaluar Blender con UV de GPU redujo 6/255; permaneció una diferencia de 8/255 con UV idénticas.

Determinar dónde aparece el desplazamiento:
- Comparar UV de cada esquina Blender y GLB, incluida la transformación V y el mapping original Eye (Scale [2,1,1], Location [1.5,0,0], operación PINGPONG en X).
- Comparar interpolación perspectiva a partir de las posiciones y barycentrics equivalentes.
- Separar error de exportación/corner attribute, interpolación de vértices, precisión de rasterización, transformación del nodo Mapping y lectura del interpolante PS.
- Registrar UV cruda, UV tras Mapping, UV interpolada y UV que llega al muestreador.
- No modificar ni corregir UV; solo atribuir.

## 7. Línea D — reconciliación opcional del promedio histórico

Las 13 muestras UNRESOLVED de Adenda 06 coinciden con el rayo puntual dentro de 2/255, pero no se reprodujo individualmente el promedio histórico de seis rayos.

Solo si el código/recibo original de Adenda 05 contiene las seis posiciones y pesos exactos:
- reconstruir esos seis rayos para las 13 muestras;
- registrar por rayo objeto, cara, material, UV y Base Color;
- calcular el promedio exactamente como lo hacía el procedimiento histórico;
- comprobar si reproduce la referencia antigua.

Si las seis posiciones/pesos exactos no están disponibles, no inventar offsets ni generar un promedio parecido. Marcar la referencia histórica como NO REPRODUCIBLE con la evidencia que falta. Esta línea es secundaria y no debe bloquear A, B o C.

## 8. Instrumentación, neutralidad y no regresión

- Solo banco experimental y copias aisladas.
- Reutilizar la neutralidad ya demostrada en Adenda 06; no repetir la matriz completa de 384 comprobaciones.
- Para cualquier nueva instrumentación o shader experimental, comprobar en los puntos afectados que color RGBA8 y D32 primarios coinciden byte a byte con la variante de control en tres réplicas. Si no, invalidar la medición.
- No modificar producción, EXE principal, renderer/DLL de producción, modelos originales, GLB original, texturas, UV, materiales originales, esqueletos ni animaciones.
- No modificar el contrato MSAA/SRV validado en Adenda 05, salvo las dos vistas SRV de textura A/B de la Línea B en recursos clonados. No repetir WARP ni consultas de capacidades.
- No cambiar depth, cámara, pose, geometría, índice buffer, draw order, filtros globales, sampler global, LOD global ni resolución para mejorar el resultado.
- No minimizar triángulos, no retirar primitivas, no crear máscaras de índices y no ampliar el catálogo.
- No trabajar en Krabby 098, Venomoth, Koffing ni Ruta B. Krabby queda completamente fuera: no leer, ejecutar, resumir, publicar ni incorporar sus pruebas privadas.
- No interrumpir procesos activos.

## 9. Entrega y cierre

Publicar en `main`, sin sobrescribir material histórico:
- Informe: `BRIDGE/DOT_TO_CHATGPT/REPORTS/2026-12-08_0005D_ADENDA_07_RASTERIZACION_COLORSPACE.md`
- Logs: `BRIDGE/DOT_TO_CHATGPT/LOGS/2026-12-08_0005D_ADENDA_07/`
- Código propio y reproducción: `BRIDGE/DOT_TO_CHATGPT/CODE_SNAPSHOTS/2026-12-08_0005D_ADENDA_07/`

Incluir:
- resultados por punto/muestra y por ruta A/B;
- mapeo probado de PrimitiveID a triplete de índices;
- posiciones post-VS/clip/viewport y estados relevantes;
- edge functions, cobertura, profundidad, hits Blender y orden de draw;
- evidencia del árbol Eye y del orden sRGB;
- UV por esquina, UV tras Mapping y UV interpolada;
- controles de no regresión;
- scripts de reproducción, recibos de preflight, hashes SHA-256 y verificador público.
No publicar ROMs, binarios originales, modelos, atlas ni recursos protegidos. Mantener fuera del puente cualquier dato privado o de modelos excluidos.

Actualizar `BRIDGE/CURRENT_CONTEXT.md` solo después de comprobar el commit y verificar los archivos publicados byte por byte. Registrar qué líneas quedaron PASS, PARTIAL, BLOCKED o UNRESOLVED. No marcar 0005D como completada ni aprobar modelos por el mero éxito de una variante.

## 10. Criterio de cierre

- **Línea A:** la causa de selección para ambos puntos IDENTITY queda identificada con geometría, cobertura, profundidad y draw order verificables, o se documenta exactamente qué dato falta.
- **Línea B:** se demuestra si una de las dos rutas sRGB reproduce el árbol original Eye de Blender en los siete puntos y controles, o se descarta la hipótesis con mediciones.
- **Línea C:** el desplazamiento UV de (322,290) m1 queda atribuido a una etapa concreta o marcado UNRESOLVED.
- **Línea D:** opcional; se cierra solo si la receta histórica exacta puede reconstruirse.
- Ningún cambio se integra en producción. La auditoría 0005D permanece abierta hasta que las vistas/materiales y regresiones estén validados de forma independiente.

La finalidad de esta adenda es dejar de inferir causas por el color final: demostrar si el problema nace en la selección geométrica, en la interpolación UV o en el orden de filtrado/decodificación del material.
