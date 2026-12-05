from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

app = FastAPI()

app.get("/")
def get_root():
  return {"message": "Welcome to Exam-Lab API"}
