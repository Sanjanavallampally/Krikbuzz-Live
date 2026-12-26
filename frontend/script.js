const API = "https://krikbuzz-live-api-dyhk.onrender.com";
const WS_URL = API.replace(/^http/, "ws");

const connection = document.getElementById("connection");


// ========================================
// 1. LIVE SCORE WEBSOCKET
// ========================================

const protocol = location.protocol === "https:" ? "wss:" : "ws:";

const ws = new WebSocket(
    `${WS_URL}/ws/live-score`
);

ws.onopen = () => {
    connection.textContent = "Connected";
};

ws.onmessage = (event) => {

    const data = JSON.parse(event.data);

    // India score
    document.getElementById("score").textContent =
        `${data.runs}/${data.wickets}`;

    document.getElementById("overs").textContent =
        `Overs: ${data.overs}.${data.balls}`;

    document.getElementById("run-rate").textContent =
        `Run Rate: ${data.run_rate}`;

    document.getElementById("last-ball").textContent =
        data.last_ball || "Waiting for ball...";

    document.getElementById("india-status").textContent =
        data.status || "LIVE INNINGS";

    // Australia score
    if (data.opponent) {

        document.getElementById("opponent-score").textContent =
            `${data.opponent.runs}/${data.opponent.wickets}`;

        document.getElementById("opponent-overs").textContent =
            `Overs: ${data.opponent.overs}`;

        document.getElementById("target").textContent =
            `Target: ${data.opponent.target}`;
    }

    // Batting scorecard and leaderboard
    if (Array.isArray(data.batting)) {

        displayBatting(data.batting);

        displayBatterLeaderboard(data.batting);
    }

    // Bowling scorecard and leaderboard
    if (Array.isArray(data.bowling)) {

        displayBowling(data.bowling);

        displayBowlerLeaderboard(data.bowling);
    }

    // Commentary
    displayHistory(data.history || []);
};

ws.onclose = () => {
    connection.textContent = "Disconnected";
};

ws.onerror = (error) => {
    connection.textContent = "Connection error";
    console.error("Live score WebSocket error:", error);
};


// ========================================
// 2. BATTING SCORECARD
// ========================================

function displayBatting(players) {

    const container =
        document.getElementById("batting-scorecard");

    container.innerHTML = "";

    if (!players.length) {

        container.innerHTML =
            '<tr><td colspan="6">No batting data available</td></tr>';

        return;
    }

    players.forEach(player => {

        const row = document.createElement("tr");

        const values = [
            player.name || "Unknown",
            player.runs ?? 0,
            player.balls ?? 0,
            player.fours ?? 0,
            player.sixes ?? 0,
            player.strike_rate ??
                (player.balls > 0
                    ? (player.runs * 100 / player.balls).toFixed(2)
                    : "0.00")
        ];

        values.forEach(value => {

            const cell = document.createElement("td");

            cell.textContent = value;

            row.appendChild(cell);
        });

        container.appendChild(row);
    });
}


// ========================================
// 3. BOWLING SCORECARD
// ========================================

function displayBowling(players) {

    const container =
        document.getElementById("bowling-scorecard");

    container.innerHTML = "";

    if (!players.length) {

        container.innerHTML =
            '<tr><td colspan="5">No bowling data available</td></tr>';

        return;
    }

    players.forEach(player => {

        const row = document.createElement("tr");

        const values = [
            player.name || "Unknown",
            player.overs ?? "0.0",
            player.runs ?? 0,
            player.wickets ?? 0,
            player.economy ?? "0.00"
        ];

        values.forEach(value => {

            const cell = document.createElement("td");

            cell.textContent = value;

            row.appendChild(cell);
        });

        container.appendChild(row);
    });
}


// ========================================
// 4. TOP BATTERS LEADERBOARD
// ========================================

function displayBatterLeaderboard(players) {

    const container =
        document.getElementById("batter-leaderboard");

    container.innerHTML = "";

    const medals = ["🥇", "🥈", "🥉"];

    const rankedPlayers = [...players].sort(
        (a, b) =>
            (b.runs || 0) - (a.runs || 0)
    );

    rankedPlayers.slice(0, 3).forEach((player, index) => {

        const row = document.createElement("div");

        row.className = "leader-row";

        const left = document.createElement("div");

        left.className = "leader-left";

        const rank = document.createElement("span");

        rank.className = "rank";

        rank.textContent = medals[index];

        const name = document.createElement("span");

        name.className = "leader-name";

        name.textContent = player.name || "Unknown";

        const stats = document.createElement("span");

        stats.className = "leader-points";

        stats.textContent =
            `${player.runs || 0} Runs`;

        left.append(rank, name);

        row.append(left, stats);

        container.appendChild(row);
    });

    if (!rankedPlayers.length) {

        container.textContent =
            "No batting data available.";
    }
}


// ========================================
// 5. TOP BOWLERS LEADERBOARD
// ========================================

function displayBowlerLeaderboard(players) {

    const container =
        document.getElementById("bowler-leaderboard");

    container.innerHTML = "";

    const medals = ["🥇", "🥈", "🥉"];

    const rankedPlayers = [...players].sort(
        (a, b) =>
            (b.wickets || 0) - (a.wickets || 0) ||
            Number(a.economy || 0) -
            Number(b.economy || 0)
    );

    rankedPlayers.slice(0, 3).forEach((player, index) => {

        const row = document.createElement("div");

        row.className = "leader-row";

        const left = document.createElement("div");

        left.className = "leader-left";

        const rank = document.createElement("span");

        rank.className = "rank";

        rank.textContent = medals[index];

        const name = document.createElement("span");

        name.className = "leader-name";

        name.textContent = player.name || "Unknown";

        const stats = document.createElement("span");

        stats.className = "leader-points";

        stats.textContent =
            `${player.wickets || 0} Wickets`;

        left.append(rank, name);

        row.append(left, stats);

        container.appendChild(row);
    });

    if (!rankedPlayers.length) {

        container.textContent =
            "No bowling data available.";
    }
}


// ========================================
// 6. BALL-BY-BALL COMMENTARY
// ========================================
function displayHistory(historyData) {

    const history = document.getElementById("history");
    history.innerHTML = "";

    if (!historyData || !historyData.length) {
        history.textContent = "Waiting for updates...";
        return;
    }

    [...historyData].reverse().forEach((ball, index) => {

        const item = document.createElement("div");
        item.className = "commentary-item";

        // Highlight latest delivery
        if (index === 0) {
            item.classList.add("latest-ball");
        }

        // Over number
        const over = document.createElement("strong");
        over.className = "ball-number";
        over.textContent = ball.over ?? "";

        // Commentary
        const commentary = document.createElement("span");
        commentary.className = "ball-description";

        const message = String(ball.commentary || "").toLowerCase();
        commentary.textContent = ball.commentary || "Delivery update";

        // Delivery badge
        const badge = document.createElement("span");
        badge.className = "ball-result";

        if (
            message.includes("six") ||
            message.includes("maximum")
        ) {
            badge.textContent = "6";
            badge.classList.add("six");

        } else if (
            message.includes("four") ||
            message.includes("boundary")
        ) {
            badge.textContent = "4";
            badge.classList.add("four");

        } else if (
            message.includes("wicket") ||
            message.includes("out!")
        ) {
            badge.textContent = "W";
            badge.classList.add("wicket");

        } else if (message.includes("three")) {
            badge.textContent = "3";

        } else if (message.includes("two")) {
            badge.textContent = "2";

        } else if (message.includes("single")) {
            badge.textContent = "1";

        } else {
            badge.textContent = "•";
        }

        item.appendChild(over);
        item.appendChild(badge);
        item.appendChild(commentary);

        history.appendChild(item);
    });
}
    
// ========================================
// 7. NEXT OVER PREDICTION
// ========================================

async function loadPrediction() {

    try {

        const response = await fetch(
            `${API}/predictions/next-over`
        );

        if (!response.ok) {

            throw new Error("Prediction API failed");
        }

        const data = await response.json();

        document.getElementById("prediction").textContent =
            data.predicted_next_over_runs + " Runs";

        document.getElementById("prediction-details").textContent =
            `Current score: ${data.current_score} | Overs: ${data.current_overs}`;

    } catch (error) {

        document.getElementById("prediction").textContent =
            "Unavailable";

        console.error("Prediction error:", error);
    }
}

loadPrediction();

setInterval(loadPrediction, 3000);


// ========================================
// 8. PREDICTION LEADERBOARD
// ========================================

async function loadLeaderboard() {

    const container =
        document.getElementById("leaderboard");

    try {

        const response = await fetch(
            `${API}/leaderboard/`
        );

        if (!response.ok) {

            throw new Error("Leaderboard API failed");
        }

        const data = await response.json();

        container.innerHTML = "";

        if (!data.length) {

            container.textContent = "No predictions yet.";

            return;
        }

        // Sort users by prediction points
        const rankedUsers = [...data].sort(
            (a, b) =>
                (b.points || 0) - (a.points || 0)
        );

        const medals = ["🥇", "🥈", "🥉"];

        rankedUsers.forEach((user, index) => {

            const row = document.createElement("div");

            row.className = "leader-row";

            const left = document.createElement("div");

            left.className = "leader-left";

            const rank = document.createElement("span");

            rank.className = "rank";

            rank.textContent = medals[index] || (index + 1);

            const name = document.createElement("span");

            name.className = "leader-name";

            name.textContent = user.name || "Unknown";

            const points = document.createElement("span");

            points.className = "leader-points";

            points.textContent = `${user.points || 0} pts`;

            left.append(rank, name);

            row.append(left, points);

            container.appendChild(row);
        });

    } catch (error) {

        container.textContent = "Leaderboard unavailable";

        console.error("Leaderboard error:", error);
    }
}


// ========================================
// 9. LIVE FAN CHAT
// ========================================

// Change this to the ID of a registered user.
const chatUserId = 1;

const chatBox = document.getElementById("chat-messages");


function appendChatMessage(username, message) {

    const item = document.createElement("div");

    item.className = "chat-message";

    const name = document.createElement("strong");

    name.textContent = username + ": ";

    const text = document.createElement("span");

    text.textContent = message;

    item.appendChild(name);

    item.appendChild(text);

    chatBox.appendChild(item);

    chatBox.scrollTop = chatBox.scrollHeight;
}


async function loadChatMessages() {

    try {

        const response = await fetch(
            `${API}/chat/messages`
        );

        if (!response.ok) {

            throw new Error("Chat loading failed");
        }

        const messages = await response.json();

        chatBox.innerHTML = "";

        messages.forEach(msg => {

            appendChatMessage(msg.username, msg.message);
        });

    } catch (error) {

        console.error("Chat loading error:", error);
    }
}


const chatProtocol =
    location.protocol === "https:" ? "wss:" : "ws:";

const chatSocket = new WebSocket(
    `${WS_URL}/chat/ws`
);


chatSocket.onopen = () => {

    console.log("Chat connected");
};

chatSocket.onmessage = (event) => {

    const data = JSON.parse(event.data);

    if (data.error) {

        alert(data.error);

        return;
    }

    if (data.username && data.message) {

        appendChatMessage(data.username, data.message);
    }
};

chatSocket.onerror = (error) => {

    console.error("Chat error:", error);
};

chatSocket.onclose = () => {

    console.log("Chat disconnected");
};


async function sendChatMessage() {

    const input = document.getElementById("chat-input");

    const message = input.value.trim();

    if (!message) {

        alert("Please enter a message");

        return;
    }

    if (chatSocket.readyState !== WebSocket.OPEN) {

        alert("Chat is not connected. Please wait.");

        return;
    }

    chatSocket.send(JSON.stringify({

        user_id: chatUserId,

        message: message

    }));

    input.value = "";
}

loadChatMessages();


// ========================================
// 10. ASK THE MATCH AI
// ========================================

async function askMatchQuestion() {

    const input = document.getElementById("match-question");

    const answerBox = document.getElementById("match-answer");

    const question = input.value.trim();

    if (!question) return;

    answerBox.textContent =
        "✦ Analysing your match question...";

    try {

        const response = await fetch(`${API}/ask-match/`, {

            method: "POST",

            headers: {
                "Content-Type": "application/json"
            },

            body: JSON.stringify({

                question: question

            })
        });

        if (!response.ok) {

            throw new Error("AI request failed");
        }

        const data = await response.json();

        const answer = data.answer || "No answer received.";

        // Render Markdown if the library is available
        if (window.marked && typeof window.marked.parse === "function") {

            answerBox.textContent = "";

            const message = document.createElement("div");

            message.className = "ai-message";

            // Plain text fallback is safer if Markdown library is unavailable.
            message.textContent = answer;

            answerBox.appendChild(message);

        } else {

            answerBox.textContent = answer;
        }

    } catch (error) {

        console.error("Match AI Error:", error);

        answerBox.textContent =
            "Unable to connect to Match AI. Please try again.";
    }

    input.value = "";
}


// ========================================
// 11. ENTER KEY SUPPORT
// ========================================

document.getElementById("chat-input")
    .addEventListener("keydown", event => {

        if (event.key === "Enter") {

            sendChatMessage();
        }
    });


document.getElementById("match-question")
    .addEventListener("keydown", event => {

        if (event.key === "Enter") {

            askMatchQuestion();
        }
    });