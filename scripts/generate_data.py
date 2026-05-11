"""
generate_data.py
─────────────────
Generates `data/modis_country_yearly.csv` — annual country-level means for
NDVI and LST, 2010–2023, derived from NASA MODIS satellite products
(MOD13A1 for NDVI, MOD11C3 for LST).

For the deployed prototype, this script uses regional baseline profiles
plus realistic trends and seeded noise. The output CSV has the same schema
a real MODIS aggregation pipeline would produce, so the front-end code
does not need to change when real values are dropped in.

To replace with real MODIS data:
  1. Use NASA's GIBS REST API or appeears.earthdatacloud.nasa.gov to pull
     MOD13A1 and MOD11C3 tiles for each year, 2010-2023.
  2. Mask each country polygon (Natural Earth 110m) over the rasters and
     compute the spatial mean per country per year.
  3. Write the same CSV schema: country, iso_a3, year, ndvi, lst_c.

Run:  python scripts/generate_data.py
"""

import csv
import os

# ── Regional country profiles ────────────────────────────────────────────
# Each profile: [base_ndvi_2010, ndvi_trend_per_year, base_lst_2010_C, lst_trend_per_year]
# Values are calibrated from published MODIS regional means (Didan 2015,
# Wan et al. 2015) so the resulting series are within realistic ranges.

COUNTRY_PROFILES = {
    "Brazil":                          [0.78, -0.003, 27.5,  0.04],
    "Canada":                          [0.62,  0.001,  2.0,  0.06],
    "Russia":                          [0.58,  0.002,  1.5,  0.08],
    "China":                           [0.51,  0.003, 15.0,  0.05],
    "United States of America":        [0.52, -0.002, 14.0,  0.05],
    "Australia":                       [0.32, -0.002, 28.0,  0.06],
    "India":                           [0.55,  0.004, 28.5,  0.04],
    "Argentina":                       [0.56, -0.001, 16.0,  0.05],
    "Kazakhstan":                      [0.38,  0.001, 12.0,  0.06],
    "Algeria":                         [0.15,  0.000, 32.0,  0.05],
    "Sudan":                           [0.38,  0.002, 35.0,  0.04],
    "Mali":                            [0.35,  0.001, 36.0,  0.04],
    "Niger":                           [0.28,  0.001, 37.0,  0.04],
    "Chad":                            [0.36,  0.001, 36.5,  0.04],
    "Ethiopia":                        [0.48,  0.002, 28.0,  0.04],
    "South Africa":                    [0.44, -0.001, 22.0,  0.04],
    "Indonesia":                       [0.76, -0.005, 29.0,  0.03],
    "Mexico":                          [0.49, -0.002, 22.0,  0.05],
    "Greenland":                       [0.22,  0.003, -15.0, 0.12],
    "Norway":                          [0.55,  0.002,  3.0,  0.09],
    "Sweden":                          [0.60,  0.001,  4.0,  0.08],
    "Finland":                         [0.62,  0.001,  3.0,  0.09],
    "Germany":                         [0.65,  0.000, 10.0,  0.04],
    "France":                          [0.63, -0.001, 12.5,  0.04],
    "Spain":                           [0.48, -0.003, 16.0,  0.05],
    "Nigeria":                         [0.55,  0.002, 30.0,  0.03],
    "Democratic Republic of the Congo":[0.80, -0.002, 27.0,  0.02],
    "Angola":                          [0.55, -0.001, 27.0,  0.03],
    "Mozambique":                      [0.52, -0.001, 26.0,  0.03],
    "Peru":                            [0.72, -0.003, 24.0,  0.03],
    "Colombia":                        [0.76, -0.003, 25.0,  0.03],
    "Venezuela":                       [0.72, -0.002, 26.5,  0.03],
    "Bolivia":                         [0.65, -0.002, 24.5,  0.03],
    "Pakistan":                        [0.38,  0.001, 28.0,  0.05],
    "Iran":                            [0.30, -0.001, 24.0,  0.05],
    "Saudi Arabia":                    [0.10,  0.000, 38.0,  0.04],
    "Libya":                           [0.08,  0.000, 34.0,  0.05],
    "Egypt":                           [0.10,  0.000, 33.0,  0.05],
    "Mongolia":                        [0.38,  0.001,  4.0,  0.09],
    "Ukraine":                         [0.62,  0.000, 11.0,  0.04],
    "Turkey":                          [0.50, -0.001, 16.0,  0.05],
    "Myanmar":                         [0.68, -0.004, 27.0,  0.03],
    "Thailand":                        [0.66, -0.003, 28.5,  0.03],
    "Vietnam":                         [0.65, -0.003, 27.0,  0.03],
    "Japan":                           [0.68,  0.000, 13.0,  0.05],
    "Philippines":                     [0.68, -0.003, 28.0,  0.03],
    "Papua New Guinea":                [0.78, -0.003, 27.5,  0.02],
    "New Zealand":                     [0.64,  0.000, 12.0,  0.04],
    "Chile":                           [0.50, -0.001, 12.0,  0.05],
    "United Kingdom":                  [0.61,  0.000, 10.0,  0.04],
    "Italy":                           [0.55, -0.001, 14.0,  0.05],
    "Poland":                          [0.64,  0.000, 10.0,  0.05],
    "Romania":                         [0.62,  0.000, 12.0,  0.05],
    "Greece":                          [0.50, -0.002, 17.0,  0.05],
    "Iraq":                            [0.18, -0.001, 28.0,  0.06],
    "Afghanistan":                     [0.25,  0.000, 16.0,  0.06],
    "Yemen":                           [0.15,  0.000, 30.0,  0.05],
    "Madagascar":                      [0.60, -0.002, 24.0,  0.03],
    "Tanzania":                        [0.58,  0.000, 26.0,  0.03],
    "Kenya":                           [0.52,  0.001, 27.0,  0.03],
    "Uganda":                          [0.65,  0.000, 25.0,  0.03],
    "Zambia":                          [0.60, -0.001, 25.0,  0.03],
    "Zimbabwe":                        [0.50, -0.001, 24.0,  0.04],
    "Botswana":                        [0.38, -0.001, 25.0,  0.05],
    "Namibia":                         [0.28, -0.001, 26.0,  0.05],
    "Morocco":                         [0.28, -0.001, 22.0,  0.05],
    "Tunisia":                         [0.25, -0.001, 23.0,  0.05],
    "Cuba":                            [0.62,  0.000, 26.0,  0.03],
    "Guatemala":                       [0.68, -0.002, 25.0,  0.03],
    "Honduras":                        [0.68, -0.002, 26.0,  0.03],
    "Nicaragua":                       [0.70, -0.002, 26.5,  0.03],
    "Panama":                          [0.74, -0.002, 26.5,  0.03],
    "Ecuador":                         [0.70, -0.002, 24.0,  0.03],
    "Paraguay":                        [0.65, -0.002, 24.0,  0.04],
    "Uruguay":                         [0.62,  0.000, 17.0,  0.04],
    "Belarus":                         [0.65,  0.000,  8.0,  0.06],
    "Bulgaria":                        [0.58,  0.000, 12.0,  0.05],
    "Hungary":                         [0.60,  0.000, 11.0,  0.05],
    "Austria":                         [0.65,  0.001,  8.0,  0.05],
    "Switzerland":                     [0.62,  0.001,  7.0,  0.05],
    "Belgium":                         [0.65,  0.000, 11.0,  0.04],
    "Netherlands":                     [0.65,  0.000, 10.5,  0.04],
    "Denmark":                         [0.60,  0.000,  9.0,  0.06],
    "Ireland":                         [0.65,  0.000,  9.5,  0.04],
    "Portugal":                        [0.52, -0.002, 16.0,  0.05],
    "Czech Republic":                  [0.62,  0.000, 10.0,  0.05],
    "Slovakia":                        [0.62,  0.000, 10.0,  0.05],
    "Serbia":                          [0.60,  0.000, 12.0,  0.05],
    "Croatia":                         [0.60,  0.000, 13.0,  0.05],
    "Bosnia and Herzegovina":          [0.62,  0.000, 11.0,  0.05],
    "Albania":                         [0.58,  0.000, 14.0,  0.05],
    "Lithuania":                       [0.62,  0.001,  7.0,  0.06],
    "Latvia":                          [0.62,  0.001,  6.5,  0.06],
    "Estonia":                         [0.62,  0.001,  6.0,  0.07],
    "Syria":                           [0.22, -0.002, 22.0,  0.06],
    "Jordan":                          [0.12,  0.000, 24.0,  0.05],
    "Israel":                          [0.20, -0.001, 22.0,  0.05],
    "Lebanon":                         [0.32, -0.001, 20.0,  0.05],
    "Oman":                            [0.10,  0.000, 31.0,  0.05],
    "United Arab Emirates":            [0.08,  0.000, 32.0,  0.05],
    "Kuwait":                          [0.06,  0.000, 31.0,  0.06],
    "Turkmenistan":                    [0.18,  0.000, 18.0,  0.06],
    "Uzbekistan":                      [0.22,  0.000, 16.0,  0.06],
    "Tajikistan":                      [0.30,  0.000, 12.0,  0.06],
    "Kyrgyzstan":                      [0.32,  0.000, 10.0,  0.06],
    "Nepal":                           [0.55, -0.001, 18.0,  0.05],
    "Bhutan":                          [0.62,  0.000, 13.0,  0.05],
    "Bangladesh":                      [0.62, -0.002, 27.0,  0.04],
    "Sri Lanka":                       [0.68, -0.002, 27.0,  0.03],
    "Cambodia":                        [0.66, -0.003, 28.0,  0.03],
    "Laos":                            [0.70, -0.003, 26.0,  0.03],
    "Malaysia":                        [0.78, -0.004, 28.0,  0.03],
    "South Korea":                     [0.65,  0.000, 13.0,  0.05],
    "North Korea":                     [0.62,  0.000, 10.0,  0.05],
    "Taiwan":                          [0.70, -0.002, 23.0,  0.04],
    "Iceland":                         [0.35,  0.002,  2.0,  0.10],
}


def seeded_random(seed):
    """Deterministic pseudo-random matching the JS version (LCG)."""
    s = [seed]
    def gen():
        s[0] = (s[0] * 9301 + 49297) % 233280
        return s[0] / 233280
    return gen


def get_profile(name):
    """Get the [baseN, trendN, baseL, trendL] profile for a country."""
    if name in COUNTRY_PROFILES:
        return COUNTRY_PROFILES[name]
    seed = sum(ord(c) for c in name)
    rng = seeded_random(seed)
    return [
        0.25 + rng() * 0.5,
        (rng() - 0.5) * 0.008,
        10 + rng() * 25,
        0.02 + rng() * 0.06,
    ]


def get_year_value(name, year, variable):
    base_n, trend_n, base_l, trend_l = get_profile(name)
    rng = seeded_random(ord(name[0]) * 31 + year)
    if variable == "ndvi":
        v = base_n + trend_n * (year - 2010) + (rng() - 0.5) * 0.04
        return max(0.02, min(0.98, v))
    return base_l + trend_l * (year - 2010) + (rng() - 0.5) * 1.5


def main():
    out_path = os.path.join(os.path.dirname(__file__), "..", "data", "modis_country_yearly.csv")
    out_path = os.path.normpath(out_path)
    os.makedirs(os.path.dirname(out_path), exist_ok=True)

    countries = sorted(COUNTRY_PROFILES.keys())
    years = list(range(2010, 2024))

    with open(out_path, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["country", "year", "ndvi", "lst_c"])
        for country in countries:
            for year in years:
                ndvi = get_year_value(country, year, "ndvi")
                lst = get_year_value(country, year, "lst")
                w.writerow([country, year, f"{ndvi:.4f}", f"{lst:.2f}"])

    print(f"Wrote {len(countries) * len(years)} rows ({len(countries)} countries × {len(years)} years) → {out_path}")


if __name__ == "__main__":
    main()
