"""Shared test setup: a clean test database and an HTTP client for the app.

Tests talk to a real PostgreSQL database, because the app relies on
Postgres features (a case-insensitive unique index, a CHECK constraint).

The database comes from TEST_DATABASE_URL, or DATABASE_URL if that is not
set (CI sets DATABASE_URL to its throwaway StudentDB_Test). Every test
empties the students table, so the database name must contain "test":
this stops the suite from wiping a real database by accident.
"""
import os
import sys
from pathlib import Path

import pytest
from sqlalchemy import create_engine, make_url, text
from sqlalchemy.orm import sessionmaker

# Make the project's modules (main, database, ...) importable from tests/.
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

TEST_DATABASE_URL = os.getenv("TEST_DATABASE_URL") or os.getenv("DATABASE_URL")
if not TEST_DATABASE_URL:
    raise RuntimeError("Set TEST_DATABASE_URL (or DATABASE_URL) to a test database.")
if "test" not in (make_url(TEST_DATABASE_URL).database or "").lower():
    raise RuntimeError(
        f"Refusing to run tests against {make_url(TEST_DATABASE_URL).database!r}: "
        "the tests delete every student, so the database name must contain 'test'."
    )

# database.py needs DATABASE_URL when imported; point it at the test DB too.
os.environ["DATABASE_URL"] = TEST_DATABASE_URL

from fastapi.testclient import TestClient  # noqa: E402

from database import Base, get_db  # noqa: E402
from main import app  # noqa: E402

engine = create_engine(TEST_DATABASE_URL)
TestingSessionLocal = sessionmaker(bind=engine)


@pytest.fixture(scope="session", autouse=True)
def create_tables():
    """Create the tables once for the whole test run."""
    Base.metadata.create_all(engine)
    yield
    engine.dispose()


@pytest.fixture(autouse=True)
def empty_students_table():
    """Start every test with no students and ids counting from 1."""
    with engine.begin() as conn:
        conn.execute(text("TRUNCATE students RESTART IDENTITY"))


@pytest.fixture
def client():
    """An HTTP client for the app, using the test database."""

    def get_test_db():
        db = TestingSessionLocal()
        try:
            yield db
        finally:
            db.close()

    app.dependency_overrides[get_db] = get_test_db
    # Not used as a context manager, so the app's startup hook (which would
    # create tables through the app's own engine) does not run.
    yield TestClient(app)
    app.dependency_overrides.clear()
