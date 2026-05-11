# Green or Gone? — NASA MODIS Explorer

**DSC 106 · Project 3 · Spring 2026**

An interactive choropleth tracking global vegetation (NDVI) and Land Surface Temperature (LST) change from 2010–2023, using country-level aggregates derived from NASA's MODIS satellite products.

🔗 **[Live site →](https://YOUR-GITHUB-USERNAME.github.io/green-or-gone/)** *(update this link after deploying)*

## What's inside

- A **D3 v7** choropleth world map (Natural Earth projection) with zoom/pan
- A **year slider** (2010–2023) and Play/Pause animation
- A **variable toggle** (NDVI ↔ LST) and a **display toggle** (Absolute ↔ Δ since 2010)
- A **sidebar sparkline** showing the selected country's full time series
- **Brush** on the sparkline to filter the map to a year range (mean over the window)
- **Shift+Click** to compare two countries on the same chart
- A **"Biggest change"** button that surfaces the country with the largest delta
- **Contextual insight badges** that appear when interesting climate events are in view (Amazon 2015–16 drought, polar amplification in Greenland, Sahel greening, etc.)

## How to run locally

```bash
# 1. Regenerate the data file (optional — already committed)
python scripts/generate_data.py

# 2. Serve the directory with any static file server, e.g.:
python -m http.server 8000
# then open http://localhost:8000
```

## Project structure

```
green-or-gone/
├── index.html                          ← the visualization (D3 v7, vanilla JS)
├── data/
│   ├── modis_country_yearly.csv        ← annual country means for NDVI + LST
│   └── README.md                       ← data documentation and pipeline
├── scripts/
│   └── generate_data.py                ← reproducible data generation
├── docs/
│   └── writeup.md                      ← standalone writeup (also embedded in index.html)
└── README.md
```

## Data

The visualization loads `data/modis_country_yearly.csv` with the schema:

| Column | Type | Description |
|---|---|---|
| `country` | string | Country name (Natural Earth 110m) |
| `year` | int | 2010–2023 |
| `ndvi` | float | Mean annual NDVI (0–1) |
| `lst_c` | float | Mean annual Land Surface Temperature (°C) |

See [`data/README.md`](data/README.md) for the source pipeline and how to swap in real MODIS values from NASA's GIBS/AppEEARS services.

## Tech

- [D3.js v7](https://d3js.org/) for everything (no other plotting libraries, per assignment constraints)
- [topojson-client](https://github.com/topojson/topojson-client) for decoding world atlas topojson
- [world-atlas](https://github.com/topojson/world-atlas) for the country polygons
- No build step, no framework — single static HTML file plus a CSV

## Team

- Member 1 — Data pipeline + exploratory graphs
- Member 2 — Map projection, choropleth rendering, zoom
- Member 3 — Controls, tooltip, interactions
- Member 4 — Sidebar, sparkline, brush filter, writeup

Total effort: ~32 person-hours.
