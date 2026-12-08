# Matriz V3 — Handshake SSE aislado

| Control | Veredicto | Evidencia |
|---|---|---|
| 1. Sesión fresca | PASS_SIMULATED | Primer evento: saludo canónico. Ante la misma entrada, V2 enviaba un comentario. Sin session.idle inicial. |
| 2. Admisión única | PASS_SIMULATED | Un centinela; segundo envío rechazado. Identidad persistida antes del primer POST. |
| 3. Respuesta y cierre | PASS_SIMULATED | El cliente de protocolo recibe respuesta y fin por SSE en la misma conexión, y verifica EOF. |
| 4. Bytes | PASS_SIMULATED | UTF-8 no ASCII multilínea, archivo binario, igualdad completa sin CR añadido. |
| 5. Framing y reconexión | PASS_SIMULATED | Fragmentos de un byte, CRLF y LF, varios data, heartbeat y cierre; saludo no duplicado al reconectar. |
| 6. Aislamiento | PASS_SIMULATED | Dos identidades y dos filtros. Sin filtración cruzada; el saludo no conserva ID ni datos del origen. |
| 7. Negativos | PASS_SIMULATED | Rechazo de tipos desconocidos incluso con ID propio, errores, JSON inválido, ID ajeno anidado y exceso de tamaño. |
| 8. Admisión ambigua | PASS_SIMULATED | Corte tras POST: 502 y segundo POST rechazado sin reenviar; regresión UNKNOWN en transporte y BLOCKED en núcleo. |
| 9. Timeout y cierre prematuro | PASS_SIMULATED | Timeout del flujo, SSE truncado y error de sesión no producen admisión ni creación de sesión. |
| 10. Regresión | PASS_SIMULATED | 5 pruebas de filtro, 3 de transporte y 1 de núcleo. Sin repetir el handoff. |
| CLI instalada v2.4.2 completa contra mock | NOT_TESTED / BLOCKED | No se pudo demostrar una frontera de red por proceso para la CLI nativa. |
| Adaptador integrado | NOT_TESTED | La compuerta anterior no se superó. Archivo instalado y procesos compartidos intactos. |

Los 10 controles simulados se agrupan en 6 pruebas de protocolo. El banco HTTP local tiene un backend falso en memoria y el cliente solo alcanza los puertos efímeros permitidos. Esto no demuestra aislamiento ni cierre de la CLI nativa.
