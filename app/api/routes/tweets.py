from typing import List
from fastapi import APIRouter, Depends, status
from sqlalchemy.ext.asyncio import AsyncSession
from app.api.dependencies import get_current_user
from app.db.session import get_db
from app.models import User
from app.schemas.tweet import TweetCreate, TweetResponse
from app.servises import LikeService
from app.servises.tweet_service import TweetService
from app.api.errors import error_response

router = APIRouter(prefix="/api/tweets", tags=["tweets"])

@router.post(
    "",
    status_code=status.HTTP_201_CREATED,
    responses={
        201: {
            "description": "Твит успешно создан",
            "content": {
                "application/json": {
                    "example": {"result": True, "tweet_id": 1}
                }
            }
        },
        400: {
            "description": "Ошибка валидации",
            "content": {
                "application/json": {
                    "example": error_response(
                        "ValidationError",
                        "Invalid tweet data"
                    )
                }
            }
        },
        401: {
            "description": "Неверный API ключ",
            "content": {
                "application/json": {
                    "example": error_response(
                        "UnauthorizedError",
                        "Invalid API key"
                    )
                }
            }
        }
    }
)
async def create_tweet(
        tweet_in: TweetCreate,
        current_user: User = Depends(get_current_user),
        db: AsyncSession = Depends(get_db),
):
    try:
        tweet = await TweetService.create_tweet(
            db=db,
            tweet_in=tweet_in,
            author_id=current_user.id
        )

        return {
            "result": True,
            "tweet_id":tweet.id
        }
    except Exception as e:
        return error_response(
            error_type="InternalError",
            error_message=str(e)
        )

@router.delete(
    "/{tweet_id}",
    responses={
        200: {
            "description": "Твит успешно удален",
            "content": {
                "application/json": {
                    "example": {"result": True}
                }
            }
        },
        403: {
            "description": "Чужой твит не удалить",
            "content": {
                "application/json": {
                    "example": error_response(
                        "ForbiddenError",
                        "You can only delete your own tweets"
                    )
                }
            }
        },
        404: {
            "description": "Твит не найден",
            "content": {
                "application/json": {
                    "example": error_response(
                        "NotFoundError",
                        "Tweet not Found"
                    )
                }
            }
        }
    }
)
async def delete_tweet(
        tweet_id: int,
        current_user: User = Depends(get_current_user),
        db = Depends(get_db)
    ):

    success = await  TweetService.delete_tweet(
        db=db,
        tweet_id=tweet_id,
        user_id=current_user.id
    )

    if not success:
        from sqlalchemy import select
        from app.models import Tweet

        result = await db.execute(
            select(Tweet).where(Tweet.id == tweet_id)
        )
        tweet = result.scalar_one_or_none()

        if not tweet:
            return error_response(
                error_type="NotFoundError",
                error_message="Tweet not found"
            )
        else:
            return error_response(
            error_type="ForbiddenError",
            error_message="You can only delete your own tweets"
        )
    return {'result': True}

@router.get(
    "",
    response_model=List[TweetResponse])
async def get_tweet_feed(
        current_user: User = Depends(get_current_user),
        db = Depends(get_db),
        skip: int=0,
        limit:int=100
):
    tweets = await TweetService.get_tweet_feed(
        db=db,
        user_id=current_user.id,
        skip=skip,
        limit=limit
    )
    return tweets

@router.post(
    "/{tweet_id}/likes",
    responses={
        200: {
            "description": "Лайк успешно поставлен",
            "content": {
                "application/json": {
                    "example": {"result": True}
                }
            }
        },
        400: {
            "description": "Твит уже лайкнут",
        },
        404: {
            "description": "Твит не найден",
        }
    }
)
async def like_tweet(
        tweet_id: int,
        current_user: User = Depends(get_current_user),
        db: AsyncSession = Depends(get_db),
):
    """Поставить лайк твиту"""

    from sqlalchemy import select
    from app.models import Tweet

    result = await db.execute(
        select(Tweet).where(Tweet.id == tweet_id)
    )
    tweet = result.scalar_one_or_none()

    if not tweet:
        return error_response(
            error_type="NotFoundError",
            error_message="Tweet not found"
        )
    success = await LikeService.like_tweet(
        db=db,
        tweet_id=tweet_id,
        user_id=current_user.id
    )

    if not success:
        return error_response(
            error_type="BadRequestError",
            error_message="Tweet already liked"
        )

    return {"result": True}

@router.delete(
    "/{tweet_id}/likes",
    responses={
        200: {
            "description": "Лайк успешно убран",
            "content": {
                "application/json": {
                    "example": {"result": True}
                }
            }
        },
        400: {
            "description": "Твит не был лайкнут",
        }
    }
)
async def unlike_tweet(
        tweet_id: int,
        current_user: User = Depends(get_current_user),
        db: AsyncSession = Depends(get_db),
):
    """Убрать лайк с твита"""
    success = await LikeService.unlike_tweet(
        db=db,
        tweet_id=tweet_id,
        user_id=current_user.id
    )

    if not success:
        return error_response(
            error_type="BadRequestError",
            error_message="Tweet not liked",
            )

    return {"result": True}



__all__=['router']


