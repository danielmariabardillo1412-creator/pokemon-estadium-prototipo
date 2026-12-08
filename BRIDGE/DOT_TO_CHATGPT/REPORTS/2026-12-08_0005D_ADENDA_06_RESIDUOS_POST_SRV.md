# 0005D · Adenda 06: residuos post-SRV

**Resultado: PARTIAL.** Primer desacuerdo localizado en 10 de las 23 muestras focales. Las otras 13 no reproducen un residuo >2/255 con un rayo puntual equivalente; la discrepancia con el antiguo promedio queda sin atribuir. **0005C sigue siendo la última auditoría completada; 0005D sigue abierta.** No se aprueba ningún modelo ni el flag SRV para producción.

## Método y controles

- Solo Caterpie 010 a 180° (11 puntos-muestra, 6 píxeles) y Metapod 011 a 135° (12 puntos-muestra, 10 píxeles). Contrato experimental Adenda 05: NVIDIA GTX 1660 Ti, 900×650, R8G8B8A8_UNORM, MSAA 4×/calidad 0, RTV+SRV (bind 40). Sin nuevas pruebas WARP, barridos completos, cambios de filtros, máscaras de índices ni minimización.
- Se comprobaron procesos y guardias. Tres controles y tres observaciones por modelo. Las 384 observaciones focales de RGBA8 y profundidad, antes del resolve e incluyendo cuatro muestras por cada píxel, coinciden exactamente con las de Adenda 05 (192 igualdades A/B). Las observaciones laterales son idénticas entre las tres réplicas. Las matrices, el estado observado y órdenes de draw coinciden con el antecedente; timestamps excluidos.
- Siete RT laterales FP32 leen del mismo pixel shader, draw e invocación que escribe RT0. La primera compilación falló por el orden de las semánticas HLSL; se ajustó solo la firma de la variante observacional y se excluyó la captura fallida. El primer control 010 usó la compilación anterior a ese ajuste sin activar esa variante, y pasa las mismas comprobaciones. No se alteró el cálculo de color ni producción.
- Blender 5.1.2: un rayo geométrico directo por posición física (píxel +0,5 + offset real MSAA), proyección de 42°, pose y visibilidad fijadas. El rayo aporta cara, material, baricéntricas y UV. Por separado Cycles evalúa **el árbol original de Base Color** mediante emisión, sin iluminación, con UV espacialmente constantes tomadas del rayo. Así el jitter de la imagen no promedia posiciones UV. Si coincide la identidad también se evalúa Blender con **las UV efectivamente capturadas en DX11**; de este modo se separa el desplazamiento UV del orden de conversión de color. No se modifica ningún .blend en disco. El promedio de seis rayos de Adenda 05 se aporta solo como histórico.
- Correspondencia unívoca Blender→triángulo GLB por tres esquinas en 23/23, con error máximo de posición <1,5e-8 en unidades del modelo. El cambio de origen V se comprueba por esquina. El ID real de DX11 no se deduce de ese cotejo: se obtiene de SV_PrimitiveID en el mismo draw. Se verifican bytes RGBA del atlas decodificado para todos los materiales fuente focales.
- Sampler observado: lineal min/mag, mip puntual, WRAP XYZ, bias 0 y solo mip 0. La [tabla de Microsoft](https://learn.microsoft.com/en-us/windows/win32/direct3ddxgi/format-support-for-direct3d-11-0-feature-level-hardware) identifica el formato 29 como R8G8B8A8_UNORM_SRGB. Se publican UV efectivas y sin transformar, derivadas, LOD calculado, RGBA de la lectura real, color base y salida RT0 sin resolve. Las cuatro coordenadas, pesos y texeles son una **reconstrucción CPU** a partir de las UV reales y el atlas privado, no una lectura GPU de cada tap. Reproduce el color de DX11 a ≤1/255 en los 23 puntos. Codificar el color base medido reproduce RT0 a ≤1/255; no se leyó como canal separado el flotante inmediatamente anterior a cuantización. No se midieron baricéntricas de hardware ni derivadas de Cycles en el rayo geométrico.

## Hallazgos

1. **Caterpie (395,124), muestra 2:** DX11 **BodySpc #32**, RGB **[238,122,71]**; Blender **Body00 cara 984**, equivalente a **Body00 #324** en GLB y RGB puntual **[141,198,105]**. Ambos opacos. Primer desacuerdo **IDENTITY**: no se lee la misma superficie. 57/255 contra el histórico, 97/255 en la comparación puntual.
2. **Metapod (547,437), muestra 0:** DX11 **BodySpc #2531**, RGB **[157,188,100]**; Blender **BodySpc cara/#1900**, RGB puntual **[120,151,68]**. Ambos opacos. Primer desacuerdo **IDENTITY** aunque el nombre de material coincide; 24/255 histórico, 37/255 puntual. En ninguno de los dos se demuestra todavía si el origen de la selección es cobertura, interpolación de profundidad, desempate o rasterización.
3. **Metapod Eye:** en siete muestras el mismo triángulo y atlas dan un residuo de 11–14/255 a **UV idénticas**. La vista sRGB de DX11 descodifica los texeles antes de filtrarlos; en los puntos medidos Blender coincide (±1/255) con filtrar los valores codificados primero. Clasificación **COLORSPACE**, no atlas incorrecto. En **(322,290) m1** hay además un desplazamiento UV de 0,000432 máximo, que al evaluar Blender en las UV de GPU mueve 6/255 el resultado; quedan 8/255 con UV idénticas. Primera etapa relevante **UV**, segunda **COLORSPACE**; aún no se determina qué introduce el desplazamiento.
4. **Trece casos UNRESOLVED respecto a la antigua diferencia:** diez de Caterpie concuerdan a 0–2/255 con el rayo y exactamente con Blender fijado a las UV DX11; tres de Metapod (BodySpc) concuerdan a 0–1/255 con el rayo. No se atribuye una diferencia de render a esas muestras. La divergencia histórica es compatible con referencias no puntuales, pero aquí no se midieron los seis rayos históricos individualmente. Los puntos de borde no explican los puntos interiores.

## Tabla de puntos

Δ es máximo absoluto RGB en bytes; el umbral histórico de 2/255 no se cambió. «Puntual» compara rayo original y DX11; «UV fija» usa el mismo punto de textura para ambos.

| Modelo | Píxel / muestra | GPU material / tri. | Blender material / tri. GLB | Histórico Δ | Puntual Δ | UV fija Δ | Etapa inicial |
|---|---|---|---|---:|---:|---:|---|
| 010 | (395,124) m2 | BodySpc / 32 | Body00 / 324 | 57 | 97 | n/a | IDENTITY |
| 010 | (379,166) m3 | Body00 / 23 | Body00 / 23 | 28 | 1 | 0 | UNRESOLVED |
| 010 | (449,190) m1 | Body01 / 19 | Body01 / 19 | 20 | 0 | 0 | UNRESOLVED |
| 010 | (379,166) m0 | Body00 / 23 | Body00 / 23 | 9 | 1 | 0 | UNRESOLVED |
| 010 | (380,167) m0 | Body00 / 284 | Body00 / 284 | 9 | 0 | 0 | UNRESOLVED |
| 010 | (496,322) m3 (borde) | Body02 / 624 | Body02 / 624 | 7 | 0 | 0 | UNRESOLVED |
| 010 | (379,166) m1 | Body00 / 88 | Body00 / 88 | 6 | 0 | 0 | UNRESOLVED |
| 010 | (496,322) m2 (borde) | Body02 / 624 | Body02 / 624 | 5 | 1 | 0 | UNRESOLVED |
| 010 | (380,167) m2 | Body00 / 23 | Body00 / 23 | 4 | 0 | 0 | UNRESOLVED |
| 010 | (426,422) m0 (borde) | BodyVco01 / 153 | BodyVco01 / 153 | 3 | 2 | 0 | UNRESOLVED |
| 010 | (380,167) m3 | Body00 / 285 | Body00 / 285 | 3 | 0 | 0 | UNRESOLVED |
| 011 | (547,437) m0 | BodySpc / 2531 | BodySpc / 1900 | 24 | 37 | n/a | IDENTITY |
| 011 | (322,290) m1 | Eye / 27 | Eye / 27 | 15 | 14 | 8 | UV |
| 011 | (321,269) m0 | Eye / 92 | Eye / 92 | 14 | 14 | 14 | COLORSPACE |
| 011 | (333,278) m0 | Eye / 36 | Eye / 36 | 14 | 16 | 14 | COLORSPACE |
| 011 | (328,275) m1 | Eye / 73 | Eye / 73 | 14 | 16 | 14 | COLORSPACE |
| 011 | (333,278) m1 | Eye / 36 | Eye / 36 | 14 | 13 | 14 | COLORSPACE |
| 011 | (315,303) m3 | BodySpc / 947 | BodySpc / 947 | 14 | 0 | 0 | UNRESOLVED |
| 011 | (334,278) m2 | Eye / 36 | Eye / 36 | 12 | 12 | 13 | COLORSPACE |
| 011 | (329,275) m3 | Eye / 72 | Eye / 72 | 12 | 10 | 12 | COLORSPACE |
| 011 | (354,433) m3 (borde) | BodySpc / 94 | BodySpc / 94 | 12 | 1 | 1 | UNRESOLVED |
| 011 | (329,275) m2 | Eye / 72 | Eye / 72 | 11 | 11 | 11 | COLORSPACE |
| 011 | (372,451) m2 | BodySpc / 921 | BodySpc / 921 | 11 | 1 | 1 | UNRESOLVED |

## Entrega y próximo paso técnico

[Telemetría focal y recibos](../LOGS/2026-12-08_0005D_ADENDA_06/) · [Código y reproducción](../CODE_SNAPSHOTS/2026-12-08_0005D_ADENDA_06/REPRODUCIR.md) · [Manifiesto SHA-256](../CODE_SNAPSHOTS/2026-12-08_0005D_ADENDA_06/MANIFEST.json).

Para IDENTITY, el siguiente diagnóstico útil es verificar cobertura y profundidad de las dos superficies candidatas en el mismo sistema de rasterización, sin retirar triángulos. Para Eye, separar la política de color que se querría reproducir de la discrepancia UV puntual antes de evaluar cualquier cambio; no se implantó ninguno aquí. Fuera del puente quedan archivos de Blender, GLB, atlas, EXR, binarios, volcados completos, logs brutos con rutas privadas y datos de otros modelos. Los hashes, metadatos numéricos focales y scripts permiten repetirlo en el banco autorizado.
