import csv
import matplotlib.pyplot as plt
from pathlib import Path

archivo = Path("resultados/comparacion_completa.csv")

with archivo.open(encoding="utf-8") as f:
    datos = list(csv.DictReader(f))

estrategias = [d["estrategia"] for d in datos]

# Gráfica 1: duración real de los Jobs
tiempos_job = [491, 511]

plt.figure(figsize=(8, 5))
plt.bar(estrategias, tiempos_job)
plt.title("Duración de los Jobs: BLOCK vs LPT")
plt.ylabel("Tiempo (segundos)")
plt.xlabel("Estrategia")
plt.tight_layout()
plt.savefig("resultados/tiempo_jobs_completo.png", dpi=150)
plt.close()

# Gráfica 2: desequilibrio de carga
desequilibrio = [float(d["desequilibrio"]) for d in datos]

plt.figure(figsize=(8, 5))
plt.bar(estrategias, desequilibrio)
plt.title("Comparación del desequilibrio de carga")
plt.ylabel("Relación máximo / mínimo")
plt.xlabel("Estrategia")
plt.tight_layout()
plt.savefig("resultados/desequilibrio_completo.png", dpi=150)
plt.close()

print("Gráficas generadas correctamente.")
