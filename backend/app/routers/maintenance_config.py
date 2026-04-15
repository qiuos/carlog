import json

from fastapi import APIRouter, Depends
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.dependencies import get_admin_user
from app.models.config import Config
from app.models.user import User

router = APIRouter()

DEFAULT_TYPES = ["大保养", "小保养", "维修", "其他"]
DEFAULT_ITEMS = ["机油", "机滤", "空滤", "空调滤", "刹车油", "防冻液", "火花塞", "轮胎", "刹车片", "雨刮器"]


async def _get_or_create(db: AsyncSession, key: str, default: list[str]) -> list[str]:
    result = await db.execute(select(Config).where(Config.key == key))
    config = result.scalar_one_or_none()
    if config and config.value:
        return json.loads(config.value)
    config = Config(key=key, value=json.dumps(default, ensure_ascii=False))
    db.add(config)
    await db.commit()
    return default


async def _set(db: AsyncSession, key: str, values: list[str]):
    result = await db.execute(select(Config).where(Config.key == key))
    config = result.scalar_one_or_none()
    if config:
        config.value = json.dumps(values, ensure_ascii=False)
    else:
        config = Config(key=key, value=json.dumps(values, ensure_ascii=False))
        db.add(config)
    await db.commit()
    return values


# --- 公开接口（表单下拉用） ---

@router.get("/maintenance-types")
async def get_maintenance_types(db: AsyncSession = Depends(get_db)):
    return await _get_or_create(db, "maintenance_types", DEFAULT_TYPES)


@router.get("/maintenance-items")
async def get_maintenance_items(db: AsyncSession = Depends(get_db)):
    return await _get_or_create(db, "maintenance_items", DEFAULT_ITEMS)


# --- 管理接口 ---

@router.put("/maintenance-types")
async def update_maintenance_types(
    types: list[str],
    admin: User = Depends(get_admin_user),
    db: AsyncSession = Depends(get_db),
):
    return await _set(db, "maintenance_types", types)


@router.put("/maintenance-items")
async def update_maintenance_items(
    items: list[str],
    admin: User = Depends(get_admin_user),
    db: AsyncSession = Depends(get_db),
):
    return await _set(db, "maintenance_items", items)
