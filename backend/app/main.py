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
def read_health():
  return {"message": "API is running"}
