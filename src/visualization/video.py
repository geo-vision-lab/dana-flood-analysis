from __future__ import annotations

from datetime import date
from pathlib import Path

from src.types import BoolArray, FloatArray


# Función make_timelapse - Requiere frames (fondo, inundación) por fecha, ruta y fps.
# Operación: genera un vídeo con un frame por fecha.
def make_timelapse(
    frames: dict[date, tuple[FloatArray, BoolArray]],
    out_path: Path,
    fps: int = 2,
) -> Path:
    raise NotImplementedError
