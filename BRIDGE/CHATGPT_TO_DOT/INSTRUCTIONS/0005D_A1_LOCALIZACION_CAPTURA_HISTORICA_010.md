# 0005D A1 — Localización y autenticación de la captura histórica Full de Caterpie 010

**Fecha:** 2026-12-08  
**Rama del puente:** `main`  
**Baseline:** compuerta histórica PARTIAL, informe publicado en el commit `29db50696e8a3a4d5fbef5646d1a8b629d3180e4`; contexto posterior `7fe894672f696022f4eb661d0f55c4372c8ad1c1`.  
**Autorización del propietario:** búsqueda documental/de archivos existentes de una captura D3D11 o traza nativa del Full histórico.  
**Alcance único:** Caterpie 010, vista `3_0`, píxel (430,396), muestra 3, ejecución histórica `Range-010/Rep0–2-full`.  
**No es autorización para replay, GPU, piloto MRT ni modificación alguna.**

## 1. Objetivo

Localizar y, si existe, autenticar una captura o traza del **mismo Full histórico** que permita vincular inequívocamente:

`DXBC/hash → objeto creado por CreatePixelShader → PSSetShader/contexto → DrawIndexed/evento → escritura potencial de RT0`

La evidencia debe poder relacionarse con una de las tres réplicas históricas `Rep0–2-full` mediante hashes de recibos/archivos y la huella focal documentada. La finalidad es saber si se puede identificar el shader efectivamente ligado a los draws que pudieron escribir el RGB histórico de la muestra 3.

No confundir:
- Full histórico `Range-010/Rep0–2-full`;
- control OM Full posterior `q=all`;
- banco instrumentado/MRT propuesto, que todavía no se ha ejecutado.

El bytecode conocido actualmente fue registrado en la creación del PS del control OM010. No demuestra qué objeto PS quedó ligado a cada draw del Full histórico. Reproducir el mismo RGB/D32 tampoco demuestra identidad histórica.

## 2. Lectura obligatoria

Leer antes de buscar:
- `BRIDGE/CURRENT_CONTEXT.md`;
- `BRIDGE/DOT_TO_CHATGPT/REPORTS/2026-12-08_0005D_COMPUERTA_HISTORICA_010.md`;
- `BRIDGE/DOT_TO_CHATGPT/LOGS/2026-12-08_0005D_COMPUERTA_HISTORICA_010/MANIFEST.json`;
- recibos y scene logs públicos citados en el informe para `Rep0–2-full`;
- las rutas de fuentes, snapshots y artefactos experimentales mencionadas expresamente en ese informe.

Usar los hashes y las referencias existentes como criterios de cotejo. No inferir identidad por nombre de archivo, fecha aproximada o parecido visual.

## 3. Búsqueda autorizada y límites

Buscar únicamente en ubicaciones existentes y autorizadas relacionadas con este proyecto/experimento:
- carpetas de trabajo de Stadium y Range-010 ya mencionadas en el contexto;
- carpetas de capturas, diagnósticos, recibos, backups y archivos de esos mismos experimentos;
- archivos comprimidos/archivados asociados a esas carpetas;
- repositorios y entregas de evidencia del propio proyecto cuando contengan referencias a capturas o trazas.

Buscar extensiones y formatos candidatos, sin asumir que una extensión basta:
- RenderDoc `.rdc`;
- capturas PIX/D3D11 y sus contenedores;
- trazas nativas/API logs que documenten llamadas D3D11;
- ETW u otros registros, solo si realmente contienen los eventos y enlaces necesarios;
- logs de host o instrumentación que conserven hashes DXBC, identidad del objeto PS, contexto, llamadas PSSetShader y DrawIndexed.

No hacer una búsqueda indiscriminada de datos personales o de todo el disco. No acceder a carpetas ni pruebas de Krabby, ni a datos privados excluidos. No buscar ni abrir material ajeno al proyecto.

### Prohibiciones

- No ejecutar GPU, juego, replay de RenderDoc/PIX, builds, compilaciones, Blender ni renders.
- No lanzar el ejecutable principal ni herramientas que reproduzcan la captura.
- No ejecutar el piloto MRT ni ninguna prueba nueva.
- No modificar, renombrar, mover, convertir ni sobrescribir capturas, trazas, recibos, fuentes, DLL, EXE, modelos u originales.
- No interrumpir, matar, reiniciar ni duplicar procesos activos.
- No subir a GitHub la captura/traza original, ROM, binarios, recursos protegidos, buffers completos ni activos extraídos.
- No acceder a Krabby ni a sus pruebas privadas.
- No cambiar el estado: el piloto MRT sigue **NO AUTORIZADO**; 0005D sigue abierta.

Se permiten operaciones estrictamente de inventario y lectura: listar archivos, inspeccionar nombres/fechas/tamaños, listar contenido de archivos comprimidos sin extraerlos ni modificarlos, calcular SHA-256 y leer metadatos estáticos. Si una herramienta para inspeccionar una captura requiere replay, GPU o altera archivos, no usarla.

## 4. Qué cuenta como evidencia suficiente

Evaluar cada candidato sin abrirlo mediante replay:

### 4.1 Captura D3D11/RenderDoc/PIX

Comprobar, hasta donde permitan los metadatos estáticos disponibles:
- que pertenece al proceso/ejecución y vista del Full histórico, no a OM010 ni a un control posterior;
- que se puede vincular a Rep0, Rep1 o Rep2 con evidencia concreta;
- que conserva el frame/evento, la secuencia de draws y los recursos relevantes;
- si contiene el estado de pipeline por draw y el bytecode del Pixel Shader realmente activo;
- si permite distinguir todos los draws que pudieron escribir RT0 antes de la lectura;
- si conserva suficiente información para relacionar shader, evento DrawIndexed, contexto, targets y estado de profundidad.

No asumir que un `.rdc` por sí solo conserva la llamada original `CreatePixelShader` ni el puntero/identidad del objeto COM. Documentar exactamente qué es visible y qué no. Si solo conserva el shader activo por evento, decirlo; no inventar el eslabón CreatePixelShader.

### 4.2 Traza nativa/API/host

Comprobar si registra de forma correlacionable:
- SHA-256 del DXBC entregado a `CreatePixelShader`;
- identidad estable del objeto devuelto (o ID de objeto inequívoco);
- `PSSetShader`, contexto y orden temporal;
- cada `DrawIndexed` posterior y el PS activo en ese draw;
- targets RTV/DSV, recursos, viewport/scissor, rasterizer/depth state y posibles escritores posteriores de RT0;
- vínculo con el recibo Full histórico y su hash/huella focal.

Un registro que solo tenga el hash del DXBC creado, pero no su enlace con PSSetShader y los draws del Full, es insuficiente. Un registro que solo tenga el nombre de shader o el ordinal de draw, sin identidad verificable, también es insuficiente.

### 4.3 Jerarquía de resultados

Asignar uno de estos estados:
- `AUTHENTICATED_HISTORICAL_CHAIN`: la cadena DXBC → objeto PS → PSSetShader/contexto → DrawIndexed y posibles escritores de RT0 está demostrada y vinculada a un Full histórico concreto.
- `CAPTURE_FOUND_BUT_INCOMPLETE`: existe una captura/traza pertinente, pero falta uno o más eslabones; enumerarlos exactamente.
- `CANDIDATE_NOT_LINKED_TO_HISTORICAL_FULL`: existe captura/tra za, pero no puede demostrarse que corresponda a Rep0–2-full.
- `NOT_FOUND_IN_SEARCHED_SCOPE`: no se encontró candidato en las ubicaciones autorizadas efectivamente examinadas. No afirmar que no existe en ningún otro lugar.
- `BLOCKED`: no fue posible completar la búsqueda por permisos, proceso activo, formato inaccesible o riesgo de alterar datos.

## 5. Registro de búsqueda

Para cada ubicación examinada registrar:
- identificador neutral de ubicación (sin publicar rutas personales completas);
- alcance y subcarpetas revisadas;
- patrón/extensiones buscadas;
- número de archivos examinados;
- candidatos encontrados y descartados, con motivo;
- si se inspeccionó solo metadata o también hashes;
- límites de acceso o elementos no revisados.

Para cada candidato conservar:
- nombre y ruta relativa al directorio del proyecto, si puede publicarse sin revelar información personal;
- tamaño y marcas temporales disponibles;
- SHA-256 calculado sin modificar el original;
- formato/tipo y versión de herramienta, si se puede determinar estáticamente;
- relación demostrada o no con Rep0–2-full;
- eslabones de la cadena que sí contiene y los que faltan.

No copiar el archivo original a GitHub ni a otro repositorio. Mantenerlo en su ubicación original. El manifiesto público puede incluir su SHA-256, tamaño, nombre neutral y metadatos no sensibles; omitir rutas locales absolutas y datos privados.

## 6. Recomendación final obligatoria

Entregar una única recomendación:
- Si la cadena está autenticada, indicar qué evidencia exacta permite pasar a diseñar una prueba posterior. **No ejecutar ni autorizar automáticamente el piloto.**
- Si la captura existe pero es incompleta, indicar el eslabón exacto que falta y si hay otra fuente autorizada que pueda aportarlo.
- Si no se encuentra, enumerar las ubicaciones realmente buscadas y concluir únicamente `NOT_FOUND_IN_SEARCHED_SCOPE`. No repetir la búsqueda en ubicaciones ya agotadas sin una nueva pista.
- Si no es posible demostrar la identidad histórica, dejar explícito que cualquier futura sonda solo podría atribuir al escritor de una reproducción, no al Full histórico.

No proponer como sustituto otra reproducción que iguale RGB/D32: eso ya se sabe que no acredita identidad histórica.

## 7. Entrega

Publicar en `main`, sin sobrescribir informes anteriores:
- Informe: `BRIDGE/DOT_TO_CHATGPT/REPORTS/2026-12-08_0005D_A1_LOCALIZACION_CAPTURA_HISTORICA_010.md`
- Inventario/recibo: `BRIDGE/DOT_TO_CHATGPT/LOGS/2026-12-08_0005D_A1_LOCALIZACION_CAPTURA_HISTORICA_010/Inventario.json`
- Manifiesto SHA-256 de los artefactos públicos y de los candidatos originales mediante hash (sin subir los archivos originales).

Publicar solo información saneada, metadatos y hashes. No publicar capturas, trazas binarias, recursos, ROMs, DLL/EXE ni datos privados.

Actualizar `BRIDGE/CURRENT_CONTEXT.md` únicamente después de verificar byte a byte la publicación. Registrar el resultado, el alcance exacto de búsqueda y que:
- el piloto MRT continúa **NO AUTORIZADO**;
- no se ejecutó replay/GPU ni prueba nueva;
- no se accedió a Krabby;
- 0005D continúa abierta;
- ninguna especie/modelo queda aprobado.

## 8. Criterio de aceptación

La tarea se acepta cuando:
1. se han examinado las ubicaciones autorizadas y pertinentes sin búsqueda indiscriminada;
2. cada candidato está identificado por tipo, tamaño, hash y relación con el Full histórico;
3. se distingue captura de ejecución histórica, control OM posterior y banco instrumentado;
4. la cadena de identidad está clasificada con uno de los estados de §4.3;
5. se identifica exactamente qué evidencia falta o qué alcance fue agotado;
6. informe, inventario y manifiesto se publican y verifican byte a byte;
7. `CURRENT_CONTEXT.md` se actualiza después de la verificación.

**La autorización concedida termina aquí:** localizar e inspeccionar documentalmente archivos existentes. No autoriza replay, GPU, instrumentación, piloto MRT, compilación ni cambios en producción.
