import json
from pathlib import Path
C=Path(__file__).parent
read=lambda p:json.loads(p.read_bytes())
def rows(k):
 p=C/f"{k}-Results.json"
 return read(p) if p.exists() else [read(x) for x in C.glob(f"{k}-*/Result.json") if not x.parent.name.endswith("-Direct")]
a,b=rows("010"),rows("011")
f=read(C/"FixtureResults.json")
fcount=sum(4*len(p["series"]) for e in f for p in e["rows"])
assert all(all(p["matches_known"].values()) and p["resolve"]==p["expected_lut"] for e in f for p in e["rows"])
pass_status=len(a)==90 and len(b)==18 and all(all(x["matches_historical"].values()) for x in a+b)
p=next(x for x in a if x["mode"]=="E" and x["config"]=="keep:98,111,112")
s=f"""# 0005D Adendas 03/04: lectura MSAA y diagnóstico de texturas

**{'PASS acotado del lector' if pass_status else 'PARTIAL'}**. La causa de la diferencia de textura sigue abierta. No se aprobó ningún modelo ni se modificaron producción, originales, materiales o geometría. No se repitieron campañas previas ni se buscaron conjuntos adicionales.

## Banco y órdenes

Se verificó el host histórico SHA-256 {p['pins']['host']} y su fuente {p['pins']['host_source']}. Host experimental {p['pins']['new_host']}. El host histórico resolvía a un destino distinto de 1× y capturaba ese destino con staging/Map antes de copiar los recursos MSAA y leer por índice. El comentario que decía pre-resolve no reflejaba esa secuencia. No hay un draw ni clear adicional entre el cierre de escena y las lecturas. El host experimental deja fijos los shaders de color, los recursos, la cámara y la DLL por especie, con estado y hashes en los recibos.

Recursos 900×650, 4× calidad 0: color UNORM8 formato 28, Bind=32; depth formato 19 typeless, DSV formato 20, Bind=64. Clones MSAA Bind=8. El destino resolve formato 28 tiene una muestra. El lector histórico usa CS/structured con cuatro índices; el independiente compila un CS por índice fijo y escribe floats de Load en un búfer raw, con conversión a bytes en CPU. Depth usa SRV R32_FLOAT_X8X24_TYPELESS. Los recibos conservan RGBA, D32, offsets, y alfa como indicador de cobertura; no se confunde alfa con la máscara del rasterizador. HRESULT se conserva para las operaciones que lo devuelven.

- A: copia 4× y lectura antes de resolver. B: resolve a destino 1×, luego copia y lectura.
- C: ruta histórica resolve/capture/copia/lectura. D: comparar copias antes y después; acceso directo solo si las flags lo permiten.
- E: segunda lectura, índice fijo antes de resolve. F: resolve separado comparado con LUT 0004 por ejecución.
- S: un mismo render secuencial con ambos lectores antes de resolve, después de resolve y después de capture.

**Prueba sintética:** {len(f)} ejecuciones, {fcount} tuplas de muestra conocidas verificadas. Colores y profundidades diferentes por índice, coberturas parciales de tres triángulos, oclusión, hueco, empate y orden invertido; control de draws separados. Ningún cambio al resolver o capturar. La prueba diferencia las cuatro muestras y no reproduce el promedio replicado. No demuestra qué ocurre en un shader de color diferente.

## Escenas focales
"""
for k, rs in (("010",a),("011",b)):
 s+=f"\n**{k}: {len(rs)} ejecuciones nuevas.** "
 if not rs:s+="Pendiente.\n";continue
 for m in "ABCDES":
  xs=[q for q in rs if q["mode"]==m]
  if xs:s+=f"{m}={len(xs)} ({sum(all(q['matches_historical'].values()) for q in xs)} coinciden con histórico). "
 s+="\n"
 for r in rs:
  if r["mode"]!="E" or r["rep"]!=0:continue
  t=r["series"]["independent"]
  s+=f"- {r['config']}: "+", ".join(f"{z['rgba']} / D32 {z['depth']}" for z in t["samples"])+f"; resolve {r['rgba_resolve']}.\n"
s+="""
En Caterpie, el RGB repetido del conjunto de auditoría ya existe delante del resolve/capture. Esto no implica que Full tenga cuatro colores iguales: su lectura reproduce la mezcla histórica y la muestra focal mantiene la discrepancia. El primer punto observable en la ruta histórica es la lectura del clon copiado antes de resolver. La igualdad del resolve no fue el criterio de integridad; se compararon RGBA y D32 por índice. Los recursos originales carecen de Bind SRV; sin el control adicional no se excluye por separado la copia del MSAA.
"""
for name in ("Direct-Results","OM-Results","OM-Results-Full","FixtureUV-Results"):
 e=C/(name+".json")
 if not e.exists():continue
 rows0=read(e)
 if name=="Direct-Results":
  same=sum(all(x["matches_historical"].values()) for x in rows0)
  s+=f"\n**Discriminador de recurso MSAA:** control separado con Bind SHADER_RESOURCE en color y profundidad, {len(rows0)} ejecuciones, {same} coinciden con el histórico. El método directo sin copia y ambas copias (antes y después del resolve) coinciden entre sí con esa configuración.\n"
  for v in rows0:
   if v["rep"]!=0:continue
   ss=v["series"]["direct"]["samples"]
   s+=f"- {v['config']}: colores {[x['rgba'] for x in ss]}, D32 {[x['depth'] for x in ss]}, resolve {v['rgba_resolve']}; resolve histórico {v['historical_resolve']}.\n"
  s+="La lectura de la reconstrucción y el resolve del conjunto son compatibles aun cuando sus valores por índice difieren. En Full cambia incluso el resolve real: no es únicamente un error al extraer cuatro índices. Los flags son una diferencia observable del banco, no una atribución a un driver.\n"
 elif name.startswith("OM"):
  s+=f"\n{name}: {len(rows0)} ejecuciones; PS a la creación SHA {rows0[0]['shader_runtime_sha256']}. Resultados de aislamiento por muestra: "+str([(x["q"],x["retained_equal"],x["mask_held"]) for x in rows0 if x["rep"]==0 and x["q"]!="all"])+".\n"
 else:s+=f"\nPrueba independiente de interpolación por muestra con textura procedural: {len(rows0)} ejecuciones; ver tuplas conocidas y resultados en el JSON.\n"
for dex in ("010","011"):
 a4=C/f"Flags-{dex}-Results.json"
 if not a4.exists():continue
 flagrows=read(a4)
 s+=f"\n**Flags separados {dex}:** {len(flagrows)} casos, con lectura del clon ANTES de todo resolve y sin un Load directo previo.\n"
 for v in flagrows:
  if v["rep"]!=0:continue
  info=next(iter(v["series"].values()))
  zz=info["samples"]
  s+=f"- {v['flag_variant']} / {v['mode']} / {v['config']}: {[x['rgba'] for x in zz]}; resolve {v['rgba_resolve']}; coincide con histórico: {all(v['matches_historical'].values())}.\n"
if (C/"Flags-010-Results.json").exists():
 r=read(C/"Flags-010-Results.json")
 changes={v:all(not m["matches_historical"]["pre"] for m in r if m["flag_variant"]==v) for v in ("Color","Depth","Direct")}
 unchanged_depth=all(m["matches_historical"]["pre"] for m in r if m["flag_variant"]=="Depth")
 if changes["Color"] and unchanged_depth and changes["Direct"]:
  s+="\n**Factor aislado:** añadir D3D11_BIND_SHADER_RESOURCE al color MSAA, por sí solo, reproduce el cambio; añadirlo únicamente a profundidad no. El lector empieza por clonar y cargar, sin leer directamente antes, y el resolve independiente de Full cambia igual. La divergencia está en la ruta ligada al recurso color del render, antes de Resolve/Capture explícitos. No se ha certificado el mecanismo interno de hardware/driver ni se propone cambiar el renderer de producción.\n"
s+="""

## Vuelta a las texturas: un rayo, no un promedio
Se utilizaron las posiciones físicas medidas, la misma referencia de cámara y los .blend originales abiertos sin guardarlos. Se cotejaron las tres esquinas y las UV de cada cara con el GLB, sin usar el color como criterio de correspondencia.
"""
for k,r in read(C/"Source-Taps.json").items():
 m=r["match"]
 t=m["corner_matches"][0]
 c=r["texture_only_blender_ray"]["interpolate_before_decode"]
 s+=f"- {k}: cara Blender {m['scene_face']} → triángulo GLB {t['triangle']}, {m['material']}; delta UV absoluto frente a proyección GLB {r['uv_abs_diff']}. El atlas fijado, evaluado con los cuatro texeles y pesos publicados, da {c}. Es valor de textura predicho, no salida certificada del PS vivo.\n"
for k,xyz in (("010",[79,113,59]),("011",[122,150,65])):
 e=C/f"Flags-{k}-Results.json"
 if not e.exists():continue
 hit=next(v for v in read(e) if v["config"]=="original" and v["mode"]=="A" and v["flag_variant"]=="Color" and v["rep"]==0)
 sid=3 if k=="010" else 2
 old=hit["historical"][sid]["rgba"][:3];now=hit["series"]["pre"]["samples"][sid]["rgba"][:3]
 diff=lambda a,b:max(abs(x-y) for x,y in zip(a,b))
 s+=f"\n- {k}, Full, solo flag de color: RGB histórico {old}, experimental {now}, referencia puntual {xyz}. Diferencia máxima por canal {diff(old,xyz)}/255 → {diff(now,xyz)}/255. Resultado focal, no validación de la vista.\n"
s+="""
El diagnóstico anterior con otro shader mostró otras UV e IDs, pero no preservó el color del control; no se usa su ID para sustituir al fragmento real. Los atlas focales declaran un mip; en las sondas disponibles el LOD efectivo fue 0. No hay prueba para cambiar filtro, UV o color. La geometría y las UV originales cuadran en las caras focales.
Siguiente paso: fijar el formato y flags comprobados en una copia del banco, repetir solo las vistas/materiales afectados y contrastar Blender sin promediar coberturas. Validar por vista y comprobar regresiones antes de proponer nada para producción. Si quedan discrepancias, trazar identidad, UV, SRV, texel y salida del mismo fragmento solo con un pase neutro. No reautoriza minimización ni cambios en producción.

## Reproducción
Cotejar pines históricos mediante build_a04.py. Ejecutar build_fixture04.py y run_fixture04.py; después run_a04.py 10 y run_a04.py 11 sin otra GPU en paralelo ni saltarse las guardias. Controles separados: build_direct04.py / run_direct04.py y build_om04.py / run_om04.py. Rayos Blender: run_blender04.py, match_source04.py, sample_source04.py y texture_witness04.py. El paquete no redistribuye los activos ni binarios requeridos localmente. El verificador público coteja cada archivo del manifiesto y valida las tuplas y la matriz declarada.
"""
(C/"INFORME.md").write_text(s,encoding="utf-8")
print("PASS lector" if pass_status else "PARTIAL",len(a),len(b),fcount)
