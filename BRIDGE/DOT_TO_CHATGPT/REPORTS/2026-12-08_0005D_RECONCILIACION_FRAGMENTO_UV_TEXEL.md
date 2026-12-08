# 0005D: reconciliación de fragmento, UV y texel

**Entrega parcial; ningún modelo aprobado.** Esta publicación cubre exclusivamente Caterpie (010) y Metapod (011). Baseline 0005C: 41a7d8668549d312d1f70d71905035dab78d52a2; main del puente al iniciar: 8cdfcda592548298ab4eb2906845bba30a894c4e.

## Preflight 0005B/0005C

Fuente operativa StadiumHD_Renderer_004, rama stadium-hd-audit-004, HEAD 1134f29ed80cef583707f9cbe367f70c0ddc32d5. Se conservó su estado local, incluido un directorio no rastreado preexistente. Producción contrastada antes/después: SHA-256 2c24e132a10a7a70395c6fd2412337938cdc4718d264b2b3c6992eb122c41e31. Los SHA del .blend original y GLB coinciden con la línea base verificada para cada especie. Sin cambios en producción, Koffing, Ruta B, originales ni procesos independientes. Dos DLL y colas secuenciales fuera del juego.

| Elemento | Comparación de los controles focales MRT 0005B vs Full 0005C |
|---|---|
| GLB, Blender, mapa de texturas | Los pines coinciden por especie. |
| Host, fuente, lectura de muestras | Pines y binarios diferentes. 0005B lee dos RTV adicionales; 0005C Full no. |
| DLL y fuente shader | Distintos pines. 0005B lee SV_PrimitiveID y escribe UV, triángulo, programa y diagnóstico SampleLevel/derivadas a RTV1/2. Full solo devuelve el color por muestra. |
| Estado visible | Los recibos focales conservan orden y rangos originales, matrices, SRV/filtro/dirección registrados, profundidad LESS_EQUAL, viewport/scissor y máscara de muestras. El registro no contiene todos los campos del sampler, ni el bytecode de PS ni un volcado del index buffer enlazado. |
| MSAA, resolución | 4× físico comprobado, 900×650, muestra 3 (+.125,+.375) para 010, muestra 2 (-.375,+.125) para 011. La etiqueta quality=1 de log indica niveles disponibles, no índice de calidad 1. El fixture previo comprobó índice 0. |

El cambio de color se reproduce variando solo los rangos IA bajo una sola DLL por especie y el mismo shader de color, sin RTV extra. Añadir MRT no es necesario para reproducir los dos colores y no queda aislado como causa única. El cambio de rango solo afecta al draw objetivo; los otros draws no se suprimen.

## Fragmento por muestra

Tres procesos independientes por modo, siete modos por especie; **42 ejecuciones focales**. El host registra cuatro vistas por ejecución pero solo se extraen y juzgan los dos puntos predefinidos. Se verificaron los pines, las particiones en orden de DrawIndexed, posición física de muestra y estado en los 42 recibos. Sin variación dentro de cada modo, no se activa la extensión a cinco repeticiones.

| Punto | Full y ambos Split | Candidate-only | Cut candidato | Alternativo solo y Cut alternativo |
|---|---|---|---|---|
| Caterpie, 180°, (430,396) s3, tri 98 | [204,198,120,255] / 0.9951275587 | [79,113,59,255] / misma profundidad | [247,228,142,255] / 0.9953144193 | 108 solo: fondo [19,23,31,0] / 1; quitándolo, Full no cambia |
| Metapod, 135°, (322,288) s2, tri 148 | [211,219,197,255] / 0.9956979156 | [123,150,66,255] / misma profundidad | [181,215,118,255] / 0.9959545135 | 76 solo: mismo fondo geométrico que al quitar 148; quitándolo, Full no cambia |

En ambos, Split conserva todos los índices y replica Full. El triángulo candidato es necesario para el resultado observado en Full, pero aislarlo da otro RGB a la misma profundidad, coincidente con MRT. **No se cumple la condición de atribución de un ganador único para el RGB de Full.** La numeración del pase de IDs separado no puede imponerse al color de Full.

## Reconstrucción CPU y limitaciones

- **010, tri 98:** UV efectiva predicha (0.204789, 0.231018). Los cuatro texeles y pesos del atlas están registrados. El cálculo devuelve [79,113,59], que coincide con Candidate-only y MRT, no con Full. La proyección aproximada del tri 112 lo coloca detrás del 98 a profundidad coherente con Cut, pero su RGB calculado no reproduce Cut: no queda atribuida su salida.
- **011, tri 148:** UV efectiva aproximada (0.166200, -0.793281), antes de aplicar wrap. La predicción da [122,150,65], a un nivel por canal de Candidate-only/MRT, no del Full. En la ruta de fondo, la proyección CPU encuentra BodySpc a profundidad coherente con Cut y reproduce su RGB; no lo usa como prueba de identidad del fragmento de Full.
- Se interpoló UV con peso 1/w después de proyectar esquinas, con matrices del recibo y fit redondeado en log. Los JSON incluyen el centro de píxel solo como control, no como sustituto de la muestra física. Las predicciones registran los cuatro texeles, pesos y ambas órdenes de decodificación: no capturan cuantización de rasterizador/compilador ni el texel leído directamente por el PS de Full.

**Diagnóstico abierto:** por qué cambia el color cuando el candidato comparte draw. Siguiente prueba: reducir los rangos que compiten con el candidato manteniendo el mismo shader y la misma fuente de índices, hasta hallar el conjunto mínimo que reproduce RGB y profundidad de Full. Solo después usar una sonda de UV o disassembly que preserve ese RGB, profundidad y cobertura. No justificar cambios en UV, filtro o profundidad por esta tanda.

## Evidencias y exclusiones

Los JSON incluyen resultados por réplica, SHA de entrada, matriz, formato, estados, particiones, offsets y valores. Se adjuntan los scripts propios, guía y manifiesto. No se publican ROMs, modelos, texturas, código de engine, DLL/EXE, buffers, EXR, capturas reconstruibles ni ensayos privados. La 0005C sigue siendo la última auditoría completada. **Errata histórica**: la frase «no commit ni publicación» del encabezado 0005C quedó obsoleta al publicarse esa auditoría en 41a7d8668549d312d1f70d71905035dab78d52a2; se conserva el informe original.
