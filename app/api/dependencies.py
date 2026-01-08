from typing import AsyncGenerator
from fastapi import Depends, HTTPException, Header
from sqlalchemy.ext.asyncio import AsyncSession
from app.core.config import settings
from app.db.session import get_db
from app.models import User
from app.crud.base import CRUDBase

user_crud = CRUDBase(User)


async def get_current_user(
        api_key: str = Header(..., alias=settings.API_KEY_HEADER),
        db: AsyncSession = Depends(get_db),
) -> User:

    user = await user_crud.get_by_field(db, field_name='api_key', value=api_key)

    if user is None:
        raise HTTPException(
            status_code=401,
            detail='Invalid Api key'
        )
    return user