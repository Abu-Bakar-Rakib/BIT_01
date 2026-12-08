# 🔌 Role 08: Integration Engineer Specification

## 1. External Integrations Matrix

```
┌────────────────────────────────────────────────────────┐
│                   EXTERNAL INTEGRATIONS                │
├────────────────────┬───────────────────────────────────┤
│ Protocol           │ Target Service                    │
├────────────────────┼───────────────────────────────────┤
│ ADB (Binary/Port)  │ Android Platform-Tools (USB/WiFi) │
├────────────────────┼───────────────────────────────────┤
│ SMTP / IMAP (TLS)  │ Gmail Mail Services (465 / 993)   │
├────────────────────┼───────────────────────────────────┤
│ REST / JSON        │ OpenAlex Scholarly Search API     │
├────────────────────┼───────────────────────────────────┤
│ REST / Audio CDN   │ Al-Quran Cloud & Islamic Network  │
├────────────────────┼───────────────────────────────────┤
│ REST / JSON        │ NASA APOD (Astronomy Picture)     │
├────────────────────┼───────────────────────────────────┤
│ HTTPS / Scrape     │ DuckDuckGo Search (DDGS Engine)   │
├────────────────────┼───────────────────────────────────┤
│ SDK / WebSocket    │ LiteLLM (Gemini, Claude, Groq)    │
└────────────────────┴───────────────────────────────────┘
```

---

## 2. Android Hardware Bridge (ADB Integration)

BIT 01 interacts with connected Android devices through standard Android Debug Bridge (`adb`).

### 2.1 Connection Topologies
1. **USB Debugging**: Physical connection via USB cable with RSA authorization prompt.
2. **Wireless Debugging (Android 11+)**:
   ```bash
   adb pair <phone_ip>:<pair_port> <pairing_code>
   adb connect <phone_ip>:<connect_port>
   ```

### 2.2 Command Protocol (`bit_01/tools/phone.py`)
- **Package Launching**: `adb shell monkey -p <package> -c android.intent.category.LAUNCHER 1`
- **Dialing**: `adb shell am start -a android.intent.action.CALL -d tel:<sanitized_number>`
- **WhatsApp Text Composition**: `adb shell am start -a android.intent.action.VIEW -d "https://api.whatsapp.com/send?phone=<phone>&text=<url_encoded_text>"`
- **Hardware Keys**: Key events emitted via `adb shell input keyevent <KEY_CODE>` (Volume, Lock, Camera, Home).
- **Diagnostics**: Battery percentage scraped from `dumpsys battery`; storage parsed from `df -h /data`.

---

## 3. Academic Engine: OpenAlex Integration

`bit_01/tools/research.py` communicates with the OpenAlex 250M+ scholarly works repository.
- **Endpoint**: `https://api.openalex.org/works`
- **Polite Pool**: Configurable `OPENALEX_MAILTO` parameter in headers/params guarantees elevated rate limits and low response latency.
- **Abstract Reconstruction**: Rebuilds full prose abstracts from OpenAlex's inverted index structure (`abstract_inverted_index`).

---

## 4. Mail Service Protocol: Gmail SMTP / IMAP
- **Outbound**: `smtplib.SMTP_SSL(config.SMTP_HOST, config.SMTP_PORT)` with Gmail App Passwords.
- **Inbound**: `imaplib.IMAP4_SSL(config.IMAP_HOST)` fetching RFC822 payloads, decoding UTF-8/MIME parts, and extracting unread subjects and senders.
