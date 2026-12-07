# Auditoría 0002 — salida de material por motor (fase B)

**Resultado: PASS para el candidato aislado y los criterios de selección; todavía no integrado en el programa activo.** No se ejecutó una comparación GPU nueva ni se recalculó el total de todo el catálogo.

El comparador de referencia usa Cycles. Blender 5.1.2 (ec6e62d40fa9) demuestra que la salida CYCLES específica puede prevalecer sobre ALL aun cuando la específica tenga is_active_output=false. El indicador se conserva como evidencia, no como selector global. La extracción pregunta al propio árbol RNA por el nombre seleccionado para CYCLES, EEVEE y ALL; registra salidas, conectividad Surface y nodos de salida de grupo, con versión y hash de fuente. El compilador candidato cruza el resultado con la topología del sidecar, exige perfil explícito y no admite una alternativa inactiva si Surface está vacío, no soportado o el grupo es ambiguo. Ante varias salidas equivalentes sin una selección activa inequívoca, falla de forma explícita aunque una versión determinada de Blender escoga por orden. La referencia de Blender consulta el mismo perfil antes de generar el pase neutro. No se toca la iluminación.

**Pruebas:** 13/13 casos sintéticos con Python 3.12.10 y Pillow 12.2.0 bajo Windows 10 19045. Lectura real y no destructiva, en Blender, de Caterpie, Metapod y Krabby: 12/12 materiales produjeron exactamente el mismo árbol de expresiones que la ruta anterior para esos controles (6 + 2 + 4). Krabby sigue siendo una captura inválida histórica, no un fallo de compilación de estos cuatro grafos. La igualdad de árboles no certifica que las primitivas se dibujen ni que coincidan visualmente. El caso real Dots Stroke, fuera de las piezas exportadas de Caterpie, confirmó que Cycles selecciona su salida específica mientras el indicador global queda en EEVEE.

## Reproducción

- En el snapshot: python -B -m unittest -v. Los tests no necesitan modelos, Blender ni GPU.
- El script prepare_output_candidate.py toma como primer argumento el directorio hd004/Continuidad del commit local 1134f29ed80cef583707f9cbe367f70c0ddc32d5 y como segundo, una carpeta de auditoría nueva. No escribe en el proyecto activo.
- Para un control real, abrir su archivo autorizado con Blender 5.1.2 en modo background y autoejecución deshabilitada; ejecutar extract_contract.py con la salida en el directorio del candidato y el SHA-256 esperado de la fuente. La extracción comprueba el SHA antes y después y no guarda el archivo.
- Ejecutar, en el directorio de los contratos de los controles: python -B regress_outputs_local.py <compile_graph.py histórico> <raíz de StadiumHD_Biochao_Audit>. El script compara la salida del compilador, no lanza el motor ni reconvierte geometrías. Los contratos locales originales de UV se siguen leyendo exclusivamente; no se publican.
- Los llamadores del candidato deben suministrar reference_target de forma explícita y un contrato RNA nuevo. El llamador operativo y el trabajo activo no se han sustituido.

## Estado de 0002

A: PARTIAL (histórico sin DrawIndexed por material/host enlazado), B: PASS en rama de auditoría aislada, C/D: PARTIAL, E/F: BLOCKED por el orden de aceptación. No hay nuevos modelos aprobados. Siguiente trabajo: cobertura de objetos, primitivas y canales; después instrumentación de dibujo y comparativa GPU en el host aislado.
