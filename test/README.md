# Test images

Real Sentinel scenes cropped to `BBOX` (l'Horta Sud), one before and one after the DANA per sensor.

| File | Sensor | Bands | dtype | Source scene |
|---|---|---|---|---|
| `s2/2024-10-26.tif` | S2 L2A | B03, B08, SCL | uint16 | `S2A_MSIL2A_20241026T105131_R051_T30SYJ` (0.1% clouds in BBOX) |
| `s2/2024-11-10.tif` | S2 L2A | B03, B08, SCL | uint16 | `S2B_MSIL2A_20241110T105159_R051_T30SYJ` (4.5% clouds in BBOX) |
| `s1/2024-10-25.tif` | S1 IW RTC | VV | float32 | `S1A_IW_GRDH_1SDV_20241025T061016` (descending) |
| `s1/2024-11-01.tif` | S1 IW RTC | VV | float32 | `S1A_IW_GRDH_1SDV_20241101T060207` + `T060232` (descending) |

- Same grid for all files: EPSG:32630, 10 m, 1777 × 1938 px. S1 and S2 pixels line up.
- S2 B03/B08 are raw DN: reflectance = (DN − 1000) / 10000. SCL was resampled to 10 m (nearest). Nodata = 0.
- S1 VV is linear gamma0 (terrain corrected). dB = 10·log10(VV). Nodata = NaN.
- Downloaded from Microsoft Planetary Computer (`sentinel-2-l2a`, `sentinel-1-rtc`). Contains modified Copernicus Sentinel data 2024.
