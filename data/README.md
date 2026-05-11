# Data — `modis_country_yearly.csv`

Annual country-level means for vegetation (NDVI) and land surface temperature (LST), 2010–2023.

## Schema

| Column | Type | Description |
|---|---|---|
| `country` | string | Country name (matches Natural Earth 110m country polygons) |
| `year` | integer | Calendar year, 2010–2023 |
| `ndvi` | float | Mean annual NDVI (Normalized Difference Vegetation Index), range 0–1 |
| `lst_c` | float | Mean annual Land Surface Temperature in degrees Celsius |

## Source pipeline

The intended source pipeline is:

1. **NDVI** — NASA MODIS product `MOD13A1` (Terra, 16-day, 500m), aggregated to annual means.
2. **LST** — NASA MODIS product `MOD11C3` (monthly, 0.05° CMG), aggregated to annual means.
3. **Spatial aggregation** — Each country polygon from Natural Earth 110m is used as a mask over the gridded MODIS rasters, and the spatial mean is computed per year.
4. **Temporal aggregation** — Within each year, the mean is computed across all valid (cloud-free, quality-flag-passing) observations.

The relevant raw data is publicly available through NASA's [Worldview](https://worldview.earthdata.nasa.gov/) interface or the [GIBS REST API](https://wiki.earthdata.nasa.gov/display/GIBS/GIBS+API+for+Developers).

## Current build

This deployed prototype generates the CSV via `scripts/generate_data.py`. The script uses regional baseline values calibrated from published MODIS regional means and applies realistic annual trends (e.g. Amazon NDVI declining slightly, Sahel greening, high-latitude warming faster than tropics). A seeded LCG adds plausible year-to-year noise so each (country, year) pair is reproducible.

Replacing the simulated layer with real MODIS values is a CSV swap — the front end reads this file directly and does not need code changes.

## Regenerating

```bash
python scripts/generate_data.py
```
