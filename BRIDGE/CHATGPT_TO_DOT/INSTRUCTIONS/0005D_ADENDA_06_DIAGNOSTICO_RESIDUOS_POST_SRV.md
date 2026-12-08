# 0005D Adenda 06 — Diagnóstico de residuos después de MSAA color SRV

**Fecha:** 2026-12-08  
**Rama:** main  
**Alcance:** Caterpie 010, vista 180°; Metapod 011, vista 135°.  
**Baseline:** Adenda 05, commit `97437be2280d3277c7cae542bdb1c77c92d3a9f4`.  
**Propósito:** atribuir las diferencias de color que permanecen después de habilitar `D3D11_BIND_SHADER_RESOURCE` en la superficie MSAA de color. Esta adenda no propone otro ajuste visual ni aprueba el flag para producción.

## 1. Objetivo

La Adenda 05 ya demostró que, en el banco experimental NVIDIA, crear la superficie MSAA de color con `RENDER_TARGET | SHADER_RESOURCE` cambia las lecturas por muestra y mejora mucho la coincidencia con Blender. WARP admitió el mismo contrato 4× y las mismas posiciones, pero no cambió sus valores al habilitar SRV. Esto acota la divergencia a la ruta de implementación probada; no demuestra un defecto del driver.

La mejora no cierra todos los residuos:
- Caterpie 010, 180°: máximo restante 57/255; 99,992–99,994 % de muestras dentro de 2/255.
- Metapod 011, 135°: máximo restante 24/255; 99,766–99,819 % dentro de 2/255. La imagen resuelta empeoró ligeramente: 99,882039 % → 99,877587 %, y los píxeles resueltos >2 aumentaron de 53 a 55.

La tarea ahora es localizar **la primera etapa exacta** en la que DX11 y la referencia Blender divergen para los residuos prioritarios. No asumir que todos proceden del mismo fallo ni que siguen siendo un problema MSAA.

## 2. Fuentes que deben leerse antes de trabajar

Leer completamente:
- `BRIDGE/CURRENT_CONTEXT.md`
- esta Adenda 06
- `BRIDGE/CHATGPT_TO_DOT/INSTRUCTIONS/0005D_ADENDA_04_PRIORIDAD_MSAA_Y_DIAGNOSTICO_TEXTURAS.md`
- `BRIDGE/CHATGPT_TO_DOT/INSTRUCTIONS/0005D_ADENDA_05_CAPACIDADES_FORMATO_Y_CONTROL_WARP.md`
- Informe Adenda 05: `BRIDGE/DOT_TO_CHATGPT/REPORTS/2026-12-08_0005D_ADENDA_05_CAPACIDADES_Y_WARP.md`
- `LOGS/2026-12-08_0005D_ADENDA_05/Views-Metrics.json`
- `LOGS/2026-12-08_0005D_ADENDA_05/Views-Receipts.json`
- `LOGS/2026-12-08_0005D_ADENDA_05/Nvidia-Fixed-010.json`
- `CODE_SNAPSHOTS/2026-12-08_0005D_ADENDA_05/MANIFEST.json`
- scripts de las Adendas 03 y 05 relacionados con lectura por muestra, referencias Blender, textura y verificación.

El commit de baseline de la Adenda 05 es `97437be2280d3277c7cae542bdb1c77c92d3a9f4`. No repetir sus 12 controles WARP, consultas de capacidades, tres réplicas de vistas ni matrices completas. Reutilizar esos datos y sus hashes.

## 3. Preflight y guardias

Antes de cualquier ejecución:
1. Comprobar procesos activos, GPU, RAM, VRAM, rama, HEAD, `git status`, cambios locales y guardias del banco.
2. No interrumpir, matar, reiniciar ni duplicar procesos activos. Si hay una ejecución GPU activa, esperar a que termine su tramo y conservar el checkpoint.
3. No ejecutar capturas GPU simultáneas ni competir con otros trabajos.
4. Verificar los hashes del host, DLL de auditoría, shaders, GLB, fuentes Blender, atlas y scripts frente a los recibos fijados en Adenda 05.
5. Confirmar que el contrato experimental de color es exactamente el mismo que el de Adenda 05: color `R8G8B8A8_UNORM`, 900×650, MSAA 4×, Quality 0, bind 40 decimal (`RENDER_TARGET | SHADER_RESOURCE`); depth idéntico al baseline.
6. Si el banco no puede reproducirse sin tocar producción o recursos originales, declarar BLOCKED. No improvisar un port ni modificar producción.

## 4. Puntos prioritarios ya localizados

Los valores siguientes proceden de `Views-Metrics.json` y son comparaciones por muestra, no promedios de píxel. Las coordenadas son píxeles desde arriba a la izquierda. Los valores RGB se expresan como UNORM8; `Δ` es el máximo error absoluto entre canales.

Posiciones físicas MSAA verificadas en Adenda 05:
- Muestra 0: (-0.125, -0.375)
- Muestra 1: ( 0.375, -0.125)
- Muestra 2: (-0.375,  0.125)
- Muestra 3: ( 0.125,  0.375)

### 4.1 Caterpie 010 — vista 180°

Prioridad 1:
- Muestra 2, píxel (395,124): DX11 después SRV [238,122,71], Blender [181,177,95], Δ=57; profundidad 0.9956113100. Las cuatro muestras son opacas y el parche 3×3 tiene cobertura completa.
- Muestra 3, píxel (379,166): DX11 [123,131,78], Blender [151,152,93], Δ=28; profundidad 0.9952097535. Opaco y parche 3×3 completo.
- Muestra 1, píxel (449,190): DX11 [109,146,86], Blender [121,166,93], Δ=20; profundidad 0.9949257374. Opaco y parche 3×3 completo.

Puntos secundarios que comparten zona:
- Muestra 0, (379,166): [207,198,125] frente a [216,205,130], Δ=9.
- Muestra 1, (379,166): [65,86,46] frente a [71,90,49], Δ=6.
- Muestra 0, (380,167): [138,192,102] frente a [131,183,97], Δ=9.
- Muestra 2, (380,167): [104,144,76] frente a [103,140,75], Δ=4.
- Muestra 3, (380,167): [141,198,105] frente a [139,195,103], Δ=3.

Puntos de cobertura ambigua, separar de la atribución interior:
- Muestra 0, (426,422), Δ=3; `all_samples_opaque=false`, parche 3×3 incompleto.
- Muestra 2, (496,322), Δ=5; cobertura ambigua.
- Muestra 3, (496,322), Δ=7; cobertura ambigua.

No usar los puntos ambiguos para explicar los residuos interiores hasta clasificarlos aparte.

### 4.2 Metapod 011 — vista 135°

Prioridad 1:
- Muestra 0, (547,437): DX11 después SRV [157,188,100], Blender [134,164,80], Δ=24; profundidad 0.9949653745. Opaco y parche 3×3 completo.
- Muestra 1, (322,290): DX11 después SRV [149,168,114], Blender [141,163,99], Δ=15; profundidad 0.9956708550. Este punto empeoró de Δ=9 a Δ=15.
- Muestra 0, (321,269): DX11 después SRV [129,147,95], Blender [123,144,81], Δ=14; antes Δ=32.
- Muestra 0, (333,278): DX11 [127,147,92], Blender [121,144,78], Δ=14; antes Δ=54.

Grupo espacial que debe comprobarse como posible causa común, sin asumir que comparte material:
- Muestra 1, (328,275): [130,148,100] frente a [125,145,86], Δ=14; antes Δ=45.
- Muestra 1, (333,278): [131,150,96] frente a [124,146,82], Δ=14; antes Δ=50.
- Muestra 2, (334,278): [148,164,118] frente a [142,161,106], Δ=12; antes Δ=27.
- Muestra 2, (329,275): [141,158,111] frente a [136,155,100], Δ=11; antes Δ=21.
- Muestra 3, (329,275): [138,155,108] frente a [133,153,96], Δ=12; antes Δ=17.

Otros residuos interiores:
- Muestra 2, (372,451): [114,143,57] frente a [125,154,68], Δ=11.
- Muestra 3, (315,303): [179,213,114] frente a [167,199,103], Δ=14.

Cobertura ambigua, clasificar aparte:
- Muestra 3, (354,433): Δ=12; aunque la muestra es opaca, el parche 3×3 no tiene cobertura completa.

## 5. Método de atribución — no cambiar parámetros para corregir

### Fase A: reproducción mínima y selección de puntos
- Reutilizar los buffers y referencias ya publicados. No regenerar vistas completas si no hace falta.
- Reproducir primero los tres residuos prioritarios de cada especie y el grupo espacial de Metapod.
- Confirmar tres réplicas idénticas solo para las condiciones focales necesarias.
- Mantener la lectura de color MSAA pre-resolve con el contrato SRV experimental ya fijado. No volver a comparar RT-only y RT+SRV en toda la vista.
- Confirmar que la referencia Blender de cada muestra corresponde al mismo offset físico de la tabla anterior. No comparar una muestra DX11 con el promedio de seis rayos, con el centro del píxel ni con una muestra distinta.

### Fase B: identidad del fragmento ganador
En cada punto y muestra, obtener la identidad del fragmento que produjo el color **en el mismo draw y la misma invocación del pixel shader**:
- draw/epoch y orden real;
- mesh, primitive, programa/shader y material;
- primitive/triangle ID real de la invocación;
- depth y cobertura;
- barycentrics/interpolantes efectivos si el host puede exponerlos.

No atribuir el color a un ID obtenido de un pase separado. Las auditorías 0005B y 0005D ya demostraron que la identidad observada puede cambiar entre pases aun con profundidad idéntica. Si se usa MRT/UAV como canal lateral, debe ser en el mismo draw/invocación y demostrar que el color primario no cambia. Si la instrumentación altera el resultado primario, invalidar esa captura y no usarla para atribución.

### Fase C: UV y muestreo de textura
Para el fragmento ganador, registrar sin alterar el shader de color:
- UV efectivas por canal UV usado (TEXCOORD_0/1 si existen);
- interpolación perspectiva y barycentrics;
- `ddx/ddy` de UV, derivadas y LOD efectivo;
- SRV real, textura asignada, dimensiones, formato, mip count y espacio sRGB/lineal;
- sampler real: filtros min/mag/mip, addressing U/V/W, anisotropía y bias;
- mip elegido, footprint y coordenadas de los texeles que participan;
- RGBA de texeles, valores decodificados y resultado de la muestra de textura.

No inferir UV/triángulo real únicamente con el ajuste CPU aproximado de `point_0005d.py`: ese script declara que no reproduce snapping subpíxel ni regla exacta de rasterización. Puede servir para seleccionar candidatos, no como prueba final del fragmento GPU.

### Fase D: material y salida del shader
Separar y registrar:
1. salida de la muestra de textura;
2. color base tras factores del material y vertex color, si se usan;
3. contribución de normales/iluminación/emisión u otros términos del shader;
4. color final escrito por el pixel shader;
5. formato/vista del render target y conversión sRGB/UNORM aplicada al escribir;
6. valor que lee el lector MSAA validado.

La meta es localizar la primera etapa donde la cadena DX11 deja de coincidir con la cadena Blender equivalente. No llamar “textura incorrecta” a una diferencia que aparece después del muestreo.

### Fase E: referencia Blender equivalente
- Usar el `.blend` original de solo lectura y las referencias por muestra fijadas.
- Para cada punto nuevo, obtener un rayo Blender directo en la coordenada subpíxel exacta y en el mismo offset físico, con cámara/pose/visibilidad ya fijadas.
- Registrar objeto, cara/polígono, triángulo de loop, material, barycentrics, UV y nodos/imagen de textura.
- No usar un promedio de muestras, Cycles jitter ni el centro del píxel como sustituto del rayo equivalente.
- Si no puede obtenerse una referencia de rayo realmente equivalente, marcar esa comparación como NO COMPARABLE y no asignar causa.

### Fase F: localizar la primera divergencia
Para cada punto, producir una tabla de etapas DX11 ↔ Blender:
- fragmento/triángulo ganador;
- material;
- barycentrics;
- UV;
- derivadas/LOD;
- texeles/footprint;
- muestra de textura;
- factores de material/vertex color;
- iluminación/shader;
- salida final;
- escritura/lectura MSAA.

Clasificar cada residuo como:
- **IDENTITY:** distinto fragmento, cara, material o cobertura;
- **UV:** primera diferencia en UV/interpolación;
- **SAMPLING:** UV igual pero mip/footprint/texeles/filtro difieren;
- **COLORSPACE:** diferencia en decodificación o conversión sRGB/lineal;
- **MATERIAL:** diferencia en factores, vertex color o asignación de textura;
- **SHADER/LIGHTING:** la muestra de textura coincide pero la salida del shader difiere;
- **OUTPUT/RT:** salida del shader coincide pero escritura/lectura de superficie difiere;
- **UNRESOLVED:** evidencia insuficiente.

Una misma causa solo puede agrupar puntos si hay evidencia común (mismo material/programa y misma primera etapa divergente), no por proximidad visual solamente.

## 6. Instrumentación y controles de no regresión

- Trabajar únicamente en copias aisladas del banco.
- No cambiar UV, sampler, filtro, mip/LOD, shader de producción, texturas, materiales, profundidad, geometría, MSAA ni flags durante la fase de atribución.
- La instrumentación debe ser observacional. Si necesita una variante de shader, mantener idéntica la ruta de cálculo de color y escribir telemetría por canal lateral.
- Comparar el color primario de la variante instrumentada con la variante no instrumentada en los mismos puntos. Exigir igualdad byte a byte en tres réplicas; si no se cumple, la instrumentación no es válida para atribuir esos puntos.
- No cambiar de adaptador ni repetir WARP; Adenda 05 ya cerró ese control.
- No repetir consultas de capacidades, las 12 pruebas WARP, las tres réplicas completas de vistas ni la matriz A–F de Adenda 03.
- No modificar ni reemplazar el shader de color para “probar” filtros o correcciones. Primero localizar la divergencia.

## 7. Alcance y restricciones invariables

- Solo Caterpie 010 y Metapod 011, en las dos vistas y puntos enumerados.
- Krabby 098 queda completamente fuera: no leer, ejecutar, resumir, publicar ni incorporar sus pruebas privadas.
- Venomoth sigue aparcado.
- No tocar Koffing ni Ruta B.
- No modificar producción, EXE principal, renderer/DLL de producción, originales Blender/GLB, geometría, normales, UV, texturas, materiales, esqueletos ni animaciones.
- No ampliar el catálogo ni empezar los 151/1.025 modelos.
- No minimizar triángulos, no delta debugging y no retirar primitivas.
- No cambiar filtros, sampler, sRGB, LOD, UV ni profundidad como solución.
- No interrumpir procesos activos.
- No publicar ROMs, binarios del juego original, recursos protegidos ni datos privados de Krabby.

## 8. Entrega

Publicar en `main`, sin sobrescribir material histórico:
- Informe: `BRIDGE/DOT_TO_CHATGPT/REPORTS/2026-12-08_0005D_ADENDA_06_RESIDUOS_POST_SRV.md`
- Logs: `BRIDGE/DOT_TO_CHATGPT/LOGS/2026-12-08_0005D_ADENDA_06/`
- Código propio de instrumentación/reproducción: `BRIDGE/DOT_TO_CHATGPT/CODE_SNAPSHOTS/2026-12-08_0005D_ADENDA_06/`

Incluir:
- tabla de cada punto y muestra;
- recibos completos de la instrumentación y del preflight;
- comparación Blender de rayo equivalente;
- fragmento ganador capturado en el mismo draw;
- UV, derivadas, LOD, sampler, texeles y resultados de cada etapa que se hayan podido observar;
- comparación de color instrumentado/no instrumentado;
- clasificación IDENTIY/UV/SAMPLING/COLORSPACE/MATERIAL/SHADER-LIGHTING/OUTPUT-RT/UNRESOLVED;
- scripts de reproducción;
- manifiesto SHA-256 y verificador público.

Actualizar `BRIDGE/CURRENT_CONTEXT.md` solo después de comprobar el commit y verificar los archivos publicados byte por byte.

Estados permitidos: PASS para una atribución concreta con evidencia reproducible, PARTIAL si solo se localiza parte de la cadena, BLOCKED si la instrumentación altera el color o no puede obtenerse una referencia equivalente. Ningún estado aprueba el modelo ni autoriza integración en producción.

## 9. Criterio de cierre

La adenda se considera terminada cuando:
1. Los residuos prioritarios de Caterpie y Metapod tienen una primera etapa divergente identificada o quedan explícitamente UNRESOLVED con el bloqueo documentado.
2. La comparación Blender/DX11 usa la misma muestra física y no mezcla muestras puntuales con promedios.
3. La identidad del fragmento procede del mismo draw/invocación que produce el color.
4. Se demuestra que la instrumentación no modifica el color primario.
5. No se ha modificado producción ni ningún original.

La auditoría 0005D permanece abierta. 0005C sigue siendo la última auditoría completada. La mejora experimental de Adenda 05 no está aprobada para producción.
