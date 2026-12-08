# 0005D-CATERPIE-010-ATTRIBUTION-CANDIDATE · VALIDACION_ESTATICA

**Fecha:** 2026-12-08 · **Naturaleza:** validación **estática** de una propuesta para una futura reproducción de Caterpie 010, vista `3_0`, píxel `(430,396)`, muestra `3`.
**Piloto MRT NO AUTORIZADO.** No se ejecutó nada; este documento no valida resultados, solo **condiciones, dependencias y límites**.
**Fuentes:** solo `inputs/2026-12-08_0005D_A1_…`, `inputs/2026-12-08_0005D_A2_…`, `inputs/2026-12-08_0005D_REVISION_NEUTRALIDAD_010.md` y `inputs/CUADERNO_CATERPIE_010.md`.

---

## 1. Dependencias

### 1.1 Dependencias documentales (ya satisfechas para este intento)

| # | Dependencia | Estado |
|---|---|---|
| D1 | Copias saneadas de A1, A2 y Revisión de neutralidad en `inputs/` | leídas; única base de hechos |
| D2 | Cuaderno de trabajo `inputs/CUADERNO_CATERPIE_010.md` | leído; define alcance y entregables |
| D3 | No repetir A1/A2 ni consultar el árbol del juego, otra sesión, credenciales o logs privados | cumplido: lecturas fuera de `inputs/` rechazadas por permisos |
| D4 | Alcance único: Caterpie 180°, vista `3_0`, `(430,396)`, m3 | respetado en todo el documento |

### 1.2 Dependencias de una futura medición (ninguna satisfecha; ninguna autorizada)

| # | Dependencia | Estado |
|---|---|---|
| D5 | Autorización **expresa** del usuario para cualquier reproducción instrumentada | **no concedida**; piloto **NO AUTORIZADO** |
| D6 | Preflight autorizado que compruebe patrón real, calidad, dimensiones y número de muestras de todos los destinos | no ejecutado |
| D7 | Blob fijado por hash antes de `CreatePixelShader` y comprobación de qué PS se liga por draw en control y sonda | no ejecutado |
| D8 | Inspección estática/desensamblado de firmas y ruta de RT0 preservando interpolación de centro/muestra, `eval_sample_index`, descartes, mismos SRV/samplers y evaluaciones de textura | no ejecutado |
| D9 | Cotejo de matriz, IB, orden, topología, sample count/quality, offsets reales, alpha-to-coverage, profundidad, estado de RT0 y secuencia de lecturas | no ejecutado |
| D10 | Ambos lectores ya contrastados, capaces de leer la misma captura/descriptores **sin cambiar RT0** | no ejecutado |
| D11 | Línea base de máscara por **primitiva** y observación neutra de extremo a extremo | **no existe hoy** (Revisión §4); una comparación de ocupación no la sustituye si es determinante |
| D12 | Tres réplicas independientes autorizadas para PASS focal | no existen; una sola réplica piloto no da PASS final |
| D13 | Verificación independiente que calcule y selle `SHA256SUMS.txt` localmente | **pendiente; reservada al supervisor/verificador** |

### 1.3 Dependencias heredadas de A1/A2 (bloqueantes para lo histórico)

- `[HECHO]` A1 `NOT_FOUND_IN_SEARCHED_SCOPE`: no hay captura ni traza que enlace hash de DXBC → objeto creado → `PSSetShader`/contexto → `DrawIndexed` del Full original.
- `[HECHO]` A2 `RUNTIME_BINDING_NOT_PROVEN`: ningún registro correlaciona el objeto de `CreatePixelShader`, su enlace y el contexto con los seis draws.
- **Consecuencia:** toda validación de este candidato se limita a una **reproducción futura** y debe etiquetarse así.

---

## 2. Límites de neutralidad (lo que la propuesta **no** puede afirmar)

1. **La instrumentación es una perturbación.** Añadir un destino de auditoría **cambia la configuración del pipeline** y no está demostrado que conserve RT0 (Revisión, encabezado). Un segundo RTV puede alterar la ruta interna del OM **aun con igual código fuente**, y el banco ya mostró sensibilidad a los *bind flags* del color.
2. **Cambiar firma/bytecode puede cambiar el programa efectivo.** Reordenación de instrucciones, *live ranges*, optimizaciones, evaluaciones UV, derivadas implícitas y descartes pueden variar; la neutralidad **no** se demuestra por igualdad de código fuente.
3. **Un canal lateral flotante no es gratis.** RGBA32F evita pedir un formato entero MSAA distinto, pero cualquier formato nuevo debe cotejarse en el preflight con el mismo patrón real, calidad, dimensiones y número de muestras.
4. **Conservar `SV_SampleIndex` es obligatorio, no suficiente.** Reutilizar el índice existente no introduce cambio de frecuencia; añadirlo donde no está, o añadir `sample` a `SV_Position`, sí lo haría (Revisión §1).
5. **`SV_Coverage` no acredita el pase de profundidad.** Describe cobertura de la primitiva ya filtrada por el SampleMask; no el conjunto que aprobó profundidad/stencil.
6. **`sid` no prueba guardado final.** Un descarte o una prueba posterior puede suprimir la escritura; el alfa 255 solo indica ocupación opaca.
7. **La igualdad de valores no prueba identidad.** Incluso color y profundidad iguales pueden ocultar un escritor alternativo con la misma tupla: no se afirma equivalencia de identidad si queda una ambigüedad concreta que los controles no distinguen (Revisión §4).
8. **El resolve no es evidencia primaria.** Coincidencia del resolve solo, o de alfa y profundidad, no basta; el D32 final puede coincidir por otro escritor.
9. **El PS de una reproducción no prueba el estado histórico.** Ni los hashes citados en este documento certifican el DXBC, el objeto o el enlace del Full original.
10. **El ordinal de programa no es material** salvo unicidad acreditada en ese frame/subrecurso; si no, procede el ordinal de CPU con protección de colisiones.
11. **La guardia MRT de Adenda 02 se mantiene.** No se desactiva ni se usa como lanzador de la sonda; un guardia desactivada invalidaría la comparación.
12. **Alcance de este documento:** es texto y propuesta aislada. No hay ejecución, compilación, captura ni medición; todo resultado empírico queda como **prueba pendiente**.

---

## 3. Cómo observar una etiqueta en la **escritura final**, no solo en la invocación

### 3.1 Por qué no basta la invocación

La invocación del PS ocurre **antes** de las pruebas de profundidad/stencil, de los descartes, de la mezcla y de la máscara de escritura. Registrar que el shader corrió (o que `sid = 3`) solo demuestra que la invocación existió. La pregunta de atribución es: **¿qué quedó escrito y quién fue el último en escribirlo?**

### 3.2 Condiciones suficientes propuestas (todas juntas)

| # | Condición | Por qué |
|---|---|---|
| C1 | Reemplazo **sin mezcla** en ambos destinos, con `RenderTargetWriteMask` idéntico y pruebas idénticas entre ellos | para que la etiqueta solo pueda sobrevivir si sobrevivió el color |
| C2 | Misma profundidad (`LESS_EQUAL`, escritura D32), stencil apagado, alpha-to-coverage apagado, SampleMask sin cambios | para que ninguna condición distinta discrimine entre destinos |
| C3 | Centinela **inequívoca** en cada muestra no escrita | una etiqueta no única invalida la atribución |
| C4 | Registro de **todos** los escritores de RT0 desde la inicialización del RT hasta su lectura (draws, clears, copias, resolve, otras escrituras) | para descartar escrituras posteriores **sin etiqueta** |
| C5 | Asociación demostrada para **m3**: `PrimitiveIDLocal` vinculado a topología, IB real, formato/offset, rango, baseVertex e instancia (ID **dentro** del draw, no global) | para saber qué primitiva escribió esa muestra |
| C6 | Lectura de la etiqueta **por índice del mismo draw sequence y antes del resolve**, con el mismo patrón de muestra que el color | para que etiqueta y color correspondan a la misma muestra |
| C7 | Tres réplicas independientes autorizadas con la **misma etiqueta íntegra** | una sola réplica no es PASS focal |
| C8 | Ningún recurso reescrito, ninguna composición, ningún *write mask* distinto, ningún recurso compartido | cualquiera de ellos invalida la atribución (Revisión §3) |

### 3.3 Qué demuestra y qué no demuestra la etiqueta

- **Demuestra (condicional a C1–C8):** que, **en la variante**, la escritura de RT0 que sobrevivió para esa muestra fue la del draw que porta la etiqueta. El bit m3 de la máscara de entrada debe estar presente, pero ese bit **por sí solo** no prueba lo anterior.
- **No demuestra:** el pase de profundidad (`SV_Coverage` no lo acredita), la historia completa de pruebas de cada candidato, ni el escritor del Full histórico.
- **No sustituye:** la coincidencia del D32 final, la coincidencia del resolve, ni un pase ID independiente (los replays auxiliares de RenderDoc cambian PS/DSV/estados; su `PrimitiveID` no es co-escritura histórica).

### 3.4 Observables estáticos previos (sin ejecución)

Antes de cualquier medición futura, revisar **en texto** y fijar por hash:

1. Firmas y ruta de RT0 del candidato: `SV_SampleIndex` conservado, interpolación de centro/muestra intacta, `eval_sample_index`, descartes, único `o0`/`SV_Target0` de color, mismos SRV/samplers y evaluaciones de textura (Revisión §1 y §4).
2. Que el candidato **no** declara `PrimitiveID` como entrada si no lo hacía el original, ni introduce ramas nuevas por cobertura.
3. La matriz de control: seis draws, secuencia de programas 5,4,1,2,3,6, índices 1.272/708/3.366/2.808/2.856/2.088, un único `DrawIndexed` por draw sin dividir, sin máscaras (A2 §3.3, Revisión §1).
4. Los *bind flags* y descriptores de RT0 idénticos en control y sonda, o documentado bit a bit cualquier cambio.

---

## 4. Criterios de decisión (tomados de la Revisión; no los modifica este documento)

- **PASS focal** (no aprobación de modelo): color y profundidad iguales en las **cuatro muestras**, estado y enlace co-verificados, misma etiqueta íntegra en tres réplicas independientes autorizadas, con asociación y cobertura efectiva demostradas.
- **PARTIAL:** solo recibo de compilación o una réplica; datos de cobertura insuficientes; o queda posible una escritura sin etiqueta.
- **FAIL de la sonda:** cambia algún dato primario, aparece cambio de frecuencia/estado o se rompe el vínculo. En ese caso **no** se usa el ID y **no** se cambia el contrato para forzarlo.
- **A** debe reproducir el histórico y **B** no puede cambiar ningún valor primario (ver `PLAN_PILOTO_FUTURO.md`).

---

## 5. Resumen de validación estática de esta entrega

| Elemento | Verificación estática | Resultado |
|---|---|---|
| Alcance (Caterpie 180°, `3_0`, `(430,396)`, m3) | consta en los cuatro documentos | conforme |
| Separación evidencia/inferencia/prueba pendiente | `INFORME_NOCTURNO.md` §1–§5 con etiquetas | conforme |
| Cadena de atribución y distinción ejecución vs escritura final | `ARQUITECTURA_INSTRUMENTACION.md` §2–§4 | conforme |
| Límites de neutralidad y etiqueta en escritura final | este documento §2–§3 | conforme |
| Bloqueos y un único siguiente paso | `BLOQUEOS_Y_SIGUIENTE_PASO.md` | conforme |
| Piloto NO AUTORIZADO declarado literalmente | `PLAN_PILOTO_FUTURO.md` | conforme |
| Parche real | no existe candidato verificable | `CANDIDATE_PATCH.diff` **no entregado** (documentado) |
| Hashes de entrega | no calculados por este intento | `SHA256SUMS.txt` **pendiente del supervisor/verificador** |

**Nada de lo anterior constituye una medición, una aprobación de modelo ni una atribución del RGB histórico.**
