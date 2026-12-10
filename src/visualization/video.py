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
    out_path.parent.mkdir(parents=True, exist_ok=True)
    primero = next(iter(frames.values()))[0]
    h, w = primero.shape[0] // 2 * 2, primero.shape[1] // 2 * 2
    writer = cv2.VideoWriter(str(out_path), cv2.VideoWriter_fourcc(*"mp4v"), fps, (w, h))
    for fecha in sorted(frames):
        fondo, flood = frames[fecha]
        lo, hi = np.nanpercentile(fondo, [2, 98])
        gris = np.clip((fondo - lo) / (hi - lo) * 255, 0, 255)
        gris = np.nan_to_num(gris).astype(np.uint8)
        img = cv2.cvtColor(gris, cv2.COLOR_GRAY2BGR)
        img[flood] = (0.3 * img[flood] + 0.7 * np.array([0, 0, 255])).astype(np.uint8)
        cv2.putText(img, fecha.isoformat(), (30, 80), cv2.FONT_HERSHEY_SIMPLEX, 2.5, (255, 255, 255), 5)
        writer.write(img[:h, :w])
    writer.release()
    return out_path
