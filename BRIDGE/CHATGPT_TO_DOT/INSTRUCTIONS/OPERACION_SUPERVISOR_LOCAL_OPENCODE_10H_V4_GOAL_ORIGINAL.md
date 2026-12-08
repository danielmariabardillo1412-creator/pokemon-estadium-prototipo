# Operación OpenCode 10 h — V4: recuperar la arquitectura original Goal/API de Stadium

**Fecha:** 2026-12-08  
**Rama obligatoria del puente:** `main`  
**Proyecto local:** `F:/StadionLab`  
**Directorio de control existente:** `F:/StadionLab/StadiumHD_OpenCode_001`  
**Task ID:** `OPENCODE-GOAL-RECOVERY-V4`  
**Misión futura:** `0005D-CATERPIE-010-ATTRIBUTION-CANDIDATE`  
**Alcance de esta V4:** recuperar y preparar, en una copia candidata, el mecanismo original de Stadium basado en sesión persistente + comando Goal de la API local. NO arrancar todavía la misión real.

---

## 0. Decisión técnica y precedencia

El propietario ha aportado un informe técnico de inspección de la implementación que Codes utilizó realmente. Ese informe distingue tres sistemas:

1. **Pokémon Calvo:** Python lanzaba `opencode run` por caso. No utilizaba Goal. Es una referencia útil para colas de tareas independientes, pero NO es la arquitectura elegida para esta recuperación.
2. **Stadium original, 7 de diciembre:** servidor local de OpenCode Desktop, sesión persistente, envío de Goal mediante API local y rotación de modelos gratuitos dentro de la misma sesión. Esta es la arquitectura de referencia porque existe evidencia de funcionamiento real.
3. **Relevo Stadium del 8 de diciembre / V2-V3:** cambió la admisión a CLI directa y adaptador SSE. V3 pasó sus controles simulados, pero la CLI real no se ejecutó y el relevo quedó bloqueado antes de admitir Caterpie. No debemos seguir invirtiendo en esa ruta para esta misión si el mecanismo original Goal/API está disponible y es compatible.

**Decisión:** prioriza la recuperación del flujo Stadium original del 7 de diciembre. No diseñes otro supervisor desde cero. No conviertas V3 en requisito para Goal/API. Conserva V1, V2 y V3 como antecedentes y evidencias históricas; esta V4 gobierna el siguiente trabajo de recuperación.

La instrucción no autoriza a arrancar Caterpie, crear una sesión real, enviar Goal, provocar inferencias, comprobar cuotas ni modificar el supervisor/guardián/servidor instalados. Esta fase es inspección, adaptación aislada y validación con mock.

## 1. Hechos de la arquitectura original que debes verificar en los archivos

El informe aportado por el propietario describe este flujo:

- Tarea programada de Windows: `StadiumHD-OpenCode-Queue`.
- Guardián: `queue_guardian.py`, lanzado mediante `pythonw.exe`.
- Supervisor: `queue_supervisor.py run`.
- Servidor local: `opencode-cli.exe serve --hostname 127.0.0.1 --port 41687`.
- Cliente de sesión/Goal: `worker.py start`.
- Servidor Desktop inspeccionado: versión de archivo 1.4.4.
- El comando Goal se enviaba a la API local; no dependía de escribir `/goal` en una TUI.

Secuencia descrita:
1. Crear sesión mediante `POST /api/session`.
2. Guardar el ID en `profile/session.json`.
3. Enviar el objetivo mediante `POST /api/session/<id>/command`, con cuerpo `{"name":"goal","text":"<contenido>" }`.
4. Comprobar que la sesión pasa a estado ocupado; una respuesta HTTP aceptada, por sí sola, no demuestra que el trabajo haya empezado.
5. Ante cuota gratuita inequívoca, cambiar el modelo de la MISMA sesión mediante `POST /api/session/<id>/model`, releer la sesión para confirmar el cambio y continuar el mismo Goal pendiente.
6. No crear otra sesión ni reenviar a ciegas si la admisión es incierta.

La implementación original usaba estos IDs de modelos, bajo el proveedor público `opencode`:

- `opencode/mimo-v2.6-flash-free`
- `opencode/deepseek-v4.1-flash-free`
- `opencode/hy4-flash-free`
- `opencode/subq-savant-1.4-free`

La elegibilidad se contrastaba con `/api/model`: proveedor público, estado habilitado/activo o beta, herramientas disponibles y coste cero demostrado para entrada, salida y caché. La presencia en catálogo NO demuestra cuota disponible. No afirmes que estos modelos siguen disponibles o gratuitos sin volver a comprobarlo en el momento de una futura activación.

Política de cuota descrita en el original:
- No tratar cualquier HTTP 429 como cuota gratuita.
- Exigir `error.type == "provider.free-limit"`, `status == 429` y que el mensaje sea posterior al inicio registrado del intento.
- Usar `retryAfterMs` si existe, con un mínimo de 15 minutos; si falta, una hora.
- Guardar enfriamiento independiente por modelo.
- Si no hay modelo elegible, registrar `waiting_quota` y volver a comprobar aproximadamente cada 20 segundos, sin reenviar Goal.
- No utilizar modelos de pago, saldo de pago ni créditos facturables.

**Todo lo anterior es un resumen del informe del propietario, no una autorización para ejecutar llamadas reales. Comprueba los detalles en el código original antes de copiar o modificar nada.**

## 2. Lectura obligatoria y rutas de referencia

Lee completamente:
1. `BRIDGE/CURRENT_CONTEXT.md`.
2. Instrucciones V1, V2 y V3 de esta operación.
3. Informe acumulativo `BRIDGE/DOT_TO_CHATGPT/REPORTS/2026-12-08_OPERACION_SUPERVISOR_LOCAL_OPENCODE_10H.md`.
4. Esta V4.
5. La documentación local `SUPERVISION_STADIUM.md`, si existe.

Inspecciona en modo solo lectura estos archivos de la instalación local:

- `F:/StadionLab/StadiumHD_OpenCode_001/queue_guardian.py`
- `F:/StadionLab/StadiumHD_OpenCode_001/worker.py`
- `F:/StadionLab/StadiumHD_OpenCode_001/queue_supervisor.py`
- `F:/StadionLab/StadiumHD_OpenCode_001/Propuesta10H/Activation/legacy_readonly_1796710173803954000/queue_supervisor.py`
- `F:/StadionLab/StadiumHD_OpenCode_001/SUPERVISION_STADIUM.md`
- `profile/session.json`, `profile/queue_v2.json`, `profile/OWNER_PAUSE.json` y los registros indicados en el informe, solo si existen y sin exponer secretos.

No asumas que las rutas, PIDs o contenidos históricos siguen iguales. Si un archivo no existe, registra el hecho y busca solo dentro del directorio de control indicado; no hagas búsquedas indiscriminadas por todo el disco.

## 3. Fase A — inventario no intrusivo

Antes de editar o ejecutar:

1. Comprueba el estado actual de Windows Task Scheduler para `StadiumHD-OpenCode-Queue`.
2. Inspecciona procesos, PID, hora de creación, ejecutable, línea de comandos, árbol padre-hijo y puertos del guardián, supervisor y servidor.
3. Confirma si el guardián y el servidor existentes siguen vivos. El informe histórico menciona el puerto 41687; comprueba el estado real.
4. Comprueba la cola, sesión, mutex, pausa, deadline y entregas antiguas.
5. Comprueba `git status`, rama, HEAD y cambios locales en los directorios de proyecto que vayas a inspeccionar.
6. Calcula SHA-256 de los archivos originales antes de cualquier copia.

**No detengas, reinicies, sustituyas ni reconfigures** la tarea programada, guardián, supervisor, servidor, sesión, cola 004–006 ni procesos OpenCode ajenos. No elimines locks por antigüedad. No inicies un supervisor paralelo.

Publica un inventario saneado de lo encontrado y distingue claramente estado actual de datos históricos.

## 4. Fase B — reconstruir el flujo Goal original, sin activarlo

Lee las implementaciones completas y documenta con referencias a funciones y líneas:

- Cómo `queue_guardian.py` arranca y vigila el supervisor.
- Cómo `worker.py` autentica contra la API local, crea la sesión y envía Goal.
- Cómo `queue_supervisor.py` elige modelos, detecta cuotas, conserva la sesión, cambia el modelo y evita envíos duplicados.
- Cómo se guardan sesión, estado, cuotas, checkpoints, entregas y eventos.
- Qué cambió el 8 de diciembre y qué parte del flujo original fue sustituida por `live_10h.py`, `server_cli_transport.py` y el adaptador SSE.
- Qué versión de servidor/API está realmente instalada y qué endpoints usa el código.

Compara el supervisor actual con la copia `legacy_readonly_...` y con el registro del 7 de diciembre. No declares que el código antiguo está listo para reutilizar hasta comprobar compatibilidad con el servidor instalado y con el esquema actual de estado.

La evidencia histórica del 7 de diciembre incluye cambios confirmados MiMo → DeepSeek → Hy4 → SubQ y tres entregas de SubQ en la misma tarea. Úsala como referencia para orientar la recuperación, pero no la presentes como una prueba de la nueva misión Caterpie.

## 5. Fase C — preparar un candidato aislado

Si el código original y la API son compatibles, prepara una copia candidata en un directorio de staging nuevo y claramente separado dentro de `F:/StadionLab`. Comprueba que el destino no existe antes de crearlo. No edites los archivos instalados.

El candidato debe reutilizar, no reinventar:

- sesión persistente + comando Goal de la API local;
- el mismo ID de sesión durante la rotación de modelos;
- selección de modelos gratuitos verificados;
- cooldown por modelo y clasificación estricta de cuota;
- persistencia atómica y diario acumulativo;
- mutex/propiedad única de la cola;
- detección de admisión incierta sin reenvíos duplicados;
- heartbeat y distinción entre proceso vivo, proveedor ocupado y progreso verificable;
- checkpoint y recuperación del trabajo.

Adaptación requerida al proyecto actual:
- Mantener la cola histórica 004–006 y sus entregas intactas.
- Preparar un registro de cola separado para `0005D-CATERPIE-010-ATTRIBUTION-CANDIDATE`.
- Utilizar una sesión dedicada para esa misión cuando llegue la autorización.
- Reutilizar el guardián/supervisor instalado como único propietario. No crear otra tarea programada, guardián, servidor, puerto ni supervisor residente.
- Mantener el límite de diez horas y el máximo de intentos ya definidos en la propuesta, sin alterar el deadline persistido anterior. Si el deadline existente ha vencido o es incompatible con la recuperación, deja BLOCKED y solicita decisión; no lo reinicies por tu cuenta.
- Dot debe poder inspeccionar el estado cada 30 minutos sin enviar prompts ni interferir con el trabajador.

Si para integrar la nueva cola hay que modificar el supervisor instalado, prepara el diff en staging y describe un procedimiento de activación/rollback, pero NO lo apliques en producción durante esta V4.

Si el original no es compatible, no fuerces la reutilización: documenta el punto exacto de incompatibilidad y presenta la adaptación mínima necesaria.

## 6. Fase D — pruebas con mock, sin inferencias

Construye o reutiliza un servidor falso local para probar el cliente Goal/API. Las pruebas deben demostrar, como mínimo:

1. Crear una sesión simulada y guardar su ID.
2. Enviar exactamente un Goal con el cuerpo correcto.
3. Verificar que la aceptación HTTP no se confunde con inicio: esperar la transición simulada a busy.
4. Simular cuota inequívoca de MiMo y cambiar el modelo de la misma sesión a DeepSeek.
5. Verificar el cambio leyendo la sesión.
6. Simular nuevas cuotas y rotar a Hy4 y SubQ sin crear sesiones duplicadas.
7. Confirmar que el mismo Goal pendiente y su contexto se conservan de acuerdo con el comportamiento real del original.
8. Simular 429 genérico, rate limit, error de autenticación y error transitorio: ninguno debe clasificarse incorrectamente como `provider.free-limit`.
9. Simular que todos los modelos están en cooldown: el estado debe ser `waiting_quota`, sin envío repetido.
10. Simular admisión incierta: persistir el intento y bloquear cualquier reenvío duplicado.
11. Reiniciar el candidato y demostrar recuperación de estado sin duplicar la sesión ni el Goal.
12. Verificar escritura atómica, mutex de instancia única y preservación de la cola 004–006.

Usa exclusivamente el mock. No envíes peticiones de creación de sesión, Goal, cambio de modelo ni inferencias al servidor OpenCode real. No consultes cuotas reales ni proveedores. No uses la CLI instalada para esta fase. No necesitas VM, Hyper-V, Sandbox, WSL, firewall ni otro ordenador: el objetivo ahora es recuperar y probar el flujo API Goal que ya fue utilizado por Stadium, no validar el adaptador CLI/SSE.

No repitas los 10 controles simulados ni las 9 regresiones de V3; no son pruebas de Goal/API. Tampoco repitas ensayos gráficos, A1/A2 ni pruebas de GPU.

## 7. Fase E — verificación y entrega

La V4 termina cuando:
- el inventario actual está documentado;
- el flujo Goal original está trazado hasta sus funciones y endpoints;
- las diferencias con el relevo del 8 de diciembre están identificadas;
- existe un candidato aislado y un diff revisable, o un bloqueo técnico concreto;
- las pruebas mock nuevas pasan y sus recibos permiten reproducirlas;
- existe plan de activación y rollback sin procesos duplicados;
- las colas y procesos instalados permanecen intactos.

Publica en `main`:
- informe de recuperación Goal/API;
- inventario saneado;
- diagrama del flujo;
- matriz de pruebas y recibos;
- diff o manifiesto de los archivos candidatos (no subir secretos ni binarios);
- SHA-256 de cada evidencia.

Actualiza `BRIDGE/CURRENT_CONTEXT.md` solo después de volver a descargar y verificar las publicaciones. No publiques credenciales, server.key, tokens, cookies, cabeceras, bases de datos, logs brutos, rutas privadas innecesarias, EXE/DLL/PDB/DXBC, ROMs, modelos ni recursos protegidos.

Al terminar, informa del resultado y espera autorización expresa antes de activar la cola o enviar el Goal real.

## 8. Prohibiciones y estado que no cambia

- No iniciar Caterpie 010.
- No crear una sesión real ni enviar Goal al servidor real.
- No iniciar inferencias ni consultar cuotas reales.
- No cambiar de modelo en la sesión real.
- No reiniciar ni detener guardián, supervisor, servidor o procesos ajenos.
- No modificar producción, originales, perfiles instalados, tarea programada ni cola histórica.
- No alterar ni reiniciar el deadline persistido.
- No ejecutar GPU, juego, replay, build, compilación, nuevo DXBC, Blender ni renders.
- No acceder a Krabby ni a las Adendas 07/08.
- El piloto MRT continúa **NO AUTORIZADO**; la auditoría 0005D continúa abierta.
- No presentar las entregas históricas 004–006 como trabajo de Caterpie.

**Criterio de éxito:** recuperar y preparar el mecanismo original Goal/API en un candidato verificable, sin romper el sistema que ya funciona ni arrancar todavía la misión real. La siguiente activación requerirá revisión del informe y autorización del propietario.
