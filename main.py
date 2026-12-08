from __future__ import annotations

from config import (
    BBOX,
    CDSE_CLIENT_ID,
    CDSE_CLIENT_SECRET,
    DATE_END,
    DATE_START,
)
from src.download.sentinel import download_s1, download_s2


# Función main - Requiere config.py y, opcionalmente, credenciales en .env.
# Operación: pipeline download → preprocessing → indices → detection → analysis → visualization.
def main() -> None:
    # --- Descarga (opcional: solo si hay credenciales en .env) ---
    if CDSE_CLIENT_ID and CDSE_CLIENT_SECRET:
        download_s2(BBOX, DATE_START, DATE_END)
        download_s1(BBOX, DATE_START, DATE_END)
    # Si no hay credenciales se usan los .tif ya presentes en data/raw/

    # --- Preprocesado ---
    # TODO: cargar cada .tif con load_s2 / load_s1

    # --- Índices ---
    # TODO: calcular NDWI con ndwi_numpy (o numba) para cada imagen S2

    # --- Detección ---
    # TODO: water_mask + flood_mask por fecha

    # --- Análisis ---
    # TODO: build_dataframe con las máscaras

    # --- Visualización ---
    # TODO: plot_flooded_area, plot_flood_map, plot_benchmark, make_timelapse


if __name__ == "__main__":
    main()
