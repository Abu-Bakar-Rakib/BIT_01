"""Start BIT 01:  python run.py   → opens http://localhost:8000 (use Chrome or Edge for the microphone)."""
import os
import socket
import threading
import webbrowser
import uvicorn

def is_port_in_use(port: int, host: str = "127.0.0.1") -> bool:
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        try:
            s.bind((host, port))
            return False
        except OSError:
            return True

if __name__ == "__main__":
    host = os.getenv("HOST", "127.0.0.1")
    port = int(os.getenv("PORT", "8000"))
    if is_port_in_use(port, host):
        alt_port = 8001 if port == 8000 else port + 1
        while is_port_in_use(alt_port, host):
            alt_port += 1
        print(f"Port {port} is in use; switching to port {alt_port}.")
        port = alt_port

    url = f"http://localhost:{port}"
    print(f"Starting BIT 01 at {url} ...")
    def _open_browser():
        try:
            webbrowser.open(url)
        except Exception:
            pass

    threading.Timer(1.5, _open_browser).start()
    uvicorn.run("bit_01.server:app", host=host, port=port, log_level="warning")

