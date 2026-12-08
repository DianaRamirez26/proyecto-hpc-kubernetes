import json
import csv
from pathlib import Path
from statistics import mean

base = Path("resultados/experimentos/completo")
resumen = []

for estrategia in ("block", "lpt"):
    archivos = sorted((base / estrategia).glob("*.json"))
    datos = [json.loads(p.read_text()) for p in archivos]

    if len(datos) != 16:
        raise SystemExit(
            f"ERROR: {estrategia} tiene {len(datos)} JSON; se esperaban 16."
        )

    tiempos = [d["tiempo_total_segundos"] for d in datos]

    fila = {
        "estrategia": estrategia.upper(),
        "tareas": len(datos),
        "imagenes_asignadas": sum(d["imagenes_asignadas"] for d in datos),
        "imagenes_procesadas": sum(d["imagenes_procesadas"] for d in datos),
        "errores": sum(d["errores"] for d in datos),
        "tiempo_suma_tareas": round(sum(tiempos), 4),
        "tiempo_promedio": round(mean(tiempos), 4),
        "tiempo_minimo": round(min(tiempos), 4),
        "tiempo_maximo": round(max(tiempos), 4),
        "desequilibrio": round(max(tiempos) / min(tiempos), 4)
    }

    resumen.append(fila)

    print(f"\n===== {estrategia.upper()} =====")
    for clave, valor in fila.items():
        print(f"{clave}: {valor}")

salida = Path("resultados/comparacion_completa.csv")

with salida.open("w", newline="", encoding="utf-8") as f:
    escritor = csv.DictWriter(f, fieldnames=resumen[0].keys())
    escritor.writeheader()
    escritor.writerows(resumen)

print(f"\nResumen guardado en: {salida}")
