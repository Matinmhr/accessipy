import geopandas as gpd
from accessipy.density import service_density

regioni = gpd.read_file("data/Reg01012026_WGS84.shp", encoding="utf-8")
ospedali = gpd.read_file("data/pronto_soccorso.gpkg")
popolazione = "data/ita_pop_2025_CN_100m_R2025A_v1.tif"

sardegna = regioni[regioni["DEN_REG"] == "Sardegna"]

n, abitanti, densita = service_density(ospedali, popolazione, sardegna)
print(f"{n} pronto soccorso, {abitanti:,.0f} abitanti, {densita:.2f} ogni 100.000")
