from pathlib import Path


DEFAULT_IMAGE_FOODS = [
    {"food_name": "米饭", "amount_g": 150.0},
    {"food_name": "鸡蛋", "amount_g": 50.0},
    {"food_name": "青菜", "amount_g": 100.0},
]

NOODLE_IMAGE_FOODS = [
    {"food_name": "面条", "amount_g": 200.0},
    {"food_name": "鸡蛋", "amount_g": 50.0},
    {"food_name": "青菜", "amount_g": 80.0},
]

LIGHT_IMAGE_FOODS = [
    {"food_name": "沙拉", "amount_g": 180.0},
    {"food_name": "鸡胸肉", "amount_g": 100.0},
    {"food_name": "苹果", "amount_g": 120.0},
]


def mock_recognize_foods(image_name):
    name = Path(image_name).stem.lower()

    if any(keyword in name for keyword in ("noodle", "面", "mian")):
        return [item.copy() for item in NOODLE_IMAGE_FOODS]

    if any(keyword in name for keyword in ("salad", "light", "沙拉")):
        return [item.copy() for item in LIGHT_IMAGE_FOODS]

    return [item.copy() for item in DEFAULT_IMAGE_FOODS]
