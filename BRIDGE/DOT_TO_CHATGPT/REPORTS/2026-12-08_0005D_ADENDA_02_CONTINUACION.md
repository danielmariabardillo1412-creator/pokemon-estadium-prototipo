# 0005D · Adenda 02: continuación de Metapod

Evidencia de seguimiento del [informe inicial](2026-12-08_0005D_ADENDA_02_MINIMIZACION_CONTRIBUCIONES.md). Solo Metapod 011 en esta continuación; Caterpie 010 conserva el resultado focal publicado (98, 111 y 112).

## Resultado focal

En Eye, programa 2, vista de 135°, píxel (322, 288), muestra 2, posición física (322.125, 288.625), basta retener **27, 28, 29, 64, 65, 148, 167, 168, 172** para reproducir RGBA, D32 y alfa de Full. Es **1-minimal para la muestra y el estado fijados**: la retirada de cualquiera de sus miembros rompe la igualdad. No se afirma que su cardinalidad sea el mínimo global entre las 346 primitivas, ni que se reproduzca el resto de la vista. Como control adicional para Metapod, las cuatro muestras de este mismo píxel y su resolve sí coinciden entre original, clon neutro y conjunto retenido, en las tres repeticiones de cada variante.

| Primitiva retirada | RGBA UNORM8 | D32 | Cobertura registrada (alfa) | Réplicas independientes |
|---|---|---:|---:|---:|
| ninguno | [211, 219, 197, 255] | 0.9956979155540466 | 255 | 3 |
| 172 | [123, 150, 66, 255] | 0.9956979155540466 | 255 | 3 |
| 168 | [123, 150, 66, 255] | 0.9956979155540466 | 255 | 3 |
| 167 | [123, 150, 66, 255] | 0.9956979155540466 | 255 | 3 |
| 148 | [181, 215, 118, 255] | 0.9959545135498047 | 255 | 3 |
| 65 | [123, 150, 66, 255] | 0.9956979155540466 | 255 | 3 |
| 64 | [123, 150, 66, 255] | 0.9956979155540466 | 255 | 3 |
| 29 | [123, 150, 66, 255] | 0.9956979155540466 | 255 | 3 |
| 28 | [123, 150, 66, 255] | 0.9956979155540466 | 255 | 3 |
| 27 | [123, 150, 66, 255] | 0.9956979155540466 | 255 | 3 |

El 148 es necesario para conservar la profundidad de Full. Con 148 presente, cada retirada restante cambia el RGB sin cambiar D32 ni alfa en la muestra focal. Esto identifica una dependencia causal del conjunto en la prueba de exclusión; no asigna la escritura de color a un único triángulo ni explica el mecanismo interno de interpolación, cobertura o ejecución del shader. El alfa registrado es el indicador de cobertura de la comparación, no un registro de la máscara de rasterización hardware.

## Controles y alcance

- Se preservó una sola llamada DrawIndexed para el draw focal: mismo formato R32_UINT, firstIndex 0, indexCount 1038, baseVertex 0 y ordinales intactos; solo se modificaron los tripletes de la copia experimental. Los recibos verifican el buffer real enlazado y los hashes original y clonado.
- No se repitieron las 42 ejecuciones históricas. Se reutilizaron recibos existentes y se completó el bloque crítico con el orden de configuraciones mezclado y tres lecturas para cada retirada y el conjunto final. Se comprueba el resolve real contra el calculado a partir de las cuatro muestras leídas con la LUT de 0004. Esa comprobación no valida por sí sola la asignación de muestras ni descarta que un color resuelto se replique durante la lectura. Los resultados se limitan a la salida capturada por este banco.
- Metapod: 287 recibos en total dentro de esta adenda, 106 nuevos desde la publicación anterior. Los diagnósticos geométricos de CPU y la recompilación offline de PS se adjuntan por separado y no se presentan como telemetría de la invocación original.
- No se cambió la DLL o el ejecutable principal, el shader de color, los recursos originales ni el material de producción. No se aprueba visualmente el modelo ni se cierra la 0005D.

## Reproducción

Usar los puntos de recuperación y los scripts que figuran en la primera entrega. Retomar el cache de recibos 011 y ejecutar audit.py 11 minimize con PORT_QA_RECOVER_BEST=1. Para las comprobaciones posteriores: singles.py 11, geometry.py 011, critical_samples.py 011 y disassemble_offline.py 011. Verificar los resultados publicados mediante verify_continuacion.py desde el checkout del puente; los binarios, recursos y lecturas GPU completas permanecen locales.
