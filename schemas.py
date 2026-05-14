from pydantic import BaseModel, EmailStr
from typing import Optional, List
from enum import Enum


class UserCreate(BaseModel):
    name: str
    email: EmailStr


class UserResponse(BaseModel):
    id: int
    name: str
    email: str

    class Config:
        from_attributes = True


class BookCreate(BaseModel):
    title: str
    author_ids: List[int]
    count: int = 1


class BookResponse(BaseModel):
    id: int
    title: str

    class Config:
        from_attributes = True


class BorrowedReport(BaseModel):
    user: str
    book: str
    inventory_code: str

    class Config:
        from_attributes = True


class BookAvailabilityResponse(BaseModel):
    id: int
    title: str
    available_copies: int

    class Config:
        from_attributes = True


class BookStatus(str, Enum):
    AVAILABLE = "available"
    BORROWED = "borrowed"


class BookInstanceResponse(BaseModel):
    id: int
    inventory_code: str
    status: BookStatus
    user_id: int | None = None

    class Config:
        from_attributes = True