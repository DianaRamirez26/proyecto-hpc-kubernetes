import csv
import matplotlib.pyplot as plt

# Leer los resultados
estrategias = []
tiempos = []

with open("resultados/tiempos.csv", newline="", encoding="utf-8") as archivo:
    lector = csv.DictReader(archivo)

    for fila in lector:
        estrategias.append(fila["estrategia"].upper())
        tiempos.append(int(fila["tiempo_segundos"]))

# Crear gráfica
plt.figure(figsize=(8, 5))
barras = plt.bar(estrategias, tiempos)

plt.title("Comparación de estrategias de distribución")
plt.xlabel("Estrategia")
plt.ylabel("Tiempo de ejecución (segundos)")
plt.grid(axis="y", linestyle="--", alpha=0.5)

# Mostrar los tiempos sobre las barras
for barra, tiempo in zip(barras, tiempos):
    plt.text(
        barra.get_x() + barra.get_width() / 2,
        barra.get_height(),
        f"{tiempo} s",
        ha="center",
        va="bottom"
    )

plt.tight_layout()
plt.savefig("resultados/comparacion_estrategias.png", dpi=150)
plt.show()