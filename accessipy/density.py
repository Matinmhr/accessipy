"""Number of services per 100,000 inhabitants in a region."""

import rasterio
from rasterio.mask import mask


def service_density(services, population_raster, region):
    """Return (number of services, population, services per 100,000 people).

    services:          GeoDataFrame of service points (e.g. emergency departments)
    population_raster: path to a raster where each cell holds a number of people
    region:            GeoDataFrame with the boundary of the study area
    """
    if services.crs is None or region.crs is None:
        raise ValueError("Both services and region need a CRS.")

    # Count only the services inside the region (the region is a closed system)
    services = services.to_crs(region.crs)
    n_services = int(services.within(region.union_all()).sum())

    # Sum the people of the raster cells inside the region (NoData excluded)
    with rasterio.open(population_raster) as src:
        band, _ = mask(src, region.to_crs(src.crs).geometry, crop=True, filled=False)
    population = float(band.sum())
    if population <= 0:
        raise ValueError("The region contains no population.")

    return n_services, population, n_services / population * 100_000
