from __future__ import annotations

from src.types import FloatArray


# Función ndwi_numpy - Requiere bandas green y nir.
# Operación: (green - nir) / (green + nir) con NumPy.
def ndwi_numpy(green: FloatArray, nir: FloatArray) -> FloatArray:
    raise NotImplementedError


# Función ndwi_numba_cpu - Requiere bandas green y nir.
# Operación: Numba njit parallel.
def ndwi_numba_cpu(green: FloatArray, nir: FloatArray) -> FloatArray:
    raise NotImplementedError


# Función ndwi_numba_gpu - Requiere bandas green y nir.
# Operación: Numba CUDA, un hilo por píxel.
def ndwi_numba_gpu(green: FloatArray, nir: FloatArray) -> FloatArray:
    raise NotImplementedError
