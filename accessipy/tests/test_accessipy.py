import sys
import tempfile
import unittest
from pathlib import Path

import geopandas as gpd
import numpy as np
import rasterio
from rasterio.transform import from_origin
from shapely.geometry import Point, box

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from accessipy import (
    coverage,
    load_population,
    load_region,
    load_services,
    nearest_service,
)

CRS = "EPSG:32632"


class TestAccessipy(unittest.TestCase):
    def setUp(self):
        # temporary folder for the test files
        self.temp = tempfile.TemporaryDirectory()
        self.directory = Path(self.temp.name)

        # A 100 m x 100 m region with one service on each side.
        # Cells: 10 people 10 m from West, 20 people 30 m from West,
        # 30 people 10 m from East. Total = 60 people.
        self.region = gpd.GeoDataFrame(geometry=[box(0, 0, 100, 100)], crs=CRS)
        self.services = gpd.GeoDataFrame(
            {"service_id": ["west", "east"], "service_name": ["West", "East"]},
            geometry=[Point(10, 50), Point(90, 50)],
            crs=CRS,
        )
        population = gpd.GeoDataFrame(
            {"population": [10, 20, 30]},
            geometry=[Point(20, 50), Point(40, 50), Point(80, 50)],
            crs=CRS,
        )
        self.data = {
            "region": self.region,
            "services": self.services,
            "population": nearest_service(population, self.services),
        }

    def tearDown(self):
        self.temp.cleanup()

    def test_load_region(self):
        # two regions in WGS84, we ask for one with different capital letters
        regions = gpd.GeoDataFrame(
            {"DEN_REG": ["Lombardia", "Piemonte"]},
            geometry=[box(9, 45, 10, 46), box(7, 45, 8, 46)],
            crs="EPSG:4326",
        )
        regions.to_file(self.directory / "Reg01012026_WGS84.shp")
        region = load_region("lombardia", self.directory)
        self.assertEqual(len(region), 1)
        self.assertEqual(region.crs.to_epsg(), 32632)  # UTM zone 32N, in metres
        with self.assertRaises(ValueError):
            load_region("Atlantis", self.directory)

    def test_load_services(self):
        # one service inside, one duplicate of it, one outside the region
        services = gpd.GeoDataFrame(
            {
                "id_stabilimento": [1, 2, 3],
                "denominazione": ["Inside", "Same place", "Outside"],
            },
            geometry=[Point(50, 50), Point(50, 50), Point(500, 500)],
            crs=CRS,
        )
        services.to_file(self.directory / "pronto_soccorso.gpkg", driver="GPKG")
        found = load_services(self.region, self.directory)
        self.assertEqual(found["service_name"].tolist(), ["Inside"])
        self.assertEqual(found["service_id"].tolist(), ["1"])

    def test_load_population_from_raster(self):
        # 2 x 2 raster of 10 m cells: 1, 2 / 3, nodata
        path = self.directory / "pop.tif"
        values = np.array([[1, 2], [3, -1]], dtype="float32")
        with rasterio.open(
            path, "w", driver="GTiff", height=2, width=2, count=1,
            dtype="float32", crs=CRS, transform=from_origin(0, 20, 10, 10),
            nodata=-1,
        ) as dst:
            dst.write(values, 1)
        region = gpd.GeoDataFrame(geometry=[box(0, 0, 20, 20)], crs=CRS)
        population = load_population(path, region)
        self.assertEqual(sorted(population["population"].tolist()), [1, 2, 3])

    def test_nearest_service(self):
        population = self.data["population"]
        self.assertEqual(population["service_id"].tolist(), ["west", "west", "east"])
        self.assertEqual(population["distance_m"].tolist(), [10, 30, 10])

    def test_coverage_min_and_max(self):
        # 14 m threshold: only the 30 m cell is outside with factor 1.0,
        # all cells are outside with factor 1.5 (10 m x 1.5 = 15 m).
        result = coverage(self.data, 0.014)
        self.assertEqual(result["total_population"], 60)
        self.assertEqual(result["outside_population_min"], 20)
        self.assertEqual(result["outside_population_max"], 60)
        self.assertAlmostEqual(result["outside_percent_min"], 100 * 20 / 60)

    def test_coverage_rejects_bad_threshold(self):
        with self.assertRaises(ValueError):
            coverage(self.data, 0)


if __name__ == "__main__":
    unittest.main()
