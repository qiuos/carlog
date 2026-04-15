import os
import uuid
from datetime import date

from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, Form, Query, status
from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession

from app.config import settings
from app.database import get_db
from app.dependencies import get_current_user
from app.models.car import Car
from app.models.maintenance_record import MaintenanceRecord
from app.models.user import User
from app.schemas.record import (
    RecordCreate,
    RecordResponse,
    RecordListResponse,
    RecordUpdate,
)
from app.services.llm import parse_with_llm
from app.services.ocr import extract_text

router = APIRouter()


@router.post("/upload")
async def upload_record(
    files: list[UploadFile] = File(...),
    car_id: int = Form(...),
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    # Verify car belongs to user
    result = await db.execute(
        select(Car).where(Car.id == car_id, Car.user_id == current_user.id)
    )
    if result.scalar_one_or_none() is None:
        raise HTTPException(status_code=404, detail="Car not found")

    os.makedirs(settings.UPLOAD_DIR, exist_ok=True)
    saved_paths = []
    first_filepath = None

    for file in files:
        if not file.content_type or not file.content_type.startswith("image/"):
            continue
        contents = await file.read()
        if len(contents) > settings.MAX_UPLOAD_SIZE:
            continue
        file_ext = os.path.splitext(file.filename or "image.jpg")[1]
        filename = f"{uuid.uuid4().hex}{file_ext}"
        filepath = os.path.join(settings.UPLOAD_DIR, filename)
        with open(filepath, "wb") as f:
            f.write(contents)
        saved_paths.append(filepath)
        if first_filepath is None:
            first_filepath = filepath

    if not saved_paths:
        raise HTTPException(status_code=400, detail="No valid images uploaded")

    # OCR on first image only
    ocr_text = ""
    try:
        ocr_text = await extract_text(first_filepath)
    except Exception:
        pass

    parsed = None
    confidence = 0.0
    if ocr_text:
        try:
            parsed, confidence = await parse_with_llm(ocr_text)
        except Exception:
            parsed = None

    return {
        "code": 0,
        "data": {
            "ocr_text": ocr_text,
            "parsed": parsed.model_dump() if parsed else {},
            "confidence": confidence,
            "image_path": first_filepath,
            "image_paths": saved_paths,
        },
    }


@router.post("", response_model=RecordResponse, status_code=status.HTTP_201_CREATED)
async def create_record(
    data: RecordCreate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    # Verify car belongs to user
    result = await db.execute(
        select(Car).where(Car.id == data.car_id, Car.user_id == current_user.id)
    )
    car = result.scalar_one_or_none()
    if car is None:
        raise HTTPException(status_code=404, detail="Car not found")

    record = MaintenanceRecord(**data.model_dump())
    db.add(record)

    # Update car mileage if record mileage is higher
    if data.mileage and data.mileage > car.current_mileage:
        car.current_mileage = data.mileage

    await db.commit()
    await db.refresh(record)
    return record


@router.get("", response_model=RecordListResponse)
async def list_records(
    car_id: int | None = Query(None),
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    # Get user's car IDs
    car_result = await db.execute(select(Car.id).where(Car.user_id == current_user.id))
    car_ids = list(car_result.scalars().all())

    if not car_ids:
        return RecordListResponse(total=0, items=[])

    # Build query
    query = select(MaintenanceRecord).where(
        MaintenanceRecord.car_id.in_(car_ids)
    )
    count_query = select(func.count()).select_from(MaintenanceRecord).where(
        MaintenanceRecord.car_id.in_(car_ids)
    )

    if car_id:
        if car_id not in car_ids:
            return RecordListResponse(total=0, items=[])
        query = query.where(MaintenanceRecord.car_id == car_id)
        count_query = count_query.where(MaintenanceRecord.car_id == car_id)

    # Count
    total = (await db.execute(count_query)).scalar() or 0

    # Paginate
    query = query.order_by(MaintenanceRecord.date.desc()).offset((page - 1) * page_size).limit(page_size)
    result = await db.execute(query)
    records = result.scalars().all()

    return RecordListResponse(total=total, items=records)


@router.get("/{record_id}", response_model=RecordResponse)
async def get_record(
    record_id: int,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    car_result = await db.execute(select(Car.id).where(Car.user_id == current_user.id))
    car_ids = list(car_result.scalars().all())

    result = await db.execute(
        select(MaintenanceRecord).where(
            MaintenanceRecord.id == record_id,
            MaintenanceRecord.car_id.in_(car_ids),
        )
    )
    record = result.scalar_one_or_none()
    if record is None:
        raise HTTPException(status_code=404, detail="Record not found")
    return record


@router.put("/{record_id}", response_model=RecordResponse)
async def update_record(
    record_id: int,
    data: RecordUpdate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    car_result = await db.execute(select(Car.id).where(Car.user_id == current_user.id))
    car_ids = list(car_result.scalars().all())

    result = await db.execute(
        select(MaintenanceRecord).where(
            MaintenanceRecord.id == record_id,
            MaintenanceRecord.car_id.in_(car_ids),
        )
    )
    record = result.scalar_one_or_none()
    if record is None:
        raise HTTPException(status_code=404, detail="Record not found")

    update_data = data.model_dump(exclude_unset=True)
    for key, value in update_data.items():
        setattr(record, key, value)

    # Update car mileage if record mileage is higher
    if data.mileage:
        car_result = await db.execute(select(Car).where(Car.id == record.car_id))
        car = car_result.scalar_one_or_none()
        if car and data.mileage > car.current_mileage:
            car.current_mileage = data.mileage

    await db.commit()
    await db.refresh(record)
    return record


@router.delete("/{record_id}")
async def delete_record(
    record_id: int,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    car_result = await db.execute(select(Car.id).where(Car.user_id == current_user.id))
    car_ids = list(car_result.scalars().all())

    result = await db.execute(
        select(MaintenanceRecord).where(
            MaintenanceRecord.id == record_id,
            MaintenanceRecord.car_id.in_(car_ids),
        )
    )
    record = result.scalar_one_or_none()
    if record is None:
        raise HTTPException(status_code=404, detail="Record not found")

    await db.delete(record)
    await db.commit()
    return {"message": "Record deleted successfully"}