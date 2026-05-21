from pathlib import Path
import math
import geopandas as gpd

from backend.app.cbs_loader import load_observations
from backend.app.factors.income import INCOME_PER_RESIDENT, normalize_income
from backend.app.factors.affordability import calculate_affordability_ratio
from backend.app.data.manual_income_overrides import MANUAL_INCOME_OVERRIDES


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


def to_float(value):
    if value is None:
        return None

    try:
        value = float(str(value).replace(",", "."))
    except ValueError:
        return None

    if math.isnan(value):
        return None

    if value < 0:
        return None

    return value


def build_income_lookup():
    observations = load_observations()

    income_rows = observations[
        observations["Measure"] == INCOME_PER_RESIDENT
    ]

    lookup = {}

    for _, row in income_rows.iterrows():
        area_code = row["WijkenEnBuurten"]
        income = to_float(row["Value"])
        lookup[area_code] = income

    for code, value in MANUAL_INCOME_OVERRIDES.items():
        if value is not None:
            lookup[code] = to_float(value)

    return lookup


income_lookup = build_income_lookup()

gdf = gpd.read_file(GPKG_PATH, layer="gemeenten")
gdf = gdf[gdf["gemeentecode"] != "GM0998"].copy()

gdf["income"] = gdf["gemeentecode"].map(income_lookup)
gdf["income_missing"] = gdf["income"].isna()

gdf["housing_value"] = gdf["gemiddelde_woningwaarde"].apply(to_float)
gdf["housing_value_missing"] = gdf["housing_value"].isna()

gdf["income_score"] = gdf["income"].apply(normalize_income)

gdf["affordability_ratio"] = gdf.apply(
    lambda row: calculate_affordability_ratio(
        row["income"],
        row["housing_value"]
    ),
    axis=1
)

ratio_min = gdf["affordability_ratio"].min()
ratio_max = gdf["affordability_ratio"].max()

gdf["affordability_score"] = (
    100
    * (ratio_max - gdf["affordability_ratio"])
    / (ratio_max - ratio_min)
)

gdf["final_score"] = (
    gdf["income_score"] * 0.5
    + gdf["affordability_score"] * 0.5
)

gdf["geometry"] = gdf.geometry.simplify(
    tolerance=10,
    preserve_topology=True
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
    "final_score",
]].head(20))

print("Final score min:", gdf["final_score"].min())
print("Final score max:", gdf["final_score"].max())
print("Missing final scores:", gdf["final_score"].isna().sum())
print("Affordability ratio min:", gdf["affordability_ratio"].min())
print("Affordability ratio max:", gdf["affordability_ratio"].max())
print("Missing affordability ratios:", gdf["affordability_ratio"].isna().sum())