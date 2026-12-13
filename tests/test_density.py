"""Test service_density on a tiny raster whose answer is known by hand."""

import tempfile
import unittest
from pathlib import Path

import geopandas as gpd
import numpy as np
import rasterio
from rasterio.transform import from_origin
from shapely.geometry import Point, box

from accessipy.density import service_density


class TestServiceDensity(unittest.TestCase):
    def setUp(self):
        # 2 x 2 raster, cells of 100 m, 10,000 people in each cell (40,000 in total)
        self.temp = tempfile.TemporaryDirectory()
        self.raster = Path(self.temp.name) / "pop.tif"
        with rasterio.open(
            self.raster, "w", driver="GTiff", height=2, width=2, count=1,
            dtype="float32", crs="EPSG:32632",
            transform=from_origin(0, 200, 100, 100), nodata=-1,
        ) as dst:
            dst.write(np.full((2, 2), 10_000, dtype="float32"), 1)
        self.region = gpd.GeoDataFrame(geometry=[box(0, 0, 200, 200)], crs="EPSG:32632")

    def tearDown(self):
        self.temp.cleanup()

    def test_two_services_inside_one_outside(self):
        # 2 hospitals inside the region, 1 outside (must not be counted):
        # 2 / 40,000 * 100,000 = 5 services per 100,000 people
        services = gpd.GeoDataFrame(
            geometry=[Point(50, 50), Point(150, 150), Point(900, 900)],
            crs="EPSG:32632")
        n, population, density = service_density(services, self.raster, self.region)
        self.assertEqual(n, 2)
        self.assertEqual(population, 40_000)
        self.assertAlmostEqual(density, 5.0)


if __name__ == "__main__":
    unittest.main()
