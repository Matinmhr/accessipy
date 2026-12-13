from pathlib import Path

import numpy as np
import geopandas as gpd
import rasterio
from rasterio.mask import mask
from shapely.geometry import mapping, MultiPoint
from shapely.ops import voronoi_diagram

DATA_DIR = Path(__file__).resolve().parent.parent / "Data"


def load_region(region_name, data_dir=DATA_DIR):
    # read the regional boundaries
    regions = gpd.read_file(Path(data_dir) / "Reg01012026_WGS84.shp")
    region = regions[regions["DEN_REG"].str.lower() == region_name.lower()]
    if region.empty:
        raise ValueError(f"Region not found: {region_name}")
    # Distances in metres, using the local utm zone(make sure the crs is set)
    region = region.to_crs(region.estimate_utm_crs()).reset_index(drop=True)
    return region


def load_services(region, data_dir=DATA_DIR):
    # read the emergency departments
    services = gpd.read_file(Path(data_dir) / "pronto_soccorso.gpkg")
    if services.crs is None:
        raise ValueError("The service file has no CRS.")
    #match to the region crs
    services = services.to_crs(region.crs)
    #services inside the region or on boundary
    services = services[services.within(region.union_all())].copy()
    if services.empty:
        raise ValueError("No emergency departments found in this region.")

    services["service_id"] = services["id_stabilimento"].astype(str)
    services["service_name"] = services["denominazione"].astype(str)
    # two services at the same location count as one(duplicate)
    services = services.drop_duplicates("geometry")
    services = services[["service_id", "service_name", "geometry"]].reset_index(drop=True)
    return services


def load_population(raster_path, region):
   # clip the population raster to the region
    with rasterio.open(raster_path) as src:
        if src.crs is None:
            raise ValueError("The population raster has no CRS.")
        # the vector mask must be in the same crs as the raster.
        shapes = [mapping(geom) for geom in region.to_crs(src.crs).geometry]
        clipped, transform = mask(src, shapes, crop=True, filled=False)# filled=False to keep the nodata values as masked
        raster_crs = src.crs

    band = clipped[0].filled(0) #filling masked values with 0
    rows, cols = np.nonzero(band > 0) #because we only want cells with population > 0
    if len(rows) == 0:
        raise ValueError("The population raster has no people in this region.")

    # cell centre become points that carry the cell population.
    xs, ys = rasterio.transform.xy(transform, rows, cols)
    population = gpd.GeoDataFrame({"population": band[rows, cols]},geometry=gpd.points_from_xy(xs, ys),crs=raster_crs)
    return population.to_crs(region.crs)


def nearest_service(population, services):
    #add the nearest service
    joined = gpd.sjoin_nearest(population, services[["service_id", "geometry"]], distance_col="distance_m")
    # a cell at equal distance from two services appears twice,keeping one
    joined = joined[~joined.index.duplicated()].drop(columns="index_right")
    return joined



def prepare_data(region_name, population_path, data_dir=DATA_DIR):
    region = load_region(region_name, data_dir)
    services = load_services(region, data_dir)
    population = load_population(population_path, region)
    population = nearest_service(population, services)
    return {"region": region, "services": services, "population": population}


def coverage(data, threshold_km, factors=(1.0, 1.5)):
    # factors to account for longer travel distances
    if threshold_km <= 0:
        raise ValueError("threshold_km must be greater than zero.")
    people = data["population"]["population"].to_numpy()
    distance_km = data["population"]["distance_m"].to_numpy() / 1000 # convert to km
    total = people.sum()
    result = {"threshold_km": threshold_km, "total_population": float(total)}
    for name, factor in zip(["min", "max"], factors):
        outside = people[distance_km * factor > threshold_km].sum()
        result[f"outside_population_{name}"] = float(outside)
        result[f"outside_percent_{name}"] = float(100 * outside / total)
    return result