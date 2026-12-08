# Reproducción y alcance de 0005C

## Auditoría independiente sin juego

Desde la raíz del puente, ejecutar:
```text
python BRIDGE/DOT_TO_CHATGPT/CODE_SNAPSHOTS/2026-12-08_0005C/verify_0005c.py BRIDGE/DOT_TO_CHATGPT/LOGS/2026-12-08_0005C
```

El verificador valida el manifiesto SHA-256, recibos y números de la entrega. No vuelve a ejecutar DX11 por sí mismo. Hay 34 ejecuciones y 136 fotogramas:
- Krabby-MRT: ocho ejecuciones, cuatro vistas cada una.
- Depth: 12 ejecuciones (tres especies × cuatro controles), cuatro vistas cada una.
- Index: diez ejecuciones (cinco por especie), cuatro vistas cada una.
- Krabby-47: cuatro ejecuciones, cuatro vistas cada una; solo 47° aporta telemetría focal nueva.

Los JSON y recibos copiados son idénticos byte a byte a los archivos locales. Los DX11.log son extractos de líneas estructuradas de matrices, estados, dibujos y controles, con el hash del log completo en Run.json y Receipt.json. El conteo qa-draw representa la primitiva cargada, no los tres rangos reales del ensayo Index; esos rangos están en qa-index. En los Metrics-*.json, las cuatro entradas de sample y count corresponden a muestras 0,1,2,3. Loci.json guarda posiciones de 0005B; Resultados.json los ocho readbacks y las cuatro lecturas UV/triángulo/programa reunidas en 0005C. Body00At47-Results.json junta los cuatro pares UV/ID/RGBA/profundidad en los 19 puntos; Krabby47-Body00.json conserva los valores de referencia y el control previo. COMPARATIVA_47.svg grafica estos números sin reproducir imágenes ni siluetas del juego.

## Reejecutar con los insumos locales autorizados

Windows/DX11, Python 3.12 con NumPy/Pillow y el toolchain clang++ del laboratorio. Copiar estos scripts a una carpeta aislada de trabajo equivalente a F:/Stadium03C-0005C (no sobreescribir la evidencia). La ubicación esperada de los insumos y herramientas ya está descrita en 0003, 0004, 0005 y 0005B. En concreto: shell con TEMP/Stadium03C-0003 (instrument_0003, compare de cámara, configuración real de los draws), F:/Stadium03C-0004 (host, fixture, readback y referencia), F:/Stadium03C-0005 (residues, trace y LOD), F:/Stadium03C-0005B (host MRT, DLL de control anterior y recibos). Las carpetas del puente incluyen fuentes publicables y recibos, pero **no** sustituyen a los originales locales, los EXR/planos de referencia, capturas, binarios ni texturas. Usar pasos anteriores y respetar sus hashes. No iniciar el juego de producción.

1. Ejecutar locate.py para identificar las 38 filas a partir de las réplicas 0005B. Luego probe.py build, probe.py run. Este último crea Run0–5. Antes de score.py, generar las dos réplicas con MRT apagado desde la misma carpeta: python -c "import probe; probe.run('Run6','stock',False); probe.run('Run7','encoded',False)".
2. Para cada DEX 10, 11 y 98: depth_candidate.py DEX build, depth_candidate.py DEX run y score_depth.py DEX. Mismo binario por DEX y variación únicamente del modo de profundidad. En cada escena verificar los estados 4/2 en DX11.log.
3. Para 10 y 11: index_omission.py DEX build, index_omission.py DEX run, score_index.py DEX. El shader de color no gana salidas extra. Contrastar Full y split antes de interpretar el corte real de cada candidato.
4. krabby47.py, probe47.py build, probe47.py run, probe47.py score. El binario DLL debe ser exactamente el de probe.py; solo se recompila el host con otras posiciones. No recalcular la lista histórica a partir del pase nuevo.
5. Conservar evidencia reproducida en carpeta nueva. Un nuevo driver o compilación puede alterar la selección de muestras; reportar discrepancias en vez de sobrescribir. No tratar ninguna de estas pruebas como aprobación visual o paso al ejecutable principal.

## Exclusiones y limitaciones
ROMs, modelos originales, texturas, bibliotecas y DLL/EXE no se distribuyen. También quedan fuera PNG/PPM, RGBA y planos completos de píxeles (permiten reconstruir el fotograma protegido) y los binarios MRT; para ellos se publican hashes, metadatos y datos focales numéricos. Los planos omitidos quedan accesibles solo en el laboratorio autorizado. No hay publicación de otras investigaciones. La entrega conserva los datos y la reproducibilidad numérica en la medida que permite esta separación.

