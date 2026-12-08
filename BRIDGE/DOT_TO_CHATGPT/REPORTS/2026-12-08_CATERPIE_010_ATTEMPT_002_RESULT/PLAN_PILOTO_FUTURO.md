# 0005D-CATERPIE-010-ATTRIBUTION-CANDIDATE · PLAN_PILOTO_FUTURO

**Fecha:** 2026-12-08 · **Naturaleza:** plan **estático** de un piloto futuro, sobre una **futura reproducción** de Caterpie 010, vista `3_0`, píxel `(430,396)`, muestra `3`.

# Piloto MRT NO AUTORIZADO

> Este documento **no** autoriza, no inicia y no ejecuta nada. Es un diseño para un escenario que hoy está prohibido: no hay GPU, juego, replay, captura, build, compilación, nuevo DXBC, Blender, render ni ejecución de ningún tipo. Si el usuario no autoriza expresamente un piloto posterior, este plan permanece inerte.
> **0005D abierta · ningún modelo aprobado · ningún RGB histórico atribuido.**

**Fuentes:** solo `inputs/2026-12-08_0005D_A1_…`, `inputs/2026-12-08_0005D_A2_…`, `inputs/2026-12-08_0005D_REVISION_NEUTRALIDAD_010.md` y `inputs/CUADERNO_CATERPIE_010.md`.

---

## 1. Diseño A/B

| | **Control A** | **Sonda B** |
|---|---|---|
| Shader | PS original (`PS_QA_Sample`, `ps_5_0`), **sin MRT** | misma variante aislada del mismo punto de entrada, conservando `SV_SampleIndex` y la ruta de color RT0 |
| Destinos | RT0 (RTV-only) + DSV original del banco de pruebas | RT0 (RTV-only) idéntico + DSV original **+ un solo RTV lateral MSAA** con la etiqueta |
| Fuente | misma compilación que B si es imprescindible; solo si hace falta un control A adicional | misma fuente, con la única adición de `SV_Target1` |
| Obligación | **debe reproducir el histórico** en los valores primarios | **no puede cambiar ningún valor primario** respecto de A |
| ¿Cuándo se usa | solo si es imprescindible; los Full conservados son la base | nunca, sin autorización expresa |

- B se ejecuta sobre el mismo RT0 RTV-only y el DSV original del banco de pruebas, **no** sobre producción (Revisión §4).
- Se usa la copia de la ruta Full de rangos (sin máscaras, con un único `DrawIndexed` por draw) y se verifica IB/vinculación allí; los recibos de Adenda 02 quedan como control documental.
- **La guardia MRT del hook de índices de Adenda 02 se mantiene activa**; no se desactiva ni se usa como lanzador de la sonda.
- Los dos lectores ya contrastados se usan solo si leen la misma captura/descriptores **sin cambiar RT0**.

---

## 2. Controles exactos: RT0 RGBA8 y D32 por las cuatro muestras y el resolve

Comparación **por índice, antes del resolve**, entre A y B, bit a bit:

| Recurso | Qué se compara | Detalle |
|---|---|---|
| **RT0 · RGBA8** | muestras **m0, m1, m2, m3** del píxel `(430,396)` | 4 bytes por muestra, sin tolerancia, sin redondeo, sin mezcla aplicada por el lector |
| **DSV · D32** | muestras **m0, m1, m2, m3** del mismo píxel | `uint32` exacto, sin reinterpretación flotante |
| **Resolve** | píxel `(430,396)` resuelto | RGBA8 y profundidad resuelta, comparados aparte |

**Referencias históricas (solo como espejo que A debe reproducir):** m3 RGBA **[204,198,120,255]**, profundidad **0x3f7ec0ae**; resolve **[113,139,77,255]**. Huella focal del píxel: `4189a3b5d963bf7b06f2a3e5a759cd08647935dc055ea152decd00e7a6e3116a`.

**Reglas de cómputo del control:**

1. La igualdad se exige en **las cuatro muestras** y en el resolve; una coincidencia parcial (solo m3, solo alfa, solo profundidad, solo resolve) **no** cuenta como reproducción.
2. `B ≠ A` en **cualquier** byte de RGBA8 o D32 de las cuatro muestras, o en el resolve ⇒ **FAIL de la sonda**: se detiene, no se usa la etiqueta y no se modifica el contrato para forzar la igualdad.
3. La coincidencia del resolve **por sí sola** nunca basta: el resolve mezcla muestras y puede coincidir sin que la escritura sea la misma.
4. La coincidencia del D32 final **nunca** se usa como prueba de identidad ni de historia completa: otro draw puede escribir profundidad al mismo valor sin escribir color.
5. Todo valor primario se registra con su origen (recurso, vista, índice de muestra) y con el estado snapshot del draw que lo produjo.

---

## 3. Cobertura efectiva

- Se demuestra la **asociación para m3**, no la máscara completa de pruebas de cada candidato: `PrimitiveIDLocal` vinculado a topología, IB real (formato `R32_UINT`, offset, rango), `BaseVertexLocation` y `InstanceCount` — ID **dentro** del draw, no índice global.
- El bit **m3** de la máscara de entrada debe estar presente en la etiqueta; ese bit **por sí solo** no acredita nada más.
- **`SV_Coverage` no acredita el pase de profundidad**: identifica la cobertura de la primitiva ya filtrada por el SampleMask de rasterización, no el conjunto que aprobó profundidad/stencil. **No se usa como prueba.**
- **`sid`** identifica la muestra de la invocación; **no** prueba guardado final (un descarte o prueba posterior puede suprimirlo). El alfa 255 solo indica ocupación opaca.
- Se registra ocupación/cobertura efectiva **que se pueda demostrar**; hoy **no existe** una línea base de máscara por primitiva, y una comparación de ocupación **no** la sustituye si es determinante (Revisión §4).
- Si no se acredita que **no** hubo una escritura posterior de RT0 sin etiqueta, **no se atribuye el color**.

---

## 4. Estado 4×/0 y estados colaterales

- **Muestreo 4×/0:** `SampleDesc.Count = 4`, `SampleDesc.Quality = 0` en RT0, DSV y recurso lateral; mismo patrón real, calidad, dimensiones y número de muestras en todos los destinos comparados; comprobado en preflight autorizado antes de medir.
- **SampleMask:** registrado y **sin cambios**; para aislar píxel/muestra **no** se altera scissor ni SampleMask.
- **Depth/Stencil:** `LESS_EQUAL`, escritura D32, stencil apagado.
- **Raster:** idéntico entre A y B (fill, cull, scissor, depth bias, multisample, sample mask, viewport).
- **Blend:** sin mezcla en los destinos de reemplazo; `RenderTargetWriteMask` idéntico entre RT0 y el lateral; alpha-to-coverage apagado; si hace falta un descriptor de blend para el RT1, se preserva el comportamiento efectivo de RT0 **bit a bit** y se documenta el cambio, **sin asumir equivalencia** del estado nuevo.
- **Targets:** RT0 conserva formato/vista, descriptor y *bind flags* originales; **no** se pasa de RTV-only a RTV+SRV.
- Cualquier desviación de estos estados respecto de A es cambio de frecuencia/estado ⇒ **FAIL**.

---

## 5. Identidad (cadena a verificar en conjunto)

1. **Blob:** SHA-256 fijado **antes** de `CreatePixelShader`, sobre los bytes exactos recibidos.
2. **Objeto:** `ID3D11PixelShader*` devuelto + ID monotónico asignado en la creación.
3. **Enlace:** `PSSetShader` con contexto (inmediato/deferido clasificado, sin asumir su existencia), slot y objeto; verificación de qué PS se liga **por draw** en A y en B.
4. **Evento:** `DrawIndexed` con `IndexCount`, `StartIndexLocation`, `BaseVertexLocation`, ordinal monotónico en el contexto, **enlazado** al draw lógico (material, programa, conteo, ordinal de CPU con protección de colisiones). El ordinal de programa solo sirve con unicidad acreditada en ese frame/subrecurso.
5. **Snapshot:** DSV, RTV, raster, blend e IA registrados **en el momento del draw**.
6. **Etiqueta:** `(ordinalDraw, PrimitiveIDLocal, sid existente, máscara de entrada)` + centinela inequívoca, íntegra en tres réplicas independientes autorizadas.
7. **Secuencia de escritores:** todos los draws, clears, copias y otras escrituras que afecten el píxel, desde la inicialización del RT hasta su lectura.
8. **Estado de contextos:** si aparecen contextos diferidos, se enlazan `FinishCommandList`/`ExecuteCommandList`; si no aparecen, se registra la observación medida, nunca una premisa.

**La identidad se declara completa solo con los ocho puntos.** Tener el shader ligado no acredita la escritura; tener la etiqueta no acredita el estado histórico.

---

## 6. Condiciones de parada y criterios

| Señal | Acción |
|---|---|
| Cambio en cualquier valor primario (RGBA8/D32 de las cuatro muestras o resolve) | **FAIL de la sonda**; se detiene; no se usa el ID |
| Cambio de frecuencia/estado, rotura del vínculo blob→objeto→enlace→evento | **FAIL de la sonda**; se detiene |
| Escritura posterior de RT0 sin etiqueta, centinela no única, write masks distintos, composición o recurso reescrito | **atribución inválida**; se detiene |
| Preflight no puede verificar shader o patrón de muestra | se detiene **antes** de GPU |
| Cobertura/associación de m3 no demostrable | **PARTIAL**; no se atribuye |
| Solo recibo de compilación o una sola réplica | **PARTIAL**; sin PASS final |
| Igualdad de valores con ambigüedad concreta no distinguible por los controles | **no** se afirma equivalencia de identidad |

**PASS focal** (no aprobación de modelo): color y profundidad iguales en las cuatro muestras, estado y enlace co-verificados, misma etiqueta íntegra en **tres réplicas independientes autorizadas**, con asociación y cobertura efectiva demostradas. **Una única réplica piloto no da PASS final.**

**Guardas de ejecución futura (solo si se autoriza):** RAM libre ≥ 2.406.400 KiB, VRAM libre ≥ 1.400 MiB, GPU < 35 %, sin cargas pesadas paralelas; **no se detiene ningún proceso activo**. Alcance limitado a Caterpie `(430,396)` m3; sin réplicas confirmatorias automáticas, sin otras especies, sin tocar producción ni originales.

---

## 7. Estado

**Piloto MRT NO AUTORIZADO.** Este plan es un documento estático: no se ejecutó nada, no se midió nada, no se aprobó ningún modelo y el RGB del Full histórico sigue **sin atribuir**. El siguiente paso vigente está en `BLOQUEOS_Y_SIGUIENTE_PASO.md`.
