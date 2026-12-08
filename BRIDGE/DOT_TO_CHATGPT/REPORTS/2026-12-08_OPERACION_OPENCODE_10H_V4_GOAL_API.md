# V4 — Recuperación de Goal/API de Stadium

**Resultado: PASS_SIMULATED (15/15). ACTIVACIÓN BLOQUEADA / NO AUTORIZADA.** La simulación prueba el cliente recuperado, no cómo el servidor instalado continúa Goal al cambiar de modelo. No se instaló el candidato ni se inició Caterpie.

## Preflight y conservación

Puente: `main`, baseline `29463c76fb222f007c017235ce584f6028da5fee`, árbol limpio antes de redactar. El directorio de control y la raíz local no son checkouts Git. El checkout de referencia `stadium-hd-audit-004` quedó en `1134f29ed80cef583707f9cbe367f70c0ddc32d5`, con un subdirectorio no rastreado preexistente. No se editó el juego. La tarea Windows estaba en Running; se verificaron identidad de guardián, supervisor, servidor y proceso ajeno, y el listener local antes y después. Los dos mutex de Windows se abrieron para consulta, sin adquirirlos. Los hashes de la cola, el diario, el plazo y las tres fichas de entrega 004–006 se conservaron. No había trabajador de Caterpie; su controlador seguía BLOCKED con la orden de pausa. El plazo original sigue siendo 2026-12-08 16:10:56.878666 UTC. Al observarlo todavía no había vencido; nunca se reinició.

## Flujo y evidencia

```text
Tarea Windows → guardián (mutex)
   ├─ vigila listener; arranca servidor solo en condiciones del original
   └─ mantiene un supervisor (mutex)
      → catálogo público de coste cero → sesión dedicada y persistida
      → intención durable → POST command Goal → HTTP ≠ busy → checkpoint
      → fallo de cuota categórico → cooldown → POST model en la MISMA sesión → GET confirma
      → V4: continuar solo si se observa un nuevo busy; si no, esperar sin reenviar
```

- **Guardián:** `queue_guardian.py:18–23,25–43,45–69`: sondeo del puerto, perfil dedicado, arranque de servidor/cola, mutex e intervalos de 30 s. No inicia una segunda instancia si detecta el mutex del guardián. El servidor observado tiene versión de **archivo** 1.4.4. No confundirla con la CLI v2.4.2 del relevo V2 ni con una versión certificada de cada endpoint.
- **Cliente original:** `worker.py:10–19` autentica contra la API local con Basic, obteniendo la clave de su archivo local; no se leyó ni copió la clave en V4. `worker.py:21–27,32–65` guarda sesión por reemplazo atómico, consulta catálogo y perfil público, limita permisos/directorio y emplea `POST /api/session`, `GET /api/session/<id>`, `POST /api/session/<id>/command` con `{"name":"goal","text":"…"}`. `worker.py:68–98` implementa controles específicos de esa sesión, incluido interrupt; no se invocaron.
- **Legacy:** `queue_supervisor.py:29–62` diario, selección y cooldown; `:64–86` API y validación de identidad/directorio/modelo; `:88–131` huellas y heartbeat; `:133–205` busy/idle, descarte de ambigüedad, resultados, cuota, POST model y relectura, intención persistida antes del comando; `:207–233` mutex y tick cada 20 s. Una entrega lista para revisión no equivale a aprobación.
- **Relevo del 8:** la versión instalada solo añade el desvío de entrada `queue_supervisor.py:235–240` a `live_10h.run_under_installed_guardian()` cuando existe el manifiesto de adopción. `live_10h.py:51–107,108–135` conecta el transporte y preserva el propietario; `server_cli_transport.py:92–100,100–153,153–188` crea sesión y delega ejecución/admisión a la CLI, con pasarela SSE. V4 retira esa ruta de la propuesta, no del equipo. No se repitió V3.
- **Distinción decisiva del diario del 7:** hay admisión de DeepSeek para 004 y registros explícitos DeepSeek → Hy4 → SubQ, seguidos de otro `goal_admitted` para el **mismo bloque**. El original vuelve a mandar el comando al rotar tras cuota confirmada (legacy 189–205). No hay un evento explícito de cambio MiMo → DeepSeek en el diario revisado; sí consta la admisión en DeepSeek. Las tres entregas históricas de SubQ verifican trabajo previo, no Caterpie. La secuencia no demuestra que `POST /model` reanude por sí solo el Goal sin otro comando.

## Candidato aislado y pruebas

El candidato de staging importa directamente `choose`, `current_model` y `quota_deadline` de la copia legacy, sin ejecutar su bucle. Reutiliza `atomic`, `Lease` y `checkpoint` de la propuesta anterior. El módulo sustituto de worker no tiene credenciales ni transporte real; el único transporte de prueba conecta a 127.0.0.1 a un puerto asignado por el mock, no al listener compartido. El registro de misión queda separado, deshabilitado, con el máximo original de 12 intentos y 36.000 s, sin cargar un prompt real. No se dejó ningún proceso residente.

El adaptador guarda por adelantado la intención de crear, enviar y cambiar modelo, confirma identidad y modelo con GET, preserva el hash del Goal, hace checkpoint y distingue HTTP 202, busy y artefactos. Solo trata como cuota `provider.free-limit` + 429 con mensaje **posterior** al inicio; aplica el cooldown legacy (mínimo 15 minutos; una hora si falta valor válido). El mock probó tanto continuación simulada en la sesión y contexto originales como ausencia de continuación: en esta última, no se reenvió nada. Un timeout de creación tampoco crea otra sesión. La prueba de plazo demuestra que el candidato no emite peticiones tras el vencimiento; **no** prueba parada selectiva en la API real. El catálogo del mock no acredita disponibilidad o coste hoy.

Reproducir dentro de la copia aislada de staging con Python 3.12: `python -B -m unittest -v test_goal_v4`. Los hashes del código candidato se registran en el manifiesto; no se publica código privado, ejecutables, registros brutos ni datos de sesión real. El repositorio conserva matriz y recibo saneado.

## Único siguiente paso y plan condicionado (no ejecutado)

Antes de autorizar una activación, acordar cómo demostrar en una sesión de prueba dedicada **la continuación real de Goal tras cambiar modelo**: un comando específico de reanudación que conserve el Goal o, si no existe, la única readmisión explícitamente autorizada tras cuota terminal y correlacionada, sin permitir reenvíos cuando siga pendiente o sea ambiguo. En el caso histórico se reemitió; en V4 eso no está habilitado. No se recomienda volver a CLI/SSE ni arrancar para ver qué pasa.

Para un futuro despliegue autorizado: reconciliar el intento V2 pausado y el plazo original (si venció, parar y pedir decisión); comprobar contrato, elegibilidad y seguridad de permisos; preparar backup con hashes y traspaso por el guardián actual usando el mismo mutex, sin procesos residentes paralelos; verificar que la parada se dirige únicamente a la nueva sesión dedicada y que opera si el supervisor falla; mantener el verificador de entregas separado de la confirmación de actividad. Ante fallo, conservar pausa y evidencias, detener solo el trabajo propio inequívocamente identificado si estuviera autorizado, comprobar que no queda activo y restaurar el punto de entrada/adopción desde el backup antes de devolver el control al guardián original. Nada de esto fue aplicado.

**Sin llamadas al servidor compartido, inferencias, cambios reales de modelo ni consultas de cuota. Piloto MRT NO AUTORIZADO; 0005D abierta.** Sin cambios en producción, originales, perfiles ni cola histórica. No se consultaron Krabby ni Adendas 07/08.
