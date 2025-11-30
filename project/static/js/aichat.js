document.addEventListener("DOMContentLoaded", () => {
    const chatBox = document.getElementById("aiChatBox");
    const chatBtn = document.getElementById("aiChatButton");
    const closeBtn = document.getElementById("aiCloseBtn");
    const sendBtn = document.getElementById("aiSendBtn");
    const input = document.getElementById("aiChatInput");
    const messages = document.getElementById("aiChatMessages");

    // OPEN CHAT
    chatBtn.onclick = () => {
        chatBox.classList.remove("ai-chat-hidden");
        input.focus();
    };

    // CLOSE CHAT
    closeBtn.onclick = () => {
        chatBox.classList.add("ai-chat-hidden");
    };

    // Add message bubble
    function addMessage(text, isUser = false) {
        const div = document.createElement("div");
        div.className = isUser ? "aiUserMsg" : "aiBotMsg";
        div.innerText = text;
        messages.appendChild(div);
        messages.scrollTop = messages.scrollHeight;
    }

    // AI response logic
    function botReply(userMessage) {
        const msg = userMessage.toLowerCase().trim();

        // Casual greetings
        if (["hi", "hello", "yo", "hey"].some(w => msg.startsWith(w))) {
            return "Hey there! How can I help you today? 😊";
        }
        if (msg.includes("how are you")) {
            return "I'm feeling great and ready to help you smash your tasks 😎";
        }
        if (["hmm", "hmmm"].includes(msg)) {
            return "Thinking mode activated 🧠 Take your time.";
        }
        if (["ok", "okay", "kk", "k"].includes(msg)) {
            return "Got it! Just ask if you need anything else.";
        }
        if (msg.includes("lol") || msg.includes("haha")) {
            return "😂 Glad I could make you laugh!";
        }
        if (msg.includes("bye")) {
            return "Bye! Come back whenever you need help 👋";
        }
        if (msg.includes("love")) {
            return "Aww, that's sweet ❤️ I'm here for you!";
        }
        if (msg.includes("bored")) {
            return "Maybe organise a few tasks, then reward yourself 😊";
        }
        if (msg.includes("stressed")) {
            return "Deep breath 😮‍💨 Start with one small task to build momentum.";
        }
        if (msg.includes("thank")) {
            return "You're very welcome! 😄";
        }

        // TaskFlow-specific
        if (msg.includes("how to add") || msg.includes("add task")) {
            return "To add a task, fill in the Add Task form above and press the green button.";
        }
        if (msg.includes("task") && msg.includes("today")) {
            return "Check the Tasks page – anything with today's date is due today.";
        }
        if (msg.includes("priority")) {
            return "High priority = red, medium = yellow, low = green.";
        }
        if (msg.includes("deadline")) {
            return "Deadlines appear under each task. Overdue tasks will stand out.";
        }
        if (msg.includes("help")) {
            return "I can explain how TaskFlow works — try asking about priorities or deadlines!";
        }
        if (msg.includes("your name")) {
            return "I'm the TaskFlow Assistant 🤖 — your little productivity buddy.";
        }

        // Time & date
        if (msg.includes("time")) {
            return "The time now is: " + new Date().toLocaleTimeString();
        }
        if (msg.includes("date")) {
            return "Today's date is: " + new Date().toLocaleDateString();
        }

        // Fallback
        const fallbacks = [
            "I'm not totally sure, but I'm learning every day! 😊",
            "Try asking me about tasks, deadlines, or priorities.",
            "Interesting… tell me more!",
            "I don't fully understand, but I'm here to help!"
        ];
        return fallbacks[Math.floor(Math.random() * fallbacks.length)];
    }

    // Sending message
    function sendMessage() {
        const text = input.value.trim();
        if (!text) return;

        addMessage(text, true);
        input.value = "";

        setTimeout(() => {
            const reply = botReply(text);
            addMessage(reply, false);
        }, 200);
    }

    sendBtn.onclick = sendMessage;

    input.addEventListener("keypress", (e) => {
        if (e.key === "Enter") sendMessage();
    });
});
