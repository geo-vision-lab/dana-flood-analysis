from __future__ import annotations

from datetime import date
from pathlib import Path

from config import (
    BBOX,
    CDSE_CLIENT_ID,
    CDSE_CLIENT_SECRET,
    DATE_END,
    DATE_START,
    OUTPUT_DIR,
    RAW_S1_DIR,
    RAW_S2_DIR,
)
from src.download.sentinel import download_s1, download_s2
from src.indices.ndwi import ndwi_numpy
from src.preprocessing.loaders import load_s1, load_s2
from src.visualization.plots import plot_benchmark, plot_flood_map, plot_flooded_area
from src.visualization.video import make_timelapse
from benchmark import run_benchmark


# Función main - Requiere config.py y, opcionalmente, credenciales en .env.
# Operación: pipeline download → preprocessing → indices → detection → analysis → visualization.
def main() -> None:
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    # --- Descarga (opcional: solo si hay credenciales en .env) ---
    if CDSE_CLIENT_ID and CDSE_CLIENT_SECRET:
        download_s2(BBOX, DATE_START, DATE_END)
        download_s1(BBOX, DATE_START, DATE_END)
    # Si no hay credenciales se usan los .tif ya presentes en data/raw/

    # --- Preprocesado ---
    s2_data = {Path(p).stem: load_s2(p) for p in sorted(RAW_S2_DIR.glob("*.tif"))}
    s1_data = {Path(p).stem: load_s1(p) for p in sorted(RAW_S1_DIR.glob("*.tif"))}

    # --- Índices ---
    ndwi_data = {
        fecha: ndwi_numpy(d["green"], d["nir"])
        for fecha, d in s2_data.items()
    }

    # ---------------------------------------------------------------
    # --- detección + análisis -----------------------
    # ---------------------------------------------------------------
    # Recibe: ndwi_data (dict fecha→FloatArray), s1_data (dict fecha→FloatArray),
    #   s2_data (dict fecha→{"green","nir","clouds"})
    #   masks_by_date : dict[date, DateMasks]  ← build_dataframe lo necesita
    #   df            : pd.DataFrame           ← plot_flooded_area lo necesita
    #   timelapse_frames : dict[date, tuple[FloatArray, BoolArray]]  ← make_timelapse
    masks_by_date = {}       # TODO (Lautaro)
    df = None                # TODO (Lautaro)
    timelapse_frames = {}    # TODO (Lautaro)
    # ---------------------------------------------------------------

    # --- Visualización ---
    # Nota: si aparece "[benchmark] 'numba_gpu' omitido ... libNVVM cannot be found",
    #   instala CUDA Toolkit ≥ 11.0 desde https://developer.nvidia.com/cuda-downloads
    #   y vuelve a ejecutar. Las implementaciones numpy y numba_cpu se ejecutan siempre.
    plot_benchmark(run_benchmark([512, 1024, 2048, 4096]), OUTPUT_DIR / "benchmark.png")

    if df is not None:
        plot_flooded_area(df, OUTPUT_DIR / "flooded_area.png")

    if timelapse_frames:
        make_timelapse(timelapse_frames, OUTPUT_DIR / "timelapse.mp4")

    if masks_by_date and df is not None:
        # un mapa por fecha usando la banda verde S2 como fondo
        for fecha, m in masks_by_date.items():
            bg = s2_data.get(str(fecha), {}).get("green")
            if bg is not None:
                plot_flood_map(bg, m["flood"], OUTPUT_DIR / f"flood_map_{fecha}.png")


if __name__ == "__main__":
    main()
