from __future__ import annotations

from typing import Literal, TypedDict

import numpy as np
from numpy.typing import NDArray

FloatArray = NDArray[np.float32]
BoolArray = NDArray[np.bool_]
Sensor = Literal["S1", "S2"]


class DateMasks(TypedDict):
    sensor: Sensor
    water: BoolArray
    flood: BoolArray
    clouds: BoolArray | None
