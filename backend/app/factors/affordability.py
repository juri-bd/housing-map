import math


def calculate_affordability_ratio(income, housing_value):
    if income is None or housing_value is None:
        return None

    income = float(income)
    housing_value = float(housing_value)

    if math.isnan(income) or math.isnan(housing_value):
        return None

    if income <= 0:
        return None

    return housing_value / income