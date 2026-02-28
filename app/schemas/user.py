from pydantic import BaseModel, ConfigDict
from typing import Optional


class UserBase(BaseModel):
    name: str
    phone: Optional[str] = None


class UserCreate(UserBase):
    telegram_id: str


class UserUpdate(BaseModel):
    name: Optional[str] = None
    phone: Optional[str] = None
    is_admin: Optional[bool] = None


class UserResponse(UserBase):
    model_config = ConfigDict(from_attributes=True)

    id: int
    telegram_id: str
    is_admin: bool
