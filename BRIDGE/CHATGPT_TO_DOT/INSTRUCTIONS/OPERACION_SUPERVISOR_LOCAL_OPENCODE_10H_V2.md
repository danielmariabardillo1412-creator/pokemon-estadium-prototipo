# Operación OpenCode 10 h — revisión V2: adopción exclusiva, ejecución directa y parada segura

**Fecha:** 2026-12-08  
**Rama obligatoria:** main  
**Proyecto local:** F:/StadionLab  
**Directorio de control:** F:/StadionLab/StadiumHD_OpenCode_001  
**Misión:** 0005D-CATERPIE-010-ATTRIBUTION-CANDIDATE  
**Duración máxima:** 10 horas desde el primer arranque real del trabajador de esta misión.

## 0. Relación con la instrucción anterior

Esta V2 es una revisión operativa obligatoria de:

BRIDGE/CHATGPT_TO_DOT/INSTRUCTIONS/OPERACION_SUPERVISOR_LOCAL_OPENCODE_10H.md

Lee íntegramente esa instrucción, además de BRIDGE/CURRENT_CONTEXT.md, el informe de preflight y su MANIFEST.json. La instrucción anterior sigue aportando el alcance técnico de Caterpie, los modelos, las restricciones, las entregas y la supervisión cada 30 minutos. **Esta V2 añade compuertas y prevalece ante cualquier contradicción.**

No vuelvas a diseñar todo desde cero. El objetivo es cerrar los dos huecos concretos del preflight y, si pasan las verificaciones, arrancar la misión real automáticamente dentro de la autorización ya concedida.

## 1. Estado de partida: hechos que no debes mezclar

El último control publicado en el informe de preflight fue 2026-12-08 05:55:10 UTC. Es una fotografía histórica; vuelve a comprobar el estado local antes de actuar.

Hechos documentados en ese control:

1. El supervisor v2 instalado, su guardián y el servidor local seguían vivos. La sesión dedicada estaba inactiva y la cola anterior estaba agotada.
2. La cola antigua había dejado tres entregas, bloques 004, 005 y 006. Sus huellas coincidían con el diario anterior. **Son entregas históricas de Stadium, no trabajo nuevo de Caterpie.** Consérvalas y no las cuentes como progreso de esta misión.
3. La propuesta aislada Propuesta10H superó 20/20 pruebas con transporte falso. También superó seis controles del verificador de entregas.
4. Esas 20 pruebas demuestran el comportamiento del núcleo simulado, no la integración con los procesos instalados, el transporte real ni la parada selectiva de un trabajador real.
5. En una segunda consulta reaparecieron los cuatro modelos gratuitos elegibles. La consulta de catálogo no prueba que haya cuota de inferencia disponible.
6. No se envió ningún objetivo nuevo, no se abrió una sesión nueva, no se lanzó ninguna llamada de inferencia para Caterpie y el reloj de diez horas no empezó.
7. El lock de la cola de pruebas no excluye por sí solo al guardián antiguo. No está demostrada todavía la adopción exclusiva por un único supervisor.

PIDs observados en el último control (solo referencias históricas, **no los des por válidos**): guardián 26464, supervisor 34648 y servidor 26376. Comprueba PID, hora de creación, ejecutable, línea de comandos, relación padre-hijo y estado real antes de cualquier intervención.

## 2. Restricciones críticas nuevas

### 2.1 No usar OpenCode Goal

El propietario ha pedido expresamente que OpenCode trabaje directamente, sin modo Goal ni una sesión interactiva que él tenga que abrir o mantener.

- Usa el modo CLI no interactivo/headless de OpenCode, preferentemente `opencode run`, lanzado como proceso hijo controlado por el supervisor.
- No uses `/goal`, Goal mode, la interfaz TUI interactiva ni un prompt enviado manualmente a una sesión abierta.
- No abras una sesión paralela para ayudar al trabajador.
- No envíes repetidamente el mismo prompt.
- Verifica la sintaxis exacta de la versión instalada (el preflight documentó OpenCode v2.4.2). No copies flags de ejemplos antiguos: en la ayuda examinada de `run` aparecían `--model`, `--format json`, `--session`, `--continue` y `--server`; no aparecían `--pure` ni `--dir`. Comprueba la ayuda real antes de construir el comando.
- Si `--dir` no existe, establece el directorio de trabajo mediante el parámetro cwd del proceso, no mediante un flag inventado.
- Usa `--session` o `--continue` solo si su comportamiento real está verificado y no reanuda una sesión ajena. Registra el ID de sesión creado para esta misión.
- Si la instalación no permite una ejecución directa headless y supervisable, no sustituyas silenciosamente el método por Goal. Deja la misión BLOCKED y explica la incompatibilidad exacta.

### 2.2 Un solo supervisor dueño de la misión

No arranques un segundo supervisor ni un segundo guardián. El sistema instalado ya tiene supervisor, guardián y servidor. Debes integrar la nueva misión en esa instalación o hacer un traspaso controlado dentro de la misma cadena de supervisión.

- El supervisor instalado debe ser el único propietario de la cola y de la misión.
- El guardián puede seguir supervisando al supervisor; no lo conviertas en otro dueño de la cola.
- La propuesta Propuesta10H es una base de código y pruebas, no una segunda instalación que pueda arrancarse en paralelo.
- Implementa una adopción explícita y verificable de la nueva tarea por el supervisor existente. Si la arquitectura exige sustituir el ejecutable del supervisor, hazlo solo mediante un handoff controlado: cola antigua agotada, sesión inactiva, cero trabajadores activos, estado persistido, lock comprendido y mecanismo del guardián verificado.
- No detengas ni reinicies el guardián o el servidor local para forzar el traspaso.
- No mates procesos por nombre de imagen ni por PID aislado.
- Si no puedes hacer el handoff sin riesgo de que el guardián restaure el supervisor antiguo, de que existan dos propietarios o de que se pierda el estado, no lo fuerces: BLOCKED.

La misión nueva debe tener un ID y registro propios. Añádela a la cola que controla el único supervisor o a un archivo de cola separado que ese mismo supervisor gestione bajo el mismo lock exclusivo. No crees un segundo servicio para esa cola.

### 2.3 Preservación de la cola antigua

Antes de cualquier cambio, captura un inventario/hash de la cola antigua, su estado, diario y las tres entregas 004/005/006. No las muevas, renombres, borres, revalides ni vuelvas a ejecutar. No las marques como entregas de Caterpie. La nueva misión debe quedar identificada inequívocamente como trabajo nuevo.

## 3. Propiedad inequívoca del trabajador y parada selectiva

Este es uno de los dos huecos que bloquean el arranque. Debes demostrar con pruebas que el vencimiento del plazo detiene solo el trabajador creado para esta misión.

Antes de lanzar OpenCode, crea y persiste un identificador único de ejecución de misión (run ID) y un registro de propiedad que incluya, como mínimo:

- run ID y task ID;
- PID del trabajador;
- hora de creación del proceso (no solo PID);
- ruta canónica del ejecutable;
- PID padre y árbol de procesos hijos;
- línea de comandos saneada o su huella;
- ID de sesión OpenCode exclusivo de esta misión, si existe;
- hora de inicio UTC y deadline UTC;
- mecanismo de control/parada asociado a ese trabajador.

No incluyas secretos ni tokens en el registro.

Preferencias de implementación:

1. Conserva el handle del proceso que el supervisor crea y, cuando sea viable, agrupa exclusivamente ese trabajador y sus hijos en un Windows Job Object.
2. Si OpenCode utiliza un servidor persistente, el servidor no es el trabajador: conserva el servidor y detén la ejecución/sesión concreta mediante el mecanismo documentado y el ID exacto de esta misión.
3. Si se usa una API de cancelación, verifica que actúa sobre el ID de sesión/tarea de esta misión, nunca sobre todas las sesiones.
4. Usa una parada ordenada primero y una terminación forzada únicamente después del periodo de gracia y solo si la identidad del proceso sigue demostrada.

**Está prohibido** usar `taskkill /IM opencode.exe`, matar todos los procesos Node/OpenCode, detener el servidor compartido, cerrar el guardián o terminar procesos de otras sesiones.

Antes de aceptar la parada, simula una situación con:
- el supervisor y el guardián existentes;
- el servidor local existente;
- el trabajador falso de esta misión;
- al menos otro proceso OpenCode ajeno/no relacionado.

Al vencer el plazo, debe terminar únicamente el trabajador falso y los hijos que le pertenecen. El supervisor, guardián, servidor y proceso ajeno deben seguir vivos. Si la propiedad del proceso es ambigua, **no mates nada**: marca BLOCKED, conserva evidencias y comunica el motivo.

## 4. Reloj de diez horas: persistente y no reiniciable

- El reloj comienza en el primer lanzamiento real del trabajador para la misión Caterpie, no durante la preparación, las simulaciones o la espera previa.
- Persiste `mission_started_at_utc` y `deadline_at_utc = mission_started_at_utc + 10 horas` antes de enviar el trabajo.
- Mantén también un reloj monotónico durante la ejecución. Tras reiniciar el supervisor, reconstruye el tiempo restante a partir del deadline UTC persistido.
- Cambiar de modelo, recibir un 429, reintentar, reiniciar el supervisor, reiniciar el trabajador o reiniciar Windows **no reinicia ni amplía** el deadline.
- El plazo es de diez horas de tiempo transcurrido. Si Windows suspende el equipo, el plazo sigue avanzando en tiempo real; al despertar, si ya venció, no reanudes el trabajador: aplica la parada selectiva y cierra la misión.
- No cambies la configuración de energía de Windows.
- Al llegar al deadline, no empieces otro intento, tarea o modelo. Detén solo el trabajador propio, guarda el estado y deja el supervisor en estado terminal/idle conocido.
- Si la misión termina antes, cierra la misión sin esperar a completar diez horas.

La prueba debe simular un reinicio del supervisor y una suspensión/avance del reloj. Debe demostrar que el deadline original se conserva y que nunca se extiende.

## 5. Integración y pruebas obligatorias antes del arranque

Las 20 pruebas del núcleo ya pasaron. No las presentes como prueba de integración ni las repitas todas sin motivo. Conserva su resultado y ejecuta una batería adicional centrada en los dos huecos que quedan. Usa transporte y trabajadores falsos: no consumas cuota real para probar el supervisor.

Como mínimo, demuestra y registra:

1. **Adopción:** el supervisor instalado adopta la nueva misión sin crear otro supervisor, guardián o servidor.
2. **Exclusión:** dos solicitudes simultáneas de arranque no pueden crear dos propietarios ni dos trabajadores para la misma misión.
3. **Preservación:** la cola antigua y sus tres entregas conservan exactamente sus hashes/estados; la misión nueva aparece separada.
4. **CLI directo:** el adaptador lanza `opencode run` de forma no interactiva y no invoca Goal ni TUI.
5. **Fallback:** conserva la evidencia ya existente de los tres saltos simulados; si el código de integración cambia, repite únicamente las pruebas de regresión afectadas.
6. **Deadline:** el deadline se conserva al reiniciar el supervisor y no se reinicia al cambiar de modelo.
7. **Parada selectiva:** al vencer el plazo muere el trabajador falso propio, pero permanecen vivos supervisor, guardián, servidor y proceso OpenCode ajeno.
8. **Ambigüedad segura:** si el PID se reutiliza, falta la huella o no se puede demostrar la propiedad, el sistema no termina el proceso y pasa a BLOCKED.
9. **Recuperación:** tras una caída simulada se recuperan cola, run ID, sesión, checkpoint y deadline sin duplicar la tarea.
10. **Verificación:** un código de salida 0 con verificador fallido sigue sin aprobar la entrega.

No hagas una llamada de inferencia de prueba ni un prompt vacío para “comprobar cuota”. La primera llamada real debe ser el trabajo autorizado de Caterpie. El catálogo no prueba cuota.

Si cualquier prueba de adopción exclusiva, deadline o parada selectiva falla, **no arranques la misión real**. No improvises un segundo supervisor ni una terminación global para sortear el fallo.

## 6. Modelos gratuitos: estado y fallback

El último preflight vio reaparecer los cuatro IDs en el catálogo y verificó su modalidad pública y coste de catálogo cero. No se probó la cuota real. Usa los identificadores exactos constatados:

1. `opencode/mimo-v2.6-flash-free`
2. `opencode/deepseek-v4.1-flash-free`
3. `opencode/hy4-flash-free`
4. `opencode/subq-savant-1.4-free`

Vuelve a comprobar localmente que cada ID sigue disponible y que su coste sigue siendo cero. No confundas:
- visible en catálogo;
- modelo configurado;
- modalidad gratuita;
- cuota de inferencia disponible.

No afirmes que la cuota está disponible hasta que el trabajo real sea aceptado. Tampoco afirmes que está agotada solo porque un catálogo falle o no muestre un modelo.

Cuando empiece la misión, el primer modelo gratuito verificado recibe el trabajo real. Si responde con un error inequívoco de cuota, conserva el checkpoint y cambia inmediatamente al siguiente modelo gratuito. No hagas pruebas separadas de cuota. Si los cuatro devuelven cuota agotada, pasa a WAITING_FOR_QUOTA sin bucles rápidos y espera el reset conocido. No uses modelos de pago, saldo de pago ni créditos facturables, aunque todos los gratuitos estén limitados.

Si el catálogo no responde o la gratuidad/coste no se puede demostrar, no pruebes ese modelo. Si no queda ninguno elegible, deja la misión preparada y bloqueada por disponibilidad; el reloj de diez horas no comienza hasta el primer trabajador real.

## 7. Arranque automático tras superar las compuertas

El propietario ya autorizó una misión de hasta diez horas. Por tanto, cuando todas las comprobaciones anteriores pasen, no esperes una nueva autorización para el mismo alcance: añade la tarea Caterpie a la cola única y arráncala automáticamente con el método CLI directo.

Si una compuerta no pasa, no arranques. Deja el sistema en estado seguro y explica exactamente qué prueba o capacidad falta.

Task ID:
0005D-CATERPIE-010-ATTRIBUTION-CANDIDATE

Objetivo técnico: preparar una solución candidata implementable para atribuir correctamente el shader/DrawIndexed y una futura reproducción instrumentada de Caterpie 010, sin afirmar que resuelve la atribución histórica. Usa A1/A2 y los artefactos autorizados ya publicados. No repitas A1/A2. Mantén el candidato aislado y sigue todas las restricciones de la instrucción anterior.

El alcance técnico, los entregables, el verificador independiente y las prohibiciones de GPU, ejecución del juego, replay, builds, compilación, nuevo DXBC, Blender, renders y piloto MRT se mantienen íntegramente como en la instrucción anterior. No acceder a Krabby ni a Adendas 07/08. No modificar producción ni originales. **El piloto MRT continúa NO AUTORIZADO.**

## 8. Supervisión Dot cada 30 minutos

En cada despertar de Dot, aproximadamente cada 30 minutos, revisar solo el estado real y registrar un control conciso:

- supervisor único, guardián y servidor: PID/identidad y estado;
- trabajador propio: PID, hora de creación, run ID, sesión y modelo;
- tarea actual, último checkpoint y último progreso verificable;
- cuota/fallback y motivo de cualquier cambio;
- tiempo transcurrido y restante hasta el deadline original;
- archivos nuevos/cambiados y resultado de verificadores;
- estado de cola antigua y nueva;
- procesos ajenos que deban permanecer intactos;
- bloqueos, riesgos y acciones realizadas.

Por defecto, Dot solo observa. No reenvía el prompt, no crea sesiones, no inicia supervisores y no cambia modelos manualmente. No mata procesos por falta de progreso aparente. Si ve un bloqueo, diagnostica primero. Solo puede usar los controles documentados de pausa/reanudación si se cumplen sus condiciones de seguridad.

Clasifica cada control distinguiendo proceso vivo de progreso verificable. Si el ordenador está suspendido o inaccesible, indícalo expresamente; no inventes una inspección local.

## 9. Publicación y entrega

Publica en GitHub, rama main, solo controles e informes saneados. No subas secretos, rutas personales completas, logs brutos, EXE/DLL/PDB/DXBC, capturas, trazas, ROMs, modelos, texturas ni recursos protegidos.

Actualiza el informe acumulativo de operación con:
- resultados de las pruebas nuevas;
- evidencia del handoff y del único propietario;
- comando CLI real utilizado, sin secretos;
- run ID, PID/identidad y sesión de esta misión;
- inicio y deadline UTC;
- cambios de modelo y errores de cuota observados;
- progreso técnico verificable;
- verificaciones independientes;
- parada selectiva al terminar o vencer el plazo;
- hashes de los entregables saneados.

Actualiza BRIDGE/CURRENT_CONTEXT.md solo después de comprobar byte a byte cada entrega publicada. No afirmes que la misión arrancó hasta tener evidencia local del trabajador real y de la primera admisión del trabajo. No afirmes que trabajó diez horas si no existe registro continuo verificable.

## 10. Criterio final

La misión solo puede arrancar si se demuestran conjuntamente:
- un único supervisor dueño de la cola;
- ejecución directa no interactiva, sin Goal;
- ningún trabajador duplicado;
- preservación de la cola antigua;
- fallback gratuito sin coste;
- deadline persistente de diez horas;
- parada selectiva probada que no toca supervisor, guardián, servidor ni procesos ajenos;
- verificador independiente operativo.

Al terminar o vencer el plazo, detén exclusivamente el trabajador de esta misión, conserva todos los logs/checkpoints/diffs, deja los procesos de infraestructura en estado conocido y espera nuevas instrucciones.

**Prioridad absoluta: cero duplicados, cero facturación, cero pérdida de entregas, cero terminaciones de procesos ajenos y ninguna afirmación de progreso sin evidencia.**
