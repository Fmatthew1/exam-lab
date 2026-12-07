import app.main as main


def create_user(client, username="teacher1", role="teacher"):
    response = client.post(
        "/users/register",
        json={
            "username": username,
            "email_address": f"{username}@example.com",
            "first_name": "Test",
            "last_name": "User",
            "sex": "male",
            "role": role,
            "password": "test-password-123",
        },
    )
    assert response.status_code == 201
    return response.json()


def create_quiz(client, teacher_id):
    response = client.post(
        "/quizes/",
        json={
            "title": "Math quiz",
            "description": "Basic arithmetic",
            "created_by": teacher_id,
        },
    )
    assert response.status_code == 201
    return response.json()


def test_root_and_health_missing_environment(client, monkeypatch):
    response = client.get("/")
    assert response.status_code == 200
    assert response.json() == {
        "message": "Welcome to Exam-Lab API",
        "docs": "/docs",
        "health": "/health",
    }

    original_getenv = main.os.getenv
    required = {"DB_USER", "DB_PASSWORD", "DB_HOST", "DB_PORT", "DB_NAME"}
    monkeypatch.setattr(
        main.os,
        "getenv",
        lambda key, default=None: None if key in required else original_getenv(key, default),
    )
    response = client.get("/health")
    assert response.status_code == 503
    assert response.json()["status"] == "unhealthy"
    assert all(variable in response.json()["checks"]["env"] for variable in required)
    assert "env_vars" not in response.json()["checks"]


def test_health_reports_healthy_when_all_checks_pass(client, monkeypatch):
    required = {"DB_USER", "DB_PASSWORD", "DB_HOST", "DB_PORT", "DB_NAME"}
    monkeypatch.setattr(main.os, "getenv", lambda key, default=None: "test" if key in required else default)
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["status"] == "healthy"
    assert response.json()["checks"]["database_connection"] == "ok"
    assert response.json()["checks"]["crud_operation"] == "ok - read, write, delete working"
    assert response.json()["checks"]["tables"] == "ok - 6 tables found"


def test_user_routes_registration_login_listing_update_and_delete(client):
    teacher = create_user(client)
    student = create_user(client, "student1", "student")

    assert "hashed_password" not in teacher
    duplicate_username = client.post(
        "/users/register",
        json={
            "username": "teacher1",
            "email_address": "another@example.com",
            "first_name": "Test",
            "last_name": "User",
            "sex": "male",
            "password": "test-password-123",
        },
    )
    assert duplicate_username.status_code == 400
    assert duplicate_username.json()["detail"] == "Username already exists"
    duplicate_email = client.post(
        "/users/register",
        json={
            "username": "another",
            "email_address": "teacher1@example.com",
            "first_name": "Test",
            "last_name": "User",
            "sex": "male",
            "password": "test-password-123",
        },
    )
    assert duplicate_email.status_code == 400
    assert duplicate_email.json()["detail"] == "Email already exists"

    login = client.post(
        "/users/login",
        json={"username": "teacher1", "password": "test-password-123"},
    )
    assert login.status_code == 200
    assert login.json()["user_id"] == teacher["id"]
    assert login.json()["token_type"] == "bearer"
    assert client.post(
        "/users/login",
        json={"username": "teacher1", "password": "incorrect-password"},
    ).status_code == 401
    assert client.post(
        "/users/login",
        json={"username": "missing", "password": "incorrect-password"},
    ).status_code == 401

    assert [user["username"] for user in client.get("/users/").json()] == ["teacher1", "student1"]
    assert [user["username"] for user in client.get("/users/?role=student").json()] == ["student1"]
    assert [user["username"] for user in client.get("/users/?skip=1&limit=1").json()] == ["student1"]

    updated = client.put(
        f"/users/{student['id']}",
        json={"first_name": "Updated", "password": "new-password-123"},
    )
    assert updated.status_code == 200
    assert updated.json()["first_name"] == "Updated"
    assert client.post(
        "/users/login",
        json={"username": "student1", "password": "new-password-123"},
    ).status_code == 200
    assert client.put("/users/999", json={"first_name": "Missing"}).status_code == 404

    assert client.delete(f"/users/{student['id']}").json() == {"message": "User deleted successfully"}
    assert client.delete("/users/999").status_code == 404


def test_user_schema_validation(client):
    response = client.post(
        "/users/register",
        json={
            "username": "ab",
            "email_address": "not-an-email",
            "first_name": "Test",
            "last_name": "User",
            "sex": "male",
            "role": "admin",
            "password": "short",
        },
    )
    assert response.status_code == 422


def test_quiz_routes_crud_filtering_and_permissions(client):
    teacher = create_user(client)
    other_teacher = create_user(client, "teacher2")
    student = create_user(client, "student1", "student")
    quiz = create_quiz(client, teacher["id"])
    other_quiz = create_quiz(client, other_teacher["id"])

    assert client.post(
        "/quizes/",
        json={"title": "Not allowed", "created_by": student["id"]},
    ).status_code == 403
    assert [item["id"] for item in client.get("/quizes/").json()] == [quiz["id"], other_quiz["id"]]
    assert [item["id"] for item in client.get(f"/quizes/?created_by={teacher['id']}").json()] == [quiz["id"]]
    assert client.get("/quizes/?skip=1&limit=1").json()[0]["id"] == other_quiz["id"]
    assert client.get(f"/quizes/{quiz['id']}").json()["title"] == "Math quiz"
    assert client.get(f"/quizes/{quiz['id']}/take").json()["id"] == quiz["id"]
    assert client.get("/quizes/999").status_code == 404
    assert client.get("/quizes/999/take").status_code == 404

    update_path = f"/quizes/{quiz['id']}?requester_id={teacher['id']}"
    assert client.put(update_path, json={"title": "Updated quiz"}).json()["title"] == "Updated quiz"
    assert client.put(
        f"/quizes/{quiz['id']}?requester_id={other_teacher['id']}",
        json={"title": "Not allowed"},
    ).status_code == 403
    assert client.put(
        f"/quizes/{quiz['id']}?requester_id={student['id']}",
        json={"title": "Not allowed"},
    ).status_code == 403
    assert client.put("/quizes/999?requester_id=1", json={"title": "Missing"}).status_code == 404
    assert client.delete(
        f"/quizes/{quiz['id']}?requester_id={other_teacher['id']}"
    ).status_code == 403
    assert client.delete(
        f"/quizes/{quiz['id']}?requester_id={teacher['id']}"
    ).json() == {"message": "Quiz deleted successfully"}
    assert client.delete("/quizes/999?requester_id=1").status_code == 404


def test_question_and_answer_option_routes_permissions_and_correct_answer(client):
    teacher = create_user(client)
    other_teacher = create_user(client, "teacher2")
    quiz = create_quiz(client, teacher["id"])

    question_response = client.post(
        f"/questions/?requester_id={teacher['id']}",
        json={"quiz_id": quiz["id"], "question_text": "What is 2 + 2?"},
    )
    assert question_response.status_code == 201
    question = question_response.json()
    assert client.post(
        f"/questions/?requester_id={other_teacher['id']}",
        json={"quiz_id": quiz["id"], "question_text": "Unauthorized"},
    ).status_code == 403
    assert client.get(f"/questions/quiz/{quiz['id']}").json()[0]["id"] == question["id"]

    correct = client.post(
        f"/answer-options/?requester_id={teacher['id']}",
        json={"question_id": question["id"], "option_text": "4", "is_correct": True},
    ).json()
    incorrect = client.post(
        f"/answer-options/?requester_id={teacher['id']}",
        json={"question_id": question["id"], "option_text": "5", "is_correct": False},
    ).json()
    new_correct = client.post(
        f"/answer-options/?requester_id={teacher['id']}",
        json={"question_id": question["id"], "option_text": "Four", "is_correct": True},
    ).json()
    options = client.get(f"/answer-options/question/{question['id']}").json()
    assert {option["id"]: option["is_correct"] for option in options} == {
        correct["id"]: False,
        incorrect["id"]: False,
        new_correct["id"]: True,
    }
    updated_correct = client.put(
        f"/answer-options/{incorrect['id']}?requester_id={teacher['id']}",
        json={"is_correct": True},
    )
    assert updated_correct.json()["is_correct"] is True
    options = client.get(f"/answer-options/question/{question['id']}").json()
    assert next(option for option in options if option["id"] == new_correct["id"])["is_correct"] is False

    updated_question = client.put(
        f"/questions/{question['id']}?requester_id={teacher['id']}",
        json={"question_text": "Updated question"},
    )
    assert updated_question.json()["question_text"] == "Updated question"
    assert client.put(
        f"/questions/{question['id']}?requester_id={other_teacher['id']}",
        json={"question_text": "Unauthorized"},
    ).status_code == 403
    assert client.put(
        f"/answer-options/{correct['id']}?requester_id={other_teacher['id']}",
        json={"option_text": "Unauthorized"},
    ).status_code == 403
    assert client.delete(
        f"/answer-options/{correct['id']}?requester_id={teacher['id']}"
    ).json() == {"message": "Option deleted successfully"}
    assert client.delete(
        f"/questions/{question['id']}?requester_id={teacher['id']}"
    ).json() == {"message": "Question deleted successfully"}
    assert client.put(
        "/questions/999?requester_id=1", json={"question_text": "Missing"}
    ).status_code == 404
    assert client.delete("/questions/999?requester_id=1").status_code == 404
    assert client.put(
        "/answer-options/999?requester_id=1", json={"option_text": "Missing"}
    ).status_code == 404
    assert client.delete("/answer-options/999?requester_id=1").status_code == 404


def test_attempt_and_student_answer_routes_scoring_and_validation(client):
    teacher = create_user(client)
    student = create_user(client, "student1", "student")
    other_student = create_user(client, "student2", "student")
    quiz = create_quiz(client, teacher["id"])
    question = client.post(
        f"/questions/?requester_id={teacher['id']}",
        json={"quiz_id": quiz["id"], "question_text": "What is 2 + 2?"},
    ).json()
    correct_option = client.post(
        f"/answer-options/?requester_id={teacher['id']}",
        json={"question_id": question["id"], "option_text": "4", "is_correct": True},
    ).json()
    incorrect_option = client.post(
        f"/answer-options/?requester_id={teacher['id']}",
        json={"question_id": question["id"], "option_text": "3", "is_correct": False},
    ).json()
    other_quiz = create_quiz(client, teacher["id"])
    other_question = client.post(
        f"/questions/?requester_id={teacher['id']}",
        json={"quiz_id": other_quiz["id"], "question_text": "Other quiz question"},
    ).json()
    other_option = client.post(
        f"/answer-options/?requester_id={teacher['id']}",
        json={"question_id": other_question["id"], "option_text": "Answer"},
    ).json()

    attempt_response = client.post(
        f"/quiz-attempts/?requester_id={student['id']}",
        json={"user_id": student["id"], "quiz_id": quiz["id"], "total_questions": 1},
    )
    assert attempt_response.status_code == 201
    attempt = attempt_response.json()
    assert attempt["score"] == 0
    assert client.post(
        f"/quiz-attempts/?requester_id={student['id']}",
        json={"user_id": other_student["id"], "quiz_id": quiz["id"], "total_questions": 1},
    ).status_code == 403
    assert client.post(
        f"/quiz-attempts/?requester_id={teacher['id']}",
        json={"user_id": teacher["id"], "quiz_id": quiz["id"], "total_questions": 1},
    ).status_code == 403
    assert client.post(
        f"/quiz-attempts/?requester_id={student['id']}",
        json={"user_id": student["id"], "quiz_id": 999, "total_questions": 1},
    ).status_code == 404

    answer_response = client.post(
        f"/student-answers/?requester_id={student['id']}",
        json={
            "attempt_id": attempt["id"],
            "question_id": question["id"],
            "selected_option_id": incorrect_option["id"],
        },
    )
    assert answer_response.status_code == 201
    answer = answer_response.json()
    assert answer["is_correct"] is False
    corrected = client.post(
        f"/student-answers/?requester_id={student['id']}",
        json={
            "attempt_id": attempt["id"],
            "question_id": question["id"],
            "selected_option_id": correct_option["id"],
        },
    ).json()
    assert corrected["id"] == answer["id"]
    assert corrected["is_correct"] is True
    assert corrected["selected_option_id"] == correct_option["id"]

    assert client.post(
        f"/student-answers/?requester_id={other_student['id']}",
        json={
            "attempt_id": attempt["id"],
            "question_id": question["id"],
            "selected_option_id": correct_option["id"],
        },
    ).status_code == 403
    assert client.post(
        f"/student-answers/?requester_id={student['id']}",
        json={
            "attempt_id": attempt["id"],
            "question_id": other_question["id"],
            "selected_option_id": other_option["id"],
        },
    ).status_code == 400
    assert client.post(
        f"/student-answers/?requester_id={student['id']}",
        json={
            "attempt_id": attempt["id"],
            "question_id": question["id"],
            "selected_option_id": other_option["id"],
        },
    ).status_code == 400
    assert client.post(
        f"/student-answers/?requester_id={student['id']}",
        json={
            "attempt_id": 999,
            "question_id": question["id"],
            "selected_option_id": correct_option["id"],
        },
    ).status_code == 404
    assert client.post(
        f"/student-answers/?requester_id={student['id']}",
        json={
            "attempt_id": attempt["id"],
            "question_id": 999,
            "selected_option_id": correct_option["id"],
        },
    ).status_code == 404
    assert client.post(
        f"/student-answers/?requester_id={student['id']}",
        json={
            "attempt_id": attempt["id"],
            "question_id": question["id"],
            "selected_option_id": 999,
        },
    ).status_code == 404

    listed_answers = client.get(f"/student-answers/attempt/{attempt['id']}").json()
    assert len(listed_answers) == 1
    assert listed_answers[0]["is_correct"] is True
    assert client.get(f"/quiz-attempts/user/{student['id']}").json()[0]["id"] == attempt["id"]
    assert client.get(f"/quiz-attempts/quiz/{quiz['id']}").json()[0]["id"] == attempt["id"]

    assert client.post(
        f"/quiz-attempts/{attempt['id']}/finish?requester_id={other_student['id']}"
    ).status_code == 403
    finished = client.post(
        f"/quiz-attempts/{attempt['id']}/finish?requester_id={student['id']}"
    )
    assert finished.status_code == 200
    assert finished.json()["score"] == 1
    assert finished.json()["completed_at"] is not None
    assert client.post("/quiz-attempts/999/finish?requester_id=1").status_code == 404
