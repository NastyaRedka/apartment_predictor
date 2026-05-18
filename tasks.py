from celery_app import celery_app
from ml.predict import predict_price
from db.database import SessionLocal
from db.models import Prediction


@celery_app.task(bind=True, name="tasks.predict_task")
def predict_task(self, data: dict) -> dict:
    try:
        self.update_state(state="PROGRESS", meta={"status": "Модель рахує ціну..."})
        price = predict_price(
            city=data["city"],
            district=data["district"],
            area=data["area"],
            rooms=data["rooms"],
            floor=data["floor"],
            total_floors=data["total_floors"],
            building_type=data["building_type"],
            renovation=data["renovation"],
            year=data["year"],
        )
        db = SessionLocal()
        try:
            record = Prediction(
                city=data["city"],
                district=data["district"],
                area=data["area"],
                rooms=data["rooms"],
                floor=data["floor"],
                total_floors=data["total_floors"],
                building_type=data["building_type"],
                renovation=data["renovation"],
                year=data["year"],
                predicted_price=price,
            )
            db.add(record)
            db.commit()
        finally:
            db.close()
        return {"status": "SUCCESS", "predicted_price": price, "currency": "USD"}
    except Exception as exc:
        self.update_state(state="FAILURE", meta={"status": "Помилка", "error": str(exc)})
        raise exc
