
const chatMessages = document.getElementById("chat-messages");
const chatForm = document.getElementById("chat-form");
const messageInput = document.getElementById("message-input");
const sendButton = document.getElementById("send-button");
const newChatButton = document.getElementById("new-chat");

// Keep the same session while this page is open.
let sessionId = crypto.randomUUID();
let conversationStarted = false;
let isSending = false;

function addMessage(text, sender) {
    const message = document.createElement("div");
    message.classList.add("message");
    message.classList.add(
        sender === "user" ? "user-message" : "bot-message"
    );

    message.textContent = text;
    chatMessages.appendChild(message);
    chatMessages.scrollTop = chatMessages.scrollHeight;
}

function removeWelcomeScreen() {
    if (!conversationStarted) {
        const welcome = chatMessages.querySelector(".welcome");
        if (welcome) welcome.remove();
        conversationStarted = true;
    }
}

async function sendMessage(message) {
    if (!message || isSending) return;

    removeWelcomeScreen();
    addMessage(message, "user");
    messageInput.value = "";

    isSending = true;
    sendButton.disabled = true;

    const loadingMessage = document.createElement("div");
    loadingMessage.className = "message bot-message";
    loadingMessage.textContent = "Thinking...";
    chatMessages.appendChild(loadingMessage);

    try {
        const response = await fetch("/chat", {
            method: "POST",
            headers: {
                "Content-Type": "application/json"
            },
            body: JSON.stringify({
                message: message,
                session_id: sessionId
            })
        });

        const data = await response.json();
        loadingMessage.remove();

        if (!response.ok) {
            addMessage(
                data.detail || "The server could not process your message.",
                "bot"
            );
        } else {
            addMessage(
                data.reply || "The server returned an empty response.",
                "bot"
            );
        }
    } catch (error) {
        loadingMessage.remove();

        addMessage(
            "I couldn't connect to the backend. Check that the server is running on port 8001.",
            "bot"
        );

        console.error("Chat request failed:", error);
    } finally {
        isSending = false;
        sendButton.disabled = false;
        messageInput.focus();
    }
}

chatForm.addEventListener("submit", function (event) {
    event.preventDefault();
    sendMessage(messageInput.value.trim());
});

document.querySelectorAll(".suggestion").forEach(function (button) {
    button.addEventListener("click", function () {
        sendMessage(button.textContent.trim());
    });
});

newChatButton.addEventListener("click", async function () {
    if (isSending) return;

    try {
        const response = await fetch("/new-chat", {
            method: "POST"
        });

        if (!response.ok) {
            throw new Error("Could not create a new session.");
        }

        const data = await response.json();
        sessionId = data.session_id;
    } catch (error) {
        console.error("New chat error:", error);
        sessionId = crypto.randomUUID();
    }

    chatMessages.innerHTML = "";
    conversationStarted = false;

    const welcome = document.createElement("div");
    welcome.className = "welcome";

    const icon = document.createElement("div");
    icon.className = "welcome-icon";
    icon.textContent = "✦";

    const heading = document.createElement("h2");
    heading.textContent = "Welcome to CareerAI!";

    const description = document.createElement("p");
    description.textContent =
        "I'm here to help you prepare for placements. What would you like to learn today?";

    const suggestions = document.createElement("div");
    suggestions.className = "suggestions";

    const questions = [
        "How should I start learning Java?",
        "Give me a DSA study plan",
        "How do I prepare for interviews?",
        "Help me improve my resume"
    ];

    questions.forEach(function (question) {
        const button = document.createElement("button");
        button.className = "suggestion";
        button.textContent = question;

        button.addEventListener("click", function () {
            sendMessage(question);
        });

        suggestions.appendChild(button);
    });

    welcome.append(icon, heading, description, suggestions);
    chatMessages.appendChild(welcome);
    messageInput.focus();
});

messageInput.addEventListener("keydown", function (event) {
    if (event.key === "Enter" && !event.shiftKey) {
        event.preventDefault();
        chatForm.requestSubmit();
    }
});
