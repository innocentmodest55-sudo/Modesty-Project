function typeWriterText(element, text, chatBox, speed = 80, onComplete = null) {
    let index = 0;
    element.textContent = "";

    function typeWritter() {
        if (index < text.length) {
            element.textContent += text.charAt(index);
            index++;
            chatBox.scrollTop = chatBox.scrollHeight;
            setTimeout(typeWritter, speed);
        } else if (typeof onComplete === "function") {
            onComplete();
        }
    }

    typeWritter();
}

async function askAI() {
    const input = document.getElementById("question");
    const chatBox = document.getElementById("chatBox");
    const sendBtn = document.getElementById("sendBtn");

    const question = input.value.trim();

    if (!question) return;

    const welcome = document.querySelector(".welcome");

    if (welcome) {
        welcome.remove();
    }

    // User message
    const userMessage = document.createElement("div");
    userMessage.className = "message user";
    userMessage.textContent = question;

    chatBox.appendChild(userMessage);

    input.value = "";
    sendBtn.disabled = true;

    // Loading message
    const botMessage = document.createElement("div");
    botMessage.className = "message bot";
    botMessage.textContent = "Thinking...";

    chatBox.appendChild(botMessage);

    chatBox.scrollTop = chatBox.scrollHeight;

    try {
        const response = await fetch("/ask", {
            method: "POST",
            headers: {
                "Content-Type": "application/json"
            },
            body: JSON.stringify({
                question: question
            })
        });

        const data = await response.json();
        const replyText = data.answer || "No answer received.";

        botMessage.textContent = "";

        typeWriterText(botMessage, replyText, chatBox, 20, () => {
            sendBtn.disabled = false;
            chatBox.scrollTop = chatBox.scrollHeight;
        });
    } catch (error) {
        botMessage.textContent = "";
        typeWriterText(
            botMessage,
            "Unable to connect. Please try again.",
            chatBox,
            80,
            () => {
                sendBtn.disabled = false;
                chatBox.scrollTop = chatBox.scrollHeight;
            }
        );
    }
}

function useQuestion(question) {
    document.getElementById("question").value = question;
    askAI();
}

document.getElementById("question").addEventListener("keydown", function (event) {
    if (event.key === "Enter") {
        askAI();
    }
});
