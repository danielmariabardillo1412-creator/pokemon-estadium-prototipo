# Auditoría 0004 — Color MSAA 4× y residuo de Caterpie

**Resultado:** medición, lectura de muestras y resolve verificados en GPU. El máximo histórico de Caterpie está atribuido y desaparece al comparar en las cuatro posiciones equivalentes. El Base Color por muestra no pasa en las cuatro vistas de ninguna especie. **No se aprueba visualmente ningún modelo ni se abre la Fase F.**

## 1. Preflight y reproducción

Puente inicial fad2d7690d3fa3555a3e5ecde199c9e02d410b30, sincronizado exclusivamente en main; el commit final es el que contiene este informe. StadiumLab continúa en stadium-hd-audit-004, 1134f29ed80cef583707f9cbe367f70c0ddc32d5. Se conservó su carpeta ShaderBridge no rastreada. SHA del principal antes y después 2c24e132a10a7a70395c6fd2412337938cdc4718d264b2b3c6992eb122c41e31. Los SHA de las entradas, binarios, shaders y las capturas se cotejan en los recibos. No se modificaron originales, Koffing, Ruta B ni el ejecutable principal. No se interrumpieron procesos activos. Los datos se duplicaron o trasladaron solo en la auditoría nueva cuando C: agotó espacio; la captura truncada de Metapod fue rechazada y repetida en F:.

Los 283 artefactos fijados en la reproducción y las doce métricas de cámara, geometría, cobertura y color de 0003 coinciden. Dos implementaciones iniciales de readback divergieron unos bytes al compararlas entre ejecuciones distintas; repetir el host original da también diferencias. Se conservó el resultado en CrossRun.json. La prueba correcta resuelve el **mismo dibujo** antes y después de copiar superficies: identidad de bytes en las doce vistas. No se toca el RTV ni DSV activos: copias GPU en recursos SRV aislados, sin cambiar cámara, material o el orden de los dibujos. Los conteos de primitivas por vista fueron 6/6, 2/2 y 4/4. Se volvió a comprobar su posición antes de enviar cada dibujo. La compara de silueta nativa de 0003 sigue separada de su raster equivalente.

## 2. Medición y resolve

GTX 1660 Ti, NVIDIA 0x10DE, driver 596.36, FL 11_0. Color R8G8B8A8_UNORM (28), profundidad D32_FLOAT_S8X24_UINT (20), almacenada en R32G8X24_TYPELESS, SRV de profundidad R32_FLOAT_X8X24_TYPELESS. SampleDesc 4×, calidad 0 y un nivel de calidad disponible en ambos formatos. Se usó multisample habilitado en el rasterizador; los viewports, scissor y estados reales constan en los recibos. La fixture repite estos formatos, rasterizador y caso 1× de control. Texture2DMS.GetSamplePosition **observa en el dispositivo** estos desplazamientos respecto al centro:

| Muestra | Δx | Δy |
|---:|---:|---:|
| 0 | −0,125 | −0,375 |
| 1 | +0,375 | −0,125 |
| 2 | −0,375 | +0,125 |
| 3 | +0,125 | +0,375 |

El shader de lectura usa Texture2DMS.Load por x, y e índice en las dos copias. Prueba independiente de geometría sintética: 64 cortes horizontales, verticales y diagonales con pasos conocidos; **320 decisiones de cobertura** (64×4 y control 64×1) y **256 profundidades** coincidentes. No se infirieron posiciones a partir de IoU del modelo.

Para este formato/adaptador medimos una tabla de resolve por suma de los cuatro bytes: 0–1020. Verificada con RGB y alpha diferentes, permutaciones de canal, clear y 0–4 muestras cubiertas: **20.480/20.480 bytes**, entre ellos la secuencia de alpha 0,64,127,191,255. No se presupone que cualquier driver redondee igual. En las doce vistas, la tabla reproduce el resolve DX11 **28.080.000/28.080.000 bytes**. Las 28.080.000 posiciones de muestra concuerdan también en cobertura y presencia de profundidad. En esta tanda no hay BLEND/MASK.

## 3. Referencia comparable y 4. perfil de textura

Con la cámara original medida en Blender, una corrección de proyección lleva el centro de píxel al punto físico de cada muestra; se verifica la traslación de cada proyección y una rampa analítica lineal renderizada en Cycles (error máximo 0,000015045 en las cuatro posiciones). Son 48 imágenes float en los tres controles, no un render reescalado. Se usa Base Color del grafo CYCLES activo, como emisión, sin iluminación, con filtro de 0,01 px. La cámara coincide; no se afirma equivalencia exacta de integración subpíxel, ni resolución del punto UV/LOD para todos los residuos. La referencia de cada muestra se cuantiza y se resuelve con la tabla medida. Los logs describen las máscaras, alpha parcial, primer plano de cada lado, errores, percentiles, exclusión y valores con/sin erosión. El pase GPU de ID da material y triángulo local por muestra; la atribución por material solo se utiliza cuando concuerdan profundidad y cobertura. Los píxeles de materiales mezclados permanecen en la métrica global resuelta aunque no se asignen a uno de ellos.

Las fixtures de color separaron R=0,3984375 (SRV sRGB, decodificación previa), R=0,198069304 (interpolación codificada, decodificación posterior) y R=0,482352942 (dato lineal sin transferencia) para el mismo par de bytes y UV media. Se probaron centros, límites de wrap y clamp, mip 0 fijo, SRV reales 29/28, salida float y alpha constante entre rutas. El perfil por binding requiere encoding, dominio de filtrado, etapa de transferencia, filtros, wrap U/V, mip/LOD, alpha y procedencia. No toma nombre, DEX ni hash como argumentos de decisión. Los metadatos declarados del sidecar no prueban por sí solos el dominio de filtrado ni el modo de alpha: su selección automática se mantiene UNKNOWN/BLOCKED. La declaración de ensayo de Caterpie se suministró explícitamente en un fichero, con evidencia 0003, y nunca constituye una excepción del importador. Metapod y Krabby no cambian de perfil.

El pase de base con GPU anterior no pasa por muestra ni resuelto en las cuatro vistas de ninguna especie. Probamos dos variantes de shader por muestra: interpoladores sample y una segunda variante que pide SV_SampleIndex y EvaluateAttributeAtSample explícitos. Esta última, junto al perfil de ensayo ya justificado de Caterpie, mejora el resultado; **no** se atribuye toda la mejora de Caterpie a una sola variable en esta comparación combinada. La evaluación en cada muestra no es equivalente solo porque una imagen resuelta pase. Los valores con erosión 2 px están abajo; los JSON incluyen también los valores sin erosión y por material. Umbral original: 99,5 %, delta máximo de 2/255. No se cambió.

| Especie | Vista | GPU 0003: S0, S1, S2, S3 (%) | Resuelto (%) | Candidato: S0, S1, S2, S3 (%) | Resuelto (%) |
|---|---:|---|---:|---|---:|
| Caterpie | 0° | 96.817, 96.844, 96.903, 96.889 | 96.283 | 98.444, 98.629, 98.588, 98.504 | 99.752 |
| Caterpie | 47° | 93.745, 93.516, 93.657, 93.720 | 93.394 | 96.802, 96.742, 96.782, 96.790 | 99.942 |
| Caterpie | 135° | 94.811, 94.725, 94.762, 94.701 | 94.976 | 97.018, 96.947, 97.044, 97.014 | 99.975 |
| Caterpie | 180° | 97.785, 97.664, 97.636, 97.438 | 97.251 | 99.831, 99.822, 99.713, 99.643 | 99.722 |
| Metapod | 0° | 92.153, 91.492, 91.756, 92.108 | 95.789 | 98.624, 98.453, 98.436, 98.638 | 99.666 |
| Metapod | 47° | 91.856, 91.687, 91.651, 91.965 | 96.211 | 97.026, 97.158, 97.176, 97.123 | 99.704 |
| Metapod | 135° | 95.295, 94.718, 94.932, 95.279 | 97.485 | 99.140, 99.037, 99.047, 99.150 | 99.880 |
| Metapod | 180° | 97.067, 97.129, 97.020, 96.891 | 98.239 | 99.920, 99.875, 99.913, 99.901 | 99.951 |
| Krabby | 0° | 97.616, 97.505, 97.500, 97.723 | 98.047 | 99.203, 99.187, 99.241, 99.244 | 98.927 |
| Krabby | 47° | 97.908, 98.085, 98.046, 98.010 | 98.345 | 99.136, 99.224, 99.294, 99.224 | 99.271 |
| Krabby | 135° | 99.205, 99.003, 99.062, 99.205 | 99.322 | 99.750, 99.756, 99.643, 99.767 | 99.756 |
| Krabby | 180° | 99.405, 99.318, 99.260, 99.379 | 99.306 | 99.690, 99.699, 99.654, 99.654 | 99.582 |

## 5. Residuo de Caterpie, atribuido

Único máximo histórico 112/255: x=449, y=483, origen superior izquierdo; 180°, canal R. En el candidato 0003 y el anterior DX11 1× da RGBA [141,198,105,255]; Blender [253,235,150,255]. El diagnóstico de IDs 1× indica DX11 BodyVco01 (programa 6), Blender Body02 (3); las dos encajan en el mismo objeto. En un 1× aislado se dibuja cada capa por separado y se lee el DSV real: **ambas resultan exactamente 0,9951724410057068**. Dibujadas juntas, LESS_EQUAL permite que BodyVco01, posterior, reemplace Body02. El raster independiente sobre los triángulos del original en Blender da en el centro 0,9951724417639434 vs 0,9951725324420619; allí Body02 es la superficie más cercana. La primera divergencia observada es la **selección de superficie al resolver la profundidad**, no la transferencia de color. No afirmamos qué instrucción individual de transformación provocó la aproximación de profundidad de cada triángulo; la igualdad almacenada está medida, no supuesta. La fixture D32FS8 reproduce los dos colores y que se invierte el ganador al cambiar orden o LESS_EQUAL por LESS; no se aplicó ese cambio global.

A 4×, ambas rutas dan [141,198,105] para muestras 0,1 y [253,235,150] para 2,3; las cuatro tienen A=255 y el resolve medido coincide **[197,216,127,255]**. El ID GPU confirmó programas [6,6,3,3] y triángulos locales [258,258,4,4], misma profundidad que el pase de color. La traza independiente identifica los triángulos fuente 3928 y 2722, sus barycentrics, UV y pesos de cuatro texeles, bytes, color antes/después de la transferencia y ambos orders. Se comprobó un mip único; no se midieron gradientes del shader para ese punto ni se presentan como observados. No se retocó material, ninguna profundidad ni el píxel. No se ocultó en la métrica.

## 6–8. Regresión, estado y entrega

- Unitarias **111/111** (19 nuevas, 92 regresiones 0003). Integración: 12 recapturas de color/profundidad, 12 de candidato final y 12 de ID; además 12 del candidato implícito conservadas localmente, y los tres pases focales 1×. GPU independiente: posición/resolve, transferencia y empate de profundidad. No se cuentan las fixtures como aprobación. Blender: 48 renders de referencia por muestra + cuatro de rampa.
- Cámara e inventario: **PASS** para los tres. Geometría/silueta: **PASS** frente al raster equivalente de 0003, **PARTIAL** comparada directamente con Cycles nativo. Alpha/cobertura: **PASS** para el banco opaco DX11; **PARTIAL** para la equivalencia por muestra completa de Cycles.
- Referencia 4×: **PARTIAL** (posiciones, carga y resolve verificados; queda certificar la equivalencia de evaluación de superficie/texture filtering de los residuos generales). Base Color por muestra: **FAIL** para los tres. Base Color resuelto del candidato: **PASS numérico en las cuatro vistas** de Caterpie y Metapod, **FAIL** en Krabby (0°/47°); no equivale a aprobación técnica requerida. Perfil automático: **BLOCKED** en los tres sin declaración de fuente; candidato de Caterpie solo de auditoría. Residuo 112/255: **PASS** para la atribución de Caterpie y la equivalencia de ese punto a 4×; **NOT STARTED/no aplica** en los otros. Revisión visual final: **PARTIAL** en los tres. No desplegado.
- Siguiente discriminación: conservar los residuos de regiones en que DX11 devuelve cuatro colores iguales y Blender devuelve distintos; capturar UV efectiva por muestra y PS enlazado, distinguir replicación, evaluación y diferencias de filtrado antes de clasificar. No cambiar orden de profundidad ni aflojar umbrales.
- Contactos locales en F:/Stadium03C-0004/Contactos_LOCAL (RGB DX11 resuelto, reconstruido, mapa de error y muestras). No se publican capturas ni buffers de recursos de terceros.

[Respuesta](2026-12-08_0004_A_RESPUESTA.md) · [Código y manifiesto](../CODE_SNAPSHOTS/2026-12-08_0004/) · [Recibos, métricas y pruebas](../LOGS/2026-12-08_0004/).
