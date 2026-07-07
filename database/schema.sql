CREATE TABLE IF NOT EXISTS meal_records (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    input_type TEXT NOT NULL,
    data_source TEXT,
    raw_text TEXT,
    image_path TEXT,
    goal TEXT,
    focus TEXT,
    total_calories REAL NOT NULL,
    total_protein REAL NOT NULL,
    total_fat REAL NOT NULL,
    total_carbs REAL NOT NULL,
    system_recommendation TEXT,
    created_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS meal_foods (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    meal_id INTEGER NOT NULL,
    dish_name TEXT,
    standard_food_name TEXT,
    food_name TEXT NOT NULL,
    amount_g REAL NOT NULL,
    price REAL,
    data_source TEXT,
    calories REAL NOT NULL,
    protein REAL NOT NULL,
    fat REAL NOT NULL,
    carbs REAL NOT NULL,
    FOREIGN KEY (meal_id) REFERENCES meal_records(id)
);

CREATE TABLE IF NOT EXISTS user_feedback (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    meal_id INTEGER NOT NULL,
    recognition_feedback TEXT,
    advice_feedback TEXT,
    comment TEXT,
    created_at TEXT NOT NULL,
    FOREIGN KEY (meal_id) REFERENCES meal_records(id)
);
