from __future__ import annotations

from datetime import date
from pathlib import Path

from config import BBox


def download_s2(bbox: BBox, fecha_ini: date, fecha_fin: date) -> list[Path]:
    """Download Sentinel-2 bands B03, B08, SCL to data/raw/s2/AAAA-MM-DD.tif."""
    raise NotImplementedError


def download_s1(bbox: BBox, fecha_ini: date, fecha_fin: date) -> list[Path]:
    """Download Sentinel-1 VV band to data/raw/s1/AAAA-MM-DD.tif."""
    raise NotImplementedError
