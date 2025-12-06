# app/core/config.py
import os

from dotenv import load_dotenv

load_dotenv()

# Base directory of the project (two levels up from this file)
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# Where uploaded PDFs are stored
UPLOAD_DIR = os.getenv(
    "UPLOAD_DIR",
    os.path.join(BASE_DIR, "uploads"),
)
os.makedirs(UPLOAD_DIR, exist_ok=True)

# ---------- AI / audio settings ----------

# ElevenLabs API key (set this in your environment)
ELEVEN_LABS_KEY = os.getenv("ELEVEN_LABS_KEY")

# Directory where TTS audio files will be stored
# Default: <BASE_DIR>/static/audio
TTS_AUDIO_DIR = os.getenv(
    "TTS_AUDIO_DIR",
    os.path.join(BASE_DIR, "static", "audio"),
)
os.makedirs(TTS_AUDIO_DIR, exist_ok=True)

# Base URL where the audio is served from FastAPI
# Example: "/static/audio"
TTS_BASE_URL = os.getenv("TTS_BASE_URL", "/static/audio")

# Optional: Gemini API key if you want to centralize it here too
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
