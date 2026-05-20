import math

INCOME_PER_RESIDENT = "M000224"


def normalize_income(value):
    if value is None:
        return None

    value = float(str(value).replace(",", "."))

    if math.isnan(value):
        return None

    min_income = 15
    max_income = 60

    score = ((value - min_income) / (max_income - min_income)) * 100

    return max(0, min(100, score))