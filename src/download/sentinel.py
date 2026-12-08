from __future__ import annotations

from datetime import date
from pathlib import Path

from config import BBox


# Función download_s2 - Requiere bbox y rango de fechas.
# Operación: descarga B03, B08, SCL a data/raw/s2/AAAA-MM-DD.tif (un tif, bandas en ese orden).
def download_s2(bbox: BBox, fecha_ini: date, fecha_fin: date) -> list[Path]:
    """Download Sentinel-2 bands B03, B08, SCL to data/raw/s2/AAAA-MM-DD.tif."""
    raise NotImplementedError


# Función download_s1 - Requiere bbox y rango de fechas.
# Operación: descarga VV a data/raw/s1/AAAA-MM-DD.tif.
def download_s1(bbox: BBox, fecha_ini: date, fecha_fin: date) -> list[Path]:
    """Download Sentinel-1 VV band to data/raw/s1/AAAA-MM-DD.tif."""
    raise NotImplementedError
