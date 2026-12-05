# Quiz Web Application

Build a web application where users can create quizzes, answer questions, submit their attempts, and view their scores.

The application makes it easier to create online assessments and keep track of quiz results.

## Main Features
- User registration and login
- Create a quiz with a title and description
- Add multiple-choice questions to a quiz
- Add answer options and identify the correct answer
- View available quizzes
- Take a quiz and submit answers
- Automatically calculate the score
- View quiz results and previous attempts
- Edit and delete quizzes

## Database Design / ER Diagram

![ER Diagram](https://github.com/user-attachments/assets/db38c610-bd82-4871-b46b-b3bd65672f5f)

### Relationships
- users (1) -> quizzes (Many) : One user creates many quizzes
- quizzes (1) -> questions (Many) : One quiz has many questions
- questions (1) -> answer_options (Many) : One question has many answer options
- users (1) -> quiz_attempts (Many) : One user has many attempts
- quizzes (1) -> quiz_attempts (Many) : One quiz has many attempts
- quiz_attempts (1) -> student_answers (Many) : One attempt has many student answers
- questions (1) -> student_answers (Many) : One question appears in many student answers
- answer_options (1) -> student_answers (Many) : One answer option can be selected in many student answers

### Database Tables
- users
- quizzes
- questions
- answer_options
- quiz_attempts
- student_answers

## Project Structure
- frontend/ - Frontend application (in progress by teammate)
- backend/ - FastAPI backend, see backend/README.md for setup

## Tech Stack
- Backend: FastAPI + SQLAlchemy + MySQL (TiDB Cloud)
- Frontend: To be added by frontend teammate
- Auth: bcrypt password hashing
- Package Manager: UV or PIP

## How To Run

### Backend
Full setup is in backend/README.md

Short version:
    cd backend
    uv sync
    uv run uvicorn main:app --reload

Then open:
    http://127.0.0.1:8000/docs

### Frontend
To be added by frontend teammate. See frontend/README.md when available.

## Team
- Backend: You
- Frontend: Teammate
