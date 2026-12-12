
const API_URL = "http://127.0.0.1:8010/chat";

const chatBox = document.getElementById("chat-box");
const messageInput = document.getElementById("message");
const sendButton = document.getElementById("send-btn");
const statusText = document.getElementById("status");
const micButton = document.getElementById("mic-btn");
const voiceLanguage = document.getElementById("voice-language");

let sessionId = "vec-demo-session";
let recognition = null;
let isListening = false;

// TEXT MESSAGE DISPLAY
function addMessage(text, sender) {
    const message = document.createElement("div");
    message.className = `message ${sender}`;
    message.textContent = text;

    chatBox.appendChild(message);
    chatBox.scrollTop = chatBox.scrollHeight;
}

// AI VOICE OUTPUT
function speakResponse(text) {
    if (!("speechSynthesis" in window)) return;

    window.speechSynthesis.cancel();

    const speech = new SpeechSynthesisUtterance(text);

    // Tamil response or English response
    if (/[\u0B80-\u0BFF]/.test(text)) {
        speech.lang = "ta-IN";
    } else {
        speech.lang = "en-IN";
    }

    speech.rate = 0.95;
    speech.pitch = 1;

    window.speechSynthesis.speak(speech);
}

// SEND MESSAGE TO AI
async function sendMessage() {
    const message = messageInput.value.trim();

    if (!message) return;

    addMessage(message, "user");
    messageInput.value = "";

    sendButton.disabled = true;
    statusText.textContent = "● AI is thinking...";

    try {
        const response = await fetch(API_URL, {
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

        if (!response.ok) {
            throw new Error(
                data.detail || data.error || "Backend request failed"
            );
        }

        if (data.session_id) {
            sessionId = data.session_id;
        }

        const reply =
            data.ai_response || "Sorry, response empty-ah irukku.";

        addMessage(reply, "bot");

        // Speak AI response
        speakResponse(reply);

        statusText.textContent = "● Connected";

    } catch (error) {
        console.error("VoiceConnect error:", error);

        addMessage(
            "Sorry! AI server connect aagala. " +
            "Please check backend. Error: " + error.message,
            "bot"
        );

        statusText.textContent = "● Connection error";

    } finally {
        sendButton.disabled = false;
        messageInput.focus();
    }
}

// SPEECH RECOGNITION SETUP
const SpeechRecognition =
    window.SpeechRecognition || window.webkitSpeechRecognition;

if (SpeechRecognition) {
    recognition = new SpeechRecognition();

    recognition.continuous = false;
    recognition.interimResults = false;
    recognition.lang = "ta-IN";

    recognition.onstart = () => {
        isListening = true;
        micButton.textContent = "🛑 Stop";
        statusText.textContent = "● Listening...";
    };

    recognition.onresult = (event) => {
        const spokenText =
            event.results[0][0].transcript;

        messageInput.value = spokenText;
        statusText.textContent = "● Speech captured";

        // User can review and click Send
    };

    recognition.onerror = (event) => {
        console.error("Speech error:", event.error);
        statusText.textContent =
            "● Mic error: " + event.error;
    };

    recognition.onend = () => {
        isListening = false;
        micButton.textContent = "🎙️ Speak";
    };

} else {
    micButton.disabled = true;
    micButton.textContent = "Mic unavailable";
    statusText.textContent =
        "● Speech recognition not supported. Use Chrome.";
}

// MIC BUTTON
micButton.addEventListener("click", () => {
    if (!recognition) return;

    if (isListening) {
        recognition.stop();
        return;
    }

    recognition.lang = voiceLanguage.value;
    recognition.start();
});

// SEND BUTTON
sendButton.addEventListener("click", sendMessage);

// ENTER KEY
messageInput.addEventListener("keydown", (event) => {
    if (event.key === "Enter" && !sendButton.disabled) {
        sendMessage();
    }
});
