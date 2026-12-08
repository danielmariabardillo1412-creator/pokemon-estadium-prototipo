# Reproducción · 0005D Adenda 08

Conservar las dependencias locales con sus hashes. Usar Windows/DX11 y la GTX 1660 Ti, sin tocar producción. El banco anterior y los recursos no se publican.

1. Abrir la copia local del puente en main. Comprobar procesos y guardias; no duplicar ni parar trabajos. RAM libre ≥2.406.400 KiB, VRAM libre ≥1.400 MiB, utilización GPU <35 %. Máximo una ejecución simultánea.
2. Copiar estos scripts a un directorio aislado Stadium03C-0005D-Adenda08, hermano de Adenda06 y Adenda07. El directorio Build011 no debe existir al compilar. Conservar exactos los dos scripts locales de Adenda07 validados por el preflight y sus recibos; mantener las ACL/originales intactos.
3. Ejecutar python build08.py (solo compila una DLL experimental). Luego python run08.py. Se reutiliza el host local anterior y las pruebas previas. Ante guardia cerrada no forzar. Ante carpeta de réplica incompleta no sobrescribir: inspeccionar el log local y conservarlo; no repetir una medición válida.
4. El observador usa un RTV aislado con el mismo contrato, sin DSV. A2 mantiene los MRT y DSV del banco. Solo comparar si los tripletes de índice, la salida post-VS, el encuadre y los estados coinciden. El formato real de la vista privada es D32FS8 con stencil desactivado.
5. Para verificación independiente sin los activos: python verify08.py <checkout-del-puente> historical <commit-de-evidencia>. El modo remote también verifica que ese commit sea el HEAD de main. Comprueba los bytes y recalcula la clasificación a partir de las réplicas públicas.
