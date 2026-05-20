from pathlib import Path
import pandas as pd


BASE_DIR = Path(__file__).parent
CBS_DIR = BASE_DIR / "data" / "cbs" / "kerncijfers_wijken_buurten_2024"


def read_cbs_csv(filename: str) -> pd.DataFrame:
    return pd.read_csv(CBS_DIR / filename, sep=";")


def load_observations() -> pd.DataFrame:
    return read_cbs_csv("Observations.csv")


def load_areas() -> pd.DataFrame:
    return read_cbs_csv("WijkenEnBuurtenCodes.csv")


def load_measures() -> pd.DataFrame:
    return read_cbs_csv("MeasureCodes.csv")


def show_dataset_summary():
    observations = load_observations()
    areas = load_areas()
    measures = load_measures()

    print("\nOBSERVATIONS")
    print(observations.head())
    print(observations.columns)

    print("\nAREAS")
    print(areas.head())
    print(areas.columns)

    print("\nMEASURES")
    print(measures.head())
    print(measures.columns)

    buurten = areas[areas["Identifier"].str.startswith("BU", na=False)]

    print("\nNUMBER OF NEIGHBORHOODS:")
    print(len(buurten))

    print("\nFIRST 10 NEIGHBORHOODS:")
    print(buurten[["Identifier", "Title", "Description"]].head(10))


def search_measures(keyword):
    measures = load_measures()

    results = measures[
        measures["Title"].str.contains(keyword, case=False, na=False)
    ]

    print(results[[
        "Identifier",
        "Title",
        "Unit"
    ]].head(50))


def get_value(area_code, measure_code):
    observations = load_observations()

    row = observations[
        (observations["WijkenEnBuurten"] == area_code) &
        (observations["Measure"] == measure_code)
    ]

    if row.empty:
        return None

    return row.iloc[0]["Value"]


def load_municipalities():
    areas = load_areas()

    municipalities = areas[
        areas["Identifier"].str.startswith("GM", na=False)
    ]

    return municipalities[["Identifier", "Title"]]


if __name__ == "__main__":
    value = get_value("BU16800000", "M000224")
    print(value)