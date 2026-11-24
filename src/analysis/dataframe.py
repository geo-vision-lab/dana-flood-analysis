from __future__ import annotations

from datetime import date

import pandas as pd

from src.types import DateMasks


# Función build_dataframe - Requiere máscaras por fecha.
# Operación: una fila por fecha: fecha, sensor, ha_agua, ha_inundadas, pct_nubes.
def build_dataframe(masks_by_date: dict[date, DateMasks]) -> pd.DataFrame:
    raise NotImplementedError
