from __future__ import annotations

from pathlib import Path

import cv2
import numpy as np
import rasterio

from config import SCL_CLOUD_CLASSES
from src.types import BoolArray, FloatArray


# Función load_s2 - Requiere ruta a un tif S2.
# Operación: devuelve {"green", "nir", "clouds"}; clouds = SCL en clases 3, 8, 9, 10.
def load_s2(path: Path) -> dict[str, FloatArray | BoolArray]:
    with rasterio.open(path) as src:
        data = src.read().astype(np.float32)
        enteros = src.dtypes[0].startswith("uint")
    green, nir, scl = data[0], data[1], data[2]
    if enteros:
        green = (green - 1000) / 10000
        nir = (nir - 1000) / 10000
    green = np.clip(green, 0, None)
    nir = np.clip(nir, 0, None)
    clouds = np.isin(scl, list(SCL_CLOUD_CLASSES))
    return {"green": green, "nir": nir, "clouds": clouds}


# Función load_s1 - Requiere ruta a un tif S1.
# Operación: VV a dB (10*log10) + filtro de mediana OpenCV.
def load_s1(path: Path) -> FloatArray:
    with rasterio.open(path) as src:
        vv = src.read(1).astype(np.float32)
    vv = np.where(vv > 0, vv, np.nan)
    db = 10 * np.log10(vv)
    sin_dato = np.isnan(db)
    relleno = np.where(sin_dato, np.nanmedian(db), db).astype(np.float32)
    filtrado = cv2.medianBlur(relleno, 3)
    filtrado[sin_dato] = np.nan
    return filtrado