# Adenda 02 a 0005D — Minimización de contribuciones del DrawIndexed

**Fecha:** 2026-12-08  
**Dirigido a:** Dot  
**Rama del puente:** main  
**Baseline público:** commit 0005D parcial \`f5a9323b9920c40e2d8240c41800704d5375b4fd\`  
**Alcance:** Caterpie 010 y Metapod 011 exclusivamente.  
**Prioridad:** siguiente experimento tras completar y verificar las 42 ejecuciones focales ya publicadas en 0005D.

Esta adenda amplía 0005D. No la sustituye. Si existe contradicción, esta adenda prevalece para la siguiente prueba de contribuciones de Caterpie y Metapod.

---

## 1. Encargo

La auditoría parcial 0005D completó las réplicas focales de Caterpie y Metapod. En ambos puntos, el color del draw completo no coincide con el color producido al aislar el triángulo candidato, aunque se conserva la profundidad observada y se usa el mismo shader de color dentro de la DLL de auditoría fijada.

El informe 0005D propone como siguiente experimento reducir los rangos que compiten con el candidato, manteniendo el mismo shader y la misma fuente de índices, hasta encontrar el conjunto mínimo que reproduce el RGB y la profundidad de Full.

Esta adenda convierte esa propuesta en un procedimiento controlado.

**Objetivo:** identificar qué triángulos adicionales del draw objetivo —si los hay— hacen que la muestra termine con el color de Full, o demostrar que la diferencia no se explica por la contribución de otros triángulos del draw.

No basta con encontrar triángulos que geométricamente se proyecten cerca del píxel. Hay que demostrar su contribución mediante pruebas de inclusión/exclusión que reproduzcan el resultado Full.

---

## 2. Lectura y preflight obligatorios

Antes de empezar:

1. Lee \`BRIDGE/CURRENT_CONTEXT.md\`, la instrucción 0005D y esta adenda.
2. Lee el informe parcial publicado:
   \`BRIDGE/DOT_TO_CHATGPT/REPORTS/2026-12-08_0005D_RECONCILIACION_FRAGMENTO_UV_TEXEL.md\`
3. Lee los JSON focales y de reconstrucción CPU:
   - \`LOGS/2026-12-08_0005D/Focal-010.json\`
   - \`LOGS/2026-12-08_0005D/Focal-011.json\`
   - \`LOGS/2026-12-08_0005D/PointCPU-010.json\`
   - \`LOGS/2026-12-08_0005D/PointCPU-011.json\`
4. Lee los scripts y la guía de reproducción de 0005D. No vuelvas a ejecutar la tanda completa de 42 pruebas: ya consta como estable, con tres réplicas por modo y \`needs5=false\`.
5. Verifica el estado real de los procesos y del directorio local. No detengas ni interrumpas procesos activos. Si queda alguna réplica o proceso de GPU activo, espera a que termine naturalmente antes de iniciar esta nueva prueba.
6. Verifica los hashes de las entradas locales, la DLL de auditoría de cada especie y el host. Registra cualquier diferencia respecto a los recibos publicados.
7. No presupongas que el hash del accessor GLB es un readback del buffer de índices realmente enlazado a IA. La auditoría 0005D declara expresamente que no obtuvo readback del buffer hardware.

Si los originales, el buffer de índices, los recibos o la configuración no coinciden con la línea base, detente y documenta el bloqueo. No sustituyas entradas por versiones parecidas.

---

## 3. Datos de partida: conservar exactamente estos puntos

### 3.1 Caterpie 010

- Vista: 180°.
- Píxel: \`(430,396)\`, coordenadas desde arriba a la izquierda.
- Muestra MSAA: índice 3.
- Posición física registrada: \`(430.625,396.875)\`.
- Offset: \`(+0.125,+0.375)\` píxeles.
- Draw objetivo: programa 6, material \`BodyVco01\`.
- Index count: 2088 índices, 696 triángulos.
- Candidato principal: triángulo 98, índices originales \`[104,94,83]\`, offset de índice 294.
- Control alternativo 108: no cambió Full al retirarlo y su prueba aislada no cubrió la muestra.

Resultados estables en las tres réplicas de 0005D:

| Modo | RGBA | Profundidad D32 | Cobertura |
|---|---|---:|---:|
| Full | [204,198,120,255] | 0.9951275587081909 | 255 |
| Split 98 | [204,198,120,255] | 0.9951275587081909 | 255 |
| Only 98 | [79,113,59,255] | 0.9951275587081909 | 255 |
| Cut 98 | [247,228,142,255] | 0.9953144192695618 | 255 |
| Split/Cut 108 | Igual que Full | Igual que Full | 255 |

La reconstrucción CPU de 0005D encuentra el triángulo 112 dentro de la muestra física, con profundidad aproximada 0.9953144433 y color predicho [253,235,150]. Se parece al resultado Cut 98, pero **no coincide exactamente y no demuestra que 112 sea el fragmento responsable**. Es un candidato geométrico para verificar, no una conclusión.

### 3.2 Metapod 011

- Vista: 135°.
- Píxel: \`(322,288)\`.
- Muestra MSAA: índice 2.
- Posición física registrada: \`(322.125,288.625)\`.
- Offset: \`(-0.375,+0.125)\` píxeles.
- Draw objetivo: programa 2, material \`Eye\`.
- Index count: 1038 índices, 346 triángulos.
- Candidato principal: triángulo 148, índices originales \`[86,29,27]\`, offset de índice 444.
- Control alternativo 76: la reconstrucción CPU indica \`point_model_inside=false\`; no debe tratarse como contribuyente confirmado.

Resultados estables en las tres réplicas de 0005D:

| Modo | RGBA | Profundidad D32 | Cobertura |
|---|---|---:|---:|
| Full | [211,219,197,255] | 0.9956979155540466 | 255 |
| Split 148 | [211,219,197,255] | 0.9956979155540466 | 255 |
| Only 148 | [123,150,66,255] | 0.9956979155540466 | 255 |
| Cut 148 | [181,215,118,255] | 0.9959545135498047 | 255 |
| Only 76 | [181,215,118,255] | 0.9959545135498047 | 255 |
| Cut 76 | Igual que Full | Igual que Full | 255 |

La reconstrucción CPU encuentra en el draw anterior BodySpc el triángulo 1107, índices \`[850,602,836]\`, dentro de la muestra, con profundidad aproximada 0.9959545638 y color calculado [181,215,118], coincidente con Cut 148. Esto explica el color de fondo que queda al retirar Eye 148, pero **no explica el color Full [211,219,197]**.

El resultado Only 76 no demuestra que el triángulo 76 aporte cobertura: la prueba mantiene los otros draws de la escena y el triángulo 76 no contiene la muestra según la reconstrucción CPU. Trátalo como control de rango, no como ganador.

---

## 4. Problema del método anterior y requisito de esta prueba

Los modos Split/Only/Cut de 0005D alteran los rangos efectivos de DrawIndexed. Son controles útiles, pero pueden modificar el contexto de ejecución de un draw, incluyendo la numeración de primitivas por draw u otros comportamientos dependientes del draw. Por ello, no se debe asumir que el RGB de Only/Cut equivale automáticamente al resultado que produciría el mismo draw original con algunos triángulos ausentes.

**La nueva prueba debe conservar una única llamada DrawIndexed con los mismos parámetros y posiciones de primitivas.**

### 4.1 Verificar el buffer de índices real

Antes de enmascarar:

1. Identifica el ID3D11Buffer realmente enlazado en IA para el draw objetivo.
2. Registra descriptor, formato, tamaño, offset enlazado, firstIndex, indexCount y baseVertex.
3. Comprueba los bytes del buffer real mediante el readback seguro del recurso o mediante la ruta exacta de subida que permita demostrar qué bytes se enlazaron. No llames «GPU readback» al hash de un accessor GLB.
4. Comprueba que los tripletes del triángulo candidato en el buffer real son los indicados arriba.
5. Conserva SHA-256 de los bytes originales y de la copia experimental.

Si no puedes demostrar qué buffer y qué tripletes usa el draw real, detente. No hagas la búsqueda sobre un accessor supuesto.

### 4.2 Clon experimental del index buffer

Crea una copia temporal del buffer de índices para el banco de auditoría. No modifiques el recurso original.

Para cada variante:

- Conserva formato de índice, tamaño del recurso, offset enlazado, firstIndex, indexCount y baseVertex.
- Conserva byte por byte los tres índices de cada triángulo que se quiera mantener.
- Para excluir un triángulo, reemplaza únicamente su triplete en la copia por un triplete degenerado formado por el mismo índice válido repetido tres veces.
- Mantén el número total de índices y el orden de los triángulos. No compactes ni reordenes.
- Ejecuta el mismo DrawIndexed original una sola vez para ese draw, con el mismo shader, estados, recursos, orden de draws y constantes.
- Los otros draws de la escena deben permanecer intactos.

Esta estrategia mantiene la posición ordinal de cada primitive dentro del draw y evita que una secuencia de DrawIndexed más cortos reinicie la numeración de primitivas. Comprueba que el pipeline no tenga efectos laterales de VS/GS/HS/DS, UAV o stream-output que hagan inválido el uso de triángulos degenerados. Si los hay o no puedes descartarlos, detente y documenta el bloqueo.

No cambies el shader de color, no añadas MRT y no introduzcas sondas de UV en esta fase.

### 4.3 Validación obligatoria del método de máscara

Antes de buscar contribuyentes, realiza y repite tres veces estos controles:

A. **Original:** buffer original y draw original. Debe reproducir el resultado Full de 0005D.

B. **Clon sin máscara:** copia exacta del buffer original, sin tripletes degenerados. Debe coincidir exactamente con A en RGBA, profundidad y cobertura.

C. **Solo candidato:** copia con todos los triángulos del draw objetivo degenerados salvo el candidato 98 o 148. Los otros draws de la escena permanecen intactos. Registra el resultado y compáralo con Only del ensayo 0005D.

D. **Candidato excluido:** copia con el triángulo candidato degenerado y todos los demás triángulos del draw intactos. Registra el resultado y compáralo con Cut del ensayo 0005D.

Si B no coincide exactamente con A, el método de copia no es neutral y no se puede continuar con él. Si C o D difieren de los controles Only/Cut previos, registra esa diferencia: puede demostrar que los DrawIndexed segmentados anteriores alteraban el contexto. No fuerces coincidencias.

---

## 5. Búsqueda del conjunto mínimo de contribuyentes

Realiza esta fase por separado para Caterpie y Metapod.

### 5.1 Objetivo de igualdad

El conjunto experimental debe reproducir el tuple Full de la muestra, no solo acercarse al RGB:

- RGBA exacto;
- profundidad D32 de la misma muestra;
- cobertura;
- misma cámara, posición física de muestra y estado.

Caterpie target: \`[204,198,120,255]\`, D32 \`0.9951275587081909\`, cobertura 255.

Metapod target: \`[211,219,197,255]\`, D32 \`0.9956979155540466\`, cobertura 255.

Si el color coincide pero la profundidad o cobertura no, no lo marques como reproducción de Full.

### 5.2 Delta debugging con orden original

1. Mantén siempre activo el triángulo candidato 98 o 148.
2. Considera como conjunto inicial todos los demás triángulos del draw objetivo.
3. Divide los triángulos restantes en grupos deterministas y conserva su orden original.
4. Prueba máscaras que excluyan grupos, sustituyendo sus tripletes por degenerados, sin cambiar el tamaño del buffer ni el DrawIndexed.
5. Si el tuple Full se conserva, el grupo excluido no es necesario para ese resultado en esa configuración y puede retirarse del conjunto retenido.
6. Si el tuple cambia, restaura el grupo y subdivídelo.
7. Prueba también complementos de grupo para detectar interacciones; no presupongas monotonía ni que un único triángulo sea responsable.
8. Continúa hasta obtener un conjunto 1-minimal: al retirar individualmente cualquiera de los triángulos retenidos, el tuple Full deja de reproducirse.
9. Comprueba las interacciones entre los miembros restantes. Si varios triángulos solo producen el resultado en combinación, conserva y documenta el conjunto.
10. Verifica el resultado final con tres ejecuciones independientes, y repite tres veces cada variante crítica usada para sostener la conclusión.

No es necesario probar de entrada todas las combinaciones posibles. Usa delta debugging jerárquico y registra qué subconjuntos se probaron, cuáles se conservaron y por qué. Si la búsqueda no converge o el resultado es no monótono, publica el bloqueo y las pruebas realizadas; no inventes un ganador único.

### 5.3 Shortlist geométrica

Puedes usar PointCPU-010/011 para priorizar triángulos cuyo triángulo proyectado contenga la posición física de muestra. Sin embargo:

- la proyección CPU de 0005D usa un fit redondeado y no modela por completo el snapping subpíxel ni las reglas exactas de borde del rasterizador;
- por tanto, la shortlist sirve para priorizar, no para excluir definitivamente candidatos;
- cualquier triángulo descartado por la shortlist debe poder reintroducirse si la búsqueda GPU indica que hace falta.

No declares que tri112 es responsable en Caterpie ni que tri1107 explica el RGB Full de Metapod sin demostrarlo con máscaras.

---

## 6. Diagnóstico posterior, solo cuando exista un conjunto mínimo

Cuando tengas un conjunto mínimo que reproduce Full:

1. Compara el candidato principal y cada contribuyente retenido en el mismo sample index.
2. Registra triángulo, índices, orden, material/programa, profundidad, cobertura y si pasa el depth test.
3. Comprueba si hay solapamiento real, igualdad de profundidad, escritura posterior, alpha test/clip, sample-frequency shading o una interacción entre materiales.
4. Inspecciona el bytecode/disassembly del pixel shader exacto usado en 0005D para saber si depende de SV_PrimitiveID, SV_SampleIndex, derivatives, Sample/SampleGrad, clip/discard u otros valores relevantes.
5. No atribuyas el cambio a derivadas, LOD, alpha o primitive ID sin una prueba que lo separe.
6. Solo después de identificar el conjunto mínimo se permite preparar una sonda diagnóstica separada.
7. La sonda debe superar A/B contra el Full original: mismo RGBA, D32 y cobertura en las muestras examinadas. Si no es neutra, su telemetría no puede presentarse como explicación del color original.

Si el conjunto mínimo no reproduce Full, no sigas añadiendo instrumentación indiscriminadamente. Documenta qué se ha descartado y propone el siguiente experimento mínimo.

---

## 7. Repeticiones, métricas y trazabilidad

Para cada máscara probada registra:

- especie, yaw, píxel y sample index;
- posición física exacta de la muestra;
- SHA del buffer de índices original y del clon;
- descriptor y binding de ambos recursos;
- lista exacta de triángulos retenidos y excluidos;
- para cada triángulo alterado, índice de primitive e índices originales;
- SHA de la máscara/configuración;
- firstIndex, indexCount, baseVertex y formato;
- host, DLL, shader, GLB, Blender, atlas y recursos por SHA;
- orden de los draws y todos los estados relevantes;
- RGBA, profundidad y cobertura por repetición;
- resultado de los controles A/B/C/D;
- criterio usado para mantener o retirar cada grupo.

Mantén el orden de los triángulos retenidos exactamente como en el draw original. Aleatoriza, si procede, el orden en que se ejecutan las configuraciones, no el orden interno de los triángulos.

Tres repeticiones independientes por configuración crítica. Si hay variación, amplía a cinco y documenta la causa. No promedies resultados diferentes.

---

## 8. Alcance y restricciones

- Trabajar exclusivamente con Caterpie 010 y Metapod 011.
- No repetir las 42 pruebas focales 0005D salvo que un control de validación falle y se justifique una repetición puntual.
- No realizar nuevos ensayos de Krabby en esta adenda.
- Las pruebas privadas nuevas de Krabby continúan fuera de GitHub; no publicar datos, scripts, hashes detallados ni resultados locales de Krabby.
- No modificar los originales, GLB, geometría, normales, UV, texturas ni materiales.
- No cambiar filtros, profundidad, sampler ni shader de color como solución.
- No modificar ejecutable ni DLL de producción.
- No tocar Koffing ni Ruta B.
- No integrar cambios.
- No detener ni interrumpir procesos activos.
- Los clones del index buffer y cualquier host/DLL de apoyo son exclusivamente de auditoría y deben permanecer separados de producción.
- Si hace falta cambiar el shader o introducir instrumentación que no pueda probarse neutral, detente antes de hacerlo y documenta por qué.

---

## 9. Publicación de esta adenda

Publica únicamente resultados nuevos de Caterpie y Metapod, sin sobrescribir los artefactos anteriores de 0005D.

Rutas:

- Informe: \`BRIDGE/DOT_TO_CHATGPT/REPORTS/2026-12-08_0005D_ADENDA_02_MINIMIZACION_CONTRIBUCIONES.md\`
- Logs: \`BRIDGE/DOT_TO_CHATGPT/LOGS/2026-12-08_0005D_ADENDA_02/\`
- Código y reproducción: \`BRIDGE/DOT_TO_CHATGPT/CODE_SNAPSHOTS/2026-12-08_0005D_ADENDA_02/\`

Incluye un manifiesto SHA-256 y un verificador que compruebe los archivos publicados. No subas modelos, texturas, ROMs, DLL/EXE, buffers completos ni datos que permitan reconstruir recursos protegidos.

Actualiza \`BRIDGE/CURRENT_CONTEXT.md\` después de verificar la entrega. Mantén 0005C como última auditoría completada hasta que la tanda 0005D esté formalmente cerrada. La publicación parcial 0005D no supone aprobación de Caterpie ni Metapod.

---

## 10. Criterios de aceptación

La adenda solo se considera completada cuando:

1. El control de clon sin máscara coincide con el buffer original en RGBA, profundidad y cobertura.
2. Se ha comprobado el contenido real del index buffer enlazado o se documenta un bloqueo concreto.
3. La búsqueda mantiene una sola llamada DrawIndexed con los mismos parámetros y las mismas posiciones de primitive.
4. Se identifica un conjunto mínimo de triángulos que reproduce Full, o se demuestra que la hipótesis de contribuciones del draw no explica el cambio.
5. El conjunto final supera tres repeticiones independientes y cada miembro se prueba mediante retirada individual.
6. Se explica por separado Caterpie y Metapod, sin extrapolar entre especies.
7. No se usa el RGB de una prueba instrumentada no neutra como si fuera el original.
8. No se modifica producción, originales, Koffing ni Ruta B, y no se interrumpen procesos activos.
9. Los archivos públicos de esta adenda contienen solo evidencias autorizadas de Caterpie y Metapod.
10. Se publica y verifica el commit en main, con SHA de informe, manifiesto y archivos principales.

Si no se consigue un conjunto mínimo, el resultado correcto es PARTIAL/BLOCKED con los datos que lo demuestren. No se aprueba ningún modelo por esta adenda.
