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
    DATE_EVENT
)
from src.download.sentinel import download_s1, download_s2
from src.indices.ndwi import ndwi_numpy
from src.preprocessing.loaders import load_s1, load_s2
from src.visualization.plots import plot_benchmark, plot_flood_map, plot_flooded_area, plot_ndwi_map
from src.visualization.video import make_timelapse
from benchmark import run_benchmark
from src.analysis.dataframe import build_dataframe
from src.detection.masks import flood_mask, water_mask
import numpy as np



# Función main - Requiere config.py y, opcionalmente, credenciales en .env.
# Operación: pipeline download → preprocessing → indices → detection → analysis → visualization.
def main() -> None:
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    # --- Descarga (opcional: solo si hay credenciales en .env) ---
    if CDSE_CLIENT_ID and CDSE_CLIENT_SECRET:
        print("[1/5] Descargando imágenes Sentinel-2 desde CDSE...")
        download_s2(BBOX, DATE_START, DATE_END)
        print("[1/5] Descargando imágenes Sentinel-1 desde CDSE...")
        download_s1(BBOX, DATE_START, DATE_END)
    else:
        print("[1/5] Sin credenciales — usando .tif existentes en data/raw/")

    # --- Preprocesado ---
    print("[2/5] Cargando y preprocesando imágenes...")
    s2_data = {Path(p).stem: load_s2(p) for p in sorted(RAW_S2_DIR.glob("*.tif"))}
    s1_data = {Path(p).stem: load_s1(p) for p in sorted(RAW_S1_DIR.glob("*.tif"))}
    print(f"      S2: {len(s2_data)} fechas | S1: {len(s1_data)} fechas")

    # --- Índices ---
    print("[3/5] Calculando NDWI...")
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
    print("[4/5] Detectando inundación y construyendo análisis...")
    max_nubes = 0.30
    masks_by_date = {}
    timelapse_frames = {}

    s2_ok = [f for f in sorted(s2_data) if s2_data[f]["clouds"].mean() <= max_nubes]
    ref_s2 = max(f for f in s2_ok if date.fromisoformat(f) < DATE_EVENT)
    nubes_ref_s2 = s2_data[ref_s2]["clouds"]
    agua_ref_s2 = water_mask(np.where(nubes_ref_s2, np.nan, ndwi_data[ref_s2]), "S2")
    for f in s2_ok:
        nubes = s2_data[f]["clouds"]
        agua = water_mask(np.where(nubes, np.nan, ndwi_data[f]), "S2")
        flood = flood_mask(agua, agua_ref_s2)
        h, w = flood.shape
        flood = flood & ~nubes_ref_s2[:h, :w]
        d = date.fromisoformat(f)
        masks_by_date[d] = {"sensor": "S2", "water": agua, "flood": flood, "clouds": nubes}
        timelapse_frames[d] = (ndwi_data[f], flood)

    ref_s1 = max(f for f in s1_data if date.fromisoformat(f) < DATE_EVENT)
    agua_ref_s1 = water_mask(s1_data[ref_s1], "S1")
    for f in sorted(s1_data):
        d = date.fromisoformat(f)
        if d in masks_by_date:
            continue
        agua = water_mask(s1_data[f], "S1")
        masks_by_date[d] = {"sensor": "S1", "water": agua,
                            "flood": flood_mask(agua, agua_ref_s1), "clouds": None}

    df = build_dataframe(masks_by_date)
    df.to_csv(OUTPUT_DIR / "flooded_area.csv", index=False, date_format="%Y-%m-%d")
    # ---------------------------------------------------------------

    # --- Visualización ---
    print("[5/5] Generando visualizaciones...")
    # Nota: si aparece "[benchmark] 'numba_gpu' omitido ... libNVVM cannot be found",
    #   instala CUDA Toolkit ≥ 11.0 desde https://developer.nvidia.com/cuda-downloads
    #   y vuelve a ejecutar. Las implementaciones numpy y numba_cpu se ejecutan siempre.
    plot_benchmark(run_benchmark([512, 1024, 2048, 4096]), OUTPUT_DIR / "benchmark.png")

    if df is not None:
        plot_flooded_area(df, OUTPUT_DIR / "flooded_area.png")

    if timelapse_frames:
        make_timelapse(timelapse_frames, OUTPUT_DIR / "timelapse.gif")

    if masks_by_date and df is not None:
        for fecha, m in masks_by_date.items():
            bg = s2_data.get(str(fecha), {}).get("green")
            if bg is not None:
                plot_flood_map(bg, m["flood"], OUTPUT_DIR / f"flood_map_{fecha}.png")
                plot_ndwi_map(ndwi_data[str(fecha)], OUTPUT_DIR / f"ndwi_map_{fecha}.png")


if __name__ == "__main__":
    main()
    print("Pipeline completado. Resultados en", OUTPUT_DIR)
