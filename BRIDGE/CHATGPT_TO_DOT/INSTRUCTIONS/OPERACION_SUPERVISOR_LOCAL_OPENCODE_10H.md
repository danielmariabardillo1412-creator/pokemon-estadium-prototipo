# Operación supervisada de OpenCode en segundo plano — máximo 10 horas

**Fecha:** 2026-12-08  
**Rama obligatoria del puente:** main  
**Proyecto local:** F:/StadionLab  
**Directorio de control previsto:** F:/StadionLab/StadiumHD_OpenCode_001  
**Supervisor de referencia:** ejecutar_campana_opencode_3d.py (ruta local indicada por el propietario)  
**Tipo de encargo:** verificar/reutilizar o implementar un supervisor local persistente, probarlo con simulaciones y, si supera las compuertas, ejecutar una misión técnica de hasta 10 horas.  
**Supervisión externa:** Dot debe revisar el estado en cada uno de sus despertares programados, aproximadamente cada 30 minutos.

---

## 0. Instrucción principal

El propietario quiere que OpenCode trabaje durante un periodo prolongado sin que tenga que mantener abierta una sesión interactiva ni vigilar la ventana. El proceso debe continuar tarea tras tarea, conservar el estado, recuperarse de interrupciones y cambiar de proveedor/modelo cuando se agote una cuota gratuita.

No basta con iniciar OpenCode y dejarlo esperando. No basta con que el proceso siga vivo. No basta con que el agente diga que ha trabajado.

La operación solo se considera funcional si:

1. existe un supervisor local independiente de la ventana de OpenCode y del visor;
2. el supervisor lee una cola persistente y ejecuta una sola tarea a la vez;
3. cada tarea tiene una verificación independiente;
4. al agotarse la cuota de un proveedor, cambia automáticamente al siguiente modelo gratuito disponible, sin esperar inútilmente al mismo proveedor;
5. conserva el trabajo y puede reanudar después de un cierre o suspensión del ordenador;
6. Dot puede auditar su estado cada 30 minutos sin duplicar ni interferir con el trabajador;
7. el resultado final contiene archivos, pruebas, hashes y bloqueos verificables.

**No reinicies desde cero si el supervisor ya existe.** Primero inspecciona el supervisor de referencia y cualquier implementación previa dentro del proyecto. Reutiliza lo que esté probado y corrige solo los defectos demostrados.

## 1. Estado técnico que debe respetarse

La tarea documental A2 de Caterpie 010 ya está publicada y verificada en main.

Veredictos de A2:
- PARTIAL_STATIC_PATH: los seis draws de color tenían previsto usar PS_QA_Sample; las fuentes y los binarios examinados no conservan el DXBC exacto de aquella ejecución histórica.
- RUNTIME_BINDING_NOT_PROVEN: no existe evidencia runtime que vincule el bytecode histórico con el objeto creado por CreatePixelShader, su enlace por PSSetShader y los DrawIndexed que podían escribir en RT0.

Por tanto:
- no se ha demostrado quién escribió históricamente el RGB de (430,396), muestra 3;
- una futura sonda solo podría atribuir una reproducción nueva mientras falte la cadena histórica;
- el piloto MRT continúa **NO AUTORIZADO**;
- 0005D sigue abierta y ningún modelo está aprobado.

Esta operación no reabre A1 ni A2, no repite la búsqueda de capturas y no cambia sus veredictos.

## 2. Responsabilidades

### 2.1 Supervisor local

Es el proceso persistente que:
- lee y actualiza la cola;
- lanza OpenCode mediante CLI;
- controla los tiempos límite;
- detecta y clasifica errores;
- cambia de modelo ante límites de cuota;
- guarda logs y checkpoints;
- ejecuta verificadores independientes;
- publica el estado local;
- pausa, reanuda y recupera la operación sin crear procesos duplicados.

El supervisor es responsable de la continuidad. No delegues esa responsabilidad en Dot ni en una ventana abierta de OpenCode.

### 2.2 OpenCode

Es el trabajador técnico. Solo recibe la tarea activa del supervisor. No debe gestionar por su cuenta una segunda cola, crear supervisores paralelos ni abrir sesiones duplicadas.

### 2.3 Dot

Es el supervisor humano/externo de la operación. En cada despertar programado, aproximadamente cada 30 minutos:
- inspecciona el estado;
- verifica que el supervisor y el trabajador siguen vivos;
- comprueba que la tarea y el modelo son los esperados;
- comprueba el uso correcto del fallback;
- distingue actividad de progreso verificable;
- registra un control breve;
- interviene únicamente mediante los comandos seguros definidos aquí.

Dot no debe volver a enviar el prompt completo a OpenCode ni iniciar otra sesión para “ayudar”.

## 3. Ubicaciones y referencias locales

Proyecto local:
- F:/StadionLab

Directorio de control conocido:
- F:/StadionLab/StadiumHD_OpenCode_001

Último baseline local documentado:
- F:/StadionLab/StadiumHD_Renderer_004
- rama histórica: stadium-hd-audit-004
- SHA histórico: 1134f29ed80cef583707f9cbe367f70c0ddc32d5

Ese SHA es solo una referencia histórica. Antes de actuar, comprobar ruta, rama, HEAD, git status, cambios locales, procesos activos y hashes. No asumir que el estado local actual coincide.

Supervisor anterior de referencia:
- archivo: ejecutar_campana_opencode_3d.py
- ubicación local comunicada por el propietario: carpeta Pokemon Calvo - Control Integracion 3D.

Visor anterior opcional:
- archivo: visor_campana_3d.py
- ubicación local comunicada por el propietario: carpeta Pokemon Calvo - OpenAgent Control.

Herramientas locales comunicadas:
- Python 3.12.
- OpenCode CLI Windows.

Las rutas absolutas del perfil de usuario, ejecutables, configuración y credenciales son datos locales. Se pueden usar en la configuración privada del supervisor, pero **no se deben copiar a este repositorio público, informes públicos ni logs publicados**. No busques indiscriminadamente por todo el disco si alguna ruta no existe: informa del bloqueo y pide la ruta al propietario.

## 4. Fase 0 — inventario antes de modificar

Antes de crear, arrancar o reiniciar nada:

1. Comprueba que F:/StadionLab existe.
2. Inspecciona completamente F:/StadionLab/StadiumHD_OpenCode_001.
3. Comprueba si ya hay supervisor, cola, estado, logs, locks, scripts de arranque o procesos activos.
4. Comprueba el árbol de procesos: supervisor, OpenCode y posibles hijos.
5. Comprueba si existe una cola real y si está autorizada.
6. Lee el supervisor original ejecutar_campana_opencode_3d.py en la ubicación local indicada por el propietario.
7. Lee el visor anterior solo si aporta información sobre el estado; el supervisor no debe depender del visor.
8. Comprueba la versión de OpenCode y su ayuda CLI. Verifica los argumentos reales de opencode run, incluidos --dir, --model, --format, --pure, los mecanismos de sesión y cualquier opción de continuación.
9. Comprueba cómo se resuelven los proveedores y modelos en la instalación actual. No inventes identificadores de modelo.
10. Comprueba que los proveedores están autorizados y que las credenciales se obtienen mediante la configuración normal de OpenCode.

No muestres ni registres claves API, tokens, cookies, cabeceras de autorización, archivos de autenticación ni valores secretos de variables de entorno. No copies credenciales a un perfil nuevo ni las introduzcas en argumentos de proceso o logs.

Antes de continuar, deja un inventario con:
- archivos encontrados;
- archivos nuevos, si los hubiera;
- procesos y PID observados;
- rama/HEAD/git status;
- versión de Python y OpenCode;
- modelos que OpenCode reconoce;
- rutas locales configuradas, redactadas en cualquier salida pública;
- diferencias entre el supervisor antiguo y el nuevo.

Si ya hay un supervisor activo, no lances otro. Si hay una tarea activa, no la interrumpas para sustituirla por esta instrucción. Inspecciona y coordina primero.

## 5. Fase 1 — supervisor local persistente

Reutiliza la implementación anterior cuando sea posible. Crea una implementación específica de StadiumLab únicamente si la existente no satisface los requisitos.

El supervisor debe estar separado de:
- la ventana interactiva de OpenCode;
- VS Code;
- el visor;
- la sesión del usuario;
- la terminal desde la que se lanzó.

Debe ejecutarse en segundo plano en Windows y disponer de comandos de control claros.

### 5.1 Cola persistente

Cada tarea debe tener como mínimo:
- ID único;
- título;
- estado;
- directorio de trabajo;
- archivo de instrucciones o prompt;
- dependencias;
- modelos permitidos;
- timeout;
- número máximo de intentos;
- comprobación de éxito independiente;
- ruta de resultados;
- fecha de creación y actualización;
- motivo de bloqueo, si lo hay.

Estados mínimos:
- PENDING
- RUNNING
- VERIFYING
- APPROVED
- WAITING_FOR_QUOTA
- RETRYING
- BLOCKED
- FAILED
- PAUSED

Una tarea solo pasa a APPROVED si su verificador independiente devuelve éxito. El código de salida de OpenCode, por sí solo, no aprueba una tarea.

### 5.2 Estado y persistencia

Conserva como mínimo:
- queue.json;
- state.json;
- events.jsonl;
- status.md;
- lock/identidad del supervisor;
- salida separada por intento;
- stderr separado;
- checkpoint y resumen de recuperación de cada tarea.

Los cambios de estado deben escribirse de forma atómica (archivo temporal más reemplazo atómico o mecanismo equivalente). No dejes un JSON truncado si Windows se apaga o el proceso termina durante una escritura.

El registro de eventos debe ser acumulativo. No sobrescribas los intentos anteriores.

El estado debe permitir recuperar:
- tarea activa;
- último intento;
- modelo usado;
- último checkpoint;
- último resultado aprobado;
- tareas pendientes;
- tareas bloqueadas;
- motivo y hora del último bloqueo;
- última actividad del proceso;
- último progreso verificable.

### 5.3 Una sola instancia

Debe existir un mecanismo robusto para garantizar un único supervisor activo por cola:
- mutex de Windows o lock con validación de PID e identidad del proceso;
- detección de lock obsoleto;
- protección frente a dos arranques simultáneos;
- recuperación segura tras cierre inesperado.

No elimines un lock solo porque su fecha sea antigua. Comprueba que el PID/instancia ya no existe y que no hay un proceso OpenCode hijo trabajando.

Nunca permitas dos OpenCode ejecutando simultáneamente la misma tarea o modificando el mismo directorio.

### 5.4 Ejecución de OpenCode

La forma de invocación propuesta por el propietario es equivalente a:

opencode run --pure --dir <directorio> --model <proveedor/modelo> --format json <instrucciones>

Antes de usarla, verifica la sintaxis exacta en la versión instalada. No presupongas que todos los flags existen ni que --pure conserva el perfil, las credenciales o la sesión como se espera.

Guarda:
- comando sin secretos;
- modelo;
- directorio;
- PID;
- hora de inicio y fin;
- código de salida;
- stdout;
- stderr;
- clasificación del resultado.

Si OpenCode permite continuar una sesión con otro modelo, prueba el mecanismo con una tarea sintética. Si no permite continuarla, prepara una recuperación explícita desde los checkpoints y el resumen del intento anterior. No reinicies la misión completa ni pierdas cambios parciales.

Antes de repetir una tarea tras un error, inspecciona los archivos modificados y conserva el diff. No repitas operaciones con efectos secundarios inciertos.

### 5.5 Segundo plano y ciclo de vida

El supervisor debe poder arrancarse desde un comando y continuar aunque se cierre la ventana que lo inició.

Debe ofrecer, como mínimo, comandos equivalentes a:
- start
- status
- pause
- resume
- stop
- logs
- verify

La pausa debe persistirse y respetarse tras reiniciar. No reanudes una cola pausada por el propietario sin autorización.

stop debe cerrar ordenadamente el trabajador y el supervisor, conservando el estado. No debe borrar logs ni checkpoints.

El tiempo de ejecución de esta operación será configurable y tendrá un máximo de 10 horas desde el inicio real de la misión. Si el ordenador entra en suspensión, Windows detendrá la ejecución efectiva: registra el intervalo sin actividad y reanuda al despertar, pero no declares que el supervisor trabajó mientras el equipo estaba suspendido. No cambies la configuración de energía de Windows sin autorización expresa.

### 5.6 Estado legible

El estado debe distinguir claramente:
- supervisor activo;
- OpenCode activo;
- proveedor/modelo actual;
- tarea actual;
- espera por cuota;
- espera por reintento;
- verificación en curso;
- tarea aprobada;
- tarea bloqueada;
- cola pausada;
- proceso caído;
- tiempo desde el último progreso verificable.

**Proceso vivo no equivale a progreso.** Tokens generados, tiempo de CPU, mensajes repetidos o un agente que dice “sigo trabajando” no son resultados válidos.

## 6. Fase 2 — fallback automático de modelos gratuitos

El defecto que no debe repetirse es el de la operación anterior: OpenCode agotó la cuota de MiMo y se quedó parado sin cambiar al siguiente modelo, aunque existían alternativas gratuitas.

La cadena de prioridad que debe comprobarse es:

1. MiMo V2.6 Flash Free.
2. DeepSeek V4 Flash Free.
3. Hy4.
4. SubQ Savant 1.4 Free.

La lista es una prioridad de búsqueda, no una garantía de que todos los modelos sigan disponibles. Verifica el identificador exacto que reconoce OpenCode, el proveedor real, la modalidad gratuita y la autorización local. No inventes IDs ni sustituyas silenciosamente un modelo por otro.

No utilices modelos de pago, saldo de pago, créditos facturables ni endpoints con coste. Si no se puede demostrar que un modelo es gratuito en la cuenta/proveedor configurado, exclúyelo.

### 6.1 Regla obligatoria ante cuota agotada

Cuando un modelo devuelva un error inequívoco de cuota agotada, límite diario/mensual o disponibilidad gratuita agotada:

1. conserva el log y el checkpoint;
2. clasifica el error;
3. registra proveedor/modelo, hora y cualquier Retry-After o fecha de reset;
4. marca ese modelo como temporalmente no disponible;
5. **cambia inmediatamente al siguiente modelo gratuito disponible**;
6. continúa la misma tarea desde el último checkpoint seguro;
7. no esperes al reset del primer proveedor mientras existan otros modelos gratuitos configurados y autorizados.

No vuelvas a probar el mismo modelo agotado en bucle.

### 6.2 Clasificación de errores

Distingue, como mínimo:
- cuota diaria/mensual agotada;
- rate limit temporal;
- error de autenticación;
- proveedor no configurado;
- modelo inexistente/no reconocido;
- error de facturación o modelo de pago;
- error de red;
- timeout;
- error interno del proveedor;
- error de OpenCode;
- fallo real de la tarea.

Política:
- **Cuota agotada:** saltar inmediatamente al siguiente modelo.
- **Rate limit temporal:** respetar el tiempo indicado para ese modelo y probar el siguiente mientras tanto.
- **Autenticación/configuración:** marcar ese proveedor como no disponible; no reintentar en bucle.
- **Modelo inexistente:** excluirlo y registrar el ID rechazado.
- **Facturación/coste no confirmado:** detener el uso de ese modelo; nunca asumir que es gratuito.
- **Error transitorio de red:** reintento limitado y con backoff; después, fallback.
- **Fallo de tarea:** no atribuirlo automáticamente a la cuota ni repetirlo indefinidamente.

Si todos los modelos gratuitos están agotados, pasar a WAITING_FOR_QUOTA, guardar la hora de próxima comprobación y esperar al reset más próximo conocido. Si no existe hora de reset, usar una espera limitada y creciente, sin bucles rápidos ni llamadas repetidas.

### 6.3 Continuidad entre modelos

El cambio de modelo no debe:
- borrar el estado;
- duplicar tareas;
- descartar cambios ya escritos;
- repetir desde cero una misión larga;
- perder el directorio de trabajo;
- aprobar una tarea sin verificación.

Antes de cambiar de modelo:
- guarda el estado;
- guarda el diff de archivos;
- registra el último resultado verificable;
- crea un resumen de recuperación breve y fiel;
- identifica qué queda pendiente y qué no debe repetirse.

El nuevo modelo recibe el mismo ID de tarea, las instrucciones originales y el checkpoint/resumen de recuperación. Si no puede garantizarse una continuación segura, marca la tarea BLOCKED y explica el motivo en vez de duplicar efectos.

## 7. Fase 3 — pruebas del supervisor antes del trabajo real

No consumas cuota real para probar el mecanismo de control. Crea un ejecutable simulado/falso de OpenCode o un adaptador de pruebas que permita reproducir respuestas deterministas.

Prueba, como mínimo:

1. una cola con dos tareas: la primera se aprueba y la segunda empieza automáticamente;
2. proceso con código de salida 0 pero verificador fallido: no debe aprobarse;
3. error simulado de cuota de MiMo: debe saltar a DeepSeek;
4. error simulado de cuota de DeepSeek: debe saltar a Hy4;
5. error simulado de cuota de Hy4: debe saltar a SubQ;
6. los cuatro proveedores agotados: debe entrar en espera, sin bucle;
7. error de autenticación: debe marcar el proveedor no disponible y continuar con otro;
8. timeout: debe registrar el intento y conservar el estado;
9. cierre inesperado del supervisor: al relanzar debe recuperar la cola sin duplicar tarea;
10. reinicio con una tarea ya aprobada: debe conservarla y no ejecutarla otra vez;
11. pausa: debe quedar registrada y respetarse al reiniciar;
12. reanudación: debe continuar desde el checkpoint;
13. doble arranque: el segundo supervisor debe negarse a iniciar;
14. redacción de logs: ningún secreto debe aparecer en stdout, stderr, eventos o estado;
15. verificador independiente: una tarea solo se aprueba cuando pasa la comprobación declarada.

Publica un resumen de resultados de estas pruebas. Si alguna falla, corrígela antes de lanzar la misión real.

No simules el fallback llamando repetidamente a proveedores reales. La prueba de fallback debe ser reproducible, gratuita y sin credenciales.

## 8. Fase 4 — misión real de OpenCode, máximo 10 horas

Cuando el supervisor haya pasado las pruebas y exista al menos un modelo gratuito que pueda iniciar trabajo, arranca la cola real autorizada. Mantén configurados los demás modelos como fallback.

Si no hay ningún modelo gratuito utilizable, no inicies una tarea que vaya a quedar detenida inmediatamente. Deja el supervisor preparado, registra el motivo y espera a que exista disponibilidad.

### 8.1 Tarea única: Caterpie 010 — preparar una solución de atribución para una reproducción

ID sugerido:
0005D-CATERPIE-010-ATTRIBUTION-CANDIDATE

Objetivo: preparar una solución técnica implementable para una futura reproducción instrumentada, sin afirmar que resuelve la atribución histórica.

Usa los informes A1 y A2 ya publicados y verificados como contexto. No repitas A1 ni A2.

Investiga y prepara, en un directorio candidato aislado:

**A. Trazabilidad D3D11**
- CreatePixelShader;
- SHA-256 del DXBC que se entrega a la API;
- identidad del objeto PS creado;
- PSSetShader, contexto y estado enlazado;
- DrawIndexed y ordinal de llamada;
- relación entre objeto PS activo y draw;
- Render Targets, Depth Stencil, Rasterizer State, Blend State y Depth Stencil State;
- contextos diferidos/command lists, si existen.

**B. Etiquetado de fragmento/MRT**
- viabilidad de una salida MRT secundaria en la misma invocación que escribe RT0;
- identificador de draw;
- SV_PrimitiveID, si puede incorporarse sin atribución ambigua;
- SV_SampleIndex;
- correspondencia de la etiqueta con la escritura aceptada;
- compatibilidad MSAA y estados de RT1.

**C. Neutralidad y límites**
- explicar qué cambios de shader podrían afectar RT0;
- no asumir que SV_Coverage demuestra que una muestra pasó profundidad;
- no sustituir la identidad del escritor por un pase ID independiente;
- diseñar una comparación A/B futura para comprobar neutralidad;
- separar rigurosamente atribución histórica y atribución de una reproducción.

Puedes preparar código candidato y un diff de propuesta en un directorio separado. No apliques el parche a producción.

### 8.2 Restricciones técnicas de esta misión

Queda expresamente prohibido:
- ejecutar GPU;
- ejecutar el juego o binarios históricos;
- RenderDoc/PIX Replay;
- capturas nuevas;
- builds o compilaciones;
- generar DXBC nuevo;
- ejecutar el piloto MRT;
- Blender o renders;
- pruebas de rendering;
- modificar producción;
- modificar originales;
- modificar Koffing o Ruta B;
- acceder a Krabby o sus pruebas privadas;
- reabrir Adendas 07/08;
- interrumpir procesos activos.

Se permiten análisis estáticos, lectura de código autorizado, documentación, scripts de auditoría que no ejecuten el renderer, hashes de archivos existentes y pruebas unitarias del propio supervisor.

La misión de OpenCode no debe repetir el trabajo documental ya concluido por Dot. Si encuentra una contradicción, documenta la evidencia y no reescribe los veredictos de A1/A2.

### 8.3 Entregables de la misión técnica

En el directorio de control/candidatos, prepara:

1. INFORME_NOCTURNO.md
2. ARQUITECTURA_INSTRUMENTACION.md
3. CANDIDATE_PATCH.diff, si existe una propuesta de código real.
4. VALIDACION_ESTATICA.md
5. SHA256SUMS.txt
6. BLOQUEOS_Y_SIGUIENTE_PASO.md
7. PLAN_PILOTO_FUTURO.md

Cada afirmación debe etiquetarse como:
- hecho demostrado;
- inferencia;
- hipótesis;
- propuesta;
- prueba no ejecutada.

No publiques en el puente público código protegido, EXE, DLL, PDB, DXBC, capturas, trazas, ROMs, modelos, texturas ni recursos de terceros. Los artefactos candidatos permanecen localmente hasta revisión del propietario.

## 9. Fase 5 — supervisión de Dot cada 30 minutos

En cada despertar programado, aproximadamente cada 30 minutos, Dot debe realizar una comprobación breve, repetible y basada en evidencias.

### 9.1 Comprobaciones obligatorias

Leer el estado local del supervisor y comprobar:

1. ¿Existe un único supervisor activo?
2. ¿Está vivo el proceso OpenCode hijo esperado?
3. ¿Cuál es la tarea activa y su ID?
4. ¿Qué proveedor/modelo está usando ahora?
5. ¿Cuántos modelos se han probado, cuáles se han agotado y cuál es el siguiente fallback?
6. ¿Se ha producido un error de cuota? Si sí, ¿ha cambiado al siguiente modelo gratuito?
7. ¿Cuál es la hora del último heartbeat?
8. ¿Cuál es la hora del último progreso verificable?
9. ¿Qué archivos nuevos/cambiados existen desde el control anterior?
10. ¿Ha pasado algún verificador independiente?
11. ¿Hay tareas pendientes, bloqueadas o aprobadas?
12. ¿Cuánto tiempo queda del máximo de 10 horas?
13. ¿Se respetan las restricciones de la misión?

No copiar ni publicar logs completos. Extraer solo la información necesaria y redactada.

### 9.2 Actividad frente a progreso

Clasificar cada control como uno de estos estados:

- ACTIVE_WITH_VERIFIED_PROGRESS
- ACTIVE_NO_VERIFIED_PROGRESS
- WAITING_FOR_QUOTA
- WAITING_RETRY
- VERIFYING
- PAUSED
- BLOCKED
- SUPERVISOR_DOWN
- MACHINE_UNREACHABLE_OR_ASLEEP
- COMPLETED

Un proceso vivo, una salida de texto o un contador de tokens no cuentan como progreso. El progreso requiere cambios verificables: checkpoint, archivo candidato, prueba superada, hash, decisión técnica nueva con evidencia o tarea aprobada.

### 9.3 Intervenciones permitidas

Por defecto, Dot observa y registra. No envía prompts adicionales.

Puede:
- consultar status y logs;
- verificar el PID y el árbol de procesos;
- comprobar la cola y el último checkpoint;
- usar el comando documentado resume únicamente si el supervisor cayó, no existe ningún trabajador activo, el lock es obsoleto y el propietario no dejó la cola pausada;
- pausar la operación si detecta una acción prohibida, modificación de producción o riesgo claro de corrupción, preservando los archivos y explicando la causa.

No puede:
- iniciar un segundo supervisor;
- iniciar otra sesión OpenCode;
- cambiar manualmente el modelo o las credenciales;
- editar el prompt activo o la cola;
- eliminar locks sin verificar;
- matar un proceso activo solo porque lleve tiempo sin producir archivos;
- borrar, revertir o sobrescribir cambios;
- ampliar el alcance técnico;
- autorizar el piloto MRT;
- acceder a Krabby o Adendas 07/08.

Si el supervisor sigue vivo pero parece bloqueado, inspecciona primero. No reinicies automáticamente. Si no puedes distinguir entre bloqueo, espera legítima y suspensión de Windows, registra BLOCKED o MACHINE_UNREACHABLE_OR_ASLEEP y no dupliques procesos.

Si el supervisor no ha cambiado de modelo tras un error de cuota y hay un fallback gratuito configurado, registra el fallo del supervisor. No abras otra sesión manual para ocultarlo.

### 9.4 Registro de cada control

Mantén un único informe acumulativo:
BRIDGE/DOT_TO_CHATGPT/REPORTS/2026-12-08_OPERACION_SUPERVISOR_LOCAL_OPENCODE_10H.md

Añade una entrada por cada despertar de Dot con:
- hora;
- estado clasificado;
- supervisor y trabajador (vivos/no vivos);
- tarea e ID;
- modelo actual;
- cuota/fallback;
- último progreso verificable;
- cambios desde el control anterior;
- intervención realizada o “solo observación”;
- bloqueo o riesgo.

Publica únicamente resúmenes redactados. No incluyas rutas personales completas, claves, tokens, logs en bruto ni contenido protegido.

Si no existe acceso local en un despertar, dilo expresamente. No afirmes que has inspeccionado procesos locales si solo has podido leer GitHub.

## 10. Publicación y coordinación GitHub

Este repositorio es el puente público de documentación Dot ↔ ChatGPT, no el proyecto local del juego.

- Rama obligatoria: main.
- No crear ramas nuevas.
- No subir el código local del renderer ni artefactos protegidos.
- Publicar esta instrucción y, cuando corresponda, informes resumidos, inventarios saneados y hashes.
- No sobrescribir informes anteriores.
- No incluir credenciales ni rutas personales completas.
- Actualizar BRIDGE/CURRENT_CONTEXT.md solo después de verificar byte a byte cada entrega publicada.
- El informe de supervisión debe indicar qué controles fueron realmente observados y cuáles no pudieron ejecutarse.

La publicación de esta instrucción no significa que el supervisor local ya esté implementado ni que OpenCode ya haya empezado. Eso solo puede afirmarse después de comprobarlo en el ordenador.

## 11. Criterios de aceptación de la operación

La operación se considera preparada cuando:
1. se ha inspeccionado el supervisor anterior;
2. se ha verificado si ya existe un supervisor válido en StadiumLab;
3. el supervisor local funciona en segundo plano;
4. existe un solo supervisor por cola;
5. el estado y la cola sobreviven a un reinicio;
6. las pruebas sintéticas de encadenamiento, verificación fallida, fallback, pausa, reanudación y recuperación pasan;
7. los modelos gratuitos se resuelven con IDs exactos;
8. el cambio automático de modelo ante cuota queda demostrado con pruebas sintéticas;
9. los secretos no aparecen en los logs;
10. la tarea real tiene verificador independiente;
11. Dot puede auditar el estado sin crear procesos duplicados.

La operación nocturna se considera completada cuando:
- la misión técnica termina o llega al límite de 10 horas;
- todos los resultados están guardados;
- los verificadores se han ejecutado;
- los hashes están calculados;
- el informe final distingue hechos de hipótesis;
- el supervisor queda en estado conocido y no deja procesos huérfanos.

## 12. Parada y entrega final

Al completar la misión o alcanzar las 10 horas desde el arranque real:

1. no inicies otra misión;
2. guarda el estado;
3. cierra ordenadamente el trabajador si sigue activo;
4. conserva cola, eventos, logs, checkpoints y diffs;
5. no borres sesiones ni archivos;
6. no publiques artefactos protegidos;
7. entrega al propietario los comandos exactos para consultar, pausar, reanudar y detener;
8. indica el archivo exacto de estado y el directorio local de resultados;
9. informa de cuántas horas estuvo realmente ejecutándose el equipo y cuánto tiempo estuvo suspendido o inaccesible;
10. espera nuevas instrucciones.

**Prioridad absoluta:** continuidad verificable, fallback real, cero duplicados, cero costes no autorizados, cero modificaciones accidentales y honestidad sobre lo que se ha demostrado.

No declares que OpenCode trabajó diez horas si el ordenador estuvo suspendido, si solo permaneció abierto sin progreso o si se quedó esperando una cuota.