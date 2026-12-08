# 0005D-CATERPIE-010-ATTRIBUTION-CANDIDATE · ARQUITECTURA_INSTRUMENTACION

**Fecha:** 2026-12-08 · **Naturaleza:** diseño **estático** para una **futura reproducción** de Caterpie 010, vista `3_0`, píxel `(430,396)`, muestra `3`.
**Piloto MRT NO AUTORIZADO.** Ninguna línea de este documento se ejecutó. No se creó, compiló ni ligó ningún shader.
**Fuentes:** solo `inputs/2026-12-08_0005D_A1_…`, `inputs/2026-12-08_0005D_A2_…`, `inputs/2026-12-08_0005D_REVISION_NEUTRALIDAD_010.md` y `inputs/CUADERNO_CATERPIE_010.md`.

---

## 1. Propósito de la instrumentación

La instrumentación existe para responder, en una reproducción futura y **solo** en ella, dos preguntas distintas y separables:

1. **Ejecución del shader** — ¿el blob DXBC `X` fue creado, ligado y ejecutado en el evento `DrawIndexed` `D` de ese frame?
2. **Escritura final de RGB** — ¿la muestra 3 del píxel `(430,396)` recibió un color que **sobrevivió** a las pruebas de profundidad/stencil, la mezcla y la máscara de escritura, y era la **última** escritura aceptada hasta la lectura?

La arquitectura registra cada eslabón por separado para que la rotura de uno no se oculte detrás de otro. **El PS de una reproducción no prueba el estado histórico** (A1/A2 están cerradas como investigaciones documentales).

---

## 2. Cadena de identidad a registrar (nodo a nodo)

Cada nodo declara: **qué se registra**, **referencia estática conocida** y **qué no está probado hoy**.

### N0 — Fuente HLSL y compilación (entrada al blob)

- **Se registra:** hash SHA-256 del literal HLSL de entrada, *entry point* (`PS_QA_Sample`), objetivo (`ps_5_0`), *flags*, macros y *include handler* efectivos, e identidad (nombre/ruta/hash) del módulo compilador cargado.
- **Referencia estática:** A2 §1 — literal `.rdata` de 19.631 bytes, RVA `0x156cf0`, SHA-256 `9954c2b28b8d1d532106f7c5b828f85f0003869f4c24e082d493414f363701d8`; rama sin composición en `native_audit.cpp:400` con flags `0/0`, sin macros D3D ni *include handler*; el host y la DLL importan `D3DCOMPILER_47.dll:D3DCompile`.
- **No probado hoy:** identidad del compilador HLSL cargado en el proceso histórico y hash del DXBC que allí se entregó (A1/A2).

### N1 — Blob DXBC (los bytes exactos)

- **Se registra:** SHA-256 y longitud de los bytes que se pasan a `CreatePixelShader` (`pShaderBytecode`), medidos **sobre el búfer recibido**, no sobre un archivo ni una reconstrucción. Fijar este hash **antes** de la creación.
- **Referencia estática:** A2 §1 — DXBC posterior `3351b1c4c3906989d89ac92ef2836ed649fdab9f95a5713979f65a53262809c3` (26.212 bytes, chunks `RDEF/ISGN/OSGN/SHEX/STAT`, cadena de compilador HLSL 10.1) tomado **antes de `CreatePixelShader`** en OM010.
- **No probado hoy:** que ese hash sea el del Full histórico; A1 y A2 lo clasifican como referencia posterior, no como hash acreditado.

### N2 — `CreatePixelShader`: identidad del objeto

- **Se registra:** (a) hash/longitud del blob de N1; (b) el puntero `ID3D11PixelShader*` devuelto; (c) un **ID de objeto monotónico** asignado por la instrumentación en el momento de la creación, con orden de creación en el dispositivo; (d) resultado `HRESULT`; (e) sitio de llamada (ordinal de creación).
- **Regla de identidad:** un draw se atribuye a un blob **solo** si el objeto ligado en N3 tiene el ID asignado a esa creación y el hash de N1 coincide con el blob de esa creación. Nunca por proximidad temporal ni por nombre de archivo.
- **Referencia estática:** A2 §3.1 — `native_audit.cpp:673–675` guarda la salida de `CreatePixelShader` en `ps`; segunda creación en `:1131–1134` (`centroidPs`) protegida por una opción de compilación ausente de este build.
- **No probado hoy:** ningún registro histórico correlaciona este objeto con los seis draws (A2 B: `RUNTIME_BINDING_NOT_PROVEN`).

### N3 — `PSSetShader`: enlace y contexto

- **Se registra:** identidad del `ID3D11DeviceContext*` (con su clasificación **inmediato/deferido**, ver §5), slot (`0`), el `ID3D11PixelShader*` ligado, clases de instancias si las hay, ordinal de comando del enlace y el estado previo si se reemplaza.
- **Referencia estática:** A2 §3.2 — `host_samples.cpp:1126` (en `Pass::Draw`) establece `ps.Get()` **una vez antes** de la iteración; el contexto inmediato se obtiene en `host_samples.cpp:122–132,282–288` al crear dispositivo/swap chain. Los seis draws heredan ese enlace en la ruta de color prevista.
- **No probado hoy:** el enlace efectivo por draw en el Full original; A2 registra el enlace estático previsto, no el runtime histórico.

### N4 — Snapshot de estado previo a cada draw

Registrado **por evento**, con identidad de objeto y de estado, no con resúmenes:

- **Depth/Stencil (DSV):** identidad y formato del DSV (D32 en el banco), `DepthEnable`, `DepthWriteMask`, `DepthFunc` (expected `LESS_EQUAL`), `StencilEnable` (esperado apagado), `StencilReadMask/WriteMask` y ops si estuvieran activas, y toda aparición de `OMSetDepthStencilState`.
- **Targets (RTV):** número de vistas, identidad del recurso RT0 y de su vista, formato (RGBA8 MSAA), `SampleDesc` (ver §6), *bind flags*, y **toda** aparición de `OMSetRenderTargets` desde la inicialización del RT hasta su lectura (incluidos `ClearRenderTargetView`, copias y resolve).
- **Raster:** identidad del estado, `FillMode`, cull, *scissor enable* y rect, *depth bias*, `MultisampleEnable`, `AntialiasedLineEnable`, `SampleMask` efectivo, y `RSSetViewports`.
- **Blend:** identidad del estado, blend por render target, operaciones src/dst, `RenderTargetWriteMask` de RT0, `BlendEnable`, `AlphaToCoverageEnable` (esperado apagado) y `OMSetBlendState` completo.
- **IA:** topología, `IndexBuffer` (formato `R32_UINT`, offset, rango), `BaseVertexLocation`, `StartIndexLocation`, `InstanceCount` y las *input layouts* efectivas.
- **Referencia estática:** A2 §3.3 (`:1396–1434` actualiza constantes incluido `auxPad1`, IA, blend, profundidad, raster, SRV y samplers) y Revisión §2 (mantener formato/vista, descriptor, blend/write mask de RT0, raster, sample mask, alpha-to-coverage apagado, stencil apagado y `LESS_EQUAL`/escritura D32).

### N5 — `DrawIndexed`: evento API y draw lógico

Dos registros distintos y **enlazables**:

- **(a) Evento API:** ordinal monotónico del evento en el contexto, tipo (`DrawIndexed`), `IndexCount`, `StartIndexLocation`, `BaseVertexLocation`, identidad de contexto y estado snapshot de N4. Este es el identificador que la instrumentación nueva sí puede emitir (el testigo `[qa-draw]` **no** lo hace: está después de la llamada, no hace `PSGetShader` ni emite ID de evento de Direct3D — A2 §3.3).
- **(b) Draw lógico:** la fila lógica del frame (`[qa-draw]`: material, programa, conteo de índices; ordinal **local al frame filtrado**), más la asociación explícita a (a). Referencia: A2 tabla de seis draws (ordinales 1–6; programas 5,4,1,2,3,6; `native_audit.cpp:1435–1453`, `DrawIndexed(p.count,0,0)` en `:1436`).
- **Regla:** el ordinal de programa **no** es material por sí solo (Revisión §2). Solo identifica un draw si el log nuevo acredita unicidad dentro de ese frame/subrecurso; si no, la etiqueta usa el **ordinal de draw asignado por CPU**, registrado junto al comando y protegido de colisiones.
- **No probado hoy:** la correlación evento API ↔ draw lógico en el Full original (A2: los 18 registros enlazan recibos con filas de log y con las líneas estáticas 1126/1436, pero dejan objeto, contexto y evento API nulos).

### N6 — Escritura aceptada (co-escritura etiquetada)

- **Se registra:** en el mismo draw y el mismo formato de reemplazo **sin mezcla** en ambos destinos, la etiqueta `(ordinalDraw, PrimitiveIDLocal, sid existente, máscara de entrada)` escrita en `SV_Target1` con centinela inequívoca para muestras no escritas, junto al `SV_Target0` original.
- **Qué acredita:** la escritura de RT0 que **sobrevivió** en la variante, siempre que no haya pruebas o máscaras distintas entre destinos, ni escrituras posteriores sin etiqueta sobre RT0 hasta la lectura (Revisión §3).
- **Qué no acredita:** `SV_Coverage` **no** acredita el pase de profundidad; `sid` **no** prueba guardado final; el alfa 255 solo indica ocupación opaca; el D32 final **no** prueba identidad ni historia completa. **No se usa un pase ID independiente como prueba** (Revisión §5: los replays auxiliares de RenderDoc cambian PS/DSV/estados).

### N7 — Lectura y resolve

- **Se registra:** todo evento posterior a la inicialización del RT y previo a la lectura que pueda tocar el píxel: draws, `ClearRenderTargetView`, copias (`:325–328` en el host archivado) y resolve (`:319/332`, que escribe el **backbuffer**, no el RT0 MSAA).
- **Orden de lectura:** etiqueta y color se leen **por índice, antes del resolve**; después se compara el resolve (Revisión §4).

---

## 3. Cadena resumida

```
N0 fuente/flags/compilador ──▶ N1 blob DXBC (SHA-256 fijado)
        │                            │
        │                            ▼
        │              N2 CreatePixelShader ──▶ objeto + ID monotónico
        │                            │
        │                            ▼
        │              N3 PSSetShader(contexto, slot, objeto)
        │                            │
        ├────────────▶ N4 snapshot: DSV · RTV · raster · blend · IA
        │                            │
        │                            ▼
        │              N5a evento API DrawIndexed ◀──enlace──▶ N5b draw lógico
        │                            │
        │                            ▼
        │              N6 co-escritura etiquetada (post-pruebas)
        │                            │
        ▼                            ▼
        └────────────▶ N7 lectura por índice → resolve
```

La atribución se declara **solo** si la cadena está completa y verificable nodo a nodo para el píxel/muestra en cuestión. Un eslabón nulo ⇒ sin atribución.

---

## 4. Draw lógico frente a evento API

| | Draw lógico | Evento API |
|---|---|---|
| Origen | Filas `[qa-draw]`/`[qa-state]` del frame filtrado; ordinal local | Llamada `DrawIndexed` real en un contexto |
| Qué identifica | Material, programa, conteo de índices, fila de log | Ocurrência concreta con orden monotónico, contexto y snapshot de estado |
| Límite conocido | El ordinal es local al frame; el programa no es material sin unicidad acreditada | El testigo `[qa-draw]` **no** lo emite: se registra después de la llamada y no consulta `PSGetShader` (A2 §3.3) |
| Uso permitido | Asociar material/programa al evento, una vez demostrada la correspondencia | Ser la referencia de orden para la etiqueta y para la secuencia de escritores de RT0 |

Ambos se registran con el **mismo identificador de correlación**. Sin esa correlación, tener el draw lógico no acredita el shader ligado, y tener el shader ligado no acredita la escritura final.

---

## 5. Contextos diferidos (procedimiento; sin asumir su existencia)

**Regla:** no se afirma que existan ni que no existan contextos diferidos en una futura reproducción. Se **detecta** y se **clasifica**:

1. Al crear el dispositivo, registrar `GetImmediateContext` (contexto inmediato) y **todo** `CreateDeferredContext` posterior, asignando un ID de contexto y su clasificación a cada uno.
2. Cada registro de N3–N5 lleva el ID de contexto. Si el contexto es **diferido**, el registro adicional es: `FinishCommandList` (con el ID de la lista de comandos y el ordinal de grabación) y `ExecuteCommandList` (contexto ejecutor, ordinal de ejecución, presencia de `RestoreContextState`), de modo que la secuencia grabada se enlace a la secuencia ejecutada.
3. Si **no** aparece ningún `CreateDeferredContext`, se escribe la observación: *"en el alcance de esta reproducción no se observaron contextos diferidos"*. Es una **observación medida**, no una premisa.
4. El contexto inmediato obtenido en la creación del dispositivo/swap chain es el que se registra por defecto en N3/N5, coherente con `host_samples.cpp:122–132,282–288` (A2 §3.2).
5. **Referencia estática:** en el camino archivado del host/renderer **no aparecen** contextos diferidos, `FinishCommandList` ni `ExecuteCommandList` (A2 §3.2). Eso vale para ese código, no para una reproducción futura.
6. El guardado/restaurado de pipeline al salir del ámbito no convierte la traza lógica en una traza completa de D3D11 (A2 §3.2): el snapshot de N4 se toma **en el momento del draw**, no al inicio del frame.

---

## 6. Estado de muestreo y targets (a fijar y a comprobar)

- **Muestreo 4×/0:** `SampleDesc.Count = 4`, `SampleDesc.Quality = 0` sobre RT0, DSV y cualquier recurso lateral; mismo patrón, calidad, dimensiones y número de muestras en todos los destinos comparados (Revisión §2 y §4).
- **SampleMask, scissor y viewport** se registran y se mantienen **sin cambios**: para aislar el píxel/muestra **no** se cambia scissor ni `SampleMask` (Revisión §1).
- **RT0:** formato/vista, descriptor, *bind flags*, blend/write mask, raster y profundidad sin cambios respecto del banco; se comprueba que la configuración efectiva de RT0 es **bit a bit** la misma en control y sonda (Revisión §2).
- **RTV lateral (si alguna vez se autoriza):** un solo RTV MSAA adicional; el formato propuesto en la revisión es un canal lateral **RGBA32F** para representar exactamente los enteros pequeños de la etiqueta, previa comprobación de compatibilidad en el preflight. **Hoy no está autorizado.**
- **Prohibiciones explícitas de la instrumentación:** sin UV extra, sin lecturas nuevas de texturas, sin duplicar RGB, sin atomics/UAV, sin cambios de `SV_Depth`/cobertura de salida, sin `earlydepthstencil`, sin ramas nuevas por cobertura, sin pase ID independiente, sin pasar RT0 de RTV-only a RTV+SRV, sin sustituir `SV_SampleIndex` por `PS_Samples`, sin añadir `sample` a `SV_Position`, y sin desactivar la guardia MRT del hook de índices de Adenda 02 (Revisión §1–§2).

---

## 7. Estado de la cadena hoy (sin ejecución)

| Nodo | En una futura reproducción | En el Full histórico |
|---|---|---|
| N0/N1 | fijables por diseño | hash acreditado **no disponible** (A1/A2) |
| N2 | registrable | **no registrado** |
| N3 | registrable | **no probado** (`RUNTIME_BINDING_NOT_PROVEN`) |
| N4 | snapshot por evento | solo estado resumido en telemetría |
| N5a | emisible por instrumentación | **no emitido** por el testigo actual |
| N5b | disponible | disponible (18 filas) |
| N6 | propuesto; **no autorizado** | inexistente |
| N7 | leídos por índice antes del resolve | huella focal confirmada, pero sin escritor |

**Conclusión estática:** la cadena de atribución histórica permanece rota en N2–N5a; este documento solo describe cómo construiría la cadena una reproducción futura, que **no** certificaría el estado histórico.

---

*Documento de propuesta. Piloto MRT NO AUTORIZADO. Nada ejecutado. El verificador independiente sella los hashes de entrega.*
