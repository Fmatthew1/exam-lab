# Quiz App - Backend

FastAPI backend for the Quiz Web Application. Users can register, login, create quizzes, add questions and answer options, take quizzes, and view scores.

## Tech Stack
- FastAPI
- SQLAlchemy
- MySQL (TiDB Cloud)
- bcrypt for password hashing
- UV or PIP for package management

## Project Structure
- app/models/ - Database models (users, quizzes, questions, answer_options, quiz_attempts, student_answers)
- app/schemas/ - Pydantic schemas
- app/routers/ - API routes
- app/core/db/ - Database connection
- main.py - App entry point

## ER Diagram
See the main README in the project root for the full ER Diagram.

## Setup

### 1. Go to backend folder
Windows / Mac / Linux:
    cd backend

### 2. Create a virtual environment and install dependencies

Option A - Using UV (Recommended)
Windows / Mac / Linux:
    uv sync

Option B - Using PIP

Windows (Command Prompt / PowerShell):
    python -m venv .venv
    .venv\Scripts\activate
    pip install -r requirements.txt

Mac / Linux:
    python3 -m venv .venv
    source .venv/bin/activate
    pip install -r requirements.txt

### 3. Create .env file
Create a file named .env inside the backend folder and add:
    DATABASE_URL=mysql+pymysql://USER:PASSWORD@HOST:4000/test?ssl_ca=...

Replace USER, PASSWORD, HOST with your TiDB Cloud details. Do not commit this file to GitHub.

### 4. Run the server

If you used UV:
Windows / Mac / Linux:
    uv run uvicorn main:app --reload

If you used PIP:
Windows / Mac / Linux:
    uvicorn main:app --reload

### 5. Test the API
Open in your browser:
    http://127.0.0.1:8000/docs

You should see the Swagger UI. Test Register -> Login -> Create Quiz.

### 6. Run the backend tests
Activate the backend virtual environment, then run:

    python -m pytest

The test suite uses an in-memory SQLite database and does not connect to the configured MySQL database.

## Common Issues
- If `uv` is not recognized on Windows, close and reopen PowerShell after installing UV, or use PIP option.
- If python is not recognized on Windows, use py -m venv .venv instead of python -m venv .venv.
- If port 8000 is already in use, stop the old server with Ctrl + C and run again.
- If you get a database connection error, check your DATABASE_URL in .env and your internet connection.
