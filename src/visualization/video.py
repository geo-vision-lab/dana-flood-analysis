from __future__ import annotations

import subprocess
import tempfile
from datetime import date
from pathlib import Path

import cv2
import numpy as np

from src.types import BoolArray, FloatArray


# Función make_timelapse - Requiere frames (fondo, inundación) por fecha, ruta y fps.
# Operación: guarda cada frame como PNG temporal y llama a ffmpeg para combinarlos en MP4.
def make_timelapse(
    frames: dict[date, tuple[FloatArray, BoolArray]],
    out_path: Path,
    fps: int = 2,
) -> Path:
    out_path.parent.mkdir(parents=True, exist_ok=True)
    primero = next(iter(frames.values()))[0]
    h, w = primero.shape[0] // 2 * 2, primero.shape[1] // 2 * 2

    with tempfile.TemporaryDirectory() as tmp:
        tmp_path = Path(tmp)
        for i, fecha in enumerate(sorted(frames)):
            fondo, flood = frames[fecha]
            lo, hi = np.nanpercentile(fondo, [2, 98])
            gris = np.clip((fondo - lo) / (hi - lo) * 255, 0, 255)
            gris = np.nan_to_num(gris).astype(np.uint8)
            img = cv2.cvtColor(gris, cv2.COLOR_GRAY2BGR)
            img[flood] = (0.3 * img[flood] + 0.7 * np.array([0, 0, 255])).astype(np.uint8)
            cv2.putText(img, fecha.isoformat(), (30, 80), cv2.FONT_HERSHEY_SIMPLEX, 2.5, (255, 255, 255), 5)
            cv2.imwrite(str(tmp_path / f"{i:04d}.png"), img[:h, :w])

        result = subprocess.run(
            [
                "ffmpeg", "-y",
                "-framerate", str(fps),
                "-i", str(tmp_path / "%04d.png"),
                "-c:v", "libx264", "-pix_fmt", "yuv420p",
                str(out_path),
            ],
            capture_output=True,
        )
        if result.returncode != 0:
            print(f"[timelapse] ffmpeg error: {result.stderr.decode()[:300]}")
            print("[timelapse] Instala ffmpeg con: sudo apt-get install -y ffmpeg")

    return out_path
