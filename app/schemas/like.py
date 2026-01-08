from pydantic import BaseModel
from datetime import datetime

class LikeBase(BaseModel):
    tweet_id: int

class LikeCreate(LikeBase):
    pass

class LikeInDB(LikeBase):
    id: int
    user_id: int
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class LikeResponse(BaseModel):
    id: int
    user_id: int
    tweet_id: int
    created_at: datetime


class Like(LikeInDB):
    pass