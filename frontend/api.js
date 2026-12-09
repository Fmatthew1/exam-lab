// Set this to the backend URL when running outside local development.
const API_BASE_URL = "http://127.0.0.1:8000";

export async function request(path, { method = "GET", params, body } = {}) {
    const url = new URL(API_BASE_URL.replace(/\/$/, "") + path);
    for (const [name, value] of Object.entries(params ?? {})) {
        url.searchParams.set(name, value);
    }

    let response;
    try {
        response = await fetch(url, {
            method,
            headers: body === undefined ? {} : { "Content-Type": "application/json" },
            body: body === undefined ? undefined : JSON.stringify(body),
            signal: AbortSignal.timeout(15000),
        });
    } catch {
        throw new Error("Could not reach the ExamLab API. Check the connection and try again.");
    }

    const data = await response.json().catch(() => null);
    if (!response.ok) {
        const detail = data?.detail;
        if (response.status < 500 && typeof detail === "string") {
            throw new Error(detail);
        }
        if (response.status === 422 && Array.isArray(detail)) {
            const messages = detail.map(({ loc, msg }) => {
                const field = loc.at(-1).toString().replaceAll("_", " ");
                return `${field} (${msg})`;
            });
            throw new Error(messages.join(". "));
        }
        throw new Error(`The API could not complete the request (HTTP ${response.status}).`);
    }
    if (data === null) {
        throw new Error("The API returned an unexpected response.");
    }
    return data;
}

export async function list(path, params = {}) {
    const limit = 100;
    const items = [];
    for (let skip = 0; ; skip += limit) {
        const page = await request(path, { params: { ...params, skip, limit } });
        items.push(...page);
        if (page.length < limit) return items;
    }
}

export async function loadQuestions(quizId) {
    const questions = await list(`/questions/quiz/${quizId}`);
    return Promise.all(questions.map(async question => ({
        ...question,
        options: await list(`/answer-options/question/${question.id}`),
    })));
}
