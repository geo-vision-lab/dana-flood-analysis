from __future__ import annotations
from config import SCL_CLOUD_CLASSES
import rasterio
from pathlib import Path
import numpy as np
from src.types import BoolArray, FloatArray
import cv2

# Banda 0 → verde (B03) | Banda 1 → infrarrojo cercano (B08) | Banda 2 → SCL (clasificación por píxel)


# Función load_s2 - Requiere ruta a un tif S2.
# Operación: devuelve {"green", "nir", "clouds"}; clouds = SCL en clases 3, 8, 9, 10.
def load_s2(path: Path) -> dict[str, FloatArray | BoolArray]:
    """Load Sentinel-2 GeoTIFF; returns green, nir and cloud mask (SCL classes 3,8,9,10)."""
    with rasterio.open(path) as src:
        data = src.read() #devuelve un np.ndarray de forma (bandas, filas, columnas)
        green = data[0]
        nir = data[1]
        scl = data[2]
        cloud_masc=np.isin(scl, list(SCL_CLOUD_CLASSES)) #{3, 8, 9, 10} son los que nos dan info. de nubes
    return {"green": green,"nir": nir, "clouds": cloud_masc}


# Función load_s1 - Requiere ruta a un tif S1.
# Operación: VV a dB (10*log10) + filtro de mediana OpenCV.
def load_s1(path: Path) -> FloatArray:
    """Load Sentinel-1 GeoTIFF; converts VV to dB and applies median filter to remove speckle."""
    with rasterio.open(path) as src:
        data = src.read()
        db_green = (10*np.log10(data[0])).astype(np.float32)
        return cv2.medianBlur(db_green,3) #eliminar el ruido "speckle"

