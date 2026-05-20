from pathlib import Path
import geopandas as gpd


BASE_DIR = Path(__file__).parent

GPKG_PATH = (
    BASE_DIR
    / "data"
    / "cbs"
    / "wijk_en_buurtkaart_2024"
    / "wijkbuurtkaart_2024_v1.gpkg"
)


def load_municipality_polygons():
    gdf = gpd.read_file(
        GPKG_PATH,
        layer="gemeenten"
    )

    gdf = gdf[gdf["gemeentecode"] != "GM0998"].copy()

    gdf = gdf.to_crs(epsg=4326)

    return gdf[[
        "gemeentecode",
        "gemeentenaam",
        "geometry"
    ]]


if __name__ == "__main__":
    data = load_municipality_polygons()

    print(data.head())
    print(data.crs)