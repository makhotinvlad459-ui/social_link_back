from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select,  and_
from app.models import Like

class LikeService:
    @staticmethod
    async def like_tweet(
            db: AsyncSession,
            *,
            tweet_id: int,
            user_id: int,
    )->bool:
        existing_like = await db.execute(
            select(Like).where(
                and_(
                    Like.tweet_id == tweet_id,
                    Like.user_id == user_id
                )
            )
        )

        if existing_like.scalar_one_or_none():
            return False

        like = Like(tweet_id=tweet_id, user_id=user_id)
        db.add(like)
        await db.commit()
        return True

    @staticmethod
    async def unlike_tweet(db, *, tweet_id, user_id):
        result = await db.execute(
            select(Like).where(
                and_(
                    Like.tweet_id == tweet_id,
                    Like.user_id == user_id
                )
            )
        )

        like = result.scalar_one_or_none()
        if not like:
            return False

        await db.delete(like)
        await db.commit()
        return True