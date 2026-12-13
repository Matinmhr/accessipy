import numpy as np
import rasterio
from rasterio.mask import mask
from shapely.geometry import mapping


def population_in_region(raster_path, region):
    """Sum the valid pixels of band 1 inside the region polygons.

    `region` must be a GeoDataFrame with a declared CRS.
    NoData, NaN and Inf pixels are not counted.
    """
    with rasterio.open(raster_path) as src:
        if region.crs is None or src.crs is None:
            raise ValueError("Both raster and region need a defined CRS.")

        # the vector mask must be in the same CRS as the raster
        region = region.to_crs(src.crs) if region.crs != src.crs else region
        shapes = [mapping(geom) for geom in region.geometry
                  if geom is not None and not geom.is_empty]
        if not shapes:
            raise ValueError("No valid polygon geometry was found.")

        # crop=true reduces the grid to the region's bounding rectangle
        clipped, _ = mask(src, shapes, crop=True, filled=False)

    # mask both declared nodata and any NaN/Inf values
    valid_pixels = np.ma.masked_invalid(clipped[0]).compressed()
    return float(np.sum(valid_pixels))


def service_density(services, raster_path, region):
    """Return (number of services, population, services per 100,000 people).

    Only the services inside the region are counted: the region is a
    closed system, as in the project proposal.
    """
    if services.crs is None:
        raise ValueError("The services layer needs a defined CRS.")

    # bring the services to the CRS of the region, then test each point
    services = services.to_crs(region.crs) if services.crs != region.crs else services
    polygon = region.geometry.union_all()
    n_services = int(services.geometry.within(polygon).sum())

    population = population_in_region(raster_path, region)
    if population == 0:
        raise ValueError("The region contains no population.")

    density = n_services / population * 100_000
    print(f"Services: {n_services}, population: {population:,.0f}, "
          f"density: {density:.2f} per 100,000")
    return n_services, population, density