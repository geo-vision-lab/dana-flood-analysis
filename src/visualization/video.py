from __future__ import annotations

from datetime import date
from pathlib import Path

from src.types import BoolArray, FloatArray


def make_timelapse(
    frames: dict[date, tuple[FloatArray, BoolArray]],
    out_path: Path,
    fps: int = 2,
) -> Path:
    """Generate a timelapse video with one frame per date (background + flood overlay)."""
    raise NotImplementedError
