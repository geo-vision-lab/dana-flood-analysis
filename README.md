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

## Results

### Flood extent — before and after the DANA event

The pipeline processes raw Sentinel-2 green-band imagery (left column) and applies NDWI + Otsu thresholding to produce a flood mask overlaid in red (right column). The south-eastern area corresponds to the rice fields and wetlands around La Albufera, which suffered the most severe inundation.

|  | Raw Sentinel-2 (Band B03) | Flood detection overlay |
|---|---|---|
| **Before (2024-10-01)** | ![Raw pre-event](docs/raw_pre_event.png) | ![Flood map pre-event](docs/flood_map_pre_event.png) |
| **After (2024-11-30)** | ![Raw post-event](docs/raw_post_event.png) | ![Flood map post-event](docs/flood_map_post_event.png) |

### Flooded area over time

Both Sentinel-1 (radar, all-weather) and Sentinel-2 (optical) are used. The vertical dashed line marks the DANA event on 29 October 2024.

![Flooded area chart](docs/flooded_area.png)

**Why do the S1 and S2 lines differ?** Sentinel-2 (optical) gives stable, consistent readings and is the primary source for this analysis. Sentinel-1 (radar) can see through clouds — which makes it useful when S2 images are blocked — but its backscatter signal is sensitive to surface roughness: wind over water, irrigation patterns in the rice fields, and speckle noise cause the S1 hectare estimates to oscillate. The long-term upward trend in both sensors after 29-10 reflects the actual flood extent stabilising around 2 700 ha.

A CSV with all computed values (date, sensor, water ha, flooded ha, cloud %) is saved to `output/flooded_area.csv` on each run.

### Flood evolution timelapse

Animated GIF of all Sentinel-2 flood maps in chronological order. Each frame is one acquisition date; the flood mask (pixels detected as newly inundated) is overlaid in red over the green-band background image.

![Timelapse](docs/timelapse.gif)

### NDWI benchmark — numpy vs numba_cpu vs numba_gpu

NDWI (Normalized Difference Water Index) is computed three ways. The chart shows wall-clock seconds on a log scale for arrays of increasing size. `numba_gpu` requires CUDA Toolkit and is skipped automatically if not available.

![Benchmark](docs/benchmark.png)

**Reading the chart:** `numba_cpu` is the fastest implementation overall, beating `numpy` by roughly 5× at 512 px and converging with it at 4096 px as both become memory-bandwidth-bound. `numba_gpu` is consistently the slowest because the GPU must copy the full array from CPU RAM to GPU VRAM before each kernel launch; for a four-operation formula like NDWI that transfer cost dwarfs the computation. At 4096 px the transfer overhead closes the gap and `numba_gpu` matches `numpy`. GPU acceleration pays off when the work per pixel is high enough to amortise the transfer; for a simple index like NDWI on a consumer GPU it does not.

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

## Output files

| File | Description |
|---|---|
| `output/flooded_area.csv` | Date, sensor, water ha, flooded ha, cloud % — one row per date |
| `output/flooded_area.png` | Time-series chart of flooded hectares (S1 + S2) |
| `output/flood_map_YYYY-MM-DD.png` | Flood overlay on satellite image for each S2 date |
| `output/ndwi_map_YYYY-MM-DD.png` | NDWI map (blue = water, red = land) for each S2 date |
| `output/timelapse.gif` | Animated GIF of all S2 flood maps in chronological order |
| `output/benchmark.png` | NDWI computation time: numpy vs numba_cpu vs numba_gpu |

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
├── docs/              key output images (committed for README display)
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

| Module | Function | Input → Output | Description |
|---|---|---|---|
| `config` | constants | `.env` → BBOX, dates, paths, credentials | Loads env variables and defines global constants (bounding box, date range, paths) |
| `download` | `download_s2` | bbox, dates → S2 tifs (B03, B08, SCL) | Authenticates with CDSE and downloads optical Sentinel-2 images (green, NIR, cloud mask) for the given area and date range |
| `download` | `download_s1` | bbox, dates → S1 tifs (VV) | Same as above for Sentinel-1 radar images (VV polarisation), which see through clouds |
| `preprocessing` | `load_s2` | tif → green, nir, clouds | Opens a S2 GeoTIFF, splits it into band matrices and builds a boolean cloud mask from the SCL band (classes 3, 8, 9, 10) |
| `preprocessing` | `load_s1` | tif → VV in dB, median filtered | Opens a S1 GeoTIFF, converts values to decibels (10·log10) and applies an OpenCV median filter to reduce radar speckle |
| `indices` | `ndwi_numpy` / `ndwi_numba_cpu` / `ndwi_numba_gpu` | green, nir → NDWI | Computes (green − nir) / (green + nir) per pixel. Positive = water, negative = land. Three implementations: plain NumPy, Numba CPU parallel, and Numba CUDA (one thread per pixel) |
| `benchmark` | `run_benchmark` | sizes, repeats → DataFrame (impl, size, seconds) | Times the three NDWI implementations on synthetic arrays of increasing size and returns a DataFrame for comparison |
| `detection` | `water_mask` | NDWI or VV dB → water mask | Finds the water/non-water threshold automatically with Otsu (OpenCV), then cleans isolated pixels with morphological opening and closing |
| `detection` | `flood_mask` | water now, water before → flood mask | Subtracts permanent water bodies (river, lake, sea) by computing water_now AND NOT water_before, leaving only flood-caused water |
| `analysis` | `build_dataframe` | masks by date → DataFrame (one row per date) | Converts pixel counts to hectares and assembles a Pandas DataFrame with one row per date (sensor, water ha, flooded ha, cloud %) |
| `visualization` | `plot_flooded_area` / `plot_flood_map` | DataFrame or arrays → PNG | Plots flooded area over time with event line and overlays the flood mask on the satellite image |
| `visualization` | `plot_ndwi_map` | NDWI array → PNG | Saves the NDWI colour map for each S2 date (RdYlBu: blue = water, red = land) |
| `visualization` | `plot_benchmark` | DataFrame → PNG | Plots NDWI computation times for the three implementations on a log scale |
| `visualization` | `make_timelapse` | frames by date → GIF | Builds an animated GIF with one frame per S2 date using PIL, painting the flood mask in red over the background |
| `main` | `main` | — → full pipeline | Runs the full pipeline: download → preprocess → NDWI → detect → analyse → visualise |
| `test` | sample data | — → S1/S2 GeoTIFFs | Sentinel-1/2 sample images before and after the DANA |
| `dana_flood_analysis.ipynb` | notebook | — → interactive walkthrough | Step-by-step notebook showing each pipeline stage with outputs, benchmark comparison and explanatory markdown |
