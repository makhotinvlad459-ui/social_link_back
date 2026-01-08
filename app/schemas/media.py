from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime

class MediaBase(BaseModel):
    filename: str
    mime_type: str

class MediaCreate(MediaBase):
    filepath: str
    size: int

class MediaInDB(MediaBase):
    id: int
    filepath: str
    size: int
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class MediaResponse(BaseModel):
    result: bool = True
    media_id: int


class Media(MediaInDB):
    pass

