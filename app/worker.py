import os
import sys
import json
import csv
import time
import socket
from pathlib import Path

import numpy as np
from PIL import Image, ImageFilter


# Directorios del proyecto
BASE_DIR = Path(__file__).resolve().parent.parent

DATA_DIR = Path(os.getenv(
    "DATA_DIR",
    str(BASE_DIR / "datos" / "flowers102" / "jpg")
))

OUTPUT_DIR = Path(os.getenv(
    "OUTPUT_DIR",
    str(BASE_DIR / "datos" / "salida" / "bordes")
))


def distribuir_imagenes(imagenes, indice, total_tareas, estrategia="block"):

    if estrategia == "block":

        cantidad = len(imagenes)
        inicio = indice * cantidad // total_tareas
        fin = (indice + 1) * cantidad // total_tareas

        return imagenes[inicio:fin]

    elif estrategia == "cyclic":

        return imagenes[indice::total_tareas]

    elif estrategia == "lpt":

        tareas = [[] for _ in range(total_tareas)]
        cargas = [0] * total_tareas

        imagenes_ordenadas = sorted(
            imagenes,
            key=lambda imagen: (-imagen.stat().st_size, imagen.name)
        )

        for imagen in imagenes_ordenadas:

            tarea_menor_carga = min(
                range(total_tareas),
                key=lambda i: (cargas[i], i)
            )

            tareas[tarea_menor_carga].append(imagen)
            cargas[tarea_menor_carga] += imagen.stat().st_size

        return sorted(tareas[indice])

    else:
        raise ValueError("Estrategia inválida: utiliza block, cyclic o lpt.")


def detectar_bordes(ruta_imagen, ruta_salida):

    with Image.open(ruta_imagen) as imagen:

        gris = imagen.convert("L")
        suavizada = gris.filter(ImageFilter.GaussianBlur(radius=1))

        matriz = np.asarray(suavizada, dtype=np.float32)

    sobel_x = np.array([
        [-1, 0, 1],
        [-2, 0, 2],
        [-1, 0, 1]
    ], dtype=np.float32)

    sobel_y = np.array([
        [-1, -2, -1],
        [0, 0, 0],
        [1, 2, 1]
    ], dtype=np.float32)

    padded = np.pad(matriz, 1, mode="edge")

    alto, ancho = matriz.shape

    gx = np.zeros((alto, ancho), dtype=np.float32)
    gy = np.zeros((alto, ancho), dtype=np.float32)

    for fila in range(3):
        for columna in range(3):

            region = padded[
                fila:fila + alto,
                columna:columna + ancho
            ]

            gx += sobel_x[fila, columna] * region
            gy += sobel_y[fila, columna] * region

    magnitud = np.sqrt(gx ** 2 + gy ** 2)

    bordes = np.where(
        magnitud > 100, 255, 0
    ).astype(np.uint8)

    resultado = Image.fromarray(bordes)
    resultado.save(ruta_salida)

    pixeles_borde = int(np.count_nonzero(bordes))
    total_pixeles = alto * ancho

    return pixeles_borde, total_pixeles


def ejecutar_worker(indice, total_tareas):

    inicio_total = time.perf_counter()

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    imagenes = sorted(DATA_DIR.glob("*.jpg"))

    limite = int(os.getenv("MAX_IMAGES", "0"))

    if limite > 0:
        imagenes = imagenes[:limite]

    if not imagenes:
        raise FileNotFoundError(
            f"No se encontraron imágenes en: {DATA_DIR}"
        )

    if total_tareas < 1 or indice < 0 or indice >= total_tareas:
        raise ValueError("Índice o número de tareas inválido.")

    estrategia = os.getenv(
        "DISTRIBUTION_STRATEGY",
        "block"
    ).lower()

    asignadas = distribuir_imagenes(
        imagenes,
        indice,
        total_tareas,
        estrategia
    )

    resultados = []

    total_pixeles_borde = 0
    total_pixeles = 0
    errores = 0

    print(f"Estrategia: {estrategia}")
    print(f"Tarea: {indice}")
    print(f"Nodo: {socket.gethostname()}")
    print(f"Imágenes asignadas: {len(asignadas)}")

    for numero, ruta in enumerate(asignadas, start=1):

        inicio_imagen = time.perf_counter()

        nombre_salida = f"borde_{ruta.stem}.png"
        ruta_salida = OUTPUT_DIR / nombre_salida

        try:

            pixeles_borde, cantidad_pixeles = detectar_bordes(
                ruta,
                ruta_salida
            )

            tiempo_ms = (
                time.perf_counter() - inicio_imagen
            ) * 1000

            proporcion = (
                pixeles_borde / cantidad_pixeles
                if cantidad_pixeles > 0 else 0
            )

            total_pixeles_borde += pixeles_borde
            total_pixeles += cantidad_pixeles

            resultados.append({
                "imagen": ruta.name,
                "resultado": nombre_salida,
                "tamano_bytes": ruta.stat().st_size,
                "tiempo_ms": round(tiempo_ms, 3),
                "pixeles_borde": pixeles_borde,
                "proporcion_bordes": round(proporcion, 6),
                "error": ""
            })

        except Exception as error:

            errores += 1

            print(f"Error procesando {ruta.name}: {error}")

            resultados.append({
                "imagen": ruta.name,
                "resultado": "",
                "tamano_bytes": ruta.stat().st_size,
                "tiempo_ms": round(
                    (time.perf_counter() - inicio_imagen) * 1000, 3
                ),
                "pixeles_borde": 0,
                "proporcion_bordes": 0,
                "error": str(error)
            })

        if numero % 100 == 0:

            print(
                f"Tarea {indice}: "
                f"{numero}/{len(asignadas)} procesadas."
            )

    tiempo_total = time.perf_counter() - inicio_total

    # Guardar CSV
    archivo_csv = OUTPUT_DIR / f"part-{indice:04d}.csv"

    campos = [
        "imagen",
        "resultado",
        "tamano_bytes",
        "tiempo_ms",
        "pixeles_borde",
        "proporcion_bordes",
        "error"
    ]

    with open(
        archivo_csv,
        "w",
        newline="",
        encoding="utf-8"
    ) as archivo:

        escritor = csv.DictWriter(
            archivo,
            fieldnames=campos
        )

        escritor.writeheader()
        escritor.writerows(resultados)

    # Guardar JSON
    archivo_json = OUTPUT_DIR / f"part-{indice:04d}.json"

    with open(
        archivo_json,
        "w",
        encoding="utf-8"
    ) as archivo:

        json.dump({
            "indice": indice,
            "total_tareas": total_tareas,
            "estrategia": estrategia,
            "nodo": socket.gethostname(),
            "imagenes_asignadas": len(asignadas),
            "imagenes_procesadas": len(asignadas) - errores,
            "errores": errores,
            "total_pixeles_borde": total_pixeles_borde,
            "total_pixeles": total_pixeles,
            "tiempo_total_segundos": round(tiempo_total, 4)
        }, archivo, indent=4, ensure_ascii=False)

    print(f"Tarea {indice} finalizada.")
    print(f"Procesadas correctamente: {len(asignadas) - errores}")
    print(f"Errores: {errores}")
    print(f"Tiempo total: {tiempo_total:.4f} segundos")
    print(f"CSV: {archivo_csv}")
    print(f"JSON: {archivo_json}")


if __name__ == "__main__":

    if len(sys.argv) >= 3:
        indice = int(sys.argv[1])
        total_tareas = int(sys.argv[2])

    else:
        indice = int(os.getenv("JOB_COMPLETION_INDEX", "0"))
        total_tareas = int(os.getenv("TOTAL_TASKS", "16"))

    ejecutar_worker(indice, total_tareas)