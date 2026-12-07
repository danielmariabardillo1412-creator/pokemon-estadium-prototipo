# Contexto verificado — Stadium 1 HD

**2026-12-07.** Stadium S es el puente, no el código activo del juego. Copia experimental local: `F:/StadionLab/StadiumHD_Renderer_004`, rama `stadium-hd-audit-004`, SHA de referencia `1134f29ed80cef583707f9cbe367f70c0ddc32d5`.

- Última tanda finalizada: **599/677** subgrafos reconocidos en la contabilidad historica (no acredita dibujo por material); **78 pendientes**. De 53 trabajos WorldMix, 43 dieron nuevo recibo, 9 reutilizaron recibo, uno no tuvo encuadre válido. No implica fidelidad visual ni aprobación.
- UV: 110.341 triángulos XYZUV emparejados de forma única en nueve especies. La prueba anterior mezclaba espacios locales y de escena y luego sufría límites de redondeo.
- Los controles de Caterpie y Metapod con Blender/DX11 están recortados; Krabby quedó vacío en su control. El host experimental de encuadre se compiló pero aún no se validó en GPU. La siguiente prueba es repetir la comparativa con encuadre corregido, pose, cámara y perfil equivalentes.
- Koffing, la Ruta B, los originales y el ejecutable principal siguen protegidos. No se ha iniciado otro port.

[Informe técnico inicial](DOT_TO_CHATGPT/REPORTS/2026-12-07_03C_STADIUMLAB.md) · [Manifiesto de fuentes](DOT_TO_CHATGPT/CODE_SNAPSHOTS/2026-12-07_03C/MANIFEST.json) · [Resultados](DOT_TO_CHATGPT/LOGS/2026-12-07_03C/).

[Auditoria 0002: conciliacion y evidencias](DOT_TO_CHATGPT/REPORTS/2026-12-07_0002_A_TRAZABILIDAD.md). WorldMix: 112 enlaces nuevos observados, 35 reutilizados y cuatro pares de Krabby sin captura valida. El host historico no esta identificado por hash en esos recibos.

Auditoría 0002: [salida activa de Blender](DOT_TO_CHATGPT/REPORTS/2026-12-07_0002_B_SALIDA_ACTIVA.md) y [cobertura UV y piloto](DOT_TO_CHATGPT/REPORTS/2026-12-07_0002_CD_UV_Y_PILOTO.md). El transporte UV se comprobó en 10 controles, incluido Krabby.

[Prueba GPU de encuadre](DOT_TO_CHATGPT/REPORTS/2026-12-07_0002_E_GPU.md): Krabby ya no sale vacío, y Caterpie, Metapod y Krabby caben en cuatro vistas. 48 DrawIndexed del candidato trazados; las comparativas Blender/DX11 todavía quedan por debajo de los umbrales de silueta y color. Sin nuevas aprobaciones visuales.
