from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select, delete as sa_delete
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.dependencies import get_admin_user
from app.models.car import Car
from app.models.config import Config
from app.models.maintenance_record import MaintenanceRecord
from app.models.reminder import Reminder
from app.models.user import User
from app.schemas.auth import AdminResetPasswordRequest, RegisterRequest, UserResponse
from app.schemas.config import ConfigItem, ConfigUpdate, ConfigResponse
from app.services.auth import register_user, reset_password_by_admin

router = APIRouter()


# --- 系统配置 ---

@router.get("/config", response_model=list[ConfigResponse])
async def get_configs(
    admin: User = Depends(get_admin_user),
    db: AsyncSession = Depends(get_db),
):
    result = await db.execute(select(Config))
    return result.scalars().all()


@router.put("/config", response_model=list[ConfigResponse])
async def update_configs(
    data: ConfigUpdate,
    admin: User = Depends(get_admin_user),
    db: AsyncSession = Depends(get_db),
):
    for item in data.configs:
        result = await db.execute(select(Config).where(Config.key == item.key))
        config = result.scalar_one_or_none()
        if config:
            config.value = item.value
            if item.description:
                config.description = item.description
        else:
            config = Config(
                key=item.key,
                value=item.value,
                description=item.description,
            )
            db.add(config)

    await db.commit()

    result = await db.execute(select(Config))
    return result.scalars().all()


# --- 用户管理 ---

@router.get("/users", response_model=list[UserResponse])
async def list_users(
    admin: User = Depends(get_admin_user),
    db: AsyncSession = Depends(get_db),
):
    result = await db.execute(
        select(User).order_by(User.id)
    )
    return result.scalars().all()


@router.post("/users", response_model=UserResponse)
async def create_user(
    request: RegisterRequest,
    admin: User = Depends(get_admin_user),
    db: AsyncSession = Depends(get_db),
):
    try:
        user = await register_user(db, request.username, request.password, request.nickname)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    return user


@router.put("/users/{user_id}/reset-password")
async def admin_reset_password(
    user_id: int,
    request: AdminResetPasswordRequest,
    admin: User = Depends(get_admin_user),
    db: AsyncSession = Depends(get_db),
):
    if user_id == admin.id:
        raise HTTPException(status_code=400, detail="不能重置自己的密码，请使用修改密码功能")
    try:
        await reset_password_by_admin(db, user_id, request.new_password)
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
    return {"message": "密码重置成功"}


@router.put("/users/{user_id}/toggle-admin", response_model=UserResponse)
async def toggle_admin(
    user_id: int,
    admin: User = Depends(get_admin_user),
    db: AsyncSession = Depends(get_db),
):
    if user_id == admin.id:
        raise HTTPException(status_code=400, detail="不能修改自己的管理员状态")

    result = await db.execute(select(User).where(User.id == user_id))
    user = result.scalar_one_or_none()
    if user is None:
        raise HTTPException(status_code=404, detail="用户不存在")

    user.is_admin = not user.is_admin
    await db.commit()
    await db.refresh(user)
    return user


@router.delete("/users/{user_id}")
async def delete_user(
    user_id: int,
    admin: User = Depends(get_admin_user),
    db: AsyncSession = Depends(get_db),
):
    if user_id == admin.id:
        raise HTTPException(status_code=400, detail="不能删除自己的账号")

    result = await db.execute(select(User).where(User.id == user_id))
    user = result.scalar_one_or_none()
    if user is None:
        raise HTTPException(status_code=404, detail="用户不存在")

    # 获取用户的所有车辆
    car_result = await db.execute(select(Car.id).where(Car.user_id == user_id))
    car_ids = list(car_result.scalars().all())

    # 级联删除：保养记录 → 提醒 → 车辆 → 用户
    if car_ids:
        await db.execute(
            sa_delete(MaintenanceRecord).where(MaintenanceRecord.car_id.in_(car_ids))
        )
        await db.execute(
            sa_delete(Reminder).where(Reminder.car_id.in_(car_ids))
        )
        await db.execute(
            sa_delete(Car).where(Car.user_id == user_id)
        )

    await db.delete(user)
    await db.commit()
    return {"message": "用户已删除"}