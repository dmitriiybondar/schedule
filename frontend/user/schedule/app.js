"use strict";

let pastLoaded = false;

document.addEventListener("DOMContentLoaded", () => {
    initTabs();
});

function initTabs() {
    const tabs = document.querySelectorAll(".tab");
    const tabContent = document.querySelectorAll(".tab-content");

    tabs.forEach(tab => {
        tab.addEventListener("click", () => {
            tabs.forEach(t => t.classList.remove("active"));
            tab.classList.add("active");

            tabContent.forEach(content => content.classList.add("hidden"));
            document.getElementById(tab.dataset.tab).classList.remove("hidden");

            if (tab.dataset.tab === "past" && !pastLoaded) {
                pastLoaded = true;
                loadPastBookings();
            }
        });
    });
}

function loadPastBookings() {
    
}