from __future__ import annotations

from datetime import date
from pathlib import Path

import cv2
import numpy as np

from src.types import BoolArray, FloatArray


# Función make_timelapse - Requiere frames (fondo, inundación) por fecha, ruta y fps.
# Operación: genera un vídeo con un frame por fecha.
def make_timelapse(
    frames: dict[date, tuple[FloatArray, BoolArray]],
    out_path: Path,
    fps: int = 2,
) -> Path:
    """Generate a timelapse video with one frame per date (background + flood overlay)."""
    out_path.parent.mkdir(parents=True, exist_ok=True)

    dates = sorted(frames)
    first_bg, _ = frames[dates[0]]
    height, width = first_bg.shape

    fourcc = cv2.VideoWriter_fourcc(*"mp4v")
    writer = cv2.VideoWriter(str(out_path), fourcc, fps, (width, height))

    for d in dates:
        background, flood = frames[d]
        lo, hi = background.min(), background.max()
        norm = ((background - lo) / (hi - lo) * 255).astype(np.uint8)
        frame = cv2.cvtColor(norm, cv2.COLOR_GRAY2BGR)
        frame[flood] = (0, 0, 200)  # píxeles inundados en rojo (BGR)
        writer.write(frame)

    writer.release()
    return out_path
