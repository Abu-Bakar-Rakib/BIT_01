# 🧪 Role 09: QA Engineer Specification

## 1. Quality Assurance Strategy & Test Pyramid

```
           /\
          /  \     E2E / WebSocket Tests (5%)
         /────\
        /      \   Integration & Tool Tests (25%)
       /────────\
      /          \ Unit Tests (Voice, Config, Schemas) (70%)
     /────────────\
```

---

## 2. Test Matrix & Coverage Areas

| Category | Component Under Test | Verification Objective |
|---|---|---|
| **Unit** | `bit_01.config` | Ensures environment variables are parsed correctly with secure fallbacks. |
| **Unit** | `bit_01.voice.to_speech_text` | Verifies Markdown, code blocks, equations, tables, and Arabic text are cleanly stripped for speech. |
| **Unit** | `bit_01.voice.chunks` | Validates sentence boundary splitting and first-chunk size guarantees. |
| **Unit** | `bit_01.tools.math_tool` | Tests SymPy symbolic algebra, calculus, and matrix eigenvalue solvers. |
| **Unit** | `bit_01.tools.show_decision` | Verifies confidence bounds (0-100) and payload schema compliance. |
| **Integration** | `bit_01.server` (FastAPI) | Tests HTTP 200 on index, 404 on invalid notebook paths, and audio proxy endpoints. |
| **Integration** | `bit_01.brain` | Verifies tool execution dispatcher and history sliding window truncation. |
| **Security** | Directory Traversal | Confirms `/files/notebooks/../../etc/passwd` returns HTTP 404 or 403. |

---

## 3. Automated Test Suite
The automated test suite is located in `tests/`:
- `tests/test_config.py`
- `tests/test_voice.py`
- `tests/test_tools.py`
- `tests/test_server.py`

### 3.1 Executing the Tests
```bash
# Run all tests with pytest
pytest -v

# Run with test coverage
pytest --cov=bit_01 tests/
```
