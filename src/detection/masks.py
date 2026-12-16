from __future__ import annotations

import cv2
import numpy as np
from src.types import BoolArray, FloatArray, Sensor

def otsu_threshold(arr: FloatArray) -> float:
    vals = arr[~np.isnan(arr)]
    lo, hi = np.percentile(vals, [1, 99])
    vals = np.clip(vals, lo, hi)
    u8 = ((vals - lo) / (hi - lo) * 255).astype(np.uint8)
    t_u8, _ = cv2.threshold(u8.reshape(1, -1), 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)

    return float(lo + t_u8 / 255 * (hi - lo))


def water_mask(index_or_s1: FloatArray, sensor: Sensor = "S2") -> BoolArray:
    t = otsu_threshold(index_or_s1)
    # Diferenciamos S1 de S2 porque la primera ejecución de OTSU sobre S1 no determina correctamente el umbral.
    if sensor == "S2":
        mask = index_or_s1 > t
    else:
        #Repitiendo Otsu se saca el umbral correcto
        t = otsu_threshold(index_or_s1[index_or_s1 < t])
        mask = index_or_s1 < t

    m = mask.astype(np.uint8)
    k = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (3, 3))
    m = cv2.morphologyEx(m, cv2.MORPH_OPEN, k)
    m = cv2.morphologyEx(m, cv2.MORPH_CLOSE, k)
    return m.astype(bool)


def flood_mask(water_now: BoolArray, water_before: BoolArray) -> BoolArray:
    h = min(water_now.shape[0], water_before.shape[0])
    w = min(water_now.shape[1], water_before.shape[1])
    return water_now[:h, :w] & ~water_before[:h, :w]
