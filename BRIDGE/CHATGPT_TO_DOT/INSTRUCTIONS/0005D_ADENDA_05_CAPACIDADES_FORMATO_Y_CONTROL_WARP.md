# 0005D Adenda 05 — Capacidades del formato y control WARP

**Fecha:** 2026-12-08  
**Rama:** main  
**Alcance:** Caterpie 010 y Metapod 011.  
**Relación con la cola:** complemento técnico de la Adenda 04. No la cancela ni autoriza saltarse su siguiente validación de vistas/materiales afectados. Esta adenda añade dos controles antes de generalizar el cambio de flags: consulta explícita de capacidades D3D11 y comparación controlada con WARP.

## 1. Objetivo

Determinar si el cambio observado al añadir D3D11_BIND_SHADER_RESOURCE a la superficie MSAA de color depende de:
- las capacidades declaradas por el dispositivo para el formato y MSAA 4×;
- la combinación real de flags y descriptores del recurso;
- la implementación del adaptador NVIDIA frente al rasterizador software WARP.

WARP es un control de implementación, no una referencia de verdad ni una prueba automática de defecto del driver. Una diferencia NVIDIA/WARP solo permite acotar la investigación; no identifica por sí sola el mecanismo interno.

El objetivo principal sigue siendo reproducir correctamente texturas, UV, materiales y colores dentro de Stadium conservando geometría y recursos originales. No se optimizan ni reducen triángulos.

## 2. Evidencia de partida que no debe repetirse

Usar como baseline el informe publicado de Adendas 03/04:
- Informe: `BRIDGE/DOT_TO_CHATGPT/REPORTS/2026-12-08_0005D_ADENDA_03_VALIDACION_READBACK_MSAA.md`
- Datos: `BRIDGE/DOT_TO_CHATGPT/LOGS/2026-12-08_0005D_ADENDA_03/`
- Snapshot y manifiesto: `BRIDGE/DOT_TO_CHATGPT/CODE_SNAPSHOTS/2026-12-08_0005D_ADENDA_03/`
- Commit de baseline: `29c94cbe0dbc74a0833640a38cbb11f5933b4ef0`

Hallazgos ya publicados:
- GPU: NVIDIA GeForce GTX 1660 Ti, driver 596.36; Windows 10 Pro for Workstations.
- Color: 900×650, DXGI_FORMAT_R8G8B8A8_UNORM, SampleDesc.Count=4, Quality=0.
- Depth: recurso DXGI_FORMAT_R32G8X24_TYPELESS; DSV DXGI_FORMAT_D32_FLOAT_S8X24_UINT; SRV DXGI_FORMAT_R32_FLOAT_X8X24_TYPELESS.
- La variante experimental de color usa BindFlags 40 decimal (0x28 = RENDER_TARGET | SHADER_RESOURCE); la ruta histórica usaba 32 decimal (0x20 = RENDER_TARGET). En el control publicado, añadir SHADER_RESOURCE solo a color reproduce el cambio; añadirlo solo a depth no lo reproduce.
- La divergencia aparece antes de ResolveSubresource y también cambia el resolve independiente.
- El delta focal frente a Blender pasó de 125 a 0/255 en Caterpie y de 132 a 1/255 en Metapod bajo el contrato experimental.
- El lector independiente y el histórico coinciden bajo el mismo contrato MSAA; esto no certifica el mecanismo interno del hardware/driver.

No repetir las 224 ejecuciones anteriores, las 106 ejecuciones de continuación, las 42 pruebas focales ni la matriz A–F ya publicada. No volver a minimizar triángulos ni retirar primitivas.

## 3. Preflight obligatorio y respeto a procesos activos

Antes de cualquier ejecución:
1. Leer `BRIDGE/CURRENT_CONTEXT.md`, esta adenda y la Adenda 04 completa.
2. Comprobar ruta local, rama, HEAD, `git status`, cambios sin guardar, hashes de host/DLL/shaders y procesos activos. El SHA local histórico del contexto no demuestra el estado actual.
3. No interrumpir, matar, reiniciar ni duplicar procesos activos. Si hay una ejecución GPU en curso, dejarla terminar su tramo y conservar el checkpoint; no iniciar otra prueba GPU en paralelo.
4. Si el entorno local no permite aislar el banco, registrar BLOCKED y no tocar producción.

## 4. Consulta de capacidades en NVIDIA

Añadir al host experimental una fase de consulta, sin alterar el render ni los recursos existentes. Ejecutarla sobre el dispositivo NVIDIA utilizado por el banco.

### 4.1 CheckFormatSupport

Llamar a ID3D11Device::CheckFormatSupport y conservar HRESULT y máscara completa devuelta para:
- DXGI_FORMAT_R8G8B8A8_UNORM (RTV/color y SRV/color).
- DXGI_FORMAT_R32G8X24_TYPELESS (recurso depth, si la consulta lo admite).
- DXGI_FORMAT_D32_FLOAT_S8X24_UINT (DSV/depth).
- DXGI_FORMAT_R32_FLOAT_X8X24_TYPELESS (SRV/depth).

Interpretar y registrar por separado, cuando sean aplicables, los bits:
- D3D11_FORMAT_SUPPORT_RENDER_TARGET
- D3D11_FORMAT_SUPPORT_SHADER_SAMPLE
- D3D11_FORMAT_SUPPORT_MULTISAMPLE_RENDERTARGET
- D3D11_FORMAT_SUPPORT_MULTISAMPLE_LOAD
- D3D11_FORMAT_SUPPORT_MULTISAMPLE_RESOLVE
- D3D11_FORMAT_SUPPORT_DEPTH_STENCIL

No asumir que todos los bits son aplicables a todos los formatos. Conservar también la máscara hexadecimal completa; no limitar el informe a PASS/FAIL.

### 4.2 CheckMultisampleQualityLevels

Llamar a ID3D11Device::CheckMultisampleQualityLevels con SampleCount=4 para los formatos tipados usados por el destino de color y el DSV de profundidad. Registrar HRESULT y número de niveles de calidad devueltos. El Quality=0 actual es el índice de calidad solicitado en el descriptor; no debe confundirse con que el dispositivo devuelva cero niveles disponibles.

Si procede, registrar también el resultado para SampleCount=1 como control, sin cambiar el banco 4×.

### 4.3 Creación real de recursos

Las consultas anteriores no sustituyen a la validación del descriptor concreto. Para ambas variantes de color:
- RENDER_TARGET solamente.
- RENDER_TARGET | SHADER_RESOURCE.

Crear recursos de prueba aislados con los mismos formatos, dimensiones, SampleDesc, mip levels y array size del banco. Registrar HRESULT de CreateTexture2D, CreateRenderTargetView y CreateShaderResourceView cuando corresponda, además de todos los mensajes de la capa debug disponible.

Mantener fijos los flags de depth durante este control. No combinar simultáneamente cambios de color y depth.

Registrar:
- feature level concedido;
- adaptador, VendorId, DeviceId, LUID y driver;
- versión de runtime/Windows;
- formato, dimensiones, SampleCount y Quality;
- descriptores de recurso y vistas;
- máscaras completas de CheckFormatSupport;
- resultados de CheckMultisampleQualityLevels;
- HRESULT y mensajes debug;
- hashes de host, fuente, DLL y shaders.

No cambiar driver, configuración global, formato, SampleCount, Quality, shader, sampler, filtro, UV, profundidad ni geometría.

## 5. Control WARP, solo si admite el mismo contrato

Consultar WARP mediante un dispositivo experimental creado con D3D11CreateDevice y D3D_DRIVER_TYPE_WARP. No modificar el ejecutable principal ni el renderer de producción.

Primero repetir en WARP las consultas de la sección 4. Si WARP no admite el mismo feature level, los formatos exactos, MSAA 4× y el descriptor de recursos necesario, declarar el control BLOCKED/NO COMPARABLE. No rebajar automáticamente el feature level, no cambiar a otro formato y no reducir a 1× para fabricar una comparación.

Si ambos dispositivos admiten el mismo contrato:
- Ejecutar solo Caterpie 010 en (430,396), yaw 180°, y Metapod 011 en (322,288), yaw 135°.
- Usar Full/original geometry, no máscaras de triángulos.
- Comparar las dos variantes de creación de la superficie de color: RENDER_TARGET solamente frente a RENDER_TARGET | SHADER_RESOURCE.
- Mantener depth, shader, DLL de especie, texturas, cámara, viewport, estado OM, orden de draw y ruta de copia/lectura idénticos.
- Mantener SampleCount=4 y Quality=0.
- Usar el mismo procedimiento de copia MSAA a un clon SRV y lectura fija por índice que ya se validó. No introducir lectura directa en una variante y copia en la otra.
- Hacer tres réplicas independientes por condición, alternando el orden de las variantes. No ejecutar WARP en paralelo con el banco NVIDIA.
- Conservar por muestra RGBA, D32, cobertura, resolve real y por LUT, HRESULT, orden de comandos, descriptores y hashes.
- Consultar y registrar GetSamplePosition para los cuatro índices en ambos dispositivos. Si las posiciones físicas difieren, no comparar ciegamente sample 0 con sample 0: emparejar por posición física cuando sea posible o declarar las muestras no comparables.

Si la DLL o el host no permiten crear el dispositivo WARP sin alterar producción, no hacer un port improvisado. Documentar el bloqueo y entregar solo las consultas de capacidades que sí se hayan podido realizar.

## 6. Interpretación obligatoria

Separar hechos, inferencias y límites:
- Si las máscaras de formato o niveles de calidad difieren, indicar exactamente qué capacidad difiere; no atribuirlo automáticamente a la causa del color.
- Si NVIDIA cambia entre los dos descriptores y WARP no, el resultado es compatible con una diferencia específica de la ruta del adaptador/hardware, pero no demuestra un bug del driver.
- Si ambos cambian de forma equivalente, la causa puede estar en la semántica del recurso, runtime o ruta común; tampoco demuestra una causa única.
- Si los patrones de muestra o feature levels no coinciden, no presentar una comparación directa por índice como evidencia.
- Si no hay diferencias, dejar constancia de los controles y continuar con la Adenda 04.
- Ningún resultado de esta adenda aprueba un Pokémon ni autoriza modificar producción.

## 7. Siguiente paso

Al terminar esta comprobación, volver al procedimiento de la Adenda 04: fijar el contrato de color validado únicamente en una copia del banco y comprobar solo las vistas/materiales afectados. No generalizar a otros Pokémon ni al catálogo completo hasta tener evidencias por vista y regresiones controladas.

Si WARP queda bloqueado, no detener el proyecto: cerrar la consulta NVIDIA con sus límites y continuar la validación aislada de la Adenda 04.

## 8. Restricciones invariables

- Solo Caterpie 010 y Metapod 011 en esta tanda.
- Krabby 098 queda completamente fuera; no leer, publicar, resumir ni incorporar sus pruebas privadas.
- Venomoth sigue aparcado.
- No modificar producción, EXE principal, renderer/DLL de producción, modelos originales, GLB, geometría, normales, UV, texturas, materiales, esqueletos ni animaciones.
- No tocar Koffing ni Ruta B.
- No cambiar filtros, samplers, shader o recursos de producción.
- No minimizar triángulos, repetir delta debugging ni buscar máscaras.
- No interrumpir procesos activos.
- Todos los experimentos deben ejecutarse en copias aisladas y conservar trazabilidad.

## 9. Entrega

Publicar solo evidencias autorizadas de Caterpie y Metapod en main, sin sobrescribir material histórico:
- `BRIDGE/DOT_TO_CHATGPT/REPORTS/2026-12-08_0005D_ADENDA_05_CAPACIDADES_Y_WARP.md`
- `BRIDGE/DOT_TO_CHATGPT/LOGS/2026-12-08_0005D_ADENDA_05/`
- `BRIDGE/DOT_TO_CHATGPT/CODE_SNAPSHOTS/2026-12-08_0005D_ADENDA_05/`

Incluir informe completo, consultas y recibos JSON, resultados por muestra, descriptores, HRESULT, mensajes debug, entorno, hashes, scripts propios de reproducción y manifiesto SHA-256 con verificador. No publicar ROMs, binarios del juego original, recursos protegidos ni datos privados de Krabby. Actualizar CURRENT_CONTEXT.md solo después de verificar commit y archivos.

Estados permitidos: PASS (solo para las consultas/controles concretos), PARTIAL o BLOCKED. La auditoría 0005D permanece abierta y 0005C sigue siendo la última auditoría completada.

## 10. Referencias técnicas

Documentación oficial:
- ID3D11Device::CheckFormatSupport: https://learn.microsoft.com/en-us/windows/win32/api/d3d11/nf-d3d11-id3d11device-checkformatsupport
- D3D11_FORMAT_SUPPORT, incluidos MULTISAMPLE_RENDERTARGET, MULTISAMPLE_LOAD y MULTISAMPLE_RESOLVE: https://learn.microsoft.com/en-us/windows/win32/api/d3d11/ne-d3d11-d3d11_format_support
- ID3D11Device::CheckMultisampleQualityLevels: https://learn.microsoft.com/en-us/windows/win32/api/d3d11/nf-d3d11-id3d11device-checkmultisamplequalitylevels
- Guía oficial WARP: https://learn.microsoft.com/en-us/windows/win32/direct3darticles/directx-warp
- Crear un dispositivo WARP en D3D11: https://learn.microsoft.com/en-us/windows/desktop/direct3d11/overviews-direct3d-11-devices-create-warp
- Referencia de implementación opcional, solo lectura: ANGLE Renderer11: https://chromium.googlesource.com/angle/angle/+/refs/heads/main/src/libANGLE/renderer/d3d/d3d11/Renderer11.cpp

Las referencias documentan las API y el control WARP; no prueban por adelantado la causa del comportamiento observado en Stadium.
