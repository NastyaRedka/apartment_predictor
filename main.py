from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles

from db.database import init_db
from api.routes import router
from api.routes_async import async_router

app = FastAPI(
    title="Система прогнозування цін на квартири",
    description="Багаторівнева архітектура: FastAPI + RabbitMQ + Celery + ML + SQLite",
    version="1.0.0",
)

app.mount("/static", StaticFiles(directory="static"), name="static")

app.include_router(router)
app.include_router(async_router)


@app.on_event("startup")
async def startup_event():
    init_db()
    print("✅ База даних ініціалізована")
    print("🚀 Сервер: http://localhost:8000")
    print("📖 Docs:   http://localhost:8000/docs")
