-- ExamLab database schema for MySQL 8
-- Run this file in MySQL Workbench on the server used by the ExamLab backend.

CREATE DATABASE IF NOT EXISTS examlab
    CHARACTER SET utf8mb4
    COLLATE utf8mb4_0900_ai_ci;

USE examlab;

CREATE TABLE IF NOT EXISTS users (
    id INT NOT NULL AUTO_INCREMENT,
    username VARCHAR(50) NOT NULL,
    email_address VARCHAR(255) NOT NULL,
    first_name VARCHAR(100) NOT NULL,
    last_name VARCHAR(100) NOT NULL,
    sex VARCHAR(10) NOT NULL,
    status VARCHAR(20) NOT NULL,
    hashed_password VARCHAR(255) NOT NULL,
    role VARCHAR(20) NOT NULL,
    created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,

    PRIMARY KEY (id),
    UNIQUE KEY ix_users_username (username),
    UNIQUE KEY ix_users_email_address (email_address)
) ENGINE=InnoDB;

CREATE TABLE IF NOT EXISTS quizzes (
    id INT NOT NULL AUTO_INCREMENT,
    title VARCHAR(200) NOT NULL,
    description TEXT,
    created_by INT NOT NULL,
    created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,

    PRIMARY KEY (id),
    KEY ix_quizzes_created_by (created_by),
    CONSTRAINT fk_quizzes_created_by
        FOREIGN KEY (created_by) REFERENCES users (id)
) ENGINE=InnoDB;

CREATE TABLE IF NOT EXISTS questions (
    id INT NOT NULL AUTO_INCREMENT,
    quiz_id INT NOT NULL,
    question_text VARCHAR(500) NOT NULL,

    PRIMARY KEY (id),
    KEY ix_questions_quiz_id (quiz_id),
    CONSTRAINT fk_questions_quiz_id
        FOREIGN KEY (quiz_id) REFERENCES quizzes (id)
) ENGINE=InnoDB;

CREATE TABLE IF NOT EXISTS answer_options (
    id INT NOT NULL AUTO_INCREMENT,
    question_id INT NOT NULL,
    option_text VARCHAR(255) NOT NULL,
    is_correct BOOLEAN NOT NULL,

    PRIMARY KEY (id),
    KEY ix_answer_options_question_id (question_id),
    CONSTRAINT fk_answer_options_question_id
        FOREIGN KEY (question_id) REFERENCES questions (id)
) ENGINE=InnoDB;

CREATE TABLE IF NOT EXISTS quiz_attempts (
    id INT NOT NULL AUTO_INCREMENT,
    user_id INT NOT NULL,
    quiz_id INT NOT NULL,
    score INT NOT NULL,
    total_questions INT NOT NULL,
    completed_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,

    PRIMARY KEY (id),
    KEY ix_quiz_attempts_user_id (user_id),
    KEY ix_quiz_attempts_quiz_id (quiz_id),
    CONSTRAINT fk_quiz_attempts_user_id
        FOREIGN KEY (user_id) REFERENCES users (id),
    CONSTRAINT fk_quiz_attempts_quiz_id
        FOREIGN KEY (quiz_id) REFERENCES quizzes (id)
) ENGINE=InnoDB;

CREATE TABLE IF NOT EXISTS student_answers (
    id INT NOT NULL AUTO_INCREMENT,
    attempt_id INT NOT NULL,
    question_id INT NOT NULL,
    selected_option_id INT NOT NULL,
    is_correct BOOLEAN NOT NULL,

    PRIMARY KEY (id),
    UNIQUE KEY uq_attempt_question (attempt_id, question_id),
    KEY ix_student_answers_question_id (question_id),
    KEY ix_student_answers_selected_option_id (selected_option_id),
    CONSTRAINT fk_student_answers_attempt_id
        FOREIGN KEY (attempt_id) REFERENCES quiz_attempts (id),
    CONSTRAINT fk_student_answers_question_id
        FOREIGN KEY (question_id) REFERENCES questions (id),
    CONSTRAINT fk_student_answers_selected_option_id
        FOREIGN KEY (selected_option_id) REFERENCES answer_options (id)
) ENGINE=InnoDB;

SHOW TABLES;
