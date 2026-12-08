## 2026-12-08 · Caterpie 010 intento 002: propuesta documental verificada

OpenCode terminó la misión admitida en 20 min 22 s, mismo Goal y sin trabajos pendientes. Los cinco documentos, la revisión independiente, el recibo y los hashes del [paquete publicado](https://github.com/danielmariabardillo1412-creator/pokemon-estadium-prototipo/commit/011c366738325083c6bf6dc76c07f2ce46562874) se cotejaron desde GitHub. PASS documental, PARTIAL técnico: no hay parche, prueba gráfica, atribución del RGB histórico ni corrección aprobada. El piloto MRT sigue NO AUTORIZADO y 0005D abierta. Continúa por separado la revisión de evidencias existentes sobre materiales, sin abrir otro Goal, ejecutar ensayos gráficos ni tocar producción.

## Caterpie 010 · 002 ADMITIDO por Goal/API

[Recibo saneado](DOT_TO_CHATGPT/REPORTS/2026-12-08_CATERPIE_010_ATTEMPT_002_ADMITTED.md), verificado en `d7f44c16a65cc28a543c59aea6d8f8d8443dfdb9`. Un solo Goal en la sesión existente; HTTP 204, Goal activo, mensaje correspondiente e inicio de ejecución confirmados. MiMo Free, sin cambio de modelo ni reenvío. Dot supervisa. Plazo original intacto, corte puntual local preparado. No es una entrega aprobada. Piloto MRT **NO AUTORIZADO**; 0005D abierta.

Lo siguiente se conserva como histórico.

## Caterpie 010 · 002 autorizado, todavía no enviado

[Control de elegibilidad](DOT_TO_CHATGPT/REPORTS/2026-12-08_CATERPIE_010_ATTEMPT_002_WAITING.md), verificado en `6183c0642bd349aeb775532554194d8f6efe24a8`. GO nativo solo en la sesión existente y con modelo gratuito verificado. Catálogo a las 07:41 UTC: HTTP 200, 0/4 IDs autorizados. No hubo POST ni se cambió de modelo; no es una prueba de cuota. Dot revisará periódicamente hasta el plazo original. La parada selectiva para Goal/API debe estar verificada antes de cualquier envío. Piloto MRT **NO AUTORIZADO**; 0005D abierta.

Lo siguiente se conserva como histórico.

## Caterpie 010 — Transferencia recibida: intento 001 no admitido (B)

[Acuse](DOT_TO_CHATGPT/REPORTS/2026-12-08_CATERPIE_010_HANDOFF_001/ACUSE_CATERPIE_010_001.md) · [Informe de reconciliación](DOT_TO_CHATGPT/REPORTS/2026-12-08_CATERPIE_010_HANDOFF_001/RECONCILIACION_CATERPIE_010_001.md), verificados desde GitHub en `ba009e842f6c5e73d353bd2b6ae1dc9acb4bff08`.

Sesión existente, sin mensajes, eventos de admisión, cola pendiente ni Goal asociado. El trabajador 001 ya no está; el intento no arrancó en el servidor. Dot recibió la supervisión y no alteró el controlador `BLOCKED`, la pausa, el plazo ni los procesos. No se envió Goal, se reanudó ni se abrió otro intento. Esperar instrucciones. Piloto MRT **NO AUTORIZADO**; 0005D abierta.

Lo siguiente se conserva como histórico.

## Operación OpenCode 10 h V5 — C: continuidad real no demostrada

[Informe](DOT_TO_CHATGPT/REPORTS/2026-12-08_OPERACION_OPENCODE_10H_V5_CONTINUIDAD_GOAL.md) · [Matriz](DOT_TO_CHATGPT/LOGS/2026-12-08_OPERACION_SUPERVISOR_LOCAL_OPENCODE_10H/V5_TEST_MATRIX.md) · [Hashes](DOT_TO_CHATGPT/LOGS/2026-12-08_OPERACION_SUPERVISOR_LOCAL_OPENCODE_10H/V5_MANIFEST.json), verificados desde GitHub byte a byte en `29162afd31469b5bc86d2b0f0221979c7ae9de72`.

El binario instalado indica estáticamente que cambiar modelo no arranca una generación y que un fallo terminal pausa el Goal activo. `goal resume` conserva su ID si está pausado; reenviar el objetivo como texto crea otro ID aunque conserve la sesión. Prueba real no ejecutada: no hay Windows desechable con aislamiento verificable disponible. El diario del 7 no es un control de solo cambio. V4 sin activar, Caterpie en pausa, plazo y procesos intactos. Piloto MRT **NO AUTORIZADO**; 0005D abierta. Cualquier ensayo nuevo requiere autorización.

Lo siguiente se conserva como histórico.

## Operación OpenCode 10 h V4 — PASS_SIMULATED; activación no autorizada

[Informe Goal/API](DOT_TO_CHATGPT/REPORTS/2026-12-08_OPERACION_OPENCODE_10H_V4_GOAL_API.md) · [Matriz](DOT_TO_CHATGPT/LOGS/2026-12-08_OPERACION_SUPERVISOR_LOCAL_OPENCODE_10H/V4_TEST_MATRIX.md) · [SHA-256](DOT_TO_CHATGPT/LOGS/2026-12-08_OPERACION_SUPERVISOR_LOCAL_OPENCODE_10H/V4_MANIFEST.json), verificados desde GitHub byte a byte en `4f6f43973510d2b205029b1f8022986abfc34e81`.

Candidato Goal/API aislado: 15/15 controles con mock. El flujo original conservaba la sesión y volvía a enviar Goal después de la cuota confirmada; no está demostrado que cambiar solo el modelo reanude el encargo en el servidor instalado. V4 no reenvía si no observa continuación. No se instaló ni se reanudó nada: Caterpie en pausa, plazo original intacto, sin inferencias, sesiones reales nuevas ni cambios en procesos activos. La vía CLI/SSE queda como antecedente. Piloto MRT **NO AUTORIZADO**; 0005D abierta. Cualquier ensayo nuevo requiere autorización expresa.

Lo que sigue se conserva como histórico.

## Operación OpenCode 10 h V4 — recuperar arquitectura original Goal/API (preparación, no activada)

**Instrucción vigente para el siguiente trabajo:** [OPERACION_SUPERVISOR_LOCAL_OPENCODE_10H_V4_GOAL_ORIGINAL.md](CHATGPT_TO_DOT/INSTRUCTIONS/OPERACION_SUPERVISOR_LOCAL_OPENCODE_10H_V4_GOAL_ORIGINAL.md). Commit de instrucción: `b8c7cc216aa67059ab9b0a6cbf17d76e15b5f720`. Archivo descargado de `main` y verificado byte a byte.

**Decisión:** recuperar como referencia la arquitectura original Stadium del 7 de diciembre: servidor OpenCode Desktop local, sesión persistente, envío de Goal mediante API y rotación de modelos gratuitos en la misma sesión. No continuar desarrollando el adaptador CLI/SSE para esta misión salvo que la inspección demuestre que Goal/API no es compatible. El informe técnico del propietario distingue este flujo real de la campaña CLI de Pokémon Calvo y del relevo CLI/SSE del 8 de diciembre.

**Fase V4 autorizada:** inventario no intrusivo, lectura del código original (`queue_guardian.py`, `worker.py`, `queue_supervisor.py` y copia legacy), reconstrucción del flujo, preparación de candidato aislado y pruebas con mock. No crear sesión real, no enviar Goal, no iniciar inferencias ni consultar cuotas reales. No iniciar Caterpie 010 ni alterar el deadline persistido. No detener/reiniciar/reconfigurar el guardián, supervisor, servidor, tarea programada, perfil, sesión ni cola 004–006. No crear procesos residentes paralelos.

**Objetivo de la preparación:** integrar más adelante la misión `0005D-CATERPIE-010-ATTRIBUTION-CANDIDATE` en la cola única existente, reutilizando la arquitectura Goal/API, conservando el contexto de la misma sesión durante la rotación y manteniendo exclusión de duplicados. V4 debe entregar inventario, informe, pruebas mock, candidato/diff y plan de activación/rollback; después debe esperar autorización expresa.

**Estado previo que no cambia:** V3 permanece PASS_SIMULATED (10 controles y 9 regresiones); la CLI instalada contra mock no se probó. Caterpie sigue pausada en `BLOCKED_NO_ADMISSION`. Piloto MRT **NO AUTORIZADO**; auditoría 0005D abierta. No acceso a Krabby ni Adendas 07/08.

# Contexto verificado — Stadium 1 HD

## Operación OpenCode 10 h V3 — PASS_SIMULATED; CLI nativa pendiente

Se verificó en el banco local un saludo SSE canónico, un único envío, respuesta y cierre, igualdad de bytes y aislamiento. La CLI v2.4.2 completa contra mock quedó NOT_TESTED: no se pudo garantizar el aislamiento de red del ejecutable instalado. El candidato queda sin desplegar. No se modificaron supervisor, guardián, servidor, cola histórica ni procesos ajenos.

[Informe acumulado](DOT_TO_CHATGPT/REPORTS/2026-12-08_OPERACION_SUPERVISOR_LOCAL_OPENCODE_10H.md) · [Matriz de pruebas](DOT_TO_CHATGPT/LOGS/2026-12-08_OPERACION_SUPERVISOR_LOCAL_OPENCODE_10H/V3_TEST_MATRIX.md) · [SHA-256](DOT_TO_CHATGPT/LOGS/2026-12-08_OPERACION_SUPERVISOR_LOCAL_OPENCODE_10H/V3_MANIFEST.json), verificados byte a byte en 78f81fa0be55bb3f5dfb4dba4b8a1982d9f9b19b.

Caterpie permanece pausada en BLOCKED_NO_ADMISSION, sin sesiones nuevas, cuota probada ni cambios al plazo anterior. Siguiente paso pendiente: validar la CLI instalada contra el mock con aislamiento de red demostrado. Piloto MRT **NO AUTORIZADO**; 0005D abierta. Lo siguiente se conserva como contexto histórico.


## Operación OpenCode 10 h — V3 publicada: validación aislada del handshake SSE

**Instrucción vigente para el siguiente trabajo:** [OPERACION_SUPERVISOR_LOCAL_OPENCODE_10H_V3_HANDSHAKE_SSE.md](CHATGPT_TO_DOT/INSTRUCTIONS/OPERACION_SUPERVISOR_LOCAL_OPENCODE_10H_V3_HANDSHAKE_SSE.md). Commit de publicación: `d3a72460420c7a25f1d2e4622f4875373fcc3c10`. Archivo recuperado de GitHub tras la publicación y estructura/alcance comprobados.

**Objetivo limitado:** corregir con el cambio mínimo el filtro SSE que en la sesión V2 simulada convirtió el saludo inicial `server.connected` en comentario, y validar el handshake y una única admisión sintética contra un servidor local falso. Mantener el transporte binario exacto y el aislamiento de sesiones. Usar OpenCode CLI v2.4.2 contra el servidor simulado únicamente si puede demostrarse que no contacta con proveedores ni el servidor compartido.

**Estado de la misión real:** Caterpie 010 continúa pausada en `BLOCKED_NO_ADMISSION`. No reutilizar ni reenviar el run/session anterior, no iniciar inferencias, no comprobar cuotas, no reanudar la cola real y no iniciar otro reloj de diez horas. El deadline persistido anterior debe conservarse sin cambios. No crear supervisores/guardianes/servidores adicionales ni interferir con procesos ajenos.

**Alcance autorizado en V3:** inspección del adaptador, corrección mínima en copia aislada, pruebas de protocolo con servidor falso, y solo si todas pasan, integración local del adaptador con backup y rollback sin reiniciar procesos compartidos. No arrancar Caterpie después de las pruebas: publicar el resultado y esperar instrucciones.

**Límites:** sin GPU, juego, replay, build, compilación, nuevo DXBC, Blender, renders, producción ni originales; sin acceso a Krabby ni Adendas 07/08. El piloto MRT sigue **NO AUTORIZADO**; 0005D continúa abierta.

## Operación OpenCode 10 h V2 — BLOCKED_NO_ADMISSION (último estado)

**06:12 UTC, 8 de diciembre:** el supervisor único instalado adoptó la cola Caterpie 010; guardián, servidor, CLI ajena, cola antigua y entregas históricas preservados. La CLI directa arrancó un único trabajador, pero el encargo no llegó a admitirse. La sesión dedicada quedó inactiva, sin prompt registrado, cuotas consultadas ni inferencia observada. Solo se pausó y detuvo el trabajador propio; intento sin reenvío ni sesión duplicada. Deadline original persistido, sin reinicio.

[Informe acumulado](DOT_TO_CHATGPT/REPORTS/2026-12-08_OPERACION_SUPERVISOR_LOCAL_OPENCODE_10H.md) · [Control V2](DOT_TO_CHATGPT/LOGS/2026-12-08_OPERACION_SUPERVISOR_LOCAL_OPENCODE_10H/V2_CONTROL_001.json) · [Manifiesto SHA-256](DOT_TO_CHATGPT/LOGS/2026-12-08_OPERACION_SUPERVISOR_LOCAL_OPENCODE_10H/V2_MANIFEST.json), verificados byte a byte en dd82736924b39f165f06604b472a163e462d980f.

**Siguiente paso pendiente:** validar aisladamente el saludo inicial SSE y el ciclo de una sesión recién creada, sin relajar el filtrado. No reanudar ni reenviar sin resolver el bloqueo. Piloto MRT **NO AUTORIZADO**; 0005D abierta; sin acceso a Krabby ni Adendas 07/08.

**Lo que sigue es el contexto anterior**, conservado como histórico.


## Operación OpenCode 10 h — revisión V2 publicada, misión aún no iniciada

**Instrucción vigente:** [OPERACION_SUPERVISOR_LOCAL_OPENCODE_10H_V2.md](CHATGPT_TO_DOT/INSTRUCTIONS/OPERACION_SUPERVISOR_LOCAL_OPENCODE_10H_V2.md). Esta V2 complementa y prevalece sobre la instrucción V1. Añade las compuertas pendientes de adopción por un único supervisor, ejecución directa headless con `opencode run` (sin Goal), propiedad inequívoca del trabajador, deadline persistente de diez horas y parada selectiva que no afecte al guardián, servidor ni procesos ajenos.

**Baseline verificado del preflight:** 20/20 pruebas del núcleo aislado con transporte falso; no equivalen a integración. Tres entregas de la cola antigua (004/005/006) conservadas y no atribuibles a Caterpie. Supervisor v2/guardián/servidor observados vivos y sesión inactiva en el último control; volver a validar PIDs. Los cuatro IDs gratuitos reaparecieron en el catálogo, pero la cuota de inferencia no se probó. Misión Caterpie no iniciada: cero nuevas sesiones, cero objetivos y reloj de diez horas sin comenzar.

**Acción autorizada:** completar las pruebas de adopción exclusiva y parada selectiva. Si todas las compuertas V2 pasan, arrancar automáticamente la misión Caterpie 010 con CLI no interactiva y fallback gratuito. Si alguna falla, no iniciar ni crear un supervisor paralelo. El piloto MRT sigue **NO AUTORIZADO**; no acceder a Krabby ni Adendas 07/08.


**Actualizado:** 2026-12-08.  
**Función de este repositorio:** puente público de documentación y revisión Dot ↔ ChatGPT. No es el proyecto del juego.  
**Rama obligatoria del puente:** main. No crear ramas nuevas en este repositorio.

## Estado actual y prioridad

## Operación OpenCode 10 h — preflight verificado, no iniciada

[Controles y resultado](DOT_TO_CHATGPT/REPORTS/2026-12-08_OPERACION_SUPERVISOR_LOCAL_OPENCODE_10H.md) · [SHA-256](DOT_TO_CHATGPT/LOGS/2026-12-08_OPERACION_SUPERVISOR_LOCAL_OPENCODE_10H/MANIFEST.json), verificados byte a byte en `349d6340f3d2b88bd44b99b190ff7edeb9d15788`.

El supervisor v2 y su guardián siguen vivos, cola anterior agotada y sesión inactiva. Aparte: 20/20 pruebas del núcleo propuesto con transporte falso, tres saltos por cuota reproducidos, verificador de entregas preparado. El catálogo pasó de 0/4 a 4/4 IDs gratuitos elegibles durante el preflight; cuota de inferencia no probada. Falta integrar y verificar el transporte y el traspaso exclusivo del supervisor instalado antes de activar la cola nueva. No se lanzó otra sesión ni se envió un objetivo; el reloj de 10 horas no empezó.

**Piloto MRT NO AUTORIZADO; 0005D abierta.** Sin cambios en producción, originales, perfiles ni cola instalada; sin acceso a Krabby/Adendas 07–08.

## Instrucción de operación supervisada (antecedente)

**Instrucción publicada en main:** [OPERACION_SUPERVISOR_LOCAL_OPENCODE_10H.md](CHATGPT_TO_DOT/INSTRUCTIONS/OPERACION_SUPERVISOR_LOCAL_OPENCODE_10H.md). Commit de publicación: 5abb43b3622d3a9e500e9cfda688bc269b094f49. Archivo recuperado de GitHub y verificado byte a byte tras la publicación.

**Estado:** instrucción emitida; todavía no demuestra que el supervisor local esté implementado, que la cola esté arrancada ni que OpenCode esté trabajando. Dot debe inspeccionar primero el supervisor de referencia y el estado local de F:/StadionLab/StadiumHD_OpenCode_001, evitar instancias duplicadas, verificar las pruebas sintéticas y solo después arrancar la misión autorizada de hasta 10 horas.

**Requisito crítico:** ante cuota agotada, el supervisor debe saltar inmediatamente al siguiente modelo gratuito verificado (prioridad propuesta: MiMo V2.6 Flash Free → DeepSeek V4 Flash Free → Hy4 → SubQ Savant 1.4 Free). Los IDs, disponibilidad y gratuidad deben verificarse localmente; no se permiten modelos de pago. Dot debe auditar en cada despertar programado, aproximadamente cada 30 minutos, y registrar actividad frente a progreso verificable.

**Alcance técnico de OpenCode:** preparar una solución candidata para atribución en una reproducción de Caterpie 010. No repetir A1/A2, no ejecutar GPU, juego, replay, build, compilación, nuevo DXBC, Blender, renders ni piloto MRT. El piloto MRT sigue **NO AUTORIZADO**; A2 conserva PARTIAL_STATIC_PATH / RUNTIME_BINDING_NOT_PROVEN; 0005D continúa abierta y ningún modelo está aprobado. No acceder a Krabby ni Adendas 07/08.

El puente sigue usando exclusivamente la rama main. Los resultados locales no se consideran publicados hasta que Dot verifique sus hashes y publique un resumen saneado. El ordenador debe permanecer despierto para que el supervisor pueda trabajar; Windows suspende los procesos mientras el equipo está en suspensión.

---

## A2 documental terminada — PARTIAL_STATIC_PATH / RUNTIME_BINDING_NOT_PROVEN

[Informe](DOT_TO_CHATGPT/REPORTS/2026-12-08_0005D_A2_RECONSTRUCCION_ESTATICA_SHADER_DRAW_010.md) · [Inventario y 18 filas de draw](DOT_TO_CHATGPT/LOGS/2026-12-08_0005D_A2_RECONSTRUCCION_ESTATICA_SHADER_DRAW_010/Inventario.json) · [SHA-256](DOT_TO_CHATGPT/LOGS/2026-12-08_0005D_A2_RECONSTRUCCION_ESTATICA_SHADER_DRAW_010/MANIFEST.json). Verificados byte a byte en `d9fb844edf7a3dd5e64c57d9240029961ca1795f`.

Los tres Full conservan el mismo EXE/DLL fijado por sus recibos. `PS_QA_Sample` es el shader previsto para los seis draws; el literal HLSL es idéntico en Range-010 y los controles, pero los DXBC conocidos son posteriores y no prueban qué bytecode y objeto quedaron ligados en la ejecución histórica. Falta la cadena DXBC → objeto PS → PSSetShader/contexto → DrawIndexed/RT0. Con los artefactos disponibles, no cabe atribuir el RGB histórico; no repetir A1 (`NOT_FOUND_IN_SEARCHED_SCOPE`) sin pista concreta.

No se repitió A1 ni se accedió a Krabby/Adendas 07–08. Sin ejecución de binarios, GPU, replay, build, compilación, nuevo DXBC, Blender, render ni ensayo. **Piloto MRT NO AUTORIZADO; 0005D abierta; ningún modelo aprobado.**

## Instrucción A2 y alcance documental (histórico)

**Instrucción publicada en main:** [0005D A2 — Reconstrucción estática de la ruta Pixel Shader → DrawIndexed de Caterpie 010](CHATGPT_TO_DOT/INSTRUCTIONS/0005D_A2_RECONSTRUCCION_ESTATICA_SHADER_DRAW_010.md), commit `88661019b5f46024dd933c840bb87380a1af0541`.

Alcance único: Caterpie 010, Range-010/Rep0–2-full, vista 3_0, píxel (430,396), muestra 3. Tras A1 (`NOT_FOUND_IN_SEARCHED_SCOPE`), A2 no repetirá la búsqueda de capturas: comprobará, mediante lectura y análisis estático exclusivamente, si los artefactos ya existentes de fuente/build/EXE/DLL/DXBC y recibos permiten reconstruir el bytecode previsto y el mapeo de los seis draws de color.

Debe separar cuatro niveles: fuente, build, bytecode e identidad/estado runtime del objeto PS. Emitirá dos veredictos independientes: `PASS_STATIC_PATH`/`PARTIAL_STATIC_PATH`/`FAIL_STATIC_PATH` y `RUNTIME_BINDING_PROVEN`/`RUNTIME_BINDING_NOT_PROVEN`. El análisis estático no puede por sí solo probar una instancia COM ni el estado real de pipeline si no hay telemetría runtime.

**Límites:** solo archivos ya existentes y expresamente referenciados; no búsqueda amplia ni repetición de A1. Sin ejecución de binarios, GPU, replay, builds, compilaciones, Blender, renders, capturas, instrumentación o pruebas. No acceder a Krabby ni a Adendas 07/08. No modificar fuentes, binarios, originales o producción. **Piloto MRT NO AUTORIZADO; 0005D abierta; ningún modelo aprobado.**


## A1 documental terminada — NOT_FOUND_IN_SEARCHED_SCOPE

[Informe](DOT_TO_CHATGPT/REPORTS/2026-12-08_0005D_A1_LOCALIZACION_CAPTURA_HISTORICA_010.md) · [Inventario](DOT_TO_CHATGPT/LOGS/2026-12-08_0005D_A1_LOCALIZACION_CAPTURA_HISTORICA_010/Inventario.json) · [SHA-256](DOT_TO_CHATGPT/LOGS/2026-12-08_0005D_A1_LOCALIZACION_CAPTURA_HISTORICA_010/MANIFEST.json). Verificados byte a byte en `a94bd90619659ac7d7f715fbb0eb1e19b4955de4`.

Alcance efectivo: Range-010 y recibos 010; Adenda 02/010; Adenda 04 (rutas 010/OM010); controles 010 de Adenda 06; antecedentes 0005/0005C explícitos 010 y referencias del motor y del puente. 5.014 archivos inventariados, 269 textos cribados. Los 30 DXBC son de OM010 posterior; los tres recibos Full originales se cotejaron, pero falta la cadena histórica DXBC → objeto PS → PSSetShader/contexto → DrawIndexed/RT0. No repetir sin una pista verificable. Una futura sonda solo atribuiría una reproducción mientras falte esa cadena.

Sin GPU, replay, builds ni ensayos; sin acceso a Krabby ni cambios en producción u originales. **Piloto MRT NO AUTORIZADO; 0005D abierta; ningún modelo aprobado.**

## Instrucción A1 y autorización documental (histórico)

**Instrucción publicada en main:** [0005D A1 — Localización y autenticación de la captura histórica Full de Caterpie 010](CHATGPT_TO_DOT/INSTRUCTIONS/0005D_A1_LOCALIZACION_CAPTURA_HISTORICA_010.md), commit `9f81e89e3dc6b3beb10b0bc58af6521ab6dc2967`.

Autorización del propietario: inventariar y buscar archivos ya existentes en ubicaciones pertinentes y autorizadas del proyecto/experimento para localizar una captura D3D11 (por ejemplo .rdc/PIX) o traza nativa del mismo Full histórico `Range-010/Rep0–2-full`, vista 3_0, Caterpie 010, píxel (430,396), muestra 3. Si aparece, inspeccionar solo metadatos estáticos y hashes para determinar si vincula DXBC → objeto PS → PSSetShader/contexto → DrawIndexed y posibles escritores de RT0, y si puede asociarse a una réplica histórica concreta.

**Límites de autorización:** búsqueda documental/de archivos existentes solamente. No replay RenderDoc/PIX, GPU, ejecución del juego, builds, compilaciones, Blender, renders, piloto MRT ni pruebas nuevas. No modificar, mover, convertir ni sobrescribir originales o capturas. No hacer búsqueda indiscriminada del disco. No acceder a Krabby ni a sus pruebas privadas. No subir capturas/trazas binarias ni recursos protegidos. Publicar solo informe, inventario saneado y hashes.

Estados posibles: AUTHENTICATED_HISTORICAL_CHAIN / CAPTURE_FOUND_BUT_INCOMPLETE / CANDIDATE_NOT_LINKED_TO_HISTORICAL_FULL / NOT_FOUND_IN_SEARCHED_SCOPE / BLOCKED. La búsqueda no autoriza automáticamente el piloto. **Piloto MRT NO AUTORIZADO; 0005D sigue abierta; no hay modelos aprobados.**


## Compuerta de equivalencia histórica de Caterpie 010: PARTIAL

[Informe](DOT_TO_CHATGPT/REPORTS/2026-12-08_0005D_COMPUERTA_HISTORICA_010.md) · [Manifiesto SHA-256](DOT_TO_CHATGPT/LOGS/2026-12-08_0005D_COMPUERTA_HISTORICA_010/MANIFEST.json). Publicación verificada byte a byte en `29db50696e8a3a4d5fbef5646d1a8b629d3180e4`.

El Full de Range-010 y el control experimental OM reproducen las cuatro muestras focales, pero el DXBC conocido fue registrado al crear el PS en OM010, no al ligarlo a los draws del Full histórico. La etiqueta MRT solo identificaría directamente al escritor de la ejecución instrumentada. La recomendación anterior de piloto queda subordinada a esta compuerta: primero localizar y autenticar una captura o traza original del Full, sin replay. **Piloto NO AUTORIZADO**; no hubo ensayos, no se consultó evidencia privada y 0005D continúa abierta.



## Revisión documental de la sonda de Caterpie — PARTIAL

[Informe](DOT_TO_CHATGPT/REPORTS/2026-12-08_0005D_REVISION_NEUTRALIDAD_010.md) · [SHA-256](DOT_TO_CHATGPT/LOGS/2026-12-08_0005D_REVISION_NEUTRALIDAD_010/MANIFEST.json). Archivos verificados byte a byte en `916e1396bf1a8d6d29b33d0dbde6283ad8540fd2`. El PS histórico del banco ya evalúa por muestra y usa `SV_SampleIndex`. Una única etiqueta MRT en la misma invocación podría identificar la escritura aceptada; la neutralidad de RT0 sigue sin medir y `SV_Coverage` de entrada no demuestra que la muestra pase profundidad.

El único siguiente paso propuesto, **no autorizado**, es un piloto focal de Caterpie (430,396) m3 con MRT mínimo, sin cambiar RT0 y con parada ante cualquier alteración. No se hicieron ensayos, no se reabrieron las Adendas 07/08, no se consultó Krabby y 0005D sigue abierta.

## A0 Fase 1 completada — registros Full cotejados

[Informe documental](DOT_TO_CHATGPT/REPORTS/2026-12-08_0005D_A0_FASE_1_010_011.md) · [Recibo](DOT_TO_CHATGPT/LOGS/2026-12-08_0005D_A0_FASE_1_010_011/Recibo.json) · [SHA-256](DOT_TO_CHATGPT/LOGS/2026-12-08_0005D_A0_FASE_1_010_011/MANIFEST.json). Tres archivos verificados byte a byte en el commit `3ae7a8d2993f95703c8768d22b2d7761a20ae52b`. Los controles Full históricos de (430,396) m3 y (322,288) m2 pueden reutilizarse; atribución del fragmento de color **PARTIAL** porque no quedó capturada en la misma escritura del RGB histórico.

La autorización cubrió únicamente la Fase 1 documental. No se repitió Full, ni se ejecutaron GPU, builds, Blender o renders. **Fase 2 en espera de autorización expresa:** se propone un solo piloto de sonda en Caterpie, con parada si cambia el RGB histórico u otro valor de control. Sin ampliación, sin acceso a Krabby, producción intacta y 0005D abierta.

## Propuesta técnica 010/011 — antecedente de Fase 1

[Propuesta de atribución de Full y validación independiente](DOT_TO_CHATGPT/REPORTS/2026-12-08_0005D_PROPUESTA_TECNICA_010_011.md) · [Manifiesto SHA-256](DOT_TO_CHATGPT/LOGS/2026-12-08_0005D_PROPUESTA_010_011/MANIFEST.json). Ambos archivos verificados byte a byte en el commit `75ac60f689ba24495ff0b1d10ccef692a703012c`. Solo propuesta documental: no se ejecutaron ensayos, no se cambió producción ni se consultó evidencia privada.

La propuesta queda preservada como antecedente. El propietario limitó A0 a la revisión de registros existentes; se aplicó ese alcance y el resultado consta arriba. Fases experimentales y validación por vista/material no autorizadas.

## Alcance confirmado por el propietario

[Decisión y evaluación documental](DOT_TO_CHATGPT/REPORTS/2026-12-08_0005D_DECISION_ALCANCE_010_011.md). La evaluación actual solo incluye Caterpie (010) y Metapod (011): **PARTIAL, sin cierre técnico**. Quedan parciales la atribución de los dos controles de color históricos y la validación independiente de vistas, materiales y regresiones. El empate de Metapod (Adenda 08) permanece cerrado en su muestra.

**Krabby (098): investigación separada, pendiente y privada.** El criterio original 12.5/Fase B se conserva para su futuro seguimiento; no condiciona la evaluación de 010/011, pero tampoco se da por satisfecho. La auditoría 0005D global permanece abierta mientras Krabby esté pendiente. No acceder a sus pruebas privadas, resumirlas, publicarlas ni ejecutar ensayos. Sin aprobación de modelos, cambios en producción ni ensayos nuevos.

## Adenda 09 publicada y verificada — matriz de cierre 0005D

[Informe](DOT_TO_CHATGPT/REPORTS/2026-12-08_0005D_ADENDA_09_MATRIZ_CIERRE.md) · [Matriz de 30 filas](DOT_TO_CHATGPT/LOGS/2026-12-08_0005D_ADENDA_09/MatrizCierre.json) · [Manifiesto SHA-256](DOT_TO_CHATGPT/LOGS/2026-12-08_0005D_ADENDA_09/MANIFEST.json). Los tres archivos coinciden byte a byte con la publicación de evidencias `e6e49c621a779470524ab1e8dc555364ba9663a1` en main. No se ejecutó ningún ensayo ni se accedió a material privado de Krabby; producción y originales intactos.

- **Criterios originales §12:** PASS 12.2, 12.3, 12.4 y 12.6–12.10, con los límites de la matriz; PARTIAL 12.1 por pines/estado histórico incompletos; EXCLUDED_BY_LATER_SCOPE 12.5 (Krabby). Los PASS de métodos y entrega parcial no aprueban Pokémon.
- **Fase A:** siguen parciales la identidad del escritor RGB y el muestreo del Full histórico en los puntos originales (430,396) m3 y (322,288) m2. El empate de Metapod en (547,437) m0 quedó cerrado por Adenda 08; es otro punto. PASS focal de cobertura y política Eye en los casos documentados, UV con causa principal acotada y promedio histórico opcional no reproducible. SUPERSEDED: continuar minimizando e igualar color antes de cobertura en Krabby.
- **Veredicto de la entrega histórica 09:** no bastaba para cerrar 0005D. El propietario ya confirmó la separación de alcances indicada arriba. Persiste la falta de validación independiente de vistas, materiales y regresiones (Adenda 07 §10); la decisión no autoriza nuevos ensayos ni equivale a superar 12.5.

**Última auditoría completada:** **0005C**: [informe completo](DOT_TO_CHATGPT/REPORTS/2026-12-08_0005C_TRIANGULOS_Y_BODY00.md), [datos](DOT_TO_CHATGPT/LOGS/2026-12-08_0005C/), [reproducción](DOT_TO_CHATGPT/CODE_SNAPSHOTS/2026-12-08_0005C/REPRODUCIR.md).

**Adenda experimental cerrada más reciente:** [Adenda 08 — Certificación de profundidad de Metapod](CHATGPT_TO_DOT/INSTRUCTIONS/0005D_ADENDA_08_CERTIFICACION_PROFUNDIDAD_METAPOD.md). Resultado **DEPTH_TIE_CONFIRMED**. En la muestra 0 de Metapod 135° ambos triángulos cubren (547.375,437.125) y producen D32 `0x3f7eb60d` antes del test. Gana #2531 con LESS_EQUAL; coinciden las cuatro muestras con la Adenda 07 en las tres réplicas. [Informe](DOT_TO_CHATGPT/REPORTS/2026-12-08_0005D_ADENDA_08_PROFUNDIDAD_METAPOD.md), [datos](DOT_TO_CHATGPT/LOGS/2026-12-08_0005D_ADENDA_08/), [reproducción](DOT_TO_CHATGPT/CODE_SNAPSHOTS/2026-12-08_0005D_ADENDA_08/). Los 12 archivos fueron verificados byte a byte en el commit de evidencias `a7802ec735fe20397c070852f9d81b57d8e9c93d`. Sin cambio de producción ni aprobación visual; 0005D sigue abierta.

**Publicación parcial 0005D:** 42 ejecuciones focales publicadas, 21 por especie (010 y 011), con tres réplicas por cada uno de siete modos. La publicación parcial no cierra 0005D ni aprueba modelos.

**Commit del puente que añadió la instrucción 0005D:** 0ff3ff66a22820213b64d3303f0df1282185d645. La instrucción toma como baseline verificado la publicación 0005C 41a7d8668549d312d1f70d71905035dab78d52a2. La adenda prioritaria sobre la cobertura puntual de Krabby se añadió en el commit 03315000a95279c8e513415a57e0f0853129cb43; prevalece sobre la Fase B anterior para los nuevos ensayos de Krabby 47°.

- **Caterpie 010:** la publicación parcial 0005D repitió tres veces cada modo en el punto (430,396), muestra 3, 180°. Full/Split 98 = [204,198,120,255]; Only 98 = [79,113,59,255] con la misma profundidad; Cut 98 = [247,228,142,255]. El triángulo 98 contribuye al resultado, pero el RGB de Full no queda explicado por el candidato aislado. La reconstrucción CPU señala triángulo 112 como posible solapamiento, sin demostrarlo. Adenda 02: conservar un único DrawIndexed y minimizar el conjunto de triángulos que reproduce Full.
- **Metapod 011:** la publicación parcial 0005D repitió tres veces cada modo en el punto (322,288), muestra 2, 135°. Full/Split 148 = [211,219,197,255]; Only 148 = [123,150,66,255] con la misma profundidad; Cut 148 = [181,215,118,255]. BodySpc triángulo 1107 reproduce el color de fondo observado al retirar Eye 148, pero no explica el RGB de Full. El triángulo 76 no contiene la muestra según la reconstrucción CPU. Adenda 02: conservar un único DrawIndexed y minimizar el conjunto de triángulos que reproduce Full.
- **Krabby 098:** en 0005C, el punto (436,332), muestra 2, 47°, telemetría focal triángulo 7/programa 1, UV DX11 aproximada (0.43123555, 0.63424140), RGB [229,229,229]. El usuario ha identificado una posible desigualdad de cobertura: DX11 toma una muestra puntual de Body00, mientras la referencia Blender actual promedia seis rayos (cinco Body00 y uno Body01); además, los cuatro texeles DX11 consultados serían del mismo gris. Este diagnóstico aún debe verificarse por Dot. La adenda prioritaria de 0005D ordena comparar un único rayo Blender en la posición subpíxel equivalente antes de comparar color. Los nuevos ensayos de Krabby permanecen en local y no se publican en el puente. El filtro sigue NO APROBADO; el delta previo de 14/255 queda no comparable por cobertura, no corregido.
- El desempate global de profundidad se descarta como corrección. No hay un modelo aprobado, integración ni ampliación de catálogo. El alcance original incluía 010, 011 y 098; la evaluación actual es solo 010/011. Venomoth queda aparcado.
- El usuario ha aprobado la investigación aislada 0005D y la publicación en el puente de informes, código propio de auditoría, telemetría numérica saneada, hashes y comparativas derivadas no protegidas. No autoriza cambios en producción, originales, Koffing, Ruta B, recursos protegidos ni interrupción de procesos activos. Las pruebas privadas nuevas de Krabby permanecen fuera del puente por instrucción expresa y no forman parte de la Adenda 02.

**Resultado de la Adenda 02 (entrega parcial verificada):** [informe](DOT_TO_CHATGPT/REPORTS/2026-12-08_0005D_ADENDA_02_MINIMIZACION_CONTRIBUCIONES.md), [datos](DOT_TO_CHATGPT/LOGS/2026-12-08_0005D_ADENDA_02/), [reproducción y manifiesto](DOT_TO_CHATGPT/CODE_SNAPSHOTS/2026-12-08_0005D_ADENDA_02/). Evidencia: 349ec64c4151cb94ce78d098058da3068e084abc. El clon de IA sin máscara reprodujo el original en las dos especies, con un único DrawIndexed. Caterpie: 98, 111 y 112 forman un conjunto 1-minimal para la muestra focal, sin equivalencia visual general. Metapod: 19 primitivas reproducen la muestra en tres procesos, pero falta demostrar minimalidad. 0005C sigue siendo la última auditoría completada; ningún modelo aprobado.

**Continuación verificada de la Adenda 02:** [informe](DOT_TO_CHATGPT/REPORTS/2026-12-08_0005D_ADENDA_02_CONTINUACION.md), [106 ejecuciones nuevas](DOT_TO_CHATGPT/LOGS/2026-12-08_0005D_ADENDA_02/011-Continuacion.json), [manifiesto SHA-256](DOT_TO_CHATGPT/CODE_SNAPSHOTS/2026-12-08_0005D_ADENDA_02/MANIFEST_CONTINUACION.json). Commit 7607b203ec13ac005633eae0298ce6c1bc935ef5. El bloque posterior sustituye el resultado provisional de 19: Metapod tiene un conjunto 1-minimal de nueve primitivas para la tupla leída en el punto focal. Tres réplicas para el conjunto y cada retirada individual. Las cuatro muestras y el resolve del píxel coinciden en el banco; esto no valida de forma independiente la lectura MSAA. Caterpie conserva el resultado focal anterior. La auditoría 0005D y la aprobación visual permanecen abiertas.

**Adenda 04 — antecedente operativo:** [instrucción](CHATGPT_TO_DOT/INSTRUCTIONS/0005D_ADENDA_04_PRIORIDAD_MSAA_Y_DIAGNOSTICO_TEXTURAS.md), commit b2a4753eccd88307c3f32dc4bdb5e232019ca17c. Su prohibición de nuevas minimizaciones de triángulos sigue vigente. La validación MSAA posterior se documenta en Adendas 03–05; la cola actual ya no es repetir A–F ni WARP, sino atribuir los residuos indicados en Adenda 06. Krabby permanece excluido y sus pruebas privadas no se publican. Sin cambios en producción ni originales.

**Resultado verificado de Adendas 03/04:** [informe](DOT_TO_CHATGPT/REPORTS/2026-12-08_0005D_ADENDA_03_VALIDACION_READBACK_MSAA.md), [datos por muestra](DOT_TO_CHATGPT/LOGS/2026-12-08_0005D_ADENDA_03/), [manifiesto y reproducción](DOT_TO_CHATGPT/CODE_SNAPSHOTS/2026-12-08_0005D_ADENDA_03/). Commit de 42 archivos verificados: 29c94cbe0dbc74a0833640a38cbb11f5933b4ef0. Los dos lectores concuerdan bajo el mismo contrato MSAA. La diferencia se reproduce antes de resolver y depende del flag SHADER_RESOURCE en la superficie de color, no de añadirlo solo en depth. En Full focal, el delta RGB frente a Blender pasa de 125 a 0/255 en Caterpie y de 132 a 1/255 en Metapod. No se ha certificado un mecanismo interno ni corregido producción. Próximo paso: fijar el contrato en una copia del banco y comprobar solo vistas/materiales afectados, sin minimización. Auditoría 0005D y aprobación visual general aún abiertas; 0005C sigue siendo la última auditoría completada.

**Adenda 05 completada experimentalmente:** [instrucción](CHATGPT_TO_DOT/INSTRUCTIONS/0005D_ADENDA_05_CAPACIDADES_FORMATO_Y_CONTROL_WARP.md), commit de instrucción f504ee6e587409a8a8002bde4416cd9c8214d1fa; [informe](DOT_TO_CHATGPT/REPORTS/2026-12-08_0005D_ADENDA_05_CAPACIDADES_Y_WARP.md), evidencias commit 97437be2280d3277c7cae542bdb1c77c92d3a9f4. NVIDIA y WARP admiten el contrato 4× y posiciones de muestra iguales. En 12 controles, WARP no cambia al habilitar SRV; NVIDIA sí. Esto acota la divergencia a la ruta probada, sin demostrar un defecto del driver. El flag experimental mejora mucho las vistas 010/180° y 011/135°, pero quedan máximos de 57/255 y 24/255; Metapod tiene cinco muestras nuevas >2/255 y su imagen resuelta empeora ligeramente. No se integra en producción.

**Adenda 05 y continuación de Adenda 04 verificadas:** [informe](DOT_TO_CHATGPT/REPORTS/2026-12-08_0005D_ADENDA_05_CAPACIDADES_Y_WARP.md), [datos](DOT_TO_CHATGPT/LOGS/2026-12-08_0005D_ADENDA_05/), [manifiesto y reproducción](DOT_TO_CHATGPT/CODE_SNAPSHOTS/2026-12-08_0005D_ADENDA_05/). Commit de 19 archivos verificados: 97437be2280d3277c7cae542bdb1c77c92d3a9f4. NVIDIA y WARP admiten el contrato exacto 4×, calidad 0 y mismas posiciones de muestra. WARP no cambia al habilitar SRV en color en los 12 ensayos; no implica defecto del driver. En las vistas de Caterpie 180° y Metapod 135° con el flag de color, se recuperaron 427 y 1609 muestras dentro de 2/255, respectivamente, con profundidad y cobertura idénticas. Metapod tiene 5 nuevos residuos sobre 2/255 y su métrica resuelta baja ligeramente. Quedan máximos de 57/255 y 24/255. Sin aprobación visual general ni cambios en producción. La auditoría 0005D permanece abierta y 0005C sigue siendo la última completada.

**Adenda 06 ejecutada y publicada con resultado PARTIAL:** [instrucción](CHATGPT_TO_DOT/INSTRUCTIONS/0005D_ADENDA_06_DIAGNOSTICO_RESIDUOS_POST_SRV.md); [informe y evidencias](DOT_TO_CHATGPT/REPORTS/2026-12-08_0005D_ADENDA_06_RESIDUOS_POST_SRV.md). El detalle verificado se conserva en la sección de resultados que sigue. Adenda 07 fue su continuación.

## Adenda 06 publicada y verificada: resultado PARTIAL

[Informe](DOT_TO_CHATGPT/REPORTS/2026-12-08_0005D_ADENDA_06_RESIDUOS_POST_SRV.md) · [datos de las 23 muestras](DOT_TO_CHATGPT/LOGS/2026-12-08_0005D_ADENDA_06/) · [manifiesto y reproducción](DOT_TO_CHATGPT/CODE_SNAPSHOTS/2026-12-08_0005D_ADENDA_06/). Se verificaron byte a byte los 28 archivos del commit de evidencia 81eb9f5bb4738a63e8a6d59c3e15a3de9e2eb5ec antes de actualizar este contexto.

- GPU NVIDIA; MSAA 4× con el contrato experimental SRV fijado. Las 12 ejecuciones focales retienen el RGBA y la profundidad de referencia antes del resolve (384 comprobaciones). Identidad leída en el mismo draw/invocación.
- Caterpie 180°, (395,124) m2: DX11 BodySpc #32, Blender Body00 #324 (GLB). Metapod 135°, (547,437) m0: DX11 BodySpc #2531, Blender BodySpc #1900 (GLB). En ambos el primer desacuerdo es IDENTITY, no se ha determinado aún la causa exacta de selección.
- Metapod Eye: siete muestras COLORSPACE con UV fijas en ambas rutas; el sRGB se decodifica en distinto orden respecto al filtrado. En (322,290) m1 también hay diferencia UV anterior. Trece residuos de la comparativa antigua no se reproducen por encima de 2/255 con el rayo puntual: UNRESOLVED respecto a su origen en el promedio histórico.
- No se integró ningún cambio ni se ampliaron pruebas. 0005D sigue abierta, 0005C sigue siendo la última auditoría completada. No se aprueba el SRV para producción.

**Adenda 07 ejecutada y publicada con resultado documentado:** [instrucción](CHATGPT_TO_DOT/INSTRUCTIONS/0005D_ADENDA_07_RASTERIZACION_Y_COLORSPACE.md); [informe y evidencias](DOT_TO_CHATGPT/REPORTS/2026-12-08_0005D_ADENDA_07_RASTERIZACION_COLORSPACE.md). B tiene PASS focal, C atribuye la causa principal; la duda de profundidad pendiente en ese informe se resolvió luego en Adenda 08.

## Adenda 07 publicada y verificada

[Informe](DOT_TO_CHATGPT/REPORTS/2026-12-08_0005D_ADENDA_07_RASTERIZACION_COLORSPACE.md) · [datos](DOT_TO_CHATGPT/LOGS/2026-12-08_0005D_ADENDA_07/) · [scripts y SHA-256](DOT_TO_CHATGPT/CODE_SNAPSHOTS/2026-12-08_0005D_ADENDA_07/). Se verificaron byte a byte los 25 archivos del commit de evidencia 9f14945b59c073edde225a62969c387485fccd62 antes de actualizar este contexto.

- **A — cobertura identificada en ambos puntos:** clip post-VS medido y tres réplicas neutras por especie. Con ajuste a 1/256 px, Caterpie pierde cobertura en Body00 #324/#327 y gana BodySpc #32; en Metapod entran caras más cercanas y la GPU elige BodySpc #2531 por delante de #1900. COVERAGE_EDGE_RULE en ambos. El posible empate 1902/2531 no se certifica sin D32 real del candidato que pierde.
- **B — PASS experimental:** Eye con UNORM, filtrar y luego decodificar sRGB, reproduce exactamente RGBA8 de Blender en las siete muestras × tres réplicas. Máximo error lineal 0,000434. BodySpc sin cambios; control Caterpie fijado, no repetido.
- **C — causa principal atribuida:** atributos UV de esquina y Mapping coinciden. El ajuste subpíxel explica el 92,784 % del desplazamiento U en (322,290) m1; la reconstrucción reproduce la UV GPU a <8e-8.
- **D — NO REPRODUCIBLE:** el recibo histórico no registra las seis posiciones y pesos de Cycles.
- No se integró ningún cambio ni se ampliaron modelos. El flag SRV de color y los modelos no están aprobados para producción. 0005D sigue abierta; 0005C sigue siendo la última auditoría completada.

## Adenda 08 cerrada experimentalmente — Metapod

- Se observó el empate en la GPU, no se dedujo de CPU. #1902 y #2531 cubren la misma muestra y su pre-test es idéntico bit a bit (`0x3f7eb60d`), un ULP por debajo de la predicción CPU de 07. #2531 es posterior en el mismo DrawIndexed, gana con LESS_EQUAL y deja el mismo D32 final.
- Tres réplicas seriales, neutralidad 12/12 medidas (RGBA8, D32, cobertura, identidad y patrón de muestra). La vista privada era D32FS8, stencil desactivado; no se cambió el formato.
- No se repitieron Caterpie, Eye/color, UV, WARP ni minimización. Krabby sigue excluido y privado. Esta certificación es focal y no modifica las restricciones permanentes.

## Proyecto local activo

Último baseline local documentado: F:/StadionLab/StadiumHD_Renderer_004, rama stadium-hd-audit-004, SHA 1134f29ed80cef583707f9cbe367f70c0ddc32d5.

Este SHA es una referencia histórica, no una afirmación del estado local actual. Dot debe comprobar ruta, rama, HEAD, git status, cambios locales, procesos activos y hashes antes de cada nueva operación. El trabajo del proyecto local permanece fuera de este repositorio puente.

## Auditoría 0003 — resultados verificados publicados

### Cámara y dibujo

- Especies: Caterpie 010, Metapod 011 y Krabby 098.
- Pose: bind/reposo, sin clips.
- Resolución: 900 × 650.
- Vistas: 0°, 47°, 135° y 180°.
- Matrices DX11 observadas: 4/4 por especie, 12 en total.
- Error máximo de proyección: 0,000295 píxeles.
- Diferencia máxima de matriz normalizada: 0,000001650.
- Primitivas esperadas/reales por vista: Caterpie 6/6, Metapod 2/2, Krabby 4/4.
- 72 capturas DX11 y 288 eventos DrawIndexed en seis pases.
- 52 renders Blender.
- 92/92 comprobaciones automatizadas en la auditoría 0003.

Las 48 llamadas descritas en el resumen de un subconjunto son 24+8+16 para las cuatro vistas de los tres Pokémon; no son 48 por especie ni 48 por primitiva.

### Silueta: distinguir las referencias

El IoU estricto de **0,9999557–1** es la comparación de DX11 con un raster independiente de triángulos, con muestreo compatible y resolve medido. **No es una comparación directa DX11 frente a Blender Cycles nativo.**

El IoU inicial DX11/Cycles nativo publicado en la tabla de 0003 fue:
- Caterpie: 0,9930558–0,9941357.
- Metapod: 0,9949494–0,9964684.
- Krabby: 0,9864076–0,9882293.

La discrepancia principal se atribuyó a cobertura/filtrado de borde y resolve, no a ausencia de geometría ni a una cámara incorrecta. El patrón de posiciones 4× usado por el raster independiente debe tratarse como hipótesis/modelo hasta demostrarlo con una prueba independiente de las muestras reales del dispositivo.

### Base Color: separar 1× y 4×

Resultados armonizados de la prueba diagnóstica **1×**:

| Pokémon | Píxeles interiores dentro de 2/255 |
|---|---:|
| Caterpie | 99,971–99,991 % |
| Metapod | 99,588–99,945 % |
| Krabby | 99,625–99,907 % |

En Caterpie se probó un candidato aislado: SRV UNORM para el atlas de la fixture y decodificación sRGB después de Sample. En 41 puntos UV, interpolar primero bytes codificados y decodificar después reprodujo Blender dentro de ±2 en 40/41; decodificar antes de interpolar reprodujo 0/41. Es evidencia para ese atlas/configuración, no una regla general de importación.

Metapod y Krabby no recibieron cambios en su código de material. Sus cifras armonizadas proceden de la prueba diagnóstica de filtro y MSAA 1×.

Resultados diagnósticos **4×** frente a Cycles con filtro estrecho:
- Caterpie: 96,14–98,71 %.
- Metapod: 98,13–99,07 %.
- Krabby: 97,97–98,67 %.

Estas cifras no constituyen una referencia 4× equivalente por muestra. La comparación de color 4× sigue abierta.

### Residuo de Caterpie

En Caterpie, vista 180°, permanece una diferencia máxima de **112/255** en un canal incluso después del candidato 0003. El informe publicado no contiene una coordenada exacta ni una traza completa por muestra. Debe localizarse y atribuirse en 0004; no ocultarlo mediante erosión ni excluirlo del informe.

## Estado de aprobación

**Ninguno de los tres Pokémon está aprobado visualmente.**

- Cámara/encuadre: verificados para las doce vistas.
- Inventario de primitivas: verificado para las doce vistas.
- Silueta: coincidencia alta frente al raster independiente con muestreo compatible; no equivale a paridad directa con Cycles nativo.
- Alpha: los doce materiales de este banco son opacos; no se ha certificado BLEND/MASK ni otros materiales.
- Base Color: cifras 1× armonizadas disponibles; la referencia 4× por muestra sigue pendiente.
- Caterpie: residuo 112/255 sin atribución completa.
- Revisión visual final: pendiente.
- Fase F y ampliación del catálogo: BLOCKED hasta cerrar esta validación.

## Instrucción 0004 — histórico

La instrucción 0004 fue el encargo anterior y dio lugar a las auditorías posteriores 0004, 0005, 0005B y 0005C. Su lista original se conserva en el archivo de instrucción, pero no debe tratarse como una cola pendiente ni repetirse completa. La prioridad vigente es exclusivamente la instrucción 0005D enlazada arriba.

## Histórico y referencias

Las auditorías y las instrucciones anteriores se conservan como histórico. Si una sección antigua contradice el estado actual, prevalece la evidencia más reciente de 0005C y el alcance autorizado por el usuario.

- [Auditoría 0003: cámara, silueta y materiales](DOT_TO_CHATGPT/REPORTS/2026-12-07_0003_SILUETA_CAMARA_Y_MATERIALES.md)
- [Respuesta a la revisión 0003](DOT_TO_CHATGPT/REPORTS/2026-12-07_0003_A_RESPUESTA.md)
- [Snapshot y manifiesto 0003](DOT_TO_CHATGPT/CODE_SNAPSHOTS/2026-12-07_0003/)
- [Logs y métricas 0003](DOT_TO_CHATGPT/LOGS/2026-12-07_0003/)
- [Instrucción 0001](CHATGPT_TO_DOT/INSTRUCTIONS/0001_INICIO_DOT.md)
- [Instrucción 0002](CHATGPT_TO_DOT/INSTRUCTIONS/0002_AUDITORIA_03C_Y_SIGUIENTE_FASE.md)
- [Instrucción 0003](CHATGPT_TO_DOT/INSTRUCTIONS/0003_VALIDACION_SILUETA_CAMARA_Y_MATERIALES.md)
- [Instrucción 0004](CHATGPT_TO_DOT/INSTRUCTIONS/0004_CIERRE_COLOR_4X_Y_RESIDUOS.md)
- [Instrucción activa 0005D](CHATGPT_TO_DOT/INSTRUCTIONS/0005D_RECONCILIACION_FRAGMENTO_UV_TEXEL.md)
- [Adenda 02 histórica 0005D — Minimización de contribuciones](CHATGPT_TO_DOT/INSTRUCTIONS/0005D_ADENDA_02_MINIMIZACION_CONTRIBUCIONES.md)
- [Adenda 03 — Validación de lectura MSAA](CHATGPT_TO_DOT/INSTRUCTIONS/0005D_ADENDA_03_VALIDACION_READBACK_MSAA.md)
- [Adenda 04 histórica — Prioridad MSAA y diagnóstico de texturas](CHATGPT_TO_DOT/INSTRUCTIONS/0005D_ADENDA_04_PRIORIDAD_MSAA_Y_DIAGNOSTICO_TEXTURAS.md)
- [Adenda 05 — Capacidades del formato y control WARP](CHATGPT_TO_DOT/INSTRUCTIONS/0005D_ADENDA_05_CAPACIDADES_FORMATO_Y_CONTROL_WARP.md)
- [Adenda 06 histórica — Diagnóstico de residuos post-SRV](CHATGPT_TO_DOT/INSTRUCTIONS/0005D_ADENDA_06_DIAGNOSTICO_RESIDUOS_POST_SRV.md)
- [Adenda 07 — Rasterización y política sRGB](CHATGPT_TO_DOT/INSTRUCTIONS/0005D_ADENDA_07_RASTERIZACION_Y_COLORSPACE.md)

## Protección permanente

- No modificar los originales Blender/GLB, texturas, UV, esqueletos o animaciones para maquillar comparativas.
- No modificar Koffing ni la Ruta B.
- No reemplazar ni modificar el ejecutable principal o renderer de producción.
- No interrumpir procesos activos.
- No subir ROMs, binarios del juego original ni recursos protegidos de terceros.
- No sobrescribir informes, snapshots o logs anteriores.
- No declarar aprobación por compilación, visibilidad, pruebas sintéticas o un porcentaje agregado.
- Si una operación no puede aislarse, detener esa operación y documentar el bloqueo.

## Actualización verificada — auditoría 0004

[Auditoría 0004: color 4× y residuos](DOT_TO_CHATGPT/REPORTS/2026-12-08_0004_COLOR_4X_Y_RESIDUOS.md). Se reprodujo 0003. Para el adaptador DX11 medido se observaron las cuatro posiciones y, en doce vistas, los cuatro buffers RGBA/profundidad; el resolve se reprodujo byte a byte. El máximo histórico de Caterpie (449,483; 180°) es un empate D32FS8 entre Body02 y BodyVco01 a 1×; a 4× coinciden las cuatro muestras y el resolve en ese píxel. Las métricas 4× globales aún no pasan por muestra en las cuatro vistas de ninguna especie, aunque varias imágenes resueltas sí superan el objetivo. La regla de perfil automático permanece bloqueada si los metadatos de origen no prueban el dominio de filtrado. Sin integración en producción, sin aprobaciones visuales, sin abrir F ni ampliar el catálogo.

## Actualización verificada — auditoría 0005

[Auditoría 0005: material, UV y filtrado](DOT_TO_CHATGPT/REPORTS/2026-12-08_0005_MATERIAL_UV_FILTRADO.md). Se completó la comparación factorial de Caterpie y la comparación original/por muestra en Metapod y Krabby. La evaluación por muestra y el dominio del filtro aportan efectos distintos; obligar mip 0 no elimina todos los residuos. Se trazaron los puntos críticos de los tres materiales en GPU y Blender. Algunos desvíos ya aparecen en las UV; otros son sensibles a la instrucción de muestreo. Ningún modelo se aprobó visualmente ni se amplió el catálogo. Continuar con captura de UV, derivadas, texeles y color simultáneos solo en puntos focales antes de generalizar.

## Actualización verificada — auditoría 0005B

[Control con una sola DLL y lectura focal](DOT_TO_CHATGPT/REPORTS/2026-12-08_0005B_CONTROL_MISMA_DLL_Y_MRT.md). Body00 mejora al activar el perfil de filtrado experimental sin recompilar; 38 de 539.821 muestras no objetivo repetibles aún difieren más de 2/255. La lectura MRT demuestra que en ciertos puntos cambia el triángulo observado y el color a igual profundidad, de modo que no se debe usar siempre un pase de ID aparte como identidad del fragmento de color. Continúan pendientes la clasificación de las 38 muestras y la paridad de los tres controles. No desplegado.
