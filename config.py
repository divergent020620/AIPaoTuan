import os
from dotenv import load_dotenv

load_dotenv()

DEEPSEEK_API_KEY = os.getenv("DEEPSEEK_API_KEY", "")
DEEPSEEK_BASE_URL = os.getenv("DEEPSEEK_BASE_URL", "https://api.deepseek.com")

DATA_DIR = os.path.join(os.path.dirname(__file__), "data")
WORLDS_DIR = os.path.join(DATA_DIR, "worlds")
CHARACTERS_DIR = os.path.join(DATA_DIR, "characters")
SESSIONS_DIR = os.path.join(DATA_DIR, "sessions")
SEED_TABLES_DIR = os.path.join(DATA_DIR, "seed_tables")
CONFIG_FILE = os.path.join(DATA_DIR, "config.json")

STATIC_DIR = os.path.join(os.path.dirname(__file__), "static")

DEFAULT_CONFIG = {
    "deepseek": {
        "model": "deepseek-v4-flash",
        "max_tokens": 32768,
        "temperature": 0.8
    },
    "game": {
        "max_context_messages": 80,
        "auto_save_interval": 5
    }
}
