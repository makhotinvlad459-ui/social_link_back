from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, and_
from app.models import Follower
from app.models import User


class FollowService:
    @staticmethod
    async def follow_user(
            db: AsyncSession,
            *,
            follower_id: int,
            following_id: int
    ) -> bool:

        if follower_id == following_id:
            return False

        user_to_follow = await db.get(User, following_id)
        if not user_to_follow:
            return False

        existing_follow = await db.execute(
            select(Follower).where(
                and_(
                    Follower.follower_id == follower_id,
                    Follower.following_id == following_id
                )
            )
        )

        if existing_follow.scalar_one_or_none():
            return False
        #создание подписки
        follow = Follower(follower_id=follower_id, following_id=following_id)
        db.add(follow)
        return True

    @staticmethod
    async def unfollow_user(
            db: AsyncSession,
            *,
            follower_id: int,
            following_id: int
    ) ->bool:

        result = await db.execute(
            select(Follower).where(
                and_(
                    Follower.follower_id == follower_id,
                    Follower.following_id == following_id
                )
            )
        )
        follow = result.scalar_one_or_none()

        if not follow:
            return False

        await db.delete(follow)
        await db.commit()
        return True
