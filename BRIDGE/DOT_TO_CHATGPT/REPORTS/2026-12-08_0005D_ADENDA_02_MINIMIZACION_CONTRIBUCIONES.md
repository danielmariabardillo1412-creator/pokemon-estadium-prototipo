# Adenda 02 de 0005D: contribuciones en un único DrawIndexed

Alcance exclusivo: Caterpie 010 y Metapod 011. Base pública f5a9323b9920c40e2d8240c41800704d5375b4fd; instrucciones leídas de main, 1915b4d. No se repitieron las 42 ejecuciones de la entrega anterior. Ningún modelo aprobado ni cambio de producción.

## Método y protección

Banco aislado, misma cámara, patrones y puntos focales que 0005D: (430.625,396.875) a 180° en 010 y (322.125,288.625) a 135° en 011, coordenadas físicas desde arriba a la izquierda. Se verificaron los hash del GLB, Blender, host y DLL históricos, el shader y atlas de la compilación nueva, y la identidad de la fuente de la DLL fuera de la zona de control del buffer. El hook no modifica el shader ni añade MRT.

Datos de IA verificados consultando el recurso realmente ligado, no deducidos del índice GLB. Readback mediante staging del original y del recurso usado, con comparación de bytes al clonar. R32_UINT, TRIANGLELIST, offset 0, firstIndex 0, baseVertex 0, 2088/1038 índices según especie. Buffers immutable de 8352/4152 bytes, flags INDEX_BUFFER, sin flags CPU ni misc. Sin GS, HS, DS, stream output, UAV ni destinos de color adicionales en el draw objetivo. Para cada máscara se conservó el triplete exacto de las primitivas activas; las restantes quedaron degeneradas con su primer índice por triplicado. Una única llamada, mismos parámetros y posiciones ordinales. Los draws ajenos a la prueba permanecieron intactos.

En A (original) y B (clon idéntico), las tres réplicas por especie reprodujeron exactamente RGBA, D32 y alfa de cobertura de Full. C (solo candidato) y D (sin candidato) conservaron también sus tuplas históricas Only/Cut. Esto descarta que partir DrawIndexed sea una condición necesaria del cambio de color, **no** identifica todavía la etapa interna que lo produce.

La guardia de RAM detuvo temporalmente pruebas nuevas sin cerrar aplicaciones ni alterar el banco. Al reanudar, solo se ejecutaron máscaras o réplicas sin recibo válido. Producción, originales, Koffing, Ruta B y otros procesos siguieron intactos.


## 010 Caterpie: mínimo por retirada individual confirmado

Resultado focal: **98 + 111 + 112** reproduce [204,198,120,255] / D32 0.9951275587081909 / cobertura 255 en tres réplicas independientes. Cada retirada cambia el resultado en sus tres réplicas:

| Primitivas retenidas | RGBA | D32 | Cobertura |
|---|---|---:|---:|
| 98, 111, 112 | [204,198,120,255] | 0.9951275587081909 | 255 |
| 98, 112 | [79,113,59,255] | 0.9951275587081909 | 255 |
| 98, 111 | [79,113,59,255] | 0.9951275587081909 | 255 |
| 111, 112 | [247,228,142,255] | 0.9953144192695618 | 255 |

El 98 conserva la profundidad del resultado completo; 111 y 112 son contribuyentes cuya presencia conjunta cambia el color aunque esa profundidad no se mueva. El 111 aislado no cubre la muestra focal y el 112 aislado escribe a la profundidad de fondo. Por tanto no se ha demostrado que 111 o 112 reemplacen al 98 como ganador geométrico, ni que un solo triángulo explique el RGB final. Se probó 98+112 como primer candidato y no basta. 1-minimal para la muestra y configuración dadas no significa mínimo global ni equivalencia visual: las otras muestras del mismo píxel difieren de Full cuando solo quedan estos tres triángulos. No se atribuye el mecanismo a un filtro, un empate o un LOD a partir de este resultado.

La recompilación offline de los literales del PS histórico mostró SV_SampleIndex, dos eval_sample_index, instrucciones de muestreo y ramas discard, sin declaración de SV_PrimitiveID ni instrucción sample_d/derivadas explícitas. No es un readback del objeto GPU ni demuestra qué camino concreto ejecutó una invocación. En el control adicional, el resolve de hardware de las cuatro muestras del píxel coincide con el calculado usando la LUT de 0004; la variación de RGB focal de los conjuntos críticos no es solo una presentación del número de muestra en el informe.


010: 43 ejecuciones nuevas con recibos, 23 máscaras/configuraciones distintas.


011: 181 ejecuciones nuevas con recibos, 171 máscaras/configuraciones distintas.


## 011 Metapod

**Parcial.** El menor conjunto observado que conserva la tupla focal tiene 19 primitivas (se conserva su lista en los datos), con 3 lecturas exactas disponibles. No se ha certificado minimalidad por retirada individual ni identificado un ganador único. El banco verificó los controles, el candidato aislado sigue devolviendo [123,150,66,255] a igual D32 y varios subconjuntos, incluidas las listas de prioridad de 4 y 10 candidatos calculadas a partir de las muestras y sus alrededores, tampoco reproducen Full. El techo de máscaras por pasada y la exploración no exhaustiva impiden darlo por resuelto; no demuestra que todos los índices del conjunto sean necesarios.

Siguiente ensayo mínimo: retomar desde el conjunto conservado, comparar grupos de exclusión más finos y complementarios con el mismo buffer clonado, y reproducir cada retirada antes de adjudicar el RGB. No modificar el shader ni asumir que la shortlist de CPU agota el caso.


## Evidencias verificables
Dos archivos de evidencias numéricas incluyen el descriptor y los SHA de IA, tuplas, coordenadas, máscaras, decisiones, controles y réplicas; las listas de ordinales y hashes nunca contienen el buffer original reconstruible. Se añaden scripts, reproducción y manifiesto SHA-256. No se publican ROMs, modelos, texturas, binarios, capturas, GPU readbacks enteros ni trabajos privados ajenos a 010/011. La 0005C sigue siendo la última auditoría completada.
