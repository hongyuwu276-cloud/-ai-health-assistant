import json
from pathlib import Path

import pandas as pd


NUTRITION_DB_PATH = Path(__file__).resolve().parents[1] / "data" / "food_nutrition.json"


def load_nutrition_db(path=NUTRITION_DB_PATH):
    with open(path, "r", encoding="utf-8") as file:
        return pd.DataFrame(json.load(file))


def calculate_nutrition(food_items, nutrition_db=None):
    if nutrition_db is None:
        nutrition_db = load_nutrition_db()

    records = []
    totals = {
        "calories": 0.0,
        "protein": 0.0,
        "fat": 0.0,
        "carbs": 0.0,
    }

    for item in food_items:
        food_name = str(item.get("food_name", "")).strip()
        amount_g = _safe_float(item.get("amount_g"), 0)
        price = item.get("price")
        data_source = item.get("data_source", "")
        dish_name = item.get("dish_name", food_name)
        standard_food_name = item.get("standard_food_name", food_name)
        matched = nutrition_db[nutrition_db["food_name"] == food_name]

        if matched.empty:
            records.append(
                {
                    "food_name": food_name,
                    "dish_name": dish_name,
                    "standard_food_name": standard_food_name,
                    "amount_g": amount_g,
                    "price": price,
                    "data_source": data_source,
                    "calories": 0.0,
                    "protein": 0.0,
                    "fat": 0.0,
                    "carbs": 0.0,
                    "matched": False,
                }
            )
            continue

        row = matched.iloc[0]
        factor = amount_g / 100
        record = {
            "food_name": food_name,
            "dish_name": dish_name,
            "standard_food_name": standard_food_name,
            "amount_g": amount_g,
            "price": price,
            "data_source": data_source,
            "calories": float(row["calories_per_100g"]) * factor,
            "protein": float(row["protein_per_100g"]) * factor,
            "fat": float(row["fat_per_100g"]) * factor,
            "carbs": float(row["carbs_per_100g"]) * factor,
            "matched": True,
        }
        records.append(record)

        totals["calories"] += record["calories"]
        totals["protein"] += record["protein"]
        totals["fat"] += record["fat"]
        totals["carbs"] += record["carbs"]

    rounded_records = [_round_record(record) for record in records]
    rounded_totals = {key: round(value, 1) for key, value in totals.items()}
    return rounded_records, rounded_totals


def _safe_float(value, default):
    try:
        number = float(value)
    except (TypeError, ValueError):
        return default
    return max(number, 0)


def _round_record(record):
    rounded = record.copy()
    for key in ("amount_g", "calories", "protein", "fat", "carbs"):
        rounded[key] = round(float(rounded[key]), 1)
    return rounded
