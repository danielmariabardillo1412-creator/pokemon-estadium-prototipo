# V4 — Pruebas Goal/API con mock

Banco HTTP loopback efímero, Python 3.12.10, reloj sintético, sin OpenCode instalado ni proveedores. Los estados de continuidad del servidor son fixtures, no observaciones runtime reales.

| Caso | Control | Resultado |
|---|---|---|
| 01 | Crear, guardar ID y releer la sesión antes del Goal | PASS |
| 02 | Un solo POST, cuerpo exacto | PASS |
| 03 | HTTP aceptado, espera y busy explícito | PASS |
| 04 | Cuota inequívoca MiMo → DeepSeek; cooldown mínimo | PASS |
| 05 | Sin confirmación del GET no se acepta el cambio ni se insiste | PASS |
| 06 | MiMo → DeepSeek → Hy4 → SubQ en la misma sesión | PASS |
| 07 | Goal y contexto del mock intactos; checkpoint persiste tras recarga | PASS |
| 08 | 429 genérico, rate limit, autenticación, transitorio, sello antiguo/igual y código incorrecto no son cuota | PASS |
| 09 | Cuatro modelos en cooldown; waiting_quota, sin otro Goal | PASS |
| 10 | Admisión incierta no se reenvía | PASS |
| 11 | Reinicio tras creación ambigua no crea sesión duplicada | PASS |
| 12 | Lease exclusivo, fallo de reemplazo conserva JSON anterior, fixture 004–006 inalterado; reinicio sin segundo envío | PASS |
| 13 | Modelo cambiado sin continuación en el mock: espera segura, no reenvío | PASS |
| 14 | Pausa y plazo sin peticiones; rechaza cambiar el plazo | PASS |
| 15 | Catálogo con coste de caché no elegible | PASS |
| Producción | API real, continuidad, paro selectivo, activación y entrega Caterpie | NOT_TESTED / NO AUTORIZADO |

Recibo de ejecución: `V4_TEST_RESULTS.txt`; reproducibilidad local y hashes en el informe y `V4_MANIFEST.json`.
