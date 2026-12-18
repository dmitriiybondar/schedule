document.addEventListener("DOMContentLoaded", () =>{
    getUsers();
    redirect();
});

function createHostCard(host) {
    const item = document.createElement("li");
    item.className = "host-item";
    item.dataset.hostId = host.telegram_id

    const avatarBox = document.createElement("div");
    avatarBox.className = "host-avatar";

    if (host.avatar) {
        const img = document.createElement("img");
        img.src = host.avatar;
        img.alt = "Host Photo";
        avatarBox.append(img);
    } else {
        const placeholder = document.createElement("div");
        placeholder.className = "avatar-placeholder";
        placeholder.textContent = host.full_name.charAt(0).toUpperCase();
        avatarBox.append(placeholder);
    }

    const info = document.createElement("div");
    info.className = "host-info";

    const name = document.createElement("span");
    name.className = "host-name";
    name.textContent = host.full_name;

    const username = document.createElement("span");
    username.className = "host-username";
    username.textContent = host.username ? `@${host.username}` : "";

    info.append(name, username);

    const arrow = document.createElement("div");
    arrow.className = "host-arrow";
    arrow.textContent = "›";

    item.append(avatarBox, info, arrow);
    return item;
}

async function getUsers() {
    try {
        const hosts = await api("/hosts");
        drawUsers(hosts);
    }
    catch (error) {
        console.error("Помилка завантаження хостів:", error);
    }
}

function drawUsers(hosts) {
    const hostListContainer = document.querySelector(".host-list");
    hostListContainer.replaceChildren(...hosts.map(createHostCard));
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