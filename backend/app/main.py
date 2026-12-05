from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

app = FastAPI()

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
