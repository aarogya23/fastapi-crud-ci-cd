"""VIEW layer: the HTTP endpoints.

Each function here receives an HTTP request, hands the work to the
controller, and decides how the response looks (status code and
response_model). No business rules live here.

`db: SessionDep` asks FastAPI to open a database session
for this request and close it when the request is done.
"""
from typing import Annotated

from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from controllers import student_controller
from database import get_db
from models.student import Student, StudentCreate

# A database session for one request: opened before the endpoint runs,
# closed when the request is done.
SessionDep = Annotated[Session, Depends(get_db)]

router = APIRouter(prefix="/students", tags=["Students"])


@router.post("", response_model=Student, status_code=status.HTTP_201_CREATED)
def create_student(student: StudentCreate, db: SessionDep):
    """Create a new student."""
    return student_controller.create_student(db, student)


@router.get("", response_model=list[Student])
def get_all_students(db: SessionDep):
    """Return every student."""
    return student_controller.list_students(db)


@router.get("/{student_id}", response_model=Student)
def get_student(student_id: int, db: SessionDep):
    """Return one student by id."""
    return student_controller.get_student(db, student_id)


@router.put("/{student_id}", response_model=Student)
def update_student(student_id: int, student: StudentCreate, db: SessionDep):
    """Replace all of a student's details."""
    return student_controller.update_student(db, student_id, student)


@router.delete("/{student_id}")
def delete_student(student_id: int, db: SessionDep):
    """Delete a student by id."""
    return student_controller.delete_student(db, student_id)
