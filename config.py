from __future__ import annotations

import os
from datetime import date
from pathlib import Path

from dotenv import load_dotenv

load_dotenv()

BBox = tuple[float, float, float, float]

BBOX: BBox = (-0.50, 39.33, -0.30, 39.50)

DATE_START: date = date(2024, 10, 1)
DATE_EVENT: date = date(2024, 10, 29)
DATE_END: date = date(2025, 1, 31)

PIXEL_AREA_HA: float = 0.01
SCL_CLOUD_CLASSES: frozenset[int] = frozenset({3, 8, 9, 10})

ROOT: Path = Path(__file__).resolve().parent
DATA_DIR: Path = ROOT / "data"
RAW_S1_DIR: Path = DATA_DIR / "raw" / "s1"
RAW_S2_DIR: Path = DATA_DIR / "raw" / "s2"
PROCESSED_DIR: Path = DATA_DIR / "processed"
OUTPUT_DIR: Path = ROOT / "output"

CDSE_CLIENT_ID: str | None = os.getenv("CDSE_CLIENT_ID")
CDSE_CLIENT_SECRET: str | None = os.getenv("CDSE_CLIENT_SECRET")
