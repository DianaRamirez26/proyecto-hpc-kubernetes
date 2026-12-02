# Proyecto HPC: Detección de bordes por lotes con Kubernetes

## Descripción

Este proyecto implementa un sistema de procesamiento distribuido de imágenes utilizando Python y Kubernetes. Su objetivo es detectar los bordes de imágenes del conjunto de datos Oxford 102 Flowers y comparar diferentes estrategias de distribución de tareas.

Se utiliza un Job indexado de Kubernetes para dividir el procesamiento en 16 tareas, permitiendo ejecutar varias de ellas en paralelo.

## Tecnologías utilizadas

- Python 3.11
- Kubernetes
- Kind
- Docker
- NumPy
- Pillow
- Matplotlib
- CSV y JSON

## Conjunto de datos

Se utilizó Oxford 102 Flowers, compuesto por 8,189 imágenes de flores.

Los datos originales no se incluyen en este repositorio debido a su tamaño.

## Procesamiento de imágenes

Cada imagen pasa por las siguientes etapas:

1. Conversión a escala de grises.
2. Aplicación de un filtro Gaussiano para reducir el ruido.
3. Detección de bordes mediante el operador Sobel.
4. Aplicación de un umbral para identificar los bordes.
5. Guardado de la imagen procesada.

## Estrategias de distribución

Se implementaron tres estrategias para distribuir las imágenes entre las tareas:

- **Block:** distribuye las imágenes en bloques consecutivos.
- **Cyclic:** reparte las imágenes de manera alternada.
- **LPT (Longest Processing Time):** prioriza las imágenes de mayor tamaño para intentar equilibrar la carga de trabajo.

## Infraestructura

Se creó un clúster de Kubernetes con Kind, compuesto por:

- 1 nodo de control (control-plane).
- 3 nodos trabajadores (workers).

Se utilizó un Job indexado con 16 tareas y un paralelismo de 2.

## Resultados

Las tres estrategias procesaron las 8,189 imágenes sin errores.

| Estrategia | Tiempo observado |
|---|---:|
| Block | 259 segundos |
| Cyclic | 254 segundos |
| LPT | 261 segundos |

En esta ejecución, Cyclic obtuvo el menor tiempo total, mientras que LPT presentó el mejor equilibrio en los tiempos de procesamiento de las tareas.

### Prueba de escalabilidad

También se evaluó la estrategia LPT con diferentes niveles de paralelismo:

| Paralelismo | Tiempo |
|---|---:|
| 1 | 631 segundos |
| 2 | 261 segundos |

Se observó una reducción del tiempo de ejecución al utilizar dos tareas en paralelo.

Los tiempos corresponden a las ejecuciones realizadas durante el experimento.

## Estructura del proyecto

```text
proyecto_hpc/
├── app/
│   ├── Dockerfile
│   ├── worker.py
│   └── merge.py
├── k8s/
├── scripts/
├── resultados/
├── datos/
└── README.md
```

## Resultados visuales

En la carpeta `resultados/` se encuentran los archivos CSV y JSON generados durante los experimentos, así como las gráficas comparativas y el mosaico de imágenes procesadas.

## Conclusión

Se logró implementar un sistema de procesamiento distribuido de imágenes utilizando Kubernetes. Las 16 tareas finalizaron correctamente y se procesaron 8,189 imágenes sin errores. Además, se compararon tres estrategias de distribución y se evaluó el comportamiento del sistema al modificar el paralelismo.

Este proyecto permitió aplicar conceptos de computación de alto rendimiento, procesamiento de imágenes, contenedores y orquestación de tareas.
