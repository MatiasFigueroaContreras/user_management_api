from datetime import datetime
import enum
from typing import Optional
from pydantic import BaseModel, Field, EmailStr


class UserRole(str, enum.Enum):
    ADMIN = "admin"
    USER = "user"
    GUEST = "guest"


class UserResponse(BaseModel):
    id: int
    username: str
    email: str
    first_name: str
    last_name: str
    role: str
    created_at: datetime
    updated_at: datetime
    active: bool

    class ConfigDict:
        from_attributes = True


class UserCreate(BaseModel):
    username: str = Field(..., min_length=3, max_length=50,
                          description="User's unique username")
    email: EmailStr = Field(..., max_length=100,
                            description="User's email address")
    first_name: str = Field(..., min_length=1, max_length=50,
                            description="User's first name")
    last_name: str = Field(..., min_length=1, max_length=50,
                           description="User's last name")
    role: UserRole = Field(default=UserRole.USER,
                           description="User role")
    active: bool = Field(default=True, description="User active status")


class UserUpdate(BaseModel):
    username: Optional[str] = Field(default=None, min_length=3, max_length=50,
                                 description="User's unique username")
    email: Optional[EmailStr] = Field(default=None, max_length=100,
                                   description="User's email address")
    first_name: Optional[str] = Field(default=None, min_length=1, max_length=50,
                                 description="User's first name")
    last_name: Optional[str] = Field(default=None, min_length=1, max_length=50,
                                description="User's last name")
    role: Optional[UserRole] = Field(default=None, description="User role")
    active: Optional[bool] = Field(
        default=None, description="User active status")
