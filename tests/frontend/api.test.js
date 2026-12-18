const { test } = require("node:test");
const assert = require("node:assert/strict");
const fs = require("node:fs");
const path = require("node:path");
const vm = require("node:vm");

const API_JS = fs.readFileSync(path.join(__dirname, "../../frontend/js/api.js"), "utf8");

// Завантажує api.js у пісочницю з підробленими Telegram SDK і fetch,
// так само як браузер виконав би його через <script>.
function loadApi(fetchImpl) {
    const alerts = [];
    const calls = [];
    const sandbox = {
        window: { Telegram: { WebApp: { initData: "INIT", showAlert: (text) => alerts.push(text) } } },
        fetch: async (url, options) => {
            calls.push({ url, options });
            return fetchImpl(url, options);
        },
        console: { error: () => {} },
    };
    vm.createContext(sandbox);
    const exported = vm.runInContext(`${API_JS}\n;({ api, ApiError, errorMessage, showError });`, sandbox);
    return { ...exported, alerts, calls };
}

function jsonResponse(status, data) {
    return {
        ok: status >= 200 && status < 300,
        status,
        json: async () => data,
    };
}

// ---------- api() ----------

test("GET: префікс /api, initData у заголовках, без Content-Type і body", async () => {
    const ctx = loadApi(() => jsonResponse(200, [{ id: 1 }]));

    const result = await ctx.api("/hosts");

    const { url, options } = ctx.calls[0];
    assert.equal(url, "/api/hosts");
    assert.equal(options.method, "GET");
    assert.equal(options.headers["X-Telegram-Init-Data"], "INIT");
    assert.equal(options.headers["Content-Type"], undefined);
    assert.equal(options.body, undefined);
    assert.equal(result[0].id, 1);
});

test("POST: тіло серіалізується в JSON і додається Content-Type", async () => {
    const ctx = loadApi(() => jsonResponse(201, { slot_id: 7 }));

    const result = await ctx.api("/host/slots", { method: "POST", body: { start_time: "10:00" } });

    const { options } = ctx.calls[0];
    assert.equal(options.method, "POST");
    assert.equal(options.headers["Content-Type"], "application/json");
    assert.equal(options.body, '{"start_time":"10:00"}');
    assert.equal(result.slot_id, 7);
});

test("204: повертає null і не читає тіло", async () => {
    const ctx = loadApi(() => ({
        ok: true,
        status: 204,
        json: async () => { throw new Error("204 не має тіла"); },
    }));

    const result = await ctx.api("/host/slots/1", { method: "DELETE" });

    assert.equal(result, null);
});

test("помилка з JSON: кидає ApiError зі status і detail", async () => {
    const ctx = loadApi(() => jsonResponse(409, { detail: "Слот перетинається з існуючим" }));

    await assert.rejects(ctx.api("/host/slots", { method: "POST", body: {} }), (error) => {
        assert.ok(error instanceof ctx.ApiError);
        assert.equal(error.status, 409);
        assert.equal(error.detail, "Слот перетинається з існуючим");
        return true;
    });
});

test("помилка без JSON (502 від nginx): ApiError з detail = null", async () => {
    const ctx = loadApi(() => ({
        ok: false,
        status: 502,
        json: async () => { throw new SyntaxError("Unexpected token <"); },
    }));

    await assert.rejects(ctx.api("/hosts"), (error) => {
        assert.ok(error instanceof ctx.ApiError);
        assert.equal(error.status, 502);
        assert.equal(error.detail, null);
        return true;
    });
});

test("мережа недоступна: помилка fetch летить далі як є", async () => {
    const ctx = loadApi(() => { throw new TypeError("Failed to fetch"); });

    await assert.rejects(ctx.api("/hosts"), (error) => {
        assert.ok(!(error instanceof ctx.ApiError));
        assert.equal(error.message, "Failed to fetch");
        return true;
    });
});

// ---------- errorMessage() ----------

test("errorMessage: рядок detail з errors.py показується як є", () => {
    const ctx = loadApi(() => jsonResponse(200, null));

    const message = ctx.errorMessage(new ctx.ApiError(404, "Слот не знайдено"));

    assert.equal(message, "Слот не знайдено");
});

test("errorMessage: помилка валідації Pydantic без префікса 'Value error, '", () => {
    const ctx = loadApi(() => jsonResponse(200, null));
    const detail = [{ msg: "Value error, Не можна створити слот у минулому" }];

    const message = ctx.errorMessage(new ctx.ApiError(422, detail));

    assert.equal(message, "Не можна створити слот у минулому");
});

test("errorMessage: ApiError без detail — загальний текст", () => {
    const ctx = loadApi(() => jsonResponse(200, null));

    assert.equal(ctx.errorMessage(new ctx.ApiError(502, null)), "Щось пішло не так. Спробуйте ще раз");
    assert.equal(ctx.errorMessage(new ctx.ApiError(422, [])), "Щось пішло не так. Спробуйте ще раз");
});

test("errorMessage: не ApiError — немає зв'язку", () => {
    const ctx = loadApi(() => jsonResponse(200, null));

    const message = ctx.errorMessage(new TypeError("Failed to fetch"));

    assert.equal(message, "Немає зв'язку з сервером. Спробуйте ще раз");
});

// ---------- showError() ----------

test("showError: показує текст через tg.showAlert", () => {
    const ctx = loadApi(() => jsonResponse(200, null));

    ctx.showError(new ctx.ApiError(409, "Слот уже заброньований, його не можна змінити"));

    assert.deepEqual(ctx.alerts, ["Слот уже заброньований, його не можна змінити"]);
});
