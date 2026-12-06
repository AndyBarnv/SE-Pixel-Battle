import os
import secrets
from datetime import timedelta
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent

try:
    from dotenv import load_dotenv
except ImportError:
    load_dotenv = None


def _load_env(path):
    if load_dotenv is not None:
        load_dotenv(path)
        return
    if not path.is_file():
        return
    for raw_line in path.read_text(encoding="utf-8").splitlines():
        line = raw_line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, value = line.split("=", 1)
        key = key.strip()
        if key.startswith("export "):
            key = key[7:].strip()
        value = value.strip().strip("\"'")
        if key:
            os.environ.setdefault(key, value)


_load_env(BASE_DIR / ".env")


class Config:
    BASE_DIR = BASE_DIR

    SECRET_KEY = os.getenv("SECRET_KEY") or "dev-only-" + secrets.token_hex(16)
    DATABASE = os.getenv("DATABASE_PATH") or str(BASE_DIR / "instance" / "place.db")
    BOOTSTRAP_LEGACY_DB = True

    YANDEX_CLIENT_ID = os.getenv("YANDEX_CLIENT_ID", "")
    YANDEX_CLIENT_SECRET = os.getenv("YANDEX_CLIENT_SECRET", "")
    YANDEX_REDIRECT_URI = os.getenv(
        "YANDEX_REDIRECT_URI", "http://127.0.0.1:5000/callback"
    )

    GRID_SIZE = 45
    MAX_CHARGES = 15.0
    RECHARGE_SECONDS = 1.5
    API_TIMEOUT_SECONDS = 10

    SESSION_COOKIE_HTTPONLY = True
    SESSION_COOKIE_SAMESITE = "Lax"
    SESSION_COOKIE_SECURE = os.getenv("SESSION_COOKIE_SECURE", "0") == "1"
    PERMANENT_SESSION_LIFETIME = timedelta(days=7)
    MAX_CONTENT_LENGTH = 16 * 1024
