from pathlib import Path
import geopandas as gpd

ROOT_DIR = Path(__file__).parents[2]

GPKG_PATH = (
    ROOT_DIR
    / "backend"
    / "app"
    / "data"
    / "cbs"
    / "wijk_en_buurtkaart_2024"
    / "wijkbuurtkaart_2024_v1.gpkg"
)

gdf = gpd.read_file(GPKG_PATH, layer="gemeenten")

for column in sorted(gdf.columns):
    print(column)