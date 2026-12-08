# 0005D Adenda 09 — Matriz de cierre, brechas y siguiente paso mínimo

**Fecha:** 2026-12-08  
**Rama obligatoria del puente:** `main`  
**Baseline de entrada:** Adenda 08, evidencia `a7802ec735fe20397c070852f9d81b57d8e9c93d`; contexto actualizado después de esa entrega en `9bd3cb0d28120bd7b24c4014cf14f2dae9338bb6`.  
**Tipo de trabajo:** auditoría documental y de trazabilidad, sin ensayos nuevos.  
**Objetivo:** determinar con precisión qué partes de 0005D están cerradas, cuáles siguen abiertas y cuál es el siguiente paso mínimo autorizado. Esta adenda NO cierra 0005D ni aprueba modelos o cambios de producción.

## 1. Objetivo exacto

Después de Adenda 08 se ha cerrado la incertidumbre focal de profundidad de Metapod. Antes de ordenar otro experimento, hay que reconciliar el alcance original de 0005D con las adendas posteriores y sus resultados publicados.

El resultado debe contestar, con referencias verificables:

1. ¿Qué criterios de aceptación de la instrucción original 0005D están satisfechos?
2. ¿Qué criterios están parcialmente satisfechos o siguen sin evidencia suficiente?
3. ¿Qué partes quedaron sustituidas o excluidas por instrucciones posteriores?
4. ¿Qué limitaciones impiden declarar 0005D completada?
5. ¿Cuál es el siguiente paso mínimo, concreto y autorizado, sin repetir pruebas ni ampliar el alcance?

No ejecutes el siguiente experimento que recomiendes. Esta adenda solo produce la matriz de estado y la recomendación.

## 2. Lectura obligatoria

Leer íntegramente desde el repositorio puente y solo desde `main`:

- `BRIDGE/CURRENT_CONTEXT.md`
- `BRIDGE/CHATGPT_TO_DOT/INSTRUCTIONS/0005D_RECONCILIACION_FRAGMENTO_UV_TEXEL.md`
- instrucciones de Adendas 02, 03, 04, 05, 06, 07 y 08;
- informes publicados de Adendas 02, continuación 02, 03/04, 05, 06, 07 y 08;
- manifiestos, recibos y verificadores públicos de esas entregas, cuando existan;
- el informe 0005C únicamente como baseline histórico de los puntos originales.

No hace falta volver a leer recursos binarios ni repetir los análisis ya documentados. No reconstruyas datos ausentes a partir de resúmenes o capturas.

## 3. Preflight y protección

1. Confirma rama, HEAD de `main`, estado del checkout y commits de las entregas 06, 07 y 08.
2. Verifica los manifiestos y hashes de los artefactos públicos relevantes, especialmente los 12 archivos de Adenda 08 y las entregas 06/07. Reutiliza verificadores publicados cuando existan.
3. No inicies procesos GPU, Blender, builds, renders, pruebas CPU de reconstrucción ni ejecuciones de scripts que puedan alterar el banco. Solo se permiten verificadores de integridad de archivos y lectura documental.
4. No detengas, mates, reinicies ni interrumpas procesos activos. Si una comprobación exige recursos o puede interferir con otro trabajo, omítela y documenta el límite.
5. No accedas a pruebas, logs, scripts, modelos, archivos ni resultados privados locales de Krabby. No los leas, ejecutes, resumas, publiques ni incorpores. La exclusión posterior de Krabby sigue vigente.
6. No modifiques producción, ejecutable, renderer/DLL, originales Blender/GLB, texturas, UV, materiales, geometría, índices ni activos del proyecto.
7. No modifiques ni sobrescribas informes o manifiestos históricos.

## 4. Matriz obligatoria de criterios originales 0005D

Crear una fila para cada criterio de aceptación de la sección 12 de la instrucción original 0005D y para cada objetivo material de sus fases A y B.

Estados permitidos:

- `PASS`: el criterio está demostrado por evidencia pública suficiente y reproducible.
- `PARTIAL`: existe evidencia relevante, pero falta una parte del criterio.
- `BLOCKED`: no puede completarse bajo las restricciones actuales; indicar dependencia concreta.
- `SUPERSEDED`: una instrucción posterior sustituyó expresamente ese requisito o método.
- `EXCLUDED_BY_LATER_SCOPE`: el elemento fue excluido expresamente por una instrucción posterior; no presentarlo como completado.
- `OPTIONAL_NOT_REPRODUCIBLE`: línea declarada opcional cuyo dato de origen no existe y cuya no reproducibilidad está demostrada.
- `UNVERIFIED`: la evidencia publicada no permite confirmar el criterio.

Para cada fila incluir:
- identificador del criterio;
- estado;
- resultado factual en una o dos frases;
- ruta exacta del informe/log/manifiesto que lo demuestra;
- commit de evidencia y SHA del archivo, si está disponible;
- evidencia que falta;
- si la falta impide cerrar 0005D o solo impide una aprobación más amplia.

No convertir un PASS focal en aprobación global del material, vista, especie o catálogo.

## 5. Reconciliación técnica obligatoria

La matriz debe separar expresamente estos resultados:

### 5.1 Identidad y cobertura

- **Caterpie 010, Adenda 07:** COVERAGE_EDGE_RULE en el punto (395,124), muestra 2, vista 180°. Los candidatos Body00 #324/#327 pierden cobertura tras el ajuste subpíxel; BodySpc #32 permanece. No extrapolar a toda la vista.
- **Metapod 011, Adendas 07/08:** en (547,437), muestra 0, posición física corregida (547.375,437.125), #1902 y #2531 cubren la misma muestra y producen el mismo D32 `0x3f7eb60d`; con LESS_EQUAL gana #2531 por ser posterior en el mismo DrawIndexed. Clasificar como empate focal confirmado y desempate por orden para ese caso. No convertirlo en una regla universal ni proponer cambiar el depth state.
- Distinguir estos puntos de los puntos originales de Adenda 02 (Caterpie 430,396 m3 y Metapod 322,288 m2). No mezclarlos ni afirmar que una medición sustituye automáticamente a la otra.

### 5.2 Color Eye y UV

- **Adenda 07, línea B:** ruta UNORM → filtrado de valores codificados → decodificación sRGB explícita reprodujo exactamente las siete muestras Eye ensayadas. La neutralidad publicada se limita a las comprobaciones registradas. Es PASS experimental focal, no aprobación de integración.
- **Adenda 07, línea C:** el ajuste subpíxel a 1/256 px explica el 92,784 % del desplazamiento U en el punto Eye #27 (322,290) m1; la reconstrucción reproduce la UV GPU a menos de 8×10⁻⁸. Registrar el resto como acotado/no completamente atribuido, según el informe; no llamarlo corrección.
- **Adenda 07, línea D:** el promedio histórico de seis rayos es NO REPRODUCIBLE porque no se guardaron las seis posiciones ni sus pesos. Clasificarlo como `OPTIONAL_NOT_REPRODUCIBLE`, no inventar offsets y no tratarlo como un experimento pendiente ejecutable sin recuperar la receta original.

### 5.3 Alcance Krabby

La instrucción original 0005D incluía Krabby 098 a 47°, con una adenda prioritaria para comparar primero un rayo puntual equivalente. Instrucciones posteriores de la Adenda 07 excluyen expresamente Krabby y prohíben leer, ejecutar, resumir, publicar o incorporar sus pruebas privadas.

- Clasificar el requisito original de Krabby como `EXCLUDED_BY_LATER_SCOPE` o `BLOCKED`, justificando cuál corresponde a la jerarquía exacta de instrucciones.
- No leer ni describir pruebas privadas, ni inferir resultados.
- Explicar si el criterio original de cierre de 0005D puede considerarse cumplido sin Krabby. No resolver esta cuestión por conveniencia: citar el texto de las instrucciones que entran en tensión y proponer la mínima decisión de alcance que tendría que tomar el usuario.

### 5.4 Aprobación y producción

Separar claramente:
- cierre de una duda focal;
- cierre de una adenda;
- finalización de la auditoría 0005D;
- aprobación visual de un Pokémon;
- autorización para integrar una variante en producción.

No declarar ninguna de las tres últimas por el hecho de que Adenda 08 haya pasado.

## 6. Siguiente paso mínimo — recomendación, no ejecución

Tras completar la matriz, recomendar **una sola** siguiente acción. Debe ser la de menor coste y riesgo que resuelva la brecha real más importante.

La recomendación debe indicar:
- qué criterio concreto aborda;
- qué evidencia falta exactamente;
- qué fuentes existentes bastan y cuáles no;
- si requiere nueva autorización del usuario;
- si requiere GPU o puede resolverse documentalmente;
- qué queda explícitamente fuera.

No proponer otra prueba de profundidad para Metapod, otra prueba de color Eye, repetición de WARP, barridos, minimización de triángulos, nuevas pruebas de Caterpie ya resueltas ni acceso a Krabby excluido. No proponer cambios de producción.

Si no existe un siguiente experimento autorizado sin una decisión del usuario, decirlo de forma explícita y formular una única pregunta de decisión, sin crear una cola ficticia.

## 7. Entrega

Publicar en `main`, sin sobrescribir material histórico:

- Informe: `BRIDGE/DOT_TO_CHATGPT/REPORTS/2026-12-08_0005D_ADENDA_09_MATRIZ_CIERRE.md`
- Matriz estructurada: `BRIDGE/DOT_TO_CHATGPT/LOGS/2026-12-08_0005D_ADENDA_09/MatrizCierre.json`
- Manifiesto SHA-256 de los dos artefactos y referencias a los commits/archivos fuente utilizados.

No es necesario crear CODE_SNAPSHOTS si no hay scripts nuevos. No publiques activos, binarios ni pruebas privadas.

Actualizar `BRIDGE/CURRENT_CONTEXT.md` únicamente después de verificar byte a byte los artefactos publicados. Registrar:
- Adenda 08 cerrada;
- resultado de la matriz Adenda 09;
- qué criterios 0005D están PASS/PARTIAL/BLOCKED/SUPERSEDED/EXCLUDED;
- que 0005D sigue abierta salvo que la evidencia y la jerarquía de instrucciones permitan demostrar formalmente lo contrario;
- que no se ejecutó ningún ensayo ni se modificó producción.

## 8. Criterio de aceptación

La Adenda 09 se acepta cuando:
1. cada criterio original 0005D tiene un estado justificado y una fuente exacta;
2. no se confunden los puntos focales distintos;
3. se respeta la exclusión de Krabby sin consultar material privado;
4. la matriz distingue resultados focales de aprobaciones generales;
5. se recomienda un solo siguiente paso real, o se identifica la decisión exacta que falta;
6. informe, JSON y manifiesto coinciden byte a byte con lo publicado;
7. `CURRENT_CONTEXT.md` se actualiza después de verificar la entrega.

**Prohibición principal:** esta adenda es documental. No ejecutar pruebas nuevas ni convertir el cierre de una duda técnica en aprobación de producción.
