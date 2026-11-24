# DANA Flood Analysis — Temporal Mapping of Affected Areas with Sentinel Satellite Data

![Python](https://img.shields.io/badge/Python-3776AB?logo=python&logoColor=white)
![OpenCV](https://img.shields.io/badge/OpenCV-5C3EE8?logo=opencv&logoColor=white)
![NumPy](https://img.shields.io/badge/NumPy-013243?logo=numpy&logoColor=white)
![Pandas](https://img.shields.io/badge/Pandas-150458?logo=pandas&logoColor=white)
![Matplotlib](https://img.shields.io/badge/Matplotlib-11557C)
![Numba](https://img.shields.io/badge/Numba-00A3E0?logo=numba&logoColor=white)
![CUDA](https://img.shields.io/badge/CUDA-76B900?logo=nvidia&logoColor=white)
![Sentinel](https://img.shields.io/badge/Data-Copernicus%20Sentinel-0B3D91)

Temporal analysis of the areas affected by the October 2024 DANA flood in Valencia (Spain), using free Sentinel satellite imagery from the Copernicus programme.

## Objectives

- Detect and map the flooded areas before, during and after the event.
- Measure how the affected surface evolves over time.
- Compare CPU and GPU implementations of the image processing steps.
- Generate plots and a timelapse video of the results.

## Setup

```bash
git clone https://github.com/<username>/dana-flood-analysis.git
cd dana-flood-analysis

python -m venv .venv
source .venv/bin/activate   # Windows: .venv\Scripts\activate

pip install -r requirements.txt
```

## Project structure

```
dana-flood-analysis/
├── main.py
├── config.py
├── benchmark.py
├── requirements.txt
├── .env.example
├── .gitignore
├── README.md
└── src/
    ├── __init__.py
    ├── types.py
    ├── download/        __init__.py, sentinel.py
    ├── preprocessing/   __init__.py, loaders.py
    ├── indices/         __init__.py, ndwi.py
    ├── detection/       __init__.py, masks.py
    ├── analysis/        __init__.py, dataframe.py
    └── visualization/   __init__.py, plots.py, video.py
```

| Module | Function | Input → Output | Owner |
|---|---|---|---|
| `config` | constants | `.env` → BBOX, dates, paths, credentials | A |
| `download` | `download_s2` | bbox, dates → S2 tifs (B03, B08, SCL) | A |
| `download` | `download_s1` | bbox, dates → S1 tifs (VV) | A |
| `preprocessing` | `load_s2` | tif → green, nir, clouds | A |
| `preprocessing` | `load_s1` | tif → VV in dB, median filtered | A |
| `indices` | `ndwi_numpy` / `ndwi_numba_cpu` / `ndwi_numba_gpu` | green, nir → NDWI | A |
| `benchmark` | `run_benchmark` | sizes, repeats → DataFrame (impl, size, seconds) | A |
| `detection` | `water_mask` | NDWI or VV dB → water mask | B |
| `detection` | `flood_mask` | water now, water before → flood mask | B |
| `analysis` | `build_dataframe` | masks by date → DataFrame (one row per date) | B |
| `visualization` | `plot_flooded_area` / `plot_flood_map` / `plot_benchmark` | DataFrame or arrays → PNG | B |
| `visualization` | `make_timelapse` | frames by date → video | B |
| `main` | `main` | — → full pipeline | B |

## Authors

- 
- 
