from fastapi import APIRouter
from celery.result import AsyncResult
from tasks import predict_task
from api.schemas import ApartmentInput

async_router = APIRouter(prefix="/api/async", tags=["async"])


@async_router.post("/predict")
async def predict_async(data: ApartmentInput):
    task = predict_task.delay(data.model_dump())
    return {
        "task_id": task.id,
        "status": "PENDING",
        "message": f"Задачу прийнято. Перевіряйте /api/async/status/{task.id}",
    }


@async_router.get("/status/{task_id}")
async def get_task_status(task_id: str):
    result = AsyncResult(task_id)

    if result.state == "PENDING":
        return {"task_id": task_id, "status": "PENDING", "message": "В черзі..."}

    if result.state == "PROGRESS":
        return {
            "task_id": task_id,
            "status": "PROGRESS",
            "message": result.info.get("status", "Обробляється..."),
        }

    if result.state == "SUCCESS":
        return {
            "task_id": task_id,
            "status": "SUCCESS",
            "predicted_price": result.result["predicted_price"],
            "currency": "USD",
        }

    return {
        "task_id": task_id,
        "status": "FAILURE",
        "error": str(result.info),
    }
