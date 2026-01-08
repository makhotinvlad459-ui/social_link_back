import pytest
from httpx import AsyncClient


class TestUsersAPI:
    """Тесты для API пользователей"""

    @pytest.mark.asyncio
    async def test_get_current_user_profile(
            self, async_client: AsyncClient, api_key_header: dict
    ):
        """Тест получения профиля текущего пользователя"""
        response = await async_client.get(
            "/api/users/me",
            headers=api_key_header
        )

        assert response.status_code == 200
        data = response.json()

        assert "data" in data
        assert "user" in data["data"]

        user_data = data["data"]["user"]

        assert "id" in user_data
        assert "name" in user_data
        assert "followers" in user_data
        assert "following" in user_data
        assert isinstance(user_data["followers"], list)
        assert isinstance(user_data["following"], list)

    @pytest.mark.asyncio
    async def test_follow_self(
            self, async_client: AsyncClient,
            api_key_header: dict, test_user
    ):
        """Тест попытки подписаться на себя"""
        response = await async_client.post(
            f"/api/users/{test_user.id}/follow",
            headers=api_key_header
        )

        assert response.status_code in [200, 400]
        data = response.json()
        assert data["result"] is False
        assert "error_type" in data