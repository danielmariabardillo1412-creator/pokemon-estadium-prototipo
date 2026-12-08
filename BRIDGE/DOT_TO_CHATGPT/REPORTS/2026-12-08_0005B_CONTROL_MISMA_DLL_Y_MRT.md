# Auditoría 0005B — selección de filtro en una sola DLL y lectura focal

Alcance idéntico a 0005. Ningún cambio en el ejecutable principal, Koffing, Ruta B, recursos originales o procesos activos. Directorio local F:/Stadium03C-0005B. Sin despliegue ni aprobación visual.

## Aislamiento de Krabby

Se compiló **una sola DLL** con un selector de ensayo, no una política del importador. En Body00, se cambia conjuntamente el formato del SRV (sRGB↔UNORM) y la etapa de decodificación; no se modifican los bytes de textura. Se hicieron **tres ejecuciones base y dos experimentales**, cuatro vistas cada una, preservando SHA de DLL, shader y host, matrices e inventario de primitivas. No se recompiló entre ellas.

| Vista | Body00 base | Body00 experimental | Otras muestras repetibles | Diferencia >2 persistente fuera de Body00 |
|---|---:|---:|---:|---:|
| 0° | 84,918 % | 99,663 % | 139.783 | 0 |
| 47° | 86,173 % | 99,176 % | 127.495 | 7 |
| 135° | 91,016 % | 99,705 % | 132.539 | 17 |
| 180° | 88,719 % | 99,890 % | 140.004 | 14 |

La tabla exige coincidencia de profundidad, cobertura y RGB bit a bit dentro del grupo base y dentro del experimental antes de comparar entre grupos. Fuera de Body00 quedan **38/539.821** muestras repetibles que difieren en más de 2/255. La diferencia se redujo considerablemente respecto al contraste entre DLL distintas. No se puede decir que esas 38 sean todas regresiones de otro material: el ID proviene de un pase independiente que puede elegir otro triángulo con la misma profundidad. El máximo absoluto sigue llegando a 142/255 en esa región clasificada por el pase de IDs. **No se aprueba el candidato**: Body00 aún cae por debajo del umbral en 47° y queda por reconciliar la identidad de esas 38 muestras con la salida real del mismo draw.

## Caterpie y Metapod: test de atribución por muestra

Se probó primero un UAV focal para registrar, dentro de la invocación, UV efectiva, triángulo, salida del shader y lectura de textura. Esa escritura no garantiza identificar el color que termina en la superficie. Por ello se realizó una segunda prueba con dos render targets adicionales de 4×: uno escribe UV, triángulo y programa; el otro escribe lectura de textura, magnitudes de derivadas e índice. Ambas salidas son del mismo draw que RGB. Se compara también el RGB del draw instrumentado con el control no instrumentado; **la instrumentación no es neutra** en todos los puntos. Véase [HLSL sample frequency](https://learn.microsoft.com/en-us/windows/win32/direct3dhlsl/dx-graphics-hlsl-struct) y [restricciones MSAA de los render targets](https://learn.microsoft.com/en-us/windows/win32/api/d3d11/nf-d3d11-id3d11devicecontext-omsetrendertargets).

- **Caterpie, (430,396), 180°**: muestras 0,1,2 preservan RGB y profundidad y el triángulo del control. En muestra 3 el pase antiguo asignaba triángulo 108 y daba [204,198,120]; la salida instrumentada escribe triángulo 98 con [79,113,59], de acuerdo con Blender en ese punto. El DSV 0,9951275587081909 no cambió.
- **Metapod, (322,288), 135°**: el pase aparte asignaba triángulo 76 a las cuatro muestras; el draw instrumentado entrega [64,64,148,29], con profundidades almacenadas idénticas a las del control. La muestra 2 del draw instrumentado da [123,150,66], frente a [211,219,197] del control y [122,150,65] de Blender.
- En ambos, las UV en las ocho muestras del draw instrumentado se acercan a las de Blender; no se afirma que esas UV sean las de los fragmentos que produjeron el RGB en el control. Estos contraejemplos impiden atribuir todo el residuo a una transformación UV global o a un filtro de textura. La distinción entre triángulos cercanos/empatados y variación de evaluación bajo instrumentación sigue abierta.

Validación estructurada: cinco ejecuciones Krabby × cuatro vistas; dos controles focales × cuatro vistas por estrategia, más chequeos de identidad y de consistencia. No se modificó el umbral. Próxima acción: usar ID y color de un único draw en el binario con selector de Krabby y comprobar la lista de 38 casos sin extrapolar. Se conservan el código, pruebas y métricas; no se publican modelos, texturas ni capturas protegidas.
