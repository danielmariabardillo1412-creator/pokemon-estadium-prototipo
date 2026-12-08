# 0005D Adendas 03/04: lectura MSAA y diagnóstico de texturas

**PASS acotado del lector**. La causa de la diferencia de textura sigue abierta. No se aprobó ningún modelo ni se modificaron producción, originales, materiales o geometría. No se repitieron campañas previas ni se buscaron conjuntos adicionales.

## Banco y órdenes

Se verificó el host histórico SHA-256 78cbec0cdd01670bf991970ce58264e859dfebf7ea04362ec4336ce06e3810ad y su fuente 5d1cee3892eded2669de2ead4c87419494a51149ffc497be189833a1acd2b7ee. Host experimental d8bbc00c89bf7fb528150e76cc5341a6d2672f3cfb40952958529d76ac735551. El host histórico resolvía a un destino distinto de 1× y capturaba ese destino con staging/Map antes de copiar los recursos MSAA y leer por índice. El comentario que decía pre-resolve no reflejaba esa secuencia. No hay un draw ni clear adicional entre el cierre de escena y las lecturas. El host experimental deja fijos los shaders de color, los recursos, la cámara y la DLL por especie, con estado y hashes en los recibos.

Recursos 900×650, 4× calidad 0: color UNORM8 formato 28, Bind=32; depth formato 19 typeless, DSV formato 20, Bind=64. Clones MSAA Bind=8. El destino resolve formato 28 tiene una muestra. El lector histórico usa CS/structured con cuatro índices; el independiente compila un CS por índice fijo y escribe floats de Load en un búfer raw, con conversión a bytes en CPU. Depth usa SRV R32_FLOAT_X8X24_TYPELESS. Los recibos conservan RGBA, D32, offsets, y alfa como indicador de cobertura; no se confunde alfa con la máscara del rasterizador. HRESULT se conserva para las operaciones que lo devuelven.

- A: copia 4× y lectura antes de resolver. B: resolve a destino 1×, luego copia y lectura.
- C: ruta histórica resolve/capture/copia/lectura. D: comparar copias antes y después; acceso directo solo si las flags lo permiten.
- E: segunda lectura, índice fijo antes de resolve. F: resolve separado comparado con LUT 0004 por ejecución.
- S: un mismo render secuencial con ambos lectores antes de resolve, después de resolve y después de capture.

**Prueba sintética:** 24 ejecuciones, 1152 tuplas de muestra conocidas verificadas. Colores y profundidades diferentes por índice, coberturas parciales de tres triángulos, oclusión, hueco, empate y orden invertido; control de draws separados. Ningún cambio al resolver o capturar. La prueba diferencia las cuatro muestras y no reproduce el promedio replicado. No demuestra qué ocurre en un shader de color diferente.

## Escenas focales

**010: 90 ejecuciones nuevas.** A=15 (15 coinciden con histórico). B=15 (15 coinciden con histórico). C=15 (15 coinciden con histórico). D=15 (15 coinciden con histórico). E=15 (15 coinciden con histórico). S=15 (15 coinciden con histórico).
- keep:98,111,112: [204, 198, 120, 255] / D32 0.9953117966651917, [204, 198, 120, 255] / D32 0.9953159093856812, [204, 198, 120, 255] / D32 0.9953103065490723, [204, 198, 120, 255] / D32 0.9951275587081909; resolve [204, 198, 120, 255].
- original: [92, 131, 69, 255] / D32 0.9951280951499939, [79, 113, 59, 255] / D32 0.9951245188713074, [79, 113, 59, 255] / D32 0.9951321482658386, [204, 198, 120, 255] / D32 0.9951275587081909; resolve [113, 139, 77, 255].
- keep:98,111: [241, 220, 134, 255] / D32 0.9953117966651917, [19, 23, 31, 0] / D32 1.0, [250, 232, 146, 255] / D32 0.9953103065490723, [79, 113, 59, 255] / D32 0.9951275587081909; resolve [147, 147, 92, 191].
- keep:98,112: [19, 23, 31, 0] / D32 1.0, [247, 227, 141, 255] / D32 0.9953159093856812, [19, 23, 31, 0] / D32 1.0, [79, 113, 59, 255] / D32 0.9951275587081909; resolve [91, 96, 65, 127].
- keep:111,112: [247, 228, 142, 255] / D32 0.9953117966651917, [247, 228, 142, 255] / D32 0.9953159093856812, [247, 228, 142, 255] / D32 0.9953103065490723, [247, 228, 142, 255] / D32 0.9953144192695618; resolve [247, 228, 142, 255].

**011: 18 ejecuciones nuevas.** A=6 (6 coinciden con histórico). C=6 (6 coinciden con histórico). E=6 (6 coinciden con histórico).
- keep:27,28,29,64,65,148,167,168,172: [211, 219, 197, 255] / D32 0.9956566691398621, [211, 219, 197, 255] / D32 0.9956488609313965, [211, 219, 197, 255] / D32 0.9956979155540466, [211, 219, 197, 255] / D32 0.9956589341163635; resolve [211, 219, 197, 255].
- original: [211, 219, 197, 255] / D32 0.9956566691398621, [211, 219, 197, 255] / D32 0.9956488609313965, [211, 219, 197, 255] / D32 0.9956979155540466, [211, 219, 197, 255] / D32 0.9956589341163635; resolve [211, 219, 197, 255].

En Caterpie, el RGB repetido del conjunto de auditoría ya existe delante del resolve/capture. Esto no implica que Full tenga cuatro colores iguales: su lectura reproduce la mezcla histórica y la muestra focal mantiene la discrepancia. El primer punto observable en la ruta histórica es la lectura del clon copiado antes de resolver. La igualdad del resolve no fue el criterio de integridad; se compararon RGBA y D32 por índice. Los recursos originales carecen de Bind SRV; sin el control adicional no se excluye por separado la copia del MSAA.

**Discriminador de recurso MSAA:** control separado con Bind SHADER_RESOURCE en color y profundidad, 6 ejecuciones, 0 coinciden con el histórico. El método directo sin copia y ambas copias (antes y después del resolve) coinciden entre sí con esa configuración.
- keep:98,111,112: colores [[241, 220, 134, 255], [247, 227, 141, 255], [250, 232, 146, 255], [79, 113, 59, 255]], D32 [0.9953117966651917, 0.9953159093856812, 0.9953103065490723, 0.9951275587081909], resolve [204, 198, 120, 255]; resolve histórico [204, 198, 120, 255].
- original: colores [[92, 131, 69, 255], [79, 113, 59, 255], [79, 113, 59, 255], [79, 113, 59, 255]], D32 [0.9951280951499939, 0.9951245188713074, 0.9951321482658386, 0.9951275587081909], resolve [82, 117, 61, 255]; resolve histórico [113, 139, 77, 255].
La lectura de la reconstrucción y el resolve del conjunto son compatibles aun cuando sus valores por índice difieren. En Full cambia incluso el resolve real: no es únicamente un error al extraer cuatro índices. Los flags son una diferencia observable del banco, no una atribución a un driver.

OM-Results: 15 ejecuciones; PS a la creación SHA 3351b1c4c3906989d89ac92ef2836ed649fdab9f95a5713979f65a53262809c3. Resultados de aislamiento por muestra: [(0, False, True), (1, False, True), (2, False, True), (3, False, True)].

OM-Results-Full: 15 ejecuciones; PS a la creación SHA 3351b1c4c3906989d89ac92ef2836ed649fdab9f95a5713979f65a53262809c3. Resultados de aislamiento por muestra: [(0, True, True), (1, True, True), (2, True, True), (3, False, True)].

Prueba independiente de interpolación por muestra con textura procedural: 3 ejecuciones; ver tuplas conocidas y resultados en el JSON.

**Flags separados 010:** 18 casos, con lectura del clon ANTES de todo resolve y sin un Load directo previo.
- Color / A / keep:98,111,112: [[241, 220, 134, 255], [247, 227, 141, 255], [250, 232, 146, 255], [79, 113, 59, 255]]; resolve [204, 198, 120, 255]; coincide con histórico: False.
- Color / A / original: [[92, 131, 69, 255], [79, 113, 59, 255], [79, 113, 59, 255], [79, 113, 59, 255]]; resolve [82, 117, 61, 255]; coincide con histórico: False.
- Depth / A / keep:98,111,112: [[204, 198, 120, 255], [204, 198, 120, 255], [204, 198, 120, 255], [204, 198, 120, 255]]; resolve [204, 198, 120, 255]; coincide con histórico: True.
- Depth / A / original: [[92, 131, 69, 255], [79, 113, 59, 255], [79, 113, 59, 255], [204, 198, 120, 255]]; resolve [113, 139, 77, 255]; coincide con histórico: True.
- Direct / A / keep:98,111,112: [[241, 220, 134, 255], [247, 227, 141, 255], [250, 232, 146, 255], [79, 113, 59, 255]]; resolve [204, 198, 120, 255]; coincide con histórico: False.
- Direct / A / original: [[92, 131, 69, 255], [79, 113, 59, 255], [79, 113, 59, 255], [79, 113, 59, 255]]; resolve [82, 117, 61, 255]; coincide con histórico: False.

**Flags separados 011:** 12 casos, con lectura del clon ANTES de todo resolve y sin un Load directo previo.
- Color / A / original: [[241, 243, 241, 255], [241, 243, 241, 255], [123, 150, 66, 255], [241, 243, 241, 255]]; resolve [211, 220, 197, 255]; coincide con histórico: False.
- Color / E / original: [[241, 243, 241, 255], [241, 243, 241, 255], [123, 150, 66, 255], [241, 243, 241, 255]]; resolve [211, 220, 197, 255]; coincide con histórico: False.
- Color / A / keep:27,28,29,64,65,148,167,168,172: [[241, 243, 241, 255], [241, 243, 241, 255], [123, 150, 66, 255], [241, 243, 241, 255]]; resolve [211, 220, 197, 255]; coincide con histórico: False.
- Color / E / keep:27,28,29,64,65,148,167,168,172: [[241, 243, 241, 255], [241, 243, 241, 255], [123, 150, 66, 255], [241, 243, 241, 255]]; resolve [211, 220, 197, 255]; coincide con histórico: False.

**Factor aislado:** añadir D3D11_BIND_SHADER_RESOURCE al color MSAA, por sí solo, reproduce el cambio; añadirlo únicamente a profundidad no. El lector empieza por clonar y cargar, sin leer directamente antes, y el resolve independiente de Full cambia igual. La divergencia está en la ruta ligada al recurso color del render, antes de Resolve/Capture explícitos. No se ha certificado el mecanismo interno de hardware/driver ni se propone cambiar el renderer de producción.


## Vuelta a las texturas: un rayo, no un promedio
Se utilizaron las posiciones físicas medidas, la misma referencia de cámara y los .blend originales abiertos sin guardarlos. Se cotejaron las tres esquinas y las UV de cada cara con el GLB, sin usar el color como criterio de correspondencia.
- 010: cara Blender 3768 → triángulo GLB 98, BodyVco01; delta UV absoluto frente a proyección GLB [1.826362330703546e-06, 2.42699105895694e-07]. El atlas fijado, evaluado con los cuatro texeles y pesos publicados, da [79, 113, 59]. Es valor de textura predicho, no salida certificada del PS vivo.
- 011: cara Blender 3520 → triángulo GLB 148, Eye; delta UV absoluto frente a proyección GLB [4.705795873860552e-06, 4.207778291354103e-06]. El atlas fijado, evaluado con los cuatro texeles y pesos publicados, da [122, 150, 65]. Es valor de textura predicho, no salida certificada del PS vivo.

- 010, Full, solo flag de color: RGB histórico [204, 198, 120], experimental [79, 113, 59], referencia puntual [79, 113, 59]. Diferencia máxima por canal 125/255 → 0/255. Resultado focal, no validación de la vista.

- 011, Full, solo flag de color: RGB histórico [211, 219, 197], experimental [123, 150, 66], referencia puntual [122, 150, 65]. Diferencia máxima por canal 132/255 → 1/255. Resultado focal, no validación de la vista.

El diagnóstico anterior con otro shader mostró otras UV e IDs, pero no preservó el color del control; no se usa su ID para sustituir al fragmento real. Los atlas focales declaran un mip; en las sondas disponibles el LOD efectivo fue 0. No hay prueba para cambiar filtro, UV o color. La geometría y las UV originales cuadran en las caras focales.
Siguiente paso: fijar el formato y flags comprobados en una copia del banco, repetir solo las vistas/materiales afectados y contrastar Blender sin promediar coberturas. Validar por vista y comprobar regresiones antes de proponer nada para producción. Si quedan discrepancias, trazar identidad, UV, SRV, texel y salida del mismo fragmento solo con un pase neutro. No reautoriza minimización ni cambios en producción.

## Reproducción
Cotejar pines históricos mediante build_a04.py. Ejecutar build_fixture04.py y run_fixture04.py; después run_a04.py 10 y run_a04.py 11 sin otra GPU en paralelo ni saltarse las guardias. Controles separados: build_direct04.py / run_direct04.py y build_om04.py / run_om04.py. Rayos Blender: run_blender04.py, match_source04.py, sample_source04.py y texture_witness04.py. El paquete no redistribuye los activos ni binarios requeridos localmente. El verificador público coteja cada archivo del manifiesto y valida las tuplas y la matriz declarada.
