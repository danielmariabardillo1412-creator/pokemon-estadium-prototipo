# 0005D A1 — Búsqueda de la captura histórica Full de Caterpie 010

**Resultado: `NOT_FOUND_IN_SEARCHED_SCOPE`.** No se localizó una captura D3D11 o traza de API vinculable a alguna de las tres réplicas originales. Los registros históricos existentes sí documentan los draws y la salida focal, pero no registran el objeto Pixel Shader creado y ligado a esos draws. Los 30 archivos DXBC encontrados pertenecen a los controles **posteriores** OM010; ninguno demuestra el enlace histórico.

**Alcance único:** Range-010/Rep0–2-full, vista 3_0, 180°, píxel (430,396), muestra 3. Búsqueda de archivos ya existentes y cotejo estático. Sin replay, GPU, juego, compilaciones, Blender, renders ni piloto. Sin cambios en producción, originales, capturas, fuentes o activos; sin interrupción de procesos. No se accedió a carpetas ni ensayos privados excluidos. **Piloto MRT NO AUTORIZADO. 0005D abierta. Ningún modelo aprobado.**

## Dónde se buscó

Se aplicó una lista de ubicaciones pertinentes, sin recursión fuera de ella, sin seguir enlaces simbólicos y excluyendo ramas privadas. En «archivos» se cuenta el examen de nombre, ruta relativa y tipo; las lecturas de texto fueron selectivas, no una lectura íntegra de ese inventario. Se buscaron RDC, capturas PIX/D3D11, ETL, trazas de API, DXBC/CSO, nombres alternativos de captura y contenedores. El inventario detalla patrones, hashes, tamaños, fechas UTC y clasificación por candidato.

| Ubicación | Alcance efectivo | Archivos | Textos cribados |
|---|---|---:|---:|
| Range-010 | Las tres réplicas Full, demás variantes focales, Build010 y hosts | 523 | 24 |
| Expediente base | Lanzador Range, recibos 010 y candidatos de primer nivel | 9 | 2 |
| Adenda 02/010 | Expediente 010 completo, clones y reconstrucción offline | 2.257 | 88 |
| Adenda 04/010 | Directorios 010, OM-010 y OM010 y archivos pertinentes de primer nivel | 2.081 | 145 |
| Adenda 06/010 | Controles y variantes posteriores nombrados explícitamente 010 | 87 | 7 |
| Antecedente 0005 | Rutas etiquetadas 010 | 39 | 1 |
| Antecedente 0005C | Solo cuatro ficheros Index-010, sin directorios compartidos | 4 | 0 |
| Repo del motor | Filtro de nombres candidatos en raíz/evidence; ninguno seleccionado | 0 | 0 |
| Puente `main` | Referencias públicas focales y consulta de nombres del árbol | 14 | 2 |

**Total:** 5.014 archivos locales del alcance y 269 textos cribados. Independientemente, se examinaron 182 nombres del árbol Git pertinentes para capturas/archivos; no apareció ningún binario de captura ni contenedor candidato. Tampoco aparecieron contenedores asociados a Full en las ubicaciones locales efectivamente cribadas, así que no hubo archivos comprimidos que listar o extraer. El filtro adicional de nombres en los directorios raíz del proyecto no dio una ruta de backup de 0005D. El resultado no cubre ubicaciones no autorizadas, copias externas, carpetas mixtas excluidas ni archivos de nombre opaco fuera del alcance. No es una afirmación de inexistencia global.

## Qué se pudo autenticar

- **Tres réplicas Full anteriores a OM:** los SHA-256 de `Receipt.json` y `scene.log` de cada réplica coinciden con la compuerta publicada. Las tres contienen vista 3_0, tick 4 y los seis draws de color esperados. La lectura de solo 64 bytes del píxel reconfirma la huella focal `4189a3b5d963bf7b06f2a3e5a759cd08647935dc055ea152decd00e7a6e3116a` en las tres; m3 RGBA **[204,198,120,255]**, profundidad **0x3f7ec0ae**, resolve **[113,139,77,255]**. La telemetría `[qa-draw]`/`[qa-state]` enumera programas, conteos y estado resumido; no lleva objeto PS, contexto y enlace de shader correlacionados con cada draw. Tampoco conserva una secuencia API completa de clears, copias y posibles escrituras posteriores de RT0.
- **DXBC reales de OM010:** 30 archivos con firma DXBC y SHA-256 `3351b1c4c3906989d89ac92ef2836ed649fdab9f95a5713979f65a53262809c3`, distribuidos en 15 ejecuciones `-Full` y 15 sin ese sufijo. Incluyen el control posterior `q=all`, pero el volcado del código se toma **antes de `CreatePixelShader`**. No registra la identidad devuelta ni `PSSetShader` y el contexto asociado en Range-010. El sufijo «Full» y la igualdad de la salida no cambian su procedencia. No se publican los blobs.
- **Reconstrucción offline y otros controles:** el DXBC reconstruido de Adenda 02 tiene el mismo hash que los volcados posteriores. La reconstrucción y los pines de fuente/DLL respaldan la hipótesis, no aportan el shader efectivamente ligado al Full original. La Adenda 06 aporta controles posteriores bajo otro contrato, no una captura de Range-010. El piloto propuesto no se ejecutó y no hay evidencia MRT nueva de esta tarea.

**Dato que falta:** una captura o traza del mismo Full que conecte el hash de DXBC con el objeto creado por `CreatePixelShader`, su `PSSetShader` y contexto, y los eventos `DrawIndexed` y potenciales escritores del mismo RT0 hasta su lectura. Debe ligarse a Rep0, Rep1 o Rep2 por una evidencia de procedencia verificable, además de la huella focal. Los logs existentes prueban fragmentos de esa cadena, no la unión.

**Única recomendación:** mantener sin atribuir el RGB histórico y no repetir la búsqueda sin una pista nueva y verificable. Sin esa evidencia, cualquier sonda que se autorice en el futuro solo podrá identificar al escritor de una reproducción; no certificará al escritor del Full original.

[Compuerta histórica](2026-12-08_0005D_COMPUERTA_HISTORICA_010.md) · [Inventario](../LOGS/2026-12-08_0005D_A1_LOCALIZACION_CAPTURA_HISTORICA_010/Inventario.json) · [Manifiesto SHA-256](../LOGS/2026-12-08_0005D_A1_LOCALIZACION_CAPTURA_HISTORICA_010/MANIFEST.json).
