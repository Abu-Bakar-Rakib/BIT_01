# 💻 Role 04: Frontend Developer Specification

## 1. Architecture & Technology Rationale
The BIT 01 frontend is engineered deliberately with **Vanilla ES6+ JavaScript**, HTML5 Canvas, and modern Web APIs without heavy framework bloat (e.g. React, Angular, or Vue).
- **Zero Overhead**: Ensures uninterrupted 60 FPS animation loops for the procedural Demon canvas.
- **Direct Hardware Acceleration**: Uninhibited access to Web Audio API audio graphs and Canvas 2D contexts.
- **Embedded Vendor Assets**: Critical dependencies (`marked.min.js`, `purify.min.js`, `chart.umd.js`, `katex.min.js`) are bundled locally to ensure reliable offline-first execution.

---

## 2. Component Structure

```
web/
├── index.html            # Core layout: Viewport, Canvas, Status HUD, Log, Card Panel
├── style.css             # Cyberpunk theme, animations, scrollbars, responsive rules
├── bit01.js              # Vector mathematics, particle physics, audio analyser hooks
├── app.js                # WebSocket state machine, Web Speech API, audio queue
└── vendor/               # Bundled libraries (KaTeX, Chart.js, Marked, DOMPurify)
```

---

## 3. Client State Machine (`app.js`)

```mermaid
stateDiagram-v2
    [*] --> OFFLINE
    OFFLINE --> IDLE : WebSocket onopen
    IDLE --> LISTENING : Space Bar Down / Wake Word
    LISTENING --> THINKING : Speech Pause / Message Sent
    THINKING --> SPEAKING : First Audio Chunk Received
    SPEAKING --> IDLE : Audio Buffer Queue Drained
    SPEAKING --> IDLE : Escape Key / "Stop" Interruption
    LISTENING --> IDLE : Inactivity / Cancel
    IDLE --> OFFLINE : WebSocket onclose
```

---

## 4. Web Audio Streaming Pipeline
Streaming audio chunks from `edge-tts` arrive as base64-encoded MP3 fragments. Playing each fragment via naive `new Audio()` elements causes clipping and stuttering at sentence boundaries. BIT 01 implements an **Audio Queue Sequencer**:

```javascript
let audioCtx = null, audioQueue = [], isPlaying = false;

function playB64(b64) {
  const binary = atob(b64);
  const bytes = new Uint8Array(binary.length);
  for (let i = 0; i < binary.length; i++) bytes[i] = binary.charCodeAt(i);
  
  audioQueue.push(bytes.buffer);
  if (!isPlaying) processQueue();
}

async function processQueue() {
  if (!audioQueue.length) { isPlaying = false; setState("idle"); return; }
  isPlaying = true;
  setState("speaking");
  
  const buffer = audioQueue.shift();
  const audioBuffer = await audioCtx.decodeAudioData(buffer);
  const source = audioCtx.createBufferSource();
  source.buffer = audioBuffer;
  
  // Attach FFT Analyser for Demon Mouth Reactivity
  source.connect(analyser);
  analyser.connect(audioCtx.destination);
  
  source.onended = () => processQueue();
  source.start(0);
}
```

---

## 5. Security & Sanitization
All assistant messages and tool payloads pass through `marked.js` followed by strict `DOMPurify.sanitize()` prior to DOM injection, neutralizing Cross-Site Scripting (XSS) risks when rendering user or agent output.
