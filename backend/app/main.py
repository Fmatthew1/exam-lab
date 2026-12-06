import time
import os
from fastapi import FastAPI, Depends
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from sqlalchemy import text, inspect
from sqlalchemy.orm import Session
from dotenv import load_dotenv

from app.routes.users import router as users_router
from app.routes.quizes import router as quizes_router
from app.routes.questions import router as questions_router
from app.routes.answer_options import router as answer_options_router
from app.routes.quiz_attempts import router as quiz_attempts_router
from app.routes.student_answers import router as student_answers_router


from app.core.db.base import Base
from app.core.db.database import engine, get_db

from app.models.users import User
from app.models.quizzes import Quiz
from app.models.questions import Question
from app.models.answer_options import AnswerOption
from app.models.quiz_attempts import QuizAttempt
from app.models.student_answers import StudentAnswer


load_dotenv()

START_TIME = time.time()

app = FastAPI(
    title="ExamLab Quiz API",
    description="Quiz API endpoints for all entities",
    version="1.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"]
)

Base.metadata.create_all(bind=engine)


@app.get("/")
def get_root():
    return {
        "message": "Welcome to Exam-Lab API",
        "docs": "/docs",
        "health": "/health"
    }

@app.get("/health")
def health_status(db: Session = Depends(get_db)):
    checks = {}
    all_ok = True

    # TEST 1: Env Variables - Check each one, expose NONE
    required_vars = ["DB_USER", "DB_PASSWORD", "DB_HOST", "DB_PORT", "DB_NAME"]
    missing_vars = [var for var in required_vars if not os.getenv(var)]

    if not missing_vars:
        checks["env"] = "ok - all 5 DB variables present"
        checks["env_vars"] = "DB_USER, DB_PASSWORD, DB_HOST, DB_PORT, DB_NAME - all set"
    else:
        checks["env"] = f"fail - missing: {missing_vars}"
        all_ok = False
        return JSONResponse(status_code=503, content={
            "status": "unhealthy",
            "service": "ExamLab API",
            "version": "1.0.0",
            "checks": checks
        })

    # TEST 2: Can we CONNECT? - SELECT 1
    try:
        db.execute(text("SELECT 1"))
        checks["database_connection"] = "ok"
    except Exception as e:
        checks["database_connection"] = f"fail - {str(e)[:120]}"
        all_ok = False
        return JSONResponse(status_code=503, content={
            "status": "unhealthy",
            "service": "ExamLab API",
            "version": "1.0.0",
            "checks": checks
        })

    # TEST 3: Can we do CRUD?
    try:
        db.execute(text("SELECT 1"))
        db.execute(text("CREATE TEMPORARY TABLE health_check_test (id INT)"))
        db.execute(text("INSERT INTO health_check_test VALUES (1)"))
        result = db.execute(text("SELECT * FROM health_check_test")).fetchone()
        db.execute(text("DROP TEMPORARY TABLE health_check_test"))
        db.commit()

        if result:
            checks["crud_operation"] = "ok - read, write, delete working"
        else:
            checks["crud_operation"] = "fail - write test returned nothing"
            all_ok = False
    except Exception as e:
        checks["crud_operation"] = f"fail - {str(e)[:120]}"
        all_ok = False

    # TEST 4: Are all tables present?
    try:
        inspector = inspect(engine)
        existing_tables = inspector.get_table_names()
        expected_tables = ["users", "quizes", "questions", "answer_options", "quiz_attempts", "student_answers"]
        missing = [t for t in expected_tables if t not in existing_tables]

        if not missing:
            checks["tables"] = f"ok - {len(existing_tables)} tables found"
        else:
            checks["tables"] = f"fail - missing: {missing}, found: {existing_tables}"
            all_ok = False
    except Exception as e:
        checks["tables"] = f"fail - {str(e)[:120]}"
        all_ok = False

    # FINAL DECISION
    result = {
        "status": "healthy" if all_ok else "unhealthy",
        "service": "ExamLab API",
        "version": "1.0.0",
        "uptime_seconds": round(time.time() - START_TIME, 2),
        "checks": checks
    }

    if not all_ok:
        return JSONResponse(status_code=503, content=result)

    return result

app.include_router(users_router)
app.include_router(quizes_router)
app.include_router(questions_router)
app.include_router(answer_options_router)
app.include_router(quiz_attempts_router)
app.include_router(student_answers_router)

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("app.main:app", host="0.0.0.0", port=8000, reload=True)
