from __future__ import annotations

from pathlib import Path

import pandas as pd

from src.types import BoolArray, FloatArray


def plot_flooded_area(df: pd.DataFrame, out_path: Path) -> Path:
    """Plot flooded area in hectares per date and save the figure to out_path."""
    raise NotImplementedError


def plot_flood_map(background: FloatArray, flood: BoolArray, out_path: Path) -> Path:
    """Overlay flood mask on background image and save the figure to out_path."""
    raise NotImplementedError


def plot_benchmark(times: pd.DataFrame, out_path: Path) -> Path:
    """Plot NDWI benchmark times by implementation and size, save to out_path."""
    raise NotImplementedError
