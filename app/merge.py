import csv
import json
import statistics
from pathlib import Path

OUTPUT_DIR = Path("datos/salida/completo-lpt")
RESULTS_DIR = Path("resultados")
RESULTS_DIR.mkdir(exist_ok=True)

# Unir todos los CSV
csv_files = sorted(OUTPUT_DIR.glob("part-*.csv"))
rows = []

for file in csv_files:
    with file.open("r", newline="", encoding="utf-8") as f:
        rows.extend(csv.DictReader(f))

if not rows:
    raise SystemExit("ERROR: No se encontraron registros CSV.")

fields = list(dict.fromkeys(
    key for row in rows for key in row.keys()
))

csv_output = RESULTS_DIR / "resultados_completos.csv"
with csv_output.open("w", newline="", encoding="utf-8") as f:
    writer = csv.DictWriter(f, fieldnames=fields)
    writer.writeheader()
    writer.writerows(rows)

# Leer los JSON de cada tarea
tasks = []
for file in sorted(OUTPUT_DIR.glob("part-*.json")):
    with file.open(encoding="utf-8") as f:
        tasks.append(json.load(f))

times = [float(t.get("tiempo_total_segundos", 0)) for t in tasks]
times_valid = [t for t in times if t > 0]

total_images = sum(int(t.get("imagenes_procesadas", 0)) for t in tasks)
total_errors = sum(int(t.get("errores", 0)) for t in tasks)
total_edges = sum(int(t.get("total_pixeles_borde", 0)) for t in tasks)
total_pixels = sum(int(t.get("total_pixeles", 0)) for t in tasks)

mean_time = statistics.mean(times_valid) if times_valid else 0
max_time = max(times_valid) if times_valid else 0
min_time = min(times_valid) if times_valid else 0

summary = {
    "estrategia": "lpt",
    "modo": "Indexed Job",
    "total_tareas": len(tasks),
    "total_imagenes_procesadas": total_images,
    "total_registros_csv": len(rows),
    "total_errores": total_errors,
    "tiempo_promedio_tarea_segundos": round(mean_time, 4),
    "tiempo_maximo_tarea_segundos": round(max_time, 4),
    "tiempo_minimo_tarea_segundos": round(min_time, 4),
    "desequilibrio_maximo_sobre_promedio": round(max_time / mean_time, 4) if mean_time else None,
    "desviacion_maxima_porcentual": round((max_time - mean_time) / mean_time * 100, 2) if mean_time else None,
    "total_pixeles_borde": total_edges,
    "total_pixeles": total_pixels,
    "proporcion_global_bordes": round(total_edges / total_pixels, 6) if total_pixels else None,
    "tiempos_por_tarea": [
        {
            "indice": t.get("indice"),
            "nodo": t.get("nodo"),
            "imagenes": t.get("imagenes_procesadas"),
            "tiempo_segundos": t.get("tiempo_total_segundos"),
            "errores": t.get("errores")
        }
        for t in tasks
    ]
}

json_output = RESULTS_DIR / "resumen_general.json"
with json_output.open("w", encoding="utf-8") as f:
    json.dump(summary, f, indent=4, ensure_ascii=False)

print("===== CONSOLIDACIÓN COMPLETADA =====")
print(f"Archivos CSV unidos: {len(csv_files)}")
print(f"Archivos JSON leídos: {len(tasks)}")
print(f"Imágenes procesadas: {total_images}")
print(f"Registros consolidados: {len(rows)}")
print(f"Errores: {total_errors}")
print(f"Tiempo promedio por tarea: {mean_time:.2f} segundos")
print(f"Tiempo máximo por tarea: {max_time:.2f} segundos")
print(f"Tiempo mínimo por tarea: {min_time:.2f} segundos")
print(f"Desequilibrio máximo/promedio: {summary['desequilibrio_maximo_sobre_promedio']}")
print(f"CSV generado: {csv_output}")
print(f"Resumen generado: {json_output}")
