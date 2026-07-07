import json
import re
from pathlib import Path


ALIAS_PATH = Path(__file__).resolve().parents[1] / "data" / "food_aliases.json"

FOOD_CATEGORIES = {
    "米饭": "主食",
    "糙米饭": "主食",
    "杂粮饭": "主食",
    "炒饭": "主食",
    "小米粥": "粥",
    "白粥": "粥",
    "燕麦粥": "粥",
    "馒头": "主食",
    "包子": "主食",
    "花卷": "主食",
    "面包": "主食",
    "全麦面包": "主食",
    "饺子": "主食",
    "米粉": "主食",
    "河粉": "主食",
    "意面": "主食",
    "玉米": "主食",
    "面条": "主食",
    "红薯": "主食",
    "土豆": "主食",
    "鸡蛋": "蛋类",
    "煎蛋": "蛋类",
    "牛奶": "饮品",
    "豆浆": "饮品",
    "酸奶": "饮品",
    "豆腐": "豆制品",
    "豆干": "豆制品",
    "鸡胸肉": "肉类",
    "鸡腿": "肉类",
    "鸡翅": "肉类",
    "牛肉": "肉类",
    "猪肉": "肉类",
    "羊肉": "肉类",
    "鸭肉": "肉类",
    "鱼肉": "肉类",
    "三文鱼": "肉类",
    "虾": "肉类",
    "奶酪": "蛋类",
    "青菜": "蔬菜",
    "菠菜": "蔬菜",
    "芹菜": "蔬菜",
    "西兰花": "蔬菜",
    "白菜": "蔬菜",
    "生菜": "蔬菜",
    "胡萝卜": "蔬菜",
    "白萝卜": "蔬菜",
    "茄子": "蔬菜",
    "南瓜": "蔬菜",
    "蘑菇": "蔬菜",
    "香菇": "蔬菜",
    "洋葱": "蔬菜",
    "冬瓜": "蔬菜",
    "丝瓜": "蔬菜",
    "韭菜": "蔬菜",
    "豆芽": "蔬菜",
    "西红柿": "蔬菜",
    "黄瓜": "蔬菜",
    "四季豆": "蔬菜",
    "苹果": "水果",
    "香蕉": "水果",
    "蓝莓": "水果",
    "草莓": "水果",
    "橙子": "水果",
    "梨": "水果",
    "葡萄": "水果",
    "西瓜": "水果",
    "哈密瓜": "水果",
    "猕猴桃": "水果",
    "桃子": "水果",
    "火龙果": "水果",
}

DEFAULT_AMOUNTS = {
    "主食": 150,
    "粥": 250,
    "蔬菜": 150,
    "蛋类": 50,
    "饮品": 250,
    "水果": 150,
    "豆制品": 100,
    "肉类": 100,
    "其他": 100,
}

UNIT_WEIGHTS = {
    "碗": 150,
    "份": 100,
    "个": 60,
    "杯": 250,
    "瓶": 500,
    "片": 30,
    "根": 100,
    "块": 100,
    "盒": 100,
}

FOOD_UNIT_WEIGHTS = {
    ("米饭", "碗"): 150,
    ("糙米饭", "碗"): 150,
    ("杂粮饭", "碗"): 150,
    ("炒饭", "碗"): 180,
    ("小米粥", "碗"): 250,
    ("白粥", "碗"): 250,
    ("燕麦粥", "碗"): 250,
    ("青菜", "份"): 150,
    ("菠菜", "份"): 150,
    ("芹菜", "份"): 150,
    ("西兰花", "份"): 150,
    ("西红柿", "份"): 150,
    ("黄瓜", "份"): 150,
    ("四季豆", "份"): 150,
    ("白菜", "份"): 150,
    ("生菜", "份"): 150,
    ("胡萝卜", "份"): 150,
    ("白萝卜", "份"): 150,
    ("茄子", "份"): 150,
    ("南瓜", "份"): 150,
    ("蘑菇", "份"): 150,
    ("香菇", "份"): 150,
    ("洋葱", "份"): 150,
    ("冬瓜", "份"): 150,
    ("丝瓜", "份"): 150,
    ("韭菜", "份"): 150,
    ("豆芽", "份"): 150,
    ("鸡蛋", "个"): 50,
    ("煎蛋", "个"): 50,
    ("牛奶", "杯"): 250,
    ("豆浆", "杯"): 250,
    ("酸奶", "杯"): 250,
    ("苹果", "个"): 180,
    ("香蕉", "根"): 120,
    ("蓝莓", "盒"): 125,
    ("草莓", "盒"): 125,
    ("橙子", "个"): 180,
    ("梨", "个"): 200,
    ("西瓜", "块"): 250,
    ("哈密瓜", "块"): 250,
    ("猕猴桃", "个"): 100,
    ("桃子", "个"): 150,
    ("火龙果", "个"): 350,
    ("豆腐", "块"): 100,
    ("豆干", "块"): 50,
    ("鸡胸肉", "份"): 100,
    ("鸡腿", "个"): 120,
    ("鸡翅", "个"): 50,
    ("牛肉", "份"): 100,
    ("猪肉", "份"): 100,
    ("羊肉", "份"): 100,
    ("鸭肉", "份"): 100,
    ("鱼肉", "份"): 100,
    ("三文鱼", "份"): 100,
    ("虾", "份"): 100,
    ("馒头", "个"): 100,
    ("包子", "个"): 80,
    ("花卷", "个"): 90,
    ("面包", "片"): 30,
    ("全麦面包", "片"): 30,
    ("饺子", "个"): 25,
    ("玉米", "根"): 180,
}

CHINESE_NUMBERS = {
    "一": 1,
    "二": 2,
    "两": 2,
    "三": 3,
    "四": 4,
    "五": 5,
    "六": 6,
    "七": 7,
    "八": 8,
    "九": 9,
    "十": 10,
    "半": 0.5,
}

SIZE_MULTIPLIERS = {
    "小": 0.7,
    "大": 1.3,
}

STOP_WORDS = {
    "早餐",
    "午餐",
    "晚餐",
    "早饭",
    "午饭",
    "晚饭",
    "今天",
    "吃了",
    "喝了",
    "一个",
    "一份",
    "一碗",
    "一杯",
    "一根",
    "一块",
    "半碗",
    "半个",
}


def parse_food_text(text):
    return parse_food_text_with_details(text)["foods"]


def parse_food_text_with_details(text):
    if not text or not text.strip():
        return {"foods": [], "unrecognized": []}

    aliases = _load_aliases()
    matches = _find_food_matches(text, aliases)
    foods = []
    occupied = set()

    for match in matches:
        start, end = match["span"]
        if any(position in occupied for position in range(start, end)):
            continue

        food_name = match["food_name"]
        amount = _extract_amount_nearby(text, start, end, food_name)
        if amount is None:
            amount = _default_amount(food_name)

        foods.append({"food_name": food_name, "amount_g": float(amount)})
        occupied.update(range(start, end))

    foods.sort(key=lambda item: _first_position(text, item["food_name"], aliases))
    unrecognized = _find_unrecognized_segments(text, occupied)
    return {"foods": foods, "unrecognized": unrecognized}


def normalize_food_name(food_name):
    name = str(food_name or "").strip()
    return _load_aliases().get(name, name)


def _load_aliases():
    with open(ALIAS_PATH, "r", encoding="utf-8") as file:
        return json.load(file)


def _find_food_matches(text, aliases):
    matches = []
    for alias, food_name in aliases.items():
        for match in re.finditer(re.escape(alias), text):
            matches.append(
                {
                    "alias": alias,
                    "food_name": food_name,
                    "span": match.span(),
                }
            )

    return sorted(
        matches,
        key=lambda item: (item["span"][0], -(item["span"][1] - item["span"][0])),
    )


def _extract_amount_nearby(text, start, end, food_name):
    context = _food_segment(text, start, end)

    gram_match = re.search(r"(\d+(?:\.\d+)?)\s*(?:g|克)", context, re.IGNORECASE)
    if gram_match:
        return float(gram_match.group(1))

    jin_match = re.search(r"(\d+(?:\.\d+)?)\s*斤", context)
    if jin_match:
        return float(jin_match.group(1)) * 500

    liang_match = re.search(r"(\d+(?:\.\d+)?)\s*两", context)
    if liang_match:
        return float(liang_match.group(1)) * 50

    person_serving_match = re.search(r"([一二两三四五六七八九十\d半]+)?\s*人份", context)
    if person_serving_match:
        count = _parse_count(person_serving_match.group(1) or "一")
        return count * _default_amount(food_name)

    unit_match = re.search(r"([一二两三四五六七八九十\d半]+)\s*([大小]?)\s*(碗|份|个|杯|瓶|片|根|块|盒)", context)
    if unit_match:
        count = _parse_count(unit_match.group(1))
        size = unit_match.group(2)
        unit = unit_match.group(3)
        return count * _unit_weight(food_name, unit) * SIZE_MULTIPLIERS.get(size, 1)

    loose_half_match = re.search(r"半\s*([大小]?)\s*(碗|份|个|杯|瓶|片|根|块|盒)", context)
    if loose_half_match:
        size = loose_half_match.group(1)
        unit = loose_half_match.group(2)
        return 0.5 * _unit_weight(food_name, unit) * SIZE_MULTIPLIERS.get(size, 1)

    return None


def _food_segment(text, start, end):
    separators = "，,、；;。.\n"
    segment_start = start
    while segment_start > 0 and text[segment_start - 1] not in separators:
        segment_start -= 1

    segment_end = end
    while segment_end < len(text) and text[segment_end] not in separators:
        segment_end += 1

    return text[segment_start:segment_end]


def _find_unrecognized_segments(text, occupied):
    segments = []
    for raw_segment in re.split(r"[，,、；;。.\n]+", text):
        segment = _strip_non_food_words(raw_segment)
        if not segment:
            continue
        start = text.find(raw_segment)
        end = start + len(raw_segment)
        if start >= 0 and any(position in occupied for position in range(start, end)):
            continue
        segments.append(segment)
    return segments


def _strip_non_food_words(segment):
    cleaned = segment.strip()
    cleaned = re.sub(r"^\s*(早餐|午餐|晚餐|早饭|午饭|晚饭)?\s*(吃了|喝了|有)?", "", cleaned)
    cleaned = re.sub(r"(\d+(?:\.\d+)?)\s*(g|克|斤|两)$", "", cleaned, flags=re.IGNORECASE)
    cleaned = re.sub(r"[一二两三四五六七八九十半\d]*\s*[大小]?\s*(碗|份|个|杯|瓶|片|根|块|盒|人份)$", "", cleaned)
    cleaned = cleaned.strip()
    return "" if cleaned in STOP_WORDS else cleaned


def _first_position(text, food_name, aliases):
    positions = [text.find(alias) for alias, target in aliases.items() if target == food_name and text.find(alias) >= 0]
    return min(positions) if positions else len(text)


def _parse_count(value):
    if not value:
        return 1
    if value.isdigit():
        return int(value)
    return CHINESE_NUMBERS.get(value, 1)


def _unit_weight(food_name, unit):
    if (food_name, unit) in FOOD_UNIT_WEIGHTS:
        return FOOD_UNIT_WEIGHTS[(food_name, unit)]
    if unit == "份":
        return _default_amount(food_name)
    return UNIT_WEIGHTS[unit]


def _default_amount(food_name):
    category = FOOD_CATEGORIES.get(food_name, "其他")
    return DEFAULT_AMOUNTS.get(category, DEFAULT_AMOUNTS["其他"])
