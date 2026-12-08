const USER_KEY = "examlab-user";

export const byId = id => document.getElementById(id);

export function node(tag, text) {
    const element = document.createElement(tag);
    if (text !== undefined) element.textContent = text;
    return element;
}

export function link(text, href) {
    const anchor = node("a", text);
    anchor.href = href;
    return anchor;
}

export function setStatus(status, message) {
    status.textContent = message;
    status.hidden = !message;
}

export function readId(name) {
    const id = Number(new URLSearchParams(location.search).get(name));
    return Number.isSafeInteger(id) && id > 0 ? id : null;
}

function readUser() {
    try {
        const account = JSON.parse(sessionStorage.getItem(USER_KEY));
        if (Number.isSafeInteger(account?.user_id) && ["teacher", "student"].includes(account.role)) {
            return account;
        }
    } catch {
        // An incomplete browser session can sign in again.
    }
    return null;
}

export const user = readUser();

export function saveUser({ user_id, role, username }) {
    sessionStorage.setItem(USER_KEY, JSON.stringify({ user_id, role, username }));
}

function loginUrl(next) {
    return `login.html?next=${encodeURIComponent(next)}`;
}

export function requireRole(role, status) {
    const next = location.pathname.split("/").at(-1) + location.search;
    if (!user) {
        location.replace(loginUrl(next));
        return null;
    }
    if (user.role !== role) {
        setStatus(status, `You’re signed in as a ${user.role}. `);
        status.append(link(`Sign in as a ${role}`, loginUrl(next)), " to use this page.");
        return null;
    }
    return user;
}

export function formText(fields, name, label) {
    const value = String(fields.get(name) ?? "").trim();
    if (!value) throw new Error(`Enter ${label}.`);
    return value;
}

export function connectForm(form, status, pending, submit) {
    const button = form.querySelector('button[type="submit"]');
    form.addEventListener("submit", async event => {
        event.preventDefault();
        if (button.disabled) return;
        const fields = new FormData(form);
        button.disabled = true;
        setStatus(status, pending);
        try {
            await submit(fields);
        } catch (error) {
            setStatus(status, error.message);
        } finally {
            button.disabled = false;
        }
    });
    button.disabled = false;
}

function updateNavigation() {
    const nav = document.querySelector("header nav");
    if (!nav) return;
    const accountLinks = [...nav.querySelectorAll('a[href="login.html"], a[href="register.html"]')];
    if (user && accountLinks.length) {
        const signOut = accountLinks[0];
        signOut.textContent = "Logout";
        signOut.href = "index.html";
        signOut.addEventListener("click", () => sessionStorage.removeItem(USER_KEY));
        for (const anchor of accountLinks.slice(1)) {
            (anchor.closest("li") ?? anchor).hidden = true;
        }
    } else if (!user) {
        for (const anchor of accountLinks) {
            if (anchor.textContent.trim() === "Logout") anchor.textContent = "Login";
        }
    }

    if (user) {
        const requiredRole = user.role === "teacher" ? "student" : "teacher";
        const unavailablePage = requiredRole === "student" ? "my-attempts.html" : "create-quiz.html";
        for (const anchor of nav.querySelectorAll(`a[href="${unavailablePage}"]`)) {
            (anchor.closest("li") ?? anchor).hidden = true;
        }
        for (const anchor of document.querySelectorAll(`main a[href="${unavailablePage}"]`)) {
            anchor.href = loginUrl(unavailablePage);
            anchor.textContent = `Sign in as a ${requiredRole}`;
        }
    }
}

updateNavigation();

window.addEventListener("pageshow", event => {
    if (event.persisted && readUser()?.user_id !== user?.user_id) location.reload();
});
