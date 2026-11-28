# POC004 — segunda auditoría y marcador sintético

La entrega v2 pasa sus 8 pruebas Python, pero no es apta para activación:
- build_display_list no devuelve vértices ordenados. main concatena los originales. ptr_offset vuelve a cero por parte.
- GraphNode_AppendChild se ejecuta antes de reservar sExternalModelNode.
- sExternalModelBank sigue siendo global y se devuelve para cualquier especie.
- G_ENDDL=0x07 no está verificado mediante los macros nativos; las pruebas repiten la misma codificación que el conversor.
- No hay comprobación de versión, tamaño total, límites del recorrido G_VTX ni terminación válida del flujo.
- get_accessor ignora byteStride, interpreta 5125 como float; la matriz glTF no se compone jerárquicamente.
- El ZIP v2 contiene un PNG llamado build_modern_corrected en lugar de la carpeta de resultados. No se publica ese recurso.

Se conserva la rama de diagnóstico y se añade un marcador sintético opt-in PORT_POC004_MARKER=1 a la raíz de la primera entrada del banco original de Charizard. Se usa GeoNode_CreateDisplayList, GraphNode_AppendChild y las macros nativas de GBI. No se carga geometría externa en esta prueba ni se cambia el banco de animaciones. El marcador puede ser invisible según la cámara, escala o estado del renderizador; la prueba visual y la regresión quedan pendientes. No se incluyen recursos propietarios. El marcador modifica el estado gráfico en su display list; evaluar posibles efectos de estado en el render posterior antes de aceptar la prueba.

El log del marcador registra palabras reales de G_VTX, G_TRI1 y G_ENDDL para contrastar el conversor. No es un test de geometría externa ni certifica el nivel 1.
