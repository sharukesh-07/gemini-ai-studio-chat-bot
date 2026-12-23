
const chatForm = document.getElementById("chatForm");
const userInput = document.getElementById("userInput");
const chatMessages = document.getElementById("chatMessages");
const sendBtn = document.getElementById("sendBtn");
const clearBtn = document.getElementById("clearBtn");

// Image generation elements
const imageForm = document.getElementById("imageForm");
const imagePrompt = document.getElementById("imagePrompt");
const generateBtn = document.getElementById("generateBtn");
const imageResult = document.getElementById("imageResult");

// Backend URL
const API_URL = "https://gemini-ai-studio-chat-bot.onrender.com";


// ======================================
// COMMON API RESPONSE HANDLER
// ======================================

async function handleResponse(response) {

    const contentType = response.headers.get("content-type") || "";

    if (!contentType.includes("application/json")) {
        throw new Error(
            `Invalid server response. HTTP Status: ${response.status}`
        );
    }

    const data = await response.json();

    if (!response.ok) {
        throw new Error(
            data.detail || data.message || "API request failed"
        );
    }

    return data;
}


// ======================================
// CHAT MESSAGE FUNCTION
// ======================================

function addMessage(message, sender) {

    const div = document.createElement("div");

    div.classList.add("message");

    div.classList.add(
        sender === "user" ? "user-message" : "bot-message"
    );

    div.textContent = message;

    chatMessages.appendChild(div);

    chatMessages.scrollTop = chatMessages.scrollHeight;

    return div;
}


// ======================================
// AI CHAT - GEMINI API
// ======================================

chatForm.addEventListener("submit", async (e) => {

    e.preventDefault();

    const message = userInput.value.trim();

    if (!message || sendBtn.disabled) return;

    addMessage(message, "user");

    userInput.value = "";

    sendBtn.disabled = true;

    const loading = addMessage(
        "Gemini is thinking...",
        "bot"
    );

    try {

        const response = await fetch(
            `${API_URL}/chat`,
            {
                method: "POST",

                headers: {
                    "Content-Type": "application/json"
                },

                body: JSON.stringify({
                    message: message
                })
            }
        );

        const data = await handleResponse(response);

        loading.textContent =
            data.reply || "No response received.";

    } catch (error) {

        loading.textContent =
            "Error: " + error.message;

        console.error("Gemini Chat Error:", error);

    } finally {

        sendBtn.disabled = false;

        userInput.focus();

    }

});


// ======================================
// CLEAR CHAT
// ======================================

clearBtn.addEventListener("click", () => {

    chatMessages.innerHTML = `
        <div class="welcome">
            <h1>Hello! 👋</h1>
            <p>
                I'm your Gemini AI assistant.
                How can I help you today?
            </p>
        </div>
    `;

});


// ======================================
// IMAGE GENERATION - POLLINATIONS AI
// ======================================

imageForm.addEventListener("submit", async (e) => {

    e.preventDefault();

    const prompt = imagePrompt.value.trim();

    if (!prompt || generateBtn.disabled) {

        if (!prompt) {
            alert("Please enter an image prompt!");
        }

        return;
    }

    // Disable button during generation
    generateBtn.disabled = true;

    generateBtn.textContent = "🎨 Generating Image...";

    // Loading display
    imageResult.innerHTML = `
        <div class="image-placeholder">
            <h3>🎨 Creating your image...</h3>
            <p>
                Pollinations AI is generating your image.
                Please wait...
            </p>
        </div>
    `;

    try {

        // Send request to FastAPI
        const response = await fetch(
            `${API_URL}/generate-image`,
            {
                method: "POST",

                headers: {
                    "Content-Type": "application/json"
                },

                body: JSON.stringify({
                    prompt: prompt
                })
            }
        );

        // Check API response
        const data = await handleResponse(response);

        if (!data.image) {

            throw new Error(
                "No image received from Pollinations API"
            );

        }

        // Create Base64 image URL
        const mimeType = data.mime_type || "image/jpeg";

        const imageURL =
            `data:${mimeType};base64,${data.image}`;

        // Clear previous result
        imageResult.innerHTML = "";

        // Create image element
        const img = document.createElement("img");

        img.src = imageURL;

        img.alt = prompt;

        img.classList.add("generated-image");

        // Handle image loading errors
        img.onerror = () => {

            imageResult.innerHTML = `
                <p class="error-message">
                    Unable to display generated image.
                </p>
            `;

        };

        imageResult.appendChild(img);

        // ==================================
        // DOWNLOAD IMAGE BUTTON
        // ==================================

        const downloadBtn = document.createElement("button");

        downloadBtn.textContent = "⬇ Download Image";

        downloadBtn.classList.add("download-btn");

        downloadBtn.type = "button";

        downloadBtn.addEventListener("click", () => {

            const link = document.createElement("a");

            link.href = imageURL;

            let extension = "jpg";

            if (mimeType === "image/png") {
                extension = "png";
            } else if (mimeType === "image/webp") {
                extension = "webp";
            }

            link.download = `ai-generated-image.${extension}`;

            document.body.appendChild(link);

            link.click();

            link.remove();

        });

        imageResult.appendChild(downloadBtn);

        console.log("Image generated successfully!");

    } catch (error) {

        imageResult.innerHTML = "";

        const errorMessage = document.createElement("p");

        errorMessage.classList.add("error-message");

        errorMessage.textContent =
            "Error: " + error.message;

        imageResult.appendChild(errorMessage);

        console.error(
            "Pollinations Image Generation Error:",
            error
        );

    } finally {

        generateBtn.disabled = false;

        generateBtn.textContent = "✨ Generate Image";

    }

});


// ======================================
// TAB SWITCHING
// ======================================

const chatTab = document.getElementById("chatTab");

const imageTab = document.getElementById("imageTab");

const chatSection = document.getElementById("chatSection");

const imageSection = document.getElementById("imageSection");


// Chat tab
chatTab.addEventListener("click", () => {

    chatTab.classList.add("active");

    imageTab.classList.remove("active");

    chatSection.classList.add("active");

    imageSection.classList.remove("active");

});


// Image generator tab
imageTab.addEventListener("click", () => {

    imageTab.classList.add("active");

    chatTab.classList.remove("active");

    imageSection.classList.add("active");

    chatSection.classList.remove("active");

});
