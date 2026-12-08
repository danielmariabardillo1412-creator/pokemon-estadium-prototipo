# Adenda 04 de 0005D — Prioridad MSAA y retorno al diagnóstico de texturas

**Fecha:** 2026-12-08  
**Rama:** main  
**Alcance:** Caterpie 010 y Metapod 011.  
**Orden:** esta adenda aclara la prioridad operativa y prevalece sobre cualquier continuación de minimización de triángulos de la Adenda 02 que entre en conflicto. La Adenda 03 sigue siendo el procedimiento técnico principal para validar el readback MSAA.

## 1. Objetivo real del proyecto

El objetivo del trabajo no es reducir polígonos, optimizar el número de triángulos ni sacrificar geometría para ganar rendimiento. El objetivo es que los modelos originales de Pokémon Stadium reproduzcan correctamente dentro del juego sus texturas, UV, materiales y colores, conservando su geometría y comportamiento.

La minimización de triángulos de la Adenda 02 fue exclusivamente un experimento de atribución causal en un píxel focal. Los conjuntos obtenidos son máscaras de auditoría, no versiones alternativas de los modelos ni candidatos de optimización.

## 2. Estado que se congela como evidencia histórica

Conservar sin repetir ni invalidar silenciosamente:

- **Caterpie 010:** conjunto focal 1-minimal publicado: primitivas 98, 111 y 112, para el punto (430,396), muestra 3, vista 180°. Esto no es un mínimo global ni demuestra la causa de la diferencia de textura en toda la vista.
- **Metapod 011:** conjunto focal 1-minimal publicado: primitivas 27, 28, 29, 64, 65, 148, 167, 168 y 172, para el punto (322,288), muestra 2, vista 135°. Esto no es un mínimo global ni demuestra la causa de la diferencia de textura en toda la vista.
- Los controles de clon sin máscara reproducen el dibujo original en ambos Pokémon dentro del banco y la ruta de captura usados.
- Los resultados previos son evidencia válida de lo que leyó ese banco. No certifican por sí mismos que la lectura individual MSAA sea correcta.

No ejecutar más búsquedas combinatorias, delta debugging, retiradas adicionales ni minimización de triángulos salvo que el diagnóstico MSAA demuestre que una comprobación concreta es imprescindible. No repetir las ejecuciones ya publicadas.

## 3. Prioridad inmediata: ejecutar la Adenda 03

Leer de nuevo:
- `BRIDGE/CURRENT_CONTEXT.md`
- `0005D_RECONCILIACION_FRAGMENTO_UV_TEXEL.md`
- `0005D_ADENDA_02_MINIMIZACION_CONTRIBUCIONES.md`
- `0005D_ADENDA_03_VALIDACION_READBACK_MSAA.md`
- los informes, JSON, scripts y manifiestos de las continuaciones ya publicadas.

Verificar estado de procesos y checkpoint local. No interrumpir procesos activos; dejar terminar su tramo actual. No iniciar trabajo GPU en paralelo si compite con el proceso activo. No repetir las 224 ejecuciones, las 106 ejecuciones de continuación ni las 42 pruebas focales.

Seguir el procedimiento A–F de la Adenda 03, empezando por Caterpie 010:
1. Verificar el host realmente usado, los recursos y descriptores efectivos, hashes y cronología exacta de draw, resolve, capture, copia y lectura.
2. Comparar lectura MSAA anterior a cualquier resolve/capture con la ruta histórica y un lector independiente, sin cambiar el pixel shader de color.
3. Usar la fixture sintética de valores por muestra conocidos para validar el lector y la ruta de recursos.
4. Conservar RGBA y D32 por muestra, cobertura, resolve real y calculado, orden de comandos, HRESULT, hashes y tres réplicas de cada variante crítica.
5. Localizar el primer punto donde divergen las muestras. No concluir que el hardware, driver, shader o resolve es culpable sin evidencia que lo demuestre.

Una igualdad del resolve no basta para certificar la lectura individual de las muestras.

## 4. Control acotado de Metapod

Cuando se haya completado el diagnóstico prioritario de Caterpie, ejecutar únicamente el control indicado en la sección 6 de la Adenda 03 para Metapod: Full y el conjunto de nueve primitivas ya publicado, mediante las variantes A/C/E, en las cuatro muestras del punto (322,288), vista 135°.

No volver a buscar conjuntos ni retirar triángulos. Si la lectura de muestras resulta alterada, conservar las evidencias históricas y explicar cómo cambia su interpretación; no volver a gastar GPU en minimización.

## 5. Qué hacer después de validar el readback

Una vez que la lectura MSAA sea fiable:

- Si la anomalía está en el host, la copia, resolve, capture o lector, corregir únicamente el banco de auditoría y repetir solo las comparaciones afectadas. No modificar producción.
- Si las muestras ya contienen el color repetido antes del resolve, continuar el diagnóstico de pixel shader/output merger descrito en la sección 5 de la Adenda 03.
- Después, retomar la atribución de la diferencia Blender↔DX11 definida en la instrucción 0005D: fragmento ganador, interpolación UV perspectiva, textura/SRV real, sampler, mip/LOD, texeles y pesos, espacio de color y salida del shader. Separar siempre el valor leído de la textura del color final del pixel shader.
- No usar las máscaras de triángulos como solución visual ni como optimización.
- No cambiar filtros, sampler, UV, profundidad ni shader como solución hasta aislar la causa con controles A/B fiables.

El criterio de avance es explicar y corregir la discrepancia de representación de texturas/materiales conservando la geometría original, no conseguir una cifra de triángulos reducida.

## 6. Restricciones invariables

- Solo Caterpie 010 y Metapod 011 en esta tanda.
- Krabby 098 queda fuera. Sus ensayos privados nuevos siguen exclusivamente en local; no leerlos, publicarlos, resumirlos ni incorporarlos a esta tanda.
- Venomoth sigue aparcado.
- No modificar producción, ejecutable principal, renderer/DLL de producción, modelos originales, GLB originales, geometría, normales, UV, texturas, materiales ni esqueletos.
- No tocar Koffing ni Ruta B.
- No integrar cambios ni aprobar modelos.
- No detener ni interrumpir procesos activos.
- Todos los experimentos deben usar copias aisladas y conservar trazabilidad.

## 7. Entrega

Publicar solo evidencias autorizadas de Caterpie y Metapod en:
- `BRIDGE/DOT_TO_CHATGPT/REPORTS/`
- `BRIDGE/DOT_TO_CHATGPT/LOGS/`
- `BRIDGE/DOT_TO_CHATGPT/CODE_SNAPSHOTS/`

Crear carpetas nuevas sin sobrescribir informes, scripts o logs históricos. Incluir informe completo, datos por muestra, recibos, configuración, hashes, scripts de reproducción y verificador SHA-256. No publicar recursos protegidos ni ningún dato privado de Krabby. Actualizar `BRIDGE/CURRENT_CONTEXT.md` solo después de verificar la publicación.

La conclusión puede ser PASS para el lector, FAIL con el punto de divergencia localizado, o PARTIAL/BLOCKED. Ninguno de esos estados aprueba visualmente un Pokémon ni autoriza cambios de producción.
