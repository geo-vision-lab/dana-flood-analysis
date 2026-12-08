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

### System prerequisites

**CUDA Toolkit ≥ 11.0** (optional) — required only for the GPU benchmark (`ndwi_numba_gpu`). Without it, the GPU run is automatically skipped and a warning is printed; numpy and numba_cpu still run. Download from [developer.nvidia.com/cuda-downloads](https://developer.nvidia.com/cuda-downloads).

### Running without satellite credentials

The repository includes sample GeoTIFF files under `test/` covering the Valencia area around the October 2024 DANA event. Copy them to `data/raw/` to run the full pipeline without any account:

```bash
cp test/s2/*.tif data/raw/s2/
cp test/s1/*.tif data/raw/s1/
python main.py
```

### Downloading fresh satellite imagery (optional)

To download up-to-date Sentinel-1 and Sentinel-2 images for any area or date range, you need a free [Copernicus Data Space (CDSE)](https://dataspace.copernicus.eu/) account and an OAuth2 client:

1. Register at [dataspace.copernicus.eu](https://dataspace.copernicus.eu/)
2. Go to [shapps.dataspace.copernicus.eu/dashboard](https://shapps.dataspace.copernicus.eu/dashboard/) → **User settings** → **OAuth clients** → **+ Create**
3. Choose **Client Credentials** flow, copy the **Client ID** and **Client Secret**
4. Create a `.env` file in the project root (copy from `.env.example`):

```
CDSE_CLIENT_ID=your_client_id
CDSE_CLIENT_SECRET=your_client_secret
```

5. Run `python main.py` — it will download the images defined in `config.py` (bounding box and date range) and cache them in `data/raw/` for future runs.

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

| Module | Function | Input → Output | Description | Owner |
|---|---|---|---|---|
| `config` | constants | `.env` → BBOX, dates, paths, credentials | Loads env variables and defines global constants (bounding box, date range, paths) | A |
| `download` | `download_s2` | bbox, dates → S2 tifs (B03, B08, SCL) | Authenticates with CDSE and downloads optical Sentinel-2 images (green, NIR, cloud mask) for the given area and date range | A |
| `download` | `download_s1` | bbox, dates → S1 tifs (VV) | Same as above for Sentinel-1 radar images (VV polarisation), which see through clouds | A |
| `preprocessing` | `load_s2` | tif → green, nir, clouds | Opens a S2 GeoTIFF, splits it into band matrices and builds a boolean cloud mask from the SCL band (classes 3, 8, 9, 10) | A |
| `preprocessing` | `load_s1` | tif → VV in dB, median filtered | Opens a S1 GeoTIFF, converts values to decibels (10·log10) and applies an OpenCV median filter to reduce radar speckle | A |
| `indices` | `ndwi_numpy` / `ndwi_numba_cpu` / `ndwi_numba_gpu` | green, nir → NDWI | Computes (green − nir) / (green + nir) per pixel. Positive = water, negative = land. Three implementations: plain NumPy, Numba CPU parallel, and Numba CUDA (one thread per pixel) | A |
| `benchmark` | `run_benchmark` | sizes, repeats → DataFrame (impl, size, seconds) | Times the three NDWI implementations on synthetic arrays of increasing size and returns a DataFrame for comparison | A |
| `detection` | `water_mask` | NDWI or VV dB → water mask | Finds the water/non-water threshold automatically with Otsu (OpenCV), then cleans isolated pixels with morphological opening and closing | B |
| `detection` | `flood_mask` | water now, water before → flood mask | Subtracts permanent water bodies (river, lake, sea) by computing water_now AND NOT water_before, leaving only flood-caused water | B |
| `analysis` | `build_dataframe` | masks by date → DataFrame (one row per date) | Converts pixel counts to hectares and assembles a Pandas DataFrame with one row per date (sensor, water ha, flooded ha, cloud %) | B |
| `visualization` | `plot_flooded_area` / `plot_flood_map` / `plot_benchmark` | DataFrame or arrays → PNG | Plots flooded area over time, overlays the flood mask on the satellite image, and shows CPU vs GPU benchmark times | B |
| `visualization` | `make_timelapse` | frames by date → video | Builds an MP4 timelapse with one frame per date, painting the flood mask over the background image | B |
| `main` | `main` | — → full pipeline | Runs the full pipeline: download → preprocess → NDWI → detect → analyse → visualise | B |

## Authors

- 
- 
