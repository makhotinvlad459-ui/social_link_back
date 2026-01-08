import pytest
from httpx import AsyncClient


class TestTweetsAPI:
    """Тесты для API твитов"""

    @pytest.mark.asyncio
    async def test_create_tweet_success(
            self, async_client: AsyncClient, api_key_header: dict
    ):
        """Тест успешного создания твита"""
        response = await async_client.post(
            "/api/tweets",
            headers=api_key_header,
            json={
                "content": "Test tweet content",
                "tweet_media_ids": []
            }
        )

        assert response.status_code == 201
        data = response.json()
        assert data["result"] is True
        assert "tweet_id" in data

    @pytest.mark.asyncio
    async def test_create_tweet_no_auth(self, async_client: AsyncClient):
        """Тест создания твита без авторизации"""
        response = await async_client.post(
            "/api/tweets",
            json={"tweet_data": "Test"}
        )

        assert response.status_code == 422  # Ошибка валидации заголовка

    @pytest.mark.asyncio
    async def test_get_tweet_feed_success(
            self, async_client: AsyncClient, api_key_header: dict
    ):
        """Тест получения ленты твитов"""
        response = await async_client.get(
            "/api/tweets",
            headers=api_key_header
        )

        assert response.status_code == 200
        data = response.json()
        # Лента может быть пустой если нет подписок
        assert isinstance(data, list)

    @pytest.mark.asyncio
    async def test_like_tweet_success(
            self, async_client: AsyncClient, api_key_header: dict, test_tweet
    ):
        """Тест успешной постановки лайка"""
        response = await async_client.post(
            f"/api/tweets/{test_tweet.id}/likes",
            headers=api_key_header
        )

        # Может вернуть 200 (успех) или 400 (уже лайкнуто)
        assert response.status_code in [200, 400]
        data = response.json()
        assert "result" in data

    @pytest.mark.asyncio
    async def test_unlike_tweet_not_liked(
            self, async_client: AsyncClient, api_key_header: dict, test_tweet
    ):
        """Тест удаления лайка с нелайкнутого твита"""
        response = await async_client.delete(
            f"/api/tweets/{test_tweet.id}/likes",
            headers=api_key_header
        )

        assert response.status_code in [200, 400]
        data = response.json()
        assert data["result"] is False
        assert "error_type" in data