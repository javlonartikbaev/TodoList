from http.client import responses

from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool
from starlette import status

from TodoApp.database import Base
from TodoApp.routers.auth import get_current_user
from main import app
from TodoApp.routers.users import user_dependency
from TodoApp.database import get_db
from fastapi.testclient import TestClient
import pytest
from TodoApp.models import Todos, Users
from TodoApp.routers.auth import bcrypt_context

TEST_DB_URL = "sqlite:///test_db.sqlite3"


engine = create_engine(
    TEST_DB_URL, connect_args={"check_same_thread": False}, poolclass=StaticPool
)

TestSession = sessionmaker(bind=engine, autoflush=False, autocommit=False)

Base.metadata.create_all(engine)


@pytest.fixture()
def test_todo():
    todo = Todos(
        title="Test",
        description="This is a test",
        priority=5,
        completed=False,
        owner_id=1,
    )
    db = TestSession()
    db.add(todo)
    db.commit()
    yield db
    with engine.connect() as conn:
        conn.execute(text("DELETE FROM todos;"))
        conn.commit()


@pytest.fixture()
def test_user():
    user = Users(
        id=1,
        email="art@gmail.com",
        username="artjavlon",
        first_name="Kayo",
        last_name="Akayo",
        hashed_password=bcrypt_context.hash("qwerty123"),
        is_active=True,
        role="admin",
        phone_number="+998913830856",
    )

    db = TestSession()
    db.add(user)
    db.commit()
    yield user
    with engine.connect() as conn:
        conn.execute(text("DELETE FROM users;"))
        conn.commit()


def override_get_db():
    db = TestSession()
    try:
        yield db
    finally:
        db.close()


def override_get_current_user():
    return {"username": "artjavlon", "user_id": 1, "role": "admin"}


@pytest.fixture(scope="function")
def client():
    app.dependency_overrides[get_db] = override_get_db
    app.dependency_overrides[get_current_user] = override_get_current_user

    with TestClient(app) as client:
        yield client
