import pytest
from app.servises.tweet_service import TweetService
from app.servises.like_service import LikeService
from app.servises.follow_service import FollowService
from app.schemas.tweet import TweetCreate
from unittest.mock import AsyncMock

class TestTweetService:
    """Тесты для сервиса твитов"""

    @pytest.mark.asyncio
    async def test_create_tweet_success(self, db_session, test_user):
        """Успешное создание твита"""
        tweet_data = TweetCreate(
            content="Test tweet content",
            tweet_media_ids=None
        )

        mock_db = AsyncMock()
        mock_db.add = AsyncMock()
        mock_db.flush = AsyncMock()
        mock_db.commit = AsyncMock()
        mock_db.refresh = AsyncMock()


        result = await TweetService.create_tweet(
            db=mock_db,
            tweet_in=tweet_data,
            author_id=test_user.id
        )

        assert mock_db.add.called
        assert mock_db.commit.called
        assert mock_db.refresh.called

    @pytest.mark.asyncio
    async def test_delete_tweet_owner_success(self, db_session, test_user, test_tweet):
        """Успешное удаление твита владельцем"""
        # Мокаем базу данных
        mock_db = AsyncMock()
        mock_db.get.return_value = test_tweet
        mock_db.delete = AsyncMock()
        mock_db.commit = AsyncMock()


        result = await TweetService.delete_tweet(
            db=mock_db,
            tweet_id=test_tweet.id,
            user_id=test_user.id
        )


        assert result is True
        assert mock_db.delete.called
        assert mock_db.commit.called

    @pytest.mark.asyncio
    async def test_delete_tweet_not_owner(self, db_session, test_user, test_tweet):
        """Попытка удалить чужой твит"""
        mock_db = AsyncMock()
        mock_db.get.return_value = test_tweet
        mock_db.delete = AsyncMock()
        mock_db.commit = AsyncMock()


        result = await TweetService.delete_tweet(
            db=mock_db,
            tweet_id=test_tweet.id,
            user_id=999
        )


        assert result is False
        assert not mock_db.delete.called
        assert not mock_db.commit.called


class TestLikeService:
    """Тесты для сервиса лайков"""

    @pytest.mark.asyncio
    async def test_like_tweet_already_liked(self, db_session, test_user, test_tweet):
        """Попытка лайкнуть уже лайкнутый твит"""
        mock_db = AsyncMock()

        mock_db.execute.return_value.scalar_one_or_none.return_value = True

        result = await LikeService.like_tweet(
            db=mock_db,
            tweet_id=test_tweet.id,
            user_id=test_user.id
        )

        assert result is False
        assert not mock_db.add.called


class TestFollowService:

    @pytest.mark.asyncio
    async def test_follow_self(self, db_session, test_user):
        """Попытка подписаться на себя"""
        mock_db = AsyncMock()

        result = await FollowService.follow_user(
            db=mock_db,
            follower_id=test_user.id,
            following_id=test_user.id
        )

        assert result is False
        assert not mock_db.add.called
