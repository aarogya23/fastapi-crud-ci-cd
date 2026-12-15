"""CONTROLLER layer: the rules of the app.

The controller sits between the views and the model. It decides what is
allowed (no duplicate emails, the student must exist) and asks the model
to read or change the data.
"""
from fastapi import HTTPException, status
from sqlalchemy.exc import IntegrityError

from models import student as student_model


def email_taken_error():
    return HTTPException(
        status_code=status.HTTP_409_CONFLICT,
        detail="Email already exists",
    )


def get_student_or_404(db, student_id):
    """Return the student with this id, or stop with a 404 error."""
    student = student_model.get_by_id(db, student_id)
    if student is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Student with id {student_id} not found",
        )
    return student


def check_email_is_free(db, email, ignore_id=None):
    """Stop with a 409 error if another student already uses this email.

    ignore_id lets an update skip the student being updated, so a student
    can keep their own email.
    """
    owner = student_model.find_by_email(db, email)
    if owner is not None and owner.id != ignore_id:
        raise email_taken_error()


def create_student(db, data):
    check_email_is_free(db, data.email)
    try:
        return student_model.add(db, data)
    except IntegrityError as err:
        # Two requests with the same email arrived at the same moment: both
        # passed the check above, and the database's unique index stopped
        # the second one.
        db.rollback()
        raise email_taken_error() from err


def list_students(db):
    return student_model.get_all(db)


def get_student(db, student_id):
    return get_student_or_404(db, student_id)


def update_student(db, student_id, data):
    student = get_student_or_404(db, student_id)
    check_email_is_free(db, data.email, ignore_id=student_id)
    try:
        return student_model.replace(db, student, data)
    except IntegrityError as err:
        db.rollback()
        raise email_taken_error() from err


def delete_student(db, student_id):
    student = get_student_or_404(db, student_id)
    student_model.remove(db, student)
    return {"message": f"Student with id {student_id} deleted successfully"}
