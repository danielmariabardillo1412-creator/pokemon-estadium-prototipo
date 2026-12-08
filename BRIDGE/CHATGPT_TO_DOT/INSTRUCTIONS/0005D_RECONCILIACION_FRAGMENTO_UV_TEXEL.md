# Instrucción 0005D — Reconciliación del fragmento ganador, UV y texel

**Fecha:** 2026-12-08  
**Dirigido a:** Dot  
**Repositorio puente:** danielmariabardillo1412-creator/pokemon-estadium-prototipo  
**Rama obligatoria del puente:** main  
**Commit base verificado:** 41a7d8668549d312d1f70d71905035dab78d52a2  
**Última auditoría completada:** 0005C  
**Alcance exclusivo:** Caterpie (DEX 010), Metapod (DEX 011) y Krabby (DEX 098).  
**Prioridad:** resolver tres puntos focales concretos. No repetir las auditorías 0005, 0005B o 0005C completas.

---

## 0. Encargo y autorización

El usuario autoriza esta tanda 0005D y el uso del repositorio puente para que ChatGPT y Dot intercambien instrucciones, resultados y revisiones.

El objetivo no es modificar modelos ni integrar un candidato. Es cerrar la atribución técnica de tres discrepancias con pruebas repetibles y trazabilidad suficiente para una revisión independiente.

La autorización cubre únicamente:

- investigación en copias/directorios aislados de auditoría;
- compilación de binarios experimentales de auditoría, siempre fuera de producción;
- scripts y fixtures propios de auditoría;
- telemetría numérica saneada, hashes, manifiestos y comparativas derivadas que puedan publicarse sin redistribuir recursos protegidos;
- publicación de esos materiales en las carpetas 0005D del repositorio puente, rama main.

**No autoriza** cambios en el renderer o ejecutable de producción, integración, cambios en modelos/materiales/texturas originales, modificación de Koffing o Ruta B, ampliación del catálogo ni publicación de ROMs, modelos, texturas, DLL/EXE del juego, planos de píxeles reconstruibles o recursos protegidos.

Si una prueba exige alterar producción, detenerla y explicar el bloqueo. No detener, reiniciar, suspender ni interrumpir procesos activos. No asumir que una ruta local, rama o estado documentado anteriormente sigue vigente: verificarlo.

Ningún Pokémon queda aprobado por esta instrucción. No se busca alcanzar un porcentaje a cualquier precio; se busca identificar qué fragmento produce cada resultado y por qué.

---

## 1. Sincronización y lectura obligatoria

1. Sincroniza el repositorio puente desde main. El HEAD conocido es 41a7d8668549d312d1f70d71905035dab78d52a2. Si main ha avanzado, registra el nuevo SHA y revisa el diff. No fuerces el repositorio hacia atrás ni sobrescribas trabajo ajeno.
2. Lee README.md, BRIDGE/README.md y BRIDGE/CURRENT_CONTEXT.md.
3. Lee esta instrucción 0005D.
4. Lee el informe completo 0005C:
   BRIDGE/DOT_TO_CHATGPT/REPORTS/2026-12-08_0005C_TRIANGULOS_Y_BODY00.md
5. Lee, sin modificarlos:
   - LOGS/2026-12-08_0005C/Resultados.json
   - LOGS/2026-12-08_0005C/Body00At47-Results.json
   - LOGS/2026-12-08_0005C/Krabby47-Body00.json
   - LOGS/2026-12-08_0005C/Index-010.json
   - LOGS/2026-12-08_0005C/Index-011.json
   - LOGS/2026-12-08_0005C/Metrics-010.json
   - LOGS/2026-12-08_0005C/Metrics-011.json
   - LOGS/2026-12-08_0005C/Metrics-098.json
   - LOGS/2026-12-08_0005C/Loci.json
   - CODE_SNAPSHOTS/2026-12-08_0005C/REPRODUCIR.md
   - CODE_SNAPSHOTS/2026-12-08_0005C/index_omission.py
   - CODE_SNAPSHOTS/2026-12-08_0005C/probe47.py
   - CODE_SNAPSHOTS/2026-12-08_0005C/verify_0005c.py
6. Revisa las evidencias pertinentes de 0005B:
   - REPORTS/2026-12-08_0005B_CONTROL_MISMA_DLL_Y_MRT.md
   - LOGS/2026-12-08_0005B/MrtResults.json
   - LOGS/2026-12-08_0005B/FocalResults.json
   - CODE_SNAPSHOTS/2026-12-08_0005B/focal_probe.py
   - CODE_SNAPSHOTS/2026-12-08_0005B/mrt_probe.py
   - CODE_SNAPSHOTS/2026-12-08_0005B/same_binary_probe.py
7. Consulta las referencias de 0004 necesarias para verificar la configuración MSAA y las posiciones reales de muestra. No repitas 0004 entero.
8. Usa los originales locales exactos y los recibos de las ejecuciones que generaron los datos. El puente no contiene los modelos, texturas, EXR ni buffers completos.

No copies los datos de memoria ni reconstruyas entradas ausentes a partir de capturas. Si una fuente local no existe o no coincide su hash, informa de ello y no la sustituyas por otra parecida.

---

## 2. Estado de partida: hechos que deben conservarse

### 2.1 Caterpie 010 — 180°, píxel (430,396), muestra 3

En 0005C, el control sin cambios en el pixel shader produjo:

- Full: RGBA [204,198,120,255].
- Profundidad: 0.9951275587081909.
- Split del triángulo 98: mismo color y profundidad que Full.
- Cut del triángulo 98: RGBA [247,228,142,255], profundidad 0.9953144192695618.
- Cut del triángulo 108: mismo color y profundidad que Full.
- Programa del material candidato: 6, BodyVco01.

Esto hace que el triángulo 98 sea el candidato causal del resultado observado en ese control de rangos; el 108 no lo es en esa prueba. La prueba tuvo una sola ejecución por rango y el propio JSON dice que la evidencia es limitada hasta repetirla.

En 0005B, la lectura MRT/focal informó para esa muestra triángulo 98, programa 6 y color [79,113,59], mientras que el control no instrumentado daba [204,198,120]. El registro marca que el contexto de muestra no permaneció inalterado. No tratar el color MRT como si fuera el color original del fragmento sin demostrar neutralidad.

### 2.2 Metapod 011 — 135°, píxel (322,288), muestra 2

En 0005C:

- Full: RGBA [211,219,197,255].
- Profundidad: 0.9956979155540466.
- Split del triángulo 148: conserva el color y profundidad Full.
- Cut del triángulo 148: RGBA [181,215,118,255], profundidad 0.9959545135498047.
- Cut del triángulo 76: conserva el color y profundidad Full.
- Programa observado en el control de rangos: 2, Eye.

En 0005B, la lectura MRT/focal asignó a una muestra el triángulo 148 y color [123,150,66], frente al control no instrumentado [211,219,197]. El registro tampoco conserva el mismo contexto de muestra. No declarar que ese MRT es el color original de la salida sin validar el efecto de instrumentación.

### 2.3 Krabby 098 — 47°, píxel (436,332), muestra 2

En 0005C, el punto pertenece a los 19 residuos focales de Body00:

- Población focal de Body00At47-Results.json: 19 puntos, no 2.307. 2.307 es la población comparable nominal de la vista.
- Triángulo de la telemetría focal: 7.
- Programa de la telemetría focal: 1, Body00.
- UV DX11 registrada: aproximadamente (0.4312355518, 0.6342414021).
- Profundidad: 0.9951189160346985.
- RGBA DX11 en las cuatro lecturas A/B: [229,229,229,255].
- Referencia RGB registrada: [231,221,215].
- Diferencia máxima: 14/255.
- La fila es repetible y conserva el mismo triángulo/UV entre las cuatro lecturas.

La columna nominal del pase ID separado informa triángulo 7 y adjacent_programs [2,1,1,1], mientras que la telemetría focal simultánea informa programa 1 y triángulo 7. El pase ID separado no debe imponerse como identidad del fragmento de color.

El resultado agregado de 0005C para los 19 puntos es 18/19 dentro de ±2 con el perfil encoded, pero esta cifra no aprueba toda la vista ni resuelve el punto del triángulo 7.

### 2.4 Interpretación obligatoria

- El resultado MRT puede cambiar el contexto de muestra y el color. No usarlo como verdad de referencia sin prueba de neutralidad.
- Un pase de IDs separado puede seleccionar otro triángulo, especialmente con empates de profundidad. No equivale automáticamente al fragmento que produjo RGB.
- Un ensayo de omisión identifica una dependencia causal del resultado, pero por sí solo no prueba toda la identidad del fragmento ganador. Hay que contrastar Full, Split, Candidate-only y Cut con color y profundidad.
- Las pruebas de profundidad LESS/LESS_EQUAL de 0005C no autorizan un cambio global. El candidato global de profundidad fue descartado.
- No asumir que las DLL de 0005B y 0005C son iguales. Sus hashes y fuentes difieren. Antes de atribuir la discrepancia a la instrumentación, comparar explícitamente los pines de host, DLL, shader, textura, sampler, SRV, draw state y configuración de muestra.

---

# FASE A — Caterpie y Metapod: atribución estable del fragmento de color

## 3. Objetivo

Resolver, en los dos puntos focales, por qué la lectura instrumentada de 0005B da un color diferente al control de color de 0005C, aun cuando los ensayos identifican los triángulos candidatos 98 y 148.

No se permite concluir que el color distinto se debe a UV, filtrado, profundidad o geometría sin una prueba que lo separe de las demás variables.

## 4. Preflight y comparación de las ejecuciones 0005B/0005C

Antes de compilar:

1. Compara los recibos y hashes de 0005B y 0005C para host, fuente de host, DLL, fuente de DLL, shader compilado, textura/map header, GLB, Blender, readback y configuración de render.
2. Compara por punto: SampleDesc, sample index, depth state, raster state, draw order, index buffer, firstIndex, indexCount, baseVertex, material/program, SRV, sampler, formato de textura y cualquier constante auxiliar.
3. Identifica exactamente qué cambió entre el color de 0005B y el de 0005C.
4. No atribuyas el cambio al MRT hasta aislar si también cambió el binario, el shader, el host, el draw range, la evaluación por muestra o el estado de recursos.

El informe debe contener una tabla de diferencias de pines/estado. Un hash diferente no es por sí mismo la explicación: hay que identificar qué diferencia funcional puede producir el cambio.

## 5. Nueva prueba de rangos, repetible y con el pixel shader original

Para cada Pokémon usa un directorio de auditoría nuevo y una DLL de auditoría fija por especie. No recompiles entre los modos de una misma serie.

Puntos:

- Caterpie: 180°, (430,396), muestra 3; candidatos 98 y 108.
- Metapod: 135°, (322,288), muestra 2; candidatos 148 y 76.

Por punto, ejecuta al menos tres réplicas independientes de cada modo, en orden alternado para reducir sesgos de orden:

1. Full: draw original completo.
2. Split: dividir el rango antes, candidato y después sin omitir índices.
3. Candidate-only: dibujar solo los tres índices del candidato, con el mismo shader y estados.
4. Cut: draw completo excepto los tres índices del candidato.
5. Control de rango del triángulo alternativo (108 para Caterpie; 76 para Metapod), con sus correspondientes split/candidate-only/cut.

Registra en cada ejecución:

- SHA de la DLL, host, shader, fuente y recursos;
- etiqueta, yaw, pixel, sample index y timestamp;
- DrawIndexed original y cada rango efectivo: firstIndex, indexCount, baseVertex, formato y hash del index buffer;
- programa/material y binding;
- profundidad por muestra, color RGBA y cobertura;
- estado depth/stencil, rasterizer, culling, viewport, scissor y MSAA;
- orden real de ejecución de los rangos;
- resultado de cada repetición.

El split debe cubrir exactamente el rango original: sin índices perdidos, duplicados ni cambio de baseVertex. Demuéstralo con un verificador.

### 5.1 Criterio para atribuir el fragmento ganador

No basta con que Cut cambie el color. Contrasta:

- Full frente a Split: deben coincidir exactamente en RGBA, profundidad y cobertura para que el split sea un control válido.
- Candidate-only frente a Full: compara RGBA y profundidad de la muestra.
- Cut frente a Full: registra el fragmento que pasa a verse, su profundidad y su color.
- Triángulo alternativo: demuestra si tiene o no contribución en ese punto.

Si Candidate-only reproduce el RGBA y profundidad de Full y Cut revela un fragmento distinto, la atribución al candidato queda respaldada para esa muestra. Si no coincide, investiga el solapamiento/orden y no declares un ganador único.

Si las tres réplicas de un modo no son idénticas, amplía a cinco y documenta la no determinación. No promedies colores distintos ni escondas la variabilidad.

## 6. UV y evaluación del material sin asumir que MRT es neutro

Para cada fragmento que quede atribuido:

1. Recupera los vértices e índices originales del triángulo exacto.
2. Usa la matriz/cámara real de esa ejecución y la posición física real de la muestra MSAA correspondiente.
3. Reconstruye en CPU las coordenadas de pantalla, barycentrics y UV con interpolación perspectiva correcta.
4. Registra tanto UV interpolada lineal como UV perspectiva solo si sirven para demostrar la diferencia; identifica cuál corresponde al contrato de rasterización DX11.
5. Compara la reconstrucción con las UV publicadas por MRT/focal en 0005B y 0005C. La UV instrumentada es una observación diagnóstica, no la referencia, hasta demostrar que coincide con la reconstrucción independiente.
6. Registra el error numérico de la reconstrucción y los datos usados; no inventes una tolerancia para forzar coincidencia.
7. Registra textura realmente enlazada, dimensiones, formato/SRV, sampler completo, mip/LOD, gradientes si se pueden medir, coordenada texel, texeles participantes y pesos de filtrado.
8. Separa el valor de textura leído del resultado final del pixel shader.

Si necesitas instrumentar el pixel shader para observar UV/texel, crea un modo diagnóstico separado y demuestra A/B su neutralidad. Compara su RGB, profundidad y cobertura con el modo original. Si cambia cualquiera de ellos, marca la instrumentación como no neutra y no uses su color para atribuir el resultado original.

No añadas render targets extra ni cambies el pixel shader en el control Full. No declares que una UV instrumentada corresponde al fragmento original solo porque su profundidad sea parecida.

### Resultado esperado de Fase A

Para cada punto, una conclusión verificable que distinga:

- fragmento ganador atribuido o todavía ambiguo;
- si la divergencia 0005B/0005C procede del cambio de binario/estado o de la instrumentación;
- UV reconstruida y su validación;
- texel/filtrado y evaluación de material;
- explicación demostrada o bloqueo concreto.

---

# FASE B — Krabby Body00: residuo del triángulo 7 a 47°

## 7. Objetivo

Resolver únicamente el punto (436,332), muestra 2, yaw 47°, del triángulo 7 de Krabby. No repetir el barrido completo de 2.307 muestras ni volver a ejecutar toda la auditoría 0005C.

## 8. UV de Blender frente a UV DX11

1. Abre el archivo Blender original verificado y los datos exactos de geometría/índices que corresponden al GLB usado en 0005C.
2. Localiza el triángulo 7 y confirma que la numeración coincide con la del draw/index buffer. Documenta cualquier offset entre índice de primitive, índice de triángulo y SV_PrimitiveID local al draw.
3. Reconstruye la posición de muestra física y la UV de Blender para el mismo punto de superficie, muestra 2.
4. No uses la UV del pase ID separado como referencia.
5. Compara la UV Blender con (0.4312355518, 0.6342414021) de la telemetría DX11.
6. Publica el delta U/V, el método de interpolación, barycentrics, coordenadas de pantalla, posición de muestra y transformación usada.

Si la UV de Blender no se puede obtener del archivo original con certeza, informa exactamente qué dato falta. No estimes la UV desde una captura.

## 9. Texel y color de Body00

Con el binding real de esa ejecución, registra:

- textura/atlas realmente enlazado y hash local;
- tamaño y formato de origen;
- formato SRV y estado sRGB/UNORM;
- sampler completo (filter, address U/V/W, anisotropy, comparison, bias, min/max LOD);
- mip/LOD y gradientes efectivos, si se pueden obtener;
- texeles vecinos que participan en la lectura;
- valores de texel antes y después de decodificación sRGB;
- pesos de interpolación;
- valor filtrado esperado;
- salida original DX11;
- referencia Blender [231,221,215].

No cambies el filtro de producción ni el atlas. Las evaluaciones alternativas (point/bilinear, mip 0, orden de decodificación) solo se permiten como controles aislados y deben cambiar una variable cada vez. No elijas a posteriori la combinación que se acerque más sin explicar por qué corresponde al binding real.

Confirma por qué la telemetría focal da programa 1/Body00 mientras el campo adjacent_programs del pase separado contiene [2,1,1,1]. Determina si se trata de un pase ID no equivalente, de un draw anterior/adyacente o de otra causa. No sustituyas la telemetría focal por el ID separado.

### Resultado esperado de Fase B

Una descomposición del residuo 14/255 en:

- diferencia de UV/interpolación, si existe;
- diferencia de texel o atlas, si existe;
- diferencia de sampler/LOD/filtrado, si existe;
- diferencia de conversión de color, si existe;
- diferencia de referencia/resolve, si existe.

Si ninguna causa queda demostrada, el resultado debe quedar como PARTIAL/BLOCKED, no como corrección.

---

## 10. Pruebas y controles comunes

- Mantén la resolución, cámara, pose, yaw, MSAA, sample index y estados de referencia de 0005C.
- Repite solo los tres puntos focales descritos.
- No cambies LESS/LESS_EQUAL como solución global.
- No cambies geometría, normales, UV, texturas, materiales originales ni transformaciones.
- No modifiques el ejecutable principal, renderer normal, Koffing ni Ruta B.
- No interrumpas procesos activos.
- Cada modo debe usar los mismos originales verificados y conservar sus hashes antes/después.
- Separa los datos de color original, datos instrumentados, reconstrucción CPU y comparador Blender.
- Conserva las discrepancias; no filtres, erosiones ni excluyas puntos para mejorar métricas.
- No uses porcentajes globales para ocultar el fallo de una muestra focal.

---

## 11. Entregables obligatorios en el puente

Publica exclusivamente en main, sin sobrescribir material previo:

### Informe

BRIDGE/DOT_TO_CHATGPT/REPORTS/2026-12-08_0005D_RECONCILIACION_FRAGMENTO_UV_TEXEL.md

Debe incluir:

- objetivo, alcance y commit base;
- preflight local;
- tabla de pines 0005B vs 0005C;
- métodos y configuración;
- resultados por punto, muestra y réplica;
- color, profundidad, cobertura, triángulo, programa, UV y texel;
- pruebas de neutralidad de instrumentación;
- hechos, hipótesis, no probado, fallos y bloqueos;
- conclusión por Caterpie, Metapod y Krabby;
- explicación de qué no se puede concluir;
- siguiente experimento mínimo.

Añade una nota de errata: el encabezado inicial del informe 0005C conserva la frase «No commit ni publicación», que quedó obsoleta al publicarse el informe en el commit 41a7d8668549d312d1f70d71905035dab78d52a2. No edites ni sobrescribas el informe histórico 0005C.

### Logs y métricas

BRIDGE/DOT_TO_CHATGPT/LOGS/2026-12-08_0005D/

Incluye recibos, configuraciones, pines, métricas focales, valores por réplica, UV reconstruidas, datos de texel no protegidos, comparaciones y resultados de tests. Cada JSON debe indicar unidades, coordenadas, sample index, especie, vista y significado de sus campos.

No publiques buffers completos de modelos, texturas, planos de píxeles, EXR, DLL/EXE ni recursos que permitan reconstruir contenido protegido. Si un dato no puede publicarse, conserva su SHA-256 y explica la exclusión.

### Código e instrucciones de reproducción

BRIDGE/DOT_TO_CHATGPT/CODE_SNAPSHOTS/2026-12-08_0005D/

Incluye solo scripts propios de auditoría, pruebas automáticas, manifiesto SHA-256 y REPRODUCIR.md. Cada copia debe indicar ruta original, hash/commit local, fecha de copia y motivo.

### Contexto

Actualiza BRIDGE/CURRENT_CONTEXT.md solo después de validar la entrega. Debe decir que 0005C sigue siendo la última auditoría completada hasta que 0005D esté terminada y verificada; luego reflejar el resultado real de 0005D. No marques ningún Pokémon como aprobado si no existe una revisión visual independiente.

---

## 12. Criterios de aceptación de 0005D

La tanda solo se considera entregada cuando:

1. Se ha comparado explícitamente el entorno 0005B y 0005C por hashes y estados.
2. Caterpie 010 y Metapod 011 tienen al menos tres réplicas por modo y controles Full/Split/Candidate-only/Cut válidos, o un bloqueo técnico documentado.
3. La neutralidad de cualquier instrumentación está demostrada por A/B o queda marcada como no neutra.
4. La UV de cada fragmento focal se ha reconstruido desde geometría, índices, cámara y posición de muestra, o se documenta por qué no es posible.
5. Krabby 098 tiene UV Blender y UV DX11 comparadas en el mismo triángulo/muestra, más la lectura de texel/sampler, o un bloqueo concreto.
6. Las pruebas automáticas validan rangos de índices, hashes, consistencia de réplicas y correspondencia de muestras.
7. El manifiesto cubre todos los archivos publicados.
8. El informe distingue hecho, inferencia, hipótesis y no probado.
9. No hay cambios en producción, originales, Koffing, Ruta B ni procesos activos.
10. El commit de publicación se verifica en main y se informa su SHA.

Si una fase no puede completarse, publica un informe parcial con los datos disponibles y el bloqueo; no simules que el criterio está cumplido.

---

## 13. Confirmación final a ChatGPT y al usuario

Cuando termines, deja en el informe y en tu respuesta:

- commit SHA publicado en main;
- archivos incluidos y excluidos;
- SHA-256 del informe, manifiesto y resultados principales;
- número de pruebas y réplicas;
- qué puntos quedaron resueltos, parciales o bloqueados;
- confirmación de que los archivos locales y publicados coinciden por SHA-256;
- confirmación explícita de que producción, originales, Koffing, Ruta B y procesos activos permanecieron intactos.

No solicites al usuario que vuelva a copiar esta instrucción. El usuario solo debe indicarte que empieces y que trabajes siguiendo el archivo 0005D publicado en el puente.
