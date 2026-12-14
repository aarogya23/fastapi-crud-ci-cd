"""DATABASE setup: the connection to PostgreSQL.

Everything that talks to the database gets its session from here.
The connection string comes from the DATABASE_URL environment variable
(loaded from the .env file when running locally).
"""
import os

from dotenv import load_dotenv
from sqlalchemy import create_engine
from sqlalchemy.orm import DeclarativeBase, sessionmaker

# Read .env into environment variables. Variables that are already set
# (for example by Docker Compose) win over the file.
load_dotenv()

DATABASE_URL = os.getenv("DATABASE_URL")
if not DATABASE_URL:
    raise RuntimeError(
        "DATABASE_URL is not set. Add it to the .env file, e.g. "
        "postgresql+psycopg://user:password@localhost:5432/StudentDB"
    )

# The engine manages a pool of connections to the database.
engine = create_engine(DATABASE_URL)

# Each call to SessionLocal() opens a new session (a "conversation" with the DB).
SessionLocal = sessionmaker(bind=engine)


class Base(DeclarativeBase):
    """Parent class for every table class."""


def get_db():
    """FastAPI dependency: give each request its own session, then close it."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
