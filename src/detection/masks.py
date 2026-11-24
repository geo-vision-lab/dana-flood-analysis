from __future__ import annotations

from src.types import BoolArray, FloatArray, Sensor


# Función water_mask - Requiere NDWI o VV en dB y el sensor.
# Operación: Otsu + apertura/cierre OpenCV; S2 agua > umbral, S1 agua < umbral.
def water_mask(index_or_s1: FloatArray, sensor: Sensor = "S2") -> BoolArray:
    raise NotImplementedError


# Función flood_mask - Requiere máscaras de agua actual y previa.
# Operación: water_now AND NOT water_before.
def flood_mask(water_now: BoolArray, water_before: BoolArray) -> BoolArray:
    raise NotImplementedError
