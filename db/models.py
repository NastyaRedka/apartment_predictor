from sqlalchemy import Column, Integer, Float, String, DateTime
from sqlalchemy.orm import declarative_base
from datetime import datetime

Base = declarative_base()


class Prediction(Base):
    __tablename__ = "predictions"

    id              = Column(Integer, primary_key=True, index=True)
    city            = Column(String, nullable=False)
    district        = Column(String, nullable=False)
    area            = Column(Float,  nullable=False)
    rooms           = Column(Integer, nullable=False)
    floor           = Column(Integer, nullable=False)
    total_floors    = Column(Integer, nullable=False)
    building_type   = Column(String, nullable=False)
    renovation      = Column(String, nullable=False)
    year            = Column(Integer, nullable=False)
    predicted_price = Column(Float,  nullable=False)
    created_at      = Column(DateTime, default=datetime.utcnow)


class Apartment(Base):
    __tablename__ = "apartments"

    id            = Column(Integer, primary_key=True, index=True)
    city          = Column(String, nullable=False)
    district      = Column(String, nullable=False)
    area          = Column(Float,  nullable=False)
    rooms         = Column(Integer, nullable=False)
    floor         = Column(Integer, nullable=False)
    total_floors  = Column(Integer, nullable=False)
    building_type = Column(String, nullable=False)
    renovation    = Column(String, nullable=False)
    year          = Column(Integer, nullable=False)
    price         = Column(Float,  nullable=False)
