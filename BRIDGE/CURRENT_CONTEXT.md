# Contexto inicial — Stadium 1 HD

Este contexto procede del último informe comunicado por Dot al usuario. No se ha verificado todavía contra los archivos locales de StadiumLab.

## Último estado comunicado

- 599/677 subgrafos de materiales comprobados en DX11.
- 78 subgrafos pendientes.
- Ningún modelo nuevo aprobado visualmente en el cierre de esa tanda.
- La validación visual sigue separada de la comprobación técnica de subgrafos.
- Se corrigió un falso error del verificador UV: antes comparaba posiciones locales de Blender con posiciones transformadas del GLB.
- La comparación posterior debe mantener el mismo espacio de coordenadas.
- La prueba de encuadre en Caterpie y Metapod mostró que el banco de pruebas corta los modelos; la siguiente corrección debe ser común y no retocar texturas.
- Los originales y el ejecutable principal deben permanecer intactos.

## Identificadores comunicados

- `cd2789b`: punto de recuperación comunicado.
- `2ae0f33`, `0996318`, `e3521c1`: identificadores comunicados por Dot; verificar en el repositorio local antes de tratarlos como commits publicados.

## Próxima prioridad conocida

Corregir el encuadre del banco de pruebas de forma común, repetir las comparativas Blender/DX11 en el mismo espacio de coordenadas, pose, cámara e iluminación, y continuar la validación sin confundir subgrafos reconocidos con Pokémon aprobados.

Dot debe actualizar este archivo cuando confirme el estado local actual.
