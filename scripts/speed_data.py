import asyncio
import sys
from pathlib import Path


sys.path.append(str(Path(__file__).parent.parent))

from sqlalchemy.ext.asyncio import AsyncSession
from app.db.session import AsyncSessionLocal
from app.models import User
from app.models import Tweet
from app.models import Follower


async def seed_database():
    """Заполнить базу данных тестовыми данными"""
    async with AsyncSessionLocal() as db:
        # Создаем тестовых пользователей
        users = [
            User(name="Алексей Иванов", api_key="user1_key", bio="Разработчик"),
            User(name="Мария Петрова", api_key="user2_key", bio="Дизайнер"),
            User(name="Иван Сидоров", api_key="user3_key", bio="Менеджер"),
            User(name="Ольга Васильева", api_key="user4_key", bio="Тестировщик"),
            User(name="Дмитрий Козлов", api_key="user5_key", bio="Аналитик"),
        ]

        for user in users:
            db.add(user)

        await db.commit()


        for user in users:
            await db.refresh(user)

        # Создаем твиты
        tweets = [
            Tweet(
                content="Сегодня отличный день для кодинга! #разработка",
                author_id=users[0].id
            ),
            Tweet(
                content="Новый дизайн интерфейса готов. Что думаете?",
                author_id=users[1].id
            ),
            Tweet(
                content="Успешно завершили спринт! Все молодцы!",
                author_id=users[2].id
            ),
            Tweet(
                content="Обнаружил интересный баг в коде...",
                author_id=users[3].id
            ),
            Tweet(
                content="Аналитика показывает рост пользователей на 15%!",
                author_id=users[4].id
            ),
            Tweet(
                content="Кто пойдет на обеде в столовую?",
                author_id=users[0].id
            ),
        ]

        for tweet in tweets:
            db.add(tweet)

        await db.commit()

        # Создаем подписки
        followers = [
            Follower(follower_id=users[1].id, following_id=users[0].id),
            Follower(follower_id=users[2].id, following_id=users[0].id),
            Follower(follower_id=users[3].id, following_id=users[0].id),
            Follower(follower_id=users[0].id, following_id=users[1].id),
            Follower(follower_id=users[4].id, following_id=users[1].id),
            Follower(follower_id=users[0].id, following_id=users[2].id),
        ]

        for follower in followers:
            db.add(follower)

        await db.commit()

        print("✅ Тестовые данные успешно добавлены!")
        print("\nПользователи:")
        for i, user in enumerate(users, 1):
            print(f"  {i}. {user.name} (api-key: {user.api_key})")

        print("\nИспользуйте эти api-key для тестирования API")


if __name__ == "__main__":
    asyncio.run(seed_database())