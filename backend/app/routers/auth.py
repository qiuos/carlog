from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.dependencies import get_current_user
from app.models.user import User
from app.schemas.auth import (
    ChangePasswordRequest,
    LoginRequest,
    LoginResponse,
    UpdateProfileRequest,
    UserResponse,
)
from app.services.auth import login_user, change_password
from app.utils.security import create_access_token

router = APIRouter()


@router.post("/login", response_model=LoginResponse)
async def login(request: LoginRequest, db: AsyncSession = Depends(get_db)):
    try:
        user = await login_user(db, request.username, request.password)
    except ValueError as e:
        raise HTTPException(status_code=401, detail=str(e))
    token = create_access_token(data={"sub": str(user.id)})
    return LoginResponse(access_token=token, user=user)


@router.post("/logout")
async def logout(current_user: User = Depends(get_current_user)):
    return {"message": "退出登录成功"}


@router.put("/profile", response_model=UserResponse)
async def update_profile(
    request: UpdateProfileRequest,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    if request.nickname is not None:
        current_user.nickname = request.nickname
    if request.notification_email is not None:
        current_user.notification_email = request.notification_email
    await db.commit()
    await db.refresh(current_user)
    return current_user


@router.put("/change-password")
async def change_password_endpoint(
    request: ChangePasswordRequest,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    try:
        await change_password(db, current_user, request.old_password, request.new_password)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    return {"message": "密码修改成功"}