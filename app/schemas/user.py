from pydantic import BaseModel, Field
from typing import List, Optional
from datetime import datetime


class UserBase(BaseModel):
    name: str = Field(..., min_length=1, max_length=100)
    bio: Optional[str] = None


class UserCreate(UserBase):
    api_key: str = Field(..., min_length=1)


class UserInDB(UserBase):
    id: int
    api_key: str
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class UserProfile(BaseModel):
    id: int
    name: str
    api_key: str
    bio: Optional[str] = None

    class Config:
        from_attributes = True


class UserProfileResponse(BaseModel):
    id: int
    name: str
    followers: List[UserProfile] = []
    following: List[UserProfile] = []

class UserDataWrapper(BaseModel):
    user: UserProfileResponse

class UserProfileResponseWrapper(BaseModel):
    data: UserDataWrapper


class User(UserInDB):
    pass