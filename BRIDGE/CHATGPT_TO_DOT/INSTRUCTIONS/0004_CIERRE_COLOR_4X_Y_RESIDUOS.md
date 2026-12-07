# Instrucción 0004 — Cierre de color sRGB, referencia MSAA 4× y residuos puntuales

**Fecha:** 2026-12-08  
**Dirigido a:** Dot  
**Repositorio puente:** danielmariabardillo1412-creator/pokemon-estadium-prototipo  
**Rama obligatoria del puente:** main  
**Commit base verificado al redactar esta instrucción:** 2d7ebd3f2beffc40c9e5e894c530aa0d3c931b41  
**Auditoría de referencia:** BRIDGE/DOT_TO_CHATGPT/REPORTS/2026-12-07_0003_SILUETA_CAMARA_Y_MATERIALES.md  
**Alcance:** Caterpie (DEX 010), Metapod (DEX 011) y Krabby (DEX 098), exclusivamente.

---

## 0. Encargo y prioridad

Continúa la auditoría GPU de Stadium 1 HD a partir de los resultados publicados en 0003. El objetivo de esta tanda es cerrar, con evidencia reproducible, las discrepancias que siguen abiertas en el color y en la comparación MSAA 4×.

La prioridad es:

1. Identificar y explicar el residuo máximo de 112/255 observado en Caterpie, vista 180°.
2. Determinar cómo debe seleccionarse el orden de filtrado y decodificación sRGB a partir de metadatos de autoría/importación, nunca por nombre de Pokémon ni por una excepción codificada para DEX 010.
3. Construir una referencia de color realmente equivalente a MSAA 4×, con validación de las cuatro muestras individuales y del resultado resuelto.
4. Repetir las doce vistas de los tres controles con los umbrales existentes.
5. Dejar un estado inequívoco de aprobación técnica y revisión visual, sin ampliar todavía el catálogo.

**No se autoriza ampliar a otros Pokémon, iniciar F, integrar cambios en producción ni modificar el ejecutable principal.** No cambies de motor ni inicies otro port.

La instrucción autoriza únicamente investigación y correcciones en copias/artefactos aislados de auditoría. Todo cambio experimental debe ser reversible, tener baseline, hashes y pruebas A/B. Si una causa no queda demostrada, conserva el estado PARTIAL/BLOCKED y explica qué evidencia falta.

---

## 1. Lectura, sincronización y protección

Sincroniza primero el repositorio puente desde main. El SHA base conocido es 2d7ebd3f2beffc40c9e5e894c530aa0d3c931b41. Si main ha avanzado, registra el nuevo SHA, revisa el diff y conserva los cambios posteriores. No fuerces el repositorio hacia atrás ni sobrescribas trabajo de otra sesión.

Lee, como mínimo y en este orden:

1. README.md
2. BRIDGE/README.md
3. BRIDGE/CURRENT_CONTEXT.md
4. BRIDGE/CHATGPT_TO_DOT/INSTRUCTIONS/0001_INICIO_DOT.md
5. BRIDGE/CHATGPT_TO_DOT/INSTRUCTIONS/0002_AUDITORIA_03C_Y_SIGUIENTE_FASE.md
6. BRIDGE/CHATGPT_TO_DOT/INSTRUCTIONS/0003_VALIDACION_SILUETA_CAMARA_Y_MATERIALES.md
7. Esta instrucción 0004.
8. BRIDGE/DOT_TO_CHATGPT/REPORTS/2026-12-07_0003_SILUETA_CAMARA_Y_MATERIALES.md
9. BRIDGE/DOT_TO_CHATGPT/REPORTS/2026-12-07_0003_A_RESPUESTA.md
10. BRIDGE/DOT_TO_CHATGPT/CODE_SNAPSHOTS/2026-12-07_0003/MANIFEST.json
11. Los scripts 0003 citados en la sección 5.
12. Los JSON de LOGS/2026-12-07_0003 relacionados con Raster, Sampling2x2, FilterOrder, FilterCandidate, ColorAB y Metrics de DEX 010, 011 y 098.
13. Los recibos locales y las fuentes originales exactas que generaron esos resultados.

El repositorio puente es documentación y material de revisión, no el proyecto del juego. Publica el trabajo del puente exclusivamente en main. No crees ramas nuevas en el puente.

### 1.1 Preflight local obligatorio

Antes de ejecutar pruebas en StadiumLab:

- Confirma la ruta local real. La última documentada es F:/StadionLab/StadiumHD_Renderer_004, rama stadium-hd-audit-004, SHA de referencia 1134f29ed80cef583707f9cbe367f70c0ddc32d5. Es un baseline histórico, no prueba de que el proyecto siga en ese estado.
- Registra ruta, rama, HEAD, git status, cambios sin commit, procesos activos y archivos que están usando.
- Registra hashes SHA-256 de los originales GLB/BLEND, texturas, host, DLL, shaders y ejecutable principal que intervengan.
- Verifica los hashes antes y después de cada fase.
- Trabaja en un directorio de auditoría o copia aislada. No escribas en archivos abiertos por procesos activos.
- No detengas, reinicies, suspendas, reemplaces ni dupliques procesos de StadiumLab, Blender, editor, compilación o validación.
- No uses reset --hard, clean -fd ni operaciones destructivas.
- No alteres originales, Koffing, Ruta B, recursos de terceros, el renderer normal ni el ejecutable principal.
- No integres el candidato de filtrado ni ningún shader en producción.
- Si no puedes aislar una prueba, detente en esa operación y documenta el bloqueo.

El informe 0003 comunicó para el ejecutable principal el SHA-256 2c24e132a10a7a70395c6fd2412337938cdc4718d264b2b3c6992eb122c41e31. Vuelve a comprobarlo localmente; no lo des por supuesto.

---

## 2. Estado de partida: interpretación obligatoria de 0003

Los siguientes datos proceden del informe 0003 y sus logs. Consérvalos como histórico inmutable. No sobrescribas sus JSON, capturas, scripts ni métricas.

### 2.1 Cámara, primitivas y pruebas

- Doce matrices DX11 observadas: cuatro por Pokémon.
- Error máximo de proyección en pantalla: 0,000295 píxeles.
- Diferencia máxima de matriz normalizada: 0,000001650.
- Resolución: 900 × 650.
- Vistas: 0°, 47°, 135° y 180°.
- Pose: bind/reposo, sin clips.
- Primitivas esperadas y reales por vista: Caterpie 6/6, Metapod 2/2 y Krabby 4/4.
- 72 capturas DX11 y 288 eventos DrawIndexed en seis pases. Las 48 llamadas citadas en un subconjunto del informe son 24+8+16 para las cuatro vistas, no 48 por Pokémon.
- 52 renders Blender: 48 en cuatro series y cuatro lecturas UV en EXR.
- 92/92 comprobaciones automatizadas: 35 nuevas, 22 de conciliación A, 13 de salida activa B y 22 de UV C.

No vuelvas a auditar como pendiente la existencia de las cuatro matrices o el inventario de primitivas salvo que una prueba de regresión demuestre que cambió el contrato. Sí debes repetirlos como controles de integridad en la nueva tanda.

### 2.2 Silueta: no confundir las referencias

El IoU estricto de 0,9999557–1 corresponde a DX11 frente a un raster independiente de triángulos con muestreo compatible y resolve medido. No es el IoU directo entre DX11 y el render nativo de Blender Cycles.

El IoU inicial DX11/Cycles nativo varía aproximadamente entre 0,9864076 y 0,9964684 según especie y vista. La diferencia principal se atribuyó a cobertura/filtrado de borde y resolve, no a ausencia de geometría ni a una cámara incorrecta.

El script raster_fingerprint_0003.py describe las posiciones D3D 4× como hipótesis hasta compararlas con datos reales. Aunque el resultado del raster independiente reproduce muy bien la cobertura, **no presentes el patrón de muestras como observado físicamente en la GPU si no has hecho una prueba independiente que lo demuestre**. La nueva tarea debe cerrar esta distinción.

### 2.3 Color: resultados 1× y 4× no son intercambiables

En 0003 se modificaron dos variables diagnósticas: el ancho de filtro de Cycles y el número de muestras del host DX11. El candidato de Caterpie además cambió el SRV de su atlas de sRGB a UNORM y aplicó la decodificación después de Sample.

Resultados del candidato armonizado 1×:

| Pokémon | Base Color interior dentro de 2/255 |
|---|---:|
| Caterpie | 99,971–99,991 % |
| Metapod | 99,588–99,945 % |
| Krabby | 99,625–99,907 % |

Para Metapod y Krabby no se modificó el código de material: el resultado armonizado procede del cambio diagnóstico de muestreo/filtro. Para Caterpie se aplicó además el candidato de orden de filtrado/decodificación en una copia aislada.

Los resultados 4× de Sampling2x2 son todavía diagnósticos y no una referencia de color 4× validada:

| Pokémon | DX11 4× frente a Cycles con filtro estrecho, dentro de 2/255 |
|---|---:|
| Caterpie | 96,14–98,71 % |
| Metapod | 98,13–99,07 % |
| Krabby | 97,97–98,67 % |

Por tanto, el resultado 1× de Caterpie no demuestra que la corrección funcione en 4×. Tampoco se ha demostrado todavía que el filtro estrecho de Cycles sea por sí solo la referencia correcta para las muestras DX11.

### 2.4 Diagnóstico sRGB de Caterpie

En 41 puntos de UV observados, interpolar primero los bytes sRGB y decodificar después reproduce Blender dentro de ±2 en 40/41 puntos; decodificar los texeles antes de interpolar reproduce 0/41. Es una evidencia fuerte para ese atlas y esa configuración, pero la muestra es limitada y no autoriza a generalizar a otros atlas.

El candidato 0003 deja una anomalía máxima de 112/255 en un canal en Caterpie, vista 180°. El valor máximo permanece en el resultado posterior al candidato. El informe no publica la coordenada exacta ni una traza completa por muestra. **Ese residuo sigue abierto.**

### 2.5 Aprobación

Ninguno de los tres Pokémon está aprobado visualmente. No declares aprobación por haber pasado un comparador, una prueba unitaria, una captura GPU o un umbral agregado. Mantén separados encuadre, dibujo, geometría, alpha/cobertura, Base Color y revisión visual.

---

# FASE 1 — Reproducir y fijar el baseline 0003

## 3. Reproducción sin sobrescribir el histórico

Reproduce las métricas publicadas desde las capturas y recibos originales de 0003. Comprueba los SHA-256 de entradas y salidas. Si un resultado no coincide, no lo corrijas silenciosamente: genera un informe de divergencia que indique archivo, hash, entorno, parámetros y primera métrica distinta.

Genera una nueva carpeta local, por ejemplo:

%TEMP%/Stadium03C-0004/

No reutilices ni sobrescribas Stadium03C-0003. Conserva los resultados anteriores como baseline.

Como control de integridad, vuelve a comprobar:

- cuatro vistas por especie;
- matrices DX11 observadas y etiquetas de captura;
- draw inventory esperado/real;
- hash de fuentes y binarios;
- máscaras geométricas y alpha separados;
- métricas de color originales y armonizadas;
- la coordenada o región de la discrepancia máxima de Caterpie.

Si los originales ya no están disponibles o los hashes no coinciden, no reconstruyas una entrada parecida y la presentes como la misma. Documenta el material que falta.

---

# FASE 2 — Medición real de MSAA 4×

## 4. No asumir las posiciones de las cuatro muestras

El objetivo es conocer y verificar el comportamiento real de la configuración DX11 utilizada por el host de auditoría.

Registra por ejecución:

- adaptador GPU y fabricante;
- versión de driver;
- dispositivo D3D11 y feature level;
- formato DXGI exacto del color y profundidad;
- SampleDesc.Count y SampleDesc.Quality;
- resultado de CheckMultisampleQualityLevels para cada formato;
- estado rasterizer y MultisampleEnable;
- viewport, scissor, resolución y formato de salida;
- shader y variante compilada;
- configuración de resolve;
- hashes de host, DLL y shaders.

No supongas que una posición de muestra estándar es la utilizada por el dispositivo. Tampoco deduzcas la posición solo porque una máscara final tenga un IoU alto.

### 4.1 Fixture sintética para identificar cobertura

Crea una prueba GPU independiente, sin modelos ni texturas de terceros, que permita distinguir las cuatro muestras:

1. Triángulos y bordes diagonales con posiciones y pendientes controladas.
2. Desplazamientos subpíxel conocidos respecto al centro de píxel.
3. Cobertura por muestra identificable, no solo el alpha resuelto.
4. Casos que separen las cuatro posiciones candidatas.
5. Una prueba de control a 1× y otra a 4×.
6. Repetición con los formatos y estados reales del host de auditoría.

La prueba debe permitir inferir o medir las posiciones reales de cada muestra con un resultado reproducible. Si la API o el dispositivo no permiten observarlas directamente, describe exactamente el método indirecto, su resolución y sus límites. En ese caso etiqueta las posiciones como inferidas, no observadas.

Compara el resultado con el patrón empleado por raster_fingerprint_0003.py. Si coincide, registra la evidencia que lo demuestra. Si no coincide, corrige el raster independiente en un script nuevo; no edites ni sobrescribas el script 0003.

### 4.2 Captura de valores por muestra

La imagen resuelta no basta. Necesitas los cuatro valores individuales antes del resolve.

Implementa una lectura diagnóstica por muestra mediante Texture2DMS.Load, una ruta de staging/readback o un método equivalente que puedas verificar en el dispositivo. Para cada píxel y muestra registra, cuando corresponda:

- índice de muestra 0–3;
- coordenada de píxel;
- cobertura;
- RGBA antes del resolve;
- profundidad;
- ID de material;
- ID de primitiva/draw;
- UV interpolada;
- barycentric/interpolación necesaria para reconstruir el punto;
- LOD y gradientes de textura, si están disponibles;
- formato SRV y sampler usados.

La captura de diagnóstico no debe cambiar la cámara, la geometría, los materiales, la cobertura ni el orden de dibujo. Demuéstralo con hashes de configuración y una comparación A/B del pase original.

Guarda los datos por muestra de manera que se pueda reconstruir tanto el mapa de cobertura como el color resuelto. Si el coste de guardar todos los píxeles es excesivo, puedes guardar buffers completos comprimidos o una selección determinista de regiones, pero la selección debe incluir todas las zonas discrepantes y una muestra de control. No elijas solo los píxeles que pasan.

### 4.3 Validación del resolve real

Amplía la fixture de dx11_resolve_swatches_0003.cpp, sin sobrescribirla.

Prueba en el formato exacto utilizado por el host:

- cero, una, dos, tres y cuatro muestras cubiertas;
- valores RGB distintos por muestra;
- valores alpha distintos por muestra;
- valores cercanos a los límites de cuantización;
- formato UNORM y, cuando corresponda, SRGB;
- clear color y valores opacos;
- resolve real del dispositivo frente a la reconstrucción calculada.

Registra los bytes exactos de salida y la fórmula que los reproduce. No sustituyas un valor medido por un promedio teórico redondeado. La prueba anterior ya mostró que una predicción de 128 para dos de cuatro muestras no coincidía con el byte observado 127.

Separa tres conceptos en el informe:

1. Posiciones de muestra.
2. Valores de shader por muestra.
3. Conversión/resolve de la superficie multimuestreo.

No atribuyas a posiciones un error que procede de cuantización, ni atribuyas al resolve un error de interpolación de textura.

---

# FASE 3 — Referencia de color equivalente a 4×

## 5. Construir la referencia sin ocultar diferencias

Para cada uno de los tres Pokémon y sus cuatro vistas, genera una referencia que evalúe el mismo punto de superficie que cada muestra DX11.

Puedes elegir entre render por muestra con cámara/desplazamiento subpíxel controlado, raster independiente con interpolación perspectiva correcta y evaluación de material, o una combinación. Pero debes validar primero el método con las fixtures sintéticas de la Fase 2.

La referencia debe utilizar:

- geometría original y transformaciones verificadas;
- las matrices Blender medidas;
- los mismos puntos de muestra físicos;
- UV e interpolación perspectiva correcta;
- asignación de material y primitiva;
- el mismo nivel de mip/LOD cuando se pueda demostrar;
- la misma semántica de filtrado que se esté auditando;
- Base Color sin iluminación;
- alpha/cobertura por separado.

No llames «referencia Blender 4×» a una imagen de Cycles a 4× de resolución si no has demostrado que sus posiciones y filtros representan las cuatro muestras DX11. Si usas cuatro renders Blender con desplazamiento subpíxel, prueba que cada render corresponde a una de las cuatro posiciones reales. Si usas raster CPU, demuestra que sus coordenadas, barycentrics, UV y evaluación del material coinciden con la referencia Blender en fixtures conocidas.

### 5.1 Dos comparaciones obligatorias

Publica ambas:

**A. Comparación por muestra, antes del resolve**

Para cada píxel interior con cobertura válida, compara sample 0 contra sample 0, sample 1 contra sample 1, sample 2 contra sample 2 y sample 3 contra sample 3. No mezcles las muestras ni promedies primero.

**B. Comparación después del resolve**

Resuelve los cuatro valores de la referencia mediante el procedimiento que haya sido validado frente al resolve real de DX11. Compara esa imagen con la captura DX11 resuelta.

Conserva también la comparación nativa Cycles/DX11 como diagnóstico histórico, pero no la uses como sustituto de A o B.

### 5.2 Métricas

Por especie, vista, muestra, material y pase resuelto, registra:

- cantidad de píxeles/samples elegibles;
- porcentaje con diferencia máxima por canal ≤2/255;
- MAE por canal;
- máximo por canal;
- percentiles 50, 90, 95 y 99;
- diferencias de alpha;
- muestras cubiertas solo en un lado;
- muestras excluidas y motivo;
- resultado sin erosión;
- resultado con erosión idéntica de 2 px;
- hash de todas las entradas y salidas.

Mantén el objetivo de color existente: ≥99,5 % de píxeles interiores dentro de 2/255. No cambies el umbral. Informa por separado el resultado por muestra y el resultado resuelto; un promedio que esconda una muestra incorrecta no es un PASS.

No ocultes errores usando erosión. Publica siempre métricas sin erosión y con radio 2, además del número de píxeles excluidos.

---

# FASE 4 — Perfil de filtrado y decodificación sRGB

## 6. Investigar la selección del perfil por metadatos

Revisa y reutiliza como punto de partida:

- filter_order_0003.py
- filter_candidate_0003.py
- evaluate_filter_candidate_0003.py
- trace_uv_010_0003.py
- read_uv_landmarks_blender_0003.py
- sampling_2x2_0003.py
- color_ablation_0003.py
- metrics_0003.py
- instrument_0003.py

Comprueba primero sus hashes contra MANIFEST.json. Si modificas un script, crea una copia con sufijo 0004 y registra la procedencia. No sobrescribas el snapshot ni los resultados 0003.

El candidato 0003 de Caterpie está ligado a una fixture concreta: un atlas byte sRGB compartido por los seis bindings inspeccionados, con interpolación lineal. La selección del candidato está limitada al experimento de DEX 010. Eso demuestra una causa plausible para ese atlas, pero no proporciona todavía una regla general de importación.

### 6.1 Regla obligatoria: perfil explícito, no heurística

No selecciones el orden de filtrado por:

- nombre de Pokémon o DEX;
- nombre o ruta del archivo;
- hash de textura;
- color dominante o aspecto visual;
- una lista de excepciones añadida a mano.

El hash se utiliza para verificar identidad e integridad, nunca para decidir el perfil.

Define un metadato explícito por textura/binding, derivado de la fuente y del proceso de autoría/importación. Debe distinguir como mínimo:

- encoding de almacenamiento: sRGB, lineal u otro documentado;
- dominio en el que debe interpolarse: codificado o lineal;
- etapa de decodificación de transferencia;
- filtro de minificación/magnificación;
- wrap U/V;
- política de mip/LOD;
- tratamiento del alpha: straight/premultiplied/otro;
- procedencia y evidencia que justifican el perfil.

El esquema puede tener otros campos si el importador los necesita. Los valores desconocidos deben permanecer como UNKNOWN y bloquear la selección automática. No infieras un perfil a partir de un nombre ni a partir de que un candidato mejore el porcentaje.

La regla se aplica a la textura/binding concreto, no a toda la especie ni a todos los materiales de un Pokémon.

### 6.2 Fixtures sintéticas obligatorias

Crea, como mínimo, dos texturas sintéticas con valores controlados y sin recursos de terceros:

1. Una textura sRGB de bytes conocida, con texeles elegidos para que interpolar en el dominio codificado y en lineal produzca resultados claramente distintos.
2. Una textura lineal que no deba recibir decodificación sRGB.

Para cada una, prueba posiciones UV en centros y entre texeles, filtrado bilineal, límites de wrap y al menos un caso de mip/LOD controlado si el pipeline lo utiliza.

Verifica:

- formato real de SRV;
- bytes de origen sin cambios;
- valor después de Sample;
- etapa exacta de decodificación;
- que la transferencia se aplica exactamente una vez;
- que alpha no recibe la conversión sRGB;
- resultado cuantizado en el render target;
- correspondencia con la referencia de la fixture.

La fixture sRGB debe diferenciar explícitamente estas dos rutas:

A. Decodificar texeles y después interpolar.  
B. Interpolar valores codificados y después decodificar el resultado.

La fixture lineal debe demostrar que no se aplica una decodificación sRGB accidental.

### 6.3 Revalidación de Caterpie, Metapod y Krabby

- Caterpie: prueba el perfil que explique el resultado 40/41 de 0003, pero no lo consideres válido hasta que pase las fixtures y el pase 4×.
- Metapod y Krabby: no cambies sus materiales por simetría ni por conveniencia. Mantén su código original si no existe evidencia independiente de que necesitan otro perfil.
- Si una textura de Metapod o Krabby requiere otro perfil, demuéstralo con la misma metodología y una fixture adecuada.
- Si no se puede justificar el perfil de una textura, déjala en UNKNOWN y no fuerces un PASS.

Cualquier cambio del SRV, shader o importador debe ejecutarse únicamente en el host/DLL de auditoría aislado. No modifiques el importador o renderer de producción en esta tanda.

---

# FASE 5 — Trazar el residuo de 112/255 de Caterpie

## 7. Identificación del píxel y cadena completa de evidencia

Parte de las capturas originales 0003 y del candidato 0003. Localiza todas las coordenadas en las que aparece la diferencia máxima de 112/255 en Caterpie a 180°. No supongas que solo existe un píxel. Registra también todos los píxeles con error superior a 2/255 en esa región.

Para cada coordenada anómala, conserva:

- coordenada de píxel y canal;
- RGB DX11 y RGB Blender;
- valor antes y después del candidato;
- ID de material;
- ID de primitiva/draw;
- profundidad DX11 y Blender;
- cobertura y alpha;
- índice de muestra 0–3;
- UV interpolada por muestra;
- barycentrics;
- LOD/gradientes;
- sampler y filtro;
- formato SRV;
- texeles vecinos realmente utilizados;
- valor de cada texel en bytes;
- resultado de la interpolación;
- valor antes y después de la transferencia sRGB;
- valor final cuantizado;
- triángulo/cara y objeto de origen.

Inspecciona la coordenada y su vecindad, incluyendo las superficies que puedan solaparse en profundidad. Comprueba si hay más de una primitiva candidata, oclusión, z-fighting, diferencias de interpolación perspectiva, UV seam, mip distinto, wrap, alpha, premultiplicación, conversión duplicada/ausente o filtrado diferente.

No atribuyas el error a UV solo porque aparezca en una textura. No lo atribuyas a profundidad sin comparar los valores reales. No lo atribuyas al muestreo sRGB si el mismo error permanece en una región que no usa esa textura.

### 7.1 Resultado obligatorio

El informe debe contestar:

1. ¿Cuáles son las coordenadas exactas de todos los máximos 112/255?
2. ¿Qué material, primitiva y muestra produce cada uno?
3. ¿Qué UV y qué texeles intervienen?
4. ¿Qué valor produce cada etapa del sampler?
5. ¿En qué primera operación aparece la divergencia?
6. ¿Se reproduce con una fixture sintética?
7. ¿Qué corrección aislada la elimina, si existe?
8. ¿Qué controles demuestran que la corrección no introduce regresiones?

Si no puedes seguir la cadena completa, clasifica el residuo como NO ATRIBUIDO y deja Caterpie en PARTIAL. No lo elimines de la métrica ni lo escondas con erosión.

---

# FASE 6 — Pruebas y regresión

## 8. Pruebas automatizadas nuevas

Añade pruebas unitarias sintéticas para:

### 8.1 Posiciones y muestras MSAA

1. Cuatro muestras presentes y etiquetadas.
2. Falta una muestra.
3. Muestra duplicada.
4. Índice de muestra fuera de rango.
5. Patrón de posiciones incompatible.
6. Desplazamiento subpíxel incorrecto.
7. Resolución o viewport distinto.
8. Patrón inferido presentado erróneamente como observado: debe fallar la validación del informe.
9. Formato no compatible con 4×.
10. Calidad MSAA no compatible o no consultada.

### 8.2 Valores y resolve

1. Cobertura 0/4, 1/4, 2/4, 3/4 y 4/4.
2. RGB distinto por muestra.
3. Alpha distinto por muestra.
4. Cuantización próxima a límites.
5. Resolve real y reconstrucción comparados byte a byte.
6. Formato UNORM.
7. Formato SRGB, si se utiliza.
8. Captura por muestra incompleta.
9. Readback truncado.
10. Hash de entrada o configuración incorrecto.

### 8.3 Perfil sRGB/lineal

1. Textura sRGB con filtrado codificado y decodificación posterior.
2. Textura sRGB con decodificación anterior al filtrado.
3. Textura lineal sin decodificación sRGB.
4. Doble decodificación detectada.
5. Decodificación ausente detectada.
6. Alpha conservado sin transferencia sRGB.
7. Bytes originales inalterados.
8. SRV inesperado.
9. Perfil UNKNOWN bloquea la selección.
10. Cambio de nombre/DEX no cambia la selección.
11. Cambio de hash sin cambio de metadatos no cambia el perfil, aunque sí debe invalidar el pin de integridad.
12. Metadatos de perfil ausentes o contradictorios: fallo explícito.

### 8.4 Residuo y atribución

1. Localización del máximo por coordenada y canal.
2. Asociación a material y primitiva.
3. Asociación a muestra 0–3.
4. Traza UV y barycentrics.
5. Traza de profundidad.
6. Traza de texeles/LOD/sampler.
7. Primera etapa divergente identificada.
8. Residuo no trazable: estado NO ATRIBUIDO, nunca PASS.

### 8.5 Regresión general

Ejecuta de nuevo las 92 comprobaciones publicadas en 0003, o la suite equivalente exacta si el repositorio local ha cambiado. Informa del nombre de cada conjunto, cantidad, PASS, FAIL y SKIP. No presentes pruebas unitarias sintéticas como pruebas GPU.

Separa claramente:

- pruebas unitarias;
- pruebas de integración;
- pruebas GPU reales;
- comparación de imágenes;
- inspección visual.

No declares 92/92 si no se han ejecutado realmente en esta tanda. Si alguna prueba anterior ya no es reproducible, documenta su motivo y conserva el resultado histórico sin contarlo como ejecución actual.

---

# FASE 7 — Repetición completa y criterios de aceptación

## 9. Matriz de validación

Repite las cuatro vistas de cada especie:

| DEX | Pokémon | Vistas |
|---:|---|---|
| 010 | Caterpie | 0°, 47°, 135°, 180° |
| 011 | Metapod | 0°, 47°, 135°, 180° |
| 098 | Krabby | 0°, 47°, 135°, 180° |

Condiciones comunes:

- 900 × 650;
- bind/reposo sin clips;
- cámara y transformaciones verificadas;
- mismo inventario de primitivas;
- mismo estado de visibilidad;
- pase Base Color sin iluminación;
- datos 4× por muestra y después del resolve;
- alpha/cobertura separado del RGB;
- configuración y hashes fijados.

No mezcles resultados de 1× y 4× en una misma columna ni presentes el resultado de una vista como representativo de las cuatro.

## 10. Criterios de aceptación

Una especie solo puede obtener **PASS TÉCNICO DE REFERENCIA 4×** si:

1. Las cuatro vistas están completas.
2. Las cuatro posiciones de muestra están verificadas en la GPU o se declara explícitamente la limitación de observabilidad.
3. Las cuatro muestras por píxel están capturadas y emparejadas con la referencia.
4. La referencia por muestra ha pasado las fixtures sintéticas.
5. El resolve de la referencia reproduce el resolve DX11 medido.
6. No faltan muestras, draw calls, materiales ni primitivas.
7. Las métricas se han calculado sin modificar umbrales.
8. No se ha ocultado ninguna región discrepante.

Para **PASS TÉCNICO DE BASE COLOR 4×** se requiere además:

- ≥99,5 % de los píxeles interiores/sample-pixel elegibles dentro de 2/255 en la comparación por muestra;
- ≥99,5 % en la imagen resuelta;
- resultado por material y por vista, sin que un promedio global oculte un material que falla;
- resultados sin erosión y con erosión idéntica de 2 px;
- perfil sRGB/lineal demostrado con metadatos y fixtures;
- alpha sin conversión indebida;
- residuo de 112/255 de Caterpie completamente atribuido y corregido, o justificado con una prueba reproducible que permita una decisión explícita. Si sigue sin explicación, Caterpie no pasa.

Para **APROBACIÓN VISUAL** se requiere además una inspección visual completa de los contactos locales, sin discrepancias visibles sin explicar en ojos, pupilas, manchas, pinzas, patas, antenas, contornos o patrones. No confundas el PASS técnico con la aprobación visual del usuario.

Mantén los umbrales existentes:
- IoU estricto de silueta ≥0,995.
- Base Color: ≥99,5 % de píxeles interiores dentro de 2/255.

No subas, bajes ni sustituyas los umbrales para obtener un aprobado. La métrica con tolerancia de borde de un píxel sigue siendo secundaria y nunca sustituye al IoU estricto.

### Estados permitidos por especie

Utiliza exactamente uno de estos estados para cada etapa:

- NOT STARTED
- PARTIAL
- PASS
- FAIL
- BLOCKED

Informa por separado:
- encuadre/cámara;
- draw inventory;
- geometría/silueta;
- alpha/cobertura;
- referencia MSAA 4×;
- Base Color por muestra;
- Base Color resuelto;
- perfil de color;
- residuo 112/255;
- revisión visual.

No uses «modelo aprobado» si alguna etapa necesaria sigue en PARTIAL, FAIL o BLOCKED.

---

# FASE 8 — Entregables en el repositorio puente

## 11. Informe y respuesta

Crea un informe nuevo, sin sobrescribir 0003:

BRIDGE/DOT_TO_CHATGPT/REPORTS/2026-12-08_0004_COLOR_4X_Y_RESIDUOS.md

Debe incluir:

- commit base y commit final;
- estado local real y preflight;
- hashes antes/después;
- GPU, driver, formatos y SampleDesc;
- método de identificación de posiciones;
- captura de valores por muestra;
- método de referencia Blender/CPU y fixtures que lo validan;
- resolve real medido;
- resultados por muestra y resueltos;
- perfil de textura y procedencia de metadatos;
- resultados de las fixtures sRGB y lineal;
- coordenadas exactas del residuo 112/255;
- cadena completa de atribución;
- métricas por especie, vista y material;
- pruebas unitarias, integración y GPU por separado;
- regresiones y limitaciones;
- estado de aprobación de cada etapa;
- siguiente paso recomendado.

Crea también:

BRIDGE/DOT_TO_CHATGPT/REPORTS/2026-12-08_0004_A_RESPUESTA.md

Responde de forma explícita:

1. ¿Se midieron las posiciones de las cuatro muestras o solo se infirieron?
2. ¿Cómo se capturó cada valor antes del resolve?
3. ¿Qué prueba demuestra que la referencia reproduce el resolve real?
4. ¿Cómo se construyó la referencia de color 4×?
5. ¿Qué valores pasan por muestra y después del resolve?
6. ¿Qué metadato selecciona el perfil sRGB/lineal?
7. ¿Qué demuestra que la regla no depende de especie, nombre o hash?
8. ¿Qué resultados tienen las fixtures sRGB y lineal?
9. ¿Dónde están todos los píxeles con error máximo 112/255?
10. ¿Cuál es la primera operación que introduce la diferencia?
11. ¿Qué corrección se aplicó y qué controles pasaron?
12. ¿Qué queda sin atribuir?
13. ¿Qué pruebas automatizadas se ejecutaron realmente?
14. ¿Qué estado tiene cada una de las tres especies?
15. ¿Se ha aprobado algún Pokémon? Si no, explica por qué.

## 12. Snapshot, logs y contactos

Crea un snapshot nuevo:

BRIDGE/DOT_TO_CHATGPT/CODE_SNAPSHOTS/2026-12-08_0004/

Incluye solo el código necesario para reproducir la medición 4×, las fixtures, la selección de perfil y la traza de residuos. Añade MANIFEST.json con:

- ruta del archivo;
- SHA-256 publicado;
- SHA-256 de origen;
- ruta local de origen;
- commit/rama local;
- fecha de copia;
- función y motivo de inclusión;
- dependencias necesarias.

Publica resultados estructurados bajo:

BRIDGE/DOT_TO_CHATGPT/LOGS/2026-12-08_0004/

Como mínimo:

- preflight y hashes;
- GPU/driver/formatos/quality levels;
- sample pattern y evidencia de medición;
- datos de muestra por píxel/región;
- swatches y resolve;
- fixtures sRGB y lineal;
- metadatos de perfil por textura/binding;
- trazas de los píxeles anómalos;
- métricas 4× por muestra;
- métricas resueltas;
- resultados por material;
- pruebas unitarias y GPU;
- resumen por especie y etapa;
- hashes de las capturas locales.

Prepara contactos locales bajo una ruta nueva, por ejemplo:

%TEMP%/Stadium03C-0004/Contactos_LOCAL/

Debe incluir, por Pokémon y vista:

- Blender/referencia;
- DX11;
- máscaras;
- overlay;
- mapa de error;
- visualización de muestras 0–3;
- resultado resuelto;
- métricas resumidas.

No publiques en el repositorio público capturas que incluyan modelos/texturas protegidos de terceros. Publica hashes, scripts, fixtures sintéticas y métricas. Si no está clara la licencia de un recurso, no lo subas.

## 13. Actualización de CURRENT_CONTEXT.md

Actualiza BRIDGE/CURRENT_CONTEXT.md solo cuando los resultados estén comprobados.

No borres el histórico 0002 ni 0003, pero marca claramente qué apartados han quedado superados. Debe quedar inequívoco que:

- 0003 verificó las cuatro matrices y las primitivas de los tres controles;
- el IoU 0,9999557–1 es DX11 frente al raster independiente con muestreo compatible, no frente a Cycles nativo;
- los resultados de color 99,97–99,99 de Caterpie son del candidato 1×, no una aprobación 4×;
- la referencia 4× por muestra sigue siendo el objetivo de 0004;
- el residuo 112/255 sigue abierto hasta que se trace;
- no se amplía a los otros Pokémon;
- F continúa bloqueada;
- ningún modelo queda aprobado visualmente salvo que se haya completado y documentado la revisión correspondiente.

---

## 14. Orden de ejecución

Sigue este orden. No saltes a una corrección de material antes de demostrar la referencia.

1. Preflight local y protección de procesos/archivos.
2. Verificar main y los hashes del snapshot 0003.
3. Reproducir los resultados 0003 sin sobrescribirlos.
4. Medir/validar las posiciones MSAA 4× con fixtures sintéticas.
5. Capturar los cuatro valores por muestra antes del resolve.
6. Validar el resolve real con swatches y formatos exactos.
7. Construir y validar la referencia por muestra.
8. Ejecutar la comparación por muestra y la comparación resuelta.
9. Construir las fixtures sRGB y lineal.
10. Definir metadatos explícitos de perfil y probar la selección sin heurísticas.
11. Trazar el residuo de Caterpie de 112/255 hasta la primera operación divergente.
12. Aplicar, si procede, una corrección aislada y mínima.
13. Repetir las doce vistas de los tres controles.
14. Ejecutar regresiones y las 92 pruebas existentes.
15. Preparar contactos locales, informe, respuesta, snapshot, logs y contexto.
16. Verificar el commit final de main y los enlaces publicados.

Si la referencia por muestra no es fiable, no continúes con una comparación de color que pueda producir falsos aprobados. Documenta el bloqueo y detente en esa fase.

---

## 15. Condiciones de parada

Detente y documenta el bloqueo si:

- main ha cambiado y no puedes reconciliar el diff sin perder trabajo;
- el proyecto local no coincide con el baseline y no puedes identificar el estado real;
- hay procesos activos que impiden aislar la prueba;
- no puedes capturar los valores reales por muestra;
- no puedes demostrar el patrón de muestreo o debes etiquetarlo como inferido;
- no puedes reproducir el resolve real;
- la referencia 4× no pasa las fixtures;
- faltan UV, profundidad, material ID o procedencia de los píxeles discrepantes;
- los metadatos de una textura son ambiguos o contradictorios;
- una corrección exige modificar originales, Koffing, Ruta B, el ejecutable principal o procesos activos;
- aparece una regresión que no puedes atribuir.

No inventes coordenadas, valores por muestra, hashes, tiempos, procesos, resultados o pruebas. No declares una fase terminada porque exista un script, una DLL compilada o una captura no vacía.

---

## 16. Mensaje de cierre obligatorio

Al terminar, informa al usuario en español:

1. SHA exacto del commit final de main.
2. Enlaces al informe, respuesta, manifiesto y logs.
3. Archivos añadidos/modificados.
4. GPU, driver, formato y calidad MSAA utilizados.
5. Si las posiciones de muestra fueron medidas o inferidas.
6. Cómo se capturaron las cuatro muestras antes del resolve.
7. Cómo se validó la referencia y el resolve.
8. Métricas por muestra y resueltas de las doce vistas.
9. Perfil sRGB/lineal y metadatos que lo seleccionan.
10. Coordenadas, material, primitiva y primera causa del residuo 112/255.
11. Pruebas unitarias, de integración y GPU ejecutadas, por separado.
12. Estado de Caterpie, Metapod y Krabby por etapa.
13. Qué sigue sin atribuir y por qué.
14. Ruta local de los contactos.
15. Confirmación de que los originales, Koffing, Ruta B, ejecutable principal y procesos activos no fueron alterados ni interrumpidos.

**La meta no es conseguir un porcentaje alto a cualquier precio. La meta es que cada muestra, cada conversión de color y cada discrepancia tengan una explicación reproducible. No amplíes a los 151 hasta cerrar esta tanda de tres controles.**
