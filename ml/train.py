"""
Навчання ML-моделі прогнозування цін на квартири.
Запускати один раз перед стартом сервера: python ml/train.py
"""
import os
import joblib
import pandas as pd
from sklearn.ensemble import RandomForestRegressor
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import OneHotEncoder, StandardScaler
from sklearn.compose import ColumnTransformer
from sklearn.pipeline import Pipeline
from sklearn.metrics import mean_absolute_error, r2_score

# Шляхи
BASE_DIR  = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_PATH = os.path.join(BASE_DIR, "data", "apartments.csv")
MODEL_PATH = os.path.join(BASE_DIR, "ml", "model.pkl")

# Колонки
CATEGORICAL = ["city", "district", "building_type", "renovation"]
NUMERICAL   = ["area", "rooms", "floor", "total_floors", "year"]
TARGET      = "price"


def train():
    print("📂 Завантаження датасету...")
    df = pd.read_csv(DATA_PATH)
    print(f"   Записів: {len(df)}")

    X = df[CATEGORICAL + NUMERICAL]
    y = df[TARGET]

    # Розбивка 80% навчання / 20% тест
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42
    )
    print(f"   Навчання: {len(X_train)} | Тест: {len(X_test)}")

    # Препроцесор: текстові → OneHot, числові → StandardScaler
    preprocessor = ColumnTransformer(transformers=[
        ("cat", OneHotEncoder(handle_unknown="ignore"), CATEGORICAL),
        ("num", StandardScaler(), NUMERICAL),
    ])

    # Pipeline: препроцесор + модель
    model = Pipeline(steps=[
        ("preprocessor", preprocessor),
        ("regressor", RandomForestRegressor(
            n_estimators=200,
            max_depth=12,
            random_state=42,
            n_jobs=-1
        ))
    ])

    print("🤖 Навчання моделі...")
    model.fit(X_train, y_train)

    # Оцінка якості
    y_pred = model.predict(X_test)
    mae    = mean_absolute_error(y_test, y_pred)
    r2     = r2_score(y_test, y_pred)

    print(f"\n📊 Результати на тестових даних:")
    print(f"   MAE (середня помилка): ${mae:,.0f}")
    print(f"   R² (точність моделі):  {r2:.3f}")

    # Збереження моделі
    joblib.dump(model, MODEL_PATH)
    print(f"\n✅ Модель збережено: {MODEL_PATH}")

    return {"mae": round(mae, 2), "r2": round(r2, 4), "records": len(df)}


if __name__ == "__main__":
    train()