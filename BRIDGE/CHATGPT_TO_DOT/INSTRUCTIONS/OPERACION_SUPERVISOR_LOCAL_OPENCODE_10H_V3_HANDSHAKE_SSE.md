# Operación OpenCode 10 h — V3: corregir y validar el handshake SSE del adaptador

**Fecha:** 2026-12-08  
**Rama obligatoria:** `main`  
**Proyecto local:** `F:/StadionLab`  
**Directorio de control:** `F:/StadionLab/StadiumHD_OpenCode_001`  
**Misión futura:** `0005D-CATERPIE-010-ATTRIBUTION-CANDIDATE`  
**Task ID de esta intervención:** `OPENCODE-ADAPTER-SSE-HANDSHAKE-V3`  
**Alcance de esta V3:** reparación y validación aislada del adaptador; NO iniciar todavía la misión real Caterpie.

---

## 0. Precedencia y lectura obligatoria

Lee completamente, en este orden:

1. `BRIDGE/CURRENT_CONTEXT.md`
2. `BRIDGE/CHATGPT_TO_DOT/INSTRUCTIONS/OPERACION_SUPERVISOR_LOCAL_OPENCODE_10H.md`
3. `BRIDGE/CHATGPT_TO_DOT/INSTRUCTIONS/OPERACION_SUPERVISOR_LOCAL_OPENCODE_10H_V2.md`
4. Este documento V3.
5. El informe acumulativo `BRIDGE/DOT_TO_CHATGPT/REPORTS/2026-12-08_OPERACION_SUPERVISOR_LOCAL_OPENCODE_10H.md`.
6. `V2_CONTROL_001.json` y su manifiesto.

V1 aporta el objetivo técnico y las restricciones generales. V2 gobierna la propiedad del supervisor, el uso de CLI, el plazo y la parada selectiva. V3 solo concreta el defecto de transporte detectado y autoriza esta validación aislada. Ante cualquier contradicción, prevalecen las restricciones más estrictas.

No vuelvas a diseñar ni implementar el supervisor desde cero. El supervisor ya fue construido y el traspaso al supervisor único ya funcionó. No repitas las 20 pruebas del núcleo ni las 20 pruebas de handoff salvo que un cambio concreto las afecte.

## 1. Estado de partida verificado: no confundir arranque con inferencia

El último intento real quedó registrado como:

- Run ID: `caterpie010-5338e9a234c842379122ddeafad1b70f`
- Estado: `BLOCKED_NO_ADMISSION`
- Modelo seleccionado: `opencode/mimo-v2.6-flash-free`
- CLI instalada: OpenCode v2.4.2
- El proceso trabajador propio fue detenido selectivamente.
- El supervisor único quedó pausado/bloqueado.
- No se registró prompt admitido, sesión busy/idle, inferencia, respuesta de cuota ni fallback real.
- Guardián, servidor compartido, CLI ajena, cola antigua y entregas 004/005/006 quedaron preservados.
- El deadline persistido del intento es `2026-12-08T16:10:56.878666Z`. No lo reinicies, amplíes, sobrescribas ni uses una prueba simulada para modificarlo.

La causa está reproducida en simulación, pero no se capturó el intercambio real completo: el filtro del adaptador transformó el evento inicial SSE `server.connected` en un comentario SSE. La CLI necesita recibir correctamente el saludo inicial para continuar con la admisión. La prueba anterior basada en un evento sintético de sesión inactiva no era suficiente y dio un falso positivo.

También se comprobó que la entrada binaria evita la alteración CRLF que puede producir una tubería de texto en Windows. Conserva ese transporte binario exacto.

## 2. Objetivo único

Corregir el adaptador de forma mínima para que una sesión OpenCode recién creada pueda:

1. recibir el saludo inicial SSE que exige la CLI;
2. completar el handshake;
3. enviar una única vez un prompt sintético de prueba;
4. recibir una respuesta sintética controlada;
5. finalizar limpiamente;

todo ello contra un servidor simulado local, sin proveedor remoto, sin inferencia real y sin consumir cuota.

La corrección debe conservar el filtrado y el aislamiento de sesiones. No se permite resolverlo desactivando el filtro, retransmitiendo indiscriminadamente todos los eventos globales ni abriendo el flujo de una sesión a otras.

**No iniciar Caterpie 010 en esta V3.** Esta instrucción autoriza únicamente el diagnóstico, el cambio aislado del adaptador y su validación simulada. Al acabar, deja la misión real pausada y espera revisión.

## 3. Fase A — inspección concreta antes de tocar código

1. Revalida el estado local y las identidades de supervisor, guardián, servidor, trabajador y procesos OpenCode ajenos. Los PIDs anteriores son referencias históricas, no identidades actuales.
2. Confirma que el trabajador Caterpie anterior está detenido y que la cola/supervisor permanecen pausados.
3. Localiza el código exacto del adaptador/filtro SSE que se usó en V2. Identifica la función que procesa eventos, el punto donde convierte `server.connected` en comentario y las reglas de selección/saneamiento.
4. Inspecciona la forma real del evento y el comportamiento esperado por OpenCode v2.4.2 usando código/documentación local disponible y una captura de prueba del servidor simulado. No inventes campos ni formatos.
5. Revisa el uso de stdin. Mantén el transporte binario y demuestra que el contenido UTF-8 multilínea llega byte a byte, incluidos saltos de línea.
6. Compara con el mecanismo funcional del supervisor de referencia de Codes cuando aporte una solución concreta. Reutiliza el patrón que esté demostrado; no copies rutas, credenciales ni configuración privada.
7. Antes de editar, guarda una copia/hash del adaptador actual y un diff de referencia. No alteres la cola antigua ni los tres entregables históricos.

No hagas una búsqueda indiscriminada del disco. No muestres ni publiques secretos, tokens, cookies, cabeceras de autorización ni valores de entorno.

## 4. Fase B — corrección mínima y aislada

Trabaja primero en una copia/candidato aislado del adaptador. No sustituyas todavía el adaptador del supervisor instalado.

La corrección debe cumplir:

- Preservar el evento inicial `server.connected` en el formato SSE válido que espera la CLI, en vez de convertirlo en comentario.
- Conservar el filtrado por sesión para eventos que sí tengan identidad de sesión.
- Si el saludo es global y no lleva ID de sesión, permitir solo el evento canónico mínimo que la CLI necesita; sanearlo y no propagar datos de otras sesiones.
- No convertir eventos desconocidos, errores, contenido de otras sesiones ni payloads arbitrarios en eventos permitidos.
- Mantener el orden de eventos, los límites de mensaje SSE y el cierre/heartbeat conforme al protocolo observado.
- Evitar duplicar el saludo o reenviar el prompt si hay reconexión o admisión ambigua.
- Persistir la identidad del intento antes de cualquier envío que pueda tener efectos.
- Mantener la entrada del prompt por bytes, no por una tubería de texto que pueda transformar LF/CRLF.
- Mantener el comportamiento seguro: si el evento no se puede clasificar o sanear, bloquear y registrar el motivo; no abrir el filtro.

El diff debe ser pequeño y estar limitado al adaptador y a sus pruebas. No refactorices el supervisor completo.

## 5. Fase C — batería de pruebas obligatoria con servidor simulado

Usa exclusivamente loopback/local y un servidor falso controlado. La prueba debe utilizar la CLI instalada v2.4.2 si puede conectarse al endpoint simulado sin invocar un proveedor remoto. Antes de ejecutarla, demuestra que el endpoint de prueba no puede salir a Internet ni alcanzar el servidor compartido ni las APIs de modelos.

El servidor simulado debe reproducir el protocolo de una sesión NUEVA. No uses como primer evento `session.idle` ni un atajo que oculte el handshake. La secuencia debe comenzar con el saludo inicial real observado (`server.connected`, con su estructura canónica verificada), seguido del flujo mínimo que la CLI necesite para enviar y cerrar la prueba.

Usa un texto centinela inocuo y único, por ejemplo `ADAPTER_HANDSHAKE_TEST_<id>`. No uses el prompt Caterpie, instrucciones de trabajo reales, credenciales ni datos del proyecto.

Pruebas:

1. **Handshake fresco:** sesión sintética nueva; el primer evento SSE es el saludo canónico; la CLI lo recibe como evento, no como comentario.
2. **Admisión única:** el servidor falso recibe exactamente una petición con el centinela. Cero envíos si el handshake falla; nunca dos envíos por una misma prueba.
3. **Respuesta y cierre:** la CLI recibe la respuesta sintética del servidor y termina con estado coherente.
4. **Bytes exactos:** el centinela multilínea llega byte a byte, sin CRLF inesperado, truncamiento ni cambio de codificación.
5. **Orden/framing SSE:** prueba fragmentación de chunks, varias líneas `data:`, delimitadores, heartbeat y cierre; no supongas que un evento llega en un único paquete TCP.
6. **Aislamiento:** una segunda sesión simulada no recibe eventos privados de la primera. El saludo global permitido no expone payloads ni información de otras sesiones.
7. **Filtrado negativo:** eventos desconocidos, malformados o de otra sesión siguen bloqueados; no se desactiva el filtro para conseguir el PASS.
8. **Admisión ambigua:** si se corta la conexión después de enviar pero antes de confirmar admisión, el adaptador no reenvía automáticamente. Marca el intento como ambiguo/BLOCKED y conserva la evidencia.
9. **Timeout/error:** timeout, cierre prematuro y error SSE dejan estado recuperable y no crean sesiones duplicadas.
10. **Regresión:** repite únicamente las pruebas previas afectadas por el cambio del filtro y demuestra que las reglas de redacción/aislamiento siguen funcionando.

La prueba principal solo pasa si se demuestra conjuntamente: saludo recibido como evento SSE válido, handshake completado, un único centinela recibido, respuesta sintética recibida, bytes idénticos y aislamiento intacto.

Si la CLI instalada no permite probarse contra un servidor falso sin alcanzar un proveedor, no simules un PASS: documenta la limitación y valida el adaptador con el cliente de protocolo aislado, dejando explícito que la integración con la CLI real sigue sin probar.

## 6. Prohibiciones y límites de seguridad

Durante esta V3:

- NO enviar ninguna inferencia a MiMo, DeepSeek, Hy4, SubQ ni a otro proveedor.
- NO comprobar cuotas mediante llamadas reales.
- NO cambiar de modelo ni probar modelos de pago.
- NO usar Goal, TUI ni abrir una sesión interactiva.
- NO usar la sesión/run ID bloqueados de Caterpie para reintentar.
- NO crear otro supervisor, guardián o servidor.
- NO arrancar la misión Caterpie ni reanudar la cola real.
- NO reiniciar, detener ni modificar el servidor compartido.
- NO interrumpir la CLI ajena ni otros procesos.
- NO cambiar el deadline persistido ni iniciar un reloj de diez horas nuevo.
- NO modificar la cola anterior, los bloques 004/005/006 ni sus entregas.
- NO ejecutar el renderer, GPU, juego, replay, build, compilación, nuevo DXBC, Blender, renders ni pruebas gráficas.
- NO modificar producción ni originales.
- NO acceder a Krabby ni a Adendas 07/08.
- El piloto MRT continúa **NO AUTORIZADO**.

Si una prueba exige tocar un recurso compartido o no se puede garantizar el aislamiento, detente y documenta BLOCKED.

## 7. Fase D — integración opcional solo si el candidato supera toda la batería

Si y solo si todas las pruebas de la Fase C pasan:

1. Comprueba de nuevo que el supervisor instalado sigue pausado y que no existe trabajador Caterpie activo.
2. Prepara backup verificable del adaptador instalado y un procedimiento de rollback.
3. Presenta el diff exacto candidato→instalado y confirma que solo cambia el filtro/adaptador necesario.
4. Integra el cambio de forma atómica únicamente en el componente local del adaptador. No reinicies guardián ni servidor compartido. Si la integración requiere reiniciar un proceso compartido, no la ejecutes: deja el parche candidato preparado.
5. Ejecuta las pruebas locales aisladas contra el adaptador integrado, sin enviar una petición al servidor compartido.
6. Si cualquier comprobación falla, restaura solo el componente modificado desde el backup y verifica hashes/estado; si el rollback no es seguro, deja BLOCKED sin tocar otros procesos.

Aunque la integración local pase, NO arranques la misión real en esta V3. La activación de Caterpie se revisará después de recibir el informe.

## 8. Entregables y publicación

Deja localmente:

- `ADAPTER_SSE_V3.diff`
- `TEST_MATRIX.md`
- `TEST_RESULTS.json`
- `INFORME_V3.md`
- `ROLLBACK.md` si hubo integración
- hashes SHA-256 de los archivos pertinentes.

Publica en `main`, dentro del puente, solo un informe saneado, matriz de resultados y manifiesto de hashes. No publiques código privado del supervisor, logs brutos, rutas personales completas, secretos, binarios ni datos protegidos.

Actualiza el informe acumulativo:
`BRIDGE/DOT_TO_CHATGPT/REPORTS/2026-12-08_OPERACION_SUPERVISOR_LOCAL_OPENCODE_10H.md`

Actualiza `BRIDGE/CURRENT_CONTEXT.md` solo después de descargar/verificar byte a byte los archivos publicados.

El informe debe separar explícitamente:

- **HECHO:** observado y reproducido.
- **INFERENCIA:** explicación compatible con la evidencia.
- **HIPÓTESIS:** aún no probada.
- **PASS_SIMULATED:** superado contra servidor falso.
- **PASS_INSTALLED_ADAPTER:** superado con el adaptador local integrado.
- **CLI_REAL_AGAINST_MOCK:** superado por OpenCode CLI instalada contra servidor falso.
- **NOT_TESTED:** no ejecutado.
- **BLOCKED:** impedimento exacto.

No afirmes que hubo inferencia real, cuota probada o trabajo Caterpie. Un PASS simulado no equivale a una misión real.

## 9. Criterios de aceptación y cierre

Esta V3 queda aprobada únicamente si:

1. El saludo `server.connected` se conserva como evento SSE válido.
2. La CLI no se queda esperando por falta de handshake.
3. El centinela llega exactamente una vez al servidor falso.
4. La respuesta sintética llega a la CLI y la sesión de prueba cierra correctamente.
5. Los bytes del centinela coinciden exactamente.
6. El filtro sigue aislando sesiones y bloqueando eventos no autorizados.
7. No se contactó con proveedores ni se consumió cuota.
8. No se creó ningún supervisor/servidor/guardián adicional.
9. La cola antigua y sus entregas mantienen sus hashes/estados.
10. El supervisor y servidor compartidos y las CLI ajenas conservan sus identidades.
11. La misión Caterpie sigue pausada y el deadline anterior permanece intacto.
12. El informe, resultados y hashes se publican y verifican en `main`.

Si pasa: deja el sistema en pausa, entrega el resultado y espera instrucciones para decidir la activación real.

Si falla: conserva el candidato y las trazas saneadas, deja el sistema pausado, identifica el primer control fallido y no improvises un segundo método de transporte.

**Prioridad absoluta:** corregir el handshake con el menor cambio posible; mantener el filtro seguro; no repetir el encargo; no consumir cuota; no tocar procesos ajenos ni producción.
