import os

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app import models
from app.database import Base, get_db
from app.main import app

TEST_DATABASE_URL = os.getenv(
    "DATABASE_URL",
    "postgresql://test_user:test_password@localhost:5433/microblog_test",
)

engine_test = create_engine(TEST_DATABASE_URL, pool_pre_ping=True)
SessionTest = sessionmaker(autocommit=False, autoflush=False, bind=engine_test)


def override_get_db():
    db = SessionTest()
    try:
        yield db
    finally:
        db.close()


app.dependency_overrides[get_db] = override_get_db


@pytest.fixture(scope="function", autouse=True)
def setup_db():
    """Создаёт таблицы перед тестом, удаляет после."""
    Base.metadata.create_all(bind=engine_test)
    yield
    Base.metadata.drop_all(bind=engine_test)


@pytest.fixture(scope="function")
def db_session():
    """Даёт тестовую сессию для прямых проверок в БД."""
    db = SessionTest()
    try:
        yield db
    finally:
        db.close()


@pytest.fixture(scope="function")
def seed_users(db_session):
    """Создаёт тестовых пользователей и возвращает их."""
    alice = models.User(username="Alice", api_key="test-alice")
    bob = models.User(username="Bob", api_key="test-bob")
    charlie = models.User(username="Charlie", api_key="test-charlie")
    diana = models.User(username="Diana", api_key="test-diana")
    db_session.add_all([alice, bob, charlie, diana])
    db_session.commit()
    db_session.refresh(alice)
    db_session.refresh(bob)
    db_session.refresh(charlie)
    db_session.refresh(diana)
    return {"alice": alice, "bob": bob, "charlie": charlie, "diana": diana}


@pytest.fixture(scope="function")
def seed_follows(db_session, seed_users):
    """Подписки: Bob -> Alice, Charlie -> Alice, Alice -> Diana."""
    follows = [
        models.Follow(
            follower_id=seed_users["bob"].id, followed_id=seed_users["alice"].id
        ),
        models.Follow(
            follower_id=seed_users["charlie"].id, followed_id=seed_users["alice"].id
        ),
        models.Follow(
            follower_id=seed_users["alice"].id, followed_id=seed_users["diana"].id
        ),
    ]
    db_session.add_all(follows)
    db_session.commit()
    return seed_users


@pytest.fixture(scope="function")
def seed_tweets(db_session, seed_users):
    """Тестовые твиты от Alice и Diana."""
    t1 = models.Tweet(
        content="Привет! Это первый твит Алисы.", author_id=seed_users["alice"].id
    )
    t2 = models.Tweet(
        content="Второй твит — на всякий случай.", author_id=seed_users["alice"].id
    )
    t3 = models.Tweet(content="Diana пишет твит!", author_id=seed_users["diana"].id)
    db_session.add_all([t1, t2, t3])
    db_session.commit()
    db_session.refresh(t1)
    db_session.refresh(t2)
    db_session.refresh(t3)
    return {**seed_users, "tweet1": t1, "tweet2": t2, "tweet3": t3}


@pytest.fixture(scope="function")
def seed_likes(db_session, seed_tweets):
    """Лайки: Charlie -> tweet1, Diana -> tweet1, Bob -> tweet2."""
    likes = [
        models.Like(
            user_id=seed_tweets["charlie"].id, tweet_id=seed_tweets["tweet1"].id
        ),
        models.Like(user_id=seed_tweets["diana"].id, tweet_id=seed_tweets["tweet1"].id),
        models.Like(user_id=seed_tweets["bob"].id, tweet_id=seed_tweets["tweet2"].id),
    ]
    db_session.add_all(likes)
    db_session.commit()
    return seed_tweets


@pytest.fixture(scope="function")
def client():
    """FastAPI TestClient с подменённой БД."""
    return TestClient(app)
