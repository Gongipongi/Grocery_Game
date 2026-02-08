import streamlit as st

# --------------------------------------------------
# STREAMLIT SETUP
# --------------------------------------------------
st.set_page_config(page_title="Catch the Groceries", layout="wide")
st.markdown(
    "<style>#MainMenu,footer,header{visibility:hidden;}</style>",
    unsafe_allow_html=True
)

GAME_WIDTH = 800
GAME_HEIGHT = 600

# --------------------------------------------------
# HTML + JAVASCRIPT GAME
# --------------------------------------------------
html = f"""
<!DOCTYPE html>
<html>
<head>
<style>
body {{
    margin: 0;
    background: #0f0b1d;
}}

.game {{
    width: {GAME_WIDTH}px;
    height: {GAME_HEIGHT}px;
    margin: auto;
    background: linear-gradient(#7c3aed, #a78bfa);
    border-radius: 24px;
    position: relative;
    overflow: hidden;
    box-shadow: 0 30px 80px rgba(0,0,0,0.6);
}}

.cart {{
    position: absolute;
    bottom: 15px;
    width: 120px;
    font-size: 80px;
    text-align: center;
    user-select: none;
}}

.item {{
    position: absolute;
    font-size: 45px;
    user-select: none;
}}

.score {{
    position: absolute;
    top: 20px;
    right: 25px;
    font-size: 42px;
    color: white;
    font-weight: bold;
    z-index: 20;
}}

.controls {{
    position: absolute;
    top: 50%;
    left: 50%;
    transform: translate(-50%, -50%);
    z-index: 30;
    background: rgba(0,0,0,0.5);
    padding: 20px 30px;
    border-radius: 20px;
    display: flex;
    gap: 15px;
}}

.controls.playing {{
    top: 15px;
    left: 15px;
    transform: none;
    padding: 12px;
    border-radius: 14px;
}}

.controls button {{
    font-size: 20px;
    padding: 12px 24px;
    border-radius: 12px;
    border: none;
    cursor: pointer;
    color: white;
    background: linear-gradient(135deg, #22c55e, #16a34a);
    box-shadow: 0 6px 16px rgba(0,0,0,0.4);
    transition: transform 0.1s;
}}

.controls button:hover {{
    transform: scale(1.05);
}}

.controls button.pause {{
    background: linear-gradient(135deg, #f59e0b, #d97706);
}}

.controls button.replay {{
    background: linear-gradient(135deg, #ef4444, #dc2626);
}}
</style>
</head>

<body tabindex="0">
<div class="game" id="game">

    <!-- CONTROLS -->
    <div class="controls">
        <button id="playPauseBtn">▶ Play</button>
        <button id="replayBtn" class="replay" style="display:none;">🔄 Replay</button>
    </div>

    <div class="score" id="score">0</div>
    <div class="cart" id="cart">🛒</div>
</div>

<script>
document.body.focus();

/* ---------------- CONSTANTS ---------------- */
const GAME_WIDTH = {GAME_WIDTH};
const GAME_HEIGHT = {GAME_HEIGHT};
const CART_WIDTH = 120;
const FALL_SPEED = 3.5;
const SPAWN_INTERVAL = 1200;
const MAX_ITEMS = 3;

/* ---------------- GAME STATE ---------------- */
let gameRunning = false;

/* ---------------- STATE ---------------- */
let cartX = GAME_WIDTH / 2 - CART_WIDTH / 2;
let velocity = 0;
let score = 0;
let lastSpawn = 0;
let items = [];

const itemsList = ["🍌", "🥛", "🍎", "🍇"];

/* ---------------- ELEMENTS ---------------- */
const game = document.getElementById("game");
const cart = document.getElementById("cart");
const scoreBox = document.getElementById("score");
const playPauseBtn = document.getElementById("playPauseBtn");
const replayBtn = document.getElementById("replayBtn");
const controlsDiv = document.querySelector(".controls");

/* ---------------- INPUT ---------------- */
let left = false;
let right = false;

document.addEventListener("keydown", e => {{
    if (e.key === "ArrowLeft") left = true;
    if (e.key === "ArrowRight") right = true;
}});

document.addEventListener("keyup", e => {{
    if (e.key === "ArrowLeft") left = false;
    if (e.key === "ArrowRight") right = false;
}});

/* ---------------- MOUSE CONTROL ---------------- */
game.addEventListener("mousemove", e => {{
    if (gameRunning) {{
        const rect = game.getBoundingClientRect();
        const mouseX = e.clientX - rect.left;
        cartX = mouseX - CART_WIDTH / 2;
        cartX = Math.max(0, Math.min(GAME_WIDTH - CART_WIDTH, cartX));
        cart.style.left = cartX + "px";
    }}
}});

/* ---------------- BUTTON LOGIC ---------------- */
playPauseBtn.onclick = () => {{
    if (!gameRunning) {{
        // Starting game for first time
        controlsDiv.classList.add("playing");
    }}
    
    gameRunning = !gameRunning;
    playPauseBtn.textContent = gameRunning ? "⏸ Pause" : "▶ Play";
    playPauseBtn.className = gameRunning ? "pause" : "";
    replayBtn.style.display = gameRunning ? "none" : "inline-block";
}};

replayBtn.onclick = () => {{
    resetGame();
    gameRunning = true;
    playPauseBtn.textContent = "⏸ Pause";
    playPauseBtn.className = "pause";
    replayBtn.style.display = "none";
    controlsDiv.classList.add("playing");
}};

/* ---------------- GAME FUNCTIONS ---------------- */
function resetGame() {{
    items.forEach(i => i.el.remove());
    items = [];
    score = 0;
    scoreBox.textContent = score;
    cartX = GAME_WIDTH / 2 - CART_WIDTH / 2;
    velocity = 0;
    lastSpawn = 0;
}}

function spawnItem() {{
    // Only spawn if we have less than MAX_ITEMS
    if (items.length >= MAX_ITEMS) return;
    
    const el = document.createElement("div");
    el.className = "item";
    el.textContent = itemsList[Math.floor(Math.random() * itemsList.length)];

    const x = Math.random() * (GAME_WIDTH - 50);
    const y = -50;

    el.style.left = x + "px";
    el.style.top = y + "px";

    game.appendChild(el);
    items.push({{ el, x, y }});
}}

function updateCart() {{
    if (left) velocity -= 1.8;
    if (right) velocity += 1.8;

    velocity = Math.max(-12, Math.min(12, velocity));
    cartX += velocity;
    velocity *= 0.85;

    cartX = Math.max(0, Math.min(GAME_WIDTH - CART_WIDTH, cartX));
    cart.style.left = cartX + "px";
}}

function updateItems() {{
    const remaining = [];

    items.forEach(item => {{
        item.y += FALL_SPEED;
        item.el.style.top = item.y + "px";

        const cartCenter = cartX + CART_WIDTH / 2;
        const itemCenter = item.x + 25;

        const caught =
            item.y > GAME_HEIGHT - 140 &&
            item.y < GAME_HEIGHT - 90 &&
            Math.abs(cartCenter - itemCenter) < 70;

        if (caught) {{
            score++;
            scoreBox.textContent = score;
            item.el.remove();
        }}
        else if (item.y > GAME_HEIGHT) {{
            score--;
            scoreBox.textContent = score;
            item.el.remove();
        }}
        else {{
            remaining.push(item);
        }}
    }});

    items = remaining;
}}

function gameLoop(timestamp) {{
    if (gameRunning) {{
        updateCart();
        updateItems();

        // Only spawn if we have less than MAX_ITEMS and enough time has passed
        if (items.length < MAX_ITEMS && timestamp - lastSpawn > SPAWN_INTERVAL) {{
            spawnItem();
            lastSpawn = timestamp;
        }}
    }}

    requestAnimationFrame(gameLoop);
}}

requestAnimationFrame(gameLoop);
</script>
</body>
</html>
"""

st.components.v1.html(html, height=650, scrolling=False)
