from pathlib import Path
import json
import math

import geopandas as gpd
from shapely.geometry import Point


ROOT_DIR = Path(__file__).parents[1]

INPUT_PATH = (
    ROOT_DIR
    / "frontend"
    / "data"
    / "municipalities_2024.geojson"
)

OUTPUT_PATH = (
    ROOT_DIR
    / "frontend"
    / "data"
    / "score_grid_2024.json"
)

GRID_SIZE_METERS = 500


def clean_value(value):
    if value is None:
        return None

    try:
        value = float(value)
    except (ValueError, TypeError):
        return None

    if math.isnan(value):
        return None

    return value


gdf = gpd.read_file(INPUT_PATH)
gdf = gdf.to_crs(epsg=28992)

minx, miny, maxx, maxy = gdf.total_bounds

grid_points = []

x = minx

while x <= maxx:
    y = miny

    while y <= maxy:
        point = Point(x, y)

        match = gdf[gdf.geometry.contains(point)]

        if not match.empty:
            row = match.iloc[0]
            is_water_area = bool(row.get("is_water_area", False))

            if not is_water_area:
                grid_points.append({
                    "x": x,
                    "y": y,
                    "income_score": clean_value(row["income_score"]),
                    "affordability_score": clean_value(row["affordability_score"]),
                    "amenities_score": clean_value(row["amenities_score"]),
                    "final_score": clean_value(row["final_score"]),
                })

        y += GRID_SIZE_METERS

    x += GRID_SIZE_METERS


grid_gdf = gpd.GeoDataFrame(
    grid_points,
    geometry=[
        Point(point["x"], point["y"])
        for point in grid_points
    ],
    crs="EPSG:28992"
)

grid_gdf = grid_gdf.to_crs(epsg=4326)

output = []

for _, row in grid_gdf.iterrows():
    output.append({
        "lat": row.geometry.y,
        "lng": row.geometry.x,
        "income_score": clean_value(row["income_score"]),
        "affordability_score": clean_value(row["affordability_score"]),
        "amenities_score": clean_value(row["amenities_score"]),
        "final_score": clean_value(row["final_score"]),
    })

OUTPUT_PATH.parent.mkdir(parents=True, exist_ok=True)

with open(OUTPUT_PATH, "w", encoding="utf-8") as file:
    json.dump(output, file, allow_nan=False)

print(f"Exported {len(output)} grid points to {OUTPUT_PATH}")