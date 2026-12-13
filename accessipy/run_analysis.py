from pathlib import Path

from accessipy import coverage, prepare_data

# Settings
REGION = "Lombardia"
POPULATION_PATH = Path(__file__).resolve().parent.parent / "Data" / "pop_clipped.tif"
THRESHOLD_KM = 20
OUTPUT_DIR = Path("outputs")

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

# load the region,services and the population with their nearest service
data = prepare_data(REGION, POPULATION_PATH)
print("Services:", len(data["services"]))
print("Population cells:", len(data["population"]))

# population bigger than the threshold from an emergency department
result = coverage(data, THRESHOLD_KM)
print("Coverage:", result)

# save the coverage result as a csv file 
with open(OUTPUT_DIR / "coverage.csv", "w", encoding="utf-8") as f:
    f.write(",".join(result.keys()) + "\n")
    f.write(",".join(str(value) for value in result.values()) + "\n")

# save the layers
data["services"].to_file(OUTPUT_DIR / "services.gpkg", driver="GPKG")
data["population"].to_file(OUTPUT_DIR / "population_cells.gpkg", driver="GPKG")
print("Results saved in", OUTPUT_DIR.resolve())
