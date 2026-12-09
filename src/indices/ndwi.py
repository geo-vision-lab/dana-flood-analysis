from __future__ import annotations

import numpy as np
from numba import cuda, njit, prange

from src.types import FloatArray

# Función ndwi_numpy - Requiere bandas green y nir.
# Operación: (green - nir) / (green + nir) con NumPy.
def ndwi_numpy(green: FloatArray, nir: FloatArray) -> FloatArray:
    """Compute NDWI = (green - nir) / (green + nir) using NumPy."""
    return (green - nir) / (green + nir)


# Función ndwi_numba_cpu - Requiere bandas green y nir.
# Operación: mismo cálculo pixel a pixel, filas en paralelo con Numba JIT.
@njit(parallel=True)
def ndwi_numba_cpu(green: FloatArray, nir: FloatArray) -> FloatArray:
    """Compute NDWI pixel-by-pixel, parallelizing rows with Numba JIT."""
    rows, columns = green.shape
    ndwi_array = np.zeros((rows, columns))

    for i in prange(rows):
        for j in range(columns):
            ndwi_array[i, j] = (green[i, j] - nir[i, j]) / (green[i, j] + nir[i, j])

    return ndwi_array


@cuda.jit
def _ndwi_kernel(green: FloatArray, nir: FloatArray, out: FloatArray) -> None:
    rows, columns = out.shape
    i, j = cuda.grid(2)  # posición del hilo en la rejilla 2D

    if i < rows and j < columns:
        out[i, j] = (green[i, j] - nir[i, j]) / (green[i, j] + nir[i, j])


# Función ndwi_numba_gpu - Requiere bandas green y nir.
# Operación: mismo cálculo en GPU, lanza un hilo por píxel con CUDA.
def ndwi_numba_gpu(green: FloatArray, nir: FloatArray) -> FloatArray:
    """Launch the NDWI CUDA kernel; organizes threads into a 2D grid."""
    rows, columns = green.shape
    Nthreads = 16
    out = np.zeros((rows, columns))

    threads_per_block = (Nthreads, Nthreads)
    # Número de bloques necesarios para cubrir toda la imagen (ceil division)
    Nblocks_per_rows = (rows + Nthreads - 1) // Nthreads
    Nblocks_per_columns = (columns + Nthreads - 1) // Nthreads
    blocks_per_grid = (Nblocks_per_rows, Nblocks_per_columns)

    _ndwi_kernel[blocks_per_grid, threads_per_block](green, nir, out)
    return out
