const WHEEL_ITEM_HEIGHT = 40;
const WHEEL_COPIES = 5;
const WHEEL_SETTLE_MS = 80;

function pad(n) {
    return String(n).padStart(2, "0");
}

function createWheel(count, step, selected, onChange) {
    const wheel = document.createElement("div");
    wheel.className = "wheel";

    const values = [];
    for (let i = 0; i < count; i += step) {
        values.push(pad(i));
    }

    const copyHeight = values.length * WHEEL_ITEM_HEIGHT;
    const middleCopy = Math.floor(WHEEL_COPIES / 2);
    const items = Array.from({ length: WHEEL_COPIES }, () => values).flat();

    wheel.innerHTML =
        '<div class="wheel-spacer"></div>' +
        items.map(v => `<div class="wheel-item">${v}</div>`).join("") +
        '<div class="wheel-spacer"></div>';

    let timer;
    let lastValue = null;
    wheel.addEventListener("scroll", () => {
        clearTimeout(timer);
        timer = setTimeout(() => {
            const index = Math.min(Math.round(wheel.scrollTop / WHEEL_ITEM_HEIGHT), items.length - 1);
            const target = index * WHEEL_ITEM_HEIGHT;

            if (Math.abs(wheel.scrollTop - target) > 1) {
                wheel.scrollTo({ top: target, behavior: "smooth" });
                return;
            }

            const valueIndex = index % values.length;
            wheel.scrollTop = middleCopy * copyHeight + valueIndex * WHEEL_ITEM_HEIGHT;

            if (values[valueIndex] !== lastValue) {
                lastValue = values[valueIndex];
                onChange(lastValue);
            }
        }, WHEEL_SETTLE_MS);
    });

    wheel.scrollToValue = (value) => {
        const index = Math.max(values.indexOf(value), 0);
        lastValue = values[index];
        wheel.scrollTop = middleCopy * copyHeight + index * WHEEL_ITEM_HEIGHT;
    };

    requestAnimationFrame(() => wheel.scrollToValue(selected));
    return wheel;
}


function initWheelPickers() {
    document.querySelectorAll(".wheel-picker").forEach(picker => {
        const input = document.querySelector(`.${picker.dataset.target}`);
        let [hours, minutes] = input.value.split(":");

        const update = () => {
            input.value = `${hours}:${minutes}`;
            input.dispatchEvent(new Event("input"));
        };

        const hourWheel = createWheel(24, 1, hours, v => { hours = v; update(); });
        const minuteWheel = createWheel(60, 1, minutes, v => { minutes = v; update(); });

        picker.append(hourWheel, minuteWheel);
    });
}