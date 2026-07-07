SMART_CANTEEN_ORDER_INFO = {
    "canteen": "吉大南校基础园智慧餐厅",
    "meal_type": "午餐",
    "order_time": "2026/06/28 12:13",
    "total_price": 15.4,
    "item_count": 10,
}


def parse_smart_canteen_screenshot(uploaded_file):
    """Return structured order items for the MVP smart-canteen screenshot flow.

    Later this function can be replaced by OCR parsing or a school system API
    integration while keeping the rest of the product flow unchanged.
    """
    return [
        _order_item("炙然牛肉", "牛肉", 32, 3.83),
        _order_item("红烧鸡中翅", "鸡翅", 39, 3.50),
        _order_item("甜牛奶豆浆", "豆浆", 250, 2.50, original_amount="1份"),
        _order_item("玉米面锅贴", "锅贴", 64, 1.27),
        _order_item("素炒土豆丝", "土豆", 39, 0.27),
        _order_item("黑椒牛肉杏鲍菇", "牛肉杏鲍菇", 18, 0.79),
        _order_item("芹菜白玉菇", "芹菜白玉菇", 29, 0.63),
        _order_item("M黑米馒头", "黑米馒头", 53, 0.48),
        _order_item("贵妃鸡翅根", "鸡翅根", 36, 1.61),
        _order_item("白灼菠菜", "菠菜", 33, 0.52),
    ]


def _order_item(dish_name, standard_food_name, amount_g, price, original_amount=None):
    return {
        "dish_name": dish_name,
        "standard_food_name": standard_food_name,
        "food_name": standard_food_name,
        "amount_g": float(amount_g),
        "original_amount": original_amount,
        "price": float(price),
        "data_source": "智慧食堂截图",
    }
