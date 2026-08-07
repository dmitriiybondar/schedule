let date = "";
let time = "";
let comment = "";
let calendar;

const tg = window.Telegram.WebApp;

initCalendar();
showTimeButtons();
setupTimeButtons();
setupSubmitButton();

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

        onChange: function(selectedDates, dateStr) {
            date = dateStr;
            showTimeButtons();
            checkButtonActivity();
        }
    });
}

function showTimeButtons() {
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

function setupSubmitButton() {
    const button = document.querySelector(".submit");
    const input = document.querySelector(".comment");

    button.addEventListener("click", () => {
        if (button.classList.contains("unactive-button")) {
            return; 
        }

        button.classList.add("unactive-button");
        button.innerText = "Відправка..."

        const bookingData = {
            date: date,
            time: time,
            comment: input.value,
            initData: tg.initData
        };

        sendData(button, bookingData);
        resetForm();
    });
}

async function sendData(button, data) {
    try {
        const response = await fetch("/api/booking", {
            method: "POST",
            headers: {"Content-Type": "application/json",},
            body: JSON.stringify(data)
        });

        if (response.ok) {
            tg.close();
        } else {
            console.error("Помилка на сервері: ", response.status);
            button.classList.remove("unactive-button");
            button.innerText = "Підтвердити бронювання";
        }
    }
    catch (error) {
        console.error("Помилка мережі:", error);
        button.classList.remove("unactive-button");
        button.innerText = "Підтвердити бронювання";
    }
}

function resetForm() {
    date = "";
    time = "";
    comment = "";
    selectedPeriod = "morning";

    const input = document.querySelector(".comment").value = "";
    calendar.clear();

    document.querySelectorAll(".segment").forEach(btn => {
        btn.classList.remove("active");
    });
    document.querySelector('.segment[data-period="morning"]').classList.add("active");

    document.querySelectorAll(".time").forEach(btn => {
        btn.classList.remove("active")
    });

    showTimeButtons(selectedPeriod);
    checkButtonActivity();
}