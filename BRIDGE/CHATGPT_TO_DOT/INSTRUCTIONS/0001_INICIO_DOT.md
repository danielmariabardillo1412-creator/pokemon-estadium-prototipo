# Instrucciones de incorporación para Dot — Stadium S

Fecha de inicio: 2026-12-07

## Destino obligatorio

- Repositorio: https://github.com/danielmariabardillo1412-creator/pokemon-estadium-prototipo
- Rama de trabajo: `main`
- Este repositorio se ha reutilizado como **puente compartido Dot ↔ ChatGPT**.
- Ya no contiene el prototipo anterior en el árbol actual. No reconstruirlo ni volver a subirlo.
- No usar el repositorio `pokemon-estadium-prototipo` como código fuente del juego: ahora es exclusivamente el puente.
- El proyecto activo de desarrollo sigue siendo StadiumLab, fuera de este repositorio.

## Qué hacer ahora

1. Sincronizar la rama `main` y comprobar que el árbol contiene la nueva estructura `BRIDGE/`.
2. Leer `README.md`, `BRIDGE/README.md` y `BRIDGE/CURRENT_CONTEXT.md`.
3. Localizar el proyecto activo en la ruta local conocida: `F:\\StadionLab\\StadiumHD_Renderer_004`. Si esa ruta no existe o no es la activa, informar de la ruta real; no adivinar ni modificar otro proyecto.
4. Auditar el estado local real de Stadium 1 y actualizar `BRIDGE/CURRENT_CONTEXT.md` si difiere del último estado comunicado.
5. Crear un informe técnico exhaustivo en `BRIDGE/DOT_TO_CHATGPT/REPORTS/` que describa la arquitectura, importador, Ruta B, extracción de materiales, UV, shaders HLSL, renderer DX11, editor, comparadores, pruebas y estado actual.
6. Preparar copias selectivas de código fuente en `BRIDGE/DOT_TO_CHATGPT/CODE_SNAPSHOTS/` para que ChatGPT pueda revisar y proponer cambios concretos. Priorizar:
   - extracción y conversión de materiales;
   - lectura y transformación UV;
   - construcción del grafo de materiales y traducción de nodos;
   - shaders HLSL;
   - renderer DX11 y estados de profundidad/transparencia;
   - comparador Blender/DX11 y corrección de encuadre;
   - pruebas automatizadas y scripts de validación.
7. Para cada archivo copiado, registrar ruta original, SHA-256, versión/commit local, función y motivo de inclusión.
8. Añadir logs y capturas que demuestren las pruebas relevantes, con condiciones reproducibles.
9. Publicar un informe para ChatGPT más completo que el resumen habitual para el usuario.
10. Informar al usuario cuando la primera publicación esté terminada, incluyendo commit SHA y lista exacta de archivos.

## Estado de partida comunicado por el usuario

- 599/677 subgrafos de materiales comprobados en DX11.
- 78 pendientes.
- Ningún modelo nuevo aprobado visualmente en el cierre de esa tanda.
- La validación visual sigue separada de la comprobación técnica.
- La siguiente tarea comunicada era corregir el encuadre común del banco de pruebas y repetir comparativas Blender/DX11 en el mismo espacio de coordenadas, pose, cámara e iluminación.

Estos datos son el último estado comunicado, no una verificación del contenido local. Confirmarlos antes de actualizarlos.

## Reglas críticas

- No modificar StadiumLab durante esta tarea de preparación.
- No detener, reiniciar ni duplicar procesos de desarrollo que estén activos.
- No alterar originales de Blender, ejecutable principal, modelos ni recursos de StadiumLab.
- No subir ROMs, ejecutables del juego original, recursos extraídos, modelos o texturas de terceros sin autorización de redistribución, secretos, tokens ni datos personales.
- Este repositorio es **público**: todo lo que se publique aquí será visible públicamente.
- No subir el proyecto entero ni grandes carpetas por comodidad. Compartir únicamente los archivos necesarios para la auditoría.
- No presentar hipótesis como hechos ni declarar modelos aprobados por el mero hecho de compilar o dibujarse.
- No sobrescribir informes anteriores: cada tanda debe tener fecha y nombre propio.
- No crear otro repositorio ni otra rama salvo que el usuario lo solicite.
- No publicar nada fuera de la rama `main`.

## Formato de informe

Cada informe debe incluir:
- objetivo;
- estado anterior y posterior;
- hechos comprobados e hipótesis separados;
- archivos examinados y modificados;
- hashes y versiones;
- comandos y parámetros de prueba;
- métricas completas;
- capturas comparables;
- fallos y regresiones;
- limitaciones;
- siguiente acción recomendada.

## Qué espera ChatGPT

ChatGPT utilizará los archivos de este repositorio como contexto compartido cuando el usuario solicite revisar Stadium S. Dot debe proporcionar código y evidencia suficientes para que la revisión sea técnica y concreta, no limitarse a un resumen narrativo.

Las propuestas de ChatGPT se revisan primero; Dot decide cómo integrarlas en el entorno local y valida cualquier cambio antes de aplicarlo.
