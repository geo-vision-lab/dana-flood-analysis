from __future__ import annotations

import numpy as np
from numba import cuda, njit, prange

from src.types import FloatArray

def ndwi_numpy(green: FloatArray, nir: FloatArray) -> FloatArray:
    return (green - nir) / (green + nir)


@njit(parallel=True)
def ndwi_numba_cpu(green: FloatArray, nir: FloatArray) -> FloatArray:
    rows, columns = green.shape
    ndwi_array = np.zeros((rows, columns))

    for i in prange(rows):
        for j in range(columns):
            ndwi_array[i, j] = (green[i, j] - nir[i, j]) / (green[i, j] + nir[i, j])

    return ndwi_array


@cuda.jit
def _ndwi_kernel(green: FloatArray, nir: FloatArray, out: FloatArray) -> None:
    rows, columns = out.shape
    i, j = cuda.grid(2)
    if i < rows and j < columns:
        out[i, j] = (green[i, j] - nir[i, j]) / (green[i, j] + nir[i, j])


def ndwi_numba_gpu(green: FloatArray, nir: FloatArray) -> FloatArray:
    rows, columns = green.shape
    n_threads = 16
    out = np.zeros((rows, columns))

    threads_per_block = (n_threads, n_threads)
    # ceil division to cover the full image
    n_blocks_rows = (rows + n_threads - 1) // n_threads
    n_blocks_cols = (columns + n_threads - 1) // n_threads
    blocks_per_grid = (n_blocks_rows, n_blocks_cols)

    _ndwi_kernel[blocks_per_grid, threads_per_block](green, nir, out)
    return out



