import time
import os
from fastapi import FastAPI, Depends
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from sqlalchemy import text, inspect
from sqlalchemy.orm import Session

from app.core.db.database import engine, get_db
from app.core.db.base import Base

START_TIME = time.time()

app = FastAPI(
  title="ExamLab Quiz API",
  description="Quiz API endpoints for all entities",
  version="1.0.0
)

app.add_middleware(
  CORSMiddleware,
  allow_origins=["*"],
  allow_credentials=True,
  allow_methods=["*"],
  allow_headers=["*"]
)

@app.get("/")
def get_root():
  return {"message": "Welcome to Exam-Lab API"}


@app.get("/health")
def health_status(db: Session = Depends (get_db)):
  checks = {}
  all_ok = True
     # TEST 1: Env Variable
    db_url = os.getenv("DATABASE_URL")
    if db_url:
        checks["env"] = "ok"
        checks["database_url"] = f"{db_url[:3]}***"
    else:
        checks["env"] = "fail - DATABASE_URL missing in .env"
        all_ok = False

    # TEST 2: Can we CONNECT? - SELECT 1
    try:
        db.execute(text("SELECT 1"))
        checks["database_connection"] = "ok"
    except Exception as e:
        checks["database_connection"] = f"fail - {str(e)[:120]}"
        all_ok = False
        # If we can't connect, no need to test CRUD / tables
        return JSONResponse(status_code=503, content={
            "status": "unhealthy",
            "service": "ExamLab API",
            "checks": checks
        })

    # TEST 3: Can we do CRUD?
    try:
        # READ test
        db.execute(text("SELECT 1"))
        # WRITE test - create a temp table, insert, delete, drop
        # This proves INSERT + DELETE works without touching our real tables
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
