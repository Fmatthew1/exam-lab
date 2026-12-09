import { loadQuestions, request } from "./api.js";
import { byId, connectForm, node, readId, requireRole, setStatus } from "./app.js";

const status = byId("page-status");
const student = requireRole("student", status);
const quizId = readId("quiz_id");
const form = byId("take-quiz-form");

function showQuestion(question) {
    const fieldset = node("fieldset");
    fieldset.append(node("legend", question.question_text));
    for (const option of question.options) {
        const choice = node("input");
        choice.type = "radio";
        choice.name = `question_${question.id}`;
        choice.value = option.id;
        choice.required = true;
        const label = node("label");
        label.append(choice, option.option_text);
        const row = node("div");
        row.append(label);
        fieldset.append(row);
    }
    return fieldset;
}

if (student) {
    try {
        if (!quizId) throw new Error("Select a quiz from Available Quizzes.");
        setStatus(status, "Loading quiz…");
        const [quiz, questions] = await Promise.all([
            request(`/quizes/${quizId}/take`),
            loadQuestions(quizId),
        ]);
        byId("quiz-title").textContent = quiz.title;
        const description = byId("quiz-description");
        description.textContent = quiz.description ?? "";
        description.hidden = !quiz.description;
        if (!questions.length || questions.some(question => !question.options.length)) {
            throw new Error("This quiz needs questions and answer options before you can take it.");
        }

        const questionList = byId("quiz-questions");
        questionList.append(...questions.map(showQuestion));
        form.hidden = false;
        setStatus(status, "");

        let attemptId;
        let selections;
        const params = { requester_id: student.user_id };
        connectForm(form, byId("submit-status"), "Submitting quiz…", async fields => {
            if (!selections) {
                selections = questions.map(question => ({
                    question_id: question.id,
                    selected_option_id: Number(fields.get(`question_${question.id}`)),
                }));
                for (const fieldset of questionList.querySelectorAll("fieldset")) fieldset.disabled = true;
            }
            if (!attemptId) {
                const attempt = await request("/quiz-attempts/", {
                    method: "POST",
                    params,
                    body: { user_id: student.user_id, quiz_id: quizId, total_questions: questions.length },
                });
                attemptId = attempt.id;
            }
            for (const answer of selections) {
                await request("/student-answers/", {
                    method: "POST",
                    params,
                    body: { attempt_id: attemptId, ...answer },
                });
            }
            await request(`/quiz-attempts/${attemptId}/finish`, { method: "POST", params });
            location.href = `results.html?attempt_id=${attemptId}`;
        });
    } catch (error) {
        setStatus(status, error.message);
    }
}
