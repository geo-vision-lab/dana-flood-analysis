from __future__ import annotations

from pathlib import Path

from src.types import BoolArray, FloatArray


# Función load_s2 - Requiere ruta a un tif S2.
# Operación: devuelve {"green", "nir", "clouds"}; clouds = SCL en clases 3, 8, 9, 10.
def load_s2(path: Path) -> dict[str, FloatArray | BoolArray]:
    raise NotImplementedError


# Función load_s1 - Requiere ruta a un tif S1.
# Operación: VV a dB (10*log10) + filtro de mediana OpenCV.
def load_s1(path: Path) -> FloatArray:
    raise NotImplementedError
