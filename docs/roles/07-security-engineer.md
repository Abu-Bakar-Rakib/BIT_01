# 🛡️ Role 07: Security Engineer Specification

## 1. Threat Modeling & Attack Surface

```
                     Attacker Vectors
                            │
       ┌────────────────────┼────────────────────┐
       ▼                    ▼                    ▼
Prompt Injection     Host Shell Execution     Data / Key Exfiltration
(Indirect / Direct)   (via PC/ADB Tools)     (Client / Web Exposure)
```

| Threat Vector | Severity | Mitigation in BIT 01 |
|---|---|---|
| **Malicious Email Dispatch** | HIGH | Strict **Human-In-The-Loop (HITL)**. Drafts are held in memory; outbound sending requires an explicit user click on the UI. |
| **Unauthorized Phone Calls** | HIGH | Two-step confirmation dialogue (`phone_confirm`). No call triggers without user audible or UI consent. |
| **Arbitrary Shell Execution** | CRITICAL | PC and ADB tools use strictly parameterized APIs rather than raw shell pass-throughs. No arbitrary command string evaluation. |
| **API Key Exposure** | HIGH | Keys reside solely in `.env` and are loaded by the server runtime. Neither keys nor tokens are ever transmitted to the frontend WebSocket. |
| **Path Traversal in File Downloads** | MEDIUM | Strict resolution verification in `/files/notebooks/{name}` ensuring requested files cannot escape `NOTEBOOK_DIR`. |
| **DOM-based Cross-Site Scripting (XSS)** | MEDIUM | Output from LLMs or external APIs is parsed via `marked.js` and immediately sanitized using `DOMPurify`. |

---

## 2. Human-In-The-Loop (HITL) Authorization Gate

High-consequence side effects (such as external communication) cannot be executed autonomously by the AI model.

```mermaid
sequenceDiagram
    autonumber
    actor User
    participant Brain as Agent Brain
    participant Tool as email_tool.py
    participant Frontend as HUD UI

    User->>Brain: "Send an email to my advisor requesting a reference"
    Brain->>Tool: draft_email(to, subject, body)
    Tool->>Tool: Store draft in in-memory DRAFTS table
    Tool-->>Brain: Return draft preview & ID
    Brain-->>Frontend: Emit HUD card with [SEND] and [DISCARD]
    Note over User,Frontend: Execution halted. Awaiting human click.
    User->>Frontend: Clicks [SEND EMAIL]
    Frontend->>Tool: WebSocket: {"type": "confirm_email", "id": "..."}
    Tool->>Tool: Dispatch via smtplib (SSL port 465)
    Tool-->>Frontend: Email successfully dispatched!
```

---

## 3. Path Traversal & File Download Hardening

In `bit_01/server.py`:
```python
@app.get("/files/notebooks/{name}")
async def notebook(name: str):
    p = (config.NOTEBOOK_DIR / name).resolve()
    # Validate canonical path ancestry
    if p.parent != config.NOTEBOOK_DIR.resolve() or not p.exists():
        raise HTTPException(404, detail="File not found or access forbidden.")
    return FileResponse(p, filename=name)
```

---

## 4. Environment & Secrets Management Policy
- `.env` is strictly ignored in `.gitignore`.
- `.env.example` provides template variables without real credentials.
- In production containers, credentials should be injected via environment variables or secret vaults (e.g. Docker Secrets, AWS Secrets Manager, or HashiCorp Vault).
