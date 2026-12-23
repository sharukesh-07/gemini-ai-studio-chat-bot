# 🚀 Gemini AI Studio

An AI-powered web application built using **Google Gemini API**, designed to provide intelligent conversations and AI image generation through a simple web interface.

## ✨ Features

- 🤖 **AI Chatbot** – Interact with Google's Gemini AI.
- 🎨 **AI Image Generation** – Generate images using text prompts.
- 💬 **Interactive Chat Interface** – User-friendly conversation experience.
- ⚡ **Fast API Backend** – Backend powered by Python and FastAPI.
- 📱 **Responsive UI** – Clean and accessible web interface.

## 🛠️ Technologies Used

| Technology | Purpose |
|---|---|
| HTML | Web structure |
| CSS | User interface styling |
| JavaScript | Frontend functionality |
| Python | Backend development |
| FastAPI | REST API |
| Google Gemini API | AI integration |

## 📂 Project Structure

```text
Gemini-AI-Studio/
│
├── frontend/
│   ├── index.html
│   ├── style.css
│   └── script.js
│
├── main.py
├── index.html
├── style.css
├── script.js
├── requirements.txt
├── .gitignore
└── README.md
```

## ⚙️ Installation and Setup

### 1. Clone the Repository

```bash
git clone https://github.com/sharukesh-07/Gemini-Ai-Studio-chat-bot-.git
```

### 2. Navigate to Project

```bash
cd Gemini-Ai-Studio-chat-bot-
```

### 3. Create Virtual Environment

```bash
python -m venv .venv
```

### 4. Activate Virtual Environment

Windows PowerShell:

```powershell
.venv\Scripts\activate
```

### 5. Install Dependencies

```bash
pip install -r requirements.txt
```

### 6. Configure API Key

Create a `.env` file in the project root and add your Gemini API key.

```env
GEMINI_API_KEY=your_api_key_here
```

Never upload your API key to GitHub.

### 7. Run Backend

```bash
python -m uvicorn main:app --reload
```

### 8. Access API Documentation

Open:

```text
http://127.0.0.1:8000/docs
```

## 🔐 Security

- API keys should be stored in environment variables.
- Never expose secret credentials in frontend JavaScript.
- Keep `.env` excluded using `.gitignore`.

## 👨‍💻 Author

**K.S. Sharukesh**

B.Tech – Information Technology

GitHub: [sharukesh-07](https://github.com/sharukesh-07)

---

⭐ If you find this project interesting, consider giving it a star!