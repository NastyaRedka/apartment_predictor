from pydantic import BaseModel, Field, field_validator, model_validator
from datetime import datetime


class ApartmentInput(BaseModel):
    city:          str   = Field(..., examples=["Київ"])
    district:      str   = Field(..., examples=["Печерський"])
    area:          float = Field(..., gt=10, lt=500, examples=[65.0])
    rooms:         int   = Field(..., ge=1, le=6, examples=[2])
    floor:         int   = Field(..., ge=1, examples=[5])
    total_floors:  int   = Field(..., ge=1, examples=[9])
    building_type: str   = Field(..., examples=["цегла"])
    renovation:    str   = Field(..., examples=["євроремонт"])
    year:          int   = Field(..., ge=1900, le=2025, examples=[2005])

    @field_validator("city")
    @classmethod
    def valid_city(cls, v: str) -> str:
        allowed = ["Київ", "Львів", "Харків", "Дніпро", "Одеса"]
        if v not in allowed:
            raise ValueError(f"Місто має бути одним з: {', '.join(allowed)}")
        return v

    @model_validator(mode="after")
    def floor_not_above_total(self):
        if self.floor > self.total_floors:
            raise ValueError("Поверх не може бути вищим за кількість поверхів")
        return self


class PredictionResponse(BaseModel):
    predicted_price: float
    currency:        str = "USD"
    input_data:      ApartmentInput
    model_config = {"from_attributes": True}


class PredictionRecord(BaseModel):
    id:              int
    city:            str
    district:        str
    area:            float
    rooms:           int
    floor:           int
    total_floors:    int
    building_type:   str
    renovation:      str
    year:            int
    predicted_price: float
    created_at:      datetime
    model_config = {"from_attributes": True}


class CompareInput(BaseModel):
    apartment_a: ApartmentInput
    apartment_b: ApartmentInput


class CompareResponse(BaseModel):
    price_a:        float
    price_b:        float
    difference_usd: float
    difference_pct: float
    cheaper:        str


class RetrainResponse(BaseModel):
    mae:     float
    r2:      float
    records: int
    message: str
