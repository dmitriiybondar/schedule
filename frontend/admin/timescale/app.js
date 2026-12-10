const slotStates = Object.freeze({
    ACTIVE: "active",
    BOOKED: "booked",
    DISABLED: "disabled"
});

const tg = window.Telegram.WebApp;

backButton();
addButton();
deleteSlot();
checkButtonActivity();
inputDataChange();
addSlotButton();
changeState();

document.addEventListener("DOMContentLoaded", () => {
    printDate();
    loadSlots();
});

function returnButtonHtml(startTime, endTime, slotId) {
    const newSlot = `
        <div class="slot" data-slot-id=${slotId}>
            <p>${startTime}-${endTime}</p>

            <label class="switch">
                <input type="checkbox" checked>
                <span class="slider"></span>
            </label>

            <button class="delete-button">
                <svg viewBox="0 0 24 24" fill="none" stroke="white" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
                    <polyline points="3 6 5 6 21 6"></polyline>
                    <path d="M19 6v14a2 2 0 0 1-2 2H7a2 2 0 0 1-2-2V6m3 0V4a2 2 0 0 1 2-2h4a2 2 0 0 1 2 2v2"></path>
                    <line x1="10" y1="11" x2="10" y2="17"></line>
                    <line x1="14" y1="11" x2="14" y2="17"></line>
                </svg>
            </button>
        </div>
    `;

    return newSlot
}

function backButton() {
    const button = document.querySelector(".back");

    button.addEventListener("click", () => {
        window.location.href = "/admin/dashboard/index.html"
    });
}

function addButton() {
    const button = document.querySelector(".add-slot-button");
    const overlay = document.querySelector(".overlay");
    const timeWindow = document.querySelector(".time-window");

    button.addEventListener("click", () => {
        overlay.classList.add("active");
        timeWindow.classList.add("active");
    });

    overlay.addEventListener("click", () => {
        overlay.classList.remove("active");
        timeWindow.classList.remove("active");
    });
}

function printDate() {
    const savedInfo = sessionStorage.getItem("dateInfo");
    let text = document.querySelector(".date");

    if (savedInfo) {
        const dateInfo = JSON.parse(savedInfo);

        let year = dateInfo.year;
        let dateMonth = dateInfo.dateMonth;
        let weekday = dateInfo.weekday;

        text.textContent = `${weekday}, ${dateMonth} ${year}`;
    }
}

function deleteSlot() {
    const slotCanvas = document.querySelector(".slot-canvas");

    slotCanvas.addEventListener("click", (event) => {
        const deleteButton = event.target.closest(".delete-button");


        if (deleteButton) {
            const parentSlot = deleteButton.closest(".slot");
            const slotId = parentSlot.dataset.slotId;
            const slot_id = Number(slotId)
            
            sendDataDeleteSlot(slot_id, parentSlot);
        }
    });
}

async function sendDataDeleteSlot(slot_id, slot) {
    try {
        initData = tg.initData;

        const response = await fetch(`/api/delete/${slot_id}`, {
            method: "DELETE",
            headers: {
                "Content-Type": "application/json",
                "X-Telegram-Init-Data": initData,
                "ngrok-skip-browser-warning": "true"
            },
        });

        if (response.ok) {
            if (slot) {
                slot.remove();
                console.log("Слот успішно видалино");
            }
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

function checkButtonActivity() {
    const button = document.querySelector(".save-time");
    const startTime = document.querySelector(".start-time").value;
    const endTime = document.querySelector(".end-time").value;

    if (startTime && endTime) {
        button.classList.remove("unactive-button");
    } else {
        button.classList.add("unactive-button");
    }
}

function inputDataChange() {
    const startTime = document.querySelector(".start-time");
    const endTime = document.querySelector(".end-time");

    startTime.addEventListener("input", checkButtonActivity);
    endTime.addEventListener("input", checkButtonActivity);
}

function addSlotButton() {
    const button = document.querySelector(".save-time");

    const savedDate = sessionStorage.getItem("dateInfo");
    const dateInfo = JSON.parse(savedDate);

    button.addEventListener("click", () => {
        const date = String(dateInfo.date).padStart(2, '0');
        const month = String(dateInfo.month).padStart(2, '0');
        const finalDate = `${dateInfo.year}-${month}-${date}`;

        const startTime = document.querySelector(".start-time").value;
        const endTime = document.querySelector(".end-time").value;
        
        const data = {
            date: finalDate,
            start_time: startTime,
            end_time: endTime
        }

        sendDataAddSlot(data);
    });
}

function addSlot(startTime, endTime, slotId) {
    const slotCanvas = document.querySelector(".slot-canvas");
    const overlay = document.querySelector(".overlay");
    const timeWindow = document.querySelector(".time-window");
    
    if (startTime && endTime) {
        newSlot = returnButtonHtml(startTime, endTime, slotId);
        
        slotCanvas.insertAdjacentHTML("beforeend", newSlot);
        overlay.classList.remove("active");
        timeWindow.classList.remove("active");
    }
}

async function sendDataAddSlot(data) {
    try {
        const initData = tg.initData;
        const response = await fetch("/api/create", {
            method: "POST",
            headers: {
                "Content-Type": "application/json", 
                "X-Telegram-Init-Data": initData,
                "ngrok-skip-browser-warning": "true"
            },
            body: JSON.stringify(data)
        });

        if (response.ok) {
            const result = await response.json()
            const slotId = result.slot_id

            addSlot(data.start_time, data.end_time, slotId);
            console.log("Слот успішно додано");
        } else {
            if (response.status == 409) {
                tg.showAlert("Слот перетинається з існуючим");
            } else if (response.status == 422) {
                tg.showAlert("Перевірте правильність часу");
            }
            const errorData = await response.json();
            console.error("Статус помилки: ", response.status);
            console.error("Деталі помилки: ", errorData);
        }
    }
    catch (error) {
        console.error("Помилка мережі:", error);
    }
}

function changeState() {
    const slotCanvas = document.querySelector(".slot-canvas");

    slotCanvas.addEventListener("change", (event) => {
        const checkbox = event.target.closest('.switch input');

        if (checkbox) {
            const parentSlot = checkbox.closest(".slot");
            const slotId = parentSlot.dataset.slotId;
            const state = checkbox.checked ? slotStates.ACTIVE : slotStates.DISABLED;

            const data = {
                slot_id: Number(slotId),
                state: state
            };

            sendDataChangeState(data);
        }
    });
}

async function sendDataChangeState(data) {
    try {    
        const initData = tg.initData;
        const response = await fetch("/api/change-state", {
            method: "POST",
            headers: {
                "Content-Type": "application/json", 
                "X-Telegram-Init-Data": initData,
                "ngrok-skip-browser-warning": "true"
            },
            body: JSON.stringify(data)
        });

        if (response.ok) {
            console.log("Стан успішно змінено");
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

async function loadSlotsAPI() {
    try {
        const initData = tg.initData;

        const savedDate = sessionStorage.getItem("dateInfo");
        const dateInfo = JSON.parse(savedDate);
        const date = String(dateInfo.date).padStart(2, '0');
        const month = String(dateInfo.month).padStart(2, '0');
        const finalDate = `${dateInfo.year}-${month}-${date}`;
    
        const response = await fetch(`/api/admin-slot-list/${finalDate}`, {
            method: "GET",
            headers: {
                "Content-Type": "application/json",
                "X-Telegram-Init-Data": initData,
                "ngrok-skip-browser-warning": true
            }
        });
    
        if (response.ok) {
            const slots = await response.json();
            console.log("Слоти успішно завантажено");

            return slots;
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

async function loadSlots() {
    const slots = await loadSlotsAPI();

    slots.forEach(slot => {
        const startTime = slot.start_time;
        const endTime = slot.end_time;
        const slotId = slot.id;
        addSlot(startTime, endTime, slotId);
    });
}