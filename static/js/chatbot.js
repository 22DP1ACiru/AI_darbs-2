document.addEventListener('DOMContentLoaded', () => {
    const chatbotToggler = document.querySelector(".chatbot-toggler");
    const closeBtn = document.querySelector(".close-btn");
    const chatbox = document.querySelector(".chatbox");
    const chatInput = document.querySelector(".chat-input textarea");
    const sendChatBtn = document.querySelector(".chat-input span");

    if (!chatbox || !chatInput || !sendChatBtn || !chatbotToggler || !closeBtn) return;

    // --- Sarunas vēsture ---
    let chatHistory = [];

    // --- Funkcija ziņu elementu veidošanai ---
    const createChatLi = (message, className) => {
        const chatLi = document.createElement("li");
        chatLi.classList.add("chat", className);
        chatLi.innerHTML = className === "outgoing" 
            ? `<p></p>` 
            : `<span class="material-symbols-outlined">smart_toy</span><p></p>`;
        chatLi.querySelector("p").textContent = message;
        return chatLi;
    };

    // --- Funkcija AI atbildei ---
    const generateResponse = (incomingChatLi) => {
        const API_URL = "/chatbot";
        const userMsg = chatHistory[chatHistory.length - 1].content;

        fetch(API_URL, {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({
                history: chatHistory.slice(0, -1),
                message: userMsg
            })
        })
        .then(res => res.json())
        .then(data => {
            const botResponse = data.response || "No response from AI";
            incomingChatLi.querySelector("p").textContent = botResponse;
            chatHistory.push({ role: "assistant", content: botResponse });
            chatbox.scrollTop = chatbox.scrollHeight;
        })
        .catch(() => {
            incomingChatLi.querySelector("p").textContent = "Oops! Something went wrong.";
        })
        .finally(() => {
            chatInput.disabled = false;
            sendChatBtn.disabled = false;
        });
    };

    // --- Funkcija lietotāja ziņai ---
    const handleChat = () => {
        const userMessage = chatInput.value.trim();
        if (!userMessage) return;

        chatInput.value = "";
        chatInput.style.height = `auto`;

        // Lietotāja ziņa čatā
        chatbox.appendChild(createChatLi(userMessage, "outgoing"));
        chatbox.scrollTop = chatbox.scrollHeight;

        // Saglabā lietotāja ziņu vēsturē
        chatHistory.push({ role: "user", content: userMessage });

        // "Thinking..." ziņa
        const incomingChatLi = createChatLi("Thinking...", "incoming");
        chatbox.appendChild(incomingChatLi);
        chatbox.scrollTop = chatbox.scrollHeight;

        // Bloķē ievadi kamēr AI atbild
        chatInput.disabled = true;
        sendChatBtn.disabled = true;

        generateResponse(incomingChatLi);
    };

    // --- Event listeners ---
    chatInput.addEventListener("input", () => {
        chatInput.style.height = `auto`;
        chatInput.style.height = `${chatInput.scrollHeight}px`;
    });

    chatInput.addEventListener("keydown", (e) => {
        if (e.key === "Enter" && !e.shiftKey) {
            e.preventDefault();
            handleChat();
        }
    });

    sendChatBtn.addEventListener("click", handleChat);
    closeBtn.addEventListener("click", () => document.body.classList.remove("show-chatbot"));
    chatbotToggler.addEventListener("click", () => document.body.classList.toggle("show-chatbot"));
});
