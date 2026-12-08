# 📊 Role 02: Product Analyst Specification

## 1. Product Vision & Positioning
**BIT 01** redefines personal AI assistance by combining a distinct character persona (a stoic, fire-eyed demon reminiscent of JARVIS) with tangible, real-world utility. Unlike standard text-based chat UIs or disembodied smart speakers, BIT 01 provides:
1. **Auditory Immersion**: Natural, deep-pitched speech synthesis across English, Bangla, and Arabic.
2. **Visual Feedback (Voice-to-Visuals)**: Real-time HUD cards containing interactive charts, decision matrices, formatted equations, and academic paper summaries.
3. **Physical Device Orchestration**: Zero-install Android phone control over ADB and local PC automation.

---

## 2. Target User Personas

| Persona | Needs & Pain Points | Key BIT 01 Value Proposition |
|---|---|---|
| **Academic / ML Researcher** | Needs rapid literature reviews, paper counts, and baseline notebooks without context-switching. | OpenAlex tool integration provides instant citation trends, novelty scans, and downloadable Jupyter notebooks. |
| **Multilingual Power User** | Communicates across English and Bangla; listens to Quranic recitations. | Native bilingual TTS detection (RyanNeural / PradeepNeural) and Alafasy Quran recitation proxy. |
| **Developer / System Builder** | Needs hands-free control of development machines and connected Android test devices. | ADB phone integration (calls, notifications, app launch) and local PC command execution. |
| **Entrepreneur / Decision Maker** | Requires market sizing (TAM/SAM/SOM), competitor analysis, and structured decision trees. | Automated market research tools and interactive decision cards with confidence meters. |

---

## 3. Product Feature Matrix & Priority (MoSCoW)

### Must Have (P0)
- Full-duplex WebSocket voice/text interaction.
- Low-latency TTS audio synthesis with speech-synchronized demon face.
- Model interoperability via LiteLLM (Gemini, Claude, Groq, Ollama).
- Safety gating for destructive actions (mandatory user approval for outbound emails and phone calls).

### Should Have (P1)
- Rich HUD card rendering (Chart.js charts, SymPy KaTeX equations, Markdown formatting).
- Deep Android ADB integration (WhatsApp typing, notifications, battery/storage diagnostics).
- OpenAlex scholarly search with yearly publication trend graphing.

### Could Have (P2)
- Multi-speaker voice profiles (customizable pitch and speech rates).
- Offline speech recognition integration (VOSK / Whisper WebAssembly).
- Expanded scripture library and multi-Qari selection.

### Won't Have (Initial Release)
- Cloud SaaS hosting without user-owned API keys (BIT 01 remains strictly user-sovereign and local-first).

---

## 4. Key Performance Indicators (KPIs)

```
+-----------------------------------+--------------------+--------------------+
| Metric                            | Target SLA         | Current Benchmark  |
+-----------------------------------+--------------------+--------------------+
| Time to First Audio Chunk (TTFA)  | < 1200 ms          | ~ 850 - 1100 ms    |
| Full Utterance TTS Latency        | Streamed parallel  | Zero perceived wait|
| Web Audio Frame Rate              | 60 FPS             | 58 - 60 FPS        |
| Tool Invocation Error Rate        | < 1.5%             | < 0.8%             |
| Speech Recognition Accuracy       | > 95% (en/bn)      | Native Browser API |
+-----------------------------------+--------------------+--------------------+
```

---

## 5. User Journey: Multimodal Research Flow

```mermaid
sequenceDiagram
    autonumber
    actor User
    participant Browser as Chrome HUD
    participant Server as BIT 01 FastAPI
    participant Brain as Agent Brain
    participant Tool as OpenAlex Engine

    User->>Browser: "How many papers on Bangla NLP were published since 2020?"
    Browser->>Server: WebSocket event: user utterance
    Server->>Brain: Ask Brain with tool definitions
    Brain->>Tool: paper_stats(query="Bangla NLP", year_from=2020)
    Tool-->>Brain: Return counts, yearly distribution, top citations
    Brain-->>Server: Generate answer & show_chart UI payload
    Server-->>Browser: Stream text reply + audio chunks + chart card
    Browser->>User: Demon recites response & renders interactive trend chart
```
