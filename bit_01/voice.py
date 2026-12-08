"""Deep voice via edge-tts (free). Strips markdown/code so it speaks naturally."""
from __future__ import annotations

import base64
import re
import edge_tts
from . import config

BENGALI = re.compile(r"[ঀ-৿]")
ARABIC = re.compile(r"[؀-ۿ]")


def to_speech_text(md: str) -> str:
    t = re.sub(r"```.*?```", " I've put the code on screen. ", md, flags=re.S)
    t = re.sub(r"\$\$.*?\$\$", " the equation is on screen. ", t, flags=re.S)
    t = re.sub(r"\|.*\|", " ", t)                      # tables
    t = re.sub(r"`([^`]*)`", r"\1", t)
    t = re.sub(r"!\[[^\]]*\]\([^)]*\)", "", t)
    t = re.sub(r"\[([^\]]+)\]\([^)]*\)", r"\1", t)     # links -> text
    t = re.sub(r"^#+\s*", "", t, flags=re.M)
    t = re.sub(r"[*_>#~]", "", t)
    t = re.sub(r"^\s*[-•]\s+", "", t, flags=re.M)
    t = ARABIC.sub("", t)                              # Arabic is recited by the Qari audio, not TTS
    t = re.sub(r"\s+", " ", t).strip()
    return t[: config.SPEAK_MAX_CHARS]


def chunks(text: str, first: int = 160, size: int = 600) -> list[str]:
    """Split into sentence groups: a short first chunk so the voice starts fast, then bigger ones."""
    sents = re.split(r"(?<=[.!?।])\s+", text)
    out, cur, limit = [], "", first
    for s in sents:
        if cur and len(cur) + len(s) > limit:
            out.append(cur); cur, limit = "", size
        cur = (cur + " " + s).strip()
    if cur:
        out.append(cur)
    return out


async def synthesize_stream(text: str):
    """Yield base64 mp3 chunks, first one quickly."""
    for part in chunks(to_speech_text(text)):
        audio = await _tts(part)
        if audio:
            yield audio


async def synthesize(text: str) -> str | None:
    return await _tts(to_speech_text(text))


async def _tts(speech: str) -> str | None:
    if not speech:
        return None
    voice = config.VOICE_BN if BENGALI.search(speech) else config.VOICE_EN
    comm = edge_tts.Communicate(speech, voice, rate=config.VOICE_RATE, pitch=config.VOICE_PITCH)
    audio = bytearray()
    async for chunk in comm.stream():
        if chunk["type"] == "audio":
            audio.extend(chunk["data"])
    return base64.b64encode(bytes(audio)).decode() if audio else None
