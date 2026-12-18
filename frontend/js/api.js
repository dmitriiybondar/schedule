const tg = window.Telegram.WebApp;

class ApiError extends Error {
    constructor(status, detail) {
        super(`API ${status}`);
        this.status = status;
        this.detail = detail;
    }
}

async function api(path, { method = "GET", body } = {}) {
    const headers = {
        "X-Telegram-Init-Data": tg.initData,
        "ngrok-skip-browser-warning": "true"
    }
    if (body !== undefined) {
        headers["Content-Type"] = "application/json";
    }

    const response = await fetch(`/api${path}`, {
        method,
        headers,
        body: body === undefined ? undefined : JSON.stringify(body)
    });

    if (!response.ok) {
        let detail = null;
        try {
            detail = (await response.json()).detail;
        } catch {

        }
        throw new ApiError(response.status, detail);
    }

    if (response.status === 204) {
        return null;
    }
    return response.json();
}