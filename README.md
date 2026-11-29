# accessipy

Measure how much of a population lives within X km or X minutes of a facility,
by straight-line and by road distance. Case study: hospitals in Sardinia.

> Work in progress. The sections below are filled in as the library is built.

## Installation

```bash
git clone https://github.com/Matinmhr/accessipy.git
cd accessipy
conda env create -f environment.yml
conda activate accessipy
pip install -e .
```

## Data

Large data is not in the repository. Put it in `data/` (ignored by Git).

| Input | Source | Licence |
|---|---|---|
| Population (100 m grid, 2025) | GHSL GHS-POP, tile R5_C19 (JRC, Copernicus) | CC BY 4.0 |
| Province boundaries (1 Jan 2026) | ISTAT administrative boundaries | CC BY 4.0 |
| Hospitals, roads, region boundary | OpenStreetMap via OSMnx | ODbL |
| Hospital list for cross-checking (2023) | Ministry of Health, "Posti letto per stabilimento ospedaliero e disciplina" | IODL 2.0 |

OSM data download date: _to fill in_.

## Repository structure

```
accessipy/      the library (importable package)
tests/          unit tests and tiny synthetic test data
examples/       sardinia_hospitals.ipynb
data/           large real data, not committed
outputs/        generated maps and tables, not committed
```

## Running the tests

```bash
python -m unittest -v
```

## License

MIT, see [LICENSE](LICENSE).
