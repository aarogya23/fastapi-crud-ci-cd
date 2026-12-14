"""Entry point: creates the FastAPI app and plugs in the views."""
from contextlib import asynccontextmanager

from fastapi import FastAPI

from database import Base, engine
from views.student_views import router as student_router


@asynccontextmanager
async def lifespan(app: FastAPI):
    # On startup: create any missing tables. (Existing tables are left
    # untouched; a real production app would use migrations, e.g. Alembic.)
    Base.metadata.create_all(engine)
    yield


app = FastAPI(title="Student Management API", lifespan=lifespan)

app.include_router(student_router)
