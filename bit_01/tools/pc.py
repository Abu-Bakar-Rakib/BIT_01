"""Control the computer BIT 01 runs on: open sites, apps, YouTube, folders; screenshot; lock."""
import asyncio
import base64
import io
import os
import platform
import shutil
import subprocess
import time
import webbrowser
from urllib.parse import quote

SYSTEM = platform.system()  # Windows | Darwin | Linux

WIN_APPS = {"notepad": "notepad", "calculator": "calc", "paint": "mspaint", "file explorer": "explorer", "explorer": "explorer",
            "cmd": "cmd", "terminal": "wt", "powershell": "powershell", "task manager": "taskmgr", "settings": "ms-settings:",
            "word": "winword", "excel": "excel", "powerpoint": "powerpnt", "vs code": "code", "vscode": "code",
            "chrome": "chrome", "edge": "msedge", "spotify": "spotify", "camera": "microsoft.windows.camera:",
            "whatsapp": "whatsapp:", "telegram": "tg:", "zoom": "zoommtg:"}


def pc_open(target: str, kind: str = "auto") -> dict:
    """kind: url | search | youtube | app | folder | auto"""
    t = target.strip()
    if kind == "youtube":
        url = t if t.startswith("http") else f"https://www.youtube.com/results?search_query={quote(t)}"
        webbrowser.open(url); return {"opened": url}
    if kind == "search":
        url = f"https://www.google.com/search?q={quote(t)}"; webbrowser.open(url); return {"opened": url}
    if kind == "url" or (kind == "auto" and (t.startswith("http") or ("." in t and " " not in t and not os.path.exists(t)))):
        url = t if t.startswith("http") else "https://" + t
        webbrowser.open(url); return {"opened": url}
    if kind == "folder" or os.path.isdir(os.path.expanduser(t)):
        path = os.path.expanduser({"downloads": "~/Downloads", "documents": "~/Documents", "desktop": "~/Desktop"}.get(t.lower(), t))
        _launch(path); return {"opened_folder": path}
    # app
    name = t.lower()
    if SYSTEM == "Windows":
        cmd = WIN_APPS.get(name, t)
        if cmd in ("cmd", "powershell"):
            subprocess.Popen([cmd], creationflags=subprocess.CREATE_NEW_CONSOLE)
        else:
            subprocess.Popen(f'start "" {cmd}', shell=True)
    elif SYSTEM == "Darwin":
        subprocess.Popen(["open", "-a", t])
    else:
        exe = shutil.which(name) or shutil.which(name.replace(" ", "-"))
        if not exe:
            return {"error": f"Couldn't find {t} on this computer."}
        subprocess.Popen([exe], start_new_session=True)
    return {"opened_app": t}


def _launch(path):
    if SYSTEM == "Windows":
        os.startfile(path)  # noqa
    elif SYSTEM == "Darwin":
        subprocess.Popen(["open", path])
    else:
        subprocess.Popen(["xdg-open", path])


def pc_screenshot() -> dict:
    try:
        from PIL import ImageGrab
    except ImportError:
        return {"error": "Install Pillow: pip install pillow"}
    img = ImageGrab.grab()
    img.thumbnail((1600, 1600))
    buf = io.BytesIO(); img.save(buf, "PNG")
    b64 = base64.b64encode(buf.getvalue()).decode()
    return {"captured": True, "_ui": [{"kind": "image", "payload": {"title": "PC screen", "url": f"data:image/png;base64,{b64}",
                                                                     "caption": time.strftime('%H:%M:%S')}}]}


def pc_lock() -> dict:
    if SYSTEM == "Windows":
        subprocess.Popen("rundll32.exe user32.dll,LockWorkStation")
    elif SYSTEM == "Darwin":
        subprocess.Popen(["pmset", "displaysleepnow"])
    else:
        subprocess.Popen(["loginctl", "lock-session"])
    return {"locked": True}


def pc_system_info() -> dict:
    info = {"os": f"{SYSTEM} {platform.release()}", "machine": platform.machine(), "time": time.strftime("%A %d %B %Y, %H:%M")}
    try:
        import psutil
        b = psutil.sensors_battery()
        info.update({"cpu_percent": psutil.cpu_percent(interval=0.5), "ram_percent": psutil.virtual_memory().percent,
                     "battery_percent": round(b.percent) if b else None, "plugged_in": b.power_plugged if b else None})
    except ImportError:
        info["note"] = "pip install psutil for CPU/RAM/battery"
    return info
