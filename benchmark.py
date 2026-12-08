from __future__ import annotations

import time

import numpy as np
import pandas as pd

from src.indices.ndwi import ndwi_numpy, ndwi_numba_cpu, ndwi_numba_gpu

implementations = [
    ("numpy", ndwi_numpy),
    ("numba_cpu", ndwi_numba_cpu),
    ("numba_gpu", ndwi_numba_gpu),
]


# Función run_benchmark - Requiere tamaños de imagen y repeticiones.
# Operación: tiempos de las tres versiones del NDWI (columnas impl, size, seconds).
def run_benchmark(sizes: list[int], repeats: int = 5) -> pd.DataFrame:
    """Benchmark the three NDWI implementations across image sizes.

    Returns a DataFrame with columns: impl, size, seconds.
    """
    rows = []
    warm = np.random.rand(64, 64).astype(np.float32)
    for name, func in implementations:
        # warm-up: fuerza la compilación JIT antes de medir
        try:
            func(warm, warm)
        except Exception:
            pass
        for size in sizes:
            times = []
            green_sim = np.random.rand(size, size).astype(np.float32)
            nir_sim = np.random.rand(size, size).astype(np.float32)
            try:
                for i in range(repeats):
                    init = time.time()
                    func(green_sim, nir_sim)
                    end = time.time()
                    times.append(end - init)
                rows.append({
                    "impl": name,
                    "size": size,
                    "seconds": np.mean(times),
                })
            except Exception as e:
                print(f"[benchmark] '{name}' omitido (size={size}): {e}")
    return pd.DataFrame(rows)


if __name__ == "__main__":
    pass
