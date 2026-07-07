import unittest
from datetime import datetime, timedelta
from tempfile import TemporaryDirectory
from pathlib import Path

import database.db as db
from modules.food_parser import parse_food_text, parse_food_text_with_details
from modules.mock_vision import mock_recognize_foods
from modules.nutrition_calculator import calculate_nutrition, load_nutrition_db
from modules.recommendation_engine import generate_recommendation


class TextDietFlowTest(unittest.TestCase):
    def test_parse_food_name_and_amount(self):
        foods = parse_food_text("午餐吃了米饭一碗、鸡胸肉100g、青菜一份")

        self.assertEqual(
            foods,
            [
                {"food_name": "米饭", "amount_g": 150.0},
                {"food_name": "鸡胸肉", "amount_g": 100.0},
                {"food_name": "青菜", "amount_g": 150.0},
            ],
        )

    def test_default_amount_when_missing(self):
        foods = parse_food_text("早餐吃了鸡蛋和牛奶")
        by_name = {item["food_name"]: item["amount_g"] for item in foods}

        self.assertEqual(by_name["鸡蛋"], 50.0)
        self.assertEqual(by_name["牛奶"], 250.0)

    def test_parse_fuzzy_units(self):
        foods = parse_food_text("晚餐吃了半个馒头、一人份的菠菜")
        by_name = {item["food_name"]: item["amount_g"] for item in foods}

        self.assertEqual(by_name["馒头"], 50.0)
        self.assertEqual(by_name["菠菜"], 150.0)

    def test_parse_spinach_and_millet_porridge(self):
        foods = parse_food_text("菠菜一份，小米粥一碗")

        self.assertEqual(
            foods,
            [
                {"food_name": "菠菜", "amount_g": 150.0},
                {"food_name": "小米粥", "amount_g": 250.0},
            ],
        )

    def test_parse_celery_serving(self):
        foods = parse_food_text("一份芹菜")

        self.assertEqual(foods, [{"food_name": "芹菜", "amount_g": 150.0}])

    def test_parse_rice_egg_and_milk(self):
        foods = parse_food_text("米饭半碗，鸡蛋一个，牛奶一杯")

        self.assertEqual(
            foods,
            [
                {"food_name": "米饭", "amount_g": 75.0},
                {"food_name": "鸡蛋", "amount_g": 50.0},
                {"food_name": "牛奶", "amount_g": 250.0},
            ],
        )

    def test_parse_chicken_and_vegetables_with_grams(self):
        foods = parse_food_text("鸡胸肉100g，青菜200克")

        self.assertEqual(
            foods,
            [
                {"food_name": "鸡胸肉", "amount_g": 100.0},
                {"food_name": "青菜", "amount_g": 200.0},
            ],
        )

    def test_parse_apple_and_yogurt(self):
        foods = parse_food_text("苹果一个，酸奶一杯")

        self.assertEqual(
            foods,
            [
                {"food_name": "苹果", "amount_g": 180.0},
                {"food_name": "酸奶", "amount_g": 250.0},
            ],
        )

    def test_parse_blueberry_box(self):
        foods = parse_food_text("蓝莓一小盒")

        self.assertEqual(foods, [{"food_name": "蓝莓", "amount_g": 87.5}])

    def test_parse_tomato_egg_and_rice(self):
        foods = parse_food_text("番茄炒蛋一份，米饭一碗")
        by_name = {item["food_name"]: item["amount_g"] for item in foods}

        self.assertEqual(by_name["西红柿"], 150.0)
        self.assertEqual(by_name["鸡蛋"], 50.0)
        self.assertEqual(by_name["米饭"], 150.0)

    def test_parse_tofu_piece(self):
        foods = parse_food_text("豆腐一块")

        self.assertEqual(foods, [{"food_name": "豆腐", "amount_g": 100.0}])

    def test_unrecognized_food_is_reported_without_blocking_matched_foods(self):
        parsed = parse_food_text_with_details("菠菜一份，小米粥一碗，菠萝一小盒")

        self.assertEqual(len(parsed["foods"]), 2)
        self.assertEqual(parsed["unrecognized"], ["菠萝"])

    def test_aliases_normalize_to_database_names(self):
        foods = parse_food_text("粥一碗，鸡肉100g，豆角一份，马铃薯一份")
        by_name = {item["food_name"]: item["amount_g"] for item in foods}

        self.assertEqual(by_name["白粥"], 250.0)
        self.assertEqual(by_name["鸡胸肉"], 100.0)
        self.assertEqual(by_name["四季豆"], 150.0)
        self.assertEqual(by_name["土豆"], 150.0)

    def test_parse_expanded_staples(self):
        foods = parse_food_text("全麦面包两片，饺子10个，杂粮饭一碗")
        by_name = {item["food_name"]: item["amount_g"] for item in foods}

        self.assertEqual(by_name["全麦面包"], 60.0)
        self.assertEqual(by_name["饺子"], 250.0)
        self.assertEqual(by_name["杂粮饭"], 150.0)

    def test_parse_expanded_proteins(self):
        foods = parse_food_text("鸡腿一个，三文鱼一份，豆干两块")
        by_name = {item["food_name"]: item["amount_g"] for item in foods}

        self.assertEqual(by_name["鸡腿"], 120.0)
        self.assertEqual(by_name["三文鱼"], 100.0)
        self.assertEqual(by_name["豆干"], 100.0)

    def test_parse_expanded_vegetables_and_fruits(self):
        foods = parse_food_text("生菜一份，胡萝卜一份，橙子一个，猕猴桃一个")
        by_name = {item["food_name"]: item["amount_g"] for item in foods}

        self.assertEqual(by_name["生菜"], 150.0)
        self.assertEqual(by_name["胡萝卜"], 150.0)
        self.assertEqual(by_name["橙子"], 180.0)
        self.assertEqual(by_name["猕猴桃"], 100.0)

    def test_calculate_nutrition(self):
        foods = [{"food_name": "鸡胸肉", "amount_g": 100}]
        results, totals = calculate_nutrition(foods, load_nutrition_db())

        self.assertTrue(results[0]["matched"])
        self.assertEqual(totals["calories"], 165.0)
        self.assertEqual(totals["protein"], 31.0)

    def test_generate_recommendation(self):
        recommendation = generate_recommendation(
            {"calories": 650, "protein": 18, "fat": 20, "carbs": 95},
            "控糖倾向",
        )

        self.assertIn("本餐结构评价", "本餐结构评价")
        self.assertIn("健康免责声明", recommendation["disclaimer"])
        self.assertNotIn("治疗", recommendation["suggestion"])

    def test_mock_vision_default_result(self):
        foods = mock_recognize_foods("meal.jpg")

        self.assertEqual(foods[0], {"food_name": "米饭", "amount_g": 150.0})
        self.assertEqual(foods[1], {"food_name": "鸡蛋", "amount_g": 50.0})

    def test_today_nutrition_summary_only_counts_today(self):
        original_db_path = db.DB_PATH
        try:
            with TemporaryDirectory(ignore_cleanup_errors=True) as temp_dir:
                db.DB_PATH = Path(temp_dir) / "diet_records.db"
                now = datetime(2026, 7, 6, 15, 30, 0)

                db.save_meal_record(
                    raw_text="午餐",
                    goal="均衡饮食",
                    food_records=[],
                    totals={"calories": 300, "protein": 20, "fat": 8, "carbs": 42},
                    feedback={},
                )

                yesterday = now - timedelta(days=1)
                with db.sqlite3.connect(db.DB_PATH) as conn:
                    conn.execute(
                        """
                        UPDATE meal_records
                        SET created_at = ?
                        WHERE id = 1
                        """,
                        (yesterday.isoformat(timespec="seconds"),),
                    )

                db.save_meal_record(
                    raw_text="晚餐",
                    goal="均衡饮食",
                    food_records=[],
                    totals={"calories": 420, "protein": 25, "fat": 12, "carbs": 55},
                    feedback={},
                )
                with db.sqlite3.connect(db.DB_PATH) as conn:
                    conn.execute(
                        """
                        UPDATE meal_records
                        SET created_at = ?
                        WHERE id = 2
                        """,
                        (now.isoformat(timespec="seconds"),),
                    )

                summary = db.get_today_nutrition_summary(reference_time=now)

                self.assertEqual(
                    summary,
                    {"meal_count": 1, "calories": 420.0, "protein": 25.0, "fat": 12.0, "carbs": 55.0},
                )
        finally:
            db.DB_PATH = original_db_path


if __name__ == "__main__":
    unittest.main()
