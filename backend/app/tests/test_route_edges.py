import pytest

import app.main as main
from app.core.db.database import get_db


@pytest.mark.parametrize(
    "endpoint",
    [
        "/users/",
        "/quizes/",
        "/questions/quiz/1",
        "/answer-options/question/1",
        "/quiz-attempts/user/1",
        "/quiz-attempts/quiz/1",
        "/student-answers/attempt/1",
    ],
)
@pytest.mark.parametrize("query", ["skip=-1", "limit=0", "limit=101"])
def test_list_routes_reject_invalid_pagination(client, endpoint, query):
    response = client.get(f"{endpoint}?{query}")
    assert response.status_code == 422


@pytest.mark.parametrize(
    ("method", "path", "payload"),
    [
        ("PUT", "/quizes/1", {"title": "Updated"}),
        ("DELETE", "/quizes/1", None),
        ("POST", "/questions/", {"quiz_id": 1, "question_text": "Question"}),
        ("PUT", "/questions/1", {"question_text": "Updated"}),
        ("DELETE", "/questions/1", None),
        ("POST", "/answer-options/", {"question_id": 1, "option_text": "Option"}),
        ("PUT", "/answer-options/1", {"option_text": "Updated"}),
        ("DELETE", "/answer-options/1", None),
        (
            "POST",
            "/quiz-attempts/",
            {"user_id": 1, "quiz_id": 1, "total_questions": 1},
        ),
        ("POST", "/quiz-attempts/1/finish", None),
        (
            "POST",
            "/student-answers/",
            {"attempt_id": 1, "question_id": 1, "selected_option_id": 1},
        ),
    ],
)
def test_mutation_routes_require_requester_id(client, method, path, payload):
    response = client.request(method, path, json=payload)
    assert response.status_code == 422


@pytest.mark.parametrize(
    "endpoint",
    [
        "/users/",
        "/quizes/",
        "/questions/quiz/1",
        "/answer-options/question/1",
        "/quiz-attempts/user/1",
        "/quiz-attempts/quiz/1",
        "/student-answers/attempt/1",
    ],
)
def test_list_routes_return_empty_lists_without_records(client, endpoint):
    response = client.get(endpoint)
    assert response.status_code == 200
    assert response.json() == []


def test_health_returns_unhealthy_when_database_connection_fails(client):
    class BrokenDatabase:
        def execute(self, statement):
            raise RuntimeError("connection unavailable")

    def override_get_db():
        yield BrokenDatabase()

    client.app.dependency_overrides[get_db] = override_get_db
    response = client.get("/health")
    assert response.status_code == 503
    assert response.json()["status"] == "unhealthy"
    assert response.json()["checks"]["database_connection"] == "fail - connection unavailable"
    assert "crud_operation" not in response.json()["checks"]


def test_health_returns_unhealthy_when_crud_check_fails(client, monkeypatch):
    required = {"DB_USER", "DB_PASSWORD", "DB_HOST", "DB_PORT", "DB_NAME"}
    monkeypatch.setattr(
        main.os,
        "getenv",
        lambda key, default=None: "test" if key in required else default,
    )

    class Result:
        def fetchone(self):
            return (1,)

    class Database:
        def __init__(self):
            self.execute_count = 0

        def execute(self, statement):
            self.execute_count += 1
            if self.execute_count == 3:
                raise RuntimeError("write unavailable")
            return Result()

    def override_get_db():
        yield Database()

    client.app.dependency_overrides[get_db] = override_get_db
    response = client.get("/health")
    assert response.status_code == 503
    assert response.json()["status"] == "unhealthy"
    assert response.json()["checks"]["crud_operation"] == "fail - write unavailable"
