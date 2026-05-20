from pathlib import Path
import geopandas as gpd

from backend.app.cbs_loader import get_value
from backend.app.factors.income import (
    INCOME_PER_RESIDENT,
    normalize_income
)

ROOT_DIR = Path(__file__).parents[1]

GPKG_PATH = (
    ROOT_DIR
    / "backend"
    / "app"
    / "data"
    / "cbs"
    / "wijk_en_buurtkaart_2024"
    / "wijkbuurtkaart_2024_v1.gpkg"
)

EXPORT_PATH = (
    ROOT_DIR
    / "frontend"
    / "data"
    / "municipalities_2024.geojson"
)

EXPORT_PATH.parent.mkdir(parents=True, exist_ok=True)

# Load municipality geometry
gdf = gpd.read_file(
    GPKG_PATH,
    layer="gemeenten"
)

# Remove buitenland
gdf = gdf[
    gdf["gemeentecode"] != "GM0998"
].copy()

# Load income values from CBS StatLine
gdf["income"] = gdf["gemeentecode"].apply(
    lambda code: get_value(code, INCOME_PER_RESIDENT)
)

# Convert "35,6" -> 35.6
gdf["income"] = gdf["income"].apply(
    lambda v: float(str(v).replace(",", "."))
    if v is not None else None
)

# Create normalized score
gdf["income_score"] = gdf["income"].apply(
    normalize_income
)

# Simplify geometry for browser performance
gdf["geometry"] = gdf.geometry.simplify(
    tolerance=25,
    preserve_topology=True
)

# Convert Dutch CRS -> standard web map CRS
gdf = gdf.to_crs(epsg=4326)

# Keep only needed columns
gdf = gdf[
    [
        "gemeentecode",
        "gemeentenaam",
        "income",
        "income_score",
        "geometry",
    ]
]

# Export optimized GeoJSON
gdf.to_file(
    EXPORT_PATH,
    driver="GeoJSON"
)

print(f"Exported to: {EXPORT_PATH}")

print(gdf[[
    "gemeentecode",
    "gemeentenaam",
    "income",
    "income_score"
]].head(20))

print("Score min:", gdf["income_score"].min())
print("Score max:", gdf["income_score"].max())
print("Missing scores:", gdf["income_score"].isna().sum())