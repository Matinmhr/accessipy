# accessipy

A small library that measures how many people live far from the nearest
emergency department in an Italian region. It uses only the libraries from
Practice 6: `geopandas`, `rasterio`, `numpy`, `shapely` (plus `pathlib` and
`unittest`).

Inputs (in `../Data`): the regional boundaries `Reg01012026_WGS84.shp`, the
emergency departments `pronto_soccorso.gpkg`, and a one-band population raster
whose cell values are the number of people in each cell.

## Functions

- `load_region(region_name)` — the chosen region in its UTM CRS (metres).
- `load_services(region)` — emergency departments inside the region,
  without duplicates at the same location.
- `load_population(raster_path, region)` — clips the raster to the region and
  returns one point per populated cell.
- `nearest_service(population, services)` — adds the nearest service and its
  straight-line distance (`distance_m`) to each cell.
- `prepare_data(region_name, raster_path)` — runs the four steps above and
  returns a dictionary with `region`, `services` and `population`.
- `coverage(data, threshold_km)` — people farther than the threshold.

Distances are straight lines, so `coverage` multiplies them by a correction
factor of 1.0 and 1.5 to give a minimum and a maximum estimate.

## Run

Edit the settings at the top of `run_analysis.py`, then run in the `accessipy`
environment:

```powershell
python run_analysis.py
```

It prints the results and writes `coverage.csv`, `services.gpkg` and
`population_cells.gpkg` to `outputs/`.

## Tests

```powershell
python -m unittest -v tests.test_accessipy
```
