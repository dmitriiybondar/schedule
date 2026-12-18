"use strict";

const slotStates = Object.freeze({
    ACTIVE: "active",
    BOOKED: "booked",
    DISABLED: "disabled"
});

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

function returnButtonHtml(startTime, endTime, slotId, state) {
    const controls = state === slotStates.BOOKED 
        ? `
            <div class="booked-lock" title="Заброньовано">
                    <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
                        <rect x="3" y="11" width="18" height="11" rx="2" ry="2"></rect>
                        <path d="M7 11V7a5 5 0 0 1 10 0v4"></path>
                    </svg>
                </div>
        ` : `
                <label class="switch">
                    <input type="checkbox" ${state === slotStates.ACTIVE ? "checked" : ""}>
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
            `;

    const slot = `
            <div class="slot slot-${state}" data-slot-id="${slotId}">
                <p>${startTime}-${endTime}</p>
                ${controls}
            </div>
        `

    return slot
}

function backButton() {
    const button = document.querySelector(".back");

    button.addEventListener("click", () => {
        window.location.href = "/admin/dashboard/index.html?v=4"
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
        await api(`/host/slots/${slot_id}`, { method: "DELETE" });
        slot.remove();
    }
    catch (error) {
        showError(error);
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

function addSlot(startTime, endTime, slotId, state) {
    const slotCanvas = document.querySelector(".slot-canvas");
    const newSlot = returnButtonHtml(startTime, endTime, slotId, state);
    
    slotCanvas.insertAdjacentHTML("beforeend", newSlot);
}

function closeTimeWindow() {
    document.querySelector(".overlay").classList.remove("active");
    document.querySelector(".time-window").classList.remove("active");
}

async function sendDataAddSlot(data) {
    try {
        await api("/host/slots", { method: "POST", body: data });
        await loadSlots();
        closeTimeWindow();
    }
    catch (error) {
        showError(error);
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
                state: state
            };

            sendDataChangeState(Number(slotId), data, checkbox);
        }
    });
}

async function sendDataChangeState(slotId, data, checkbox) {
    try {    
        await api(`/host/slots/${slotId}`, { method: "PATCH", body: data });
    }
    catch (error) {
        checkbox.checked = !checkbox.checked;
        showError(error);
    }
}

async function loadSlotsAPI() {
    const savedDate = sessionStorage.getItem("dateInfo");
    const dateInfo = JSON.parse(savedDate);
    const date = String(dateInfo.date).padStart(2, '0');
    const month = String(dateInfo.month).padStart(2, '0');
    const finalDate = `${dateInfo.year}-${month}-${date}`;

    return api(`/host/slots?date=${finalDate}`);    
}

async function loadSlots() {
    let slots;
    try {
        slots = await loadSlotsAPI();
    }
    catch (error) {
        showError(error);
        return
    }
    
    document.querySelector(".slot-canvas").innerHTML = "";
    slots.forEach(slot => {
        addSlot(slot.start_time, slot.end_time, slot.id, slot.state);
    });
}