import factory.fuzzy
from datetime import datetime
from app.models import User
from app.models import Tweet
from app.models import Like
from app.models import Follower


class UserFactory(factory.Factory):
    """Фабрика для создания тестовых пользователей"""

    class Meta:
        model = User

    id = factory.Sequence(lambda n: n + 1)
    name = factory.Faker('name')
    api_key = factory.Sequence(lambda n: f"test_api_key_{n}")
    bio = factory.Faker('text', max_nb_chars=200)
    created_at = factory.LazyFunction(datetime.utcnow)
    updated_at = factory.LazyFunction(datetime.utcnow)


class TweetFactory(factory.Factory):
    """Фабрика для создания тестовых твитов"""

    class Meta:
        model = Tweet

    id = factory.Sequence(lambda n: n + 1)
    content = factory.Faker('text', max_nb_chars=280)
    author_id = 1
    created_at = factory.LazyFunction(datetime.utcnow)
    updated_at = factory.LazyFunction(datetime.utcnow)


class LikeFactory(factory.Factory):
    """Фабрика для создания тестовых лайков"""

    class Meta:
        model = Like

    id = factory.Sequence(lambda n: n + 1)
    user_id = 1
    tweet_id = 1
    created_at = factory.LazyFunction(datetime.utcnow)
    updated_at = factory.LazyFunction(datetime.utcnow)


class FollowerFactory(factory.Factory):
    """Фабрика для создания тестовых подписок"""

    class Meta:
        model = Follower

    id = factory.Sequence(lambda n: n + 1)
    follower_id = 1
    following_id = 2
    created_at = factory.LazyFunction(datetime.utcnow)
    updated_at = factory.LazyFunction(datetime.utcnow)