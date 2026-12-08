import { list } from "./api.js";
import { byId, link, node, setStatus, user } from "./app.js";

const status = byId("page-status");
const cards = byId("quiz-list");
if (user?.role === "student") byId("quiz-creation").hidden = true;

try {
    const quizzes = await list("/quizes/");
    for (const quiz of quizzes) {
        const card = node("article");
        card.append(node("h3", quiz.title));
        if (quiz.description) card.append(node("p", quiz.description));
        if (user?.role !== "teacher") {
            card.append(link("Take This Quiz", `take-quiz.html?quiz_id=${quiz.id}`));
        } else if (quiz.created_by === user.user_id) {
            card.append(link("Edit Quiz", `edit-quiz.html?quiz_id=${quiz.id}`));
        }
        cards.append(card);
    }
    const deleted = new URLSearchParams(location.search).has("deleted");
    setStatus(status, deleted ? "Quiz deleted." : quizzes.length ? "" : "No quizzes yet.");
} catch (error) {
    setStatus(status, error.message);
}
