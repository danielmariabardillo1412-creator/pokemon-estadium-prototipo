# Instrucción 0002 — Auditoría correctiva de 03C y validación visual controlada

**Fecha:** 2026-12-07  
**Dirigido a:** Dot  
**Repositorio puente:** \`danielmariabardillo1412-creator/pokemon-estadium-prototipo\`  
**Rama obligatoria del puente:** \`main\`  
**Commit base de la auditoría:** \`7629d6c927cd9785a144bb35c732acf42481a5b7\`  
**Proyecto activo:** StadiumLab, fuera de este repositorio.

---

## 0. Encargo y prioridad

Esta instrucción autoriza la siguiente fase de trabajo después de la publicación de la auditoría técnica 03C.

El objetivo principal sigue siendo **conseguir que los materiales, las UV y el renderizado DX11 reproduzcan correctamente los 151 Pokémon de Stadium 1**, sin iniciar otro port, sin cambiar de motor y sin reducir el alcance.

No se considera terminado el problema porque:
- un material se reconozca;
- un subgrafo se compile;
- una UV coincida en una prueba parcial;
- un modelo se cargue o aparezca en pantalla;
- una DLL compile;
- una prueba termine con código de salida 0.

Hay que demostrar por separado la integridad de la fuente, la interpretación del material, la correspondencia UV, el dibujo DX11 y la fidelidad visual.

### Orden de prioridad

1. Corregir la contabilidad y trazabilidad de los recibos de DX11.
2. Corregir la selección de la salida activa del material.
3. Endurecer la comprobación de cobertura de UV, objetos y primitivas.
4. Completar las dependencias de código y las evidencias necesarias para reproducir la auditoría.
5. Validar en GPU el nuevo encuadre con Caterpie, Metapod y Krabby.
6. Solo después, continuar ampliando el soporte de los materiales pendientes y la validación del catálogo.

No empieces por añadir nodos nuevos ni por retocar iluminación. Primero hay que saber con certeza qué está pasando y qué está realmente probado.

---

## 1. Fuentes que debes leer antes de actuar

Sincroniza el puente desde \`main\` y lee, en este orden:

1. \`README.md\`
2. \`BRIDGE/README.md\`
3. \`BRIDGE/CURRENT_CONTEXT.md\`
4. \`BRIDGE/CHATGPT_TO_DOT/INSTRUCTIONS/0001_INICIO_DOT.md\`
5. Este documento.
6. \`BRIDGE/DOT_TO_CHATGPT/REPORTS/2026-12-07_03C_STADIUMLAB.md\`
7. \`BRIDGE/DOT_TO_CHATGPT/CODE_SNAPSHOTS/2026-12-07_03C/MANIFEST.json\`
8. Los logs de \`BRIDGE/DOT_TO_CHATGPT/LOGS/2026-12-07_03C/\` relacionados con conciliación, triángulos, encuadre y pruebas públicas.
9. Los archivos fuente citados en cada hallazgo de esta instrucción.

El commit de referencia publicado es \`7629d6c927cd9785a144bb35c732acf42481a5b7\`. Si \`main\` ha avanzado, registra el nuevo SHA y revisa el diff antes de continuar. No des por hecho que el código local coincide con el snapshot publicado.

**El puente es documentación y material de revisión, no el repositorio del juego.** No reconstruyas el prototipo antiguo ni introduzcas aquí código de juego ajeno a la función del puente.

---

## 2. Protección del proyecto activo y del trabajo en curso

Antes de cualquier modificación en StadiumLab:

1. Comprueba la ruta real del proyecto activo. La última ruta comunicada es \`F:/StadionLab/StadiumHD_Renderer_004\`; confírmala, no la des por válida sin comprobarla.
2. Registra rama, commit, \`git status\`, cambios sin commit, archivos generados relevantes y hashes de los binarios que intervienen en la prueba.
3. Comprueba qué procesos de StadiumLab, editor, Blender, compilación o validación están activos y qué archivos utilizan.
4. No detengas, reinicies, suspendas, reemplaces ni dupliques procesos activos.
5. No ejecutes \`reset --hard\`, \`clean -fd\`, checkout destructivo ni operaciones que descarten cambios locales.
6. No cambies el ejecutable principal, el renderer normal, la DLL cargada por el juego, los originales Blender, las mallas, los esqueletos, los clips ni los recursos de Koffing.
7. Si el entorno está ocupado, trabaja en un worktree, copia aislada o directorio de auditoría independiente. No escribas en archivos que el proceso activo esté usando.
8. Compila el host de diagnóstico y sus DLL en una ruta independiente, con nombres y hashes distintos de los del host normal.
9. Si no puedes aislar una operación sin tocar el trabajo activo, detente en esa operación y documenta el bloqueo. No improvises.

Se autoriza investigar y preparar correcciones en el entorno aislado. **No se autoriza sustituir automáticamente el renderer de producción ni integrar cambios no revisados en el ejecutable principal.**

Mantén el repositorio puente exclusivamente en \`main\`. Los cambios de StadiumLab deben permanecer separados del puente hasta que estén probados y documentados. No crees ramas nuevas en el puente.

---

## 3. Estado de partida: cifras y significado correcto

Utiliza estas cifras como referencia de la entrega 03C, no como prueba de que todo esté aprobado:

| Métrica | Valor publicado |
|---|---:|
| Modelos del catálogo en la conciliación | 150 |
| Subgrafos/materiales del corpus | 677 |
| Base anterior reconocida | 451 |
| Ganancias contabilizadas | 148 |
| Total reconocido | **599/677** |
| Pendientes por primer bloqueo | 78 |
| Especies con alguna ganancia | 52 |
| Triángulos XYZUV emparejados | 110.341 |
| Primitivas incluidas en esa prueba | 183 |
| Especies de la prueba de triángulos | 9 |

La conciliación de UV registra:
- \`UV_Mix\`: 36 pares previstos y 36 contabilizados.
- \`UV_World_Mix\`: 151 pares previstos y 112 contabilizados.
- \`UV_World_Mix.missing_from_draw\`: aparece vacío en el JSON actual.

**No interpretes ese array vacío como prueba de que los 151 pares se dibujaron.** El script actual omite varios estados con \`continue\` antes de registrarlos como ausentes. Hay 39 pares previstos que no aparecen entre los 112 contabilizados; su estado individual debe reconstruirse. No declares que los 39 fallaron el dibujo: algunos pueden no tener testigo, tener testigo inválido, recibo reutilizado o haber quedado fuera por otra condición. Hay que clasificarlos uno a uno.

El informe también comunica 53 trabajos en la pasada WorldMix: 43 recibos candidatos DX11, 9 reutilizaciones y un control sin encuadre válido. No confundas esos **trabajos/entradas de cola** con los **151 pares especie-material** de la conciliación. Son unidades diferentes. Reconstruye la relación entre ambos recuentos con los datos reales.

Los 78 pendientes por primer bloqueo son:
- 42: proyección, fuente UV o socket no soportado;
- 16: salida \`ShaderNodeValToRGB:Color\`;
- 7: BSDF que no es la salida Surface;
- 3: salida \`ShaderNodeMix:Result\`;
- 3: socket con múltiples enlaces;
- 3: emisión no soportada por el perfil;
- 2: ausencia de BSDF único;
- 2: HSV no neutral con ganancia.

Estos motivos son la primera causa asignada por el inventario; pueden existir causas encadenadas. No los trates como categorías necesariamente independientes ni empieces a implementar todos a la vez.

### Estado visual conocido

- Caterpie: comparación parcial con 99,78 % de píxeles interiores dentro de dos niveles de diferencia, pero el encuadre está recortado.
- Metapod: IoU de silueta 0,998629 y 203.496 píxeles interiores comunes dentro de dos niveles, pero el encuadre también está recortado.
- Krabby: cuatro vistas de control vacías aunque el proceso terminó con código 0.
- El host experimental de encuadre se compiló, pero todavía no está acreditado mediante una prueba GPU.

Estos resultados no conceden aprobación visual a ninguno de los tres modelos.

---

# FASE A — Reconciliación fiable de los recibos DX11

## A1. Archivo principal

Revisa:

\`BRIDGE/DOT_TO_CHATGPT/CODE_SNAPSHOTS/2026-12-07_03C/hd004/Continuidad/BiochaoPhase03C/reconcile_uv_draws.py\`

También:
- \`UV_Mix/Queue.json\`
- \`UV_World_Mix/Queue.json\`
- los \`Witness.json\` de cada candidato;
- los recibos DX11 a los que apuntan;
- \`Audit.json\`;
- \`UV_Draw_Reconciliation.json\`.

El script actual hace \`continue\` si:
- no existe \`Witness.json\`;
- el estado no es \`candidate_dx11\`;
- el \`dex\` del testigo no coincide;
- el recibo está fuera de la carpeta permitida;
- el recibo no existe.

En varios de esos casos no registra ningún estado alternativo. Después, \`missing_from_draw\` solo se calcula para los testigos que han superado esos filtros. Por eso el resultado actual puede mostrar una lista vacía de ausentes sin demostrar cobertura completa.

## A2. Nuevo modelo de estados

Implementa una conciliación explícita, con un registro por trabajo de cola y otro por par único \`(dex, material)\`.

Como mínimo, cada trabajo debe acabar en uno de estos estados:

- \`valid_draw_receipt\`: testigo y recibo válidos; el material aparece en la lista de programas dibujados.
- \`valid_receipt_not_drawn\`: testigo y recibo válidos, pero el material esperado no aparece en el dibujo.
- \`missing_witness\`: no existe el testigo esperado.
- \`invalid_witness_json\`: JSON ilegible o esquema inválido.
- \`wrong_witness_status\`: estado distinto del requerido.
- \`witness_dex_mismatch\`: identidad de especie incorrecta.
- \`missing_receipt\`: el testigo apunta a un recibo que no existe.
- \`receipt_path_rejected\`: ruta fuera del directorio permitido, traversal o ruta no verificable.
- \`invalid_receipt_json\`: recibo ilegible o con estructura incorrecta.
- \`receipt_identity_mismatch\`: el recibo pertenece a otra especie, modelo, build o fuente.
- \`reused_receipt\`: reutilización legítima, con referencia al recibo original y prueba de que sigue correspondiendo al mismo modelo/material.
- \`invalid_frame_or_capture\`: el proceso no produjo una captura válida; no lo confundas con un material no dibujado.
- \`duplicate_queue_entry\`: entrada repetida; conservar su procedencia sin contar dos veces.
- \`conflicting_receipts\`: dos recibos incompatibles para el mismo par; no elegir uno arbitrariamente.
- \`not_applicable\`: trabajo sin pares nuevos que conciliar, con motivo explícito.

Puedes añadir estados si la estructura real lo requiere, pero no elimines ni agrupes los anteriores sin justificarlo.

## A3. Validaciones obligatorias

Para cada testigo y recibo:

1. Validar el esquema y los tipos de todos los campos usados.
2. Validar que el \`dex\`, nombre de material, identidad del modelo y fuente coinciden con la cola y el inventario.
3. Resolver la ruta del recibo y comprobar que permanece dentro del directorio autorizado del trabajo. Rechazar traversal y rutas externas.
4. Comprobar existencia, tamaño y SHA-256 del recibo, cuando el formato disponga de esos datos.
5. Comprobar que \`visible_graph_programs\` es una lista de strings, sin aceptar silenciosamente valores incorrectos.
6. Comprobar el identificador de build/host y el hash de la DLL o fuente que generó el recibo, si están disponibles.
7. Comprobar que el recibo reutilizado corresponde al mismo GLB, material, fuente y versión de programa. Una reutilización no se valida únicamente porque el nombre coincida.
8. Detectar duplicados y conflictos sin incrementar el contador dos veces.
9. Mantener la procedencia completa: familia, entrada de cola, especie, material, testigo, recibo, hashes y estado.
10. No convertir ausencia de evidencia en evidencia de ausencia de dibujo.

## A4. Salidas que debe producir la conciliación

Genera un JSON legible por máquina y un resumen humano con:

- número de entradas de cola;
- número de pares especie-material previstos;
- número de pares únicos;
- número de testigos presentes, ausentes e inválidos;
- recibos nuevos, reutilizados, inválidos y ausentes;
- pares dibujados;
- pares con recibo válido pero no dibujados;
- pares sin evidencia suficiente;
- duplicados;
- conflictos;
- totales por familia;
- totales por especie;
- totales por material;
- lista exacta de cada uno de los 39 pares actualmente no contabilizados;
- razón de exclusión de cada par.

Debe cumplirse una identidad contable explícita: cada par previsto debe estar en exactamente una categoría final, salvo duplicados que se relacionan con el par canónico pero no vuelven a sumarse. Si una entrada no se puede clasificar, el script debe fallar con un error visible o asignarla a \`unclassified_error\`; nunca omitirla.

El resultado debe permitir reconstruir por qué 151 pares previstos producen 112 contabilizados y qué ocurrió con el resto.

## A5. Pruebas unitarias sintéticas

Añade fixtures sintéticos sin modelos ni texturas de terceros. Como mínimo prueba:

1. Testigo válido y recibo con el material dibujado.
2. Testigo válido y recibo donde falta el material.
3. Testigo ausente.
4. JSON de testigo truncado.
5. Estado incorrecto.
6. \`dex\` incorrecto.
7. Ruta relativa válida.
8. Ruta que intenta salir del directorio permitido.
9. Recibo inexistente.
10. JSON de recibo truncado.
11. Lista \`visible_graph_programs\` con tipo incorrecto.
12. Recibo con identidad de GLB incorrecta.
13. Reutilización válida del mismo artefacto.
14. Reutilización de un artefacto de otro modelo.
15. Entrada duplicada en una misma cola.
16. Mismo par en dos familias, con deduplicación y procedencia preservada.
17. Dos recibos incompatibles para el mismo par.
18. Trabajo con varios materiales, unos dibujados y otros no.
19. Trabajo sin ganancias aplicables.
20. Captura inválida aunque el proceso haya devuelto código 0.

Cada test debe fallar antes de la corrección cuando corresponda y pasar después. Incluye la salida completa de la ejecución.

### Criterio de aceptación A

No se acepta la fase hasta que:
- los 151 pares previstos estén clasificados;
- no haya pares desaparecidos por \`continue\`;
- se explique la relación entre las 53 entradas de trabajo y los pares especie-material;
- se reconcilien los 599/677 con una contabilidad que pueda auditarse;
- los tests cubran todos los estados anteriores;
- el resumen no presente un recibo como aprobación visual.

---

# FASE B — Selección correcta de la salida activa del material

## B1. Hallazgo concreto

Revisa:

\`.../BiochaoMaterialGraph/compile_graph.py\`

y:

\`.../BiochaoPhase03C/extract_contract.py\`

El contrato RNA recoge propiedades como \`is_active_output\` y \`target\`. Sin embargo, el compilador de grafos no utiliza actualmente esa información para seleccionar de forma explícita la salida activa.

En \`Graph.compile()\`:
- se recopilan los nodos \`ShaderNodeOutputMaterial\`;
- la ruta especial de grupos exige una única salida;
- la ruta general acepta un BSDF si encuentra una conexión a Surface de cualquier nodo Output Material.

La última condición puede aceptar un Principled conectado a una salida inactiva, aunque otra salida sea la que Blender utiliza para el motor/perfil de render que se está reproduciendo.

No presupongas que todos los materiales tienen una sola salida ni que \`is_active_output\` sin contexto de \`target\` resuelve todos los casos.

## B2. Investiga primero la semántica real

Utiliza Blender 5.1.2, que es la versión declarada por el perfil.

Determina y documenta:
- qué motor o perfil de Blender se usa para la referencia visual;
- cómo se elige la salida de material activa para ese motor;
- cómo interactúan \`is_active_output\` y \`target\`;
- qué sucede si existen salidas para distintos motores;
- cómo se comportan las salidas de grupo;
- qué campos exactos devuelve RNA en los materiales reales examinados.

No inventes reglas a partir de los nombres de los campos. Confirma la semántica en Blender 5.1.2 y en una escena sintética reproducible.

## B3. Corrección requerida

Modifica el contrato y el compilador para que:

1. La salida seleccionada sea la activa para el motor/perfil que se está auditando.
2. Se conserve en el recibo el nombre, tipo, target, estado activo y conexión Surface de la salida elegida.
3. No se utilice una salida inactiva como sustituto silencioso.
4. Si no hay una salida seleccionable inequívoca, el material quede como no soportado con una causa explícita.
5. Si la salida activa conduce a un shader no soportado, se registre ese shader como bloqueo. No busques otro Principled más cómodo en una salida inactiva.
6. Si la salida activa conduce a un grupo, se valide la identidad de la instancia, el grupo, su salida y el BSDF final.
7. Si hay varias salidas válidas por target, la selección sea determinista y documentada.
8. El compilador falle de forma segura ante un contrato antiguo que no contenga los datos necesarios para decidir qué salida es la activa. No debe inferirlos.

No elimines la ruta de grupos que ya funciona. Amplía las pruebas sin romper sus casos válidos.

## B4. Pruebas unitarias obligatorias

Incluye como mínimo:
- una salida activa y un Principled conectado;
- una salida inactiva conectada y otra activa no conectada;
- una salida inactiva con Principled y una activa con shader no soportado;
- dos salidas para targets diferentes;
- dos salidas con target equivalente y selección ambigua;
- ninguna salida activa para el perfil seleccionado;
- salida activa con Surface vacío;
- salida activa con grupo válido;
- salida activa con grupo sin cierre inequívoco;
- grupo válido conectado solo a una salida inactiva;
- salida activa con volumen u otra entrada no soportada;
- contrato RNA ausente o desactualizado.

Cada caso debe registrar qué salida se seleccionó y por qué.

### Criterio de aceptación B

Ningún material puede contabilizarse como compatible si el compilador no ha demostrado que interpreta el cierre de la salida activa correcta para el perfil de referencia.

---

# FASE C — Cobertura completa y fiable de UV, objetos y primitivas

## C1. Archivos que debes revisar

- \`.../BiochaoPhase03C/uv_witness.py\`
- \`.../BiochaoPhase03C/diagnose_triangle_residuals.py\`
- \`.../BiochaoPhase03C/compare_uv_channels.py\`
- \`.../BiochaoPhase03C/extract_contract.py\`
- \`.../BiochaoMaterialGraph/uv_program.py\`
- exportador GLB y construcción de primitivas del importador.

## C2. Problema de cobertura

En \`verify_primitive_uv0()\` se recorren los nodos del GLB que contienen malla. Se valida cada objeto encontrado frente a su testigo, pero el retorno final no demuestra por sí solo que **todos los objetos de malla esperados en la fuente** estén presentes. La función puede devolver verdadero con cobertura parcial si ha encontrado al menos un objeto válido.

En modo \`per_material\`, la función devuelve los materiales examinados que no aparecen entre los mismatches; eso tampoco debe interpretarse como prueba de que todos los objetos y materiales esperados están cubiertos.

En \`diagnose_triangle_residuals.py\` existen condiciones que dejan fuera datos, por ejemplo:
- número de capas UV distinto de uno;
- primitivas que no son triángulos;
- primitivas sin \`TEXCOORD_0\`;
- materiales sin caras correspondientes en la fuente.

No es necesariamente incorrecto excluir un caso no soportado, pero sí es incorrecto ocultar la exclusión o presentar el resultado parcial como cobertura completa.

## C3. Contrato de cobertura nuevo

Construye un inventario de referencia de la fuente y otro del GLB. Debe haber correspondencia explícita para:

- cada objeto de malla;
- cada nodo de escena que instancia esa malla;
- cada mesh;
- cada primitive;
- cada material asignado;
- cada canal UV requerido por el material;
- cada conjunto de triángulos/corners utilizado en la comparación.

El resultado debe distinguir:

- \`matched\`;
- \`missing_in_glb\`;
- \`missing_in_source_witness\`;
- \`duplicate_source_object\`;
- \`duplicate_glb_node\`;
- \`primitive_count_mismatch\`;
- \`material_assignment_mismatch\`;
- \`uv_channel_missing\`;
- \`uv_channel_not_verified\`;
- \`unsupported_topology\`;
- \`unsupported_accessor\`;
- \`invalid_index\`;
- \`coordinate_space_mismatch\`;
- \`triangle_mismatch\`;
- \`ambiguous_match\`;
- \`explicitly_excluded\`.

No utilices una sola variable booleana para representar cobertura, coincidencia UV y aprobación visual.

## C4. Validaciones técnicas

1. Compara los objetos esperados de la fuente con los objetos/nodos encontrados en el GLB. Informa de los que falten y de los duplicados.
2. Comprueba el número de primitivas por objeto y la asignación de material de cada primitiva.
3. Comprueba que cada canal UV que utiliza un material existe y corresponde al canal correcto. No supongas que UV0 siempre es el canal activo.
4. Distingue UV0 de UV1, UV2 y canales adicionales. Si solo se valida UV0, el informe debe decir literalmente que solo se validó UV0.
5. Conserva el emparejamiento por esquina: una bolsa de valores UV coincidentes no demuestra que la UV esté asignada a la cara/corner correcto.
6. Comprueba los índices y límites de los accessors: buffer, bufferView, byteOffset, byteStride, byteLength, count, componentType, sparse y tipo de atributo. Rechaza explícitamente los formatos que el verificador no soporta.
7. Valida índices dentro del rango de vértices y el modo de primitivas.
8. Mantén por separado la correspondencia en espacio local y en espacio de escena.
9. Documenta las conversiones de ejes y la inversión de V que aplica Blender/exportador/GLB.
10. Si hay malla skinned, no mezcles una posición de reposo en espacio local con una posición transformada por huesos en espacio de escena. Define exactamente la pose y el espacio usado en cada prueba.
11. Si una prueba ignora winding u orden de esquinas, declara ese límite. La igualdad de multiconjuntos de triángulos ignorando winding no demuestra por sí sola la orientación visual ni la normal correcta.
12. No alteres pesos, esqueleto, clips o geometría para conseguir que una prueba UV pase.

## C5. Revisión de \`diagnose_triangle_residuals.py\`

Mantén el matching biyectivo de triángulos XYZUV y el umbral publicado de 1e-6 como referencia inicial, salvo que una prueba justifique cambiarlo.

Añade un recuento explícito de:
- objetos de fuente esperados;
- objetos procesados;
- objetos excluidos;
- primitivas esperadas/procesadas/excluidas;
- triángulos esperados/procesados/matched;
- materiales esperados/procesados;
- canales UV esperados/verificados;
- razón de cada exclusión.

No ocultes casos mediante \`continue\` sin añadirlos al informe de exclusiones.

Si se informa de un emparejamiento único, documenta qué significa exactamente la métrica de ambigüedad y qué condiciones matemáticas se han comprobado. No conviertas una coincidencia de valores en una afirmación de topología o renderizado completo.

## C6. Pruebas sintéticas obligatorias

Prepara fixtures pequeños con:
- un objeto y una primitiva correctos;
- un objeto de fuente ausente en GLB;
- un nodo GLB duplicado;
- dos primitivas con material intercambiado;
- canal UV0 correcto y canal UV0 equivocado;
- material que utiliza UV1;
- objeto con varias capas UV;
- accesor sin índices;
- accessor indexado con tipo válido;
- índice fuera de rango;
- accessor con byteOffset/stride incorrecto;
- accessor sparse no soportado;
- triángulo duplicado;
- triángulo ausente;
- vértices coincidentes con UV distintas;
- transformación de objeto no identidad;
- conversión de ejes y V;
- malla skinned comparada en reposo y en una pose definida;
- winding invertido;
- dos candidatos UV dentro de la tolerancia.

### Criterio de aceptación C

La prueba solo puede devolver cobertura completa cuando el 100 % de los objetos, primitivas, materiales y canales requeridos estén clasificados. Los elementos excluidos deben aparecer en un listado explícito y no contar como verificados.

---

# FASE D — Completar el paquete de reproducción y las dependencias de auditoría

## D1. Problema

El informe 03C cita componentes que no aparecen en el manifiesto público de 31 archivos o no están disponibles en el snapshot publicado. Entre los ejemplos que deben comprobarse están:

- \`BiochaoMaterialGraph/extract_sample.py\`, importado por \`BiochaoPhase03/extract.py\`;
- \`BiochaoAudit/blend_inventory.py\`, utilizado por el extractor;
- \`BiochaoPhase03B/run.py\`;
- \`BiochaoReusePilot/compare_koffing.py\`;
- \`BiochaoReusePilot/compare_catalog.py\`;
- \`BiochaoKoffingClose/DiligentPilot/mesh.cpp\`;
- \`Renderer/hd_scene.hpp\`;
- \`Renderer/texture_binding.hpp\`.

Esta lista es una lista de comprobación, no una afirmación de que todas esas rutas existan literalmente en la copia actual. Localiza las rutas reales y comprueba su uso antes de copiarlas.

## D2. Inventario de dependencias

Recorre los imports/includes y los comandos de ejecución de los scripts que forman el camino reproducible de:
- extracción Blender;
- creación de contrato RNA;
- exportación GLB;
- compilación de material;
- generación HLSL;
- creación de texturas de prueba;
- binding DX11;
- recibo de dibujo;
- conciliación;
- matching UV/triángulos;
- captura Blender/DX11;
- scoring de imagen;
- compilación del host aislado.

Publica un inventario que indique por cada dependencia:
- ruta original exacta;
- SHA-256 del archivo original;
- commit/revisión local de origen;
- función;
- quién la importa o ejecuta;
- si se ha incluido en el puente;
- motivo de inclusión o exclusión;
- dependencias externas y versiones.

No copies recursos de terceros para resolver una dependencia de código. No subas ROMs, modelos, texturas, GLB, BLEND, ejecutables, dumps ni material cuya redistribución no esté autorizada.

## D3. Reproducibilidad

Para cada prueba pública, registra:
- versión exacta de Python;
- versión de Blender, si se usa;
- versión del compilador y toolchain;
- dependencias Python/C++;
- sistema operativo;
- comando exacto;
- directorio de trabajo esperado;
- variables de entorno relevantes;
- hashes de fuentes, ejecutables y DLL;
- stdout/stderr;
- exit code;
- resultado esperado y resultado real.

Las rutas locales pueden documentarse como configuración de entorno, pero no conviertas una ruta absoluta de una máquina en una falsa ruta portable.

Separa:
- prueba sintética reproducible desde el repositorio puente;
- prueba local que requiere StadiumLab y recursos legítimos;
- prueba GPU que requiere Windows/DX11;
- resultado histórico que no se puede volver a reproducir con los archivos públicos.

Si una prueba no se puede reproducir desde el puente, dilo expresamente.

## D4. Archivos que debes publicar

Añade:
- un inventario de dependencias del snapshot;
- los archivos fuente propios que falten y sean estrictamente necesarios;
- los tests sintéticos nuevos;
- los resultados de las pruebas;
- un manifiesto actualizado con SHA-256 y ruta original;
- una guía de reproducción por niveles.

No subas una carpeta entera por comodidad. Revisa cada archivo antes de publicarlo.

### Criterio de aceptación D

Un revisor debe poder determinar qué se puede ejecutar solo con el puente, qué requiere StadiumLab y qué requiere recursos/entorno local, sin adivinar dependencias ni rutas.

---

# FASE E — Validación GPU del encuadre y de las comparativas Blender/DX11

Esta fase empieza cuando A, B y C tienen resultados fiables. Se puede preparar en paralelo en un host aislado si no interfiere con esos trabajos, pero no debe declararse superada hasta que existan capturas GPU válidas.

## E1. Controles obligatorios

Repite como mínimo:
- Caterpie;
- Metapod;
- Krabby.

No sustituyas Krabby por otra especie: su salida vacía es un caso que hay que diagnosticar.

## E2. Preparación

Antes de capturar:

1. Comprueba el hash de la fuente GLB y del modelo Blender.
2. Comprueba el hash de la DLL y del host de diagnóstico.
3. Comprueba el recibo de compilación del host de encuadre.
4. Confirma que el host utilizado es el aislado, no el host normal.
5. Comprueba que se carga el modelo y que se envían primitivas a DX11.
6. Registra el número de objetos, primitivas, materiales y draw calls.
7. Registra la pose, clip, tiempo y transformaciones.
8. Registra el viewport de 900×650 usado por la comparación 03C, o documenta cualquier cambio justificado.
9. Registra matriz de cámara, proyección, FOV/ortográfica, near/far, aspecto y orientación.
10. Registra perfil de color, transferencia, clear color, profundidad, alpha, filtrado y estado de iluminación.

No cambies la cámara de Blender y la de DX11 por separado para hacer que cada imagen “quepa”. Calcula una política determinista de encuadre a partir de los mismos límites del modelo y aplica la misma transformación/cámara a ambos lados.

## E3. Comparación en dos niveles

### Nivel 1: geometría y encuadre

Usa un pase neutro de diagnóstico:
- color plano;
- sin iluminación que oculte diferencias;
- mismo fondo;
- misma resolución;
- misma pose;
- misma cámara;
- mismos límites y transformación;
- misma regla de alpha/silueta.

Comprueba:
- imagen no vacía;
- silueta completa;
- ausencia de clipping en los cuatro bordes;
- margen mínimo propuesto del 3 % del viewport;
- bounding box de píxeles no-background;
- IoU de silueta;
- diferencias de máscara y número de píxeles interiores.

Como umbral inicial de ingeniería, utiliza IoU ≥ 0,995 cuando ambos renders representan la misma geometría y el mismo encuadre. Si la rasterización hace que el umbral no sea apropiado, presenta la evidencia y justifica el umbral revisado; no lo cambies para ocultar un fallo.

### Nivel 2: materiales

Solo después de superar el nivel 1, compara:
- color base;
- canales de textura;
- ojos y pupilas;
- máscaras;
- manchas y patrones;
- transparencias y bordes;
- asignación de material por primitiva;
- UV efectivamente utilizadas.

Registra por separado el error del interior común, los bordes, la silueta y el alpha. Como objetivo inicial del pase de color plano, informa del porcentaje de píxeles interiores cuya diferencia máxima por canal es ≤2/255. El 99,5 % puede utilizarse como umbral provisional de revisión, no como aprobación universal de todos los materiales.

No compenses errores de interpretación cambiando colores originales, gamma, exposición, iluminación o texturas.

## E4. Diagnóstico específico de Krabby

Una imagen vacía con exit code 0 no es un resultado correcto.

Aísla y determina si la causa es:
- modelo no cargado;
- escena sin nodo de malla;
- primitivas no construidas;
- draw calls cero;
- cámara fuera de límites;
- clipping near/far;
- escala/origen incorrectos;
- alpha o profundidad;
- materiales no enlazados;
- viewport/RTV/DSV incorrectos;
- captura de un frame equivocado;
- error del pipeline DX11.

Cada hipótesis debe tener una prueba que la confirme o descarte. No etiquetes el problema como material hasta demostrar que la geometría se dibuja y que la cámara la contiene.

## E5. Ángulos y evidencias

Reproduce los cuatro ángulos que ya usa el banco de pruebas, si están definidos en sus recibos. Registra sus nombres y matrices. Si el banco no conserva esa definición, recupérala del código o de los metadatos locales; no inventes que dos ángulos son equivalentes.

Por cada especie y ángulo conserva:
- PNG Blender;
- PNG DX11;
- máscara de silueta;
- mapa de diferencia;
- JSON QA;
- matrices de cámara/proyección;
- pose/clip/tiempo;
- hashes de fuentes y ejecutables;
- log de carga y draw calls;
- resultado de clipping y bounding box.

Las imágenes completas de modelos/texturas de terceros permanecen en local mientras no se verifiquen derechos de redistribución. En el puente público puedes publicar métricas, hashes, scripts y resultados sintéticos. No publiques assets protegidos para facilitar la revisión.

### Criterio de aceptación E

Caterpie, Metapod y Krabby deben producir imágenes válidas, no vacías, completas y comparables con una cámara común. Un modelo que supera el encuadre todavía no queda aprobado en materiales. La aprobación visual exige revisión de todos los elementos relevantes y de las vistas requeridas.

---

# FASE F — Reanudar el trabajo sobre los 78 subgrafos pendientes

Esta fase no debe adelantarse a la corrección de la contabilidad y de la salida activa.

Cuando A–E estén cerradas:

1. Regenera el inventario de los 677 subgrafos con el compilador corregido.
2. Compara el nuevo resultado con 599/677 y explica cualquier cambio.
3. No cuentes dos veces materiales ni subgrafos.
4. Agrupa bloqueos por operación común, no solo por especie.
5. Prioriza la familia que desbloquee más materiales sin aumentar el riesgo de regresión.
6. Implementa una familia de nodos/operaciones cada vez.
7. Usa Blender 5.1.2 como referencia de semántica.
8. Añade test CPU de la expresión, test HLSL y prueba DX11 real.
9. Mantén los casos no soportados en modo fail-closed.
10. Repite el conjunto de regresión anterior después de cada cambio.
11. Comprueba especialmente los materiales de ojos, pupilas, máscaras, manchas, patrones y transparencia.
12. No cambies iluminación global, BRDF, gamma ni texturas para maquillar una traducción incorrecta.

No es necesario resolver los 78 en un solo cambio. Sí es necesario conservar el objetivo final de los 151 Pokémon y no declarar el alcance reducido.

---

## 4. Contrato de resultados: categorías que nunca deben mezclarse

En todos los informes y tablas utiliza categorías independientes:

1. **Fuente identificada:** el material/objeto existe y su origen está fijado por hash.
2. **Grafo extraído:** los nodos, sockets, enlaces y valores están registrados.
3. **Salida activa verificada:** el cierre que utiliza el perfil de referencia está identificado.
4. **Grafo compatible:** el subconjunto de operaciones se puede traducir sin aproximaciones ocultas.
5. **UV verificadas:** canal, transformación, objeto, material y corners están comprobados.
6. **GLB validado:** geometría, primitivas, asignaciones y hashes corresponden.
7. **Dibujo DX11 acreditado:** existe recibo válido y el material fue enviado al pipeline.
8. **Render no vacío:** la captura contiene el modelo.
9. **Encuadre aprobado:** el modelo está completo y la cámara está documentada.
10. **Material visualmente comparado:** Blender y DX11 se compararon en condiciones equivalentes.
11. **Modelo visualmente aprobado:** todas las comprobaciones necesarias están superadas y existe revisión visual.

No uses “validado”, “correcto”, “completo” o “aprobado” sin indicar cuál de estas categorías se ha conseguido.

---

## 5. Protocolo de cambios y regresiones

Para cada corrección:

1. Identifica el defecto y el archivo responsable.
2. Explica por qué el comportamiento actual es incorrecto, con referencia a código y resultado.
3. Conserva un baseline reproducible.
4. Prepara el cambio en el entorno aislado.
5. Añade tests que fallen antes y pasen después.
6. Ejecuta los tests unitarios y de integración afectados.
7. Ejecuta las regresiones de las especies/materiales ya verificados.
8. Compara los hashes y resultados con el baseline.
9. Registra cualquier cambio de comportamiento.
10. Si aparece una regresión, revierte solo el cambio aislado o corrígelo; no restaures archivos ajenos ni borres trabajo concurrente.
11. Publica el diff y los resultados para revisión.
12. No integres en el ejecutable principal sin una decisión explícita posterior.

Cada parche debe tener alcance pequeño. No combines en una misma modificación conciliación, intérprete de materiales, UV, iluminación y cámara.

---

## 6. Entregables obligatorios en el puente

Publica en \`main\`, sin sobrescribir los documentos 03C anteriores:

### 6.1 Informe de ejecución

Un nuevo informe fechado en:

\`BRIDGE/DOT_TO_CHATGPT/REPORTS/\`

Debe incluir:
- resumen ejecutivo;
- baseline y SHA de origen;
- estado real de StadiumLab al empezar;
- fases A–F y estado de cada una;
- hallazgos confirmados;
- hipótesis aún abiertas;
- cambios realizados;
- pruebas y resultados;
- regresiones;
- limitaciones;
- decisión sobre el siguiente paso.

### 6.2 Código y pruebas

Actualiza el snapshot selectivo con:
- conciliador corregido;
- compilador/contrato de salida activa;
- verificador UV;
- diagnóstico de cobertura;
- tests nuevos;
- scripts mínimos necesarios para reproducir;
- manifiesto con rutas y SHA-256.

No sustituyas las copias históricas del commit 03C: conserva la referencia anterior y crea una nueva tanda.

### 6.3 Resultados

Publica:
- JSON de conciliación completa;
- inventario de exclusiones UV;
- resultados de tests;
- recibos GPU;
- JSON QA de Caterpie, Metapod y Krabby;
- hashes de las capturas locales aunque no se publiquen las imágenes;
- listado de dependencias no publicadas y motivo.

### 6.4 Respuesta a esta revisión

Crea un documento de respuesta que conteste, uno por uno:

- A: ¿dónde estaban los 39 pares sin contabilizar y cómo quedaron clasificados?
- B: ¿qué regla de Blender 5.1.2 se implementó para elegir la salida activa y cómo se probó?
- C: ¿qué objetos, primitivas, materiales y canales UV quedaron cubiertos y cuáles excluidos?
- D: ¿qué dependencias faltaban y cuáles se pudieron publicar legalmente?
- E: ¿qué ocurrió en GPU con Caterpie, Metapod y Krabby?
- F: ¿qué familia de materiales se recomienda abordar después y por qué?

Si una fase no se pudo completar, marca \`BLOCKED\` y explica el motivo. No la marques como completada por haber preparado el código.

### 6.5 Contexto

Actualiza \`BRIDGE/CURRENT_CONTEXT.md\` únicamente cuando los nuevos resultados estén verificados. Conserva las cifras anteriores como histórico dentro del informe, no las sustituyas silenciosamente.

---

## 7. Condiciones de parada

Detente y comunica el bloqueo si:
- no puedes confirmar cuál es el proyecto local activo;
- los archivos están siendo modificados por un proceso que no puedes aislar;
- el recibo no permite identificar la DLL/build que produjo el dibujo;
- el contrato Blender no permite decidir qué salida es activa;
- faltan fuentes o dependencias necesarias para demostrar una afirmación;
- una prueba depende de recursos cuya procedencia/licencia no está clara;
- la solución requiere cambiar el ejecutable principal o detener procesos;
- una corrección introduce regresiones que no puedes explicar.

No inventes resultados, hashes, capturas, pruebas ni estados de procesos. No declares una fase terminada por haber escrito un script o compilado una DLL.

---

## 8. Mensaje de cierre que debes entregar al usuario

Cuando publiques la siguiente tanda, comunica:

1. SHA exacto del commit de \`main\`.
2. Enlaces al informe, respuesta a revisión, manifiesto y resultados.
3. Archivos nuevos y modificados.
4. Pruebas ejecutadas, con número de tests y resultado.
5. Estado A, B, C, D, E y F: \`PASS\`, \`PARTIAL\` o \`BLOCKED\`.
6. Qué se ha probado realmente en GPU.
7. Qué sigue sin estar aprobado visualmente.
8. Confirmación de que el ejecutable principal y los procesos activos no fueron interrumpidos.

**La prioridad no es aumentar rápidamente el contador 599/677. La prioridad es que cada número sea cierto, trazable y reproducible, y que las correcciones se vean realmente en pantalla.**
