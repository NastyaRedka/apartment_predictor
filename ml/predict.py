import os
import joblib
import pandas as pd

BASE_DIR   = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MODEL_PATH = os.path.join(BASE_DIR, "ml", "model.pkl")

_model = None


def load_model():
    global _model
    if _model is None:
        if not os.path.exists(MODEL_PATH):
            raise FileNotFoundError(
                "Модель не знайдена. Запустіть: python ml/train.py"
            )
        _model = joblib.load(MODEL_PATH)
    return _model


def predict_price(
    city: str,
    district: str,
    area: float,
    rooms: int,
    floor: int,
    total_floors: int,
    building_type: str,
    renovation: str,
    year: int,
) -> float:
    model = load_model()
    input_data = pd.DataFrame([{
        "city":          city,
        "district":      district,
        "area":          area,
        "rooms":         rooms,
        "floor":         floor,
        "total_floors":  total_floors,
        "building_type": building_type,
        "renovation":    renovation,
        "year":          year,
    }])
    price = model.predict(input_data)[0]
    return round(float(price) / 500) * 500
