from fastapi import APIRouter, Depends, HTTPException, Request
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates
from sqlalchemy.orm import Session
from typing import List

from db.database import get_db
from db.models import Prediction
from api.schemas import (
    ApartmentInput, PredictionResponse,
    PredictionRecord, CompareInput, CompareResponse,
    RetrainResponse,
)
from ml.predict import predict_price
from ml.train import train

router    = APIRouter()
templates = Jinja2Templates(directory="templates")


@router.get("/", response_class=HTMLResponse)
async def index(request: Request):
    return templates.TemplateResponse(
        request=request, name="index.html"
    )


@router.get("/history", response_class=HTMLResponse)
async def history_page(request: Request, db: Session = Depends(get_db)):
    records = (
        db.query(Prediction)
        .order_by(Prediction.created_at.desc())
        .limit(50)
        .all()
    )
    return templates.TemplateResponse(
        request=request, name="index.html",
        context={"records": records, "page": "history"}
    )


@router.post("/api/predict", response_model=PredictionResponse)
async def predict(data: ApartmentInput, db: Session = Depends(get_db)):
    try:
        price = predict_price(
            city=data.city,
            district=data.district,
            area=data.area,
            rooms=data.rooms,
            floor=data.floor,
            total_floors=data.total_floors,
            building_type=data.building_type,
            renovation=data.renovation,
            year=data.year,
        )
    except FileNotFoundError as e:
        raise HTTPException(status_code=503, detail=str(e))

    record = Prediction(
        city=data.city,
        district=data.district,
        area=data.area,
        rooms=data.rooms,
        floor=data.floor,
        total_floors=data.total_floors,
        building_type=data.building_type,
        renovation=data.renovation,
        year=data.year,
        predicted_price=price,
    )
    db.add(record)
    db.commit()

    return PredictionResponse(predicted_price=price, input_data=data)


@router.get("/api/history", response_model=List[PredictionRecord])
async def get_history(limit: int = 20, db: Session = Depends(get_db)):
    return (
        db.query(Prediction)
        .order_by(Prediction.created_at.desc())
        .limit(limit)
        .all()
    )


@router.post("/api/compare", response_model=CompareResponse)
async def compare(data: CompareInput):
    try:
        price_a = predict_price(**data.apartment_a.model_dump())
        price_b = predict_price(**data.apartment_b.model_dump())
    except FileNotFoundError as e:
        raise HTTPException(status_code=503, detail=str(e))

    diff_usd = abs(price_a - price_b)
    diff_pct = round(diff_usd / max(price_a, price_b) * 100, 1)

    return CompareResponse(
        price_a=price_a,
        price_b=price_b,
        difference_usd=diff_usd,
        difference_pct=diff_pct,
        cheaper="A" if price_a < price_b else "B",
    )


@router.post("/api/admin/retrain", response_model=RetrainResponse)
async def retrain_model():
    try:
        metrics = train()
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Помилка навчання: {e}")

    return RetrainResponse(
        mae=metrics["mae"],
        r2=metrics["r2"],
        records=metrics["records"],
        message="Модель успішно перенавчена",
    )
