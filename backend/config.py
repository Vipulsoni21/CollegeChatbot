import csv
import os
from pathlib import Path

from dotenv import load_dotenv

BACKEND_DIR = Path(__file__).resolve().parent
ROOT_DIR = BACKEND_DIR.parent
DB_PATH = ROOT_DIR / "students.db"
FAQ_PATH = ROOT_DIR / "faqs.csv"
FRONTEND_DIR = ROOT_DIR / "frontend"
ML_SERVICE_DIR = ROOT_DIR / "ml-service"
ENV_PATH = ROOT_DIR / ".env"

load_dotenv(dotenv_path=ENV_PATH, override=True)

SUPPORTED_LANGUAGES = [
    {"name": "English", "code": "en", "bcp47": "en-US"},
    {"name": "Hindi (हिन्दी)", "code": "hi", "bcp47": "hi-IN"},
    {"name": "Punjabi (ਪੰਜਾਬੀ)", "code": "pa", "bcp47": "pa-IN"},
    {"name": "Gujarati (ગુજરાતી)", "code": "gu", "bcp47": "gu-IN"},
    {"name": "Marwari (मारवाड़ी)", "code": "hi", "bcp47": "hi-IN"},
    {"name": "Marathi (मराठी)", "code": "mr", "bcp47": "mr-IN"},
    {"name": "Bengali (বাংলা)", "code": "bn", "bcp47": "bn-IN"},
    {"name": "Kannada (ಕನ್ನಡ)", "code": "kn", "bcp47": "kn-IN"},
    {"name": "Tamil (தமிழ்)", "code": "ta", "bcp47": "ta-IN"},
    {"name": "German (Deutsch)", "code": "de", "bcp47": "de-DE"},
    {"name": "French (Français)", "code": "fr", "bcp47": "fr-FR"},
    {"name": "Spanish (Español)", "code": "es", "bcp47": "es-ES"},
    {"name": "Russian (Русский)", "code": "ru", "bcp47": "ru-RU"},
]

DAYS_ORDER = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday"]


def get_gemini_api_key() -> str:
    load_dotenv(dotenv_path=ENV_PATH, override=True)
    return (os.getenv("GEMINI_API_KEY") or os.getenv("GOOGLE_API_KEY") or "").strip()


def get_ml_service_url() -> str:
    return os.getenv("ML_SERVICE_URL", "http://127.0.0.1:8001").rstrip("/")


def load_faqs() -> list[dict]:
    faqs: list[dict] = []
    if not FAQ_PATH.exists():
        return faqs
    with FAQ_PATH.open("r", encoding="utf-8") as f:
        for idx, row in enumerate(csv.DictReader(f)):
            q = (row.get("question") or "").strip()
            a = (row.get("answer") or "").strip()
            if q and a:
                faqs.append({"id": idx + 1, "question": q, "answer": a})
    return faqs
