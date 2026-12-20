const { test } = require("node:test");
const assert = require("node:assert/strict");
const fs = require("node:fs");
const path = require("node:path");
const vm = require("node:vm");

const APP_JS = fs.readFileSync(path.join(__dirname, "../../frontend/admin/timescale/app.js"), "utf8");

// Вирізає з app.js оголошення функції за назвою (до наступного "\n}\n").
function extract(name) {
    const start = APP_JS.indexOf(`function ${name}(`);
    assert.notEqual(start, -1, `function ${name} not found`);
    const end = APP_JS.indexOf("\n}\n", start);
    return APP_JS.slice(start, end + 2);
}

// Мінімальний фейковий DOM-елемент: тільки те, що потрібно createWheel.
function fakeElement() {
    const listeners = {};
    return {
        className: "",
        innerHTML: "",
        scrollTop: 0,
        scrolledTo: null,
        scrollTo(options) { this.scrolledTo = options.top; },
        addEventListener: (type, fn) => { listeners[type] = fn; },
        fire: (type) => listeners[type](),
    };
}

function loadWheel() {
    const timers = [];
    const sandbox = {
        document: { createElement: fakeElement },
        setTimeout: (fn) => { timers.push(fn); return timers.length; },
        clearTimeout: () => {},
        requestAnimationFrame: (fn) => fn(),
    };
    vm.createContext(sandbox);
    const code = `const WHEEL_ITEM_HEIGHT = 40;\nconst WHEEL_COPIES = 5;\nconst WHEEL_SETTLE_MS = 80;\n${extract("pad")}\n${extract("createWheel")}\n;({ pad, createWheel });`;
    return { ...vm.runInContext(code, sandbox), flush: () => timers.splice(0).at(-1)() };
}

const H = 40;
// Позиція значення з індексом i в середній (третій з п'яти) копії.
const middle = (count, i) => (2 * count + i) * H;

function scrollAndSettle(wheel, flush, top) {
    wheel.scrollTop = top;
    wheel.fire("scroll");
    flush();
}


test("pad adds a leading zero", () => {
    const { pad } = loadWheel();
    assert.equal(pad(7), "07");
    assert.equal(pad(23), "23");
});

test("values are repeated for endless scrolling", () => {
    const { createWheel } = loadWheel();
    const wheel = createWheel(24, 1, "09", () => {});
    const items = wheel.innerHTML.match(/wheel-item">(\d\d)</g).map(s => s.slice(-3, -1));
    assert.equal(items.length, 24 * 5);
    assert.deepEqual(items.slice(22, 26), ["22", "23", "00", "01"]);
});

test("wheel starts at the initial value in the middle copy", () => {
    const { createWheel } = loadWheel();
    const wheel = createWheel(24, 1, "09", () => {});
    assert.equal(wheel.scrollTop, middle(24, 9));
});

test("unknown initial value falls back to the first item", () => {
    const { createWheel } = loadWheel();
    const wheel = createWheel(60, 5, "07", () => {});
    assert.equal(wheel.scrollTop, middle(12, 0));
});

test("aligned stop picks the centered value", () => {
    const { createWheel, flush } = loadWheel();
    const picked = [];
    const wheel = createWheel(60, 5, "00", v => picked.push(v));

    scrollAndSettle(wheel, flush, middle(12, 3));

    assert.deepEqual(picked, ["15"]);
});

test("stop between values snaps smoothly to the nearest one", () => {
    const { createWheel, flush } = loadWheel();
    const picked = [];
    const wheel = createWheel(24, 1, "00", v => picked.push(v));

    scrollAndSettle(wheel, flush, middle(24, 5) + 15);

    assert.equal(wheel.scrolledTo, middle(24, 5));
    assert.deepEqual(picked, []);
});

test("scrolling past 23 continues with 00 and recenters", () => {
    const { createWheel, flush } = loadWheel();
    const picked = [];
    const wheel = createWheel(24, 1, "23", v => picked.push(v));

    scrollAndSettle(wheel, flush, middle(24, 23) + 2 * H);

    assert.deepEqual(picked, ["01"]);
    assert.equal(wheel.scrollTop, middle(24, 1));
});

test("scrolling before 00 continues with 23", () => {
    const { createWheel, flush } = loadWheel();
    const picked = [];
    const wheel = createWheel(24, 1, "00", v => picked.push(v));

    scrollAndSettle(wheel, flush, middle(24, 0) - H);

    assert.deepEqual(picked, ["23"]);
    assert.equal(wheel.scrollTop, middle(24, 23));
});

test("same value is not reported twice", () => {
    const { createWheel, flush } = loadWheel();
    const picked = [];
    const wheel = createWheel(24, 1, "09", v => picked.push(v));

    scrollAndSettle(wheel, flush, middle(24, 9) + 24 * H);

    assert.deepEqual(picked, []);
    assert.equal(wheel.scrollTop, middle(24, 9));
});
