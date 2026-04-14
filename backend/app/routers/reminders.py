from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.dependencies import get_current_user
from app.models.car import Car
from app.models.reminder import Reminder
from app.models.user import User
from app.schemas.reminder import ReminderCreate, ReminderUpdate, ReminderResponse

router = APIRouter()


@router.get("", response_model=list[ReminderResponse])
async def list_reminders(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    # Get user's car IDs
    car_result = await db.execute(select(Car.id).where(Car.user_id == current_user.id))
    car_ids = list(car_result.scalars().all())

    if not car_ids:
        return []

    result = await db.execute(
        select(Reminder).where(Reminder.car_id.in_(car_ids))
    )
    reminders = result.scalars().all()

    # Enrich with car info
    response = []
    for r in reminders:
        car_result = await db.execute(select(Car).where(Car.id == r.car_id))
        car = car_result.scalar_one_or_none()
        resp = ReminderResponse(
            id=r.id,
            car_id=r.car_id,
            reminder_type=r.reminder_type,
            target_date=r.target_date,
            target_mileage=r.target_mileage,
            is_active=r.is_active,
            last_notified_at=r.last_notified_at,
            created_at=r.created_at,
            car_brand=car.brand if car else None,
            car_model=car.model if car else None,
            car_plate_number=car.plate_number if car else None,
        )
        response.append(resp)
    return response


@router.post("", response_model=ReminderResponse, status_code=status.HTTP_201_CREATED)
async def create_reminder(
    data: ReminderCreate,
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

    reminder = Reminder(**data.model_dump())
    db.add(reminder)
    await db.commit()
    await db.refresh(reminder)

    return ReminderResponse(
        id=reminder.id,
        car_id=reminder.car_id,
        reminder_type=reminder.reminder_type,
        target_date=reminder.target_date,
        target_mileage=reminder.target_mileage,
        is_active=reminder.is_active,
        last_notified_at=reminder.last_notified_at,
        created_at=reminder.created_at,
        car_brand=car.brand,
        car_model=car.model,
        car_plate_number=car.plate_number,
    )


@router.put("/{reminder_id}", response_model=ReminderResponse)
async def update_reminder(
    reminder_id: int,
    data: ReminderUpdate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    car_result = await db.execute(select(Car.id).where(Car.user_id == current_user.id))
    car_ids = list(car_result.scalars().all())

    result = await db.execute(
        select(Reminder).where(Reminder.id == reminder_id, Reminder.car_id.in_(car_ids))
    )
    reminder = result.scalar_one_or_none()
    if reminder is None:
        raise HTTPException(status_code=404, detail="Reminder not found")

    update_data = data.model_dump(exclude_unset=True)
    for key, value in update_data.items():
        setattr(reminder, key, value)

    await db.commit()
    await db.refresh(reminder)

    car_result = await db.execute(select(Car).where(Car.id == reminder.car_id))
    car = car_result.scalar_one_or_none()

    return ReminderResponse(
        id=reminder.id,
        car_id=reminder.car_id,
        reminder_type=reminder.reminder_type,
        target_date=reminder.target_date,
        target_mileage=reminder.target_mileage,
        is_active=reminder.is_active,
        last_notified_at=reminder.last_notified_at,
        created_at=reminder.created_at,
        car_brand=car.brand if car else None,
        car_model=car.model if car else None,
        car_plate_number=car.plate_number if car else None,
    )


@router.delete("/{reminder_id}")
async def delete_reminder(
    reminder_id: int,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    car_result = await db.execute(select(Car.id).where(Car.user_id == current_user.id))
    car_ids = list(car_result.scalars().all())

    result = await db.execute(
        select(Reminder).where(Reminder.id == reminder_id, Reminder.car_id.in_(car_ids))
    )
    reminder = result.scalar_one_or_none()
    if reminder is None:
        raise HTTPException(status_code=404, detail="Reminder not found")

    await db.delete(reminder)
    await db.commit()
    return {"message": "Reminder deleted successfully"}


@router.put("/{reminder_id}/toggle", response_model=ReminderResponse)
async def toggle_reminder(
    reminder_id: int,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    car_result = await db.execute(select(Car.id).where(Car.user_id == current_user.id))
    car_ids = list(car_result.scalars().all())

    result = await db.execute(
        select(Reminder).where(Reminder.id == reminder_id, Reminder.car_id.in_(car_ids))
    )
    reminder = result.scalar_one_or_none()
    if reminder is None:
        raise HTTPException(status_code=404, detail="Reminder not found")

    reminder.is_active = not reminder.is_active
    await db.commit()
    await db.refresh(reminder)

    car_result = await db.execute(select(Car).where(Car.id == reminder.car_id))
    car = car_result.scalar_one_or_none()

    return ReminderResponse(
        id=reminder.id,
        car_id=reminder.car_id,
        reminder_type=reminder.reminder_type,
        target_date=reminder.target_date,
        target_mileage=reminder.target_mileage,
        is_active=reminder.is_active,
        last_notified_at=reminder.last_notified_at,
        created_at=reminder.created_at,
        car_brand=car.brand if car else None,
        car_model=car.model if car else None,
        car_plate_number=car.plate_number if car else None,
    )