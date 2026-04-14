from datetime import datetime
from pydantic import BaseModel


class CarCreate(BaseModel):
    brand: str | None = None
    model: str | None = None
    plate_number: str | None = None
    purchase_year: int | None = None
    current_mileage: int = 0


class CarUpdate(BaseModel):
    brand: str | None = None
    model: str | None = None
    plate_number: str | None = None
    purchase_year: int | None = None
    current_mileage: int | None = None


class CarResponse(BaseModel):
    id: int
    user_id: int
    brand: str | None
    model: str | None
    plate_number: str | None
    purchase_year: int | None
    current_mileage: int
    is_default: bool
    created_at: datetime | None
    updated_at: datetime | None

    model_config = {"from_attributes": True}