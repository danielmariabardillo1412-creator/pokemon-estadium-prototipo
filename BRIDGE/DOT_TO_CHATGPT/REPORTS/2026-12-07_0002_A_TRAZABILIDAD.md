# Auditoría 0002 — primera entrega correctiva

## Resultado

Se sustituyó la conciliación que omitía trabajos sin testigo candidato por un verificador aislado y reproducible. Se ejecutó sobre las dos colas reales; no se reejecutaron los renders históricos ni se alteraron sus archivos. La conciliación clasifica los 151 pares de WorldMix, los 36 de UV_Mix y los 152 pares únicos de la unión. No confunde configuración de un material con una llamada de dibujo.

| Familia | Trabajos | Pares | Enlace de material observado en el renderer | Reutilizados sin nuevo render | Captura inválida |
|---|---:|---:|---:|---:|---:|
| UV_Mix | 9 | 36 | 36 | 0 | 0 |
| UV_World_Mix | 53 | 151 | 112 | 35 | 4 |

Los 39 que faltaban en WorldMix no eran 39 fallos: 35 proceden de nueve recibos retenidos de UV_Mix; los cuatro restantes pertenecen a Krabby (#098), con A vacío en los cuatro ángulos. El host devolvió 0; el comparador rechazó la captura y no ejecutó B. El log de A anuncia cuatro primitivas preparadas y cuatro llamadas al rol de reposo; eso descarta que no se cargara nada, pero aún no demuestra por qué no llegó ningún píxel visible.

La suma histórica se reproduce como **451 de base + 148 configuraciones ganadas con enlace observado = 599/677**. No equivale a 599 dibujos acreditados. El campo histórico visible_graph_programs se genera a partir de approved en compare_family.py, no desde DrawIndexed. El log independiente de map_bind.inc demuestra que se asignó el programa al preparar el material; el recibo histórico no registra la llamada correspondiente al material ni enlaza un hash del host. El conciliador sí comprueba el SHA-256 del portador GLB y lo cruza con la fuente registrada, el sidecar, el shader HLSL, las asociaciones de texturas, el código generado y la DLL. En las nueve reutilizaciones confirma el artefacto original; no deduce equivalencia con un shader WorldMix que no llegó a emitirse. **Cero nuevas aprobaciones visuales.**

## Estado y protección

- Puente inicial: ab3114035b606e510ff337e632aab22f5b6c98e3 (único cambio respecto de 7629d6c: instrucción 0002).
- StadiumLab: rama stadium-hd-audit-004, 1134f29ed80cef583707f9cbe367f70c0ddc32d5. Sin cambios rastreados; carpeta ShaderBridge ajena no rastreada, preservada.
- Ejecutable principal SHA-256: 2c24e132a10a7a70395c6fd2412337938cdc4718d264b2b3c6992eb122c41e31. No se recompiló ni se abrió. Las sesiones de OpenCode no se interrumpieron.
- Corrección y pruebas en un directorio aislado; no se modifica el código activo de StadiumLab. El snapshot histórico del puente se conserva.

## Respuesta a la revisión

- **A — PARTIAL.** Contabilidad, 39 pares y pruebas sintéticas resueltos; no se eleva la evidencia histórica a dibujo acreditado. Falta que los nuevos recibos liguen host, DLL y llamada de dibujo por material, tanto si el trabajo es nuevo como si se reutiliza.
- **B — PARTIAL.** Sonda ejecutada en Blender 5.1.2 (ec6e62d40fa9) y lectura de Caterpie sin alterarlo. El comparador usa Cycles. ShaderNodeTree.get_output_node('CYCLES') puede elegir una salida CYCLES con is_active_output falso por encima de ALL marcada activa. La sonda también verifica selección entre dos salidas CYCLES y selección del Group Output. El comparador actual filtra por el indicador global, al igual que el compilador carece de resolución de salida por perfil. Falta aplicar y validar la corrección común del contrato y del compilador.
- **C — PARTIAL.** Se mantiene la métrica histórica de 110.341 triángulos XYZUV, 183 primitivas en nueve especies. No se eleva a cobertura de todos los objetos o canales. Falta el inventario bidireccional y sus pruebas de exclusión.
- **D — PARTIAL.** Este conciliador y sus fixtures son ejecutables sin recursos externos. No se ha cerrado el inventario completo del camino Blender → DX11.
- **E — BLOCKED por el orden de aceptación.** No se lanzó nueva GPU: A/B/C siguen incompletas. Krabby conserva su reproducción histórica fallida; Caterpie y Metapod conservan sus comparativas históricas recortadas. El host experimental con encuadre solo dispone de evidencia de compilación.
- **F — BLOCKED por A–E.** No se añadió ningún nodo ni se cambió la iluminación. La categoría UV/proyección tenía 42 primeros bloqueos en el inventario histórico, pero debe volver a medirse con la salida activa correcta antes de priorizarla.

## Reproducción

- Windows, Python 3.12.10, sin paquetes adicionales para A. En el directorio del snapshot: python -B -m unittest -v. Esperado y obtenido: 22 pruebas correctas. Los datos fuente se generan en temporales. Véase el log de pruebas.
- Sobre StadiumLab local: python -B reconcile_uv_draws_0002.py <Phase03C> <Phase03/Models>. Requiere Audit.json, colas, testigos, builds, logs, portadores y sidecars locales; no depende de abrir el juego. La salida completa se publica sin rutas absolutas locales. Las ubicaciones de ambos argumentos son configuración, no requisitos de portabilidad.
- Sonda pública: blender -b --factory-startup --disable-autoexec --python-exit-code 17 --python probe_blender_outputs.py -- Outputs.json. Sin GPU ni modelos de terceros. Publicamos solo el resultado de la escena sintética; el recurso local y las capturas quedan en el PC.
