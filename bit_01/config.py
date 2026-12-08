"""Central config — everything comes from .env so you never hard-code secrets."""
import os
from pathlib import Path
from dotenv import load_dotenv

ROOT = Path(__file__).resolve().parent.parent
load_dotenv(ROOT / ".env")

# ---- Brain (any LiteLLM model string) ----
MODEL = os.getenv("MODEL", "anthropic/claude-sonnet-5-5")
MAX_TOOL_ROUNDS = int(os.getenv("MAX_TOOL_ROUNDS", "8"))
MAX_TOKENS = int(os.getenv("MAX_TOKENS", "2500"))

# ---- Identity ----
USER_NAME = os.getenv("USER_NAME", "Pulok")
ASSISTANT_NAME = os.getenv("ASSISTANT_NAME", "BIT 01")

# ---- Voice (edge-tts, free Microsoft neural voices) ----
VOICE_EN = os.getenv("VOICE_EN", "en-GB-RyanNeural")
VOICE_BN = os.getenv("VOICE_BN", "bn-BD-PradeepNeural")
VOICE_PITCH = os.getenv("VOICE_PITCH", "-18Hz")   # lower = deeper
VOICE_RATE = os.getenv("VOICE_RATE", "-6%")
SPEAK_MAX_CHARS = int(os.getenv("SPEAK_MAX_CHARS", "12000"))

# ---- Email (Gmail: use an App Password, not your real password) ----
EMAIL_ADDRESS = os.getenv("EMAIL_ADDRESS", "")
EMAIL_APP_PASSWORD = os.getenv("EMAIL_APP_PASSWORD", "")
SMTP_HOST = os.getenv("SMTP_HOST", "smtp.gmail.com")
SMTP_PORT = int(os.getenv("SMTP_PORT", "465"))
IMAP_HOST = os.getenv("IMAP_HOST", "imap.gmail.com")

# ---- APIs ----
OPENALEX_MAILTO = os.getenv("OPENALEX_MAILTO", EMAIL_ADDRESS or "")
NASA_API_KEY = os.getenv("NASA_API_KEY", "DEMO_KEY")
QURAN_RECITER = os.getenv("QURAN_RECITER", "ar.alafasy")

# ---- Phone (Android over ADB) ----
ADB_PATH = os.getenv("ADB_PATH", "adb")
ADB_SERIAL = os.getenv("ADB_SERIAL", "")          # only if several phones are connected
PHONE_COUNTRY_CODE = os.getenv("PHONE_COUNTRY_CODE", "880")

# ---- Paths ----
DATA_DIR = ROOT / "data"
NOTEBOOK_DIR = ROOT / "notebooks"
WEB_DIR = ROOT / "web"
for d in (DATA_DIR, NOTEBOOK_DIR):
    d.mkdir(exist_ok=True)
