import { list, loadQuestions, request } from "./api.js";
import { byId, link, node, readId, requireRole, setStatus } from "./app.js";

const status = byId("page-status");
const student = requireRole("student", status);
const rows = byId("attempt-rows");

function scorePercent(attempt) {
    return attempt.total_questions ? `${Math.round(attempt.score * 100 / attempt.total_questions)}%` : "—";
}

function date(value) {
    const parsed = new Date(value);
    return value && Number.isFinite(parsed.getTime()) ? parsed.toLocaleDateString() : "—";
}

async function showHistory(attempts) {
    if (!attempts.length) {
        setStatus(status, "You have no quiz attempts yet.");
        return;
    }
    const quizzes = await list("/quizes/");
    const titles = new Map(quizzes.map(({ id, title }) => [id, title]));
    attempts.sort((a, b) => b.id - a.id).forEach((attempt, index) => {
        const row = node("tr");
        const cells = [
            index + 1,
            titles.get(attempt.quiz_id) ?? `Quiz ${attempt.quiz_id}`,
            date(attempt.completed_at),
            `${attempt.score}/${attempt.total_questions}`,
            scorePercent(attempt),
        ];
        row.append(...cells.map(value => node("td", value)));
        const action = node("td");
        action.append(link("View Result", `results.html?attempt_id=${attempt.id}`));
        row.append(action);
        rows.append(row);
    });
    byId("attempt-table").hidden = false;
    setStatus(status, "");
}

async function showResult(attempts) {
    const attempt = attempts.find(item => item.id === readId("attempt_id"));
    if (!attempt) throw new Error("Select an attempt from My Attempts.");
    const [quiz, questions, answers] = await Promise.all([
        request(`/quizes/${attempt.quiz_id}`),
        loadQuestions(attempt.quiz_id),
        list(`/student-answers/attempt/${attempt.id}`),
    ]);

    byId("result-title").textContent = quiz.title;
    byId("result-student").textContent = student.username;
    byId("result-date").textContent = date(attempt.completed_at);
    byId("result-score").textContent = `${attempt.score} / ${attempt.total_questions}`;
    byId("result-percent").textContent = scorePercent(attempt);
    byId("result-correct").textContent = answers.filter(answer => answer.is_correct).length;
    byId("result-incorrect").textContent = answers.filter(answer => !answer.is_correct).length;
    byId("result-answered").textContent = answers.length;

    const review = byId("answer-review");
    const byQuestion = new Map(questions.map(question => [question.id, question]));
    for (const answer of answers) {
        const question = byQuestion.get(answer.question_id);
        const option = question?.options.find(item => item.id === answer.selected_option_id);
        const item = node("article");
        item.append(
            node("h4", question?.question_text ?? `Question ${answer.question_id}`),
            node("p", option?.option_text ?? `Answer option ${answer.selected_option_id}`),
            node("p", answer.is_correct ? "Correct" : "Incorrect"),
        );
        review.append(item);
    }
    if (!answers.length) review.append(node("p", "There are no saved answers for this attempt."));
    byId("result-details").hidden = false;
    setStatus(status, "");
}

if (student) {
    try {
        setStatus(status, "Loading attempts…");
        const attempts = await list(`/quiz-attempts/user/${student.user_id}`);
        if (rows) await showHistory(attempts);
        else await showResult(attempts);
    } catch (error) {
        setStatus(status, error.message);
    }
}
