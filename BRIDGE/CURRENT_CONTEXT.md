# Contexto verificado — Stadium 1 HD

**Actualizado: 2026-12-07.** Este repositorio es el puente compartido para la comunicación con ChatGPT; no es el proyecto del juego. La rama de trabajo del puente es exclusivamente main.

**Proyecto local activo según el último baseline publicado:** F:/StadionLab/StadiumHD_Renderer_004, rama stadium-hd-audit-004, SHA de referencia 1134f29ed80cef583707f9cbe367f70c0ddc32d5. Dot debe volver a comprobar ruta, rama, HEAD, estado local y procesos antes de cada nueva operación; este SHA es el último baseline documentado, no una afirmación de que el proyecto local no haya avanzado.

## Último estado verificado

Última entrega de auditoría GPU: cb3e3305762dd1f0f9a9b42fef67021aadbb10fb.

### Caterpie (DEX 010), Metapod (DEX 011) y Krabby (DEX 098)

- Los tres modelos producen capturas completas en el host DX11 experimental en cuatro ángulos: 0, 47, 135 y 180 grados.
- Resolución de comparación: 900 × 650; pose de reposo/bind pose.
- Se generaron 24 capturas DX11 A/B del portador y 12 referencias Blender.
- El lado B registra **48 eventos DrawIndexed en total** entre los tres modelos y las cuatro vistas: Caterpie 24, Metapod 8 y Krabby 16. No son 48 por Pokémon ni 48 por primitiva.
- Márgenes mínimos de encuadre: Caterpie 12,9 %, Metapod 20,5 %, Krabby 23,1 %. Los tres superan el margen mínimo propuesto del 3 %.
- Krabby ya no produce capturas vacías en este banco experimental.
- Se comunicaron 57 pruebas automatizadas superadas.

### Fidelidad visual todavía pendiente

| Pokémon | IoU de silueta | Interior con diferencia máxima ≤2/255 |
|---|---:|---:|
| Caterpie | 0,98959–0,99113 | 91,29–97,17 % |
| Metapod | 0,99249–0,99443 | 93,21–97,20 % |
| Krabby | 0,98067–0,98259 | 96,02–98,21 % |

Ninguno alcanza los objetivos provisionales de IoU ≥0,995 e interior ≥99,5 %. **Ninguno está aprobado visualmente.**

La comparación publicada usa una máscara DX11 aproximada que identifica el fondo mediante el RGB exacto (19, 23, 31), mientras Blender usa alpha >127. No debe tratarse como máscara definitiva.

El comparador de cámara verifica directamente la matriz observada del primer fotograma; las otras matrices se calculan a partir del yaw, pero no se comparan contra cuatro matrices DX11 observadas. La cobertura de draw calls también debe endurecerse para comprobar el conjunto esperado por fotograma, las ausencias, duplicados y program IDs cero.

## Estado de las fases de auditoría 0002

- **A — PARTIAL.** La conciliación histórica explica los 39 pares que faltaban en la tabla WorldMix: 35 reutilizaban recibos y cuatro correspondían a capturas históricas vacías de Krabby. La suma histórica 599/677 no acredita dibujo por material ni aprobación visual.
- **B — PASS en candidato aislado.** Selección de salida por perfil probada con 13 casos sintéticos y 12 materiales de control reales (Caterpie, Metapod y Krabby). No integrada en el programa activo.
- **C — PARTIAL.** En diez controles se verificaron 131/131 objetos de malla, 187/187 primitivas, 197/197 comprobaciones de canal y 115.789/115.789 triángulos. No generalizar a todo el catálogo, todas las poses o todos los materiales.
- **D — PARTIAL.** Hay dependencias localizadas y material reproducible publicado; sigue pendiente el cierre transitivo completo del host.
- **E — PARTIAL.** El encuadre y las capturas GPU funcionan para Caterpie, Metapod y Krabby. Silueta, cámara por cada vista, alpha y Base Color necesitan la validación adicional descrita en la Instrucción 0003.
- **F — BLOCKED.** No ampliar todavía el soporte de subgrafos ni iniciar el pase masivo hasta cerrar la validación de estos controles.

## Instrucción siguiente

[Instrucción 0003 — validación separada de silueta, cámara y materiales](CHATGPT_TO_DOT/INSTRUCTIONS/0003_VALIDACION_SILUETA_CAMARA_Y_MATERIALES.md).

El alcance de 0003 se limita a Caterpie, Metapod y Krabby. Exige matrices DX11 observadas en las cuatro vistas, correspondencia exacta de draw calls por fotograma, máscaras explícitas independientes del color del fondo, separación de geometría y alpha, y un pase Base Color sin iluminación. No autoriza cambios en el ejecutable principal, originales ni procesos activos.

## Referencias

- [Informe técnico inicial 03C](DOT_TO_CHATGPT/REPORTS/2026-12-07_03C_STADIUMLAB.md)
- [Auditoría 0002-A: trazabilidad](DOT_TO_CHATGPT/REPORTS/2026-12-07_0002_A_TRAZABILIDAD.md)
- [Auditoría 0002-B: salida activa](DOT_TO_CHATGPT/REPORTS/2026-12-07_0002_B_SALIDA_ACTIVA.md)
- [Auditoría 0002-C/D: cobertura UV y piloto](DOT_TO_CHATGPT/REPORTS/2026-12-07_0002_CD_UV_Y_PILOTO.md)
- [Auditoría 0002-E: prueba GPU](DOT_TO_CHATGPT/REPORTS/2026-12-07_0002_E_GPU.md)
- [Manifiesto del snapshot 0002-E](DOT_TO_CHATGPT/CODE_SNAPSHOTS/2026-12-07_0002_E/MANIFEST.json)
- [Logs y métricas 0002-E](DOT_TO_CHATGPT/LOGS/2026-12-07_0002_E/)

## Protección

El último informe 0002-A comunicó como hash del ejecutable principal 2c24e132a10a7a70395c6fd2412337938cdc4718d264b2b3c6992eb122c41e31. Es un dato de baseline reportado y debe volver a comprobarse localmente antes de cualquier intervención.

Koffing, la Ruta B, los originales Blender/GLB, los recursos de terceros y el ejecutable principal deben permanecer protegidos. No se debe interrumpir ningún proceso independiente. No se ha autorizado integrar los cambios experimentales en producción.

## Actualización verificada — auditoría 0003

[Auditoría 0003: cámara, silueta y materiales](DOT_TO_CHATGPT/REPORTS/2026-12-07_0003_SILUETA_CAMARA_Y_MATERIALES.md). 4/4 cámaras por especie, 48 llamadas verificadas por pase, seis pases DX11. DX11/Cycles nativo no alcanza paridad; con el mismo muestreo el IoU estricto es 0,9999557–1, sin mover umbrales. El orden de filtrado/decodificación del atlas explica el principal error residual de Caterpie; candidato aislado 99,971–99,991 % con el color armonizado. Metapod y Krabby pasan el objetivo numérico de Base Color en la prueba armonizada, no en la configuración inicial. Los tres modelos encajan en las doce vistas y Krabby no está vacío. Los tres siguen sin aprobación visual final por residuos puntuales y F sigue bloqueada. Se conservan el código, métricas y el histórico anterior. No desplegado.
