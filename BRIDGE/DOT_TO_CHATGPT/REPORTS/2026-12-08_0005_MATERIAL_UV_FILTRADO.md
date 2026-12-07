# Auditoría 0005 — Material, UV y filtrado por muestra

**Alcance:** Caterpie 010 / BodyVco01, Metapod 011 / Eye, Krabby 098 / Body00. No se modificaron originales, Koffing, la Ruta B, el ejecutable principal ni los procesos activos. No se integra ni se amplía al catálogo. **Resultado:** se separaron discrepancias de UV/evaluación y de orden de filtrado sRGB. Sigue sin haber paridad técnica por muestra ni aprobación visual.

## 1. Recuperación de residuos y protección

Puente inicial 7c86cd52edb2d008c3ef7e279476445db37b268d, rama main. El SHA final es el del commit que contiene este informe. Checkout local stadium-hd-audit-004 en 1134f29ed80cef583707f9cbe367f70c0ddc32d5, con ShaderBridge no rastreado que ya existía. Ejecutable principal antes/después: SHA-256 2c24e132a10a7a70395c6fd2412337938cdc4718d264b2b3c6992eb122c41e31. Los SHA de los renders y profundidades 0004 se verificaron antes de usarlos; no se repitieron sus fixtures ni se sobrescribió su histórico.

Se escogieron de manera determinista los seis residuos principales por material/vista con color 0004, ID de programa, triángulo local, profundidad coincidente y cobertura en los datos GPU/Blender. Resultado: 72 puntos focales, además de recuentos en toda la superficie elegible. No se confunde ID GPU con prueba de identidad de superficie de Cycles. La cámara y el inventario permanecieron iguales en el factorial.

| Caso | Vista/píxel/muestra | Primitiva/triángulo | DX11 RGB | Blender RGB | Evidencia |
|---|---|---|---|---|---|
| Caterpie BodyVco01 | 180°, (430,396), s3 | 5/108 | 204,198,120 | 79,113,59 | En s0–s2 las UV coinciden; en s3, U=0,262836 en GPU y 0,204792 en Blender. El desvío ya existe antes de consultar el texel. |
| Metapod Eye | 135°, (322,288), s2 | 1/76 | 211,219,197 | 122,150,65 | Cuatro RGB GPU iguales. U=0,211447 en GPU y 0,166200 en Blender. La diferencia no desaparece forzando LOD 0. |
| Krabby Body00 | 135°, (404,332), s3 | 3/34 | 210,177,162 | 209,167,139 | UV equivalentes a 0,000004; con los mismos cuatro texeles, decodificar antes da 210,177,162, e interpolar primero da 209,167,139. |

Los mayores desvíos y sus coordenadas por las doce vistas están en Strata.json. El empate de profundidad de Caterpie del informe 0004, (449,483), permanece atribuido y es un caso diferente.

## 2–3. Interpolación, sampler y transferencia

- Se capturaron las UV efectivas y magnitudes de ddx/ddy por muestra, CalculateLevelOfDetail (LOD efectivo tras clamp), RGBA antes del resolve y profundidad. La dupla U/V de DX11 se recuperó de los bits IEEE 32 almacenados en los cuatro canales de salidas diagnósticas, en dos pases. No se interpreta el A de esas salidas como cobertura: se valida con el DSV y el pase de color. La referencia de Blender consulta el vector real de textura, con las posiciones 4× ya medidas en 0004; se aplica únicamente el cambio de origen V para compararlo. Cada punto publica los hashes de sus buffers, pesos de cuatro texeles, muestras antes/después de la transferencia y correspondencia del ID.
- Bindings en cuestión: los tres usan filtro MIN_MAG_LINEAR_MIP_POINT, WRAP U/V, 1 mip y LOD efectivo 0. SRV 28 en Caterpie con perfil experimental; 29 en Eye de Metapod y Body00 de Krabby antes del ensayo. Los atlas están fijados por hash, no se editaron. La procedencia de la política automática de filtrado sigue sin acreditarse universalmente.
- En Caterpie a 0°, (421,336), s2, los cuatro valores U/V diagnósticos GPU son 0,283864/0,077844 mientras Blender distingue sus cuatro puntos. Al cambiar únicamente el cuerpo del pase diagnóstico, SampleLevel da [111,133,75] y SampleGrad [201,198,123]. **Esto no demuestra un defecto del LOD**: registrando Sample, SampleLevel(0) y SampleGrad en la misma invocación con un solo q, dan R=[201,201,201]. Ese control sin cambio de expresión de UV dio **el mismo R en 72/72 puntos**. Por tanto se atribuye sensibilidad a la evaluación/variante del shader, no a tres filtros distintos a igual UV. La causa exacta de que algunos grupos mantengan coordenadas idénticas queda abierta.
- En Metapod (401,297), a 47° y s3, la UV de la sonda coincide con Blender, pero una variante aislada da 159 y otra 115 en R. En la invocación conjunta las tres instrucciones dan R=159. No hay evidencia para cambiar el perfil de filtrado de toda la textura del ojo. El máximo de 132/255 a 135° viene acompañado de UV diferentes.
- En Krabby a 0° (499,338), el DX11 y la referencia Blender discrepan también en UV/evaluación; el origen exacto queda por clasificar para ese punto. En 135° y 180° sí se demostró por muestra una contribución de orden de transferencia en Body00 con UV equivalentes. El ensayo individual de Body00 cambió únicamente su binding de subgrafo: pasó de **84,918–91,016 % a 99,178–99,890 %** de sus muestras elegibles sin erosión. Sin embargo, al recompilar se modificaron también **12.586 muestras comparables** de otros materiales (hasta 143/255 entre binarios) pese a no cambiar sus perfiles declarados. Eso no es un control limpio: se rechaza para integración y no se extrapola a Body01. Hay que separar el cambio del binding de la perturbación por recompilación, idealmente con un selector en la misma DLL y lectura simultánea.

## 4–5. Factorial y validación

A: shader original y SRV original. B: shader evaluado por muestra y SRV original. C: shader original por píxel y tratamiento de atlas del control Caterpie. D: B+C. E: mejor baseline experimental correspondiente (D para Caterpie; B para los otros dos) con el nivel explícito 0. C/D no se aplican a Metapod ni Krabby. En esta tabla se mantiene la misma tolerancia 2/255, el mismo umbral 99,5 % y una máscara común por comparación. Se muestran valores resueltos con erosión 2 px; la última columna son las cuatro muestras de E por separado. Los JSON publican además sin erosión, por material, por vista, por muestra y el número excluido. No se toma el promedio como aprobación de las cuatro muestras.

| Especie | Vista | A % | B % | C % | D % | E % | E: muestras 0,1,2,3 (%) |
|---|---:|---:|---:|---:|---:|---:|---|
| Caterpie | 0° | 96.283 | 97.739 | 96.361 | 99.730 | 99.720 | 98.399, 98.613, 98.604, 98.498 |
| Caterpie | 47° | 93.394 | 96.619 | 93.995 | 99.935 | 99.935 | 96.748, 96.560, 96.565, 96.704 |
| Caterpie | 135° | 94.976 | 97.439 | 95.542 | 99.975 | 99.975 | 96.732, 96.662, 96.701, 96.701 |
| Caterpie | 180° | 97.251 | 98.245 | 97.276 | 99.734 | 99.752 | 99.855, 99.837, 99.713, 99.668 |
| Metapod | 0° | 95.789 | 99.678 | — | — | 99.656 | 98.541, 98.287, 98.284, 98.524 |
| Metapod | 47° | 96.211 | 99.700 | — | — | 99.700 | 97.248, 97.368, 97.336, 97.328 |
| Metapod | 135° | 97.485 | 99.884 | — | — | 99.877 | 99.161, 99.070, 99.068, 99.164 |
| Metapod | 180° | 98.239 | 99.955 | — | — | 99.945 | 99.904, 99.865, 99.901, 99.888 |
| Krabby | 0° | 97.990 | 99.053 | — | — | 99.116 | 99.280, 99.287, 99.306, 99.325 |
| Krabby | 47° | 98.439 | 99.252 | — | — | 99.321 | 99.153, 99.263, 99.277, 99.199 |
| Krabby | 135° | 99.336 | 99.732 | — | — | 99.778 | 99.767, 99.777, 99.657, 99.781 |
| Krabby | 180° | 99.312 | 99.536 | — | — | 99.582 | 99.664, 99.664, 99.609, 99.628 |

En Caterpie, el cambio C aislado es pequeño y la mejora de combinar B+C es mayor que sumar los cambios individuales en las cuatro vistas. E muestra que obligar mip 0 no cierra el problema. En un control extra se probaron los offsets reales por EvaluateAttributeSnapped, en vez de EvaluateAttributeAtSample: no mejoró consistentemente los cuatro ángulos. Metapod mejora al evaluar por muestra, pero presenta residuos importantes del ojo a pesar del resolve. Krabby sigue por debajo del umbral resuelto en algunas vistas y el ensayo de Body00 no es apto para promoverse. **Los tres siguen sin aprobar por muestra.**

Se ejecutaron 7 pruebas nuevas (parseo HLSL, reescritura SampleLevel, texeles controlados, wrap y pesos) y las capturas GPU de factorial/LOD, las siete capas de traza por material, el control simultáneo y los dos ensayos adicionales. No se contabilizan como reejecutadas las 111 pruebas históricas de 0004. Contactos, texturas, referencias y buffers se conservan localmente en F:/Stadium03C-0005; comparativas en Contactos_LOCAL. No se publican recursos de terceros.

**Siguiente paso:** captura multiobjetivo en la misma invocación de UV efectiva, gradiente, muestra y color, asociarla a ID/triángulo y controlar el perfil Body00 sin recompilar la DLL. Mantener el umbral, la Fase F bloqueada y los tres controles como único alcance.

[Código y manifiesto](../CODE_SNAPSHOTS/2026-12-08_0005/) · [Recibos, métricas y pruebas](../LOGS/2026-12-08_0005/).
