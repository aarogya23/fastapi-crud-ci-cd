"""End-to-end tests for the /students endpoints."""
import pytest

ALICE = {"name": "Alice", "email": "alice@example.com", "age": 20, "course": "Math"}
BOB = {"name": "Bob", "email": "bob@example.com", "age": 22, "course": "Physics"}


def create(client, student):
    response = client.post("/students", json=student)
    assert response.status_code == 201, response.text
    return response.json()


# ---------- create ----------

def test_create_student_returns_it_with_an_id(client):
    created = create(client, ALICE)
    assert created == {**ALICE, "id": 1}


def test_create_rejects_duplicate_email_ignoring_case(client):
    create(client, ALICE)
    response = client.post("/students", json={**BOB, "email": "ALICE@Example.com"})
    assert response.status_code == 409
    assert response.json() == {"detail": "Email already exists"}


@pytest.mark.parametrize(
    "bad_field",
    [
        {"name": ""},
        {"email": "not-an-email"},
        {"age": 0},
        {"age": 121},
        {"course": ""},
    ],
)
def test_create_rejects_invalid_data(client, bad_field):
    response = client.post("/students", json={**ALICE, **bad_field})
    assert response.status_code == 422


def test_create_rejects_missing_field(client):
    data = {k: v for k, v in ALICE.items() if k != "email"}
    response = client.post("/students", json=data)
    assert response.status_code == 422


# ---------- read ----------

def test_list_is_empty_at_first(client):
    response = client.get("/students")
    assert response.status_code == 200
    assert response.json() == []


def test_list_returns_students_oldest_first(client):
    alice = create(client, ALICE)
    bob = create(client, BOB)
    response = client.get("/students")
    assert response.status_code == 200
    assert response.json() == [alice, bob]


def test_get_student_by_id(client):
    alice = create(client, ALICE)
    response = client.get(f"/students/{alice['id']}")
    assert response.status_code == 200
    assert response.json() == alice


def test_get_missing_student_is_404(client):
    response = client.get("/students/999")
    assert response.status_code == 404
    assert response.json() == {"detail": "Student with id 999 not found"}


# ---------- update ----------

def test_update_replaces_all_fields(client):
    alice = create(client, ALICE)
    changes = {"name": "Alice B", "email": "aliceb@example.com", "age": 21, "course": "CS"}
    response = client.put(f"/students/{alice['id']}", json=changes)
    assert response.status_code == 200
    assert response.json() == {**changes, "id": alice["id"]}
    assert client.get(f"/students/{alice['id']}").json() == {**changes, "id": alice["id"]}


def test_update_can_keep_own_email(client):
    alice = create(client, ALICE)
    response = client.put(f"/students/{alice['id']}", json={**ALICE, "age": 30})
    assert response.status_code == 200
    assert response.json()["age"] == 30


def test_update_rejects_another_students_email(client):
    create(client, ALICE)
    bob = create(client, BOB)
    response = client.put(f"/students/{bob['id']}", json={**BOB, "email": ALICE["email"]})
    assert response.status_code == 409


def test_update_missing_student_is_404(client):
    response = client.put("/students/999", json=ALICE)
    assert response.status_code == 404


# ---------- delete ----------

def test_delete_student(client):
    alice = create(client, ALICE)
    response = client.delete(f"/students/{alice['id']}")
    assert response.status_code == 200
    assert response.json() == {"message": f"Student with id {alice['id']} deleted successfully"}
    assert client.get(f"/students/{alice['id']}").status_code == 404


def test_delete_missing_student_is_404(client):
    response = client.delete("/students/999")
    assert response.status_code == 404
