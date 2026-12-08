# V5 — Matriz de comprobaciones

| Comprobación | Resultado | Evidencia |
|---|---|---|
| Identificar listener, proceso, versión y hash | PASS estático | V5_STATIC.json |
| Contrato de sesión, modelo y comando | PASS estático | V5_STATIC.json |
| Clasificador de cuota, cierre de ejecución y pausa | PASS estático | V5_STATIC.json; no se forzó error |
| Candidato explícito a continuar mismo Goal: `goal resume` | ENCONTRADO, NO PROBADO | Conserva ID/objetivo en la rama paused |
| Correlación de cambios y admisiones del 7 | PASS documental | V5_HISTORY_SANITIZED.json |
| Entorno desechable, aislamiento verificable | BLOCKED | No Windows aislado disponible sin instalar/habilitar |
| Solo cambio tras cuota inequívoca | NOT_RUN | Sin aislamiento |
| Segunda prueba: reemitir texto tras terminal, una ejecución y sin duplicados | NOT_RUN | Sin aislamiento |
| Admisión ambigua, sin reenvío | NOT_RUN | Sin aislamiento; condición obligatoria |
| Conservación de infraestructura, plazo y cola | PASS no intrusivo | Mismas identidades y SHA antes/después |
| **Veredicto runtime** | **C / NOT DEMONSTRATED** | No atribuir A ni B a un ensayo no realizado |
