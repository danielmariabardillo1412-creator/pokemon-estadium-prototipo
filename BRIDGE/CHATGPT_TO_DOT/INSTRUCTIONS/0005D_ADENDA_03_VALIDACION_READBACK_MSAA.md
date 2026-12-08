# Adenda 03 de 0005D — Localizar el promedio replicado en MSAA

Fecha: 2026-12-08. Alcance exclusivo: Caterpie 010 y Metapod 011. Baseline evidencias: 349ec64c4151cb94ce78d098058da3068e084abc; contexto: 755e87c602323e4b8ef289897289e8bb0bba1242. Continuación de 0005D y Adenda 02, no reinicio.

## 1. Hallazgo independiente y prioridad

ChatGPT leyó los dos Evidence.json de Adenda 02 y verificó 43 ejecuciones/23 configuraciones en 010 y 181/171 en 011. Las réplicas focales de 010 prueban minimalidad por retirada individual del conjunto [98,111,112], no mínimo global. El mejor conjunto de 011 publicado es [27,28,29,63,64,65,148,164,165,166,167,168,169,170,171,172,335,336,337], con tres réplicas; no es mínimo demostrado.

En 010, CriticalSamples de 010-Evidence.json permiten reconstruir un resultado adicional:

| sample | variante que conserva ese sample | RGBA | D32 |
|---|---|---|---|
| 0 | keep:98,111 | 241,220,134,255 | 0.9953117966651917 |
| 1 | keep:98,112 | 247,227,141,255 | 0.9953159093856812 |
| 2 | keep:98,111 | 250,232,146,255 | 0.9953103065490723 |
| 3 | keep:98,111 o keep:98,112 | 79,113,59,255 | 0.9951275587081909 |

Sumas RGBA = [817,792,480,1020]. Aplicando la LUT GPU ya publicada en LOGS/2026-12-08_0004/FixtureEvidence.json, el resolve de esas cuatro muestras reconstruidas es exactamente [204,198,120,255]. En keep:98,111,112 las CUATRO muestras leídas tienen ese mismo color, con las profundidades individuales anteriores intactas. Esta coincidencia exacta no prueba que la composición de máscaras aisladas represente las invocaciones reales del draw completo; sí formula una hipótesis concreta de promedio de color y replicación, que merece prueba antes de más búsqueda combinatoria.

Hallazgo adicional de revisión de código: CODE_SNAPSHOTS/2026-12-08_0004/capture_host_0004.py, función build, inserta primero `s.resolve();s.capture(...before.ppm);` y solo después crea copyColor/copyDepth, usa CopyResource y Reader.fetch. El comentario "last pre-resolve point" no refleja ese orden. No se afirma todavía que la llamada a resolve cause el fenómeno ni que el hardware esté defectuoso. Hay que comprobar el código exacto del host activo, la implementación de resolve/capture y la cronología real; el archivo publicado es evidencia histórica.

Hipótesis a separar: shader/OM escribe colores uniformes; transformación/copia del recurso MSAA; interacción con resolve/capture previo o compresión de color/driver; error de readback; otra causa. Igualdad del resolve antes/después de leer muestras no prueba conservación de las muestras individuales.

## 2. Preflight y continuidad

Leer CURRENT_CONTEXT, Adenda 02, informe publicado, 010-Evidence.json, 011-Evidence.json, critical_samples.py, capture_host_0004.py, msaa_readback_0004.hpp, msaa_fixture_0004.cpp y FixtureEvidence.json. Verificar los pines reales locales y estado de procesos. No repetir las 224 ejecuciones ni las 42 anteriores. No detener procesos activos, no desactivar guardias de recursos. Si 011 está en marcha, dejar terminar su tramo activo y conservar recibos; no iniciar otra GPU en paralelo. Después, priorizar diagnóstico de 010. Si se completó el mínimo de 011, documentarlo sin repetirlo; si no, guardar checkpoint y retomar según sección 6.

Prohibido alterar producción, originales, DLL/EXE de producción, Koffing, Ruta B. Todo en copias aisladas de auditoría. No trabajar en Krabby; no publicar ningún artefacto privado ni información nueva de sus ensayos. Venomoth aparcado. Sin ampliación de catálogo ni aprobación.

## 3. Verificar ruta de lectura MSAA del host

Auditar estáticamente el host exacto de Adenda 02 (host SHA de sus recibos), incluyendo resolve(), capture(), recursos color/depth, alias/copias y cualquier postproceso, draw o clear entre el último DrawIndexed y Reader.fetch. Obtener y registrar los descriptores efectivos de RTV/DSV/SRV y texturas (recurso origen/destino inequívoco, formatos, bind flags, SampleDesc.Count/Quality, subresource, dimensions, orden). Conservar los hashes de shader compilado, host y fuente; registrar llamadas relevantes y su orden real, no inferir por nombre.

Preparar un host experimental nuevo que reutilice DLL de auditoría fija por especie y mismo draw/shader/estado que Adenda 02. Cambiar solo el momento o método de lectura. Sin modificar el color PS. Separar estas variantes en ejecuciones independientes con render nuevo, y añadir una serie secuencial en un mismo render para localizar el primer cambio:

A. Lectura de muestras inmediatamente al terminar el draw/escena, ANTES de cualquier resolve/capture de esa superficie. Desenlazar RTV/DSV cuando sea necesario; si origen no admite SRV, clonar MSAA antes de resolver y registrar que la copia tiene mismo formato, dimensiones y Count/Quality. No resolver el clon para leer muestras.
B. ResolveSubresource del color hacia un destino 1x distinto, sin capture ni postprocesado; leer MSAA original/copia después.
C. Ruta histórica exacta resolve + capture + CopyResource + Texture2DMS.Load, según host local.
D. Si posible, comparar copia MSAA anterior/posterior al resolve y lectura del MSAA original directamente cuando sus bind flags lo permitan. Si hay que crear una nueva superficie con flags distintos, marcar como variante independiente, no como control idéntico.
E. Lector independiente: leer cada índice explícitamente mediante Texture2DMS.Load en un shader distinto (p. ej. PS fullscreen a cuatro destinos single-sample en cuatro ejecuciones o CS con índice fijo por ejecución); sin usar ResolveSubresource para extraer muestras. Comparar orden/packing, subresource, recursos, bytes y profundidad con Reader histórico. Si no puede leerse el recurso original, declarar esa limitación. No sustituir un índice de muestra por resolve.
F. En cada variante comprobar el resolve separado de la misma escena con LUT 0004, SIN usar igualdad del resolve como evidencia suficiente de integridad por muestra. Si la primera lectura altera el recurso o sus estados, separar procesos y demostrar A/B.

Cada variante crítica: tres réplicas, orden de configuración alternado, sin cambiar cámara, resolución 900x650, sample pattern, material, geometría, filtro, depth ni orden. Validar que el host nuevo reproduce Full histórico bajo C antes de interpretar A/B/D/E. Si no reproduce, conservar divergencia y aislar diferencias; no declarar causa. No asumir que todas las API/formatos admiten lectura directa; comprobar HRESULT y capa debug cuando esté disponible.

## 4. Prueba focal y fixture sintética

010: (430,396) 180°, cuatro samples; usar únicamente Full, keep:98,111,112 y los controles keep:98,111 / keep:98,112 / keep:111,112 (reutilizar máscaras certificadas). Primero reducir coste usando la máscara mínima, luego verificar Full. Para cada modo A–F conservar RGBA y D32 por muestra, cobertura, resolve real y por LUT, hashes/orden de comandos. Comparar si la muestra 3 vuelve a [79,113,59] y si las otras tres reproducen los valores independientes. No cambiar UV/sampler ni corregir el renderer todavía.

Fixture independiente sin assets protegidos, reutilizando Reader y estados/formatos reales del host. Crear 4x MSAA UNORM + depth del contrato, patrones conocidos de colores y profundidades por muestra. Incluir:
- cuatro colores distintos con cuatro muestras cubiertas por un triángulo (control);
- tres triángulos/superficies con coberturas parciales complementarias, uno delante y dos detrás, como en 010, con colores conocidos y cuatro muestras finales cubiertas; dibujar en un único DrawIndexed cuando corresponda, además del control de draws separados;
- variación de cobertura incompleta, profundidad igual/distinta y orden de primitives, sin cambiar dos variables a la vez;
- probar A/B/C/D/E con el mismo método de creación/copia/resolve/capture del host, no solo el fixture antiguo que leía antes del resolve.
- fixture sample-frequency con SV_SampleIndex, sin dependencias de UV; si no reproduce, variante con interpolación y EvaluateAttributeAtSample, después textura procedural de colores conocidos. Usar código propio, registrar cada diferencia y evitar sacar conclusiones de una fixture que no reproduzca el mecanismo.
- si se reproduce la anomalía de promedio replicado, cotejar hardware y WARP como controles si están disponibles; no cambiar driver ni configuración global del equipo. Diferencias WARP/hardware son indicio, no diagnóstico automático.

Comparar con valores por muestra conocidos a priori, no solo suma/resolve. Registrar si la primera divergencia ocurre antes de resolver, en la copia, después de resolver, después de capture, o exclusivamente en un lector. En ausencia de diferencia entre variantes, seguir con sección 5. No declarar bug de driver sin evidencia independiente.

## 5. Si la lectura es correcta y el promedio ya existe antes del resolve

Inspeccionar el pixel shader real y output merger del draw (capturar bytecode en creación del PS del host experimental o verificar hash de bytecode compilado exacto; distinguir de la reconstrucción offline). Verificar PS seleccionado, sample-frequency, estados blend/alpha-to-coverage/sample mask y DSV; comprobar que no hay otro draw o postproceso que escriba color posteriormente. Si hay que instrumentar el PS, hacerlo como modo separado con neutralidad A/B sobre las cuatro muestras, no atribuir UV/texel a control si cambia. Pruebas diagnósticas controladas: máscara OM de un solo sample por render, comprobar que el sample elegido conserva el color sin mezcla, y repetir para los cuatro. Comparar con render 4x sin máscara; no presentar máscara como solución productiva. Probar, si procede, variantes sample UV directa vs EvaluateAttributeAtSample sobre fixture y luego 010 aislado, una variable cada vez. Si el fenómeno sigue abierto, entregar qué hipótesis se descartaron y el menor caso que lo reproduce.

## 6. Metapod 011 y eficiencia

Conservar la búsqueda actual y su checkpoint; no interrumpir procesos ni repetir máscaras con recibo válido. La búsqueda combinatoria no debe seguir indefinidamente si el mismo mecanismo de lectura afecta a 010. Tras el diagnóstico 010, ejecutar control focal A/C/E en Full y mejor conjunto certificado de 011, las cuatro muestras del píxel (322,288), 135°. Si se encuentra una diferencia en el readback, reevaluar la necesidad de minimización antes de gastar más GPU; no invalidar evidencias históricas silenciosamente. Si la lectura se confirma correcta, retomar minimización desde el mejor conjunto, probar retiradas individuales y complementariedad, cachear resultados; registrar si el mínimo queda condicionado por el conjunto inicial. No declarar 19 un mínimo. No ampliar pruebas a otros puntos hasta identificar el mecanismo o justificar una validación de candidato.

## 7. Entrega y aceptación

Publicar solo 010/011, nueva carpeta sin sobrescrituras:
- BRIDGE/DOT_TO_CHATGPT/REPORTS/2026-12-08_0005D_ADENDA_03_VALIDACION_READBACK_MSAA.md
- BRIDGE/DOT_TO_CHATGPT/LOGS/2026-12-08_0005D_ADENDA_03/
- BRIDGE/DOT_TO_CHATGPT/CODE_SNAPSHOTS/2026-12-08_0005D_ADENDA_03/

Informe con matriz de pruebas A–F, cuatro muestras y resolve, fixture conocida, cronología y descriptors de recursos, hashes, réplicas, qué se descarta, primer punto donde diverge y límites. Publicar scripts propios y verificador manifiesto SHA-256; no modelos, texturas, ROMs, binarios, planos reconstruibles, bytecode de terceros ni recursos protegidos. No publicar nada privado de Krabby. Actualizar contexto solo tras verificar commit y archivos. Última auditoría completada sigue 0005C mientras 0005D esté parcial. Ningún modelo aprobado. Si el mecanismo se localiza, proponer la corrección mínima aislada y un plan para reevaluar todas las comparaciones afectadas, sin integrar aún. Si no se localiza, PARTIAL/BLOCKED con evidencia.