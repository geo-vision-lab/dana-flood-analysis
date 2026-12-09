from __future__ import annotations

from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from src.types import BoolArray, FloatArray


# Función plot_flooded_area - Requiere DataFrame de análisis y ruta de salida.
# Operación: gráfica de hectáreas de agua e inundadas por fecha.
def plot_flooded_area(df: pd.DataFrame, out_path: Path) -> Path:
    """Plot flooded area in hectares per date and save the figure to out_path."""
    plt.figure()
    for sensor, group in df.groupby("sensor"):
        group = group.sort_values("fecha")
        plt.plot(group["fecha"], group["ha_inundadas"], marker="o", label=sensor)
    plt.title("Evolución de la superficie inundada")
    plt.xlabel("Fecha")
    plt.ylabel("Superficie inundada (ha)")
    plt.legend()
    plt.savefig(out_path)
    plt.close()
    return out_path


# Función plot_flood_map - Requiere fondo, máscara de inundación y ruta de salida.
# Operación: superpone la inundación sobre el fondo y guarda la figura.
def plot_flood_map(background: FloatArray, flood: BoolArray, out_path: Path) -> Path:
    """Overlay flood mask on background image and save the figure to out_path."""
    plt.figure()
    plt.imshow(background, cmap="gray")
    overlay = np.where(flood, 1.0, np.nan)  # NaN = transparente, 1.0 = píxel inundado
    plt.imshow(overlay, cmap="Reds", alpha=0.6)
    plt.title("Mapa de inundación")
    plt.axis("off")
    plt.savefig(out_path, bbox_inches="tight")
    plt.close()
    return out_path


# Función plot_benchmark - Requiere tiempos del benchmark y ruta de salida.
# Operación: compara segundos por implementación y tamaño.
def plot_benchmark(times: pd.DataFrame, out_path: Path) -> Path:
    """Plot NDWI benchmark times by implementation and size, save to out_path."""

    plt.figure() #figura vacia para no acomular todo en una sola linea activa

    for impl,group in times.groupby("impl"):
        plt.plot(group["size"], group["seconds"], label=impl)

    plt.title("NDWI benchmark: tiempo por implementación y tamaño")
    plt.xlabel("Tamaño de imagen (píxeles)")
    plt.ylabel("Tiempo ejecución (segundos)")
    plt.legend()
    plt.savefig(out_path)
    plt.close()
    return out_path

