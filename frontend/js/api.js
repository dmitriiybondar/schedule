"use strict";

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


function errorMessage(error) {
    if (!(error instanceof ApiError)) {
        return "Немає зв'язку з сервером. Спробуйте ще раз";
    }
    if (typeof error.detail === "string") {
        return error.detail;
    }
    if (Array.isArray(error.detail) && error.detail.length > 0) {
        return error.detail[0].msg.replace(/^Value error, /, "");
    }
    return "Щось пішло не так. Спробуйте ще раз";
}

function showError(error) {
    console.error(error);
    tg.showAlert(errorMessage(error));
}