"""FastAPI server: serves the UI, a websocket for chat, email confirmation, file downloads and a Quran audio proxy."""
import asyncio
import json
import traceback

import httpx
from fastapi import FastAPI, WebSocket, WebSocketDisconnect, HTTPException
from fastapi.responses import FileResponse, Response
from fastapi.staticfiles import StaticFiles

from . import config, voice
from .brain import Brain
from .tools import email_tool

app = FastAPI(title=config.ASSISTANT_NAME)
brain = Brain()


@app.get("/")
async def index():
    return FileResponse(config.WEB_DIR / "index.html")


@app.get("/files/notebooks/{name}")
async def notebook(name: str):
    p = (config.NOTEBOOK_DIR / name).resolve()
    if p.parent != config.NOTEBOOK_DIR.resolve() or not p.exists():
        raise HTTPException(404)
    return FileResponse(p, filename=name)


@app.get("/audio/quran/{reciter}/{ayah}.mp3")
async def quran_audio(reciter: str, ayah: int):
    """Same-origin proxy so the browser's audio analyser can animate the demon during recitation."""
    if not (1 <= ayah <= 6236) or not reciter.replace(".", "").isalnum():
        raise HTTPException(400)
    url = f"https://cdn.islamic.network/quran/audio/128/{reciter}/{ayah}.mp3"
    async with httpx.AsyncClient(timeout=30, follow_redirects=True) as c:
        r = await c.get(url)
    if r.status_code != 200:
        raise HTTPException(502)
    return Response(r.content, media_type="audio/mpeg", headers={"Cache-Control": "max-age=86400"})


@app.websocket("/ws")
async def ws(sock: WebSocket):
    await sock.accept()
    lock = asyncio.Lock()

    async def emit(ev: dict):
        await sock.send_text(json.dumps(ev, ensure_ascii=False, default=str))

    await emit({"type": "hello", "name": config.ASSISTANT_NAME, "user": config.USER_NAME, "model": config.MODEL})

    async def handle_user(text: str, speak: bool):
        async with lock:
            await emit({"type": "state", "value": "thinking"})
            try:
                answer = await brain.ask(text, emit)
            except Exception as e:
                traceback.print_exc()
                answer = f"**Error from the brain:** `{type(e).__name__}: {e}`\n\nCheck your `MODEL` and API key in `.env`."
            await emit({"type": "reply", "text": answer})
            if speak:
                try:
                    async for audio in voice.synthesize_stream(answer):
                        await emit({"type": "audio", "data": audio})
                except Exception as e:
                    await emit({"type": "error", "text": f"Voice failed: {e}"})
            await emit({"type": "state", "value": "idle"})

    try:
        while True:
            msg = json.loads(await sock.receive_text())
            kind = msg.get("type")
            if kind == "user" and msg.get("text", "").strip():
                asyncio.create_task(handle_user(msg["text"].strip(), msg.get("speak", True)))
            elif kind == "confirm_email":
                res = await asyncio.to_thread(email_tool.send_draft, msg.get("id", ""))
                await emit({"type": "email_result", **res})
            elif kind == "cancel_email":
                email_tool.DRAFTS.pop(msg.get("id", ""), None)
                await emit({"type": "email_result", "ok": True, "id": msg.get("id"), "message": "Draft discarded."})
            elif kind == "reset":
                brain.reset()
                await emit({"type": "reply", "text": "Memory of this conversation erased. I am listening."})
    except WebSocketDisconnect:
        pass


app.mount("/static", StaticFiles(directory=config.WEB_DIR), name="static")
