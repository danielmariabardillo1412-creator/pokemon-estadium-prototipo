# 0005D · Adenda 07: rasterización, color sRGB y UV

**A: causa de cobertura identificada en ambos puntos. B: PASS experimental para las siete muestras Eye. C: causa principal atribuida. D: no reproducible con el recibo histórico.** No se aprueban modelos, el flag de superficie SRV ni cambios de producción. 0005D sigue abierta; 0005C es la última auditoría completada.

## Preflight y alcance

- Rama main sincronizada a fa5519209191ad52d455e547324e97c54e161b2c al inicio. Verificados manifiestos 05/06, host, DLL experimental, shader, originales, GLB, atlas y capturas focales. El primer control del equipo registró 36 % de GPU, por encima de la guardia. Se trabajó en CPU mientras bajaba; los recibos de cada ejecución acreditan RAM, VRAM y carga antes de lanzar. No se detuvieron ni duplicaron trabajos. Las líneas GPU se ejecutaron en serie.
- NVIDIA GTX 1660 Ti, color 900×650 RGBA8 UNORM con RTV+SRV (bind 40), MSAA 4× calidad 0. No se repitieron WARP, barridos, las 23 muestras ni la matriz anterior. Sin minimización, cambios de índices, cámara, geometría, sampler global ni cambios de originales. Solo se usó un SRV de textura distinto para B en la copia experimental.
- Para Metapod (547,437) muestra 0 la posición física del recibo es **(547,375; 437,125)**: se obtiene de (x+0,5,y+0,5) + (-0,125,-0,375). El valor provisional 436,625 en la instrucción no coincide con Results-Public.json y no se usó.

## A · Por qué cambia el triángulo

Se capturaron por stream output los cuatro componentes clip de cada vértice post-VS con un geometry shader pasante que conserva el PrimitiveID. Las tres réplicas por especie mantienen byte a byte RGBA8 y D32, y también identidad, máscara de cobertura y UV de las cuatro muestras del punto frente a Adenda 06. Se verifican el buffer de índices realmente ligado contra el de GLB expandido a R32_UINT, los tres índices por triángulo, todos los IDs de la salida de los draws relevantes, formato, inicio, base, orden y estados. Los datos no asignan un índice GLB global que no exista. Las múltiples intersecciones de Blender se enumeran sobre las mallas evaluadas en solo lectura en ese mismo rayo.

El cálculo usa las posiciones clip **medidas** (no predichas), perspectiva, viewport y ajuste a 1/256 px de la [especificación D3D11.3, §§3.4.1–3.4.2](https://microsoft.github.io/DirectX-Specs/d3d/archive/D3D11_3_FunctionalSpec.htm). Las funciones de arista comparan con y sin ajuste y aplican top-left cuando quedan en cero: aquí las funciones decisivas cambian de signo, no son ceros. Los draws son opacos, sin culling ni depth bias, D32 con escritura y LESS_EQUAL en la copia auditada. La profundidad de los candidatos que pierden es cálculo, no lectura de hardware.

| Punto | Antes de ajustar los vértices a la cuadrícula | Después de ajustar al subpíxel DX11 | Resultado |
|---|---|---|---|
| Caterpie (395,124) m2 | Body00 #324 y #327, las dos superficies cercanas que interseca Blender, cubren. Arista compartida positiva: +0,002277 px². | La misma arista queda a −0,012390 px² y ambos candidatos pierden cobertura. BodySpc #32 es la superficie restante más próxima; D32 previsto y leído = 0,9956113100. | **COVERAGE_EDGE_RULE**. No es el orden de draw ni una textura asignada al triángulo equivocado. |
| Metapod (547,437) m0 | BodySpc #1900 intersecta el rayo. Las superficies más cercanas #1902 y #2531 quedan fuera: arista −0,003816 px². | Su arista pasa a +0,000961 px²; ambas entran en la reconstrucción y quedan por delante de #1900. GPU observa #2531 y D32 0,9949653745. | **COVERAGE_EDGE_RULE**, con oclusión por profundidad una vez que entra la superficie cercana. |

Para Metapod, el replay de profundidad da el mismo D32 a #1902 y #2531 (0,9949654341, un ULP por encima de lo leído para #2531). Gana #2531, posterior en el mismo DrawIndexed, de forma consistente con LESS_EQUAL. **No se certifica el empate de hardware**: falta profundidad por candidato antes del test para #1902. Esta limitación no cambia la atribución del desacuerdo entre #1900 y #2531: la superficie que gana en GPU se incorpora al ajustar la arista a la cuadrícula. Los datos incluyen diferencias de coordenadas proyectadas, aristas, triángulos, tripletes, hashes de buffer, estado, D32 y hits. No se publican los streams completos ni vértices en coordenadas del modelo.

## B · Política de color de Eye

- **Ruta A:** vista sRGB, filtrado tras decodificación por hardware. **Ruta B:** vista UNORM de los mismos bytes, filtrado lineal primero y conversión sRGB explícita inmediatamente después de Sample y antes de los factores de material. Sin cambiar UV, sampler, addressing, mip ni alfa. Se compara con el árbol original de Blender evaluado a las UV de GPU (referencia medida de la Adenda 06).
- Tres réplicas por ruta, más tres de B sin telemetría. Color y D32 idénticos en los 24 pares de neutralidad de B. El control BodySpc de Metapod se midió y no cambió. El control de Caterpie queda anclado al recibo Adenda 06 y fuera de la variante Eye; no se repitió.
- Los 21 resultados de B (7×3) igualan el RGBA8 de Blender **exactamente**. El mayor error absoluto del Base Color lineal es 0,000433758, menor que 1/255. La ruta A se desvía entre 11 y 14 bytes en esos puntos. El recibo publica FP32 de Sample y de la decodificación/Base Color, y RT0 leído antes del resolve; la lectura flotante de RT0 representa bytes ya cuantizados, no el registro pre-RT. Los taps previos a Sample se reconstruyen en CPU en el recibo complementario.
- Esto valida una política candidata para el material y muestras indicados, **no** que todos los materiales sRGB deban tratarse de esta forma ni que se deba aplicar aún.

| Metapod (píxel/muestra) | Ruta A, error máx. RT0 /255 | Ruta B, error máx. RT0 /255 |
|---|---:|---:|
| (321,269) m0 | 14 | 0 |
| (333,278) m0 | 14 | 0 |
| (328,275) m1 | 14 | 0 |
| (333,278) m1 | 14 | 0 |
| (334,278) m2 | 13 | 0 |
| (329,275) m3 | 12 | 0 |
| (329,275) m2 | 11 | 0 |

## C · Eye #27 en (322,290) m1

Las tres UV de esquina Blender y GLB son idénticas tras convertir V; el Mapping (Scale [2,1,1], traslado X 1,5, PingPong X) aplicado a la UV cruda observada reproduce exactamente la UV del muestreador. La reconstrucción perspectiva con coordenadas ajustadas a la cuadrícula de 1/256 px explica **92,784 %** del desplazamiento de U efectivo y coincide con la telemetría GPU a **menos de 8×10⁻⁸** en la UV cruda; el pequeño resto se acota principalmente a precisión del rayo/baricéntricas de referencia, no a la exportación. La prueba C reutiliza los tres recibos anteriores de Eye #27 y reconstruye la posición con matriz fijada; no repite GPU para ese punto ni presupone que el problema es el color.

## D · Promedio histórico

**NO REPRODUCIBLE con los registros conservados.** El script histórico usa seis muestras Cycles y guarda el offset de cámara, la matriz y el hash de salida, pero no las seis posiciones ni sus pesos por píxel. No se inventaron offsets ni se sustituyó el promedio por otro.

## Reproducción y límites

[Datos y recibos focales](../LOGS/2026-12-08_0005D_ADENDA_07/) · [scripts e instrucciones](../CODE_SNAPSHOTS/2026-12-08_0005D_ADENDA_07/REPRODUCIR.md) · [SHA-256](../CODE_SNAPSHOTS/2026-12-08_0005D_ADENDA_07/MANIFEST.json). Quedan fuera del puente modelos, atlas, BIN/EXE/DLL, buffers completos y logs brutos. No se incorporó el shader candidato a producción ni se amplió la prueba. Para cerrar la hipótesis de empate de Metapod haría falta observación de profundidad por candidato antes del test, sin alterar profundidad ni selección del draw.
