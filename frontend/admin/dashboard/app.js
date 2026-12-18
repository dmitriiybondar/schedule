"use strict";

let selectedDate = null;

initCalendar();
checkButtonActivity();
document.querySelector(".submit").addEventListener("click", redirect);

function initCalendar() {
    flatpickr(".calendar", {
        inline: true,
        locale: "uk",
        minDate: "today",
        maxDate: new Date().fp_incr(14),
        firstDayOfWeek: 1,
        disableMobile: true,
        monthSelectorType: "static", 
        yearSelectorType: "static",
        dateFormat: "Y-m-d",

        onChange: function(selectedDates, dateStr) {
            selectedDate = selectedDates.length ? { iso: dateStr, label: formatLabel(selectedDates[0]) } : null;
            checkButtonActivity();
        }
    });
}

function formatLabel(date) {
    const weekday = date.toLocaleDateString("uk-UA", { weekday: "long" });
    const dayMonth = date.toLocaleDateString("uk-UA", { day: "numeric", month: "long" });
    return `${weekday.charAt(0).toUpperCase()}${weekday.slice(1)}, ${dayMonth} ${date.getFullYear()}`;
}

function checkButtonActivity() {
    const button = document.querySelector(".submit");
    button.classList.toggle("unactive-button", !selectedDate);
}

function redirect() {
    if (!selectedDate) {
            return;
    }

    sessionStorage.setItem("selectedDate", JSON.stringify(selectedDate));
    window.location.href = "/admin/timescale/index.html?v=10";
}