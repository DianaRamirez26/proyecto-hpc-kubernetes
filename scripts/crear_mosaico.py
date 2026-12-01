from PIL import Image, ImageDraw
from pathlib import Path
import math

carpeta = Path("datos/salida/completo-lpt")
archivos = sorted(carpeta.glob("*.png"))[:16]

if not archivos:
    raise SystemExit("No se encontraron imágenes PNG.")

ancho, alto = 220, 180
columnas = 4
filas = math.ceil(len(archivos) / columnas)

mosaico = Image.new(
    "RGB",
    (columnas * ancho, filas * alto),
    "white"
)

dibujo = ImageDraw.Draw(mosaico)

for i, archivo in enumerate(archivos):
    imagen = Image.open(archivo).convert("RGB")
    imagen.thumbnail((ancho - 10, alto - 35))

    x = (i % columnas) * ancho
    y = (i // columnas) * alto

    mosaico.paste(imagen, (x + 5, y + 5))
    dibujo.text(
        (x + 5, y + alto - 25),
        archivo.name[:28],
        fill="black"
    )

salida = Path("resultados/mosaico_bordes.png")
mosaico.save(salida)

print(f"Mosaico generado: {salida}")
print(f"Imágenes incluidas: {len(archivos)}")
