import json
from pathlib import Path
import matplotlib.pyplot as plt

with open("resultados/resumen_general.json", encoding="utf-8") as f:
    data = json.load(f)

tasks = data["tiempos_por_tarea"]
indices = [t["indice"] for t in tasks]
tiempos = [t["tiempo_segundos"] for t in tasks]
imagenes = [t["imagenes"] for t in tasks]
promedio = data["tiempo_promedio_tarea_segundos"]

Path("resultados").mkdir(exist_ok=True)

# Gráfica de tiempos
plt.figure(figsize=(10, 5))
plt.bar(indices, tiempos)
plt.axhline(promedio, linestyle="--", label=f"Promedio: {promedio:.2f} s")
plt.xlabel("Índice de tarea")
plt.ylabel("Tiempo (segundos)")
plt.title("Tiempo de procesamiento por tarea - Estrategia LPT")
plt.xticks(indices)
plt.legend()
plt.tight_layout()
plt.savefig("resultados/tiempos_por_tarea.png", dpi=150)
plt.close()

# Gráfica de imágenes asignadas
plt.figure(figsize=(10, 5))
plt.bar(indices, imagenes)
plt.xlabel("Índice de tarea")
plt.ylabel("Cantidad de imágenes")
plt.title("Distribución de imágenes por tarea - Estrategia LPT")
plt.xticks(indices)
plt.tight_layout()
plt.savefig("resultados/distribucion_imagenes.png", dpi=150)
plt.close()

print("Gráficas generadas correctamente:")
print("resultados/tiempos_por_tarea.png")
print("resultados/distribucion_imagenes.png")
