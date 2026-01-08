from pydantic import BaseModel
from datetime import datetime


class FollowerBase(BaseModel):
    following_id: int


class FollowerCreate(FollowerBase):
    pass


class FollowerInDB(FollowerBase):
    id: int
    follower_id: int
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class Follower(FollowerInDB):
    pass