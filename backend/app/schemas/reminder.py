from datetime import date, datetime
from pydantic import BaseModel


class ReminderCreate(BaseModel):
    car_id: int
    reminder_type: str = "both"  # time / km / both
    target_date: date | None = None
    target_mileage: int | None = None


class ReminderUpdate(BaseModel):
    reminder_type: str | None = None
    target_date: date | None = None
    target_mileage: int | None = None
    is_active: bool | None = None


class ReminderResponse(BaseModel):
    id: int
    car_id: int
    reminder_type: str
    target_date: date | None
    target_mileage: int | None
    is_active: bool
    last_notified_at: datetime | None
    created_at: datetime | None
    # Include car info for display
    car_brand: str | None = None
    car_model: str | None = None
    car_plate_number: str | None = None

    model_config = {"from_attributes": True}