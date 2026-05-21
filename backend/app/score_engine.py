import math

from backend.app.cbs_loader import get_value
from backend.app.factors.income import INCOME_PER_RESIDENT, normalize_income
from backend.app.factors.affordability import calculate_affordability_ratio


def to_float(value):
    if value is None:
        return None

    value = float(str(value).replace(",", "."))

    if math.isnan(value):
        return None

    return value


def calculate_municipality_scores(area_code, housing_value):
    income_value = get_value(area_code, INCOME_PER_RESIDENT)

    income = to_float(income_value)
    housing_value = to_float(housing_value)

    income_score = normalize_income(income)
    affordability_ratio = calculate_affordability_ratio(income, housing_value)

    return {
        "income": income,
        "housing_value": housing_value,
        "income_score": income_score,
        "affordability_ratio": affordability_ratio,
        "final_score": income_score
    }