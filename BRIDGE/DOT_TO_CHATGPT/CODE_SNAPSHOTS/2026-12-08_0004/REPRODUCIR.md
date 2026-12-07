# Reproducción local 0004

Requiere Windows/DX11, GTX 1660 Ti para reproducir los recibos de adaptador, Python 3.12 con NumPy/Pillow, Blender 5.1.2 y clang++ del entorno de auditoría. Conservar accesibles los originales verificados y las carpetas 0002/0003; no se incluyen modelos ni archivos binarios. Los scripts escriben en su carpeta contenedora. En este trabajo los artefactos nuevos se trasladaron de TEMP a F:/Stadium03C-0004 cuando C: agotó capacidad. Reservar varios GiB para EXR y dumps locales; no usar la ruta del juego.

1. Reproducir con regression_baseline_0004.py. Verificar los pines, doce vistas y la coordenada 112.
2. Compilar msaa_fixture_0004.cpp en una carpeta aislada con clang++ -O1 -std=c++20, bibliotecas d3d11, d3dcompiler y dxgi. Ejecutar Fixture.exe apuntando a Fixture.bin y guardar stdout en GPU.json. verify_fixture_0004.py verifica cobertura independiente, sample positions reales y reproduce resolve.
3. Ejecutar capture_host_0004.py sin argumentos para compilar; después con 10, 11, 98 individualmente. verify_model_samples_0004.py acepta solo buffers completos y hashes coincidentes.
4. launch_reference_0004.py fixture, luego 10, 11, 98, siempre uno a uno. compare_reference_0004.py DEX regenera comparativas por muestra y resueltas del GPU anterior.
5. Compilar texture_fixture_0004.cpp con d3d11/d3dcompiler, guardar stdout TextureFixture.json; ejecutar verify_texture_0004.py. El perfil experimental del control se declara en experiment_profile_0004.json y no se usa como inferencia automática.
6. Ejecutar sample_frequency_0004.py DEX y compare_reference_0004.py DEX --sample-frequency. Ejecutar capture_draw_ids_0004.py DEX y material_metrics_0004.py DEX.
7. Ejecutar trace_residue_0004.py y trace_center_gpu_0004.py. Compilar/ejecutar depth_tie_fixture_0004.cpp con d3d11/d3dcompiler para controlar empate y orden. El pase focal sí omite draws deliberadamente en las dos ramas individuales; no se usa para la métrica del modelo.
8. Ejecutar test_0004.py y los tests A/B/C de 0002 y test_audit_0003.py. Los JSON del puente contienen métricas, recibos, posiciones, profundidad, IDs y hashes, no buffers de modelos.
