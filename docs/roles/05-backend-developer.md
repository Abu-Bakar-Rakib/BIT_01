# ⚙️ Role 05: Backend Developer Specification

## 1. Backend Core & Technology Stack
- **Framework**: FastAPI (Asynchronous Python 3.9+)
- **Server Gateway**: Uvicorn ASGI with standard event-loop optimizations
- **LLM Abstraction**: LiteLLM (unified function calling across Anthropic, Google, OpenAI, Groq, Ollama)
- **Speech Synthesis**: Microsoft Edge TTS (`edge-tts`)
- **Symbolic Computation**: SymPy
- **Networking**: `httpx` async client for third-party REST services

---

## 2. Server Architecture (`bit_01/server.py`)

### 2.1 Route Definitions
- `GET /`: Serves the primary web application (`web/index.html`).
- `GET /files/notebooks/{name}`: Secure path-traversal-protected file download endpoint for generated Jupyter notebooks.
- `GET /audio/quran/{reciter}/{ayah}.mp3`: High-performance streaming audio proxy with `Cache-Control: max-age=86400` enabling same-origin Web Audio API analyser access.
- `GET /static/*`: Mounts static CSS, JS, and vendor dependencies.
- `WebSocket /ws`: Full-duplex persistent channel for state synchronization, audio streaming, and agent messaging.

---

## 3. The Agent Brain Loop (`bit_01/brain.py`)

```mermaid
flowchart TD
    Start([User Utterance Received]) --> AppendHistory[Append to History Memory]
    AppendHistory --> InitRounds[Round = 0]
    InitRounds --> CallLLM[Invoke LiteLLM with Tools]
    CallLLM --> CheckTools{Has Tool Calls?}
    
    CheckTools -- No --> EmitAnswer[Emit Text Reply to Client]
    EmitAnswer --> TTSStream[Synthesize & Stream Audio]
    TTSStream --> End([End Round])
    
    CheckTools -- Yes --> ExecTools[Execute Tool Functions Asynchronously]
    ExecTools --> EmitUI[Emit Visual UI Cards to HUD]
    EmitUI --> AppendToolRes[Append Tool Results to Context]
    AppendToolRes --> IncRound[Round = Round + 1]
    IncRound --> MaxCheck{Round >= MAX_TOOL_ROUNDS?}
    MaxCheck -- No --> CallLLM
    MaxCheck -- Yes --> EmitAnswer
```

### 3.1 Tool Schema Registration
Tools are declared in `bit_01/tools/__init__.py` following standard OpenAI/JSON Schema specifications:
```python
TOOL_SCHEMAS = [
    {
        "type": "function",
        "function": {
            "name": "paper_stats",
            "description": "Scholarly publication statistics from OpenAlex.",
            "parameters": {
                "type": "object",
                "properties": {
                    "query": {"type": "string", "description": "Search keyword or topic"},
                    "year_from": {"type": "integer", "description": "Starting year"}
                },
                "required": ["query"]
            }
        }
    },
    # ...
]
```

---

## 4. Text-To-Speech Preprocessing (`bit_01/voice.py`)
Before passing agent text to Edge-TTS, the text undergoes strict regex sanitization:
1. Strips multi-line code blocks: replaced with *"I've put the code on screen."*
2. Strips LaTeX equations: replaced with *"The equation is on screen."*
3. Drops Markdown tables, raw URLs, image tags, and bullet formatting.
4. Strips Arabic text (recited via native Qari audio proxy rather than robotic TTS).
5. Detects Bengali unicode character range (`[ঀ-৿]`) and dynamically routes synthesis to `bn-BD-PradeepNeural`; defaults to `en-GB-RyanNeural`.
