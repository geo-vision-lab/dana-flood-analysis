from __future__ import annotations

from datetime import date
from pathlib import Path

import cv2
import numpy as np
from PIL import Image

from src.types import BoolArray, FloatArray


# Función make_timelapse - Genera un GIF animado con un frame por fecha.
# Usa PIL para evitar dependencias de codecs de OpenCV.
def make_timelapse(
    frames: dict[date, tuple[FloatArray, BoolArray]],
    out_path: Path,
    fps: int = 2,
) -> Path:
    out_path = out_path.with_suffix(".gif")
    out_path.parent.mkdir(parents=True, exist_ok=True)

    primero = next(iter(frames.values()))[0]
    h, w = primero.shape[0] // 2 * 2, primero.shape[1] // 2 * 2

    pil_frames: list[Image.Image] = []
    for fecha in sorted(frames):
        fondo, flood = frames[fecha]
        lo, hi = np.nanpercentile(fondo, [2, 98])
        gris = np.clip((fondo - lo) / (hi - lo) * 255, 0, 255)
        gris = np.nan_to_num(gris).astype(np.uint8)
        img = cv2.cvtColor(gris, cv2.COLOR_GRAY2BGR)
        img[flood] = (0.3 * img[flood] + 0.7 * np.array([0, 0, 255])).astype(np.uint8)
        cv2.putText(img, fecha.isoformat(), (30, 80), cv2.FONT_HERSHEY_SIMPLEX, 2.5, (255, 255, 255), 5)
        img = img[:h, :w]
        # Reducir a la mitad para mantener el GIF en un tamaño razonable
        img_small = cv2.resize(img, (w // 2, h // 2))
        pil_frames.append(Image.fromarray(cv2.cvtColor(img_small, cv2.COLOR_BGR2RGB)))

    if pil_frames:
        pil_frames[0].save(
            out_path,
            save_all=True,
            append_images=pil_frames[1:],
            duration=int(1000 / fps),
            loop=0,
        )

    return out_path
