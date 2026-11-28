# POC004 — Auditoría de integración externa

## Resultado
No se integra el parche completo de OpenCode: su ruta gráfica no es segura todavía. Esta revisión incorpora únicamente un sondeo de lectura N64M activado con PORT_EXTERNAL_MODELS=1 y limitado a la especie 006. Siempre conserva el modelo original. No se incluyen modelos, ROM, partidas, texturas ni binarios derivados.

## Fallos detectados en la entrega
- Model_LoadExternal conecta un hijo a sExternalModelNode antes de reservar e inicializar ese nodo.
- Se recorta un puntero host uintptr_t a uint32_t.
- encode_gfx usa struct.pack('<QQ') (16 bytes), pero el cargador avanza de 8 en 8. El contador de comandos también divide por 8.
- build_display_list calcula lotes de vértices sin emitir el flujo de vértices reordenado y duplicado correspondiente. Además reinicia ptr_offset en cada parte.
- sExternalModelBank global devuelve el mismo banco aunque cambie speciesId y no tiene ciclo de vida demostrado.
- Faltan comprobaciones de tamaños, límites, versión, asignaciones y referencias del modelo.
- El conversor escala UV dos veces por 32 y no compone las transformaciones glTF de los nodos ni aplica skinning.
- StadionPort.h debe usar tipos estándar según su propio contrato, no s32.
- Falta demostrar que el flujo de comandos termine correctamente, que la codificación de G_VTX y triángulos coincida con los macros/handlers reales y que los índices reconstruidos correspondan a los triángulos de entrada.

## Alcance del commit
Sondeo de cabecera y longitud real del fichero N64M v1. Límite defensivo de archivo 16 MiB (no es un límite demostrado del motor). No valida comandos ni renderiza geometría. Mantiene siempre la ruta original, incluso con un fichero correcto. Pendiente de CI y prueba local.

## Próximo paso
Corregir primero el conversor con pruebas sintéticas de reconstrucción de geometría y codificación F3DEX2. A continuación conectar una geometría propia mínima a un nodo válido usando las funciones existentes, sin reemplazar bancos de animación ni guardar punteros truncados. Texturas HD, modelos animados y efectos quedan fuera de este paso.
