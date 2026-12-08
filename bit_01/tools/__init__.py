"""Tool registry: JSON schemas the LLM sees + a dispatcher. Add a tool = add a function + a schema entry."""
from __future__ import annotations

import asyncio
import inspect

from . import email_tool, research, notebook, scripture, math_tool, web, phone, pc


def show_chart(title: str, labels: list, datasets: list, type: str = "bar", subtitle: str = "") -> dict:
    return {"shown": True, "_ui": [{"kind": "chart", "payload": {
        "title": title, "labels": labels, "datasets": datasets, "type": type, "subtitle": subtitle}}]}


def show_decision(question: str, recommendation: str, confidence: int, pros: list, cons: list,
                  risks: list | None = None, alternatives: list | None = None) -> dict:
    return {"shown": True, "_ui": [{"kind": "decision", "payload": {
        "question": question, "recommendation": recommendation, "confidence": max(0, min(100, int(confidence))),
        "pros": pros, "cons": cons, "risks": risks or [], "alternatives": alternatives or []}}]}


FUNCS = {
    "draft_email": email_tool.draft_email, "check_inbox": email_tool.check_inbox,
    "paper_stats": research.paper_stats, "novelty_scan": research.novelty_scan,
    "create_research_notebook": notebook.create_research_notebook,
    "bible": scripture.bible,
    "solve_math": math_tool.solve_math,
    "web_search": web.web_search, "fetch_url": web.fetch_url,
    "market_research": web.market_research, "nasa_apod": web.nasa_apod,
    "show_chart": show_chart, "show_decision": show_decision,
    "phone_open_app": phone.phone_open_app, "phone_call": phone.phone_call, "phone_confirm": phone.phone_confirm,
    "phone_end_call": phone.phone_end_call, "phone_message": phone.phone_message, "phone_key": phone.phone_key,
    "phone_setting": phone.phone_setting, "phone_alarm": phone.phone_alarm, "phone_open": phone.phone_open,
    "phone_type": phone.phone_type, "phone_status": phone.phone_status, "phone_notifications": phone.phone_notifications,
    "phone_screenshot": phone.phone_screenshot, "phone_take_photo": phone.phone_take_photo,
    "pc_open": pc.pc_open, "pc_screenshot": pc.pc_screenshot, "pc_lock": pc.pc_lock, "pc_system_info": pc.pc_system_info,
}


def _fn(name, desc, props, req):
    return {"type": "function", "function": {"name": name, "description": desc,
            "parameters": {"type": "object", "properties": props, "required": req}}}


S, I, B = {"type": "string"}, {"type": "integer"}, {"type": "boolean"}
SA = {"type": "array", "items": {"type": "string"}}

TOOL_SCHEMAS = [
    _fn("draft_email", "Prepare an email. Shows a draft card; the user presses SEND. Does NOT send by itself.",
        {"to": S, "subject": S, "body": S, "cc": S}, ["to", "subject", "body"]),
    _fn("check_inbox", "Read the most recent emails from the user's inbox.",
        {"count": I, "unread_only": B}, []),
    _fn("paper_stats", "How many research papers exist on a topic: total, per-year trend chart, top-cited papers (OpenAlex).",
        {"topic": S, "from_year": I}, ["topic"]),
    _fn("novelty_scan", "Fetch recent and foundational papers WITH abstracts on a topic (and optional idea) to find research gaps / novelty.",
        {"topic": S, "idea": S, "n_recent": I}, ["topic"]),
    _fn("create_research_notebook", "Generate a leakage-aware, Q1-style research .ipynb skeleton and give a download link.",
        {"title": S, "task_type": {"type": "string", "enum": list(notebook.TASKS)}, "dataset": S,
         "proposed_model": S, "group_column": S}, ["title"]),
    _fn("bible", "Exact Bible passage, e.g. 'John 3:16' or 'Psalm 23'.", {"reference": S, "translation": S}, ["reference"]),
    _fn("solve_math", "Exact symbolic/numeric math with SymPy. Python syntax: x**2-4=0, sin(x)/x, [[1,2],[3,4]] for matrices.",
        {"expression": S, "operation": {"type": "string", "enum": math_tool.OPS}, "variable": S,
         "lower": S, "upper": S, "point": S, "order": I}, ["expression", "operation"]),
    _fn("web_search", "Search the live web (current events, facts, prices, people, anything recent).",
        {"query": S, "max_results": I, "news": B}, ["query"]),
    _fn("fetch_url", "Read the text of a web page.", {"url": S, "max_chars": I}, ["url"]),
    _fn("market_research", "Gather evidence for launching a product: market size, competitors, pricing, pain points, trends, funding.",
        {"product": S, "region": S}, ["product"]),
    _fn("nasa_apod", "NASA Astronomy Picture of the Day (optionally a date YYYY-MM-DD).", {"date": S}, []),
    _fn("show_chart", "Display a chart on the HUD. datasets = [{label, data:[numbers]}]. type: bar|line|pie|doughnut|radar.",
        {"title": S, "labels": SA, "type": S, "subtitle": S,
         "datasets": {"type": "array", "items": {"type": "object", "properties": {
             "label": S, "data": {"type": "array", "items": {"type": "number"}}}}}}, ["title", "labels", "datasets"]),
    _fn("show_decision", "Display a decision card for should-I questions: recommendation, confidence 0-100, pros, cons, risks.",
        {"question": S, "recommendation": S, "confidence": I, "pros": SA, "cons": SA, "risks": SA, "alternatives": SA},
        ["question", "recommendation", "confidence", "pros", "cons"]),
 
    # ---------- phone (Android via ADB) ----------
    _fn("phone_open_app", "Open an app on the user's Android phone, e.g. WhatsApp, YouTube, Facebook, camera, bKash, settings.",
        {"app": S}, ["app"]),
    _fn("phone_call", "Prepare a phone call to a contact name or number. Returns an action_id; ask the user to confirm out loud.",
        {"who": S}, ["who"]),
    _fn("phone_confirm", "Carry out the pending phone call ONLY after the user said yes in their latest message. action_id optional.",
        {"action_id": S}, []),
    _fn("phone_end_call", "Hang up the current call.", {}, []),
    _fn("phone_message", "Type an SMS or WhatsApp message to a contact on the phone; the user taps Send. app: sms|whatsapp.",
        {"to": S, "text": S, "app": S}, ["to", "text"]),
    _fn("phone_key", "Press a phone button: " + ", ".join(phone.KEYS) + ".", {"action": S, "times": I}, ["action"]),
    _fn("phone_setting", "Change a phone setting: wifi on/off, bluetooth on/off, brightness 0-100, volume 0-100, dnd on/off.",
        {"setting": S, "value": S}, ["setting", "value"]),
    _fn("phone_alarm", "Set an alarm (hour 0-23, minute) or a timer (timer_seconds) on the phone.",
        {"hour": I, "minute": I, "timer_seconds": I, "label": S}, []),
    _fn("phone_open", "Open on the phone: a URL, a Google search, a YouTube search/video (where=youtube), or directions (where=maps).",
        {"url_or_search": S, "where": {"type": "string", "enum": ["browser", "youtube", "maps"]}}, ["url_or_search"]),
    _fn("phone_type", "Type text into the focused field on the phone.", {"text": S, "press_enter": B}, ["text"]),
    _fn("phone_status", "Phone battery, charging, storage, model.", {}, []),
    _fn("phone_notifications", "Read the latest notifications on the phone.", {"limit": I}, []),
    _fn("phone_screenshot", "Show the phone's current screen on the HUD.", {}, []),
    _fn("phone_take_photo", "Take a photo with the phone camera.", {}, []),
    # ---------- computer ----------
    _fn("pc_open", "Open on this computer: a website, Google search, YouTube search/video, an app, or a folder. kind: url|search|youtube|app|folder|auto.",
        {"target": S, "kind": {"type": "string", "enum": ["auto", "url", "search", "youtube", "app", "folder"]}}, ["target"]),
    _fn("pc_screenshot", "Show this computer's screen on the HUD.", {}, []),
    _fn("pc_lock", "Lock this computer.", {}, []),
    _fn("pc_system_info", "This computer's time, OS, CPU, RAM, battery.", {}, []),
]


async def run_tool(name: str, args: dict) -> dict:
    fn = FUNCS.get(name)
    if not fn:
        return {"error": f"unknown tool {name}"}
    try:
        args = {k: v for k, v in args.items() if k in inspect.signature(fn).parameters}
        res = await fn(**args) if inspect.iscoroutinefunction(fn) else await asyncio.to_thread(fn, **args)
        return res if isinstance(res, dict) else {"result": res}
    except Exception as e:
        print(f"[tool:{name}] {type(e).__name__}: {e}")
        return {"error": f"{type(e).__name__}: {e}"}
