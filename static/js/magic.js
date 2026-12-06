"use strict";

const body = document.body;
const GRID_SIZE = Number(body.dataset.gridSize);
const MAX_CHARGES = Number(body.dataset.maxCharges);
const RECHARGE_SEC = Number(body.dataset.rechargeSec);
const BOARD_URL = body.dataset.boardUrl;
const PAINT_URL = body.dataset.paintUrl;
const LOGIN_URL = body.dataset.loginUrl;
const CSRF_TOKEN = document.querySelector('meta[name="csrf-token"]').content;

const COLORS = [
    "#ffffff", "#d4d7d9", "#898d90", "#000000",
    "#ff4500", "#ffa800", "#ffd635", "#00a368",
    "#7eed56", "#2450a4", "#3690ea", "#51e9f4",
    "#811e9f", "#b44ac0", "#ff99aa", "#9c6926"
];

const paletteEl = document.getElementById("palette");
const customPicker = document.getElementById("custom-color");
const hexInput = document.getElementById("hex-input");
const hexBox = document.querySelector(".hex-box");
const gridEl = document.getElementById("grid");
const statusEl = document.getElementById("status");
const chargeTextEl = document.getElementById("charge-text");
const cooldownBar = document.getElementById("cooldown-bar");
const onlineCountEl = document.getElementById("online-count");
const leadersEl = document.getElementById("leaders");
const eventsEl = document.getElementById("events");
const themeBtn = document.getElementById("theme-btn");
const downloadBtn = document.getElementById("download-btn");

let selectedColor = "#ff4500";
let boardData = {};
let isPointerDown = false;
let currentCharges = MAX_CHARGES;
let activeRequests = 0;
let boardFetching = false;
let audioContext = null;

function setStatus(message) {
    statusEl.textContent = message;
}

function updateChargeUI(charges) {
    currentCharges = Math.min(MAX_CHARGES, Math.max(0, Number(charges)));
    chargeTextEl.textContent = Math.floor(currentCharges) + " / " + MAX_CHARGES;
    cooldownBar.style.width = (currentCharges / MAX_CHARGES) * 100 + "%";
}

function applyTheme(isLight) {
    body.classList.toggle("light", isLight);
    themeBtn.textContent = isLight ? "🌙" : "☀️";
    themeBtn.setAttribute("aria-pressed", String(isLight));
}

function readSavedTheme() {
    try {
        return localStorage.getItem("pixel_theme");
    } catch (error) {
        return null;
    }
}

function saveTheme(isLight) {
    try {
        localStorage.setItem("pixel_theme", isLight ? "light" : "dark");
    } catch (error) {
        // Storage can be unavailable in private browsing mode.
    }
}

function playPopSound() {
    try {
        const AudioCtor = window.AudioContext || window.webkitAudioContext;
        if (!AudioCtor) return;
        audioContext = audioContext || new AudioCtor();
        if (audioContext.state === "suspended") audioContext.resume();

        const osc = audioContext.createOscillator();
        const gain = audioContext.createGain();
        osc.type = "sine";
        osc.frequency.setValueAtTime(520, audioContext.currentTime);
        osc.frequency.exponentialRampToValueAtTime(880, audioContext.currentTime + 0.06);
        gain.gain.setValueAtTime(0.06, audioContext.currentTime);
        gain.gain.exponentialRampToValueAtTime(0.001, audioContext.currentTime + 0.06);
        osc.connect(gain);
        gain.connect(audioContext.destination);
        osc.start();
        osc.stop(audioContext.currentTime + 0.06);
    } catch (error) {
        // Audio is a progressive enhancement.
    }
}

function selectColor(hex, button = null) {
    selectedColor = hex.toLowerCase();
    customPicker.value = selectedColor;
    hexInput.value = selectedColor;
    document.querySelectorAll(".color-btn").forEach((item) => {
        item.classList.toggle("active", item === button);
    });
}

function buildPalette() {
    COLORS.forEach((color) => {
        const button = document.createElement("button");
        button.type = "button";
        button.className = "color-btn" + (color === selectedColor ? " active" : "");
        button.style.background = color;
        button.setAttribute("aria-label", "Цвет " + color);
        button.addEventListener("click", () => selectColor(color, button));
        paletteEl.insertBefore(button, hexBox);
    });
}

function buildGrid() {
    gridEl.style.setProperty("--grid-size", GRID_SIZE);
    const fragment = document.createDocumentFragment();

    for (let y = 0; y < GRID_SIZE; y++) {
        for (let x = 0; x < GRID_SIZE; x++) {
            const cell = document.createElement("div");
            cell.className = "cell";
            cell.dataset.x = String(x);
            cell.dataset.y = String(y);
            cell.setAttribute("role", "gridcell");

            cell.addEventListener("mouseenter", () => {
                const info = boardData[x + "_" + y];
                setStatus(
                    "Клетка [" + x + ", " + y + "] • " +
                    (info ? "Владелец: " + info.author : "Свободно")
                );
                if (isPointerDown) paintCell(cell, x, y);
            });

            cell.addEventListener("mousedown", (event) => {
                if (event.button === 0) paintCell(cell, x, y);
            });

            cell.addEventListener("contextmenu", (event) => {
                event.preventDefault();
                const info = boardData[x + "_" + y];
                const picked = info ? info.color : "#ffffff";
                selectColor(picked);
                setStatus("💧 Скопирован цвет " + picked);
            });

            fragment.appendChild(cell);
        }
    }

    gridEl.appendChild(fragment);
}

async function readJson(response) {
    try {
        return await response.json();
    } catch (error) {
        return {};
    }
}

async function paintCell(cell, x, y) {
    if (currentCharges < 1) {
        setStatus("⏳ Обойма пуста! Копим заряд...");
        return;
    }

    const key = x + "_" + y;
    const currentInfo = boardData[key];
    if (currentInfo && currentInfo.color === selectedColor) return;

    const previousInfo = currentInfo ? { ...currentInfo } : null;
    cell.style.background = selectedColor;
    boardData[key] = { color: selectedColor, author: "Вы" };
    updateChargeUI(currentCharges - 1);
    playPopSound();

    activeRequests++;
    try {
        const response = await fetch(PAINT_URL, {
            method: "POST",
            headers: {
                "Content-Type": "application/json",
                "X-CSRF-Token": CSRF_TOKEN
            },
            body: JSON.stringify({ x: x, y: y, color: selectedColor })
        });
        const data = await readJson(response);

        if (response.status === 401) {
            window.location.assign(LOGIN_URL);
            return;
        }

        if (response.ok) {
            boardData[key] = { color: selectedColor, author: data.author };
            setStatus("✅ [" + x + ", " + y + "] закрашено");
        } else {
            if (previousInfo) {
                boardData[key] = previousInfo;
                cell.style.background = previousInfo.color;
            } else {
                delete boardData[key];
                cell.style.background = "#ffffff";
            }
            updateChargeUI(currentCharges + 1);
            setStatus("⏳ " + (data.error || "Не удалось закрасить клетку"));
        }
    } catch (error) {
        if (previousInfo) {
            boardData[key] = previousInfo;
            cell.style.background = previousInfo.color;
        } else {
            delete boardData[key];
            cell.style.background = "#ffffff";
        }
        updateChargeUI(currentCharges + 1);
        setStatus("⚠️ Нет связи с сервером. Попробуйте ещё раз.");
    } finally {
        activeRequests--;
        if (activeRequests === 0) fetchBoard();
    }
}

function renderBoard() {
    document.querySelectorAll(".cell").forEach((cell) => {
        const key = cell.dataset.x + "_" + cell.dataset.y;
        cell.style.background = boardData[key] ? boardData[key].color : "#ffffff";
    });
}

function renderLeaders(leaders) {
    leadersEl.textContent = "";
    if (!leaders.length) {
        leadersEl.textContent = "Пока пусто — захвати первый пиксель!";
        return;
    }

    const medals = ["👑", "🥈", "🥉", "4.", "5."];
    leaders.forEach((leader, index) => {
        const item = document.createElement("div");
        item.className = "leader-item";

        const left = document.createElement("div");
        left.className = "leader-left";

        const rank = document.createElement("span");
        rank.textContent = medals[index] || index + 1 + ".";
        left.appendChild(rank);

        if (leader.avatar) {
            const avatar = document.createElement("img");
            avatar.src = leader.avatar;
            avatar.alt = "";
            avatar.loading = "lazy";
            left.appendChild(avatar);
        }

        const name = document.createElement("span");
        name.className = "leader-name";
        name.textContent = leader.name;
        left.appendChild(name);

        if (leader.fav_color) {
            const favorite = document.createElement("span");
            favorite.className = "dot";
            favorite.style.background = leader.fav_color;
            favorite.title = "Любимый цвет: " + leader.fav_color;
            left.appendChild(favorite);
        }

        const badge = document.createElement("span");
        badge.className = "badge";
        badge.textContent = leader.pixels_count + " px";

        item.appendChild(left);
        item.appendChild(badge);
        leadersEl.appendChild(item);
    });
}

function renderEvents(events) {
    eventsEl.textContent = "";
    if (!events.length) {
        eventsEl.textContent = "Ожидаем первых ходов...";
        return;
    }

    events.forEach((event) => {
        const item = document.createElement("div");
        item.className = "event-item";

        const left = document.createElement("div");
        left.className = "event-left";

        const dot = document.createElement("div");
        dot.className = "dot";
        dot.style.background = event.color;

        const text = document.createElement("div");
        text.className = "event-text";
        text.textContent = event.text;

        left.appendChild(dot);
        left.appendChild(text);

        const time = document.createElement("div");
        time.className = "event-time";
        time.textContent = event.time_str || "";

        item.appendChild(left);
        item.appendChild(time);
        eventsEl.appendChild(item);
    });
}

async function fetchBoard() {
    if (activeRequests > 0 || boardFetching) return;
    boardFetching = true;

    try {
        const response = await fetch(BOARD_URL, {
            headers: { Accept: "application/json" }
        });

        if (response.status === 401) {
            window.location.assign(LOGIN_URL);
            return;
        }
        if (!response.ok) throw new Error("Board request failed");

        const data = await response.json();
        boardData = data.pixels || {};

        if (typeof data.charges === "number") updateChargeUI(data.charges);
        if (typeof data.online === "number") {
            onlineCountEl.textContent = "В сети: " + data.online;
        }

        renderBoard();
        renderLeaders(data.leaders || []);
        renderEvents(data.events || []);
    } catch (error) {
        setStatus("⚠️ Не удалось обновить холст. Повторяем...");
    } finally {
        boardFetching = false;
    }
}

function dataUrlToBlob(dataUrl) {
    const [meta, base64] = dataUrl.split(",");
    const mime = (meta.match(/:(.*?);/) || [])[1] || "image/png";
    const binary = atob(base64);
    const bytes = new Uint8Array(binary.length);
    for (let i = 0; i < binary.length; i++) {
        bytes[i] = binary.charCodeAt(i);
    }
    return new Blob([bytes], { type: mime });
}

function isIOSDevice() {
    return /iPad|iPhone|iPod/.test(navigator.userAgent)
        || (navigator.platform === "MacIntel" && navigator.maxTouchPoints > 1);
}

function showImagePreview(dataUrl) {
    const previous = document.querySelector(".image-modal");
    if (previous) previous.remove();

    const modal = document.createElement("div");
    modal.className = "image-modal";
    modal.setAttribute("role", "dialog");
    modal.setAttribute("aria-modal", "true");
    modal.setAttribute("aria-label", "Сохранение PNG");

    const card = document.createElement("div");
    card.className = "image-modal-card";

    const title = document.createElement("h3");
    title.textContent = "PNG готов";

    const image = document.createElement("img");
    image.src = dataUrl;
    image.alt = "Арт с холста «Пиксель-баттл ПИ»";

    const hint = document.createElement("p");
    hint.className = "image-modal-hint";
    hint.textContent = "Нажми и удерживай картинку, затем выбери «Сохранить в Фото».";

    const closeButton = document.createElement("button");
    closeButton.type = "button";
    closeButton.className = "btn image-modal-close";
    closeButton.textContent = "Закрыть";

    const closeModal = () => {
        modal.remove();
        document.removeEventListener("keydown", onKeydown);
    };
    const onKeydown = (event) => {
        if (event.key === "Escape") closeModal();
    };

    closeButton.addEventListener("click", closeModal);
    modal.addEventListener("click", (event) => {
        if (event.target === modal) closeModal();
    });
    document.addEventListener("keydown", onKeydown);

    card.append(title, image, hint, closeButton);
    modal.appendChild(card);
    document.body.appendChild(modal);
    closeButton.focus();
}

async function downloadArt() {
    const scale = 20;
    const canvas = document.createElement("canvas");
    canvas.width = GRID_SIZE * scale;
    canvas.height = GRID_SIZE * scale;
    const context = canvas.getContext("2d");

    for (let y = 0; y < GRID_SIZE; y++) {
        for (let x = 0; x < GRID_SIZE; x++) {
            const info = boardData[x + "_" + y];
            context.fillStyle = info ? info.color : "#ffffff";
            context.fillRect(x * scale, y * scale, scale, scale);
        }
    }

    const dataUrl = canvas.toDataURL("image/png");
    const blob = dataUrlToBlob(dataUrl);
    const fileName = "group-pixel-art.png";

    if (isIOSDevice()) {
        let file = null;
        try {
            file = new File([blob], fileName, { type: "image/png" });
        } catch (error) {
            file = null;
        }

        let canShareFile = false;
        try {
            canShareFile = Boolean(
                file
                && navigator.share
                && navigator.canShare
                && navigator.canShare({ files: [file] })
            );
        } catch (error) {
            canShareFile = false;
        }

        if (canShareFile) {
            try {
                await navigator.share({
                    files: [file],
                    title: "Пиксель-баттл ПИ — PNG",
                });
                setStatus("✅ Сохрани PNG из меню «Поделиться»");
                return;
            } catch (error) {
                if (error && error.name === "AbortError") {
                    setStatus("Сохранение отменено");
                    return;
                }
            }
        }

        showImagePreview(dataUrl);
        setStatus("✅ Удерживай картинку, чтобы сохранить");
        return;
    }

    const url = URL.createObjectURL(blob);
    const link = document.createElement("a");
    link.href = url;
    link.download = fileName;
    link.rel = "noopener";
    link.style.display = "none";
    document.body.appendChild(link);
    link.click();
    link.remove();
    window.setTimeout(() => URL.revokeObjectURL(url), 10000);
    setStatus("✅ PNG сохраняется...");
}

themeBtn.addEventListener("click", () => {
    const isLight = !body.classList.contains("light");
    applyTheme(isLight);
    saveTheme(isLight);
});

downloadBtn.addEventListener("click", () => {
    downloadArt().catch(() => {
        setStatus("⚠️ Не удалось сохранить PNG");
    });
});

customPicker.addEventListener("input", (event) => selectColor(event.target.value));

hexInput.addEventListener("input", (event) => {
    let value = event.target.value.trim();
    if (!value.startsWith("#")) value = "#" + value;
    if (/^#[0-9A-Fa-f]{6}$/.test(value)) selectColor(value);
});

document.addEventListener("mousedown", () => {
    isPointerDown = true;
});

document.addEventListener("mouseup", () => {
    isPointerDown = false;
});

window.addEventListener("blur", () => {
    isPointerDown = false;
});

setInterval(() => {
    if (currentCharges < MAX_CHARGES) {
        updateChargeUI(currentCharges + 0.1 / RECHARGE_SEC);
    }
}, 100);

buildPalette();
buildGrid();
applyTheme(readSavedTheme() === "light");
fetchBoard();
setInterval(fetchBoard, 1500);
