<div align="center">

# 🤖 BIT 01

**Multimodal AI Voice & Research Assistant**

[![Python 3.12+](https://img.shields.io/badge/Python-3.12%2B-38bdf8?style=for-the-badge&logo=python&logoColor=white)](https://python.org)
[![FastAPI](https://img.shields.io/badge/FastAPI-WebSocket-22d3ee?style=for-the-badge&logo=fastapi&logoColor=white)](https://fastapi.tiangolo.com)
[![LiteLLM](https://img.shields.io/badge/LiteLLM-Multi--Model-a855f7?style=for-the-badge)](https://docs.litellm.ai)
[![License: MIT](https://img.shields.io/badge/License-MIT-94a3b8?style=for-the-badge)](LICENSE)

*Voice-first desktop companion with an interactive cyber-pet HUD, live web & scholarly research, symbolic math, notebook generation, and PC/Android automation.*

</div>

---
<img width="1366" height="638" alt="image" src="https://github.com/user-attachments/assets/363d2f39-82e8-437a-a791-9bde309c5b11" />

## ✨ Key Features

- **🎙️ Voice-First Interaction** — Push-to-Talk (`Space`), Wake Word (*"BIT 01, …"*), and continuous **Live** mode with instant interruption (`Esc` or *"stop"*).
- **🤖 Reactive Cyber-Pet HUD** — Procedural HTML5 Canvas **BIT 01** robot pet that tracks your cursor, blinks, and pulses with speech amplitude.
- **📚 Scholarly Research & Notebooks** — Queries OpenAlex for publication trends, scans recent abstracts for research gaps, and generates `.ipynb` notebooks.
- **🧮 Symbolic Math & Charts** — Solves calculus, algebra, and matrices via SymPy with KaTeX rendering and interactive Chart.js visualizations.
- **🖥️ PC & Android Automation** — Launches local apps (`cmd`, `powershell`, browsers, folders), captures screenshots, and bridges Android via ADB.
- **📧 Human-in-the-Loop Email** — Drafts Gmail messages and reads your inbox via IMAP—nothing is sent until you click **SEND**.

---

## 🚀 Quick Start

### 1. Local Setup (Windows / macOS / Linux)

```bash
# Clone & enter the project
git clone https://github.com/Abu-Bakar-Rakib/BIT_01.git
cd BIT_01

# Create & activate virtual environment
python -m venv .venv
.venv\Scripts\activate        # Windows
# source .venv/bin/activate   # macOS / Linux

# Install dependencies
pip install -r requirements.txt

# Configure your model & API key
copy .env.example .env        # Windows
# cp .env.example .env        # macOS / Linux
```

Edit `.env` and pick **one** model provider:
- **Google Gemini (Free Tier):** `MODEL=gemini/gemini-2.5-flash` + `GEMINI_API_KEY=...`
- **Groq (Free Tier):** `MODEL=groq/llama-3.3-70b-versatile` + `GROQ_API_KEY=...`
- **Local / Offline (No API Key):** `MODEL=ollama_chat/qwen2.5:14b` via [Ollama](https://ollama.com)

### 2. Launch

```bash
python run.py
```
*(On Windows, you can also double-click `start_bit01.bat`.)*

Open **Google Chrome** or **Microsoft Edge** at `http://localhost:8000` and click **AWAKEN BIT 01**.

### 3. Docker (Optional)

```bash
cp .env.example .env
docker-compose up -d
```

---

## 🎙️ Interaction Modes

| Mode | How It Works |
|---|---|
| **PUSH-TO-TALK** | Hold `Space` (or click 🎤), speak, then release. |
| **WAKE WORD** | Say *"BIT 01, …"* followed by your command. |
| **LIVE** | Continuous conversation; pauses trigger replies. Say *"stop"*, *"wait"*, *"থামো"*, or *"চুপ"* to silence. |
| **Shortcuts** | `Esc` stops speech immediately · `⟲` clears conversation memory. |

---

## ⚙️ How It Works

1. **Entry Point & Server (`run.py`, `bit_01/server.py`)**
   - `run.py` checks if port `8000` is free (falling back to `8001+`), opens the browser, and starts **FastAPI** (`bit_01.server:app`) via `uvicorn`.
   - `bit_01/server.py` serves the `web/` frontend and manages the `/ws` WebSocket for real-time chat, tool status, and streaming audio.
2. **Frontend HUD (`web/index.html`, `web/app.js`, `web/bit01.js`, `web/style.css`)**
   - `app.js` handles Web Speech API recognition (`SpeechRecognition`) and renders tool outputs as cards in the **VISIONS** panel.
   - `bit01.js` renders the **BIT 01** robot pet on Canvas 2D, reacting to `Demon.setState(...)` and `Demon.setLevel(...)`.
3. **AI Brain & Tools (`bit_01/brain.py`, `bit_01/config.py`, `bit_01/tools/`)**
   - `brain.py` orchestrates **LiteLLM** with tool calling across `research.py`, `notebook.py`, `math_tool.py`, `web.py`, `email_tool.py`, `pc.py`, `phone.py`, and `scripture.py`.
4. **Voice Synthesis (`bit_01/voice.py`)**
   - Strips markdown, code blocks, and LaTeX into natural spoken text and streams MP3 chunks via **Microsoft Edge TTS** (`edge_tts`) in English or Bangla.

---

## 📁 Project Structure

```text
bit_01/
├── bit_01/
│   ├── brain.py              # Agent loop, LLM orchestration & tool calling
│   ├── config.py             # Environment configuration (.env)
│   ├── server.py             # FastAPI server & WebSocket handler
│   ├── voice.py              # Edge-TTS streaming & speech normalization
│   └── tools/                # pc, phone, research, math, notebook, email, web, scripture
├── web/
│   ├── index.html            # Main UI HUD
│   ├── style.css             # Cyan/purple dark-navy theme
│   ├── bit01.js              # HTML5 Canvas procedural robot pet renderer
│   ├── app.js                # WebSocket, Web Speech & Web Audio client
│   └── vendor/               # Offline KaTeX, Chart.js, Marked, DOMPurify
├── tests/                    # Automated test suite (pytest)
├── docs/roles/               # Engineering role specifications
├── Dockerfile                # Container specification
├── docker-compose.yml        # Compose orchestration
├── requirements.txt          # Python dependencies
├── start_bit01.bat           # Windows one-click launcher
└── run.py                    # Entry point with dynamic port fallback
```

---

## 📄 License

Open-source under the [MIT License](LICENSE).
#
