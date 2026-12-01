import os
from dotenv import load_dotenv

load_dotenv()

def required(name: str) -> str:
    value = os.getenv(name)
    if not value:
        raise RuntimeError(f"Missing required environment variable: {name}")
    return value

API_ID = int(required("API_ID"))
API_HASH = required("API_HASH")
BOT_TOKEN = required("BOT_TOKEN")
STRING_SESSION = required("STRING_SESSION")
OWNER_ID = int(os.getenv("OWNER_ID", "0"))
OWNER_USERNAME = "@kingofcursesX"
STREAM_URL = os.getenv("STREAM_URL", "").strip()
FORCE_CHANNEL = os.getenv("FORCE_CHANNEL", "@youcanplaymusicbyurchoice").strip()
CHANNEL_LINK = os.getenv("CHANNEL_LINK", "https://t.me/youcanplaymusicbyurchoice").strip()
