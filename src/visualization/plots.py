from __future__ import annotations

from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from config import DATE_EVENT
from src.types import BoolArray, FloatArray


# Función plot_flooded_area - Requiere DataFrame de análisis y ruta de salida.
# Operación: gráfica de hectáreas de agua e inundadas por fecha.
def plot_flooded_area(df: pd.DataFrame, out_path: Path) -> Path:
    out_path.parent.mkdir(parents=True, exist_ok=True)
    fig, ax = plt.subplots(figsize=(10, 5))
    for sensor, grupo in df.groupby("sensor"):
        ax.plot(grupo["fecha"], grupo["ha_inundadas"], marker="o", label=sensor)
    ax.axvline(DATE_EVENT, color="red", linestyle="--", label="DANA (29-10)")
    ax.set_xlabel("Fecha")
    ax.set_ylabel("Hectáreas inundadas")
    ax.legend()
    fig.autofmt_xdate(rotation=90)
    fig.tight_layout()
    fig.savefig(out_path, dpi=150, bbox_inches="tight")
    plt.close(fig)
    return out_path


# Función plot_flood_map - Requiere fondo, máscara de inundación y ruta de salida.
# Operación: superpone la inundación sobre el fondo y guarda la figura.
def plot_flood_map(background: FloatArray, flood: BoolArray, out_path: Path) -> Path:
    out_path.parent.mkdir(parents=True, exist_ok=True)
    fig, ax = plt.subplots(figsize=(10, 10))
    lo, hi = np.nanpercentile(background, [2, 98])
    ax.imshow(background, cmap="gray", vmin=lo, vmax=hi)
    ax.imshow(np.ma.masked_where(~flood, flood), cmap="autumn", alpha=0.7)
    ax.set_axis_off()
    fig.savefig(out_path, dpi=150, bbox_inches="tight")
    plt.close(fig)
    return out_path


# Función plot_ndwi_map - Requiere array NDWI y ruta de salida.
# Operación: colormap RdYlBu (azul=agua, rojo=tierra) con rango fijo [-0.5, 0.5].
def plot_ndwi_map(ndwi: FloatArray, out_path: Path) -> Path:
    out_path.parent.mkdir(parents=True, exist_ok=True)
    fig, ax = plt.subplots(figsize=(10, 10))
    ax.imshow(ndwi, cmap="RdYlBu", vmin=-0.5, vmax=0.5)
    ax.set_axis_off()
    fig.savefig(out_path, dpi=150, bbox_inches="tight")
    plt.close(fig)
    return out_path


# Función plot_benchmark - Requiere tiempos del benchmark y ruta de salida.
# Operación: compara segundos por implementación y tamaño.
def plot_benchmark(times: pd.DataFrame, out_path: Path) -> Path:
    out_path.parent.mkdir(parents=True, exist_ok=True)
    fig, ax = plt.subplots(figsize=(8, 5))
    for impl, grupo in times.groupby("impl"):
        grupo = grupo.sort_values("size")
        ax.plot(grupo["size"], grupo["seconds"], marker="o", label=impl)
    ax.set_xscale("log")
    ax.set_yscale("log")
    ax.set_xlabel("Tamaño de imagen (píxeles por lado)")
    ax.set_ylabel("Segundos")
    ax.legend()
    fig.savefig(out_path, dpi=150, bbox_inches="tight")
    plt.close(fig)
    return out_path