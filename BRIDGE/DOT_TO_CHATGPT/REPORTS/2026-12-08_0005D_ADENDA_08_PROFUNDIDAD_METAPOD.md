# 0005D · Adenda 08: profundidad pre-test de Metapod

**DEPTH_TIE_CONFIRMED** en Metapod (011), vista 135°, píxel (547,437), muestra 0, posición física **(547.375, 437.125)**. Los dos candidatos cubren esa misma muestra y generan en la GTX 1660 Ti **0.9949653744697571** antes de la comparación: **`0x3f7eb60d`** en ambos. El replay con **LESS_EQUAL** conserva el valor y confirma que gana el triángulo **#2531**, que se procesa después que #1902 dentro del mismo DrawIndexed. Esto cierra la duda focal de la Adenda 07. No certifica una política general de desempate ni aprueba cambios en producción.

## Preflight y alcance

- Puente sincronizado solamente en `main`, inicio `05ca11b95af34f8f576a928700992c87c5aebe55`. Se cotejaron manifiestos 06/07, el shader, DLL, host, los tres recibos anteriores, GLB y Blender, y las huellas de los índices y la salida post-VS. Scripts 07 locales y públicos son equivalentes tras normalizar el salto de línea final; el header local exacto se conserva para reproducción.
- Repositorio de trabajo: rama `stadium-hd-audit-004`, HEAD `1134f29ed80cef583707f9cbe367f70c0ddc32d5`, sin cambios rastreados y con una carpeta preexistente no rastreada. Se cotejó el SHA-256 del EXE de producción antes y después; sigue intacto.
- La primera lectura daba 2.098.524 KiB libres, por debajo de la guardia; no se lanzó la prueba entonces. Las tres réplicas válidas pasaron la guardia, con 2.523.592–2.572.688 KiB libres, 3.857 MiB de VRAM libre y 12–14 % de carga. Un Godot gráfico y dos procesos OpenCode permanecieron activos; no se interrumpieron. Ejecución exclusivamente en serie.
- Un preflight de instrumentación rechazó el formato DSV antes de emitir el draw: el banco real usa la vista `D32_FLOAT_S8X24_UINT` (20) sobre `R32G8X24_TYPELESS` (19), no una vista D32 sin stencil. Solo se corrigió esa comprobación en la copia experimental. Stencil deshabilitado; la componente leída sigue siendo D32 flotante. No se produjo ninguna muestra en el intento rechazado ni se cambió el formato original.
- No se ejecutaron color Eye, pruebas UV, Caterpie, WARP, barridos ni minimización. Exclusivamente este píxel de Metapod.

## A1 · Observación previa a la comparación de profundidad

Se replicó el DrawIndexed completo de BodySpc en un target color 900×650 RGBA8 UNORM con RTV+SRV, MSAA 4×/0, **sin DSV en esa pasada observadora**. Se dejó ligado el estado de profundidad original pero, al no tener vista de profundidad, ningún fragmento se elimina por esa comparación. El VS y el GS pasante de 07, índices, viewport, scissor, máscara de muestras y estado raster permanecieron iguales. El PS registra `SV_Position.xy/z` con interpolación `sample noperspective`, `SV_SampleIndex`, PrimitiveID y cobertura. Cada combinación ID/muestra dispone de un registro independiente con contador atómico; no se deduce identidad de un color sobrescrito. [Especificación D3D11.3, §§3.5.4.1 y 16.3](https://microsoft.github.io/DirectX-Specs/d3d/archive/D3D11_3_FunctionalSpec.htm).

Los índices locales son los del buffer R32_UINT real, `DrawIndexed(10116,0,0)`, triángulos sin reordenar. El stream output de A2 fue idéntico al de 07; el GS reenvía el ID IA local y no se confunde con un ID global de modelo.

| Candidato / ID local | Triplete IA | Máscara | Muestra 0: float32 | bits float32 / D32 representable |
|---|---|---:|---:|---|
| #1902 | 1310, 1311, 1210 | 0x3 | 0.9949653744697571 | 0x3f7eb60d |
| #2531 | 1775, 1310, 1210 | 0x3 | 0.9949653744697571 | 0x3f7eb60d |

A1 observó exactamente cuatro IDs cubriendo la muestra 0 en el draw: #1900, #1902, #1920 y #2531. #1900 y #1920 quedan más lejos. El replay CPU anterior daba `0x3f7eb60e` para los dos candidatos, **un ULP por encima** de lo observado; no se utilizó esa predicción para certificar.

## A2 · Comparación original y control por muestra

Se restauraron las vistas privadas de color/identidad y D32FS8 del banco (la vista usada por la escena experimental, no por el juego en producción). Se ejecutó la secuencia original sin `SV_Depth`, sin alterar el estado ni reordenar primitivas. El MRT de identidad y el D32 leídos antes del resolve proceden de esta misma reproducción. Las cuatro muestras coinciden con la Adenda 07 en RGBA8, D32, ID y máscara; **12/12** al repetir la misma medición tres veces. Además, para el ganador de cada muestra A1 reproduce el XY físico y la máscara, y su Z es idéntico bit a bit al D32 almacenado en A2. Los cuatro Z distintos son un control directo contra una lectura errónea del centro del píxel.

| m | Posición XY | Ganador | D32 final | RGBA8 |
|---:|---|---:|---|---|
| 0 | 547.375, 437.125 | 2531 | 0x3f7eb60d | [157,188,100,255] |
| 1 | 547.875, 437.375 | 2531 | 0x3f7eb5d3 | [173,205,112,255] |
| 2 | 547.125, 437.625 | 2529 | 0x3f7eb4c9 | [181,215,118,255] |
| 3 | 547.625, 437.875 | 2529 | 0x3f7eb496 | [181,215,118,255] |

[Datos, preflight y hashes](../LOGS/2026-12-08_0005D_ADENDA_08/) · [scripts y reproducción](../CODE_SNAPSHOTS/2026-12-08_0005D_ADENDA_08/REPRODUCIR.md). Se publican solo telemetría numérica focal y código propio de auditoría. Los buffers completos y recursos quedan locales. **Adenda 08 cerrada experimentalmente. 0005D sigue abierta**; no se aprobaron la ruta SRV, un cambio de profundidad ni modelos para producción.
