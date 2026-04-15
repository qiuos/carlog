from contextlib import asynccontextmanager

from fastapi import FastAPI
from sqlalchemy import select

from app.database import async_session, init_db
from app.models.user import User
from app.models.car import Car
from app.models.maintenance_record import MaintenanceRecord
from app.models.reminder import Reminder
from app.models.config import Config
from app.routers import auth, cars, records, reminders, stats, admin, maintenance_config
from app.utils.security import hash_password
from app.config import settings
from fastapi.staticfiles import StaticFiles
import os


async def create_admin_user():
    """Create admin user on first startup if not exists."""
    async with async_session() as db:
        result = await db.execute(
            select(User).where(User.username == settings.ADMIN_USERNAME)
        )
        if result.scalar_one_or_none() is None:
            admin = User(
                username=settings.ADMIN_USERNAME,
                password_hash=hash_password(settings.ADMIN_PASSWORD),
                nickname="管理员",
                is_admin=True,
            )
            db.add(admin)
            await db.commit()
            print(f"Admin user created: {settings.ADMIN_USERNAME}")


@asynccontextmanager
async def lifespan(app: FastAPI):
    await init_db()
    await create_admin_user()
    yield


app = FastAPI(
    title="CarLog API",
    description="汽车保养记录管理 API",
    version="1.0.0",
    lifespan=lifespan,
)

app.include_router(auth.router, prefix="/api/auth", tags=["认证"])
app.include_router(cars.router, prefix="/api/cars", tags=["车辆"])
app.include_router(records.router, prefix="/api/records", tags=["保养记录"])
app.include_router(reminders.router, prefix="/api/reminders", tags=["提醒"])
app.include_router(stats.router, prefix="/api/stats", tags=["统计"])
app.include_router(admin.router, prefix="/api/admin", tags=["管理"])
app.include_router(maintenance_config.router, prefix="/api/config", tags=["保养配置"])


@app.get("/api/health")
async def health_check():
    return {"status": "ok"}


os.makedirs(settings.UPLOAD_DIR, exist_ok=True)
app.mount("/uploads", StaticFiles(directory=settings.UPLOAD_DIR), name="uploads")