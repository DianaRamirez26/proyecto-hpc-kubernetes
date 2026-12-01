import csv
import json
from pathlib import Path
import matplotlib.pyplot as plt
from PIL import Image, ImageDraw
import math

estrategias = {
    "Block": {
        "carpeta": "completo-block",
        "tiempo": 259
    },
    "Cyclic": {
        "carpeta": "completo-cyclic",
        "tiempo": 254
    },
    "LPT": {
        "carpeta": "completo-lpt",
        "tiempo": 261
    }
}

resultados = Path("resultados")
resultados.mkdir(exist_ok=True)

resumen = []
tareas_por_estrategia = {}

# Recopilar datos de las tres estrategias
for nombre, config in estrategias.items():
    carpeta = Path("datos/salida") / config["carpeta"]
    archivos_json = sorted(carpeta.glob("part-*.json"))
    archivos_csv = sorted(carpeta.glob("part-*.csv"))
    imagenes = list(carpeta.glob("*.png"))

    tareas = []
    for archivo in archivos_json:
        with archivo.open(encoding="utf-8") as f:
            tareas.append(json.load(f))

    tiempos = [float(t["tiempo_total_segundos"]) for t in tareas]
    promedio = sum(tiempos) / len(tiempos)
    maximo = max(tiempos)
    minimo = min(tiempos)

    total_imagenes = sum(int(t["imagenes_procesadas"]) for t in tareas)
    errores = sum(int(t.get("errores", 0)) for t in tareas)

    resumen.append({
        "estrategia": nombre,
        "tiempo_job_segundos": config["tiempo"],
        "tareas": len(tareas),
        "imagenes": total_imagenes,
        "errores": errores,
        "tiempo_promedio_tarea": round(promedio, 4),
        "tiempo_maximo_tarea": round(maximo, 4),
        "tiempo_minimo_tarea": round(minimo, 4),
        "desequilibrio_maximo_promedio": round(maximo / promedio, 4),
        "archivos_csv": len(archivos_csv),
        "archivos_json": len(archivos_json),
        "imagenes_png": len(imagenes)
    })

    tareas_por_estrategia[nombre] = sorted(
        tareas, key=lambda t: int(t["indice"])
    )

# Guardar CSV comparativo
with open(resultados / "comparacion_completa.csv",
          "w", newline="", encoding="utf-8") as f:
    writer = csv.DictWriter(f, fieldnames=resumen[0].keys())
    writer.writeheader()
    writer.writerows(resumen)

# Guardar JSON comparativo
with open(resultados / "comparacion_completa.json",
          "w", encoding="utf-8") as f:
    json.dump(resumen, f, indent=4, ensure_ascii=False)

# Gráfica de tiempo total
plt.figure(figsize=(8, 5))
nombres = [r["estrategia"] for r in resumen]
tiempos_job = [r["tiempo_job_segundos"] for r in resumen]
plt.bar(nombres, tiempos_job)
plt.ylabel("Tiempo (segundos)")
plt.title("Comparación de estrategias: 8,189 imágenes")
plt.tight_layout()
plt.savefig(resultados / "comparacion_tiempos_completa.png", dpi=150)
plt.close()

# Gráfica de desequilibrio de carga
plt.figure(figsize=(8, 5))
desequilibrios = [r["desequilibrio_maximo_promedio"] for r in resumen]
plt.bar(nombres, desequilibrios)
plt.axhline(1, linestyle="--", label="Balance ideal")
plt.ylabel("Tiempo máximo / tiempo promedio")
plt.title("Desequilibrio de carga por estrategia")
plt.legend()
plt.tight_layout()
plt.savefig(resultados / "comparacion_balance_carga.png", dpi=150)
plt.close()

# Gráfica de tiempos individuales de las 16 tareas
plt.figure(figsize=(11, 5))
for nombre, tareas in tareas_por_estrategia.items():
    indices = [int(t["indice"]) for t in tareas]
    tiempos = [float(t["tiempo_total_segundos"]) for t in tareas]
    plt.plot(indices, tiempos, marker="o", label=nombre)

plt.xlabel("Índice de tarea")
plt.ylabel("Tiempo (segundos)")
plt.title("Tiempos individuales por tarea")
plt.xticks(range(16))
plt.legend()
plt.tight_layout()
plt.savefig(resultados / "tiempos_tareas_tres_estrategias.png", dpi=150)
plt.close()

# Mosaico: las mismas imágenes procesadas por las tres estrategias
carpetas = {
    nombre: Path("datos/salida") / config["carpeta"]
    for nombre, config in estrategias.items()
}

archivos_por_estrategia = {
    nombre: {p.name: p for p in carpeta.glob("*.png")}
    for nombre, carpeta in carpetas.items()
}

comunes = set.intersection(
    *(set(diccionario) for diccionario in archivos_por_estrategia.values())
)

muestras = sorted(comunes)[:8]

if not muestras:
    # Alternativa si los nombres no coinciden entre carpetas
    muestras = []
    for nombre in estrategias:
        muestras.append(sorted(archivos_por_estrategia[nombre])[:8])

ancho, alto = 190, 165
columnas = 8
filas = 3

mosaico = Image.new(
    "RGB",
    (columnas * ancho, filas * alto),
    "white"
)
dibujo = ImageDraw.Draw(mosaico)

for fila, nombre in enumerate(estrategias):
    dibujo.text((5, fila * alto + 3), nombre, fill="black")

    lista = muestras if comunes else muestras[fila]

    for columna, nombre_archivo in enumerate(lista):
        if nombre_archivo not in archivos_por_estrategia[nombre]:
            continue

        ruta = archivos_por_estrategia[nombre][nombre_archivo]
        imagen = Image.open(ruta).convert("RGB")
        imagen.thumbnail((ancho - 10, alto - 35))

        x = columna * ancho
        y = fila * alto

        mosaico.paste(imagen, (x + 5, y + 22))
        dibujo.text(
            (x + 5, y + alto - 12),
            nombre_archivo[:24],
            fill="black"
        )

mosaico.save(resultados / "mosaico_tres_estrategias.png")

print("\n===== COMPARACIÓN COMPLETA =====")
for r in resumen:
    print(
        f"{r['estrategia']}: {r['tiempo_job_segundos']} s | "
        f"{r['imagenes']} imágenes | "
        f"{r['errores']} errores | "
        f"desequilibrio {r['desequilibrio_maximo_promedio']}"
    )

print("\nArchivos generados en resultados/:")
print("- comparacion_completa.csv")
print("- comparacion_completa.json")
print("- comparacion_tiempos_completa.png")
print("- comparacion_balance_carga.png")
print("- tiempos_tareas_tres_estrategias.png")
print("- mosaico_tres_estrategias.png")
