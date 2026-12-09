from __future__ import annotations

from datetime import date
from pathlib import Path

import numpy as np
import rasterio
from rasterio.transform import from_bounds
from sentinelhub import (
    CRS,
    BBox as SHBBox,
    DataCollection,
    MimeType,
    SHConfig,
    SentinelHubCatalog,
    SentinelHubRequest,
    bbox_to_dimensions,
)

from config import BBox, CDSE_CLIENT_ID, CDSE_CLIENT_SECRET, RAW_S1_DIR, RAW_S2_DIR

RESOLUTION: int = 10  # metros por píxel → 10×10 m = 0.01 ha (coincide con PIXEL_AREA_HA)

EVALSCRIPT_S2 = """
//VERSION=3
function setup() {
    return {
        input: [{bands: ["B03", "B08", "SCL"]}],
        output: {bands: 3, sampleType: "FLOAT32"}
    };
}
function evaluatePixel(sample) {
    return [sample.B03, sample.B08, sample.SCL];
}
"""

EVALSCRIPT_S1 = """
//VERSION=3
function setup() {
    return {
        input: [{bands: ["VV"], units: ["LINEAR_POWER"]}],
        output: {bands: 1, sampleType: "FLOAT32"}
    };
}
function evaluatePixel(sample) {
    return [sample.VV];
}
"""

# DataCollection.SENTINEL2_L2A y SENTINEL1_IW apuntan al endpoint clásico de Sentinel Hub.
# Para CDSE hay que crear colecciones derivadas con la URL del servicio de CDSE.
_CDSE_URL = "https://sh.dataspace.copernicus.eu"
_S2_CDSE = DataCollection.SENTINEL2_L2A.define_from("cdse-sentinel-2-l2a", service_url=_CDSE_URL)
_S1_CDSE = DataCollection.SENTINEL1_IW.define_from("cdse-sentinel-1-iw", service_url=_CDSE_URL)


def _make_config() -> SHConfig:
    config = SHConfig()
    config.sh_client_id = CDSE_CLIENT_ID
    config.sh_client_secret = CDSE_CLIENT_SECRET
    config.sh_base_url = "https://sh.dataspace.copernicus.eu"
    config.sh_token_url = "https://identity.dataspace.copernicus.eu/auth/realms/CDSE/protocol/openid-connect/token"
    return config


def _search_dates(
    collection: DataCollection,
    sh_bbox: SHBBox,
    fecha_ini: date,
    fecha_fin: date,
    config: SHConfig,
) -> list[date]:
    catalog = SentinelHubCatalog(config=config)
    results = list(catalog.search(
        collection,
        bbox=sh_bbox,
        time=(fecha_ini.isoformat(), fecha_fin.isoformat()),
    ))
    return sorted({date.fromisoformat(r["properties"]["datetime"][:10]) for r in results})


def _save_tif(data: np.ndarray, sh_bbox: SHBBox, out_path: Path) -> None:
    out_path.parent.mkdir(parents=True, exist_ok=True)
    bands, height, width = data.shape
    transform = from_bounds(*sh_bbox, width=width, height=height)
    with rasterio.open(
        out_path, "w",
        driver="GTiff",
        height=height, width=width,
        count=bands,
        dtype=data.dtype,
        crs="EPSG:4326",
        transform=transform,
    ) as dst:
        dst.write(data)


# Función download_s2 - Requiere bbox y rango de fechas.
# Operación: descarga B03, B08, SCL a data/raw/s2/AAAA-MM-DD.tif (un tif, bandas en ese orden).
def download_s2(bbox: BBox, fecha_ini: date, fecha_fin: date) -> list[Path]:
    """Download Sentinel-2 bands B03, B08, SCL to data/raw/s2/AAAA-MM-DD.tif."""
    config = _make_config()
    sh_bbox = SHBBox(bbox, CRS.WGS84)
    size = bbox_to_dimensions(sh_bbox, resolution=RESOLUTION)

    paths = []
    for d in _search_dates(_S2_CDSE, sh_bbox, fecha_ini, fecha_fin, config):
        out_path = RAW_S2_DIR / f"{d}.tif"
        if out_path.exists():
            paths.append(out_path)
            continue
        request = SentinelHubRequest(
            evalscript=EVALSCRIPT_S2,
            input_data=[SentinelHubRequest.input_data(
                data_collection=_S2_CDSE,
                time_interval=(d.isoformat(), d.isoformat()),
                mosaicking_order="leastCC",
            )],
            responses=[SentinelHubRequest.output_response("default", MimeType.TIFF)],
            bbox=sh_bbox,
            size=size,
            config=config,
        )
        raw = request.get_data()[0]
        data = raw[np.newaxis, ...] if raw.ndim == 2 else np.moveaxis(raw, -1, 0)
        _save_tif(data, sh_bbox, out_path)
        paths.append(out_path)
    return paths


# Función download_s1 - Requiere bbox y rango de fechas.
# Operación: descarga VV a data/raw/s1/AAAA-MM-DD.tif.
def download_s1(bbox: BBox, fecha_ini: date, fecha_fin: date) -> list[Path]:
    """Download Sentinel-1 VV band to data/raw/s1/AAAA-MM-DD.tif."""
    config = _make_config()
    sh_bbox = SHBBox(bbox, CRS.WGS84)
    size = bbox_to_dimensions(sh_bbox, resolution=RESOLUTION)

    paths = []
    for d in _search_dates(_S1_CDSE, sh_bbox, fecha_ini, fecha_fin, config):
        out_path = RAW_S1_DIR / f"{d}.tif"
        if out_path.exists():
            paths.append(out_path)
            continue
        request = SentinelHubRequest(
            evalscript=EVALSCRIPT_S1,
            input_data=[SentinelHubRequest.input_data(
                data_collection=_S1_CDSE,
                time_interval=(d.isoformat(), d.isoformat()),
            )],
            responses=[SentinelHubRequest.output_response("default", MimeType.TIFF)],
            bbox=sh_bbox,
            size=size,
            config=config,
        )
        raw = request.get_data()[0]
        data = raw[np.newaxis, ...] if raw.ndim == 2 else np.moveaxis(raw, -1, 0)
        _save_tif(data, sh_bbox, out_path)
        paths.append(out_path)
    return paths
