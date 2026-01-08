from pydantic import BaseModel, Field
from typing import List, Optional
from datetime import datetime
from .user import UserProfile

class TweetBase(BaseModel):
    content: str = Field(...,min_length=1, max_length=280)

class TweetCreate(TweetBase):
    tweet_media_ids: Optional[List[int]]=None


class TweetInDB(TweetBase):
    id: int
    author_id: int
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class TweetAttachment(BaseModel):
    filename: str
    filepath: str
    mime_type: str
    size: int

    class Config:
        from_attributes = True

class TweetLikeInfo(BaseModel):
    user_id: int
    name: str
    api_key: str  # Добавлено из логов
    bio: Optional[str] = None

    class Config:
        from_attributes = True


class TweetResponse(BaseModel):
    id: int
    content: str
    attachments: List[TweetAttachment] = []
    author: UserProfile
    likes: List[TweetLikeInfo] = []

    class Config:
        from_attributes = True

class Tweet(TweetInDB):
    pass