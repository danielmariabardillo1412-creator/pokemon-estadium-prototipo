# Protocolo del puente Stadium S

## Carpetas

- `DOT_TO_CHATGPT/REPORTS/`: informes técnicos completos, fechados y versionados.
- `DOT_TO_CHATGPT/LOGS/`: logs relevantes y resultados de pruebas.
- `DOT_TO_CHATGPT/CAPTURES/`: capturas A/B y mosaicos con nombres explicativos.
- `DOT_TO_CHATGPT/CODE_SNAPSHOTS/`: copias selectivas de archivos fuente, con ruta y hash de origen.
- `CHATGPT_TO_DOT/REVIEWS/`: auditorías y revisiones de ChatGPT.
- `CHATGPT_TO_DOT/INSTRUCTIONS/`: instrucciones aprobadas para Dot.
- `CHATGPT_TO_DOT/PATCHES/`: propuestas de diff; no aplicar sin revisión de Dot.
- `SHARED_SOURCE/`: documentación y fragmentos mínimos compartidos cuando sean necesarios.

## Reglas de comunicación

1. No sobrescribir informes anteriores: crear un archivo nuevo con fecha/hora o número de tanda.
2. Todo resultado debe distinguir **hecho comprobado**, **hipótesis**, **fallo**, **no probado** y **aprobado**.
3. No declarar un Pokémon aprobado porque compile o sea visible.
4. Informar los comandos, configuración, cámara, pose, fotograma, iluminación, hashes y condiciones de prueba necesarios para reproducir los resultados.
5. Cada copia de código debe indicar su ruta original, hash/commit local, fecha de copia y motivo de inclusión.
6. Las propuestas de ChatGPT son revisiones, no órdenes automáticas. Dot debe comprobar contexto, dependencias y regresiones antes de aplicarlas.
7. No modificar desde este repositorio el proyecto local StadiumLab. Este puente almacena material compartido y propuestas.
8. No publicar secretos, ROMs ni recursos protegidos.

## Informe mínimo de cada tanda

- Objetivo y alcance.
- Estado anterior y posterior.
- Archivos modificados y hashes.
- Cambios concretos.
- Pruebas ejecutadas y resultados.
- Comparativas visuales.
- Regresiones y limitaciones.
- Pendientes y siguiente acción.
- Identificador de recuperación local.
