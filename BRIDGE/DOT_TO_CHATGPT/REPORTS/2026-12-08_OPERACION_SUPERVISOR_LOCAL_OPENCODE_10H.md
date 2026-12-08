# Operación supervisada de OpenCode — preflight y cierre de esta activación

**2026-12-08 · BLOCKED — misión no iniciada.** Se comprobó el supervisor que ya existe, se preparó un núcleo de mejora aislado y se probó el cambio por cuota con simulaciones. El supervisor instalado sigue activo; su cola anterior está agotada y su sesión está inactiva. No se lanzó una segunda instancia, no se tocó su cola y no se envió un objetivo nuevo.

## 1. Qué existe y qué se reutiliza

| Componente | Evidencia y decisión |
|---|---|
| Supervisor Python de Calvo, `ejecutar_campana_opencode_3d.py` | Inspeccionado sin ejecutar. Tiene estado atómico, lock, control en segundo plano, tiempos máximos e inspección independiente de resultados. Su integración tiene accesos/tareas específicos de Calvo, fases Godot/Blender, timeout con terminación forzada y no clasifica los 429 como la misión nueva. Se reutilizan las ideas, no se ejecuta ni se copia su configuración de proveedores. |
| Supervisor de Stadium v2 | Vive bajo su guardián, con mutex, heartbeat, estado durable, diario, catálogo público y reglas estrictas de coste cero, enfriamiento por cuota, huellas por bloque y persistencia de intención antes de enviar `/goal`. Su API usa la sesión dedicada ya existente. Los marcadores de pausa/cancelación se conservan intactos. |
| Límites constatados del v2 | Cola 004–006 codificada, sin ingestión de una misión nueva ni límite de 10 h por misión. Avanza en base a candidatura con `DELIVERY.json`, no a validación independiente (demostrado con transporte falso). La salida de otros errores no distingue todos los casos pedidos y el guardián puede reponer el proceso antiguo. No se puede activar otra cola al lado. |
| Instalación | Python 3.12.10 y OpenCode v2.4.2. La ayuda real de `run` enumera `--model`, `--format json`, `--session`, `--continue` y `--server`; no enumera `--pure` ni `--dir`. No se reutiliza a ciegas la línea de comandos antigua. [Documentación CLI](https://opencode.ai/docs/cli/) · [Changelog](https://opencode.ai/changelog). |
| Proyecto | Baseline del renderer `stadium-hd-audit-004`, HEAD `1134f29ed80cef583707f9cbe367f70c0ddc32d5`; ya tenía contenido no rastreado en otra carpeta de trabajo, conservado. La rama de candidatos antigua tiene sus tres entregas sin integrar. Solo se escribió en el candidato nuevo separado y el puente `main`. |

### Evidencia de trabajo anterior, no de esta misión

El diario antiguo registra 429 de MiMo, DeepSeek e Hy4 y cambios confirmados a Hy4 y luego SubQ. No registra como cambio explícito la entrada inicial a DeepSeek así que no se cuenta como tal. Los tres bloques anteriores dejaron entregas cuya huella actual coincide con el diario: 004 (13 archivos), 005 (14), 006 (14). El mecanismo antiguo **sí produjo archivos**, pero quedaron para revisión, no son entregables de Caterpie ni pruebas de una ejecución nueva de diez horas.

## 2. Catálogo y controles reales

Cadena exacta constatada en el servidor local cuando el catálogo respondió completo:
`opencode/mimo-v2.6-flash-free` → `opencode/deepseek-v4.1-flash-free` → `opencode/hy4-flash-free` → `opencode/subq-savant-1.4-free`. Coincide con los nombres de [OpenCode Console](https://opencode.ai/docs/console/models/). Se verificó localmente modalidad pública, estado, herramientas y coste cero de entrada, salida y caché. Catálogo ≠ cuota utilizable. Para cualquier futura ejecución se limitarían las entradas a evidencia pública saneada: la documentación indica retención para algunos modelos gratuitos.

| Control UTC | Estado de la misión nueva | Supervisor / trabajador dedicado | Catálogo, cuota, evidencia e intervención |
|---|---|---|---|
| 08-12 05:53–05:54, preflight | BLOCKED | Guardián 26464, supervisor 34648 y servidor 26376 vivos. Sesión previa no ocupada; último modelo SubQ, sin objetivo activo. | `/model` devolvió 140 entradas sin los cuatro IDs exactos. No se infiere agotamiento global. Solo lectura; se prepararon simulaciones y expediente aislado. |
| 08-12 05:55:10, recontrol | BLOCKED | Mismos procesos; heartbeat 05:55:07; ningún trabajador de la misión nueva. | `/model` devolvió 152 entradas y reaparecieron 4/4 IDs elegibles. No se probó la cuota por inferencia. Última huella de archivo de la cola vieja: 07-12 14:52:20 UTC. Sin solicitud, cambio de modelo, aprobación nueva ni intervención en procesos. |

No hubo inicio de misión, por lo que su reloj de 10 horas **no empezó**. Tiempo de trabajo de OpenCode atribuible a Caterpie: 0. No se registraron despertares de supervisión de una misión en ejecución, ni se afirma haber medido suspensión, cancelación real, trabajo durante intervalos o tiempo productivo de diez horas.

## 3. Preparación y simulaciones

- **v2 instalado:** 10/10 pruebas originales de política y 7/7 pruebas de comportamiento con API falsa. En la misma tarea se observaron los tres saltos por 429 inequívoco, espera sin enviar cuando todos están agotados y no-reenvío al quedar ambigua una admisión. Uno de los siete controles confirma la carencia del v2: avanza al siguiente bloque sin verificador independiente. No se provocó un 429 real.
- **Núcleo aislado Propuesta10H:** 20/20 pruebas repetidas con transporte falso, incluidas las 15 solicitadas en §7: encadenamiento, salida 0 rechazada por verificador, tres fallbacks, espera total, autenticación, timeout, caída, no repetir aprobados, pausa, reanudación, doble arranque, redacción y verificación independiente. También hay controles de límite conservado en recarga, admisión ambigua, rechazo de coste y parada. No es un despliegue. El lock de pruebas de la nueva cola **no excluye por sí solo** al guardián antiguo.
- **Misión aislada lista como entrada, no como trabajo ejecutado:** `0005D-CATERPIE-010-ATTRIBUTION-CANDIDATE`, con prompt único, tres referencias públicas exactas y verificador local de estructura e integridad. Seis controles del verificador dieron el resultado esperado: vacío/no sellado/manipulado/binario inesperado rechazados; sellado y lectura posterior aceptados. La validez técnica sigue requiriendo revisión independiente; un documento que pasa este filtro no aprueba un parche.
- **Pendiente para operación real:** integrar y probar el transporte del OpenCode instalado para correlacionar admisión e identidad de cada intento, detener solo el trabajador propio y hacer respetar el plazo aunque caiga el supervisor; no confundir un proceso/API que responde con avance. Validar un traspaso exclusivo del supervisor instalado sin duplicar la sesión o interferir con otros trabajos. No se reinició el guardián activo ni se modificó su cola para forzar el arranque.

## 4. Consulta y siguiente paso

El estado instalado se consulta con `python -B queue_supervisor.py status` desde el directorio de control de Stadium. Este comando **no** inicia una misión. Los controles existentes `PAUSAR_STADIUM.cmd`, `REANUDAR_STADIUM.cmd` y `CANCELAR_STADIUM.cmd` corresponden a **la cola antigua**, no a una misión 10H ya desplegada. Resultados de preparación: `Propuesta10H/` y `Propuesta10H/mission/`; el estado previo sigue en `profile/queue_v2.json`. Para reproducir las simulaciones: `python -B -m unittest -v test_core` en la propuesta, y `python -B mission/audit_legacy_fake.py` desde la propuesta.

**Recomendación única:** preparar y comprobar el traspaso exclusivo con el adaptador de ejecución antes de activar la misión. No iniciar una segunda sesión ni lanzar el objetivo manualmente como sustituto. La supervisión periódica de la misión real empieza solo cuando exista una ejecución válida.

No se ejecutaron el renderer, GPU, compilaciones, replay, piloto MRT, Blender ni pruebas gráficas. Sin acceso a Krabby ni Adendas 07/08. No se enviaron prompts de inferencia nuevos, ni se modificaron credenciales, perfiles, producción u originales. **El piloto MRT sigue NO AUTORIZADO; 0005D abierta; sin aprobación de modelos.**


---

## 2026-12-08 — Operación V2: supervisor adoptado; encargo no admitido

**Resultado: BLOCKED_NO_ADMISSION.** Se inició un proceso CLI, no un trabajo de inferencia. La sesión dedicada conservó busy=0 e idle=0 y el filtro no registró un identificador de prompt. No se observó inferencia, respuesta de cuota, cambio real de modelo, entrega de Caterpie ni gasto por inferencia. El verificador independiente no tenía una entrega que evaluar. El reloj se armó antes del primer trabajador; eso no prueba diez horas de ejecución.

### Compuertas y traspaso real

- V2 y preflight de V1 consultados en main. No se repitieron indiscriminadamente las 20 pruebas ya publicadas. Batería nueva: 5 regresiones del núcleo, 9 pruebas con procesos falsos reales en Windows, 5 de filtro HTTP, 11 de transporte, 5 del vigía del plazo, 4 de traspaso y una comprobación de la CLI real contra un servidor falso. Se ejercitaron exclusión, reloj no extensible tras reinicio/suspensión/fallback, propiedad de procesos y ausencia de aprobación si el verificador falla. Ninguna simulación utilizó modelos.
- El supervisor inactivo 34648 cedió la cola. El mismo guardián 26464 inició el único supervisor 33828 por el punto de entrada instalado; no se inició otro guardián ni servidor. Servidor 26376 y CLI ajena 18796 conservaron identidad. Cola, registro y tres entregas históricas mantuvieron SHA-256; se preservó copia de recuperación local.
- Se comprobó el catálogo de los cuatro modelos autorizados, no su cuota. El único comando real fue opencode-cli.exe --server <pasarela-local-del-supervisor> run --session <sesión-dedicada> --model opencode/mimo-v2.6-flash-free --format json, con archivo binario de entrada y sin Goal ni interfaz. Trabajador 41252, padre 33828; una sola sesión nueva dedicada, sin duplicados. Run ID y hash de sesión en el control JSON. Inicio del reloj 06:10:56,878666 UTC; plazo durable 16:10:56,878666 UTC. El límite interno del supervisor era ligeramente más conservador.

### Bloqueo verificado y parada selectiva

- La primera simulación pasó porque generaba un evento de sesión inactiva. En una sesión fresca simulada, el filtro convirtió el evento inicial server.connected en un comentario SSE y la CLI no emitió el encargo: 0 admisiones. En el intento real se observó el mismo síntoma de espera sin admisión, sin interceptar ni publicar el flujo global del servidor. Es una causa reproducida en el banco, no una captura del intercambio real.
- Una prueba separada con tubería de texto en Windows convirtió LF a CRLF. Con archivo binario, el método del intento real, la prueba confirmó que el prompt multilínea llegó byte a byte; no hay evidencia de ese segundo fenómeno en el intento real. Una variante solo simulada preservó un mensaje server.connected canónico sin datos globales y dio exactamente un envío, con identidad persistida antes del reenvío. El servidor falso no prueba el ciclo real ni el verificador de entregas.
- Tras comprobar la identidad de la sesión y que no hubo admisión, se aplicó la pausa documentada del supervisor. Se registró la intención de parada, terminó solo el trabajador 41252 y el supervisor quedó en BLOCKED con pausa activa y el intento registrado para reconciliación; sin reintento, nueva sesión ni interrupción remota a otra sesión. Guardián, servidor y proceso ajeno se volvieron a verificar con las mismas identidades. El vigía del plazo quedó armado para la comprobación de seguridad; no hay trabajador ni prompt que cancelar.
- **Siguiente paso único:** validar como cambio aislado el saludo SSE canónico y el ciclo completo de una sesión recién creada con el transporte binario exacto, conservando el filtro, la exclusión y el plazo original. No usar el intento bloqueado ni cambiar de modelo como atajo. Queda detenido en espera de instrucciones.

Solo se publican metadatos saneados y hashes. Piloto MRT **NO AUTORIZADO**; sin GPU, builds, Blender, renders, acceso a Krabby o Adendas 07/08, ni cambios en ejecutable, DLL de producción o originales. 0005D sigue abierta.

---

## 2026-12-08 — V3: validación aislada del handshake SSE

**Resultado: PASS_SIMULATED; cierre V3 pendiente de la CLI nativa (NOT_TESTED).** No se instaló el candidato ni se arrancó el encargo.

**HECHO.** Se tomó copia con SHA-256 del filtro V2. Ante la misma trama inicial, V2 emite un comentario y el candidato emite el tipo server.connected con data vacío. La lectura estática acotada de la CLI muestra el esquema del saludo y la espera del primer evento antes de la admisión. El cambio está limitado al filtro: saludo mínimo una vez por intento, heartbeat preservado, eventos de sesión de tipos explícitos y aislamiento por ID incluso anidado. Los descartes se cuentan sin guardar tramas. No cambian stdin binario, envío, persistencia ni supervisor. El informe de V1 confirma que el supervisor de referencia aportaba persistencia, no un handshake SSE reutilizable.

**PASS_SIMULATED.** 10 controles en 6 pruebas de protocolo, 9 regresiones afectadas y control antes/después. Admisión única, respuesta y cierre, igualdad UTF-8 byte a byte; sin reenvíos ni filtraciones observadas. Backend falso en memoria y cliente Python restringido al loopback y a sus puertos de prueba, sin cliente de proveedor ni ruta al servidor compartido.

**INFERENCIA.** El saludo convertido en comentario explica el bloqueo en simulación. No hay captura del intercambio real V2 que lo certifique como única causa. **HIPÓTESIS pendiente:** el candidato bastará para que la v2.4.2 instalada reciba la respuesta y termine con salida correcta.

**CLI_REAL_AGAINST_MOCK: NOT_TESTED / BLOCKED.** El proceso Windows no disponía de privilegio para aplicar y verificar aislamiento por ejecutable, Windows Sandbox no resultó disponible y WSL no pudo enumerar un entorno utilizable. Un servidor falso por sí solo no garantiza que el binario nativo no alcance otros destinos. No se ejecutó esa prueba ni se modificó la red. **PASS_INSTALLED_ADAPTER: NOT_TESTED**; no se intentó integrar.

**Control final.** Supervisor, guardián, servidor y CLI ajena con las mismas identidades antes y después. Trabajador propio ausente; pausa/BLOCKED, sin admisión ni nuevo intento. Cola histórica, entregas 004/005/006 y archivos de activación protegidos verificados por hash; plazo original 16:10:56,878666 UTC intacto. Ningún contacto con proveedor, comprobación de cuota ni sesión real nueva. Piloto MRT **NO AUTORIZADO**; 0005D abierta. Sin GPU, builds, Blender, renders, producción, originales, Krabby o Adendas 07/08.

**Siguiente paso único:** pasar la prueba pendiente con la CLI instalada en un entorno que demuestre que solo llega al mock. El candidato queda sin desplegar y Caterpie en pausa.

---

## V4: recuperación Goal/API — PASS_SIMULATED; activación no autorizada

15/15 pruebas nuevas con mock HTTP local, sin contactar el servidor compartido ni proveedores. El original del 7 reemitía el Goal después de una cuota confirmada y conservaba la sesión; no hay prueba de que el mero cambio de modelo lo reanude. El candidato conserva un solo Goal y espera si el servidor no demuestra continuación. No se instaló el candidato; Caterpie sigue en pausa con el plazo intacto. [Informe V4](2026-12-08_OPERACION_OPENCODE_10H_V4_GOAL_API.md).
