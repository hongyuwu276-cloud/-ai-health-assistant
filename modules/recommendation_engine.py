DISCLAIMER = "健康免责声明：本内容仅供日常饮食管理参考，不提供医疗诊断或治疗建议，也不能替代专业人士的个体化指导。"

STAPLE_CATEGORIES = {"主食", "粥"}
PROTEIN_CATEGORIES = {"蛋白质", "豆制品", "蛋类", "肉类", "饮品"}
VEGETABLE_CATEGORIES = {"蔬菜"}


def generate_recommendation(totals, focus, food_items=None, nutrition_db=None, today_summary=None):
    calories = float(totals.get("calories", 0))
    protein = float(totals.get("protein", 0))
    fat = float(totals.get("fat", 0))
    carbs = float(totals.get("carbs", 0))

    if calories <= 0 and protein <= 0 and fat <= 0 and carbs <= 0:
        return {
            "structure": "当前餐食的可计算营养数据较少，暂时无法形成稳定的均衡性评价。",
            "reasoning": "暂时没有足够的营养数据，因此无法判断主食、蛋白质和蔬菜搭配情况。",
            "suggestion": "你可以把菜品名称调整得更常见一些，再重新分析。",
            "disclaimer": DISCLAIMER,
        }

    category_summary = _summarize_categories(food_items or [], nutrition_db)
    ratios = _macro_ratios(protein, fat, carbs)
    combined_today = _combine_today_summary(today_summary, totals)

    return {
        "structure": _balance_comment(category_summary, ratios),
        "reasoning": _reasoning(calories, protein, fat, carbs, ratios, category_summary, focus),
        "suggestion": _next_meal_suggestion(focus, category_summary, protein, fat, carbs, ratios, combined_today),
        "disclaimer": DISCLAIMER,
    }


def _macro_ratios(protein, fat, carbs):
    macro_kcal = protein * 4 + fat * 9 + carbs * 4
    if macro_kcal <= 0:
        return {"protein": 0, "fat": 0, "carbs": 0}
    return {
        "protein": round(protein * 4 / macro_kcal * 100, 1),
        "fat": round(fat * 9 / macro_kcal * 100, 1),
        "carbs": round(carbs * 4 / macro_kcal * 100, 1),
    }


def _summarize_categories(food_items, nutrition_db):
    summary = {"staple": 0.0, "protein": 0.0, "vegetable": 0.0, "unknown": 0.0, "rich_meat": 0.0}
    if nutrition_db is None:
        return summary

    for item in food_items:
        food_name = str(item.get("food_name", "")).strip()
        dish_name = str(item.get("dish_name", food_name)).strip()
        amount_g = float(item.get("amount_g", 0) or 0)
        combined_name = food_name + dish_name
        if "西兰花" in combined_name:
            summary["vegetable"] += amount_g * 0.45
            summary["protein"] += amount_g * 0.55
            continue
        if any(keyword in combined_name for keyword in ("可乐鸡翅", "红烧", "鸡翅")):
            summary["rich_meat"] += amount_g
        matched = nutrition_db[nutrition_db["food_name"] == food_name]
        if matched.empty:
            summary["unknown"] += amount_g
            continue

        category = str(matched.iloc[0].get("category", ""))
        if category in STAPLE_CATEGORIES:
            summary["staple"] += amount_g
        elif category in PROTEIN_CATEGORIES:
            summary["protein"] += amount_g
        elif category in VEGETABLE_CATEGORIES:
            summary["vegetable"] += amount_g
        else:
            summary["unknown"] += amount_g

    return summary


def _combine_today_summary(today_summary, totals):
    combined = dict(today_summary or {})
    for key in ("calories", "protein", "fat", "carbs"):
        combined[key] = float(combined.get(key, 0) or 0) + float(totals.get(key, 0) or 0)
    return combined


def _balance_comment(category_summary, ratios):
    has_staple = category_summary["staple"] >= 50
    has_protein = category_summary["protein"] >= 50
    has_vegetable = category_summary["vegetable"] >= 50

    if has_staple and has_protein and has_vegetable:
        if category_summary["protein"] >= 120 and (ratios["fat"] >= 30 or category_summary["rich_meat"] >= 100):
            return "本餐包含主食、蛋白质来源和蔬菜，结构相对完整；但肉类和偏油菜品占比不低，后续餐次可以更清淡一些。"
        return "本餐包含主食、蛋白质来源和蔬菜，整体搭配较均衡。"
    if not has_vegetable and has_staple and has_protein:
        return "本餐有主食和蛋白质来源，但蔬菜偏少，整体均衡性还有提升空间。"
    if not has_protein and has_staple:
        return "本餐有主食，但蛋白质来源不够明显，饱腹感和营养完整性可能不足。"
    if ratios["carbs"] >= 60:
        return "本餐碳水占比较高，整体更偏主食型。"
    if ratios["fat"] >= 35:
        return "本餐脂肪供能占比较高，需要关注油脂和高脂菜品比例。"
    return "本餐已有一定营养摄入，但主食、蛋白质和蔬菜的搭配还可以再明确。"


def _reasoning(calories, protein, fat, carbs, ratios, category_summary, focus):
    parts = [
        f"本餐估算热量约 {round(calories, 1)} kcal，蛋白质 {round(protein, 1)} g，脂肪 {round(fat, 1)} g，碳水 {round(carbs, 1)} g。",
        f"按供能估算，蛋白质约占 {ratios['protein']}%，脂肪约占 {ratios['fat']}%，碳水约占 {ratios['carbs']}%。",
        f"从菜品结构看，主食约 {round(category_summary['staple'], 1)} g，蛋白质类约 {round(category_summary['protein'], 1)} g，蔬菜约 {round(category_summary['vegetable'], 1)} g。",
        f"当前关注方向是“{focus}”，因此建议会优先围绕校园日常饮食均衡来判断。",
    ]
    return "".join(parts)


def _next_meal_suggestion(focus, category_summary, protein, fat, carbs, ratios, combined_today):
    suggestions = []

    if category_summary["vegetable"] < 50:
        suggestions.append("下一餐建议补充一份绿叶菜或其他蔬菜。")
    if category_summary["protein"] < 50 or protein < 20:
        suggestions.append("如果今日蛋白质累计偏低，可以增加豆腐、鱼肉、鸡蛋、牛奶或豆浆。")
    if category_summary["staple"] < 50 and carbs < 35:
        suggestions.append("如果下午或晚上还有学习活动，可以适当补充米饭、玉米、红薯等主食。")
    if ratios["carbs"] >= 60 or focus == "控制主食比例":
        suggestions.append("主食比例偏高时，下一餐可以减少米饭或面食份量，搭配更多蔬菜和蛋白质。")
    if ratios["fat"] >= 35 or focus == "少油少负担":
        suggestions.append("后续餐次可以优先选择清蒸、炖煮或少油菜品，减少重油和油炸食物。")
    if category_summary["rich_meat"] >= 100:
        suggestions.append("可乐鸡翅这类偏甜口、偏油脂的肉类菜品较多时，晚餐后续可减少额外甜饮或高油食物。")
    elif category_summary["protein"] >= 120 and ratios["fat"] >= 30:
        suggestions.append("这餐肉类和蛋白质菜品较多，后续餐次可适当选择清淡蔬菜、豆制品或少油菜品。")
    if focus == "补充蛋白质" and protein < 30:
        suggestions.append("当前关注补充蛋白质，下一餐可优先选择鸡蛋、豆腐、鱼肉或牛肉。")

    if combined_today.get("protein", 0) < 45:
        suggestions.append("结合今日累计摄入，晚些时候可以再安排一份优质蛋白。")

    return " ".join(suggestions) or "本餐搭配相对均衡，后续餐次继续保持主食、蛋白质和蔬菜都有覆盖即可。"
