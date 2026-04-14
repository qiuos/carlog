from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.dependencies import get_current_user
from app.models.car import Car
from app.models.user import User
from app.schemas.car import CarCreate, CarUpdate, CarResponse

router = APIRouter()


@router.get("", response_model=list[CarResponse])
async def list_cars(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    result = await db.execute(select(Car).where(Car.user_id == current_user.id))
    return result.scalars().all()


@router.post("", response_model=CarResponse, status_code=status.HTTP_201_CREATED)
async def create_car(
    data: CarCreate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    # If this is user's first car or marked as default, handle default logic
    if data.current_mileage is None:
        data.current_mileage = 0

    car = Car(user_id=current_user.id, **data.model_dump())
    # If this is the first car, set it as default
    result = await db.execute(select(Car).where(Car.user_id == current_user.id))
    if result.scalar_one_or_none() is None:
        car.is_default = True

    db.add(car)
    await db.commit()
    await db.refresh(car)
    return car


@router.get("/{car_id}", response_model=CarResponse)
async def get_car(
    car_id: int,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    result = await db.execute(
        select(Car).where(Car.id == car_id, Car.user_id == current_user.id)
    )
    car = result.scalar_one_or_none()
    if car is None:
        raise HTTPException(status_code=404, detail="Car not found")
    return car


@router.put("/{car_id}", response_model=CarResponse)
async def update_car(
    car_id: int,
    data: CarUpdate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    result = await db.execute(
        select(Car).where(Car.id == car_id, Car.user_id == current_user.id)
    )
    car = result.scalar_one_or_none()
    if car is None:
        raise HTTPException(status_code=404, detail="Car not found")

    update_data = data.model_dump(exclude_unset=True)
    for key, value in update_data.items():
        setattr(car, key, value)

    await db.commit()
    await db.refresh(car)
    return car


@router.delete("/{car_id}")
async def delete_car(
    car_id: int,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    result = await db.execute(
        select(Car).where(Car.id == car_id, Car.user_id == current_user.id)
    )
    car = result.scalar_one_or_none()
    if car is None:
        raise HTTPException(status_code=404, detail="Car not found")

    await db.delete(car)
    await db.commit()
    return {"message": "Car deleted successfully"}


@router.post("/{car_id}/set-default", response_model=CarResponse)
async def set_default_car(
    car_id: int,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    # Verify car belongs to user
    result = await db.execute(
        select(Car).where(Car.id == car_id, Car.user_id == current_user.id)
    )
    car = result.scalar_one_or_none()
    if car is None:
        raise HTTPException(status_code=404, detail="Car not found")

    # Unset all defaults for this user
    result = await db.execute(select(Car).where(Car.user_id == current_user.id))
    for c in result.scalars().all():
        c.is_default = False

    # Set this car as default
    car.is_default = True
    await db.commit()
    await db.refresh(car)
    return car