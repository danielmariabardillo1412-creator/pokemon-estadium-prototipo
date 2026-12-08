# 0005D-CATERPIE-010-ATTRIBUTION-CANDIDATE · BLOQUEOS_Y_SIGUIENTE_PASO

**Fecha:** 2026-12-08 · **Estado:** propuesta estática entregada; sin ejecución. **Piloto MRT NO AUTORIZADO.** 0005D abierta. Ningún modelo aprobado. Ningún RGB histórico atribuido.

---

## 1. Bloqueos concretos

### B1 — No hay captura ni traza del Full histórico (heredado de A1)

- **Evidencia:** A1 = `NOT_FOUND_IN_SEARCHED_SCOPE`. 5.014 archivos y 269 textos cribados; ningún binario de captura ni contenedor de Full. Los 30 DXBC con hash `3351b1c4c3906989d89ac92ef2836ed649fdab9f95a5713979f65a53262809c3` pertenecen a controles **posteriores** OM010, volcados **antes de `CreatePixelShader`**.
- **Efecto:** no existe el artefacto que enlace hash de DXBC → objeto creado → enlace → evento `DrawIndexed` del Full original.
- **No se intenta superar:** A1 está cerrada; no se repite sin una pista nueva y verificable.

### B2 — El enlace runtime histórico no está probado (heredado de A2)

- **Evidencia:** A2 = `RUNTIME_BINDING_NOT_PROVEN`. Ningún registro correlaciona `CreatePixelShader`, `PSSetShader` y contexto con los seis draws; objeto, contexto y evento API quedan nulos. El testigo `[qa-draw]` se emite después de la llamada, no consulta `PSGetShader` ni emite ID de evento de Direct3D.
- **Efecto:** el RGB de `(430,396)` m3 **no es atribuible** al Full histórico con los artefactos actuales.

### B3 — El hash de DXBC conocido no es un hash histórico acreditado

- **Evidencia:** A2 §1: falta la identidad del compilador HLSL cargado en aquel proceso; no se conserva el DXBC entregado allí ni un registro completo de las ramas seleccionadas. El literal HLSL de entrada y el DXBC reconstruido tampoco coinciden entre sí como texto (`9b0b88…` vs `ac0d96…`).
- **Efecto:** ni siquiera la identidad del programa del Full original queda fijada; H2 del `INFORME_NOCTURNO.md` sigue siendo hipótesis.

### B4 — La neutralidad de la instrumentación no está demostrada

- **Evidencia:** Revisión de neutralidad, viabilidad **PARTIAL**: añadir un destino de auditoría cambia la configuración del pipeline y no está demostrado que conserve RT0; un segundo RTV puede cambiar la ruta interna del OM aun con igual código fuente; cambiar firma/bytecode puede reordenar instrucciones, *live ranges*, derivadas y descartes.
- **Efecto:** sin preflight autorizado y sin A/B que demuestre que B no cambia ningún valor primario, ninguna medición sería interpretable.

### B5 — El piloto MRT no está autorizado

- **Evidencia:** `inputs/CUADERNO_CATERPIE_010.md` y A1/A2/Revisión declaran literalmente **"Piloto MRT NO AUTORIZADO"**; este intento mantiene la declaración.
- **Efecto:** no hay ejecución posible ni deseable en este intento. Todo lo entregado es diseño estático.

### B6 — No hay candidato real verificable ⇒ no se entrega `CANDIDATE_PATCH.diff`

- **Evidencia de este intento:** las lecturas fuera de `inputs/` fueron rechazadas por permisos; no se leyó el código fuente del host/renderer (`native_audit.cpp`, `host_samples.cpp`) ni ningún archivo de producción. Además, **compilar o compilar de nuevo está prohibido** en este alcance, de modo que ningún parche podría validarse.
- **Efecto:** escribir un `.diff` con *hunks* reconstruidos de memoria a partir de referencias de línea de A2 sería **fabricar evidencia**. Por eso el archivo no se entrega. Condición para crearlo en el futuro: lectura autorizada del fuente real, parche mínimo que conserve `SV_SampleIndex` y la ruta RT0, y validación estática + revisión independiente **sin** compilación ni ejecución en este alcance.

### B7 — Los hashes de entrega los sella el verificador

- **Evidencia:** cuaderno: "SHA256SUMS.txt: el supervisor lo calcula/sella localmente. No inventes hashes ni declares que el verificador pasó."
- **Efecto:** este intento **no** calcula ni publica hashes de entrega; el archivo `SHA256SUMS.txt` queda como marcador de pendiente para el supervisor/verificador. **Ninguna verificación ha pasado.**

### B8 — Intento 001 bloqueado por admisión incierta

- **Evidencia:** cuaderno: "Estado: intento 001 bloqueado por admisión incierta. No hay entrega verificada."
- **Efecto:** no hay entrega previa que conservar ni que reutilizar; este intento parte de cero y solo añade documentación. La admisión del verificado final sigue en manos del supervisor.

### B9 — Restricciones de alcance que siguen vigentes

GPU, juego, ejecutables o DLLs históricas, replay, captura, build, compilación, nuevo DXBC, Blender, render, piloto MRT y shell con esos efectos: **prohibidos**. Prohibido tocar producción, originales, Koffing, Ruta B, Krabby, Adendas 07/08 y procesos existentes. Prohibido repetir A1/A2, delegar o abrir otras sesiones, y acceder a credenciales, logs privados o recursos protegidos.

---

## 2. Qué queda conservado

- `INFORME_NOCTURNO.md` — hechos, inferencias, hipótesis, propuestas y pruebas no ejecutadas, etiquetados.
- `ARQUITECTURA_INSTRUMENTACION.md` — cadena de atribución completa nodo a nodo, draw lógico vs evento API, contextos diferidos sin asumir su existencia.
- `VALIDACION_ESTATICA.md` — dependencias, límites de neutralidad y observación de la etiqueta en la escritura final.
- `PLAN_PILOTO_FUTURO.md` — diseño A/B con controles, estado 4×/0, identidad y parada; piloto **NO AUTORIZADO**.
- Este documento.

Nada de lo conservado constituye medición, aprobación de modelo ni atribución histórica.

---

## 3. Único siguiente paso

> **Único siguiente paso:** verificación **independiente** de esta entrega por el supervisor/verificador: revisar los documentos del directorio `candidate/0005D-CATERPIE-010-ATTRIBUTION-CANDIDATE/` (`INFORME_NOCTURNO.md`, `ARQUITECTURA_INSTRUMENTACION.md`, `VALIDACION_ESTATICA.md`, `BLOQUEOS_Y_SIGUIENTE_PASO.md`, `PLAN_PILOTO_FUTURO.md`, `SHA256SUMS.txt`), calcular y **sellar localmente** `SHA256SUMS.txt` sobre los archivos tal como están, y devolver el resultado de esa verificación.

Todo lo demás (preflight, reproducción instrumentada, piloto MRT, control A, réplicas) queda **fuera** de este paso y exige autorización expresa del usuario en un momento posterior; mientras esa autorización no exista, no se ejecuta nada y el estado se mantiene: **Piloto MRT NO AUTORIZADO · 0005D abierta · ningún modelo aprobado · RGB histórico sin atribuir.**
