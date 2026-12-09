from __future__ import annotations
from datetime import date
from src.types import DateMasks
import numpy as np
import pandas as pd
from config import PIXEL_AREA_HA
from src.types import DateMasks



# Función build_dataframe - Requiere máscaras por fecha.
# Operación: una fila por fecha: fecha, sensor, ha_agua, ha_inundadas, pct_nubes.
def build_dataframe(masks_by_date: dict[date, DateMasks]) -> pd.DataFrame:
    """Build a summary DataFrame (fecha, sensor, ha_agua, ha_inundadas, pct_nubes) from date masks.

    Note: ha_agua is overestimated because it includes sea pixels.
    """
    filas = []
    for fecha, m in masks_by_date.items():
        filas.append({
            "fecha" : fecha,
            "sensor": m["sensor"],
            "ha_agua": m["water"].sum()* PIXEL_AREA_HA,
            "ha_inundadas": m["flood"].sum() * PIXEL_AREA_HA,
            "pct_nubes": m["clouds"].mean() * 100 if m["clouds"] is not None else np.nan,
        })
    return pd.DataFrame(filas).sort_values("fecha").reset_index(drop=True)
