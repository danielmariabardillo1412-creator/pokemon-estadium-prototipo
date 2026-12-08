# 0005D-CATERPIE-010-ATTRIBUTION-CANDIDATE · INFORME_NOCTURNO

**Fecha:** 2026-12-08
**Alcance:** propuesta estática y aislada para atribuir un escritor de RGB en una **futura reproducción** de Caterpie 010, vista `3_0`, píxel `(430,396)`, muestra `3`.
**Estado:** sin ejecución de nada. **Piloto MRT NO AUTORIZADO.** 0005D abierta. Ningún modelo aprobado. **Ningún RGB histórico atribuido.**

**Fuentes utilizadas (únicamente copias saneadas en `inputs/`):**

- `inputs/2026-12-08_0005D_A1_LOCALIZACION_CAPTURA_HISTORICA_010.md` (A1)
- `inputs/2026-12-08_0005D_A2_RECONSTRUCCION_ESTATICA_SHADER_DRAW_010.md` (A2)
- `inputs/2026-12-08_0005D_REVISION_NEUTRALIDAD_010.md` (Revisión de neutralidad)
- `inputs/CUADERNO_CATERPIE_010.md` (cuaderno de trabajo)

**Etiquetas usadas en todo el documento:**

- `[HECHO]` — evidencia documental citable en una de las fuentes.
- `[INFERENCIA]` — razonamiento derivado de hechos; no es evidencia directa.
- `[HIPÓTESIS]` — afirmación sin verificar; requiere prueba futura.
- `[PROPUESTA]` — diseño propuesto para una futura reproducción; no ejecutado.
- `[PRUEBA NO EJECUTADA]` — no se ejecutó en este intento ni está autorizada.

---

## 1. Hechos documentales

### 1.1 A1 — localización de la captura histórica

- `[HECHO]` Resultado A1: `NOT_FOUND_IN_SEARCHED_SCOPE`. No se localizó una captura D3D11 ni traza de API vinculable a alguna de las tres réplicas originales.
- `[HECHO]` A1 examinó 5.014 archivos del alcance y cribó 269 textos, más 182 nombres del árbol Git pertinentes; no apareció ningún binario de captura ni contenedor candidato de Full. No es una afirmación de inexistencia global.
- `[HECHO]` Los 30 archivos DXBC con firma DXBC y SHA-256 `3351b1c4c3906989d89ac92ef2836ed649fdab9f95a5713979f65a53262809c3` pertenecen a controles **posteriores** OM010 (15 ejecuciones `-Full` y 15 sin ese sufijo). El hook de OM010 vuelca **antes de `CreatePixelShader`** y no registra la identidad devuelta ni `PSSetShader` en Range-010.
- `[HECHO]` Huella focal confirmada en las tres réplicas: `4189a3b5d963bf7b06f2a3e5a759cd08647935dc055ea152decd00e7a6e3116a`; m3 RGBA **[204,198,120,255]**, profundidad **0x3f7ec0ae**, resolve **[113,139,77,255]**.
- `[HECHO]` La telemetría `[qa-draw]`/`[qa-state]` enumera programas, conteos y estado resumido; **no** lleva objeto PS, contexto y enlace de shader correlacionados con cada draw, ni una secuencia API completa de clears, copias y posibles escrituras posteriores de RT0.
- `[HECHO]` Decisión A1: mantener sin atribuir el RGB histórico y no repetir la búsqueda sin una pista nueva y verificable. Cualquier sonda futura solo podrá identificar al escritor de una **reproducción**.

### 1.2 A2 — ruta estática Pixel Shader → DrawIndexed

- `[HECHO]` Resultado A2: **A. `PARTIAL_STATIC_PATH`** y **B. `RUNTIME_BINDING_NOT_PROVEN`**. Las tres réplicas tienen el mismo EXE y la misma DLL verificados contra sus pines; la ruta de color prevista para sus seis draws es `PS_QA_Sample`, perfil `ps_5_0`.
- `[HECHO]` El DXBC conocido (`3351b1c4…09c3`) es una referencia posterior fuerte, **no** un hash histórico acreditado: falta la identidad del compilador HLSL cargado en aquel proceso, no se conserva el DXBC entregado allí ni un registro completo de las ramas seleccionadas.
- `[HECHO]` Ninguno de los tres registros correlaciona el objeto devuelvido por `CreatePixelShader`, su `PSSetShader` y el contexto con los seis draws. El SHA del DXBC histórico, el objeto de PS, el ID de contexto y el evento API quedan **nulos**.
- `[HECHO]` Enlace estático citado por A2: `host_samples.cpp:1126` establece `ps.Get()` **una vez antes** de la iteración (no una vez por material); `native_audit.cpp:1436` alcanza `DrawIndexed(p.count,0,0)` con `R32_UINT` y offset 0 en el modo `full`.
- `[HECHO]` Los seis programas son **selects de un mismo shader**, no seis objetos PS distintos. Secuencia de programas de los seis draws de Caterpie: **5, 4, 1, 2, 3, 6** (materiales BodyVco00 1.272 índices, BodySpc 708, Body00 3.366, Body01 2.808, Body02 2.856, BodyVco01 2.088).
- `[HECHO]` El testigo `[qa-draw]` (`native_audit.cpp:1455–1460`) está **después** de la llamada: registra la ocurrencia y el programa, **no** hace `PSGetShader` ni emite un ID de evento de Direct3D. El ordinal es local al frame filtrado.
- `[HECHO]` Estáticamente, en este camino del host/renderer **no aparecen** contextos diferidos, `FinishCommandList` ni `ExecuteCommandList`. El ámbito guarda/restaura el pipeline al salir; eso no convierte la traza lógica en una traza completa de D3D11.
- `[HECHO]` En el host previsto, `ClearState` y `begin(true)` (`host_samples.cpp:308–311`; `:160–175`) preceden al cuerpo e inicializan RT0 y DSV; el resolve de `:319/332` escribe el backbuffer, no el RT0 MSAA; las copias de `:325–328` llevan color y profundidad a recursos aparte para leer las muestras.
- `[HECHO]` A2 califica lo anterior como **reconstrucción de las direcciones de lectura/escritura del código**, no como enumeración runtime completa. No demuestra qué muestras cubrió cada primitiva, quién pasó profundidad ni cuál fue la última escritura aceptada de m3.

### 1.3 Revisión de neutralidad

- `[HECHO]` Viabilidad: **PARTIAL**. La ruta Full histórica **ya ejecuta el Pixel Shader por muestra**; reutilizar su `SV_SampleIndex` no introduce un cambio de frecuencia.
- `[HECHO]` Añadir un destino de auditoría **sí cambia la configuración del pipeline** y no está demostrado que conserve RT0. Un segundo RTV puede cambiar la ruta interna del OM aun con igual código fuente, especialmente porque el banco ya mostró sensibilidad a los *bind flags* del color.
- `[HECHO]` `SV_Coverage` de entrada identifica las muestras cubiertas por **esa primitiva** (ya interceptadas por el SampleMask de rasterización); **no** da el conjunto que aprobó profundidad/stencil. `sid` identifica la muestra de la invocación y **no** prueba que al final haya guardado color. El alfa 255 solo indica ocupación opaca.
- `[HECHO]` En `PS_QA_Sample`, UV0, UV1, posición de objeto, normal, tangente y color de vértice están marcados `sample`, **no** `SV_Position`; `sid:SV_SampleIndex` se usa con `EvaluateAttributeAtSample`; la ruta de color es la llamada original a `PS` y la única salida principal es `SV_Target0`.
- `[HECHO]` El ordinal de programa **no es material**: puede identificar un draw solo si el log nuevo acredita que lo hace de forma unívoca dentro de ese frame/subrecurso; si no, la etiqueta debe venir del ordinal asignado por CPU, registrado junto al comando y protegido de colisiones.
- `[HECHO]` El hook de índices de Adenda 02 rechaza el draw —también en modo original— si hay MRT; no se desactiva esa guardia ni se usa como lanzador de la sonda.
- `[HECHO]` RenderDoc Pixel History D3D11 obtiene el ID mediante replays auxiliares que cambian PS/DSV/estados; su `PrimitiveID` **no** es, por sí solo, una co-escritura histórica.
- `[HECHO]` Criterios de la revisión: **PASS focal** exige color y profundidad iguales en las **cuatro muestras**, estado y enlace co-verificados, misma etiqueta íntegra en **tres réplicas independientes autorizadas**, con asociación y cobertura efectiva demostradas. **PARTIAL** si solo hay recibo de compilación o una réplica, datos de cobertura insuficientes o queda posible una escritura sin etiqueta. **FAIL de la sonda** si cambia algún dato primario, aparece cambio de frecuencia/estado o se rompe el vínculo. Una única réplica piloto **no** da PASS final.
- `[HECHO]` Referencias de m3: `[204,198,120,255]` / `0x3f7ec0ae`; resolve `[113,139,77,255]`. Coincidencia del resolve solo, o de alfa y profundidad, **no** basta.

### 1.4 Hechos de este intento (acceso)

- `[HECHO]` Este intento leyó **únicamente** los cuatro archivos de `inputs/` listados arriba. Cualquier lectura fuera de `inputs/` fue rechazada por permisos: no se consultó el árbol del juego, el código fuente del motor, Adendas 07/08, Koffing, Ruta B, Krabby, producción, originales ni historial de otra sesión.
- `[HECHO]` No se accedió a credenciales, logs privados ni recursos protegidos. No se abrieron sesiones ni se delegó trabajo.
- `[HECHO]` Ninguna escritura se realizó fuera de `candidate/0005D-CATERPIE-010-ATTRIBUTION-CANDIDATE/`; todos los intentos de escritura en otras rutas fueron rechazados y no produjeron archivos.
- `[HECHO]` El intento 001 quedó bloqueado por admisión incierta y no entregó nada verificable; este intento conserva ese estado y añade solo la propuesta documental.

---

## 2. Inferencias (derivadas de los hechos; no son evidencia directa)

- `[INFERENCIA]` La cadena de atribución histórica tiene **dos eslabones rotos**: (i) blob DXBC → objeto creado por `CreatePixelShader`, y (ii) objeto/enlace → evento `DrawIndexed` concreto del Full original. Sin esos dos eslabones, ningún valor RGB puede atribuirse al Full histórico.
- `[INFERENCIA]` Por eso la propuesta debe operar sobre una **futura reproducción**, donde esos eslabones pueden registrarse por diseño, y debe etiquetarse explícitamente como atribución a la reproducción, nunca al Full original.
- `[INFERENCIA]` Que el shader se **ejecute** (invocación) y que haya una **escritura final aceptada** de RGB son hechos distintos: la invocación ocurre antes de las pruebas de profundidad/stencil, los descartes, la mezcla y la máscara de escritura; la escritura final es lo que sobrevive hasta la lectura.
- `[INFERENCIA]` Una etiqueta almacenada en un destino lateral demuestra la escritura final **solo** si es co-escrita con el mismo reemplazo sin mezcla en ambos destinos, sin pruebas o máscaras distintas entre ellos, con centinela inequívoca y **sin escrituras posteriores sin etiqueta** sobre RT0 hasta la lectura.
- `[INFERENCIA]` El D32 final y el resolve coincidentes no identifican al escritor: otro draw puede escribir profundidad al mismo valor, y el resolve mezcla muestras.
- `[INFERENCIA]` La instrumentación propuesta es, en sí misma, una perturbación del pipeline: por eso todo lo que no sea indispensable (formatos, *bind flags*, firmas, estados) debe conservarse idéntico y documentarse cualquier cambio.
- `[INFERENCIA]` La ausencia estática de contextos diferidos en el camino archivado es una observación de ese código, no una garantía para una futura reproducción; el procedimiento debe **detectarlos**, no asumir su inexistencia.

---

## 3. Hipótesis (sin verificar; ninguna afirmada como cierta)

- `[HIPÓTESIS]` H1 — En una futura reproducción con el mismo host, la ruta de color de los seis draws seguiría siendo `PS_QA_Sample` (`ps_5_0`) con un enlace establecido antes de la iteración de materiales. *Evidencia: ruta estática A2; falta la comprobación de enlace por draw.*
- `[HIPÓTESIS]` H2 — El blob que esa reproducción compilaría tendría el mismo hash `3351b1c4…09c3`. *Evidencia: 30 DXBC posteriores + reconstrucción offline; falta la identidad exacta del compilador HLSL cargado.*
- `[HIPÓTESIS]` H3 — Tras el clear inicial, los únicos escritores de color de RT0 en el frame focal serían los seis draws. *Evidencia: reconstrucción estática A2 §4; no es enumeración runtime.*
- `[HIPÓTESIS]` H4 — Añadir un RTV lateral con la misma fuente conserva RT0 bit a bit. *Evidencia: ninguna; la revisión lo declara no demostrado.*
- `[HIPÓTESIS]` H5 — El tag `(ordinalDraw, PrimitiveIDLocal, sid, máscara de entrada)` identifica de forma unívoca la escritura de m3 en la variante. *Evidencia: diseño de la revisión §2; requiere preflight, centinela y ausencia de escrituras sin etiqueta.*

---

## 4. Propuestas (diseño estático; nada ejecutado)

- `[PROPUESTA]` P1 — Instrumentar la cadena completa en la **futura reproducción**: hash del blob DXBC fijado antes de `CreatePixelShader` → identidad del objeto devuelto → `PSSetShader` con contexto y slot → snapshot de estado (Depth/Stencil, targets, raster, blend) → evento `DrawIndexed` con su draw lógico asociado → co-escritura etiquetada → lectura/resolve. Detalle en `ARQUITECTURA_INSTRUMENTACION.md`.
- `[PROPUESTA]` P2 — Etiqueta lateral mínima en `SV_Target1`: `(ordinalDraw, PrimitiveIDLocal, sid existente, máscara de entrada)` más centinela inequívoca para muestras no escritas; conservar `SV_SampleIndex` y la ruta de color `RT0` intacta. **Sin** pase ID independiente como prueba.
- `[PROPUESTA]` P3 — Controles de validación estática y observación de la escritura final (no solo de la invocación) en `VALIDACION_ESTATICA.md`.
- `[PROPUESTA]` P4 — Plan A/B con controles RGBA8 y D32 por las cuatro muestras y el resolve, cobertura efectiva, estado 4×/0, identidad y condiciones de parada en `PLAN_PILOTO_FUTURO.md`. **Piloto MRT NO AUTORIZADO**: el plan se conserva como documento, no se ejecuta.
- `[PROPUESTA]` P5 — Separación de papeles: el verificador independiente calcula y sella `SHA256SUMS.txt` localmente. Este informe no contiene hashes de entrega y no declara que ninguna verificación haya pasado.

---

## 5. Pruebas no ejecutadas (lista explícita)

- `[PRUEBA NO EJECUTADA]` No se ejecutó GPU, juego, ejecutables ni DLLs históricas.
- `[PRUEBA NO EJECUTADA]` No hubo replay, captura, build, compilación ni generación de un DXBC nuevo.
- `[PRUEBA NO EJECUTADA]` No hubo Blender, render ni prueba gráfica alguna.
- `[PRUEBA NO EJECUTADA]` No se ejecutó el piloto MRT (está **NO AUTORIZADO**).
- `[PRUEBA NO EJECUTADA]` No se repitieron A1 ni A2; no se reabrió la búsqueda de la captura histórica.
- `[PRUEBA NO EJECUTADA]` No se ejecutó shell ni ninguna herramienta que produzca los efectos anteriores; este intento se limitó a lectura de texto en `inputs/` y escritura de texto en el directorio candidato.
- `[PRUEBA NO EJECUTADA]` No se hizo desensamblado, ni inspección de blobs, ni comprobación de hashes de binarios en este intento.
- `[PRUEBA NO EJECUTADA]` No se tocaron procesos existentes, producción, originales, Adendas 07/08 ni ninguna otra especie.

---

## 6. Distinción exigida: ejecución de un shader vs. escritura final de RGB

| Pregunta | Qué la respondería | Estado hoy |
|---|---|---|
| ¿Se creó *ese* DXBC? | SHA-256 del blob medido en `CreatePixelShader` sobre los bytes exactos | `[PRUEBA NO EJECUTADA]` en reproducción; históricamente roto (A1) |
| ¿Se ligó a *ese* contexto y slot? | Registro de `PSSetShader` (contexto, slot, objeto) | `[PRUEBA NO EJECUTADA]` en reproducción; históricamente no probado (A2) |
| ¿Se ejecutó en *ese* draw? | Evento API `DrawIndexed` correlacionado con el draw lógico y el snapshot de estado | `[PRUEBA NO EJECUTADA]` en reproducción; históricamente no probado (A2) |
| ¿La muestra 3 quedó cubierta por esa primitiva? | Asociación `PrimitiveIDLocal` + IB/topología/rango/baseVertex/instancia | `[HIPÓTESIS]` H5; `SV_Coverage` **no** acredita el pase de profundidad |
| ¿Se escribió y **sobrevivió** el color en esa muestra? | Etiqueta co-escrita tras las pruebas, sin escrituras posteriores sin etiqueta, leída antes del resolve | `[PROPUESTA]` P2/P3; `[PRUEBA NO EJECUTADA]` |
| ¿Es el RGB del Full histórico? | — | **No atribuible**: A1/A2 cerradas; este documento no lo afirma |

---

## 7. Entregables de este candidato

| Archivo | Estado |
|---|---|
| `INFORME_NOCTURNO.md` | entregado |
| `ARQUITECTURA_INSTRUMENTACION.md` | entregado |
| `VALIDACION_ESTATICA.md` | entregado |
| `BLOQUEOS_Y_SIGUIENTE_PASO.md` | entregado |
| `PLAN_PILOTO_FUTURO.md` | entregado (documento; piloto **NO AUTORIZADO**) |
| `CANDIDATE_PATCH.diff` | **no entregado**: no hay candidato real verificable (ver `BLOQUEOS_Y_SIGUIENTE_PASO.md`, bloqueo B6) |
| `SHA256SUMS.txt` | **no calculado por este intento**: lo calcula y sella el supervisor/verificador localmente |

**Nada de lo anterior implica aprobación de un modelo, autorización de piloto ni atribución del RGB histórico.** El candidato queda para verificación independiente.
