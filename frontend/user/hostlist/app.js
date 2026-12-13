const tg = window.Telegram.WebApp;

document.addEventListener("DOMContentLoaded", () =>{
    getUsers();
    redirect();
});

function userAvatarCard(img, fullname, username, hostId) {
    const userButton = `
        <li class="host-item" data-host-id=${hostId}>
            <div class="host-avatar">
                <img src="${img}" alt="Host Photo">
            </div>
            <div class="host-info">
                <span class="host-name">${fullname}</span>
                <span class="host-username">${username}</span>
            </div>
            <div class="host-arrow">›</div>
        </li>
    `

    return userButton
}

function userCard(firstLetter, fullname, username, hostId) {
    const userButton = `
        <li class="host-item" data-host-id=${hostId}>
            <div class="host-avatar">
                <div class="avatar-placeholder">${firstLetter}</div>
            </div>
            <div class="host-info">
                <span class="host-name">${fullname}</span>
                <span class="host-username">${username}</span>
            </div>
            <div class="host-arrow">›</div>
        </li>
    `

    return userButton
}

async function getUsers() {
    try {
        const initData = tg.initData;
        const response = await fetch(`/api/hosts`, {
            method: "GET",
            headers: {
                "Content-Type": "application/json",
                "X-Telegram-Init-Data": initData,
                "ngrok-skip-browser-warning": true
            }
        });

        if (response.ok) {
            const hosts = await response.json(); 
            drawUsers(hosts);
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

function drawUsers(hosts) {
    const hostListContainer = document.querySelector(".host-list");
    hostListContainer.innerHTML = "";

    hosts.forEach(host => {
        const hostId = host.telegram_id;
        const fullname = host.full_name;
        const firstLetter = fullname.charAt(0).toUpperCase();
        const username = host.username ? `@${host.username}` : "";
        const avatar = host.avatar;

        const card = avatar ? userAvatarCard(avatar, fullname, username, hostId) : userCard(firstLetter, fullname, username, hostId)
        hostListContainer.insertAdjacentHTML("beforeend", card);
    });
}

function redirect() {
    const canvas = document.querySelector(".host-list");

    canvas.addEventListener("click", (event) => {
        const host = event.target.closest(".host-item");

        if (!host) {
            return;
        }

        const hostId = host.dataset.hostId;

        sessionStorage.setItem("hostId", hostId);
        window.location.href = "/user/bookmenu/index.html";
    })
}