from pathlib import Path

import geopandas as gpd

from backend.app.cbs_loader import load_observations
from backend.app.scoring import (
    INCOME_PER_RESIDENT,
    WOZ_VALUE,
    MANUAL_INCOME_OVERRIDES,
    ScoreCalculator,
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


def build_measure_lookup(measure_code):
    observations = load_observations()

    rows = observations[
        observations["Measure"] == measure_code
    ]

    lookup = {}

    for _, row in rows.iterrows():
        area_code = row["WijkenEnBuurten"]
        value = ScoreCalculator.to_float(row["Value"])
        lookup[area_code] = value

    return lookup


income_lookup = build_measure_lookup(INCOME_PER_RESIDENT)

for code, value in MANUAL_INCOME_OVERRIDES.items():
    if value is not None:
        income_lookup[code] = ScoreCalculator.to_float(value)

woz_lookup = build_measure_lookup(WOZ_VALUE)

gdf = gpd.read_file(GPKG_PATH, layer="gemeenten")
gdf = gdf[gdf["gemeentecode"] != "GM0998"].copy()

gdf["income"] = gdf["gemeentecode"].map(income_lookup)
gdf["income_missing"] = gdf["income"].isna()

gdf["housing_value"] = gdf["gemeentecode"].map(woz_lookup)
gdf["housing_value_missing"] = gdf["housing_value"].isna()

gdf["income_score"] = gdf["income"].apply(
    ScoreCalculator.normalize_income
)

gdf["affordability_ratio"] = gdf.apply(
    lambda row: ScoreCalculator.calculate_affordability_ratio(
        row["income"],
        row["housing_value"],
    ),
    axis=1,
)

ratio_min = gdf["affordability_ratio"].min()
ratio_max = gdf["affordability_ratio"].max()

gdf["affordability_score"] = gdf["affordability_ratio"].apply(
    lambda value: ScoreCalculator.normalize_reversed(
        value,
        ratio_min,
        ratio_max,
    )
)

gdf["amenities_score"] = gdf.apply(
    ScoreCalculator.calculate_amenities_score,
    axis=1,
)

gdf["final_score"] = gdf.apply(
    ScoreCalculator.weighted_score,
    axis=1,
)

gdf["geometry"] = gdf.geometry.simplify(
    tolerance=10,
    preserve_topology=True,
)

gdf["is_water_area"] = gdf["water"] == "JA"

gdf = gdf.to_crs(epsg=4326)

gdf = gdf[
    [
        "gemeentecode",
        "gemeentenaam",
        "income",
        "income_missing",
        "housing_value",
        "housing_value_missing",
        "income_score",
        "affordability_ratio",
        "affordability_score",
        "amenities_score",
        "final_score",
        "geometry",
        "is_water_area",
    ]
]

gdf.to_file(EXPORT_PATH, driver="GeoJSON")

print(f"Exported to: {EXPORT_PATH}")

print("\nMissing income municipalities:")
print(gdf[gdf["income_missing"]][[
    "gemeentecode",
    "gemeentenaam",
]])

print("\nMissing housing value municipalities:")
print(gdf[gdf["housing_value_missing"]][[
    "gemeentecode",
    "gemeentenaam",
]])

print("\nPreview:")
print(gdf[[
    "gemeentecode",
    "gemeentenaam",
    "income",
    "housing_value",
    "income_score",
    "affordability_ratio",
    "affordability_score",
    "amenities_score",
    "final_score",
]].head(20))

print("Final score min:", gdf["final_score"].min())
print("Final score max:", gdf["final_score"].max())
print("Missing final scores:", gdf["final_score"].isna().sum())
print("Affordability ratio min:", gdf["affordability_ratio"].min())
print("Affordability ratio max:", gdf["affordability_ratio"].max())
print("Missing affordability ratios:", gdf["affordability_ratio"].isna().sum())