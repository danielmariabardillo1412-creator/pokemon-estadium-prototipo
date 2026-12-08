# 0005D A2 — Reconstrucción estática de la ruta Pixel Shader → DrawIndexed de Caterpie 010

**Fecha:** 2026-12-08  
**Rama del puente:** `main`  
**Baseline documental:** A1 `a94bd90619659ac7d7f715fbb0eb1e19b4955de4`; contexto A1 `d4fb39598fc2e4dd497b78caa77a8da550d4f983`.  
**Alcance único:** Caterpie 010, ejecución histórica `Range-010/Rep0–2-full`, vista `3_0`, píxel (430,396), muestra 3.  
**Tipo de tarea:** auditoría documental y análisis estático de fuentes/artefactos ya existentes.  
**Autorización:** no implica ni concede autorización para ejecutar GPU, replay, builds, piloto MRT o pruebas nuevas.

## 1. Motivo y pregunta

A1 terminó con `NOT_FOUND_IN_SEARCHED_SCOPE`: no localizó una captura D3D11/PIX ni una traza de API vinculable a las tres réplicas históricas. Los 30 DXBC encontrados pertenecen a controles OM010 posteriores. Los recibos y scene logs históricos sí conservan draws y huella focal, pero no la identidad del objeto Pixel Shader ligado a cada draw.

**Pregunta A2:** sin repetir la búsqueda de capturas, ¿puede reconstruirse documentalmente y mediante análisis estático la identidad del bytecode de Pixel Shader que el binario histórico estaba diseñado para crear y enlazar en los draws del Full, usando exclusivamente la procedencia exacta del ejecutable/DLL, las fuentes y los recibos ya existentes?

No asumir que la respuesta es sí. Tampoco convertir una ruta de código prevista en prueba de estado de pipeline realmente observado.

## 2. Lectura obligatoria

Leer completamente:
- `BRIDGE/CURRENT_CONTEXT.md`;
- `BRIDGE/DOT_TO_CHATGPT/REPORTS/2026-12-08_0005D_A1_LOCALIZACION_CAPTURA_HISTORICA_010.md`;
- `BRIDGE/DOT_TO_CHATGPT/LOGS/2026-12-08_0005D_A1_LOCALIZACION_CAPTURA_HISTORICA_010/Inventario.json`;
- `BRIDGE/DOT_TO_CHATGPT/LOGS/2026-12-08_0005D_A1_LOCALIZACION_CAPTURA_HISTORICA_010/MANIFEST.json`;
- `BRIDGE/DOT_TO_CHATGPT/REPORTS/2026-12-08_0005D_COMPUERTA_HISTORICA_010.md` y su manifiesto;
- `BRIDGE/DOT_TO_CHATGPT/REPORTS/2026-12-08_0005D_REVISION_NEUTRALIDAD_010.md` y su manifiesto;
- `BRIDGE/DOT_TO_CHATGPT/REPORTS/2026-12-08_0005D_ADENDA_02_MINIMIZACION_CONTRIBUCIONES.md`;
- `BRIDGE/DOT_TO_CHATGPT/REPORTS/2026-12-08_0005D_ADENDA_02_CONTINUACION.md`;
- `BRIDGE/DOT_TO_CHATGPT/REPORTS/2026-12-08_0005B_CONTROL_MISMA_DLL_Y_MRT.md`;
- recibos y `scene.log` de `Rep0–2-full`, solo los tres registros públicos/históricos de Caterpie ya identificados en A1.

De las fuentes locales, revisar únicamente los archivos concretos de fuente, build, DLL/EXE, símbolos, PDB, shader y manifiestos que ya estén referenciados por esos informes/recibos o por el expediente `Build010`. No ampliar el rastreo a otras carpetas del disco.

No leer ni abrir datos, pruebas, carpetas ni artefactos de Krabby. No reabrir ni repetir Adendas 07 u 08. No reejecutar A1.

## 3. Límites estrictos

Permitido:
- lectura de código fuente existente;
- lectura de manifiestos, recibos, logs y metadatos de build;
- calcular SHA-256 de archivos existentes sin modificarlos;
- análisis estático de PE/DLL, tablas de importación/exportación, recursos, secciones, PDB/RSDS, símbolos y desensamblado estático, siempre que la herramienta no cargue ni ejecute el binario;
- inspección de bytecode DXBC ya existente y de sus metadatos, sin crear ni compilar bytecode nuevo.

Prohibido:
- ejecutar el juego, EXE, DLL, shaders o cualquier binario del proyecto;
- cargar DLL en proceso, adjuntar debugger, iniciar proceso o ejecutar harness;
- GPU, RenderDoc/PIX Replay, captura nueva, builds, compilaciones, Blender, renders o pruebas;
- ejecutar el piloto MRT o crear instrumentación;
- recompilar offline shaders, generar DXBC nuevo o modificar fuentes;
- modificar, mover, renombrar, convertir o sobrescribir archivos originales, binarios, capturas, recibos o recursos;
- buscar otra vez capturas/trazas en las ubicaciones agotadas por A1;
- búsqueda indiscriminada del disco o acceso a ubicaciones excluidas;
- acceso a Krabby o sus pruebas privadas;
- cambios en producción, Koffing, Ruta B o procesos activos.

Si una herramienta de análisis estático intenta cargar/ejecutar el binario, detenerse. Si el repositorio local está sucio, hay procesos activos que puedan verse afectados o los hashes no coinciden, no alterar nada: registrar el bloqueo y continuar solo con documentación pública ya disponible.

## 4. Separar cuatro niveles de identidad

El informe debe mantener separados estos niveles; no usar la palabra «hash del shader» sin indicar a qué objeto corresponde:

1. **Fuente:** hash del archivo fuente/HLSL o de la unidad de código que define el shader y el call path.
2. **Build:** SHA-256 del EXE/DLL exactos, commit de fuente, configuración, toolchain y PDB/identificador de build.
3. **Bytecode:** SHA-256 del DXBC que se entrega a `CreatePixelShader`, distinguiendo el DXBC histórico si está realmente probado de los DXBC de controles OM010 posteriores.
4. **Objeto/estado de ejecución:** identidad del objeto devuelto por `CreatePixelShader`, llamada `PSSetShader`, contexto inmediato/diferido, orden de comandos y shader activo al ejecutar cada `DrawIndexed`.

Un hash de fuente no es un hash de DLL; un hash de DLL no es un hash de DXBC; y un hash de DXBC no identifica por sí solo la instancia COM creada ni demuestra que estuviera enlazada en un draw histórico.

## 5. Análisis solicitado

### 5.1 Procedencia del Full histórico

Para Rep0, Rep1 y Rep2, extraer de los recibos ya existentes, si están disponibles:
- SHA-256 del EXE, DLL y módulos relevantes;
- versión/build ID, commit fuente y configuración;
- fecha/versión del compilador y flags;
- identificador PDB/RSDS;
- hash o identificador del host que cargó la DLL;
- cualquier dato que vincule inequívocamente esos binarios con el Full histórico.

Comparar los tres recibos. Determinar si las tres réplicas usaron exactamente los mismos binarios y si los hashes de esos binarios están conservados, o si solo se conocen hashes de los propios recibos y scene logs.

No inferir que `Build010` es el build histórico solo por el nombre o por proximidad temporal. Debe existir una cadena de procedencia verificable.

### 5.2 Fuente y generación de Pixel Shader

En el código fuente y artefactos existentes, identificar:
- todos los callsites pertinentes de `CreatePixelShader`;
- origen de los bytes: DXBC embebido, archivo, recurso, compilación en runtime o caché;
- hash exacto de los bytes que se pasan a `CreatePixelShader`, si puede derivarse de un artefacto existente sin recompilar;
- flags/versión del compilador y macros relevantes;
- relación entre `PS_QA_Sample`, Range-010, el shader del control OM010 y el shader usado por el Full histórico;
- si la compilación offline citada en Adenda 02 reconstruye una fuente, un blob de control o un bytecode histórico realmente autenticado.

No ejecutar compiladores ni producir un nuevo DXBC para completar un hash ausente. Si el DXBC solo se obtiene recompilando, marcarlo como reconstrucción hipotética y no como artefacto histórico.

### 5.3 Mapeo estático de PSSetShader a DrawIndexed

Localizar los callsites y reconstruir, por análisis estático:
- `CreatePixelShader` → variable/objeto que recibe el resultado;
- `PSSetShader` → objeto o referencia que se enlaza, contexto y condiciones;
- `DrawIndexed` → función/callsite, ordinal lógico y programa/material registrado en `scene.log`;
- cambios de estado que puedan ocurrir entre draws;
- persistencia de shader activo si un draw no hace `PSSetShader` explícito;
- contextos diferidos, command lists y `ExecuteCommandList`, si existen;
- ramas, callbacks, cachés o sustituciones que permitan otro shader;
- todos los draws y operaciones que, según los registros existentes, podrían escribir RT0 antes de la lectura focal.

Construir una tabla para los seis draws de color de cada réplica. Para cada uno indicar:
- ordinal de draw del registro histórico;
- etiqueta/programa que contiene el log;
- función/callsite de DrawIndexed si se puede mapear;
- PS que el código asignaría en esa ruta;
- origen y SHA-256 del DXBC, si está autenticado;
- callsite PSSetShader y contexto;
- si el shader se establece explícitamente en ese draw o se hereda;
- ramas/estados alternativos no descartados;
- evidencia que une ese dato con el Full histórico.

No asumir que el ordinal lógico del log equivale al ordinal API real de Direct3D. Justificar cualquier correspondencia. Si el log no identifica una llamada API, indicarlo.

### 5.4 Escritores potenciales de RT0

Con los registros existentes, determinar qué operaciones previas a la lectura focal podrían escribir o alterar RT0: draws posteriores, clears, copias, resolves, blits u otras rutas. La ausencia de una operación en un log parcial no demuestra que no ocurriera. No inferir cobertura de muestra ni ganador de profundidad a partir de código estático si no hay evidencia runtime.

### 5.5 Contraste de los 30 DXBC OM010

Usar el inventario A1 como referencia. Confirmar que los 30 archivos con SHA-256 `3351b1c4c3906989d89ac92ef2836ed649fdab9f95a5713979f65a53262809c3` pertenecen a controles posteriores y explicar exactamente qué permite y qué no permite inferir ese hash.

No presentarlos como bytecode histórico por coincidir el nombre `Full`, el RGB/D32 o la salida focal. No volver a inspeccionar las 30 copias una a una salvo que un informe ya existente muestre una diferencia de hash o procedencia que requiera cotejo puntual.

## 6. Veredicto obligatorio

Emitir dos veredictos independientes:

### A. Identidad estática del bytecode/call path
- `PASS_STATIC_PATH`: procedencia exacta del binario histórico demostrada y call path determinista que asigna un bytecode único a cada draw histórico, con evidencia suficiente para excluir rutas alternativas.
- `PARTIAL_STATIC_PATH`: fuente o bytecode plausible y callsites identificados, pero falta un pin del build histórico, correlación de draw o exclusión de ramas alternativas.
- `FAIL_STATIC_PATH`: no existe fuente/binario verificable o no se puede reconstruir el mapeo.

### B. Identidad de la vinculación realmente ejecutada
- `RUNTIME_BINDING_PROVEN`: existe un registro histórico de ejecución que acredita el objeto/estado enlazado y su relación con cada draw.
- `RUNTIME_BINDING_NOT_PROVEN`: no existe evidencia runtime suficiente de la instancia/estado realmente activo.

**Regla de honestidad:** el análisis estático por sí solo no puede probar la identidad de una instancia COM ni el estado efectivo de pipeline de una ejecución histórica si no hay una traza/telemetría que registre esa relación. Si se demuestra qué bytecode estaba previsto por el código, pero no el estado realmente ejecutado, el veredicto global debe seguir siendo PARTIAL y debe decirse expresamente.

No se permite convertir `PASS_STATIC_PATH` en `RUNTIME_BINDING_PROVEN` por inferencia.

## 7. Resultado práctico y decisión

Responder de forma explícita:
1. ¿Podemos atribuir el bytecode previsto para cada draw del Full histórico?
2. ¿Podemos demostrar que ese bytecode fue el que estaba realmente enlazado cuando se ejecutó el draw?
3. ¿Podemos identificar el escritor histórico del RGB de (430,396), muestra 3?
4. ¿Qué evidencia mínima exacta seguiría faltando?
5. ¿Existe una fuente ya existente y autorizada que pueda aportarla sin repetir A1?
6. ¿Debemos declarar la atribución histórica irrecuperable con los artefactos disponibles y tratar cualquier futura sonda como atribución de una reproducción?

Si la única conclusión es que falta telemetría runtime, no repetir la búsqueda ni proponer otra captura antigua sin una pista concreta. La recomendación será detener la vía de atribución histórica con los artefactos actuales y dejar cualquier experimento futuro sujeto a autorización expresa y etiquetado como reproducción.

## 8. Entrega

Publicar en `main`, sin sobrescribir informes anteriores:
- Informe: `BRIDGE/DOT_TO_CHATGPT/REPORTS/2026-12-08_0005D_A2_RECONSTRUCCION_ESTATICA_SHADER_DRAW_010.md`
- Inventario de evidencias y tabla de draws: `BRIDGE/DOT_TO_CHATGPT/LOGS/2026-12-08_0005D_A2_RECONSTRUCCION_ESTATICA_SHADER_DRAW_010/Inventario.json`
- Manifiesto SHA-256 de informe, inventario y fuentes públicas de referencia: `BRIDGE/DOT_TO_CHATGPT/LOGS/2026-12-08_0005D_A2_RECONSTRUCCION_ESTATICA_SHADER_DRAW_010/MANIFEST.json`

No publicar EXE, DLL, PDB, DXBC, capturas, trazas, modelos, texturas, ROMs ni recursos protegidos. No incluir rutas absolutas personales; usar identificadores neutros y hashes. Los binarios permanecen en su ubicación original.

Actualizar `BRIDGE/CURRENT_CONTEXT.md` solo después de verificar byte a byte la publicación. Registrar:
- A1 completada con `NOT_FOUND_IN_SEARCHED_SCOPE`;
- A2 y sus dos veredictos;
- qué evidencia falta y si la atribución histórica puede recuperarse;
- que no se repitió A1 ni se accedió a Krabby/Adendas 07–08;
- que no se ejecutó GPU, replay, build, compilación, Blender, render ni prueba;
- que el piloto MRT continúa **NO AUTORIZADO**;
- que 0005D sigue abierta y ningún modelo está aprobado.

## 9. Criterios de aceptación

La tarea se acepta cuando:
1. se han cotejado los hashes de los recibos Full históricos y los pines de fuente/build disponibles;
2. se separan inequívocamente fuente, DLL/EXE, DXBC y objeto/estado runtime;
3. se presenta una tabla para los seis draws de color por réplica, o se explica exactamente por qué no puede construirse;
4. se distingue el bytecode previsto del realmente enlazado;
5. se emiten los dos veredictos obligatorios;
6. se identifican los eslabones exactos que faltan, sin afirmar más de lo probado;
7. informe, inventario y manifiesto se publican y verifican byte a byte;
8. `CURRENT_CONTEXT.md` se actualiza después de esa verificación.

**La autorización termina aquí:** análisis estático y documental de artefactos ya existentes y expresamente referenciados. No autoriza captura, replay, GPU, ejecución, compilación, instrumentación, piloto MRT ni cambios en producción.
