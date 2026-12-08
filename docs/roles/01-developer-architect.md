# 🏛️ Role 01: Developer Architect Specification

## 1. Executive Summary
**BIT 01** is a high-performance, low-latency, multimodal voice assistant engineered on an asynchronous event-driven architecture. Designed to mirror the responsiveness and capabilities of an intelligent desktop JARVIS, it marries an audio-reactive visual interface (an animated demon canvas) with an extensible agentic core powered by LiteLLM and specialized hardware/software tool integrations.

---

## 2. High-Level Architecture

```mermaid
flowchart TB
    subgraph Client ["Client Layer (Chrome / Edge Browser)"]
        UI["HUD Interface (HTML5 / CSS3)"]
        Canvas["Demon Canvas Renderer (bit01.js - 60 FPS)"]
        AudioIn["Web Speech API / Microphone Input"]
        AudioOut["Web Audio API (AudioBufferQueue + FFT Analyser)"]
        WSClient["WebSocket Client Manager (app.js)"]
    end

    subgraph Server ["Application Server Layer (FastAPI / Uvicorn)"]
        WSEndpoint["WebSocket Router (/ws)"]
        StaticServer["Static Files Engine (/static)"]
        ProxyRouter["Quran Media & Notebooks Proxy"]
        StateEngine["Async Session & Lock Manager"]
    end

    subgraph Core ["Agent Brain & Synthesis Core"]
        Brain["Agent Loop (bit_01.brain.Brain)"]
        VoiceEngine["Streaming TTS Engine (bit_01.voice)"]
        History["Conversation Memory Buffer (data/history.json)"]
    end

    subgraph Tools ["Tool Dispatching Subsystem"]
        Registry["Tool Registry & JSON Schemas (bit_01.tools)"]
        ADBTool["Android Phone ADB Bridge (bit_01.tools.phone)"]
        PCTool["Host PC Automation (bit_01.tools.pc)"]
        ResearchTool["OpenAlex Academic Engine (bit_01.tools.research)"]
        WebTool["DuckDuckGo & Market Research (bit_01.tools.web)"]
        ScriptureTool["Scripture API & Alafasy Proxy (bit_01.tools.scripture)"]
        MathTool["SymPy Symbolic Solver (bit_01.tools.math_tool)"]
        EmailTool["Gmail SMTP/IMAP HITL Engine (bit_01.tools.email_tool)"]
    end

    subgraph Providers ["External LLM Providers via LiteLLM"]
        Claude["Anthropic Claude 3.5 Sonnet"]
        Gemini["Google Gemini 2.5 Flash / Pro"]
        Groq["Groq LLaMA 3.3 70B"]
        Ollama["Local Ollama GPU Inference"]
    end

    UI --> WSClient
    AudioIn --> WSClient
    WSClient <-->|Full-Duplex WS| WSEndpoint
    WSEndpoint --> StateEngine
    StateEngine --> Brain
    Brain --> History
    Brain <-->|Function Calling| Registry
    Brain <-->|Async Completion| Providers
    Registry --> ADBTool
    Registry --> PCTool
    Registry --> ResearchTool
    Registry --> WebTool
    Registry --> ScriptureTool
    Registry --> MathTool
    Registry --> EmailTool
    Brain --> VoiceEngine
    VoiceEngine -->|Base64 MP3 Chunks| WSEndpoint
    WSEndpoint --> WSClient
    WSClient --> AudioOut
    AudioOut -->|FFT Frequency Data| Canvas
```

---

## 3. Key Architectural Pillars

### 3.1 Asynchronous Event-Driven Pipeline
- **Full-Duplex WebSockets**: Eliminates HTTP polling overhead. User audio transcripts, system state events, tool execution status, and streaming audio payloads transit through a single multiplexed connection.
- **Asynchronous Task Scheduling**: Tool invocations (e.g., ADB shell commands, web scraping, SymPy computations) execute concurrently without blocking the main event loop.

### 3.2 Dual-Stage Streaming Pipeline
To deliver near-instantaneous auditory feedback:
1. **Model Generation & Chunking**: The Brain receives streaming responses from LiteLLM.
2. **First-Chunk Latency Optimization**: Text is split into small sentence boundaries (`chunks(first=160, size=600)`). The initial 160-character chunk is dispatched to `edge-tts` immediately, enabling playback within milliseconds while subsequent chunks synthesize in the background.

### 3.3 Pluggable Model Engine
By leveraging `litellm`, the architecture is completely model-agnostic. Switching from a cloud model (`gemini/gemini-2.5-flash` or `anthropic/claude-sonnet-5-5`) to a local zero-cost model (`ollama_chat/qwen2.5:14b`) requires only a single environment variable change in `.env` without modifying any core business logic.

### 3.4 Decoupled Tool Execution Subsystem
Tools adhere to an explicit contract:
- Declarative JSON Schema exported in `TOOL_SCHEMAS`.
- Asynchronous function handler registered in `FUNCS`.
- Standardized return formats supporting both data payloads and rich UI elements (`_ui` metadata for HUD rendering).

---

## 4. Concurrency & State Management
- **Per-Socket Async Locks**: `asyncio.Lock()` guarantees serialized processing of user utterances, preventing race conditions in tool calling or memory mutation.
- **Interruption Protocol**: When a user cuts in or triggers a stop command, client-side drop counters and audio buffer clearing ensure the server aborts subsequent audio generation gracefully.
