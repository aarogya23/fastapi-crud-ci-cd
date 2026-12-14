"""MODEL layer: what a student looks like, and where students are stored.

This file knows nothing about HTTP. It only holds data and simple
functions to read and change that data in PostgreSQL.
"""
from pydantic import BaseModel, ConfigDict, EmailStr, Field
from sqlalchemy import CheckConstraint, Index, SmallInteger, String, func, select
from sqlalchemy.orm import Mapped, Session, mapped_column

from database import Base


# ---------- Pydantic models (the shape of the data in the API) ----------

class StudentCreate(BaseModel):
    """Data the client sends when creating or updating a student."""
    name: str = Field(min_length=1, max_length=100)
    email: EmailStr
    age: int = Field(ge=1, le=120)
    course: str = Field(min_length=1, max_length=100)


class Student(StudentCreate):
    """A full student record, as returned by the API (includes the id)."""
    # Lets Pydantic read the fields straight from a StudentRecord object.
    model_config = ConfigDict(from_attributes=True)

    id: int


# ---------- SQLAlchemy table (the shape of the data in the database) ----------

class StudentRecord(Base):
    """One row of the "students" table."""
    __tablename__ = "students"

    # Identity column: Postgres generates the id. Ids only go up, never reused.
    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(100))
    email: Mapped[str] = mapped_column(String(254))
    age: Mapped[int] = mapped_column(SmallInteger)
    course: Mapped[str] = mapped_column(String(100))

    __table_args__ = (
        # Same rule as the Pydantic model, enforced by the database too.
        CheckConstraint("age BETWEEN 1 AND 120", name="students_age_range"),
        # No two students may share an email, ignoring upper/lower case.
        Index("students_email_lower_key", func.lower(email), unique=True),
    )


# ---------- Data functions ----------

def get_all(db: Session):
    """Return a list of every student, oldest first."""
    return db.scalars(select(StudentRecord).order_by(StudentRecord.id)).all()


def get_by_id(db: Session, student_id):
    """Return the student with this id, or None if there isn't one."""
    return db.get(StudentRecord, student_id)


def find_by_email(db: Session, email):
    """Return the student with this email (case-insensitive), or None."""
    query = select(StudentRecord).where(func.lower(StudentRecord.email) == email.lower())
    return db.scalars(query).first()


def add(db: Session, data):
    """Save a new student and return it. Postgres generates the id."""
    new_student = StudentRecord(**data.model_dump())
    db.add(new_student)
    db.commit()
    db.refresh(new_student)  # load the generated id
    return new_student


def replace(db: Session, student, data):
    """Overwrite all fields of an existing student and return it."""
    for field, value in data.model_dump().items():
        setattr(student, field, value)
    db.commit()
    db.refresh(student)
    return student


def remove(db: Session, student):
    """Delete a student from the database."""
    db.delete(student)
    db.commit()
