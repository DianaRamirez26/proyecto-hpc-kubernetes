import csv
import json
import matplotlib.pyplot as plt
from pathlib import Path

Path("resultados").mkdir(exist_ok=True)

t1 = 631.0
t2 = 261.0
p = 2

speedup = t1 / t2
eficiencia = speedup / p * 100
reduccion = (t1 - t2) / t1 * 100
fraccion_amdahl = (1 / speedup - 1 / p) / (1 - 1 / p)

datos = [
    {"paralelismo": 1, "imagenes": 8189, "tiempo_segundos": t1},
    {"paralelismo": 2, "imagenes": 8189, "tiempo_segundos": t2},
]

with open("resultados/escalabilidad.csv", "w", newline="", encoding="utf-8") as f:
    writer = csv.DictWriter(f, fieldnames=datos[0].keys())
    writer.writeheader()
    writer.writerows(datos)

metricas = {
    "imagenes": 8189,
    "tiempo_p1_segundos": t1,
    "tiempo_p2_segundos": t2,
    "speedup": round(speedup, 4),
    "eficiencia_porcentual": round(eficiencia, 2),
    "reduccion_tiempo_porcentual": round(reduccion, 2),
    "fraccion_serial_amdahl_estimada": round(fraccion_amdahl, 4),
    "interpretacion_amdahl": (
        "Estimacion negativa; no es una fraccion serial fisicamente valida. "
        "El resultado superlineal requiere considerar efectos del entorno."
    )
}

with open("resultados/metricas_escalabilidad.json", "w", encoding="utf-8") as f:
    json.dump(metricas, f, indent=4, ensure_ascii=False)

plt.figure(figsize=(8, 5))
plt.bar(["Paralelismo 1", "Paralelismo 2"], [t1, t2])
plt.ylabel("Tiempo (segundos)")
plt.title("Comparación del tiempo de procesamiento")
plt.tight_layout()
plt.savefig("resultados/escalabilidad.png", dpi=150)
plt.close()

print("===== MÉTRICAS DE ESCALABILIDAD =====")
print(f"Speedup: {speedup:.2f}x")
print(f"Eficiencia: {eficiencia:.2f}%")
print(f"Reducción del tiempo: {reduccion:.2f}%")
print(f"Estimación de Amdahl: {fraccion_amdahl:.4f}")
print("\nArchivos generados:")
print("resultados/escalabilidad.csv")
print("resultados/metricas_escalabilidad.json")
print("resultados/escalabilidad.png")
