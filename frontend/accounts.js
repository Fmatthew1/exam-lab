import { request } from "./api.js";
import { byId, connectForm, formText, saveUser, setStatus } from "./app.js";

const status = byId("page-status");
const register = byId("register-form");

if (register) {
    connectForm(register, status, "Creating your account…", async fields => {
        const password = fields.get("password");
        if (password !== fields.get("confirm_password")) {
            throw new Error("Passwords do not match.");
        }
        if (new TextEncoder().encode(password).length > 72) {
            throw new Error("Use a shorter password.");
        }

        const body = {
            username: formText(fields, "username", "a username"),
            first_name: formText(fields, "first_name", "your first name"),
            last_name: formText(fields, "last_name", "your last name"),
            email_address: formText(fields, "email_address", "your email address"),
            sex: fields.get("sex"),
            password,
        };
        if (fields.get("role") === "teacher") body.role = "teacher";

        await request("/users/register", { method: "POST", body });
        location.href = "login.html?registered=1";
    });
} else {
    const login = byId("login-form");
    const params = new URLSearchParams(location.search);
    if (params.has("registered")) {
        setStatus(status, "Account created. Sign in to continue.");
    }
    connectForm(login, status, "Signing in…", async fields => {
        const account = await request("/users/login", {
            method: "POST",
            body: {
                username: formText(fields, "username", "your username"),
                password: fields.get("password"),
            },
        });
        saveUser(account);

        const next = params.get("next") ?? "";
        const validPage = /^(quizzes|create-quiz|edit-quiz|take-quiz|my-attempts|results)\.html(?:\?[^#]*)?$/;
        location.href = validPage.test(next) ? next : "quizzes.html";
    });
}
