import tempfile
import unittest
from pathlib import Path

import geopandas as gpd
import numpy as np
import rasterio
from rasterio.transform import from_origin
from shapely.geometry import Point, box

from accessipy.density import population_in_region, service_density


class TestServiceDensity(unittest.TestCase):

    def setUp(self):
        # create a tiny raster with 1...15 people and one missing (-9999) pixel
        self.temp = tempfile.TemporaryDirectory()
        self.directory = Path(self.temp.name)
        self.raster_path = self.directory / "known_population.tif"
        values = np.arange(1, 17, dtype="float32").reshape(4, 4)
        values[-1, -1] = -9999.0
        with rasterio.open(
            self.raster_path, "w", driver="GTiff", height=4, width=4,
            count=1, dtype="float32", crs="EPSG:4326",
            transform=from_origin(0, 4, 1, 1), nodata=-9999.0,
        ) as dst:
            dst.write(values, 1)


        self.region = gpd.GeoDataFrame(geometry=[box(0, 0, 4, 4)], crs="EPSG:4326")

        self.small_region = gpd.GeoDataFrame(geometry=[box(0, 2, 2, 4)], crs="EPSG:4326")

    def tearDown(self):
        self.temp.cleanup()

    def test_population_ignores_nodata(self):
        self.assertEqual(population_in_region(self.raster_path, self.region), 120)

    def test_population_of_small_region(self):
        self.assertEqual(population_in_region(self.raster_path, self.small_region), 14)

    def test_services_outside_are_not_counted(self):
        # 2 services inside the small region, 1 outside it
        services = gpd.GeoDataFrame(
            geometry=[Point(0.5, 3.5), Point(1.5, 2.5), Point(3.5, 0.5)],
            crs="EPSG:4326")
        n, population, density = service_density(
            services, self.raster_path, self.small_region)
        self.assertEqual(n, 2)
        self.assertEqual(population, 14)
        self.assertAlmostEqual(density, 2 / 14 * 100_000, places=5)

    def test_services_in_another_crs(self):
        # same services in EPSG:3857
        services = gpd.GeoDataFrame(
            geometry=[Point(0.5, 3.5), Point(1.5, 2.5), Point(3.5, 0.5)],
            crs="EPSG:4326").to_crs("EPSG:3857")
        n, _, _ = service_density(services, self.raster_path, self.small_region)
        self.assertEqual(n, 2)


if __name__ == "__main__":
    unittest.main()