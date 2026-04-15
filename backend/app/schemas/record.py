from datetime import date as date_type, datetime
from decimal import Decimal
from pydantic import BaseModel


class RecordUploadResponse(BaseModel):
    """OCR + LLM parsed result for user confirmation."""
    temp_id: str
    ocr_text: str
    parsed: "ParsedRecord"
    confidence: float


class ParsedRecord(BaseModel):
    date: str | None = None
    mileage: int | None = None
    type: str | None = None
    items: list[str] | None = None
    cost: float | None = None
    shop_name: str | None = None
    shop_type: str | None = None


class RecordCreate(BaseModel):
    """User-confirmed record creation."""
    car_id: int
    date: date_type | None = None
    mileage: int | None = None
    maintenance_type: str | None = None
    items: list[str] | None = None
    cost: float | None = None
    shop_name: str | None = None
    shop_type: str | None = None
    notes: str | None = None
    raw_ocr_text: str | None = None
    image_path: str | None = None
    image_paths: list[str] | None = None


class RecordUpdate(BaseModel):
    date: str | None = None
    mileage: int | None = None
    maintenance_type: str | None = None
    items: list[str] | None = None
    cost: float | None = None
    shop_name: str | None = None
    shop_type: str | None = None
    notes: str | None = None


class RecordResponse(BaseModel):
    id: int
    car_id: int
    date: date_type | None
    mileage: int | None
    maintenance_type: str | None
    items: list | None
    cost: float | None
    shop_name: str | None
    shop_type: str | None
    notes: str | None
    raw_ocr_text: str | None
    image_path: str | None
    image_paths: list | None
    created_at: datetime | None
    updated_at: datetime | None

    model_config = {"from_attributes": True}


class RecordListResponse(BaseModel):
    total: int
    items: list[RecordResponse]