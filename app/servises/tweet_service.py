from typing import List, Optional
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, desc, func
from app.models import Tweet
from app.models import Like
from app.models import User
from app.models import Media
from app.models import TweetMedia
from app.schemas.tweet import TweetCreate, TweetResponse, TweetAttachment, TweetLikeInfo
from app.schemas.user import UserProfile




class TweetService:
    @staticmethod
    async def create_tweet(
            db: AsyncSession,
            *,
            tweet_in: TweetCreate,
            author_id: int
    ) -> Tweet:

        tweet_data = tweet_in.model_dump(exclude={"tweet_media_ids"})
        tweet = Tweet(**tweet_data, author_id=author_id)

        db.add(tweet)
        await db.flush()


        if tweet_in.tweet_media_ids:
            for media_id in tweet_in.tweet_media_ids:
                media = await db.get(Media, media_id)
                if media:
                    tweet_media = TweetMedia(tweet_id=tweet.id, media_id=media_id)
                    db.add(tweet_media)

        await db.commit()
        await db.refresh(tweet)
        return tweet

    @staticmethod
    async def delete_tweet(
            db: AsyncSession,
            *,
            tweet_id: int,
            user_id: int
    ) -> bool:

        tweet = await db.get(Tweet, tweet_id)

        if not tweet:
            return False

        if tweet.author_id != user_id:
            return False

        await db.delete(tweet)
        await db.commit()
        return True

    @staticmethod
    async def get_tweet_feed(
            db: AsyncSession,
            *,
            user_id: int,
            skip: int = 0,
            limit: int = 100
    ) -> List[TweetResponse]:
        """Получить ленту твитов (от пользователей, на которых подписан текущий)"""
        from app.models import Follower
        from sqlalchemy.orm import selectinload

        following_subquery = (
            select(Follower.following_id)
            .where(Follower.follower_id == user_id)
        ).subquery()

        stmt = (
            select(Tweet)
            .options(
                selectinload(Tweet.author),
                selectinload(Tweet.tweet_media).selectinload(TweetMedia.media),
                selectinload(Tweet.likes).selectinload(Like.user)
            )
            .join(User, Tweet.author_id == User.id)
            .where(Tweet.author_id.in_(following_subquery))
            .order_by(desc(Tweet.created_at))
            .offset(skip)
            .limit(limit)
        )

        result = await db.execute(stmt)
        tweets = result.scalars().all()

        tweet_responses = []
        for tweet in tweets:

            attachments = []
            if tweet.tweet_media:
                for tm in tweet.tweet_media:
                    if tm.media:
                        attachments.append(
                            TweetAttachment(
                                filename=tm.media.filename,
                                filepath=tm.media.filepath,
                                mime_type=tm.media.mime_type,
                                size=tm.media.size
                            )
                        )


            likes = []
            if tweet.likes:
                for like in tweet.likes:
                    if like.user:
                        likes.append(
                            TweetLikeInfo(
                                user_id=like.user.id,
                                name=like.user.name,
                                api_key=like.user.api_key,
                                bio=like.user.bio
                            )
                        )


            author_profile = UserProfile(
                id=tweet.author.id,
                name=tweet.author.name,
                api_key=tweet.author.api_key,
                bio=tweet.author.bio
            )

            tweet_response = TweetResponse(
                id=tweet.id,
                content=tweet.content,
                attachments=attachments,
                author=author_profile,
                likes=likes
            )

            tweet_responses.append(tweet_response)

        return [tweet.model_dump() for tweet in tweet_responses]