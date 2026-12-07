# Stadium 1 HD: informe técnico inicial para Stadium S
Fecha: 7 de diciembre de 2026. Informe de evidencia verificable. Las fuentes y pruebas del proyecto activo se consultaron en solo lectura.

## Estado conciliado
- Rama de desarrollo: stadium-hd-audit-004 en la copia experimental de StadiumLab. El piloto de Koffing se contabiliza aparte de los 150 registros de la colección. Hay 151 modelos visibles en el editor, no 151 modelos aprobados.
- Cierre técnico de la pasada WorldMix: 53 trabajos en cola, 43 con recibo candidato DX11, 9 reutilizaron recibos previos, 1 control falló por encuadre (#098, Krabby). La primera tanda UV/Mix tenía 36 ganancias. WorldMix aporta 112 adicionales deduplicadas por especie y material, intersectadas con los programas de dibujo de DX11. Total 599/677 a partir de la base 451; faltan 78. Los 567/677 anteriores eran un corte intermedio. Hay 52 especies con al menos una ganancia entre las dos tandas. Un recibo no acredita fidelidad.
- Reparto de los 78 por primer bloqueo de la auditoría inicial: 42 UV/proyección/socket, 16 rampas de color, 7 salida que no es el BSDF de superficie, 3 Mix, 3 sockets con múltiples enlaces, 3 emisión, 2 sin BSDF único y 2 HSV no neutral. Las causas pueden encadenarse; no interpretar el reparto como diagnóstico final.
- Calibración Blender/DX11 de Caterpie y Metapod en reposo, 900×650, color base sin iluminación y proyección contrastada: ambos encuadres recortados. IoU de máscara Metapod 0,998629; 203.496 píxeles de interior común a diferencia máxima de dos niveles por canal; control parcial, no aprobación. Caterpie: 99,78 % dentro de dos niveles, pero el encuadre está prácticamente lleno. Krabby: cuatro vistas del control vacías aunque el proceso terminó con código 0. No contabilizar como regresión del material ni como modelo válido.
- No se cambia el ejecutable principal, las fuentes Blender, la iluminación de Koffing ni los procesos independientes. No se toca Stadium 2: solo referencias técnicas.

## Arquitectura: transporte y renderizado
1. El archivo Blender se abre de forma no destructiva, con ejecución automática desactivada. La primera extracción conserva grafos, identificadores de socket, imágenes y metadatos de malla; extract_contract.py obtiene el estado RNA que faltaba, entre otros roles UV por objeto, vector_type del Mapping, clamps del Mix y salida activa. No se reexporta toda la geometría por un cambio de material.
2. El GLB funciona como transportador de mallas indexadas, piel, esqueleto, pesos y clips. El cargador nativo del laboratorio utiliza FastGLTF. La Ruta B añade un sidecar con información de material de la fuente Blender porque no todos los nodos o valores por enlace caben en el modelo estándar de glTF. El sidecar se cruza por identidad de recurso y asignación del material, no por una regla artística que dependa de la especie.
3. compile_graph.py evalúa grafos compatibles y produce expresiones HLSL para color base, alfa y datos de normal; uv_program.py traduce la familia de coordenadas certificada. La prueba genera programas, empaqueta texturas crudas y enlaces, y usa compare_family.py para dibujarlos en el host DX11 experimental. Su perfil de diagnóstico limita a ocho texturas; la lectura de un mapa normal no implica que la comparativa de color use la normal.
4. Diligent Engine se conectó al dispositivo DX11 existente como piloto. Se comprobó que puede intervenir en el dibujo de Koffing; no sustituyó el sistema Ruta B. DiligentFX aportó funciones de iluminación ambiental y direccional con normal original, validadas para el piloto de Koffing, no para el catálogo. HDRI, reflejos, gases y fuego no son criterios acreditados por 03C.
5. El editor es el banco aislado para cambios de recursos y materiales, captura de ángulos y ensayos automatizados. El combate nativo es la prueba posterior de profundidad, cámara, HUD, pose y trazas; no hay demostración de esos criterios para el catálogo completo.

## Materiales: soporte y límites
- Implementado en el perfil: texturas planas; RGB y separación de canales; casos limitados de MixRGB y Mix RGBA con sockets y clamps comprobados; valores, máscaras y Normal Map como dato; ciertos cierres/direcciones dentro de grupos. Identidad de material y texels original no implica que el programa final produzca la apariencia de Blender.
- Conversión color a escalar: coeficientes del OCIO stock; seis comprobaciones Blender EXR lineales de la conversión, no de un material completo. No tratar mapas de datos y color albedo como intercambiables.
- El modo DITHERED de Blender se aproxima en la prueba; no está demostrada paridad general de blending, prioridad, máscaras o profundidad. Tampoco se validan materiales dinámicos o animaciones de shaders por el mero reconocimiento estático. No ajustar iluminación o el RGB original para disimular un fallo.
- Pendiente: rampas, ciertas mezclas y grupos, entradas UV con rotación o proyecciones fuera del perfil, emisivos, múltiples enlaces y correspondencias no verificadas.

## UV, geometría y poses
- Blender guarda UV por esquina; el canal activo para renderizar no se puede deducir del orden en GLB. Los exportadores convierten ejes y V (comparar en convención equivalente). El verificador une caras indexadas y material por objeto; no basta con que coincida una bolsa de valores UV.
- La primera prueba comparaba posiciones locales de Blender con posiciones de mallas skinned exportadas en espacio de escena. cd2789b corrige la base espacial. Otra discrepancia era redondeo por celdas decimales; 2ae0f33 usa correspondencia biyectiva de triángulos XYZUV, conservando multiplicidad e ignorando orden de esquinas, con umbral 1e-6. En nueve controles verificó 110.341/110.341 triángulos, 183 primitivas, sin asociaciones ambiguas y residuo máximo 2,3842e-7. Eso comprueba UV0 y la asignación comprobada, no todas las UV ni todos los shaders.
- Controles: Venusaur 33/33 primitivas, Caterpie 6/6, Metapod 2/2, Pidgeotto 6/6, Pikachu 78/78 en portador original (la selección de forma base es otra prueba), Raichu 17/17, Vileplume 8/8, Ponyta 17/17 y Rapidash 16/16. No modificar esqueletos, pesos o clips para resolver discrepancias de material. Posición de reposo y mallas animadas necesitan validación separada.

## Archivos de auditoría que merece la pena revisar
- hd004/Continuidad/BiochaoMaterialGraph/{compile_graph.py,uv_program.py,test_mix_uv.py}: contrato AST/HLSL y operaciones.
- hd004/Continuidad/BiochaoPhase03C/{extract_contract.py,uv_witness.py,diagnose_triangle_residuals.py,compare_uv_channels.py}: fuente Blender, matching de canal, material y triángulo.
- hd004/Continuidad/BiochaoPhase03C/{run_mix.py,reconcile_uv_draws.py,prepare_matched_reference.py,render_matched_reference_blender.py,score_matched_reference.py,preview_frame_fit.py,build_fitted_catalog_host.py}: pruebas, captura, métricas y encuadre experimental.
- hd004/Continuidad/BiochaoReusePilot/compare_family.py y hd004/Renderer/{native_roles_dx11.cpp,pose_sampler.hpp,scoped_pipeline_dx11.hpp}: banco de dibujo, pose y restauración del estado gráfico.
- hd004/Continuidad/BiochaoKoffingClose/{DiligentPilot/interop.cpp,DiligentPilot/mesh.cpp,ModernLight/light.hlsl,ModernLight/BATTLE_VALIDATION.md}: piloto y alcance de iluminación.
- docs/engine/STADIUM2_REFERENCE.md: referencias únicamente; sin dependencias.

## Evidencias y reproducción
Incluidas en esta entrega: métricas agregadas y recibos públicos sin contenido de recursos. Las pruebas en disco se mantienen como fuente controlada. En el árbol de auditoría Phase03C: Audit.json, UV_Draw_Reconciliation.json (regenerable), UV_World_Mix/Queue.json, Witness y DX11Receipt por candidato, ChannelDiagnosis/TriangleResiduals.json, ViewportScreening.json y MatchedReference/*-qa.json. Registrar código, hash, pose, ángulo, dimensiones, iluminación y razón explícita de rechazo por especie. Las capturas que muestran recursos de terceros quedan excluidas hasta verificar derechos, igual que BLEND, GLB, mapas originales, ROM, dumps, ejecutables, binarios, credenciales y datos privados.
- Recuento: python hd004/Continuidad/BiochaoPhase03C/reconcile_uv_draws.py <raíz Phase03C>.
- Correspondencia: python hd004/Continuidad/BiochaoPhase03C/diagnose_triangle_residuals.py <raíz Phase03C>. Requiere NumPy y SciPy para el diagnóstico offline, no como dependencia del juego.
- Siguiente al terminar el puente: verificar Build.json del host aislado y probar ajuste genérico de encuadre sin alterar el host normal (la proyección CPU cubre cuatro controles), registrar comparativas equivalentes a cuatro ángulos y volver a clasificar vistas vacías o recortadas. Comparar ojos, máscaras y marcas antes de conceder aprobaciones. No implementar otra corrección hasta que se complete la primera preparación del puente.

## Commits locales verificados (no implican publicación)
- cd2789bf6d5a15c367cb7c9958396eeb662a1eae: unir UV y caras en espacio de escena.
- 2ae0f33d8f8e7652b3b089f3e31dc5838c01e2e6: medición de residuos XYZUV sin redondeo decimal.
- 0996318c884c385c5184cfac0691645a8f1283bf: referencia con cámara DX11.
- e3521c19c88e268ecf144c247e45187a5a552c5c: referencia de doble tile de Stadium 1.
- d57d8f28e45271472f724adea0be473c5d075b77: encuadre en CPU.
- 1134f29ed80cef583707f9cbe367f70c0ddc32d5: build aislado del host de diagnóstico.

## Protocolo del puente pendiente de confirmar destino
Publicar por tandas con fecha, SHA, hashes de artefactos, limitaciones, diferencias y resultados sin sobrescribir informes. Separar revisiones de modificaciones propuestas. Revisar alcance y pruebas de cada propuesta antes de aplicar cambios. Verificar los derechos y privacidad antes de copiar o publicar. Probar lectura desde el ChatGPT autorizado; no considerar accesible solo porque exista localmente.

## Publicación y reproducción en el puente

- [Manifiesto de las 31 fuentes](../CODE_SNAPSHOTS/2026-12-07_03C/MANIFEST.json): commit de origen, SHA-256 de origen/publicado y función por archivo. Estas son copias selectivas, no un ejecutable ni una distribución completa.
- [Resultados numéricos](../LOGS/2026-12-07_03C/): conciliación, residuo de triángulos por especie, recibos de encuadre y hash del host aislado. El host está compilado, no validado en GPU.
- [Resultado de pruebas públicas sintéticas](../LOGS/2026-12-07_03C/PUBLIC_SYNTHETIC_TESTS.txt): cuatro casos ejecutados sobre las copias del puente (triángulo correcto/esquinas permutadas, Mix RGBA y clamps, orientación UV).
- [Evidencia visual publicable](../CAPTURES/2026-12-07_03C/README.md): las capturas completas de Pokémon siguen en el banco local por derechos de redistribución sin verificar; se incluyen métricas, no imágenes de terceros.

Para repetir las comprobaciones sintéticas desde la raíz de este repo, con Python 3.10+:

```powershell
$S = 'BRIDGE/DOT_TO_CHATGPT/CODE_SNAPSHOTS/2026-12-07_03C/hd004/Continuidad'
python -m unittest discover -s "$S/BiochaoPhase03C" -p test_primitive_uv.py -v
python -m unittest discover -s "$S/BiochaoMaterialGraph" -p test_mix_uv.py -v
```

Para reproducir el ensayo completo local, ejecutar las herramientas en StadiumLab (Windows/DX11, Blender 5.1.2 y recursos obtenidos legítimamente). Para revisión remota leer primero prepare_matched_reference.py, render_matched_reference_blender.py y score_matched_reference.py; comprobar sus supuestos de pose de enlace y proyección. Verificar el arreglo de encuadre en el host aislado sin revalidar a ciegas aquellas capturas. No ejecutar comparadores sobre un modelo donde falten las fuentes/recibos verificados.
