let date = "";
let time = "";
let comment = "";
let calendar;

const tg = window.Telegram.WebApp;

document.addEventListener("DOMContentLoaded", () => {
    initCalendar();
    buttonVisibility();
    bookSlot();
});

function initCalendar() {
    calendar = flatpickr(".calendar", {
        inline: true,
        locale: "uk",
        minDate: "today",
        maxDate: new Date().fp_incr(14),
        firstDayOfWeek: 1,
        disableMobile: true,
        monthSelectorType: "static", 
        yearSelectorType: "static",
        dateFormat: "Y-m-d",
        altInput: true,
        altFormat: "d-m-Y",

        onChange: async function(selectedDates, dateStr) {
            date = dateStr;
            time = "";
            buttonVisibility();
            if (!date) return;
            await createSlots();
            checkButtonActivity();
        }
    });
}

async function createSlots() {
    const slots = await getSlotsAPI();
    const header = document.querySelector(".time-header");
    const canvas = document.querySelector(".time-buttons");

    canvas.innerHTML = "";


    if (!slots || slots.length == 0) {
        header.textContent = "Немає вільних годин для бронювання";
        return;
    }
    header.textContent = "Виберіть години для бронювання:";

    slots.forEach(slot => {
        const startTime = slot.start_time;
        const endTime = slot.end_time;
        const slotId = slot.id;

        const button = `<button class="time" data-slot-id=${slotId}>${startTime} <br> ${endTime}</button>`
        canvas.insertAdjacentHTML("beforeend", button);
    });

    setupTimeButtons();
}

function buttonVisibility() {
    const buttons = document.querySelector(".time-buttons")
    buttons.classList.add("hidden");

   if (date !== "") {
        buttons.classList.remove("hidden");
   }
}

function setupTimeButtons() {
    const timeButtons = document.querySelectorAll(".time");

    timeButtons.forEach((button) => {
        button.addEventListener("click", function() {
            timeButtons.forEach(btn => {
                btn.classList.remove("active");
            });

            this.classList.add("active");
            time = this.innerText;
            checkButtonActivity();
        });
    });
}

function checkButtonActivity() {
    const button = document.querySelector(".submit");

    if (date && time) {
        button.classList.remove("unactive-button");
    } else {
        button.classList.add("unactive-button");
    }
}

async function getSlotsAPI() {
    try {
        const initData = tg.initData;
        const hostId = sessionStorage.getItem("hostId");

        const response = await fetch(`/api/hosts/${hostId}/slots?date=${date}`, {
            method: "GET",
            headers: {
                "Content-Type": "application/json",
                "X-Telegram-Init-Data": initData,
                "ngrok-skip-browser-warning": true
            },
        });

        if (response.ok) {
            return await response.json();
        } else {
            const errorData = await response.json();
            console.error("Статус помилки: ", response.status);
            console.error("Деталі помилки: ", errorData);
        }
    }
    catch (error) {
        console.error("Помилка мережі:", error);
    }
}

function bookSlot() {
    const button = document.querySelector(".submit");
    const input = document.querySelector(".comment");

    button.addEventListener("click", async () => {
        if (button.classList.contains("unactive-button")) {
            return; 
        }
        const slotId = document.querySelector(".time.active")?.dataset.slotId;
        if (!slotId) return;

        button.classList.add("unactive-button");
        button.innerText = "Бронювання..."

        const bookingData = {comment: input.value};

        const success = await bookSlotApi(button, bookingData, slotId);
        if (success) {
            resetForm();
        }
    });
}

async function bookSlotApi(button, data, slotId) {
    try {
        const initData = tg.initData;
        const response = await fetch(`/api/slots/${slotId}/booking`, {
            method: "POST",
            headers: {
                "Content-Type": "application/json",
                "X-Telegram-Init-Data": initData,
                "ngrok-skip-browser-warning": true
            },
            body: JSON.stringify(data)
        });

        if (response.ok) {
            tg.close();
            return true;
        } else {
            console.error("Помилка на сервері: ", response.status);
            button.classList.remove("unactive-button");
            button.innerText = "Підтвердити бронювання";
            return false;
        }
    }
    catch (error) {
        console.error("Помилка мережі:", error);
        button.classList.remove("unactive-button");
        button.innerText = "Підтвердити бронювання";
        return false;
    }
}

function resetForm() {
    date = "";
    time = "";
    comment = "";

    const input = document.querySelector(".comment").value = "";
    calendar.clear();

    document.querySelectorAll(".time").forEach(btn => {
        btn.classList.remove("active")
    });

    buttonVisibility();
    checkButtonActivity();
}