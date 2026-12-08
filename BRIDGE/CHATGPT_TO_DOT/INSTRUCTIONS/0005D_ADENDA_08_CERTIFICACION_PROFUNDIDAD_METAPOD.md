# 0005D Adenda 08 — Certificación de profundidad por candidato en Metapod

**Fecha:** 2026-12-08  
**Rama obligatoria del puente:** `main`  
**Baseline de evidencia:** Adenda 07, commit `9f14945b59c073edde225a62969c387485fccd62`.  
**CURRENT_CONTEXT verificado:** commit `916a746ba7f0f3066f13ad7d149e48f48e035301`.  
**Alcance único:** resolver la incertidumbre residual de profundidad entre los candidatos #1902 y #2531 de Metapod 011, vista 135°, en la muestra focal descrita en Adenda 07.  
**No es una nueva auditoría completa:** no repetir las líneas de color, UV ni rasterización que ya tienen resultado.

## 1. Objetivo exacto

La Adenda 07 ya atribuyó el desacuerdo de identidad de Metapod a cobertura subpíxel:

- Punto: Metapod 011, vista 135°, píxel (547,437), muestra 0.
- Posición física corregida y verificada en el recibo: **(547.375, 437.125)**. No usar el valor provisional (547.375, 436.625) de la primera instrucción.
- Triángulo que intersecta el rayo puntual de Blender: BodySpc #1900.
- Tras ajustar a la cuadrícula DX11 de 1/256 px, los candidatos cercanos #1902 y #2531 entran en la reconstrucción y quedan por delante de #1900.
- La GPU observa #2531; profundidad D32 leída: **0.9949653745**.
- El replay de profundidad calculó para #1902 y #2531 el mismo valor: **0.9949654341**, un ULP por encima de la lectura de #2531.
- #2531 aparece después de #1902 en el mismo DrawIndexed y el estado de profundidad es LESS_EQUAL.
- La Adenda 07 no certificó el empate en hardware: falta observar la profundidad de cada candidato antes del depth test.

La única pregunta de esta adenda es:

**¿#1902 y #2531 generan realmente la misma profundidad D32 en la muestra física, y #2531 gana porque LESS_EQUAL permite que el fragmento posterior sobrescriba al anterior, o hay una diferencia de profundidad/cobertura que explica el resultado sin empate?**

No dar por hecho el empate a partir del replay CPU. No dar por hecho que el número de triángulo es directamente SV_PrimitiveID: resolver la correspondencia usando los recibos de Adenda 07.

## 2. Lectura obligatoria antes de ejecutar

Leer completamente:
- `BRIDGE/CURRENT_CONTEXT.md`
- esta instrucción;
- `BRIDGE/DOT_TO_CHATGPT/REPORTS/2026-12-08_0005D_ADENDA_07_RASTERIZACION_COLORSPACE.md`;
- `BRIDGE/DOT_TO_CHATGPT/CODE_SNAPSHOTS/2026-12-08_0005D_ADENDA_07/REPRODUCIR.md`;
- los registros exactos de Adenda 07 que contienen el mapeo de PrimitiveID, clip-space, edge functions, D32 y los dos candidatos.

Reutilizar los recibos existentes. No reconstruir desde cero ni volver a ejecutar los puntos ya cerrados.

## 3. Preflight y guardias

Antes de cualquier prueba:
1. Comprobar procesos activos, GPU/VRAM, RAM, rama, HEAD, `git status`, cambios locales, guardias del banco y checkpoints.
2. No detener, matar, reiniciar ni duplicar procesos activos. Si hay una ejecución GPU en curso, esperar sin interferir.
3. No iniciar capturas GPU simultáneas. Ejecutar como máximo una prueba GPU a la vez.
4. Respetar el umbral de carga y las guardias ya vigentes en el proyecto. Si no se cumplen, trabajar en análisis CPU o dejar BLOCKED; no forzar la ejecución.
5. Verificar los hashes del shader, DLL experimental, GLB, buffer de índices, originales Blender, capturas y scripts contra los recibos de Adenda 07.
6. Confirmar que se reproduce el mismo contrato: NVIDIA GTX 1660 Ti, resolución 900×650, MSAA 4×/Quality 0, color RGBA8 UNORM con RTV+SRV, D32 y estados originales del draw. No cambiar el contrato.

## 4. Línea A — observar la profundidad pre-test de cada candidato

Crear una prueba diagnóstica estrictamente aislada que permita observar, para la muestra física indicada, la profundidad interpolada que produciría cada candidato **antes de que el depth test descarte fragmentos**.

### A1. Captura pre-test

- Reutilizar exactamente los vértices post-VS, índices, draw, viewport, scissor, sample count/quality, sample mask, rasterizer state y coordenadas de la Adenda 07.
- Mantener la posición física exacta (547.375, 437.125) y el índice de muestra 0.
- Usar una ruta diagnóstica por muestra (pixel-frequency no es suficiente): forzar sample-frequency con `SV_SampleIndex` y registrar `SV_Position.z`, `SV_Position.xy`, `SV_PrimitiveID` y la identidad del draw para la muestra objetivo.
- En la captura destinada a observar todos los fragmentos cubiertos, no usar el DSV original ni permitir que el depth test elimine los candidatos. Mantener el mismo patrón MSAA, la misma rasterización y el mismo draw. La salida diagnóstica debe registrar cada candidato en un buffer/target auxiliar, sin depender de un único valor sobrescrito por el orden de ejecución.
- Registrar explícitamente qué candidato cubre realmente la muestra en el rasterizador DX11: #1902, #2531, ambos o ninguno. Distinguir cobertura de profundidad.
- Guardar los valores de profundidad como float32/hex IEEE-754 y también como D32 esperado, sin redondearlos en el informe.
- No suponer que `SV_Position.z` es sample-frequency ni que representa el punto correcto sin verificarlo. Demostrar con una prueba de control del propio banco que `SV_SampleIndex` y la posición XY corresponden al sample 0 y a (547.375,437.125).
- Si el shader de diagnóstico no puede garantizar captura por muestra o cambia el comportamiento de rasterización, invalidar la medición y marcar BLOCKED/UNRESOLVED. No improvisar un valor.

### A2. Reproducción del depth test original

En una segunda copia aislada:
- Clonar el D32 y los targets necesarios.
- Reproducir el draw sequence original que contiene #1902 y #2531, con el mismo orden, geometría, shaders relevantes, viewport, rasterizer state y estado LESS_EQUAL.
- Añadir una salida auxiliar de identidad del fragmento ganador, sin escribir `SV_Depth` ni cambiar la profundidad, el formato, la comparación o el orden de dibujo.
- Capturar la identidad ganadora por muestra y el D32 final.
- Comparar el D32 final de la reproducción con el D32 de referencia de Adenda 07, bit a bit.
- Comprobar que la instrumentación no altera RGBA8, D32, cobertura ni identidad del resultado original. Si cambia cualquier valor primario, invalidar la reproducción.
- No basta con leer el ID en un pase separado: la identidad ganadora y el D32 deben proceder de la misma reproducción del depth test.

No modificar el DSV, depth state ni orden de draw de producción. Todo sucede en recursos clonados del banco.

## 5. Clasificación obligatoria

Con los datos de A1 y A2, clasificar el resultado:

- `DEPTH_TIE_CONFIRMED`: ambos candidatos cubren la misma muestra, sus profundidades pre-test y el D32 representable son idénticos bit a bit, y el replay con LESS_EQUAL demuestra que el candidato posterior #2531 gana. Adjuntar la evidencia del ganador y del D32.
- `DEPTH_DIFFERENCE`: ambos cubren, pero las profundidades float32/D32 difieren; explicar qué candidato es más cercano y por qué gana #2531.
- `COVERAGE_ONLY`: solo uno de los candidatos cubre la muestra real; el supuesto empate no existe en hardware.
- `DRAW_OR_STATE_EFFECT`: los datos muestran que la selección depende de orden/estado distinto al supuesto. Identificarlo con evidencia.
- `INSTRUMENTATION_INVALID`: la instrumentación cambia cobertura, color, profundidad o ganador.
- `UNRESOLVED`: los datos no permiten certificar ninguna de las anteriores.

No inferir `DEPTH_TIE_CONFIRMED` solo porque el cálculo CPU produce el mismo número. No afirmar que LESS_EQUAL es la causa hasta demostrar el ganador en la reproducción del depth test.

## 6. Neutralidad y límites

- Como máximo tres réplicas focales, únicamente si el preflight y la guardia GPU lo permiten. No repetir vistas completas.
- No volver a probar Caterpie: su causa de cobertura ya quedó identificada en Adenda 07.
- No repetir las siete muestras Eye, el shader UNORM, la decodificación sRGB ni el análisis UV: ya están cerrados experimentalmente en Adenda 07.
- No ejecutar WARP, pruebas de capacidades, barridos ni matrices anteriores.
- No modificar producción, EXE principal, renderer/DLL de producción, modelos originales, GLB, texturas, UV, materiales, geometría, índices, esqueleto, animaciones, cámara, pose, MSAA, SRV, depth state ni draw order.
- No integrar el shader UNORM ni ninguna variante de profundidad.
- No minimizar triángulos, retirar primitivas ni crear máscaras de índices.
- Krabby 098, Venomoth, Koffing y Ruta B quedan fuera. No leer, ejecutar, resumir, publicar ni incorporar pruebas privadas de Krabby.
- No investigar ni integrar StadiumBattleFX en esta adenda. Esa revisión se mantiene como trabajo futuro separado, después de cerrar esta incertidumbre.
- No interrumpir procesos activos.

## 7. Entrega

Publicar en `main`, sin sobrescribir informes anteriores:
- Informe: `BRIDGE/DOT_TO_CHATGPT/REPORTS/2026-12-08_0005D_ADENDA_08_PROFUNDIDAD_METAPOD.md`
- Datos: `BRIDGE/DOT_TO_CHATGPT/LOGS/2026-12-08_0005D_ADENDA_08/`
- Scripts y reproducción: `BRIDGE/DOT_TO_CHATGPT/CODE_SNAPSHOTS/2026-12-08_0005D_ADENDA_08/`

Incluir:
- recibos de preflight;
- mapeo entre los índices de triángulo de la Adenda 07, PrimitiveID local y triplete de índices;
- cobertura real por candidato y sample index;
- `SV_Position.z` float32 y hexadecimal de cada candidato antes del depth test;
- D32 final por muestra;
- identidad del fragmento ganador capturada en la misma reproducción del depth test;
- comparación byte a byte de RGBA8, cobertura y D32 con el baseline;
- scripts reproducibles, resultados de las réplicas, hashes SHA-256 y verificador público.

No publicar ROMs, modelos, atlas, BIN/EXE/DLL, buffers completos ni recursos protegidos. Publicar solo telemetría saneada y código propio de auditoría.

Actualizar `BRIDGE/CURRENT_CONTEXT.md` únicamente después de verificar el commit y cotejar byte a byte los archivos publicados. Registrar el resultado con una de las clasificaciones de la sección 5. Mantener 0005D abierta si cualquier parte sigue sin resolver.

## 8. Criterio de cierre

La adenda se cierra únicamente cuando:
1. se conoce la cobertura real de #1902 y #2531 en el sample 0;
2. se conocen sus profundidades pre-test observadas por DX11, no solo predichas por CPU;
3. se demuestra quién gana el depth test original en la reproducción aislada;
4. la reproducción mantiene RGBA8, cobertura y D32 de referencia sin cambios;
5. los recibos y hashes están publicados y verificados.

Si no es posible capturar la profundidad pre-test sin alterar la rasterización, dejarlo expresamente documentado como BLOCKED/UNRESOLVED. No relajar el criterio ni modificar producción para forzar un resultado.

La finalidad de esta adenda es cerrar una sola duda de la Adenda 07: distinguir un empate real de profundidad de una diferencia de profundidad o cobertura entre #1902 y #2531.
