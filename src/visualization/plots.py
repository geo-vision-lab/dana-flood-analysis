from __future__ import annotations

from pathlib import Path

import pandas as pd

from src.types import BoolArray, FloatArray


# Función plot_flooded_area - Requiere DataFrame de análisis y ruta de salida.
# Operación: gráfica de hectáreas de agua e inundadas por fecha.
def plot_flooded_area(df: pd.DataFrame, out_path: Path) -> Path:
    """Plot flooded area in hectares per date and save the figure to out_path."""
    raise NotImplementedError


# Función plot_flood_map - Requiere fondo, máscara de inundación y ruta de salida.
# Operación: superpone la inundación sobre el fondo y guarda la figura.
def plot_flood_map(background: FloatArray, flood: BoolArray, out_path: Path) -> Path:
    """Overlay flood mask on background image and save the figure to out_path."""
    raise NotImplementedError


# Función plot_benchmark - Requiere tiempos del benchmark y ruta de salida.
# Operación: compara segundos por implementación y tamaño.
def plot_benchmark(times: pd.DataFrame, out_path: Path) -> Path:
    """Plot NDWI benchmark times by implementation and size, save to out_path."""
    raise NotImplementedError
