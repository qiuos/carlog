from fastapi import APIRouter, Depends, Query
from sqlalchemy import select, func, case
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.dependencies import get_current_user
from app.models.car import Car
from app.models.maintenance_record import MaintenanceRecord
from app.models.user import User
from app.schemas.stats import (
    CostTrendItem,
    CostTrendResponse,
    TypeDistributionItem,
    TypeDistributionResponse,
    MileageTrendItem,
    MileageTrendResponse,
    StatsSummary,
)

router = APIRouter()


@router.get("/cost-trend", response_model=CostTrendResponse)
async def get_cost_trend(
    car_id: int | None = Query(None),
    period: str = Query("month", regex="^(month|year)$"),
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    car_result = await db.execute(select(Car.id).where(Car.user_id == current_user.id))
    car_ids = list(car_result.scalars().all())
    if not car_ids:
        return CostTrendResponse(items=[])

    query = select(MaintenanceRecord).where(MaintenanceRecord.car_id.in_(car_ids))
    if car_id and car_id in car_ids:
        query = query.where(MaintenanceRecord.car_id == car_id)

    result = await db.execute(query.order_by(MaintenanceRecord.date))
    records = result.scalars().all()

    # Group by period
    trend_data: dict[str, float] = {}
    trend_count: dict[str, int] = {}
    for r in records:
        if r.date and r.cost:
            if period == "month":
                key = r.date.strftime("%Y-%m")
            else:
                key = str(r.date.year)
            trend_data[key] = trend_data.get(key, 0) + float(r.cost)
            trend_count[key] = trend_count.get(key, 0) + 1

    items = [
        CostTrendItem(period=k, total_cost=round(v, 2), count=trend_count[k])
        for k, v in sorted(trend_data.items())
    ]
    return CostTrendResponse(items=items)


@router.get("/type-distribution", response_model=TypeDistributionResponse)
async def get_type_distribution(
    car_id: int | None = Query(None),
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    car_result = await db.execute(select(Car.id).where(Car.user_id == current_user.id))
    car_ids = list(car_result.scalars().all())
    if not car_ids:
        return TypeDistributionResponse(items=[])

    query = select(MaintenanceRecord).where(MaintenanceRecord.car_id.in_(car_ids))
    if car_id and car_id in car_ids:
        query = query.where(MaintenanceRecord.car_id == car_id)

    result = await db.execute(query)
    records = result.scalars().all()

    dist: dict[str, dict] = {}
    for r in records:
        mtype = r.maintenance_type or "其他"
        if mtype not in dist:
            dist[mtype] = {"count": 0, "total_cost": 0.0}
        dist[mtype]["count"] += 1
        if r.cost:
            dist[mtype]["total_cost"] += float(r.cost)

    items = [
        TypeDistributionItem(
            maintenance_type=k,
            count=v["count"],
            total_cost=round(v["total_cost"], 2),
        )
        for k, v in dist.items()
    ]
    return TypeDistributionResponse(items=items)


@router.get("/mileage-trend", response_model=MileageTrendResponse)
async def get_mileage_trend(
    car_id: int | None = Query(None),
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    car_result = await db.execute(select(Car.id).where(Car.user_id == current_user.id))
    car_ids = list(car_result.scalars().all())
    if not car_ids:
        return MileageTrendResponse(items=[])

    query = select(MaintenanceRecord).where(
        MaintenanceRecord.car_id.in_(car_ids),
        MaintenanceRecord.mileage.isnot(None),
    )
    if car_id and car_id in car_ids:
        query = query.where(MaintenanceRecord.car_id == car_id)

    result = await db.execute(query.order_by(MaintenanceRecord.date))
    records = result.scalars().all()

    items = []
    for r in records:
        car_result = await db.execute(select(Car).where(Car.id == r.car_id))
        car = car_result.scalar_one_or_none()
        items.append(
            MileageTrendItem(
                date=str(r.date) if r.date else "",
                mileage=r.mileage or 0,
                car_brand=car.brand if car else None,
                car_model=car.model if car else None,
            )
        )
    return MileageTrendResponse(items=items)


@router.get("/summary", response_model=StatsSummary)
async def get_summary(
    car_id: int | None = Query(None),
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    car_result = await db.execute(select(Car.id).where(Car.user_id == current_user.id))
    car_ids = list(car_result.scalars().all())

    total_cars = len(car_ids)
    if not car_ids:
        return StatsSummary(
            total_cost=0, total_records=0, average_cost=0, total_cars=0
        )

    query = select(MaintenanceRecord).where(MaintenanceRecord.car_id.in_(car_ids))
    if car_id and car_id in car_ids:
        query = query.where(MaintenanceRecord.car_id == car_id)

    result = await db.execute(query)
    records = result.scalars().all()

    total_cost = sum(float(r.cost) for r in records if r.cost)
    total_records = len(records)
    average_cost = round(total_cost / total_records, 2) if total_records > 0 else 0

    return StatsSummary(
        total_cost=round(total_cost, 2),
        total_records=total_records,
        average_cost=average_cost,
        total_cars=total_cars,
    )