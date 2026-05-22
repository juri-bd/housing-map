import math


INCOME_PER_RESIDENT = "M000224"
WOZ_VALUE = "M001642"


MANUAL_INCOME_OVERRIDES = {
    "GM0088": 35.1,  # Schiermonnikoog
    "GM0096": 32.1,  # Vlieland
    "GM0277": 51.0,  # Rozendaal
}


DEFAULT_WEIGHTS = {
    "income_score": 0.25,
    "affordability_score": 0.45,
    "amenities_score": 0.30,
}


AMENITY_COLUMNS = [
    {
        "column": "grote_supermarkt_gemiddelde_afstand_in_km",
        "weight": 0.40,
        "worst": 5.0,
    },
    {
        "column": "huisartsenpraktijk_gemiddelde_afstand_in_km",
        "weight": 0.25,
        "worst": 5.0,
    },
    {
        "column": "apotheek_gemiddelde_afstand_in_km",
        "weight": 0.20,
        "worst": 5.0,
    },
    {
        "column": "basisonderwijs_gemiddelde_afstand_in_km",
        "weight": 0.15,
        "worst": 5.0,
    },
]


class ScoreCalculator:
    @staticmethod
    def to_float(value):
        if value is None:
            return None

        try:
            value = float(str(value).replace(",", "."))
        except (ValueError, TypeError):
            return None

        if math.isnan(value):
            return None

        if value < 0:
            return None

        return value

    @staticmethod
    def normalize_income(value):
        value = ScoreCalculator.to_float(value)

        if value is None:
            return None

        min_income = 15
        max_income = 60

        score = ((value - min_income) / (max_income - min_income)) * 100

        return max(0, min(100, score))

    @staticmethod
    def calculate_affordability_ratio(income, housing_value):
        income = ScoreCalculator.to_float(income)
        housing_value = ScoreCalculator.to_float(housing_value)

        if income is None or housing_value is None:
            return None

        if income <= 0:
            return None

        return housing_value / income

    @staticmethod
    def normalize_reversed(value, min_value, max_value):
        value = ScoreCalculator.to_float(value)

        if value is None:
            return None

        if max_value == min_value:
            return None

        score = 100 * (max_value - value) / (max_value - min_value)

        return max(0, min(100, score))

    @staticmethod
    def normalize_distance(value, best=0.0, worst=5.0):
        value = ScoreCalculator.to_float(value)

        if value is None:
            return None

        score = 100 - ((value - best) / (worst - best)) * 100

        return max(0, min(100, score))

    @staticmethod
    def calculate_amenities_score(row):
        total = 0
        total_weight = 0

        for amenity in AMENITY_COLUMNS:
            score = ScoreCalculator.normalize_distance(
                row[amenity["column"]],
                best=0.0,
                worst=amenity["worst"],
            )

            if score is not None:
                total += score * amenity["weight"]
                total_weight += amenity["weight"]

        if total_weight == 0:
            return None

        return total / total_weight

    @staticmethod
    def weighted_score(row, weights=None):
        if weights is None:
            weights = DEFAULT_WEIGHTS

        total = 0
        total_weight = 0

        for column, weight in weights.items():
            value = ScoreCalculator.to_float(row[column])

            if value is not None:
                total += value * weight
                total_weight += weight

        if total_weight == 0:
            return None

        return total / total_weight

    @staticmethod
    def clean_json_value(value):
        return ScoreCalculator.to_float(value)