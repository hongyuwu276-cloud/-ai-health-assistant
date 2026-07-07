DEMO_MEAL_IMAGE_TEXT = "晚餐：米饭、西兰花炒肉、可乐鸡翅"


def parse_meal_image(uploaded_file=None, use_demo_sample=False):
    """Return structured meal items for the MVP meal-image flow.

    Later this function can be replaced by a real multimodal image recognition
    model while keeping the downstream nutrition and feedback flow unchanged.
    """
    if not use_demo_sample:
        return []

    return [
        {
            "dish_name": "米饭",
            "standard_food_name": "米饭",
            "food_name": "米饭",
            "amount_g": 150.0,
            "price": None,
            "data_source": "示例餐食图片",
        },
        {
            "dish_name": "西兰花炒肉",
            "standard_food_name": "西兰花炒肉",
            "food_name": "西兰花炒肉",
            "amount_g": 220.0,
            "price": None,
            "data_source": "示例餐食图片",
        },
        {
            "dish_name": "可乐鸡翅",
            "standard_food_name": "可乐鸡翅",
            "food_name": "可乐鸡翅",
            "amount_g": 180.0,
            "price": None,
            "data_source": "示例餐食图片",
        },
    ]
