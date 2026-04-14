from datetime import datetime
from pydantic import BaseModel, field_validator


class RegisterRequest(BaseModel):
    username: str
    password: str
    nickname: str | None = None

    @field_validator("username")
    @classmethod
    def validate_username(cls, v):
        if len(v) < 3 or len(v) > 50:
            raise ValueError("用户名长度需在 3-50 之间")
        if not v.replace("_", "").replace("-", "").isalnum():
            raise ValueError("用户名只允许字母、数字、下划线和连字符")
        return v

    @field_validator("password")
    @classmethod
    def validate_password(cls, v):
        if len(v) < 6:
            raise ValueError("密码至少 6 位")
        return v


class LoginRequest(BaseModel):
    username: str
    password: str


class ChangePasswordRequest(BaseModel):
    old_password: str
    new_password: str

    @field_validator("new_password")
    @classmethod
    def validate_new_password(cls, v):
        if len(v) < 6:
            raise ValueError("密码至少 6 位")
        return v


class UpdateProfileRequest(BaseModel):
    nickname: str | None = None
    notification_email: str | None = None


class AdminResetPasswordRequest(BaseModel):
    new_password: str

    @field_validator("new_password")
    @classmethod
    def validate_new_password(cls, v):
        if len(v) < 6:
            raise ValueError("密码至少 6 位")
        return v


class UserResponse(BaseModel):
    id: int
    username: str
    nickname: str | None
    is_admin: bool
    notification_email: str | None
    created_at: datetime | None

    model_config = {"from_attributes": True}


class LoginResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: UserResponse