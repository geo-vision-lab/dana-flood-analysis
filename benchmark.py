from __future__ import annotations

import pandas as pd


# Función run_benchmark - Requiere tamaños de imagen y repeticiones.
# Operación: tiempos de las tres versiones del NDWI (columnas impl, size, seconds).
def run_benchmark(sizes: list[int], repeats: int = 5) -> pd.DataFrame:
    raise NotImplementedError


if __name__ == "__main__":
    pass
