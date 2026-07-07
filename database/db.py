import sqlite3
import json
from datetime import datetime
from pathlib import Path


ROOT_DIR = Path(__file__).resolve().parents[1]
DB_PATH = ROOT_DIR / "storage" / "diet_records.db"
SCHEMA_PATH = Path(__file__).with_name("schema.sql")


def init_db():
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    with sqlite3.connect(DB_PATH) as conn:
        conn.executescript(SCHEMA_PATH.read_text(encoding="utf-8"))
        _ensure_column(conn, "meal_records", "data_source", "TEXT")
        _ensure_column(conn, "meal_records", "image_path", "TEXT")
        _ensure_column(conn, "meal_records", "focus", "TEXT")
        _ensure_column(conn, "meal_records", "system_recommendation", "TEXT")
        _ensure_column(conn, "meal_foods", "dish_name", "TEXT")
        _ensure_column(conn, "meal_foods", "standard_food_name", "TEXT")
        _ensure_column(conn, "meal_foods", "price", "REAL")
        _ensure_column(conn, "meal_foods", "data_source", "TEXT")


def _ensure_column(conn, table_name, column_name, column_type):
    columns = conn.execute(f"PRAGMA table_info({table_name})").fetchall()
    existing_names = {column[1] for column in columns}
    if column_name not in existing_names:
        conn.execute(f"ALTER TABLE {table_name} ADD COLUMN {column_name} {column_type}")


def save_meal_record(
    raw_text,
    goal,
    food_records,
    totals,
    feedback,
    input_type="text",
    data_source=None,
    image_path=None,
    recommendation=None,
    focus=None,
):
    init_db()
    created_at = datetime.now().isoformat(timespec="seconds")
    recommendation_text = _serialize_recommendation(recommendation)

    with sqlite3.connect(DB_PATH) as conn:
        cursor = conn.cursor()
        cursor.execute(
            """
            INSERT INTO meal_records (
                input_type, data_source, raw_text, image_path, goal, focus, total_calories, total_protein,
                total_fat, total_carbs, system_recommendation, created_at
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                input_type,
                data_source or input_type,
                raw_text,
                image_path,
                goal,
                focus or goal,
                totals["calories"],
                totals["protein"],
                totals["fat"],
                totals["carbs"],
                recommendation_text,
                created_at,
            ),
        )
        meal_id = cursor.lastrowid

        cursor.executemany(
            """
            INSERT INTO meal_foods (
                meal_id, dish_name, standard_food_name, food_name, amount_g, price, data_source, calories, protein, fat, carbs
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            [
                (
                    meal_id,
                    item.get("dish_name") or item["food_name"],
                    item.get("standard_food_name") or item["food_name"],
                    item["food_name"],
                    item["amount_g"],
                    item.get("price"),
                    item.get("data_source"),
                    item["calories"],
                    item["protein"],
                    item["fat"],
                    item["carbs"],
                )
                for item in food_records
            ],
        )

        cursor.execute(
            """
            INSERT INTO user_feedback (
                meal_id, recognition_feedback, advice_feedback, comment, created_at
            )
            VALUES (?, ?, ?, ?, ?)
            """,
            (
                meal_id,
                feedback.get("recognition_feedback"),
                feedback.get("advice_feedback"),
                feedback.get("comment"),
                created_at,
            ),
        )
        conn.commit()

    return meal_id


def get_recent_meals(limit=10):
    init_db()
    with sqlite3.connect(DB_PATH) as conn:
        conn.row_factory = sqlite3.Row
        rows = conn.execute(
            """
            SELECT
                meal_records.id,
                meal_records.raw_text,
                meal_records.image_path,
                meal_records.goal,
                meal_records.total_calories,
                meal_records.total_protein,
                meal_records.total_fat,
                meal_records.total_carbs,
                meal_records.input_type,
                meal_records.data_source,
                meal_records.system_recommendation,
                meal_records.created_at,
                user_feedback.recognition_feedback,
                user_feedback.advice_feedback
            FROM meal_records
            LEFT JOIN user_feedback ON user_feedback.meal_id = meal_records.id
            ORDER BY meal_records.created_at DESC
            LIMIT ?
            """,
            (limit,),
        ).fetchall()
    return [dict(row) for row in rows]


def get_today_nutrition_summary(reference_time=None):
    init_db()
    now = reference_time or datetime.now()
    day_start = now.replace(hour=0, minute=0, second=0, microsecond=0)

    with sqlite3.connect(DB_PATH) as conn:
        conn.row_factory = sqlite3.Row
        row = conn.execute(
            """
            SELECT
                COUNT(*) AS meal_count,
                COALESCE(SUM(total_calories), 0) AS calories,
                COALESCE(SUM(total_protein), 0) AS protein,
                COALESCE(SUM(total_fat), 0) AS fat,
                COALESCE(SUM(total_carbs), 0) AS carbs
            FROM meal_records
            WHERE created_at >= ? AND created_at <= ?
            """,
            (
                day_start.isoformat(timespec="seconds"),
                now.isoformat(timespec="seconds"),
            ),
        ).fetchone()

    return {
        "meal_count": int(row["meal_count"]),
        "calories": round(float(row["calories"]), 1),
        "protein": round(float(row["protein"]), 1),
        "fat": round(float(row["fat"]), 1),
        "carbs": round(float(row["carbs"]), 1),
    }


def _serialize_recommendation(recommendation):
    if not recommendation:
        return ""
    if isinstance(recommendation, str):
        return recommendation
    return json.dumps(recommendation, ensure_ascii=False)
