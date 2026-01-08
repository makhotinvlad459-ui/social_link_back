from fastapi import APIRouter
from fastapi.params import Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.dependencies import get_current_user
from app.api.errors import error_response
from app.db.session import get_db
from app.models import Follower
from app.schemas.user import UserProfile,UserProfileResponseWrapper, UserProfileResponse, UserDataWrapper
from app.models import User
from sqlalchemy import select

from app.servises import FollowService

router = APIRouter(prefix="/api/users", tags=["users"])


@router.get("/me",
            response_model=UserProfileResponseWrapper
            )
async def get_current_user_profile(
        current_user: User = Depends(get_current_user),
        db=Depends(get_db)
):
    """Получить профиль текущего пользователя"""
    try:
        followers_result = await db.execute(
            select(User)
            .join(Follower, User.id == Follower.follower_id)
            .where(Follower.following_id == current_user.id)
        )
        followers = followers_result.scalars().all()

        following_result = await db.execute(
            select(User)
            .join(Follower, User.id == Follower.following_id)
            .where(Follower.follower_id == current_user.id)
        )
        following = following_result.scalars().all()


        followers_profiles = [
            UserProfile(
                id=user.id,
                name=user.name,
                api_key=user.api_key,
                bio=user.bio
            )
            for user in followers
        ]


        following_profiles = [
            UserProfile(
                id=user.id,
                name=user.name,
                api_key=user.api_key,
                bio=user.bio
            )
            for user in following
        ]

        return UserProfileResponseWrapper(
            data=UserDataWrapper(
                user=UserProfileResponse(
                    id=current_user.id,
                    name=current_user.name,
                    followers=followers_profiles,
                    following=following_profiles
                )
            )
        )

    except Exception as e:
        return error_response(
            error_type="InternalError",
            error_message=str(e)
        )

@router.get(
    "/{user_id}",
    response_model=UserProfileResponseWrapper
)
async def get_user_profile(user_id: int, db = Depends(get_db)):
    """Получить профиль пользователя по ID"""
    user = await db.get(User, user_id)
    if not user:
        return error_response(
            error_type="NotFoundError",
            error_message="User not found"
        )
    followers_result = await  db.execute(
        select(User)
        .join(Follower, User.id == Follower.follower_id)
        .where(Follower.following_id == user_id)
    )
    followers = followers_result.scalars().all()

    followings_result = await db.execute(
        select(User)
        .join(Follower, User.id == Follower.following_id)
        .where(Follower.follower_id == user_id)
    )
    following = followings_result.scalars().all()

    followers_profiles = [
        UserProfile(id=user.id, name=user.name,api_key=user.api_key, bio=user.bio)
        for user in followers
    ]

    following_profiles = [
        UserProfile(id=user.id, name=user.name,api_key=user.api_key, bio=user.bio)
        for user in following
    ]

    return UserProfileResponseWrapper(
        data=UserDataWrapper(
            user=UserProfileResponse(
                id=user.id,
                name=user.name,
                followers=followers_profiles,
                following=following_profiles
            )
        )
    )


@router.post(
    "/{user_id}/follow",
    responses={
        200: {
            "description": "Успешно подписался",
            "content": {
                "application/json": {
                    "example": {"result": True}
                }
            }
        },
        400: {
            "description": "Нельзя подписаться на себя или уже подписан",
        }
    }
)
async def follow_user(
        user_id: int,
        current_user = Depends(get_current_user),
        db: AsyncSession = Depends(get_db)
):
    """Подписаться на пользователя"""
    success = await FollowService.follow_user(
        db=db,
        follower_id=current_user.id,
        following_id=user_id
    )

    if not success:
        if current_user.id == user_id:
            return error_response(
                error_type="BadRequestError",
                error_message="Cannot follow yourself"
            )
        user_to_follow = await db.get(User, user_id)
        if not user_to_follow:
            return error_response(
                error_type="NotFoundError",
                error_message="User not found"
            )

        return error_response(
            error_type="BadRequestError",
            error_message="Already following this user"
        )

    return {"result": True}



@router.delete(
    "/{user_id}/follow",
    responses={
        200: {
            "description": "Успешно отписался",
            "content": {
                "application/json": {
                    "example": {"result": True}
                }
            }
        },
        400: {
            "description": "Не был подписан",
        }
    }
)
async def unfollow_user(
        user_id: int,
        current_user = Depends(get_current_user),
        db: AsyncSession = Depends(get_db)
):
    """Отписаться от пользователя"""
    success = await FollowService.unfollow_user(
        db=db,
        follower_id=current_user.id,
        following_id=user_id
    )
    if not success:
        return error_response(
            error_type="BadRequestError",
            error_message="Not following this user"
        )

    return {"result": True}


__all__ = ["router"]