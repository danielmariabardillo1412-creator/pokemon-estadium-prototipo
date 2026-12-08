# 0005D Adenda 05: capacidades D3D11, WARP y retorno a vistas

**PASS para las consultas y el control comparables.** Revalidación de Adenda 04 limitada a Caterpie 180° y Metapod 135°; la auditoría general sigue abierta. No se repitió la matriz anterior. Sin cambios en producción, originales, shader, sampler, texturas, UV, profundidad ni geometría.

## Preflight y contrato
Se comprobó rama, HEAD, estado local y hashes de activos, DLL, código, shaders y atlas frente a Adenda 04. Se esperó a la guardia existente: RAM >= 2.406.400 KiB, VRAM libre >= 1400 MiB, uso GPU < 35%, ningún proceso de render concurrente. No se interrumpió ningún proceso. Se usaron Windows 10 y NVIDIA GTX 1660 Ti (596.36), con WARP de ese mismo sistema. Adaptadores, LUID, runtime y hashes están en los recibos y entorno.

Ambos dispositivos concedieron FL 11_0 y un nivel de calidad para los formatos tipados de color y DSV a 4×. El índice usado fue 0. Las dos variantes de color (bind 32 y 40), depth fijo, clones compatibles, RTV, DSV y SRV exactos se crearon con S_OK. La consulta 4× a la vista depth tipada 21 devuelve cero niveles; esa vista no es una superficie 4× autónoma. Crearla sobre el recurso typeless 19 sí funcionó y la lectura se comprobó. La capa de depuración pudo activarse en ambos dispositivos y no almacenó mensajes al crear los recursos de la consulta. Eso no es una traza debug de todo el draw.

| Formato DXGI | Máscara NVIDIA | Máscara WARP | Niveles 4× NVIDIA / WARP |
|---|---|---|---|
| 28 | 0x33FEF3F3 | 0x03FEF3F3 | 1 / 1 |
| 19 | 0x001210B0 | 0x001210B0 | 1 / 1 |
| 20 | 0x003310B0 | 0x003310B0 | 1 / 1 |
| 21 | 0x04D217B0 | 0x04D217B0 | 0 / 0 |

Solo difieren los bits 0x30000000 de formato 28, correspondientes al procesador de vídeo, no las capacidades utilizadas de MSAA. Véanse [D3D11_FORMAT_SUPPORT](https://learn.microsoft.com/en-us/windows/win32/api/d3d11/ne-d3d11-d3d11_format_support) y [niveles de calidad](https://learn.microsoft.com/en-us/windows/win32/api/d3d11/nf-d3d11-id3d11device-checkmultisamplequalitylevels). La prueba de creación concreta y las lecturas son independientes de lo que anuncian los bits.

## Control WARP
12 ejecuciones nuevas (2 especies × 2 flags × 3 réplicas, alternando orden). Full, sin máscaras, 900×650, 4×, calidad 0. Misma cámara, estado y orden verificados, misma DLL y lectura fija pre-resolve desde clon, no original directo. GetSamplePosition coincidió en los cuatro índices en ambos dispositivos. El resolve de cada lectura coincidió con su LUT. El control NVIDIA recupera los recibos ya publicados del mismo algoritmo E; se añadieron solo tres lecturas fijas faltantes para Caterpie con 40. Bytes RGBA y D32, offsets y comandos completos en los JSON; alfa es indicador de cobertura, no máscara de rasterizador.

| Punto | NVIDIA RT | NVIDIA RT+SRV | WARP RT | WARP RT+SRV |
|---|---|---|---|---|
| 010, muestra 3 | [204, 198, 120, 255] | [79, 113, 59, 255] | [79, 113, 59, 255] | [79, 113, 59, 255] |
| 011, muestra 2 | [211, 219, 197, 255] | [123, 150, 66, 255] | [115, 142, 58, 255] | [115, 142, 58, 255] |

NVIDIA cambia al añadir SRV; WARP no cambia en ninguno de los dos casos. WARP no coincide necesariamente con NVIDIA bajo el flag experimental en los otros índices ni con la referencia Blender. Esto acota la divergencia a la ruta de implementación examinada, **no demuestra un bug del driver ni hace de WARP una referencia de verdad**.

## Retorno a Adenda 04: validación por vista del flag de color
Se compararon las tres réplicas de cada vista experimental contra las capturas históricas y las cuatro referencias Blender existentes, sin volver a generar los originales. Se comparó exactamente la intersección opaca de los dos bancos y Blender por muestra, se contó aparte cobertura ambigua, sin erosión ni ajuste de umbrales. Las réplicas fueron idénticas. En ambas vistas, **0 cambios de cobertura y 0 de D32** por índice frente al control NVIDIA. IoU 1,000 en muestras no ambiguas de estas dos vistas; no equivale a aprobación de todo el catálogo.

| Vista | Rango por índice ≤2/255 antes | Rango después | Máximo antes → después | Resolve antes → después (≤2/255) |
|---|---:|---:|---:|---:|
| 010 180° | 99.595–99.776% | 99.992–99.994% | 125 → 57/255 | 99.765285% → 99.988688% |
| 011 135° | 98.852–98.964% | 99.766–99.819% | 132 → 24/255 | 99.882039% → 99.877587% |

Caterpie recupera 427 muestras antes fuera de tolerancia sin introducir nuevas sobre 2/255. Metapod recupera 1609 e introduce 5; en la imagen resuelta su tasa baja ligeramente: no se presenta como mejora uniforme ni se activa en producción. Los máximos restantes son 57/255 y 24/255, incluidos puntos interiores con cobertura completa. Quedan publicados sus puntos y métricas para diagnóstico, sin atribuirlos a filtros ni a primitivas no comprobadas. La mejora focal y el objetivo porcentual en estas vistas no cierran los residuos ni constituyen aprobación visual.

## Reproducción
Ejecutar build05.py para Caps y Views. Después run05.py caps; solo si el fichero permite compatibilidad, run05.py warp. Continuar con run05.py views, nvidia_fixed05.py (las tres lecturas fijas nuevas para 010), compare_adapters05.py y views_metrics05.py. Usar los activos/especificaciones locales fijados en la Adenda 04. Ningún plano completo de color ni binario entra en el repositorio. Con el checkout público, verify05.py compara hashes, las réplicas y los contadores de matrices. Conservar 0005C como última auditoría completada.
