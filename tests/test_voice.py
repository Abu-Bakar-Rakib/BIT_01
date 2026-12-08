from __future__ import annotations

import pytest
from bit_01.voice import to_speech_text, chunks

def test_to_speech_text_strips_code():
    raw = "Here is the code:\n```python\nprint('hello')\n```\nAll done."
    res = to_speech_text(raw)
    assert "print('hello')" not in res
    assert "I've put the code on screen" in res

def test_to_speech_text_strips_equations():
    raw = "The formula is $$E = mc^2$$ exactly."
    res = to_speech_text(raw)
    assert "E = mc^2" not in res
    assert "the equation is on screen" in res

def test_to_speech_text_converts_markdown_links():
    raw = "Visit [Google AI](https://ai.google.com) for details."
    res = to_speech_text(raw)
    assert "Google AI" in res
    assert "https://ai.google.com" not in res

def test_chunks_splitting():
    text = "First short sentence. Second sentence goes here. Third sentence is also present."
    parts = chunks(text, first=25, size=40)
    assert len(parts) >= 2
    assert "First short sentence." in parts[0]
