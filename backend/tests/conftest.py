# backend/tests/conftest.py
import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import Session
from sqlalchemy.pool import StaticPool
from fastapi.testclient import TestClient

@pytest.fixture(scope="function")
def engine():
    eng = create_engine(
        "sqlite:///:memory:",
        connect_args={"check_same_thread": False},
        # StaticPool forces all connections to share the same in-memory DB,
        # allowing the db fixture and the client fixture to see each other's writes.
        poolclass=StaticPool,
    )
    import models  # noqa: F401 — registers ORM models to Base.metadata
    from database import Base
    Base.metadata.create_all(eng)
    yield eng
    Base.metadata.drop_all(eng)

@pytest.fixture(scope="function")
def db(engine):
    with Session(engine) as session:
        yield session

@pytest.fixture(scope="function")
def client(engine):
    from main import app
    from dependencies import get_db

    def override_get_db():
        with Session(engine) as session:
            yield session

    app.dependency_overrides[get_db] = override_get_db
    yield TestClient(app, follow_redirects=False)
    app.dependency_overrides.clear()
