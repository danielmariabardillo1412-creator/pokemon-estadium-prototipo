# Instrucción 0003 — Validación separada de silueta, cámara y materiales

**Fecha:** 2026-12-07  
**Dirigido a:** Dot  
**Repositorio puente:** danielmariabardillo1412-creator/pokemon-estadium-prototipo  
**Rama obligatoria:** main  
**Commit base verificado al redactar esta instrucción:** cb3e3305762dd1f0f9a9b42fef67021aadbb10fb  
**Proyecto activo:** StadiumLab, fuera del repositorio puente.  
**Alcance de esta instrucción:** Caterpie (DEX 010), Metapod (DEX 011) y Krabby (DEX 098).

---

## 0. Objetivo y límites

Continuar la auditoría GPU de Stadium 1 HD separando de forma concluyente cuatro fuentes de discrepancia:

1. Geometría y silueta.
2. Cámara, proyección, transformaciones y clipping.
3. Alpha, visibilidad y cobertura.
4. Materiales, UV, texturas y conversión de color.

El encuadre de Caterpie, Metapod y Krabby ya produce capturas completas en el host DX11 experimental. Sin embargo, las comparativas todavía no alcanzan los umbrales provisionales de silueta y color. Esta instrucción no autoriza a dar por aprobados los tres modelos ni a extender los resultados al resto del catálogo.

**No se debe retocar ningún modelo, textura, UV, esqueleto o animación para hacer coincidir las capturas.** Primero hay que identificar la causa medible. Si una prueba demuestra un defecto del renderer o del comparador, corrige ese componente en el entorno aislado y vuelve a medir. Si no se puede atribuir la discrepancia con certeza, documenta el bloqueo en vez de aplicar un parche especulativo.

### Fuera de alcance

- No iniciar Stadium 2 ni otro port.
- No cambiar de motor.
- No integrar el renderer experimental en el ejecutable principal.
- No modificar la Ruta B de Koffing ni sus materiales.
- No añadir nodos nuevos al intérprete de materiales en esta fase.
- No iniciar la validación masiva de los 150/151 Pokémon.
- No cambiar iluminación, reflejos, HDRI, BRDF, exposición, gamma, texturas ni paletas para ocultar diferencias.
- No publicar modelos, texturas, archivos BLEND, GLB de terceros, ROMs, binarios ni capturas que incluyan recursos protegidos.

La meta sigue siendo Stadium 1 con sus 151 Pokémon. Esta tanda solo utiliza tres controles para cerrar la metodología antes de ampliarla.

---

## 1. Lectura obligatoria y sincronización

Sincroniza primero el repositorio puente desde main. Si main ha avanzado respecto de cb3e330, registra el SHA nuevo, lee el diff y conserva todos los cambios posteriores. No fuerces el repositorio hacia atrás ni sobrescribas trabajo de otra sesión.

Lee, como mínimo y en este orden:

1. README.md
2. BRIDGE/README.md
3. BRIDGE/CURRENT_CONTEXT.md
4. BRIDGE/CHATGPT_TO_DOT/INSTRUCTIONS/0001_INICIO_DOT.md
5. BRIDGE/CHATGPT_TO_DOT/INSTRUCTIONS/0002_AUDITORIA_03C_Y_SIGUIENTE_FASE.md
6. Este documento.
7. BRIDGE/DOT_TO_CHATGPT/REPORTS/2026-12-07_0002_E_GPU.md
8. BRIDGE/DOT_TO_CHATGPT/REPORTS/2026-12-07_0002_A_TRAZABILIDAD.md
9. BRIDGE/DOT_TO_CHATGPT/REPORTS/2026-12-07_0002_B_SALIDA_ACTIVA.md
10. BRIDGE/DOT_TO_CHATGPT/REPORTS/2026-12-07_0002_CD_UV_Y_PILOTO.md
11. BRIDGE/DOT_TO_CHATGPT/CODE_SNAPSHOTS/2026-12-07_0002_E/MANIFEST.json
12. Los cuatro scripts de CODE_SNAPSHOTS/2026-12-07_0002_E:
    - fit_draw_probe.py
    - matched_fitted_camera.py
    - render_fitted_reference_blender.py
    - score_fitted_views.py
13. Los tres JSON de métricas:
    - LOGS/2026-12-07_0002_E/010-Metrics.json
    - LOGS/2026-12-07_0002_E/011-Metrics.json
    - LOGS/2026-12-07_0002_E/098-Metrics.json
14. Los recibos, logs y fuentes locales exactos utilizados para generar esas métricas.

El repositorio puente es documentación y material de revisión, no el código activo del juego. No reconstruyas el prototipo antiguo ni conviertas el puente en el proyecto de StadiumLab.

---

## 2. Estado de partida: evidencia que no debe reinterpretarse

La entrega publicada en cb3e330 comunica:

- Caterpie, Metapod y Krabby completos en cuatro vistas del banco DX11.
- Cuatro ángulos: 0, 47, 135 y 180 grados.
- Resolución: 900 × 650.
- Pose de reposo/bind pose.
- 24 capturas DX11 A/B del portador y 12 referencias Blender.
- 48 eventos DrawIndexed registrados en el lado B, en total entre los tres Pokémon.
- 57 pruebas automatizadas superadas.
- Ninguno de los tres modelos aprobado visualmente.

### 2.1 Interpretación correcta de las 48 llamadas

El informe GPU desglosa las llamadas DrawIndexed del candidato B en las cuatro vistas:

| Pokémon | DEX | DrawIndexed registrados en las cuatro vistas |
|---|---:|---:|
| Caterpie | 010 | 24 |
| Metapod | 011 | 8 |
| Krabby | 098 | 16 |
| **Total** | | **48** |

Por tanto, 48 es el total de eventos registrados para los tres modelos en las cuatro vistas. **No son 48 llamadas por Pokémon ni 48 por primitiva.** No repitas una formulación ambigua. Reconstruye y comunica el número real por vista, primitiva y material.

El informe registra también los márgenes mínimos de encuadre:
- Caterpie: 12,9 %.
- Metapod: 20,5 %.
- Krabby: 23,1 %.

Los tres superan el margen mínimo propuesto del 3 %. Esto acredita el encuadre de esas capturas, no la equivalencia geométrica ni visual.

### 2.2 Métricas actuales

| Pokémon | IoU de silueta observado | Interior con diferencia máxima ≤2/255 |
|---|---:|---:|
| Caterpie | 0,98959–0,99113 | 91,29–97,17 % |
| Metapod | 0,99249–0,99443 | 93,21–97,20 % |
| Krabby | 0,98067–0,98259 | 96,02–98,21 % |

Los valores no alcanzan los objetivos provisionales IoU ≥0,995 e interior ≥99,5 %. No cambies esos objetivos después de ver el resultado. Si se demuestra que un componente del error procede de rasterización, informa por separado el valor estricto y el valor con tolerancia de borde; no conviertas una métrica tolerante en una aprobación automática.

### 2.3 Estado de las fases anteriores

Conserva las distinciones del informe 0002-E:

- A: PARTIAL. La conciliación histórica está explicada, pero los recibos históricos no equivalen a llamadas de dibujo por material acreditadas.
- B: PASS únicamente para el candidato aislado de selección de salida; no integrado en el programa activo.
- C: PARTIAL. Hay cobertura de transporte UV demostrada en diez controles, no en todo el catálogo ni en todas las poses.
- D: PARTIAL. La clausura transitiva del host todavía no está cerrada.
- E: PARTIAL. El encuadre y las capturas GPU ya funcionan para estos tres controles; la equivalencia de silueta y color sigue pendiente.
- F: BLOCKED. No ampliar todavía el soporte de los subgrafos restantes.

No conviertas el recuento histórico 599/677 en una métrica de dibujo o de aprobación visual.

---

## 3. Defectos concretos que debes auditar antes de añadir más pruebas

He revisado los scripts publicados en 0002-E. Hay tres limitaciones concretas que deben resolverse o descartarse con evidencia.

### 3.1 La cámara solo compara directamente la primera matriz

En matched_fitted_camera.py:

- Se lee una única matriz DX11 del log mediante una expresión que exige exactamente una coincidencia.
- Se compara esa matriz con la matriz calculada para el primer fotograma.
- El error se guarda como camera_first_matrix_max_error.
- Para los fotogramas siguientes se calcula una matriz nueva a partir del yaw, pero no se compara contra una matriz DX11 observada para ese fotograma.

Por tanto, el resultado actual no demuestra que las cuatro matrices utilizadas por DX11 sean las mismas que las cuatro cámaras Blender. Debes instrumentar y comparar las cuatro matrices reales.

### 3.2 La comprobación de draw events no prueba aún la cobertura exacta por fotograma

En fit_draw_probe.py:

- Se comprueba que el número de ticks distintos coincide con el número de capturas.
- Cada evento se contrasta con una primitiva válida del GLB.
- La validación del program ID solo se hace cuando su valor es truthy.

Eso no demuestra por sí solo que cada captura tenga exactamente todas las primitivas esperadas, sin duplicados ni ausencias. Tampoco basta con que una primitiva del mismo material tenga un program ID válido si otra llamada de ese material llega con program ID cero.

Debes comprobar el conjunto esperado frente al conjunto real por cada fotograma y cada vista.

### 3.3 La máscara DX11 depende del color exacto del fondo

En score_fitted_views.py:

- DX11 identifica el fondo comparando cada píxel RGB con BG = (19, 23, 31).
- Blender identifica el modelo con alpha >127.
- La métrica es descrita correctamente como aproximada.

La detección por igualdad exacta del RGB de fondo puede clasificar mal un píxel real del modelo si coincide con el color de borrado, o si un proceso de color/resolve lo modifica. No debe ser la máscara definitiva para certificar silueta.

Sustituye esa inferencia por una máscara diagnóstica explícita, con contrato de captura y formato comprobado. No presupongas que cualquier formato de render target es compatible: comprueba la capacidad real del dispositivo DX11 y registra el formato elegido.

---

# FASE 1 — Preflight, baseline e instrumentación exacta

## 4. Protección del entorno

Antes de tocar StadiumLab:

1. Confirma la ruta local real, que en la documentación anterior aparece como F:/StadionLab/StadiumHD_Renderer_004.
2. Registra rama, commit, git status, cambios sin commit y hashes de los binarios que intervienen.
3. Identifica los procesos de StadiumLab, editor, Blender, compilador y validadores activos.
4. No detengas, reinicies, suspendas ni reemplaces ningún proceso.
5. No uses reset --hard, clean -fd ni operaciones destructivas.
6. No sobrescribas archivos que esté utilizando un proceso activo.
7. Prepara los cambios en el directorio aislado de auditoría o en una copia/worktree no destructiva.
8. No recompiles ni sustituyas el ejecutable principal.
9. Conserva los originales Blender, GLB, texturas, animaciones y esqueletos.
10. Comprueba los SHA-256 antes y después de cada prueba para demostrar que no hubo modificaciones.

Si no puedes aislar una operación, detente en esa operación y documenta el bloqueo.

## 5. Contrato de cámara por fotograma

Instrumenta el host DX11 para guardar la matriz realmente utilizada en el momento de dibujar cada captura. No reconstruyas la matriz a partir del yaw y la presentes como observada.

Por cada especie, lado de captura y vista, registra:

- ID de especie y nombre del modelo.
- Nombre único de la captura.
- Tick/frame exacto y timestamp de captura.
- Yaw solicitado y yaw realmente aplicado.
- Matriz de modelo/world.
- Matriz de view.
- Matriz de projection.
- Matriz view-projection final que llega al shader.
- Orden de almacenamiento y convención de multiplicación.
- Sistema de coordenadas y handedness.
- Rango de profundidad NDC utilizado.
- FOV, aspect ratio, near y far.
- Viewport y scissor efectivos.
- Resolución real del render target.
- Jitter temporal, si existe.
- Política de MSAA/antialiasing y resolve.
- Pose, clip y tiempo de animación.
- Hash de configuración, host, DLL y fuente.

La captura del contrato debe producirse en el mismo punto del pipeline donde se enlaza la matriz al shader, no antes de una transformación posterior.

### 5.1 Referencia Blender

Para cada una de las cuatro vistas registra también las matrices efectivas de Blender:

- camera.matrix_world;
- view matrix;
- projection matrix calculada para la resolución y el sensor usados;
- near/far;
- FOV y aspect ratio;
- transformación de modelo;
- pose y frame;
- resolución y pixel aspect.

Si Blender y DX11 utilizan convenciones distintas, documenta la conversión exacta. No compares matrices de espacios diferentes ni ocultes la conversión dentro de un número de error.

### 5.2 Comparación obligatoria

El comparador debe:

1. Exigir cuatro registros DX11 reales y cuatro registros Blender por especie.
2. Emparejarlos por etiqueta de captura, yaw y tick/frame.
3. Rechazar etiquetas duplicadas, vistas ausentes o registros que no correspondan.
4. Comparar las cuatro matrices, no solo la primera.
5. Comparar además la proyección en pantalla de un conjunto determinista de puntos de referencia de la geometría.
6. Registrar error máximo por elemento de matriz y error máximo en píxeles.
7. Registrar los puntos que más se desvían y sus coordenadas en ambos lados.

Conserva el límite histórico de 0,004 como referencia de comparación matricial cuando las matrices estén normalizadas al mismo convenio, pero no lo uses como única prueba. Objetivo de comprobación en pantalla: desviación máxima ≤0,5 píxeles para los puntos de referencia, si la correspondencia geométrica permite esa medición. Si no es posible comparar un punto, explica por qué y no lo inventes.

No aceptes que el comparador calcule las matrices de las vistas 2, 3 y 4 y luego las dé por verificadas sin confrontarlas con valores capturados de DX11.

---

# FASE 2 — Cobertura real de primitivas y llamadas de dibujo

## 6. Inventario esperado por captura

Genera, a partir del GLB, de la escena y del contrato de visibilidad de Blender, el conjunto esperado de primitivas visibles para cada una de las cuatro vistas.

Cada elemento esperado debe incluir, como mínimo:

- node index;
- mesh index;
- primitive index;
- material index y nombre;
- modo de primitiva;
- accessor de índices o vértices;
- número esperado de índices/vértices;
- estado de visibilidad de la fuente;
- motivo de inclusión o exclusión.

No des por supuesto que todos los nodos de una malla se instancian una sola vez. Si una malla se instancia varias veces, conserva cada instancia de nodo.

## 7. Inventario real de DX11

Para cada llamada real de DX11 registra:

- etiqueta de captura;
- tick/frame;
- node, mesh y primitive de origen;
- material;
- program ID;
- tipo de llamada (DrawIndexed o Draw);
- cantidad enviada;
- estado de índice/base vertex;
- hash de la DLL y del host;
- estado de depth, culling y blend relevante para la llamada.

Compara el conjunto esperado y el real por captura:

- primitiva esperada ausente;
- primitiva inesperada;
- llamada duplicada;
- material distinto;
- program ID cero o no reconocido;
- count distinto del accessor esperado;
- llamada Draw cuando se esperaba DrawIndexed, o viceversa;
- primitiva omitida por visibilidad;
- instancia de nodo no dibujada.

Para cada excepción debe existir una causa explícita. No basta con que el total de DrawIndexed coincida.

Comprueba que todos los materiales esperados tienen el programa correcto en cada llamada. Un program ID cero debe fallar la validación, no quedar fuera del filtro.

Comprueba también la relación entre tick, etiqueta PNG y yaw. Cada vista debe tener su propio conjunto completo de eventos. Un conjunto de cuatro ticks distintos no prueba que cada uno corresponda a la captura correcta.

Documenta qué representan exactamente los lados A y B de FitDrawEvidence.json. No confundas esos lados del banco de pruebas con el nombre histórico de la Ruta B de materiales.

### Criterio de aceptación de Fase 2

Para cada una de las cuatro vistas de cada especie:

- el conjunto de primitivas reales coincide con el esperado;
- no hay ausencias ni duplicados sin explicación;
- cada llamada tiene material y programa identificados;
- los counts corresponden a los datos del GLB;
- cada llamada queda ligada a un frame/captura verificable.

Si no se cumple, la especie queda en PARTIAL o BLOCKED. No se aprueba por el número total de llamadas.

---

# FASE 3 — Pase de silueta independiente de los materiales

## 8. Máscara geométrica explícita

Crea un pase de diagnóstico que dibuje la geometría con un color constante y sin depender del Base Color, mapas de color, normales, iluminación, reflejos o shaders de materiales originales.

Debe conservar exactamente:

- geometría original;
- transformaciones de objeto y nodo;
- pose;
- visibilidad de render de la fuente;
- clipping;
- depth test y depth write definidos para el pase;
- back-face culling y winding;
- cámara y proyección verificadas;
- viewport y resolución.

El override solo debe cambiar la salida diagnóstica del pixel shader. No debe sustituir la ruta de transformaciones de vértices, skinning o instanciación que esté usando la geometría.

Utiliza un render target explícito para la máscara. Comprueba que el formato elegido soporta el uso requerido en el dispositivo DX11. Registra formato, sample count, resolve, alpha y hash del recurso. La máscara no puede depender de comparar el RGB del modelo con el RGB del clear color.

Genera la máscara equivalente desde Blender con la misma geometría, visibilidad, cámara, pose, resolución y reglas de rasterización documentadas.

## 9. Separar geometría de alpha

No conviertas todos los materiales a opacos sin documentarlo. Antes del pase, clasifica cada material y primitiva como:

- opaco;
- alpha mask/cutout;
- alpha blend/transparente;
- oculto para render;
- otro modo no soportado o ambiguo.

Genera y compara por separado:

1. **Máscara geométrica:** geometría visible sin depender del color del material. Sirve para localizar diferencias de malla, transformación, cámara y clipping.
2. **Máscara de cobertura/alpha:** conserva la semántica de recorte y transparencia que realmente afecte a la silueta visible.
3. **Máscara de ID de material/primitiva:** cuando sea viable, codifica cada material o primitiva con un ID para descubrir asignaciones o llamadas equivocadas.

En materiales alpha mask, conserva el canal, la UV, el sampler y el cutoff real. No sustituyas un alpha variable por un umbral inventado.

En materiales alpha blend, no los trates como geometría opaca para declarar equivalencia. Informa su cobertura/transmitancia por separado y marca como no comparable cualquier caso cuya semántica no se reproduzca en ambos lados.

Si no puedes implementar una categoría con fidelidad, no la omitas: déjala como exclusión explícita y explica su impacto en el resultado.

## 10. Rasterización y bordes

Registra en Blender y DX11:

- resolución efectiva;
- sample count;
- MSAA;
- supersampling, si se utiliza;
- filtro de resolve/downsample;
- antialiasing;
- pixel aspect;
- formato de máscara;
- criterio de conversión a máscara binaria.

Si ambos pipelines no pueden producir exactamente la misma cobertura de borde, conserva dos métricas:

- IoU binario estricto, sin tolerancia;
- IoU con banda de tolerancia de borde de un píxel, identificado expresamente como métrica secundaria.

No sustituyas el IoU estricto por el tolerante. No cambies el umbral después de ver los resultados.

### Métricas de silueta obligatorias

Por especie y por cada uno de los cuatro ángulos:

- píxeles de máscara Blender;
- píxeles de máscara DX11;
- bounding box de ambos;
- márgenes normalizados;
- porcentaje de encuadre;
- IoU estricto;
- IoU con tolerancia de borde, si se calcula;
- píxeles que solo aparecen en Blender;
- píxeles que solo aparecen en DX11;
- componentes desconectados;
- diferencias por borde;
- resultado de clipping;
- error de proyección en píxeles.

Conserva el margen mínimo del 3 % del viewport como requisito de encuadre. Mantén IoU ≥0,995 como objetivo inicial de equivalencia geométrica. Si no se alcanza, no apruebes el modelo.

---

# FASE 4 — Pase de color plano y materiales sin iluminación

## 11. Pase Base Color sin iluminación

Solo después de disponer de máscaras geométricas válidas, genera un pase que utilice:

- Base Color original;
- texturas originales;
- UV y transformaciones UV originales;
- selección de salida de Blender ya auditada para el perfil;
- alpha original;
- asignación de material por primitiva.

Debe excluir la iluminación, HDRI, reflejos, especular, normales y efectos de postprocesado que no formen parte del Base Color que se está comparando.

No repintes texturas ni sustituyas colores. No alteres los materiales originales para facilitar el pase. Haz cualquier override en un entorno temporal y no destructivo.

### 11.1 Espacio de color

Registra explícitamente:

- formato de cada textura;
- si la textura se interpreta como sRGB o lineal;
- conversión de lectura de SRV;
- espacio de salida del shader;
- formato del render target;
- conversión de escritura;
- view transform de Blender;
- exposición y gamma;
- dither y postprocesado.

Usa el perfil Standard, exposición 0 y gamma 1 que aparece en el baseline, salvo que se demuestre que el lado DX11 usa otra transformación. En ese caso, documenta la diferencia y crea una prueba sintética de swatches antes de comparar Pokémon.

No apliques una corrección gamma o de saturación por tanteo. La prueba debe localizar exactamente en qué paso cambia el valor.

### 11.2 Métricas de color

Por cada vista registra:

- porcentaje de píxeles interiores con diferencia máxima por canal ≤2/255;
- MAE por canal;
- máximo error por canal;
- percentiles 50, 90, 95 y 99;
- error por material;
- error por textura;
- error por región;
- alpha y cobertura por separado.

Excluye bordes únicamente con una erosión idéntica y documentada de las máscaras comunes. Conserva también las métricas sin erosión. Informa del número de píxeles que se han excluido y del radio exacto.

Mantén el objetivo provisional de ≥99,5 % de píxeles interiores dentro de 2/255. No es una aprobación universal de todos los materiales; es un umbral inicial para estos pases neutros.

---

# FASE 5 — Atribución de las diferencias y correcciones

## 12. Clasifica cada discrepancia antes de corregir

Cada error debe terminar asignado a una categoría con evidencia:

| Categoría | Evidencia que la confirma |
|---|---|
| Geometría | La máscara geométrica difiere con cámara y transformaciones verificadas |
| Cámara/proyección | Matrices observadas o proyección de puntos difieren |
| Transformación | La matriz de modelo/nodo o el origen aplicado difiere |
| Visibilidad | Objetos o primitivas no coinciden entre fuente y GLB |
| Alpha/cutout | La máscara geométrica coincide, pero la cobertura alpha no |
| Rasterización | El error se concentra en la banda de borde y cambia con el sample/resolve |
| Asignación de material | El pase de ID de material/primitiva no coincide |
| UV/sampler | La geometría coincide y el muestreo de textura difiere |
| Grafo/material | El valor Base Color o la expresión del shader difiere |
| Colorimetría | Los valores difieren por conversión sRGB/lineal o formato |
| No atribuido | No hay prueba suficiente; se mantiene bloqueado |

No atribuyas a UV una diferencia que todavía puede ser de cámara, alpha o espacio de color. No atribuyas a geometría un error que desaparece al igualar matrices.

## 13. Reglas para aplicar correcciones

- No modificar la fuente Blender.
- No modificar geometría ni UV para maquillar el comparador.
- No cambiar materiales de producción.
- No cambiar iluminación.
- No cambiar umbrales para obtener un PASS.
- No combinar en un mismo parche instrumentación, cámara, máscara, alpha y colorimetría.
- Cada corrección debe tener una prueba que falle antes y pase después.
- Repite los tres controles tras cada cambio común.
- Conserva el baseline anterior para una comparación A/B.
- Si el problema es del comparador, corrige el comparador y demuestra que no altera las imágenes de entrada.
- Si el problema es del renderer, prepara el cambio únicamente en el host/DLL experimental.
- No integres nada en el ejecutable principal sin una autorización posterior explícita.

---

# FASE 6 — Pruebas automatizadas obligatorias

## 14. Matrices y cámara

Añade pruebas sintéticas para:

1. Cuatro matrices DX11 presentes y válidas.
2. Falta la matriz de una vista.
3. Matriz duplicada para la misma etiqueta.
4. Yaw de la matriz no coincide con la etiqueta.
5. Tick de captura no coincide con el tick de dibujo.
6. Diferencia de orden row-major/column-major detectada.
7. Conversión de handedness documentada.
8. Diferencia de FOV/aspect detectada.
9. Diferencia de near/far detectada.
10. Punto de referencia con desviación superior al límite.
11. Matrices calculadas sin matrices DX11 observadas: debe fallar.
12. Las cuatro vistas pasan por separado; no basta con que pase la primera.

## 15. Draw calls y primitivas

Añade pruebas para:

1. Inventario completo y llamadas coincidentes.
2. Primitiva esperada ausente.
3. Primitiva inesperada.
4. Llamada duplicada.
5. Material equivocado.
6. Program ID cero.
7. Program ID que no corresponde al material.
8. Count de índices incorrecto.
9. Draw frente a DrawIndexed incompatible.
10. Instancia de nodo omitida.
11. Primitiva oculta por visibilidad correctamente excluida.
12. Captura que tiene cuatro ticks pero una vista carece de llamadas.
13. Evento de dibujo no asociado a una etiqueta de captura.
14. Varias primitivas con el mismo material sin deduplicarlas incorrectamente.

## 16. Máscaras y color

Añade pruebas para:

1. Píxel del modelo que tiene exactamente el color del antiguo clear color: no debe desaparecer de la máscara.
2. Fondo modificado por resolve: no debe crear falsos píxeles de geometría.
3. Render target de máscara no soportado por el dispositivo: fallo explícito.
4. Máscara geométrica sin textura ni iluminación.
5. Alpha mask conserva su cutoff.
6. Alpha blend no se contabiliza como opaco.
7. Objeto hide_render se excluye de ambos lados.
8. Material ID incorrecto detectado.
9. Conversión sRGB/lineal probada con swatches conocidos.
10. Erosión de borde idéntica en ambas máscaras.
11. IoU estricto y tolerante reportados por separado.
12. Captura vacía con exit code 0: fallo.
13. PNG truncado o dimensiones incorrectas: fallo.
14. Hash de fuente cambia durante el render: fallo.
15. Las imágenes de entrada permanecen inalteradas tras calcular las métricas.

Ejecuta también la suite de regresión existente. El baseline publicado comunica 57 pruebas automatizadas superadas. Informa qué conjunto se ha ejecutado, cuántas pruebas contiene y cuántas pasan; no presentes las pruebas sintéticas como pruebas GPU.

---

# FASE 7 — Criterios de aceptación por especie

## 17. Caterpie, Metapod y Krabby

Una especie solo puede pasar a **APROBACIÓN TÉCNICA DE SILUETA** si:

- produce cuatro capturas DX11 no vacías;
- produce cuatro referencias Blender válidas;
- las cuatro cámaras están observadas y verificadas;
- el inventario de primitivas coincide en las cuatro vistas;
- no hay program IDs cero ni llamadas sin procedencia;
- el margen de encuadre es ≥3 % en todos los lados;
- IoU estricto de silueta ≥0,995 en las cuatro vistas;
- las diferencias de alpha/cobertura están resueltas o declaradas por separado.

Una especie solo puede pasar a **APROBACIÓN TÉCNICA DE BASE COLOR** si, además:

- el pase Base Color utiliza la salida Blender correcta;
- las UV, samplers y asignaciones por primitiva están trazados;
- ≥99,5 % de los píxeles interiores tienen diferencia máxima ≤2/255, como objetivo provisional;
- no existen diferencias sin atribuir que afecten a ojos, pupilas, manchas, patrones o zonas visibles.

No uses el término «modelo aprobado» si solo ha pasado una de estas etapas. Separa:

- encuadre aprobado;
- dibujo DX11 acreditado;
- silueta técnicamente aprobada;
- alpha/cobertura aprobada;
- Base Color técnicamente aprobado;
- revisión visual pendiente/completada.

Si una especie no supera los umbrales, déjala en PARTIAL y explica qué categoría falla. No reduzcas el umbral.

## 18. Revisión visual local

Prepara un contacto comparativo local con, por especie y ángulo:

- Blender;
- DX11;
- máscara Blender;
- máscara DX11;
- superposición;
- mapa de diferencia;
- métricas resumidas.

Debe ser posible inspeccionar ojos, bordes, pinzas, patas, antenas, manchas y cualquier detalle relevante de cada especie.

No publiques en el repositorio público las capturas que incorporen modelos o texturas de terceros sin verificar su licencia. Publica métricas, hashes, scripts, fixtures sintéticos y rutas locales relativas al entorno de auditoría. En el informe indica la ruta local exacta del contacto comparativo.

La aprobación numérica no sustituye la inspección visual. Si hay una discrepancia visible que el comparador no detecta, documéntala.

---

## 19. Orden de ejecución

Trabaja en este orden. No empieces una fase posterior si la anterior no produce evidencia suficiente:

1. Preflight y hashes del entorno.
2. Revisar los cuatro scripts publicados y reproducir las métricas actuales.
3. Corregir la instrumentación para observar las cuatro matrices DX11 reales.
4. Corregir la asociación captura ↔ tick ↔ draw calls.
5. Crear inventario esperado y real de primitivas por vista.
6. Validar todas las llamadas y programas por material.
7. Crear máscara geométrica explícita.
8. Crear máscara separada de alpha/cobertura.
9. Recalcular IoU estricto y métricas de borde.
10. Solo si la geometría y cámara están verificadas, ejecutar el pase Base Color sin iluminación.
11. Atribuir cada diferencia a una categoría.
12. Aplicar una corrección aislada únicamente si hay causa demostrada.
13. Repetir los tres Pokémon y la suite de regresión.
14. Preparar el contacto comparativo local y el informe.

Si se demuestra que la máscara, el comparador o la instrumentación anterior eran defectuosos, conserva las métricas antiguas como histórico y genera métricas nuevas con nombres distintos. No sobrescribas resultados anteriores.

---

## 20. Entregables en el repositorio puente

Publica exclusivamente en main. No crees ramas nuevas en el puente.

### 20.1 Informe

Crea un informe fechado en:

BRIDGE/DOT_TO_CHATGPT/REPORTS/2026-12-07_0003_SILUETA_CAMARA_Y_MATERIALES.md

Debe incluir:

- commit de partida y commit final;
- estado real del proyecto local;
- hashes de fuente, GLB, host y DLL;
- metodología exacta de cámara;
- cobertura de primitivas por vista;
- metodología de máscaras;
- política de alpha y rasterización;
- resultados por especie y ángulo;
- atribución de cada discrepancia;
- pruebas ejecutadas;
- regresiones;
- limitaciones;
- estado de aprobación por categoría;
- siguiente paso recomendado.

### 20.2 Respuesta a la revisión

Crea:

BRIDGE/DOT_TO_CHATGPT/REPORTS/2026-12-07_0003_A_RESPUESTA.md

Contesta explícitamente:

1. ¿Se compararon las cuatro matrices DX11 observadas o solo se calculaban?
2. ¿Cada draw call queda ligada a un tick, captura y primitiva?
3. ¿Se detectan llamadas ausentes, duplicadas y program IDs cero?
4. ¿La máscara dejó de depender del RGB exacto del fondo?
5. ¿Cómo se separó la geometría de alpha/cutout?
6. ¿Qué diferencias proceden de rasterización?
7. ¿Qué diferencias proceden de cámara o transformación?
8. ¿Qué diferencias proceden de UV/material/colorimetría?
9. ¿Qué métricas pasan y cuáles fallan por especie?
10. ¿Qué modelos siguen sin aprobación y por qué?

### 20.3 Código y pruebas

Crea un snapshot nuevo, sin sobrescribir el snapshot 0002-E:

BRIDGE/DOT_TO_CHATGPT/CODE_SNAPSHOTS/2026-12-07_0003/

Incluye solo las fuentes necesarias para reproducir los cambios y sus pruebas. Añade un MANIFEST.json con ruta, SHA-256 del archivo publicado, SHA-256 de origen y procedencia local.

### 20.4 Logs y resultados

Publica resultados estructurados bajo:

BRIDGE/DOT_TO_CHATGPT/LOGS/2026-12-07_0003/

Como mínimo:

- un JSON de cámara por especie;
- matrices observadas por vista;
- JSON de draw inventory esperado/real por vista;
- métricas de silueta estrictas;
- métricas de borde secundarias;
- métricas de alpha/cobertura;
- métricas de Base Color;
- resultado de pruebas automatizadas;
- hashes de capturas locales;
- resumen por especie y estado.

No subas recursos de terceros ni capturas protegidas.

### 20.5 Contexto

Actualiza BRIDGE/CURRENT_CONTEXT.md cuando los resultados estén verificados. El archivo actual todavía conserva frases históricas que dicen que Caterpie y Metapod estaban recortados y Krabby vacío. Añade el estado nuevo sin borrar el histórico ni mezclar el encuadre corregido con aprobación visual.

Debe quedar claro que:

- Krabby ya no sale vacío en el banco experimental;
- Caterpie, Metapod y Krabby caben en cuatro vistas;
- el total de 48 DrawIndexed corresponde a los tres modelos y cuatro vistas, desglosado 24/8/16;
- las métricas actuales de silueta y Base Color no alcanzan los umbrales;
- no hay modelos nuevos aprobados visualmente;
- la Fase F sigue bloqueada hasta cerrar esta validación.

---

## 21. Condiciones de parada

Detente y documenta el bloqueo si:

- el proyecto local no coincide con el baseline declarado;
- hay procesos activos que impiden aislar la prueba;
- no puedes capturar las matrices realmente utilizadas por DX11;
- no puedes relacionar cada captura con sus draw calls;
- no puedes obtener una máscara fiable sin alterar la ruta de geometría;
- el formato de máscara no está soportado por el dispositivo;
- no puedes reproducir el alpha/cutout de forma equivalente;
- falta una fuente, textura o dependencia necesaria;
- aparece una regresión en Koffing, Ruta B o los controles anteriores;
- una operación exige modificar el ejecutable principal o interrumpir procesos.

No inventes hashes, capturas, resultados, tiempos, estados de procesos ni pruebas. No declares una fase terminada porque exista un script o una DLL compilada.

---

## 22. Mensaje de cierre obligatorio

Al terminar, informa al usuario en español y de forma concreta:

1. SHA exacto del commit de main.
2. Enlaces al informe, respuesta, manifiesto y logs.
3. Archivos añadidos/modificados.
4. Número de pruebas ejecutadas y resultado.
5. Matrices verificadas: número real de vistas por especie.
6. Draw calls esperadas frente a reales por especie y vista.
7. Métricas de silueta y color por especie.
8. Categorías que siguen fallando.
9. Qué se ha probado realmente en GPU.
10. Qué modelos siguen sin aprobación.
11. Ruta local del contacto comparativo.
12. Confirmación de que los originales, el ejecutable principal y los procesos activos no fueron alterados ni interrumpidos.

**La prioridad es demostrar por qué DX11 y Blender difieren. No es subir un contador, maquillar una captura ni forzar un PASS. Primero exactitud; después correcciones; finalmente ampliación a los 151 Pokémon.**
