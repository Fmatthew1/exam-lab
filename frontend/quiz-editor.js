import { loadQuestions, request } from "./api.js";
import { byId, connectForm, formText, node, readId, requireRole, setStatus } from "./app.js";

const form = byId("quiz-form");
const status = byId("page-status");
const teacher = requireRole("teacher", status);

function quizFields(fields) {
    return {
        title: formText(fields, "title", "a quiz title"),
        description: fields.get("description").trim(),
    };
}

function write(path, method, body) {
    return request(path, { method, body, params: { requester_id: teacher.user_id } });
}

function control(labelText, input) {
    const label = node("label", labelText);
    label.append(input);
    return label;
}

function formControls(formElement, submitText) {
    const actions = node("div");
    actions.className = "form-actions";
    const submit = node("button", submitText);
    submit.type = "submit";
    actions.append(submit);
    const feedback = node("p");
    feedback.setAttribute("role", "status");
    feedback.hidden = true;
    formElement.append(actions, feedback);
    return { actions, feedback };
}

function onDelete(button, feedback, message, remove) {
    button.addEventListener("click", async () => {
        if (!window.confirm(message)) return;
        button.disabled = true;
        setStatus(feedback, "Deleting…");
        try {
            await remove();
        } catch (error) {
            setStatus(feedback, error.message);
        } finally {
            button.disabled = false;
        }
    });
}

function optionForm(questionId, option, options) {
    const row = node("form");
    row.className = "quiz-editor-row";
    if (option) row.dataset.optionId = option.id;

    const text = node("input");
    text.name = "option_text";
    text.required = true;
    text.maxLength = 255;
    text.value = option?.option_text ?? "";
    const correct = node("input");
    correct.type = "checkbox";
    correct.name = "is_correct";
    correct.checked = option?.is_correct ?? false;
    const correctLabel = node("label");
    correctLabel.append(correct, "Correct answer (optional)");
    row.append(control("Answer option", text), correctLabel);
    const { actions, feedback } = formControls(row, option ? "Save Option" : "Add Option");

    connectForm(row, feedback, "Saving option…", async fields => {
        const body = { option_text: formText(fields, "option_text", "an answer option") };
        const isCorrect = fields.has("is_correct");
        let saved;
        if (option) {
            body.is_correct = isCorrect;
            saved = await write(`/answer-options/${option.id}`, "PUT", body);
            text.value = saved.option_text;
            correct.checked = saved.is_correct;
        } else {
            body.question_id = questionId;
            if (isCorrect) body.is_correct = true;
            saved = await write("/answer-options/", "POST", body);
            options.insertBefore(optionForm(questionId, saved, options), row);
            row.reset();
        }
        if (saved.is_correct) {
            for (const item of options.querySelectorAll("form[data-option-id]")) {
                item.elements.is_correct.checked = Number(item.dataset.optionId) === saved.id;
            }
        }
        setStatus(feedback, "Option saved.");
    });

    if (option) {
        const remove = node("button", "Delete Option");
        remove.type = "button";
        remove.className = "btn-danger";
        actions.append(remove);
        onDelete(remove, feedback, "Delete this answer option?", async () => {
            await write(`/answer-options/${option.id}`, "DELETE");
            row.remove();
        });
    }
    return row;
}

function questionSection(question) {
    const section = node("fieldset");
    section.dataset.questionId = question.id;
    section.append(node("legend", "Question"));

    const questionForm = node("form");
    const text = node("textarea");
    text.name = "question_text";
    text.rows = 2;
    text.required = true;
    text.maxLength = 500;
    text.value = question.question_text;
    questionForm.append(control("Question text", text));
    const { actions, feedback } = formControls(questionForm, "Save Question");
    connectForm(questionForm, feedback, "Saving question…", async fields => {
        const saved = await write(`/questions/${question.id}`, "PUT", {
            question_text: formText(fields, "question_text", "the question text"),
        });
        text.value = saved.question_text;
        setStatus(feedback, "Question saved.");
    });
    const remove = node("button", "Delete Question");
    remove.type = "button";
    remove.className = "btn-danger";
    actions.append(remove);
    onDelete(remove, feedback, "Delete this question and its recorded answers?", async () => {
        await write(`/questions/${question.id}`, "DELETE");
        section.remove();
    });

    const options = node("div");
    options.append(...question.options.map(option => optionForm(question.id, option, options)));
    options.append(optionForm(question.id, null, options));
    section.append(questionForm, node("h4", "Answer Options"), options);
    return section;
}

async function openEditor() {
    const quizId = readId("quiz_id");
    if (!quizId) throw new Error("Select a quiz from Available Quizzes.");
    setStatus(status, "Loading quiz…");
    const quiz = await request(`/quizes/${quizId}`);
    if (quiz.created_by !== teacher.user_id) throw new Error("You can only edit your own quizzes.");
    const questions = await loadQuestions(quizId);

    form.elements.title.value = quiz.title;
    form.elements.description.value = quiz.description ?? "";
    connectForm(form, status, "Saving quiz…", async fields => {
        const { title, description } = quizFields(fields);
        const body = {};
        if (title !== quiz.title) body.title = title;
        if (description !== (quiz.description ?? "")) body.description = description || null;
        if (Object.keys(body).length) {
            Object.assign(quiz, await write(`/quizes/${quizId}`, "PUT", body));
        }
        setStatus(status, "Quiz details saved.");
    });
    const deleteQuiz = byId("delete-quiz");
    onDelete(deleteQuiz, status, "Delete this quiz and its recorded attempts?", async () => {
        await write(`/quizes/${quizId}`, "DELETE");
        location.href = "quizzes.html?deleted=1";
    });

    const questionList = byId("question-list");
    questionList.append(...questions.map(questionSection));
    const addQuestion = byId("add-question");
    const questionStatus = byId("question-status");
    connectForm(addQuestion, questionStatus, "Adding question…", async fields => {
        const question = await write("/questions/", "POST", {
            quiz_id: quizId,
            question_text: formText(fields, "question_text", "the question text"),
        });
        questionList.append(questionSection({ ...question, options: [] }));
        addQuestion.reset();
        setStatus(questionStatus, "Question added.");
    });

    form.hidden = false;
    byId("question-editor").hidden = false;
    const created = new URLSearchParams(location.search).has("created");
    setStatus(status, created ? "Quiz created. Add your questions and answer options below." : "");
}

if (teacher) {
    if (form.dataset.mode === "create") {
        form.hidden = false;
        connectForm(form, status, "Creating quiz…", async fields => {
            const { title, description } = quizFields(fields);
            const body = { title, created_by: teacher.user_id };
            if (description) body.description = description;
            const quiz = await request("/quizes/", { method: "POST", body });
            location.href = `edit-quiz.html?quiz_id=${quiz.id}&created=1`;
        });
    } else {
        try {
            await openEditor();
        } catch (error) {
            setStatus(status, error.message);
        }
    }
}
