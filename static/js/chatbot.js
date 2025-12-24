document.addEventListener('DOMContentLoaded', () => {
    const chatbotToggler = document.querySelector(".chatbot-toggler");
    const closeBtn = document.querySelector(".close-btn");
    const chatbox = document.querySelector(".chatbox");
    const chatInput = document.querySelector(".chat-input textarea");
    const sendChatBtn = document.querySelector(".chat-input span");

    // 1. SOLIS: Izveidot mainīgo sarunas vēstures glabāšanai.
    let chatHistory = [];

    const createChatLi = (message, className) => {
        const chatLi = document.createElement("li");
        chatLi.classList.add("chat", className);
        let chatContent = className === "outgoing" ? `<p></p>` : `<span class="material-symbols-outlined">smart_toy</span><p></p>`;
        chatLi.innerHTML = chatContent;
        chatLi.querySelector("p").textContent = message;
        return chatLi;
    }

    // 2. SOLIS: Implementēt funkciju, kas sazinās ar serveri.
    const generateResponse = (incomingChatLi) => {
        const API_URL = "/chatbot";
        const messageElement = incomingChatLi.querySelector("p");

        // Sagatavot pieprasījuma opcijas (request options)
        // JSON virknes objekts, kas satur gan pēdējo lietotāja ziņu, gan visu iepriekšējo sarunas vēsturi.
        const requestOptions = {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({
                message: chatHistory[chatHistory.length - 1].content,  // Pēdējā lietotāja ziņa
                history: chatHistory                                      // Visa vēsture
            })
        };

        // Izsaukt `fetch()` ar izveidotajām opcijām.
         fetch(API_URL, requestOptions)
            .then(response => {
                if (!response.ok) {
                    throw new Error('Servera kļūda: ' + response.status);
                }
                return response.json();
            })
            .then(data => {
                // Atjauno `messageElement` saturu ar saņemto atbildi.
                messageElement.textContent = data.response;
                
                // Pievieno bota atbildi mainīgajā sarunas vēstures glabāšanai.
                chatHistory.push({
                    role: "assistant",
                    content: data.response
                });
                
                chatbox.scrollTo(0, chatbox.scrollHeight);
            })
            .catch(error => { // Kļūdas gadījums
                messageElement.textContent = 'Kļūda: ' + error.message;
                console.error('Chatbot kļūda:', error);
            });
    }

    const handleChat = () => {
        const userMessage = chatInput.value.trim();
        if(!userMessage) return;

        chatInput.value = "";
        chatInput.style.height = `auto`;

        chatbox.appendChild(createChatLi(userMessage, "outgoing"));
        chatbox.scrollTo(0, chatbox.scrollHeight);
        
        // 3. SOLIS: Pievienot lietotāja ziņu mainīgajā sarunas vēstures glabāšanai
        // Ziņa masīvam pareizajā formātā - objekts ar "role" un "content".
        chatHistory.push({
            role: "user",
            content: userMessage
        });
        
        setTimeout(() => {
            const incomingChatLi = createChatLi("Thinking...", "incoming");
            chatbox.appendChild(incomingChatLi);
            chatbox.scrollTo(0, chatbox.scrollHeight);
            generateResponse(incomingChatLi);
        }, 600);
    }

    chatInput.addEventListener("input", () => {
        chatInput.style.height = `auto`;
        chatInput.style.height = `${chatInput.scrollHeight}px`;
    });

    chatInput.addEventListener("keydown", (e) => {
        if(e.key === "Enter" && !e.shiftKey && window.innerWidth > 800) {
            e.preventDefault();
            handleChat();
        }
    });

    sendChatBtn.addEventListener("click", handleChat);
    closeBtn.addEventListener("click", () => document.body.classList.remove("show-chatbot"));
    chatbotToggler.addEventListener("click", () => document.body.classList.toggle("show-chatbot"));
});